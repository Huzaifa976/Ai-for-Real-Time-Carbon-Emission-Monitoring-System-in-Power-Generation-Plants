import os
import numpy as np
import torch
torch.set_num_threads(1)
import torch.nn as nn
import torch.optim as optim
from database import get_historical_logs

# Model constants
INPUT_DIM = 3  # [CO2, Temperature, Humidity]
LATENT_DIM = 2
HIDDEN_DIM = 16
WEIGHTS_PATH = os.path.join(os.path.dirname(__file__), "models", "vae_weights.pth")

class VAE(nn.Module):
    def __init__(self, input_dim=INPUT_DIM, hidden_dim=HIDDEN_DIM, latent_dim=LATENT_DIM):
        super(VAE, self).__init__()
        
        # Encoder
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU()
        )
        self.fc_mu = nn.Linear(hidden_dim, latent_dim)
        self.fc_logvar = nn.Linear(hidden_dim, latent_dim)
        
        # Decoder
        self.decoder = nn.Sequential(
            nn.Linear(latent_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, input_dim)
        )
        
    def encode(self, x):
        h = self.encoder(x)
        return self.fc_mu(h), self.fc_logvar(h)
        
    def reparameterize(self, mu, logvar):
        std = torch.exp(0.5 * logvar)
        eps = torch.randn_like(std)
        return mu + eps * std
        
    def decode(self, z):
        return self.decoder(z)
        
    def forward(self, x):
        mu, logvar = self.encode(x)
        z = self.reparameterize(mu, logvar)
        return self.decode(z), mu, logvar

def vae_loss_function(recon_x, x, mu, logvar):
    recon_loss = nn.functional.mse_loss(recon_x, x, reduction='sum')
    # KL Divergence
    kld = -0.5 * torch.sum(1 + logvar - mu.pow(2) - logvar.exp())
    return recon_loss + 0.1 * kld

# Global reference to model and scalers
_vae_model = None
_data_min = None
_data_max = None

def get_training_data():
    """Fetch logs from MongoDB and normalize them to [0, 1] range."""
    global _data_min, _data_max
    logs = get_historical_logs(200)
    if not logs or len(logs) < 10:
        # Fallback to dummy distribution if DB is empty
        data = np.random.normal(loc=[400.0, 25.0, 50.0], scale=[30.0, 3.0, 10.0], size=(100, 3))
    else:
        data = np.array([[log['co2'], log['temperature'], log['humidity']] for log in logs])
        
    # Fit min-max scaler parameters
    _data_min = data.min(axis=0)
    _data_max = data.max(axis=0)
    
    # Avoid division by zero
    diff = _data_max - _data_min
    diff[diff == 0] = 1e-5
    _data_max = _data_min + diff
    
    normalized_data = (data - _data_min) / (_data_max - _data_min)
    return torch.tensor(normalized_data, dtype=torch.float32)

def train_vae(epochs=60):
    """Train VAE on the current dataset."""
    global _vae_model
    os.makedirs(os.path.dirname(WEIGHTS_PATH), exist_ok=True)
    
    data = get_training_data()
    model = VAE()
    optimizer = optim.Adam(model.parameters(), lr=0.01)
    
    model.train()
    for epoch in range(epochs):
        optimizer.zero_grad()
        recon, mu, logvar = model(data)
        loss = vae_loss_function(recon, data, mu, logvar)
        loss.backward()
        optimizer.step()
        
    torch.save({
        'model_state_dict': model.state_dict(),
        'data_min': _data_min,
        'data_max': _data_max
    }, WEIGHTS_PATH)
    
    _vae_model = model
    print(f"[VAE] Model trained and saved to {WEIGHTS_PATH}")

def load_vae_model():
    """Load model weights and parameters, or auto-train if missing."""
    global _vae_model, _data_min, _data_max
    if _vae_model is not None:
        return True
        
    if os.path.exists(WEIGHTS_PATH):
        try:
            checkpoint = torch.load(WEIGHTS_PATH)
            _vae_model = VAE()
            _vae_model.load_state_dict(checkpoint['model_state_dict'])
            _vae_model.eval()
            _data_min = checkpoint['data_min']
            _data_max = checkpoint['data_max']
            print("[VAE] Model loaded successfully.")
            return True
        except Exception as e:
            print(f"[VAE] Loading weights failed: {e}. Auto-retraining...")
            
    train_vae()
    return True

def compute_anomaly_score(co2, temp, hum):
    """Compute VAE reconstruction error (anomaly score) for a single reading."""
    load_vae_model()
    
    raw_vals = np.array([co2, temp, hum])
    
    # Scale input
    diff = _data_max - _data_min
    diff[diff == 0] = 1e-5
    norm_vals = (raw_vals - _data_min) / diff
    
    # Clamp input to reasonable normalization limits
    norm_vals = np.clip(norm_vals, -0.5, 1.5)
    
    input_tensor = torch.tensor(norm_vals, dtype=torch.float32).unsqueeze(0)
    
    _vae_model.eval()
    with torch.no_grad():
        reconstructed, _, _ = _vae_model(input_tensor)
        reconstructed = reconstructed.squeeze(0).numpy()
        
    # Anomaly score is the Mean Squared Error (MSE) of the reconstructed parameters
    mse = np.mean((norm_vals - reconstructed) ** 2)
    
    # Check if values exceed extreme limits (e.g. fire/hazards or sensor failure)
    # This acts as an absolute backup threshold
    is_extreme = co2 < 100 or co2 > 2000 or temp > 60 or temp < 5 or hum > 99
    
    # Threshold for anomaly score (experimentally set around 0.15 for normalized inputs)
    anomaly_threshold = 0.15
    is_anomaly = bool(mse > anomaly_threshold or is_extreme)
    
    return {
        "anomaly_score": float(mse),
        "threshold": anomaly_threshold,
        "is_anomaly": is_anomaly,
        "reconstructed": {
            "co2": float(reconstructed[0] * diff[0] + _data_min[0]),
            "temperature": float(reconstructed[1] * diff[1] + _data_min[1]),
            "humidity": float(reconstructed[2] * diff[2] + _data_min[2])
        }
    }

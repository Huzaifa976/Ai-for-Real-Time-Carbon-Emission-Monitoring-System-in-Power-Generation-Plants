import os
import numpy as np
import torch
torch.set_num_threads(1)
import torch.nn as nn
import torch.optim as optim
from database import get_historical_logs

# GAN Constants
NOISE_DIM = 16
DATA_DIM = 3  # [CO2, Temperature, Humidity]
HIDDEN_DIM = 32
WEIGHTS_PATH = os.path.join(os.path.dirname(__file__), "models", "gan_weights.pth")

class Generator(nn.Module):
    def __init__(self, noise_dim=NOISE_DIM, hidden_dim=HIDDEN_DIM, data_dim=DATA_DIM):
        super(Generator, self).__init__()
        self.net = nn.Sequential(
            nn.Linear(noise_dim, hidden_dim),
            nn.LeakyReLU(0.2),
            nn.Linear(hidden_dim, hidden_dim * 2),
            nn.LeakyReLU(0.2),
            nn.Linear(hidden_dim * 2, hidden_dim),
            nn.LeakyReLU(0.2),
            nn.Linear(hidden_dim, data_dim),
            nn.Tanh()  # Output in range [-1, 1]
        )
        
    def forward(self, z):
        return self.net(z)

class Discriminator(nn.Module):
    def __init__(self, data_dim=DATA_DIM, hidden_dim=HIDDEN_DIM):
        super(Discriminator, self).__init__()
        self.net = nn.Sequential(
            nn.Linear(data_dim, hidden_dim),
            nn.LeakyReLU(0.2),
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.LeakyReLU(0.2),
            nn.Linear(hidden_dim // 2, 1),
            nn.Sigmoid()  # Probability real vs fake
        )
        
    def forward(self, x):
        return self.net(x)

# Global variables
_generator = None
_data_min = None
_data_max = None

def get_real_data():
    """Fetch logs from MongoDB and normalize them to [-1, 1] range."""
    global _data_min, _data_max
    logs = get_historical_logs(200)
    if not logs or len(logs) < 10:
        # Fallback distribution
        data = np.random.normal(loc=[400.0, 25.0, 50.0], scale=[30.0, 3.0, 10.0], size=(100, 3))
    else:
        data = np.array([[log['co2'], log['temperature'], log['humidity']] for log in logs])
        
    _data_min = data.min(axis=0)
    _data_max = data.max(axis=0)
    
    diff = _data_max - _data_min
    diff[diff == 0] = 1e-5
    _data_max = _data_min + diff
    
    # Scale to [-1, 1]
    scaled_data = 2 * ((data - _data_min) / diff) - 1
    return torch.tensor(scaled_data, dtype=torch.float32)

def train_gan(epochs=150, batch_size=32):
    """Train GAN on the database logs."""
    global _generator
    os.makedirs(os.path.dirname(WEIGHTS_PATH), exist_ok=True)
    
    real_data = get_real_data()
    dataset_size = real_data.size(0)
    
    generator = Generator()
    discriminator = Discriminator()
    
    optimizer_g = optim.Adam(generator.parameters(), lr=0.002, betas=(0.5, 0.999))
    optimizer_d = optim.Adam(discriminator.parameters(), lr=0.002, betas=(0.5, 0.999))
    criterion = nn.BCELoss()
    
    for epoch in range(epochs):
        # 1. Train Discriminator
        discriminator.zero_grad()
        
        # Real loss
        outputs_real = discriminator(real_data)
        labels_real = torch.ones(dataset_size, 1)
        loss_d_real = criterion(outputs_real, labels_real)
        
        # Fake loss
        noise = torch.randn(dataset_size, NOISE_DIM)
        fake_data = generator(noise)
        outputs_fake = discriminator(fake_data.detach())
        labels_fake = torch.zeros(dataset_size, 1)
        loss_d_fake = criterion(outputs_fake, labels_fake)
        
        loss_d = loss_d_real + loss_d_fake
        loss_d.backward()
        optimizer_d.step()
        
        # 2. Train Generator
        generator.zero_grad()
        outputs_g = discriminator(fake_data)
        # Generator wants Discriminator to think fake is real
        loss_g = criterion(outputs_g, labels_real)
        loss_g.backward()
        optimizer_g.step()
        
    torch.save({
        'generator_state_dict': generator.state_dict(),
        'data_min': _data_min,
        'data_max': _data_max
    }, WEIGHTS_PATH)
    
    _generator = generator
    print(f"[GAN] Generator trained and saved to {WEIGHTS_PATH}")

def load_gan():
    """Load generator weights, or auto-train if missing."""
    global _generator, _data_min, _data_max
    if _generator is not None:
        return True
        
    if os.path.exists(WEIGHTS_PATH):
        try:
            checkpoint = torch.load(WEIGHTS_PATH)
            _generator = Generator()
            _generator.load_state_dict(checkpoint['generator_state_dict'])
            _generator.eval()
            _data_min = checkpoint['data_min']
            _data_max = checkpoint['data_max']
            print("[GAN] Generator loaded successfully.")
            return True
        except Exception as e:
            print(f"[GAN] Loading weights failed: {e}. Auto-retraining...")
            
    train_gan()
    return True

def generate_synthetic_data(num_samples=100):
    """Generate realistic synthetic sensor readings using the trained GAN."""
    load_gan()
    
    _generator.eval()
    with torch.no_grad():
        noise = torch.randn(num_samples, NOISE_DIM)
        generated_scaled = _generator(noise).numpy()
        
    # Invert the scale from [-1, 1] to the original ranges
    diff = _data_max - _data_min
    generated_original = ((generated_scaled + 1) / 2) * diff + _data_min
    
    # Post-process: clip values to physical limits to prevent extreme generation errors
    generated_original[:, 0] = np.clip(generated_original[:, 0], 300, 1500)  # CO2
    generated_original[:, 1] = np.clip(generated_original[:, 1], 15, 45)      # Temp
    generated_original[:, 2] = np.clip(generated_original[:, 2], 20, 95)      # Humidity
    
    # Round to 1 decimal place
    generated_original = np.round(generated_original, 1)
    
    # Return as list of dicts
    return [
        {
            "co2": float(row[0]),
            "temperature": float(row[1]),
            "humidity": float(row[2])
        }
        for row in generated_original
    ]

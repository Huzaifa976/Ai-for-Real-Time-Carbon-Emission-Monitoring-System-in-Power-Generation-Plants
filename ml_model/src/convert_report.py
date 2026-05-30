"""
Convert FYP Report to PDF using fpdf2.
Professional layout with tables, images, and proper formatting.
"""
from fpdf import FPDF
import os
import re

PLOTS_DIR = "/Users/mac/Desktop/FYP Model Training /plots"
OUTPUT_PDF = "/Users/mac/Desktop/FYP Model Training /FYP_Model_Report.pdf"


class ReportPDF(FPDF):
    def __init__(self):
        super().__init__()
        self.set_auto_page_break(auto=True, margin=20)

    def header(self):
        if self.page_no() > 1:
            self.set_font("Helvetica", "I", 8)
            self.set_text_color(100, 100, 100)
            self.cell(0, 10, "XGBoost CO2 Emission Prediction Model - FYP Report", align="C")
            self.ln(5)
            self.set_draw_color(26, 35, 126)
            self.line(10, 15, 200, 15)
            self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(100, 100, 100)
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", align="C")

    def section_title(self, title, level=1):
        self.ln(5)
        if level == 1:
            self.set_font("Helvetica", "B", 18)
            self.set_text_color(26, 35, 126)
            self.cell(0, 12, title, new_x="LMARGIN", new_y="NEXT")
            self.set_draw_color(26, 35, 126)
            self.line(10, self.get_y(), 200, self.get_y())
            self.ln(4)
        elif level == 2:
            self.set_font("Helvetica", "B", 14)
            self.set_text_color(40, 53, 147)
            self.cell(0, 10, title, new_x="LMARGIN", new_y="NEXT")
            self.set_draw_color(197, 202, 233)
            self.line(10, self.get_y(), 200, self.get_y())
            self.ln(3)
        else:
            self.set_font("Helvetica", "B", 12)
            self.set_text_color(57, 73, 171)
            self.cell(0, 8, title, new_x="LMARGIN", new_y="NEXT")
            self.ln(2)

    def body_text(self, text):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(30, 30, 30)
        self.multi_cell(0, 6, text)
        self.ln(2)

    def bold_text(self, text):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(30, 30, 30)
        self.multi_cell(0, 6, text)
        self.ln(2)

    def add_table(self, headers, rows, col_widths=None):
        if col_widths is None:
            col_widths = [190 / len(headers)] * len(headers)

        # Header
        self.set_font("Helvetica", "B", 9)
        self.set_fill_color(26, 35, 126)
        self.set_text_color(255, 255, 255)
        for i, h in enumerate(headers):
            self.cell(col_widths[i], 8, h, border=1, fill=True, align="C")
        self.ln()

        # Rows
        self.set_font("Helvetica", "", 9)
        self.set_text_color(30, 30, 30)
        for r_idx, row in enumerate(rows):
            if r_idx % 2 == 0:
                self.set_fill_color(245, 245, 245)
            else:
                self.set_fill_color(255, 255, 255)
            for i, cell in enumerate(row):
                self.cell(col_widths[i], 7, str(cell), border=1, fill=True, align="C")
            self.ln()
        self.ln(3)

    def add_image_centered(self, path, caption="", w=170):
        if os.path.exists(path):
            x = (210 - w) / 2
            self.image(path, x=x, w=w)
            if caption:
                self.set_font("Helvetica", "I", 8)
                self.set_text_color(100, 100, 100)
                self.cell(0, 5, caption, align="C", new_x="LMARGIN", new_y="NEXT")
            self.ln(5)

    def add_bullet(self, text):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(30, 30, 30)
        x = self.get_x()
        self.set_x(x + 5)
        self.cell(5, 6, "-")
        w = self.w - self.r_margin - self.get_x()
        self.multi_cell(w, 6, text)
        self.set_x(x)


def build_report():
    pdf = ReportPDF()
    pdf.alias_nb_pages()

    # ── COVER PAGE ──
    pdf.add_page()
    pdf.ln(50)
    pdf.set_font("Helvetica", "B", 28)
    pdf.set_text_color(26, 35, 126)
    pdf.cell(0, 15, "XGBoost-Based", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 15, "Carbon Emission", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 15, "Prediction Model", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(10)
    pdf.set_draw_color(26, 35, 126)
    pdf.line(50, pdf.get_y(), 160, pdf.get_y())
    pdf.ln(10)
    pdf.set_font("Helvetica", "", 14)
    pdf.set_text_color(80, 80, 80)
    pdf.cell(0, 10, "Final Year Project - Technical Report", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(20)
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 8, "Machine Learning Model for Real-Time CO2 Prediction", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, "using XGBoost Gradient Boosted Trees", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(30)
    pdf.set_font("Helvetica", "I", 10)
    pdf.set_text_color(120, 120, 120)
    pdf.cell(0, 8, "Date: April 2026", align="C", new_x="LMARGIN", new_y="NEXT")

    # ── ABSTRACT ──
    pdf.add_page()
    pdf.section_title("Abstract", 1)
    pdf.body_text(
        "This report presents the design, implementation, and evaluation of a machine learning model "
        "for predicting carbon dioxide (CO2) emission levels using real-time sensor data. The system employs "
        "an XGBoost (Extreme Gradient Boosting) regressor trained on 7 days of time-series data collected "
        "from a custom-built hardware sensor that measures CO2 concentration, humidity, and temperature. "
        "The model achieves an R2 score of 0.9499 on unseen future data (March 15, 2026), with a Mean "
        "Absolute Error of just 1.27 ppm. The trained model is designed to be integrated into a web-based "
        "dashboard for real-time prediction, risk analysis, and environmental alerts."
    )

    # ── 1. INTRODUCTION ──
    pdf.section_title("1. Introduction", 1)
    pdf.section_title("1.1 Background", 2)
    pdf.body_text(
        "Carbon dioxide is a key indicator of indoor and outdoor air quality. Elevated CO2 levels "
        "(above 1000 ppm) can cause headaches, fatigue, and reduced cognitive performance. Real-time "
        "monitoring and prediction of CO2 levels enables proactive ventilation control and environmental management."
    )
    pdf.section_title("1.2 Objective", 2)
    pdf.add_bullet("Collect real-time CO2, humidity, and temperature data using custom hardware")
    pdf.add_bullet("Train a machine learning model to predict future CO2 levels")
    pdf.add_bullet("Deploy the model in a web-based dashboard for real-time monitoring, prediction, and risk analysis")
    pdf.ln(3)
    pdf.section_title("1.3 Scope", 2)
    pdf.add_table(
        ["Component", "Description"],
        [
            ["Hardware", "Custom sensor: CO2 (ppm), Humidity (%), Temp ( degC) every ~36s"],
            ["Dataset", "14,670 readings across 7 days (March 9-15, 2026)"],
            ["Model", "XGBoost Regressor with 29 engineered features"],
            ["Output", "Real-time CO2 prediction + risk classification"],
        ],
        col_widths=[40, 150],
    )
    # ── 2. HARDWARE ARCHITECTURE ──
    pdf.add_page()
    pdf.section_title("2. Hardware Architecture", 1)
    pdf.section_title("2.1 System Components", 2)
    pdf.add_table(
        ["Component", "Model", "Function"],
        [
            ["Microcontroller", "Arduino Uno -> ESP-32", "Processing & data transmission"],
            ["Gas Sensor", "MQ-2", "CO2 detection (analog)"],
            ["Temp/Humidity", "DHT11", "Temperature & humidity (digital)"],
            ["Display", "OLED 0.96\" I2C", "Real-time on-device display"],
            ["Alert", "Piezo Buzzer", "Audible CO2 threshold alert"],
        ],
        col_widths=[38, 52, 100],
    )
    pdf.section_title("2.2 Data Flow", 2)
    pdf.add_bullet("MQ-2 reads analog CO2 concentration -> Arduino converts to ppm")
    pdf.add_bullet("DHT11 reads temperature (C) and humidity (%) digitally")
    pdf.add_bullet("Arduino/ESP-32 processes readings every ~36 seconds")
    pdf.add_bullet("OLED displays current CO2, temperature, and humidity on-device")
    pdf.add_bullet("Buzzer triggers when CO2 exceeds danger threshold")
    pdf.add_bullet("Data transmitted via USB Serial (Arduino) or WiFi HTTP (ESP-32) to dashboard")
    pdf.ln(3)
    pdf.section_title("2.3 Migration: Arduino Uno to ESP-32", 2)
    pdf.add_table(
        ["Feature", "Arduino Uno", "ESP-32"],
        [
            ["Connectivity", "USB Serial only", "Built-in WiFi + Bluetooth"],
            ["Processing", "16 MHz, 8-bit", "240 MHz, 32-bit dual-core"],
            ["Memory", "2 KB SRAM", "520 KB SRAM"],
            ["ADC Resolution", "10-bit (0-1023)", "12-bit (0-4095)"],
            ["Dashboard", "Requires PC relay", "Direct HTTP/WebSocket"],
        ],
        col_widths=[40, 75, 75],
    )
    pdf.body_text(
        "The migration to ESP-32 enables wireless real-time data transmission directly "
        "to the web dashboard without requiring a PC as an intermediary."
    )

    # ── 3. LITERATURE REVIEW ──
    pdf.section_title("3. Literature Review", 1)

    pdf.section_title("2.1 Time-Series Prediction Approaches", 2)
    pdf.add_table(
        ["Approach", "Pros", "Cons"],
        [
            ["ARIMA", "Simple, interpretable", "Assumes linearity"],
            ["LSTM", "Captures long-term dependencies", "Requires large datasets"],
            ["XGBoost", "Fast, handles tabular data", "Needs manual feature engineering"],
        ],
        col_widths=[35, 77, 78],
    )
    pdf.section_title("2.2 Why XGBoost Over LSTM", 2)
    pdf.body_text(
        "Initial experiments with LSTM on the same dataset produced an R2 of -7.25 (negative, indicating "
        "worse-than-mean predictions). This was due to insufficient data for deep learning (only ~1,000 samples), "
        "LSTM's need for large diverse datasets, and overfitting on small time-series data."
    )
    pdf.body_text(
        "XGBoost was selected because it works well on small-medium datasets (1,000-50,000 samples), has "
        "built-in regularization to prevent overfitting, handles tabular features natively, and offers "
        "faster training and inference."
    )

    # ── 3. DATASET ──
    pdf.add_page()
    pdf.section_title("3. Dataset", 1)
    pdf.section_title("3.1 Data Structure", 2)
    pdf.add_table(
        ["Column", "Type", "Range", "Description"],
        [
            ["Date", "String", "Mar 9-15", "Date of reading"],
            ["Time", "String", "00:00-23:59", "Time of reading"],
            ["CO2_Emission", "Integer", "175-720 ppm", "CO2 concentration"],
            ["Humidity", "String", "35%-75%", "Relative humidity"],
            ["Temperature", "Float", "24.8-41.0 degC", "Ambient temperature"],
        ],
        col_widths=[38, 25, 42, 85],
    )
    pdf.section_title("3.2 Dataset Statistics", 2)
    pdf.add_table(
        ["Metric", "Value"],
        [
            ["Total rows", "14,670"],
            ["Date range", "March 9-15, 2026 (7 days)"],
            ["Sampling interval", "~36 seconds"],
            ["CO2 mean", "~420 ppm"],
            ["CO2 standard deviation", "~130 ppm"],
            ["Missing values", "None"],
        ],
        col_widths=[80, 110],
    )
    pdf.section_title("3.3 Data Patterns", 2)
    pdf.add_bullet("Daytime (09:00-14:00): CO2 rises from ~400 to ~700 ppm")
    pdf.add_bullet("Afternoon (14:00-16:00): Sharp drop to ~200 ppm (ventilation)")
    pdf.add_bullet("Evening (16:00-20:00): Moderate levels ~350-420 ppm")
    pdf.add_bullet("Night: Baseline ~263 ppm")

    # ── 4. METHODOLOGY ──
    pdf.section_title("4. Methodology", 1)
    pdf.section_title("4.1 Pipeline Stages", 2)
    pdf.add_table(
        ["Stage", "Component", "Description"],
        [
            ["1", "Data Loading", "Parse CSV, combine date+time, clean humidity"],
            ["2", "Feature Engineering", "Generate 29 features from 3 raw inputs"],
            ["3", "Normalization", "MinMaxScaler to [0, 1] range"],
            ["4", "Data Splitting", "Date-based chronological split"],
            ["5", "Model Training", "XGBoost with early stopping"],
            ["6", "Evaluation", "MAE, RMSE, R2, MAPE metrics"],
            ["7", "Prediction", "Inference on new sensor data"],
        ],
        col_widths=[20, 50, 120],
    )

    # ── 5. FEATURE ENGINEERING ──
    pdf.add_page()
    pdf.section_title("5. Feature Engineering (29 Features)", 1)
    pdf.add_table(
        ["Category", "Count", "Features", "Purpose"],
        [
            ["Time", "5", "hour, minute, time_decimal, etc.", "Daily/weekly cycles"],
            ["Raw", "2", "Humidity, Temperature", "Environmental context"],
            ["CO2 Lags", "10", "CO2_lag_1 to CO2_lag_10", "Recent CO2 history"],
            ["Hum/Temp Lags", "4", "lag_1, lag_5 each", "Environmental trend"],
            ["Rolling Stats", "4", "mean_5/10, std_5/10", "Short-term trends"],
            ["Rate of Change", "4", "CO2_diff, Temp_diff, etc.", "Direction/speed"],
        ],
        col_widths=[35, 18, 75, 62],
    )
    pdf.body_text(
        "Since XGBoost cannot process sequential data like LSTM, temporal patterns are captured "
        "by converting time-series into tabular format using lagged values. Each row contains the "
        "current reading plus the previous 10 CO2 readings as separate columns, allowing XGBoost "
        "to 'see' recent history without needing recurrent architecture."
    )

    # ── 6. DATA SPLITTING ──
    pdf.section_title("6. Data Splitting Strategy", 1)
    pdf.bold_text("Date-Based Chronological Split (NO random shuffling):")
    pdf.add_table(
        ["Set", "Dates", "Samples", "Purpose"],
        [
            ["Train", "March 9-13", "11,289", "Model learns patterns"],
            ["Validation", "March 14", "2,445", "Early stopping & tuning"],
            ["Test", "March 15", "926", "Final unseen evaluation"],
        ],
        col_widths=[30, 40, 40, 80],
    )
    pdf.body_text(
        "Time-series data must never be randomly shuffled. The model trains on past data (Mar 9-13) "
        "and is tested on future data (Mar 15) to simulate real-world deployment. March 14 serves as "
        "validation for early stopping - if error stops improving for 50 rounds, training stops."
    )

    # ── 7. MODEL CONFIGURATION ──
    pdf.section_title("7. Model Configuration", 1)
    pdf.section_title("7.1 XGBoost Hyperparameters", 2)
    pdf.add_table(
        ["Parameter", "Value", "Purpose"],
        [
            ["n_estimators", "300", "Number of boosting trees"],
            ["max_depth", "3", "Shallow trees = less overfitting"],
            ["learning_rate", "0.05", "Step size per tree"],
            ["subsample", "0.7", "70% rows per tree (dropout)"],
            ["colsample_bytree", "0.7", "70% features per tree"],
            ["min_child_weight", "5", "Min samples per leaf"],
            ["gamma", "0.3", "Min split gain required"],
            ["reg_alpha", "0.5", "L1 regularization"],
            ["reg_lambda", "2.0", "L2 regularization"],
            ["early_stopping", "50", "Stop if no improvement"],
        ],
        col_widths=[45, 25, 120],
    )
    pdf.section_title("7.2 Anti-Overfitting Measures", 2)
    pdf.add_bullet("Shallow trees (max_depth=3): Limits model complexity")
    pdf.add_bullet("Row dropout (subsample=0.7): Each tree sees 70% of data")
    pdf.add_bullet("Feature dropout (colsample=0.7): Each tree uses 70% of features")
    pdf.add_bullet("L1 + L2 regularization: Penalizes unnecessary weights")
    pdf.add_bullet("Early stopping (patience=50): Stops when validation stops improving")
    pdf.add_bullet("Reduced features (29 vs 61): Lower feature-to-sample ratio")

    # ── 8. TRAINING RESULTS ──
    pdf.add_page()
    pdf.section_title("8. Training Results", 1)
    pdf.section_title("8.1 Training Progress", 2)
    pdf.add_image_centered(
        os.path.join(PLOTS_DIR, "training_curves.png"),
        "Figure 1: Training vs Validation RMSE across boosting rounds",
    )
    pdf.section_title("8.2 Final Metrics", 2)
    pdf.add_table(
        ["Metric", "Validation (Mar 14)", "Test (Mar 15)"],
        [
            ["MAE", "2.87 ppm", "1.27 ppm"],
            ["RMSE", "4.42 ppm", "1.58 ppm"],
            ["R2", "0.9990", "0.9499"],
            ["MAPE", "0.71%", "0.48%"],
        ],
        col_widths=[50, 70, 70],
    )
    pdf.body_text(
        "R2 = 0.9499 means the model explains 94.99% of CO2 variance on unseen future data. "
        "MAE = 1.27 ppm means predictions are off by only ~1 ppm on average. "
        "The Train/Val RMSE gap of 1.1x confirms no overfitting."
    )

    pdf.section_title("8.3 Predictions - Actual vs Predicted", 2)
    pdf.add_image_centered(
        os.path.join(PLOTS_DIR, "predictions.png"),
        "Figure 2: Actual vs Predicted CO2 on Test Set (March 15)",
    )

    pdf.section_title("8.4 Feature Importance", 2)
    pdf.add_image_centered(
        os.path.join(PLOTS_DIR, "feature_importance.png"),
        "Figure 3: Top Feature Importances",
    )

    # ── 9. MODEL EVOLUTION ──
    pdf.add_page()
    pdf.section_title("9. Model Evolution", 1)
    pdf.add_table(
        ["Iteration", "Model", "Dataset", "Test R2", "Test MAE"],
        [
            ["1", "LSTM", "1 day (1,107)", "-7.25", "56.81 ppm"],
            ["2", "XGBoost (overfitted)", "1 day (1,107)", "-2.77", "38.34 ppm"],
            ["3", "XGBoost (regularized)", "1 day (1,107)", "-1.89", "33.96 ppm"],
            ["4", "XGBoost (final)", "7 days (14,670)", "0.9499", "1.27 ppm"],
        ],
        col_widths=[28, 52, 45, 32, 33],
    )
    pdf.section_title("Key Lessons Learned", 2)
    pdf.add_bullet("LSTM requires large datasets: 1,107 samples is insufficient for deep learning")
    pdf.add_bullet("Feature count must match data size: 61 features with 753 samples caused overfitting")
    pdf.add_bullet("More data > model tuning: 1 to 7 days was the single most impactful change")
    pdf.add_bullet("Date-based splits prevent data leakage in time-series problems")

    # ── 10. VALIDATION ON NEW DATA ──
    pdf.section_title("10. Validation on New Data", 1)
    pdf.body_text(
        "To validate generalization, predictions were run on a completely separate dataset from "
        "March 8, 2026 (1,097 samples) - a date the model had never seen during training."
    )
    pdf.add_table(
        ["Metric", "Value"],
        [
            ["MAE", "5.49 ppm"],
            ["RMSE", "7.56 ppm"],
            ["R2", "0.9903"],
            ["MAPE", "1.29%"],
        ],
        col_widths=[80, 110],
    )
    pdf.add_image_centered(
        os.path.join(PLOTS_DIR, "new_data_predictions.png"),
        "Figure 4: Predictions on Unseen March 8 Data",
    )

    # ── 11. DASHBOARD INTEGRATION ──
    pdf.section_title("11. Dashboard Integration", 1)
    pdf.section_title("11.1 Risk Classification", 2)
    pdf.add_table(
        ["CO2 Level", "Risk Level", "Action"],
        [
            ["< 400 ppm", "Safe", "Normal - good air quality"],
            ["400-600 ppm", "Moderate", "Acceptable - monitor"],
            ["600-1000 ppm", "High", "Poor air - increase ventilation"],
            ["> 1000 ppm", "Dangerous", "Health risk - immediate action"],
        ],
        col_widths=[40, 40, 110],
    )
    pdf.section_title("11.2 Deployment Files", 2)
    pdf.add_table(
        ["File", "Size", "Purpose"],
        [
            ["best_model.json", "~500 KB", "Trained XGBoost model"],
            ["scaler.pkl", "~2 KB", "Feature normalization scaler"],
        ],
        col_widths=[50, 30, 110],
    )

    # ── 12. TECHNOLOGY STACK ──
    pdf.section_title("12. Technology Stack", 1)
    pdf.add_table(
        ["Component", "Technology"],
        [
            ["Language", "Python 3.9+"],
            ["ML Framework", "XGBoost 2.1.4"],
            ["Data Processing", "Pandas 2.0+, NumPy"],
            ["Normalization", "Scikit-learn MinMaxScaler"],
            ["Visualization", "Matplotlib"],
            ["Serialization", "JSON (model), Joblib (scaler)"],
        ],
        col_widths=[60, 130],
    )

    # ── 13. CONCLUSION ──
    pdf.add_page()
    pdf.section_title("13. Conclusion", 1)
    pdf.body_text(
        "This project successfully developed an XGBoost-based CO2 prediction model that predicts "
        "CO2 levels with 1.27 ppm MAE on unseen future data, achieves R2 = 0.9499 on test data "
        "and R2 = 0.9903 on cross-validation, uses 29 engineered features from just 3 raw sensor "
        "inputs, includes robust anti-overfitting measures, and is portable for dashboard deployment."
    )
    pdf.section_title("Key Achievements", 2)
    pdf.add_table(
        ["Achievement", "Evidence"],
        [
            ["Accurate predictions", "MAE = 1.27 ppm, MAPE = 0.48%"],
            ["No overfitting", "Train/Val RMSE gap = 1.1x"],
            ["Generalizes to unseen data", "R2 = 0.99 on March 8"],
            ["Proper methodology", "Date-based split, no leakage"],
            ["Iterative improvement", "R2: -7.25 to 0.9499"],
        ],
        col_widths=[60, 130],
    )
    pdf.section_title("Future Work", 2)
    pdf.add_bullet("Collect more data (1 month+) to capture seasonal variations")
    pdf.add_bullet("Multi-step prediction - forecast CO2 for next 30-60 minutes")
    pdf.add_bullet("Automated retraining as new data is collected")
    pdf.add_bullet("NOAA integration - display global CO2 as reference layer")
    pdf.add_bullet("Mobile alerts - push notifications when predicted CO2 exceeds thresholds")

    # ── REFERENCES ──
    pdf.ln(10)
    pdf.section_title("References", 1)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(30, 30, 30)
    refs = [
        "1. Chen, T., & Guestrin, C. (2016). XGBoost: A Scalable Tree Boosting System. Proceedings of the 22nd ACM SIGKDD.",
        "2. WHO Guidelines on Indoor Air Quality (CO2 thresholds).",
        "3. NOAA Global Monitoring Laboratory - CO2 Trends Data.",
        "4. Scikit-learn Documentation - MinMaxScaler, Evaluation Metrics.",
    ]
    for ref in refs:
        pdf.multi_cell(0, 5, ref)
        pdf.ln(1)

    # Save
    pdf.output(OUTPUT_PDF)
    print(f"[SUCCESS] PDF saved to: {OUTPUT_PDF}")
    print(f"[INFO] Total pages: {pdf.page_no()}")


if __name__ == "__main__":
    build_report()

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
import joblib
import os

class PredictiveEngine:
    def __init__(self, model_dir="models/analytics"):
        self.model_dir = model_dir
        os.makedirs(self.model_dir, exist_ok=True)
        self.models = {}

    def train_simple_linear(self, x, y, name="default_linear"):
        """Trains a linear model for quick numerical predictions."""
        print(f"📊 [PREDICTOR] Training {name}...")
        model = LinearRegression()
        model.fit(np.array(x).reshape(-1, 1), np.array(y))
        self.models[name] = model
        joblib.dump(model, os.path.join(self.model_dir, f"{name}.pkl"))
        return f"✅ Model {name} trained and persisted."

    def predict(self, x, model_name="default_linear"):
        """Predicts using a pre-trained model."""
        if model_name not in self.models:
            model_path = os.path.join(self.model_dir, f"{model_name}.pkl")
            if os.path.exists(model_path):
                self.models[model_name] = joblib.load(model_path)
            else:
                return None
        
        prediction = self.models[model_name].predict(np.array(x).reshape(-1, 1))
        return prediction.tolist()

    def orchestrate_data_task(self, task_description):
        """
        Senior Architect Logic: Decides if a task needs the LLM 
        or a dedicated ML script.
        """
        if any(kw in task_description.lower() for kw in ["predice", "tendencia", "proyecta", "regresión"]):
            return "ANALYSIS_REQUIRED: Predictor Engine should handle this numerical projection."
        return "LLM_HANDLE: Standard reasoning is sufficient."

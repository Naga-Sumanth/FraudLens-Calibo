# backend/app/services/model_loader.py

import pickle
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

BANKING_MODEL_PATH = (
    BASE_DIR
    / "ml_models"
    / "member_1"
    / "banking"
    / "banking_model.pkl"
)


def load_banking_model():
    """
    Load Banking XGBoost Model
    """

    print(f"[INFO] Loading model from: {BANKING_MODEL_PATH}")

    with open(BANKING_MODEL_PATH, "rb") as f:
        model = pickle.load(f)

    print("[SUCCESS] Banking model loaded successfully")

    return model
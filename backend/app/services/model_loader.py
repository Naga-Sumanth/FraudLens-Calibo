import os
import pickle


def load_fraudlens_model():

    current_dir = os.path.dirname(__file__)

    model_path = os.path.join(
        current_dir,
        "..",
        "ml_models",
        "fraudlens",
        "fraudlens_model.pkl"
    )

    model_path = os.path.abspath(model_path)

    print(f"[INFO] Loading model from: {model_path}")

    with open(model_path, "rb") as f:
        model = pickle.load(f)

    print("[SUCCESS] FraudLens model loaded successfully")

    return model
def inspect_model(model):

    print("\n===== MODEL INFORMATION =====")

    print("Container Type:", type(model))

    if isinstance(model, dict):

        print("\nKeys:")

        for key in model.keys():

            print("-", key)

        print("\nModel Object Type:")
        print(type(model["model"]))

        print("\nScaler Type:")
        print(type(model["scaler"]))

        print("\nModel Name:")
        print(model["model_name"])

    print("=============================\n")

def load_fraudlens_shap():

    current_dir = os.path.dirname(__file__)

    shap_path = os.path.join(
        current_dir,
        "..",
        "ml_models",
        "fraudlens",
        "fraudlens_shap.pkl"
    )

    shap_path = os.path.abspath(shap_path)

    print(f"[INFO] Loading SHAP from: {shap_path}")

    with open(shap_path, "rb") as f:
        shap_data = pickle.load(f)

    print("[SUCCESS] SHAP loaded")

    return shap_data
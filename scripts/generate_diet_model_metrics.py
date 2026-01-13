import os
import sys
import json
import joblib
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import OneHotEncoder
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split

# ----- Load and preprocess test data -----
def load_test_data(dataset_path="synthetic_diet_dataset.csv", encoder_path="goal_encoder.pkl"):
    df = pd.read_csv(dataset_path)
    df["meal_plan"] = df["meal_plan"].apply(json.loads)

    X = df[["goal", "recommended_calories"]]
    y = df[["protein_g", "fat_g", "carbs_g"]]

    encoder = joblib.load(encoder_path)
    X_encoded = encoder.transform(X[["goal"]])
    X_final = pd.concat([
        pd.DataFrame(X_encoded, columns=encoder.get_feature_names_out(["goal"])),
        X[["recommended_calories"]].reset_index(drop=True)
    ], axis=1)

    return train_test_split(X_final, y, test_size=0.2, random_state=42), encoder

# ----- Plotting functions -----
def plot_actual_vs_pred(y_true, y_pred, label, model_name):
    plt.figure(figsize=(6, 4))
    sns.scatterplot(x=y_true, y=y_pred, alpha=0.6)
    plt.plot([y_true.min(), y_true.max()], [y_true.min(), y_true.max()], 'r--')
    plt.xlabel(f"Actual {label}")
    plt.ylabel(f"Predicted {label}")
    plt.title(f"Actual vs Predicted: {label} ({model_name})")
    plt.tight_layout()
    plt.savefig(f"{model_name}_{label}_actual_vs_predicted.png")
    plt.close()

def plot_residuals(y_true, y_pred, label, model_name):
    residuals = y_true - y_pred
    plt.figure(figsize=(6, 4))
    sns.histplot(residuals, kde=True)
    plt.title(f"Residuals: {label} ({model_name})")
    plt.xlabel("Residual")
    plt.ylabel("Frequency")
    plt.tight_layout()
    plt.savefig(f"{model_name}_{label}_residuals.png")
    plt.close()

def plot_prediction_error(y_true, y_pred, label, model_name):
    errors = np.abs(y_true - y_pred)
    plt.figure(figsize=(6, 4))
    sns.histplot(errors, kde=True, color='orange')
    plt.title(f"Prediction Error: {label} ({model_name})")
    plt.xlabel("Absolute Error")
    plt.ylabel("Frequency")
    plt.tight_layout()
    plt.savefig(f"{model_name}_{label}_prediction_error.png")
    plt.close()

# ----- Evaluate and visualize -----
def evaluate_model(model_path, encoder_path):
    model_name = os.path.splitext(os.path.basename(model_path))[0]
    (X_train, X_test, y_train, y_test), encoder = load_test_data(encoder_path=encoder_path)
    model = joblib.load(model_path)
    y_pred = model.predict(X_test)

    # Convert to DataFrames for easy access
    y_test_df = pd.DataFrame(y_test, columns=["protein_g", "fat_g", "carbs_g"])
    y_pred_df = pd.DataFrame(y_pred, columns=["protein_g", "fat_g", "carbs_g"])

    print(f"\n📊 Evaluation for {model_name}")
    for label in y_test_df.columns:
        y_true = y_test_df[label].values
        y_p = y_pred_df[label].values
        mae = mean_absolute_error(y_true, y_p)
        r2 = r2_score(y_true, y_p)

        print(f"\n🔹 {label}")
        print(f"   MAE: {mae:.2f}")
        print(f"   R²:  {r2:.4f}")

        plot_actual_vs_pred(y_true, y_p, label, model_name)
        plot_residuals(y_true, y_p, label, model_name)
        plot_prediction_error(y_true, y_p, label, model_name)

    print(f"\n✅ All plots saved for {model_name}")

# ----- Main -----
if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python generate_diet_model_metrics.py diet_macros_model.pkl goal_encoder.pkl")
        sys.exit(1)

    model_path = sys.argv[1]
    encoder_path = sys.argv[2]

    evaluate_model(model_path, encoder_path)

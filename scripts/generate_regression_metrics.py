import os
import sys
import joblib
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

# ----- Load dataset -----
def load_data():
    df = pd.read_csv("calorie_dataset.csv")
    X = df[["age", "gender", "height_cm", "weight_kg", "activity_level"]]
    y = df["calorie_needs"]
    return train_test_split(X, y, test_size=0.2, random_state=42)

# ----- Plotting functions -----
def plot_actual_vs_pred(y_test, y_pred, model_name):
    plt.figure(figsize=(6, 4))
    sns.scatterplot(x=y_test, y=y_pred, alpha=0.7)
    plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--')
    plt.xlabel("Actual Calories")
    plt.ylabel("Predicted Calories")
    plt.title(f"Actual vs Predicted: {model_name}")
    plt.tight_layout()
    plt.savefig(f"{model_name}_actual_vs_predicted.png")
    plt.close()

def plot_residuals(y_test, y_pred, model_name):
    residuals = y_test - y_pred
    plt.figure(figsize=(6, 4))
    sns.histplot(residuals, kde=True)
    plt.title(f"Residuals Distribution: {model_name}")
    plt.xlabel("Residuals")
    plt.ylabel("Frequency")
    plt.tight_layout()
    plt.savefig(f"{model_name}_residuals.png")
    plt.close()

def plot_prediction_error(y_test, y_pred, model_name):
    errors = abs(y_test - y_pred)
    plt.figure(figsize=(6, 4))
    sns.histplot(errors, kde=True, color='orange')
    plt.title(f"Prediction Error: {model_name}")
    plt.xlabel("Absolute Error")
    plt.ylabel("Frequency")
    plt.tight_layout()
    plt.savefig(f"{model_name}_prediction_error.png")
    plt.close()

# ----- Evaluate and Plot -----
def evaluate_model(model_path, X_test, y_test):
    model = joblib.load(model_path)
    model_name = os.path.splitext(os.path.basename(model_path))[0]

    y_pred = model.predict(X_test)

    mae = mean_absolute_error(y_test, y_pred)
    mse = mean_squared_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)

    print(f"\n📊 Evaluation for {model_name}")
    print(f"  MAE: {mae:.2f}")
    print(f"  MSE: {mse:.2f}")
    print(f"  R²:  {r2:.4f}")

    plot_actual_vs_pred(y_test, y_pred, model_name)
    plot_residuals(y_test, y_pred, model_name)
    plot_prediction_error(y_test, y_pred, model_name)

    print(f"✅ Plots saved for {model_name}")

# ----- Main -----
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python generate_regression_metrics.py model1.pkl [model2.pkl model3.pkl ...]")
        sys.exit(1)

    model_paths = sys.argv[1:]

    X_train, X_test, y_train, y_test = load_data()

    for model_path in model_paths:
        evaluate_model(model_path, X_test, y_test)

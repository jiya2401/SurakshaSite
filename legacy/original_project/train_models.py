import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
import joblib
import os

# Create model directory if it doesn't exist
os.makedirs("model", exist_ok=True)

# Load data
df = pd.read_csv("data/simulation_data.csv")
X = df[["speed", "load", "temperature"]]
y = df["risk"]

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train Linear Regression
print("Training Linear Regression...")
lr_model = LinearRegression()
lr_model.fit(X_train, y_train)

# Train Decision Tree
print("Training Decision Tree...")
dt_model = DecisionTreeRegressor(random_state=42, max_depth=5)
dt_model.fit(X_train, y_train)

# Evaluate models
def evaluate_model(model, X_test, y_test, name):
    predictions = model.predict(X_test)
    mse = mean_squared_error(y_test, predictions)
    r2 = r2_score(y_test, predictions)
    return {"MSE": mse, "R²": r2, "Predictions": predictions}

lr_results = evaluate_model(lr_model, X_test, y_test, "Linear Regression")
dt_results = evaluate_model(dt_model, X_test, y_test, "Decision Tree")

# Print comparison
print("\n" + "="*50)
print("MODEL COMPARISON RESULTS")
print("="*50)
print(f"Linear Regression - MSE: {lr_results['MSE']:.4f}, R²: {lr_results['R²']:.4f}")
print(f"Decision Tree     - MSE: {dt_results['MSE']:.4f}, R²: {dt_results['R²']:.4f}")

# Determine better model
if lr_results['MSE'] < dt_results['MSE']:
    best_model = lr_model
    best_name = "Linear Regression"
    print(f"\n🏆 Linear Regression performs better (lower MSE)")
else:
    best_model = dt_model
    best_name = "Decision Tree"
    print(f"\n🏆 Decision Tree performs better (lower MSE)")

# Save both models
joblib.dump(lr_model, "model/linear_regression_model.pkl")
joblib.dump(dt_model, "model/decision_tree_model.pkl")
joblib.dump(best_model, "model/best_model.pkl")

print(f"\n✅ Models saved:")
print(f"   - Linear Regression: model/linear_regression_model.pkl")
print(f"   - Decision Tree: model/decision_tree_model.pkl")
print(f"   - Best Model ({best_name}): model/best_model.pkl")

# Feature importance for Decision Tree
if hasattr(dt_model, 'feature_importances_'):
    feature_importance = pd.DataFrame({
        'feature': X.columns,
        'importance': dt_model.feature_importances_
    }).sort_values('importance', ascending=False)
    print(f"\n🔍 Decision Tree Feature Importance:")
    print(feature_importance)
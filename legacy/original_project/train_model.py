import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error
import joblib

df = pd.read_csv("data/simulation_data.csv")

X = df[["speed", "load", "temperature"]]
y = df["risk"]

model = LinearRegression()
model.fit(X, y)

predictions = model.predict(X)
mse = mean_squared_error(y, predictions)

joblib.dump(model, "model/risk_model.pkl")

print("Model trained")
print("MSE:", mse)

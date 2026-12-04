import streamlit as st
import pandas as pd
import numpy as np
import joblib
import plotly.express as px
import plotly.graph_objects as go
from sklearn.metrics import mean_squared_error, r2_score

# Load data and models
@st.cache_data
def load_data():
    return pd.read_csv("data/simulation_data.csv")

@st.cache_resource
def load_models():
    lr_model = joblib.load("model/linear_regression_model.pkl")
    dt_model = joblib.load("model/decision_tree_model.pkl")
    best_model = joblib.load("model/best_model.pkl")
    return lr_model, dt_model, best_model

df = load_data()
lr_model, dt_model, best_model = load_models()

# Page configuration
st.set_page_config(page_title="Digital Twin AI Dashboard", page_icon="🤖", layout="wide")

# Title
st.title("🤖 Digital Twin AI Dashboard")
st.markdown("Real-time risk prediction for industrial equipment simulation")

# Sidebar
st.sidebar.header("⚙️ Controls")
model_choice = st.sidebar.selectbox(
    "Select Model",
    ["Linear Regression", "Decision Tree", "Best Model (Auto)"],
    index=2
)

# Input controls
st.sidebar.header("🔧 Input Parameters")
speed = st.sidebar.slider("Speed (RPM)", 10, 120, 60)
load = st.sidebar.slider("Load (%)", 0, 100, 50)
temperature = st.sidebar.slider("Temperature (°C)", 30, 120, 75)

# Main content
col1, col2 = st.columns([2, 1])

with col1:
    st.header("📊 Data Visualization")

    # Scatter plot
    fig_scatter = px.scatter_3d(
        df, x='speed', y='load', z='temperature',
        color='risk', size='risk',
        title="3D Risk Distribution",
        labels={'speed': 'Speed (RPM)', 'load': 'Load (%)', 'temperature': 'Temperature (°C)'}
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

    # Correlation heatmap
    st.subheader("Correlation Matrix")
    corr = df.corr()
    fig_heatmap = go.Figure(data=go.Heatmap(
        z=corr.values,
        x=corr.columns,
        y=corr.columns,
        colorscale='RdBu',
        zmid=0
    ))
    fig_heatmap.update_layout(title="Feature Correlations")
    st.plotly_chart(fig_heatmap, use_container_width=True)

with col2:
    st.header("🎯 Prediction")

    # Select model
    if model_choice == "Linear Regression":
        model = lr_model
    elif model_choice == "Decision Tree":
        model = dt_model
    else:
        model = best_model

    # Make prediction
    input_data = pd.DataFrame([[speed, load, temperature]],
                              columns=['speed', 'load', 'temperature'])
    prediction = model.predict(input_data)[0]

    # Display prediction
    st.metric("Predicted Risk", f"{prediction:.4f}")

    # Risk level indicator
    if prediction < 0.3:
        st.success("🟢 Low Risk")
    elif prediction < 0.7:
        st.warning("🟡 Medium Risk")
    else:
        st.error("🔴 High Risk")

    # Model comparison
    st.subheader("Model Performance")
    X = df[["speed", "load", "temperature"]]
    y = df["risk"]

    lr_pred = lr_model.predict(X)
    dt_pred = dt_model.predict(X)

    lr_mse = mean_squared_error(y, lr_pred)
    dt_mse = mean_squared_error(y, dt_pred)
    lr_r2 = r2_score(y, lr_pred)
    dt_r2 = r2_score(y, dt_pred)

    perf_df = pd.DataFrame({
        'Model': ['Linear Regression', 'Decision Tree'],
        'MSE': [lr_mse, dt_mse],
        'R²': [lr_r2, dt_r2]
    })
    st.dataframe(perf_df.style.highlight_min(axis=0, subset=['MSE']))

# Real-time simulation
st.header("🔄 Real-time Simulation")
col1, col2, col3 = st.columns(3)

# Generate random simulation data
if st.button("🎲 Generate Random Scenario"):
    random_speed = np.random.uniform(20, 100)
    random_load = np.random.uniform(10, 90)
    random_temp = np.random.uniform(50, 100)

    st.session_state.speed = random_speed
    st.session_state.load = random_load
    st.session_state.temperature = random_temp

    st.rerun()

# Display current values
with col1:
    current_speed = st.session_state.get('speed', speed)
    st.metric("Speed", f"{current_speed:.1f} RPM")

with col2:
    current_load = st.session_state.get('load', load)
    st.metric("Load", f"{current_load:.1f}%")

with col3:
    current_temp = st.session_state.get('temperature', temperature)
    st.metric("Temperature", f"{current_temp:.1f}°C")

# Footer
st.markdown("---")
st.markdown("Built with ❤️ using Streamlit, FastAPI, and scikit-learn")
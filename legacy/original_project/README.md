# 🤖 Digital Twin AI System

A comprehensive digital twin AI system for industrial equipment risk prediction with real-time simulation, multiple ML models, web dashboard, and Unity integration.

## 📁 Project Structure

```
digital_twin_ai/
├── generate_data.py      # Realistic simulation data generation
├── train_models.py       # Train and compare ML models
├── api.py               # FastAPI prediction service
├── dashboard.py         # Streamlit web dashboard
├── test_api.py          # API testing script
├── DigitalTwinAI.cs     # Unity C# integration
├── train_model.py       # Original training script
├── data/
│   └── simulation_data.csv
└── model/
    ├── linear_regression_model.pkl
    ├── decision_tree_model.pkl
    └── best_model.pkl
```

## 🚀 Quick Start

### 1. Generate Realistic Simulation Data
```bash
python generate_data.py
```

### 2. Train and Compare Models
```bash
python train_models.py
```

### 3. Start the API Server
```bash
python -m uvicorn api:app
```

### 4. Launch the Dashboard
```bash
streamlit run dashboard.py
```

### 5. Test the API
```bash
python test_api.py
```

## 🔧 Components

### 1. 🎲 Realistic Data Generation (`generate_data.py`)
- Generates 1000+ realistic simulation samples
- Models physical relationships between speed, load, and temperature
- Includes failure events and risk calculations
- **Risk Distribution:** Mean 0.42, Range 0.01-1.0

### 2. 🧠 Model Training (`train_models.py`)
- **Linear Regression:** MSE 0.0098, R² 0.7777 ⭐ Best
- **Decision Tree:** MSE 0.0123, R² 0.7190
- Feature importance: Temperature (67%) > Load (24%) > Speed (9%)

### 3. 🌐 FastAPI Service (`api.py`)
- RESTful prediction endpoint: `POST /predict`
- Automatic validation with Pydantic
- Interactive docs: `http://localhost:8000/docs`
- **Request:** `{"speed": 60, "load": 50, "temperature": 75}`
- **Response:** `{"prediction": 0.5, "status": "success"}`

### 4. 📊 Streamlit Dashboard (`dashboard.py`)
- 3D risk visualization
- Real-time prediction interface
- Model performance comparison
- Interactive parameter controls
- Risk level indicators (🟢🟡🔴)

### 5. 🎮 Unity Integration (`DigitalTwinAI.cs`)
- Real-time API communication
- Dynamic risk visualization
- Equipment parameter simulation
- Color-coded risk states

## 📡 API Usage

### Make a Prediction
```bash
curl -X POST "http://localhost:8000/predict" \
     -H "Content-Type: application/json" \
     -d '{"speed': 60, 'load': 50, 'temperature': 75}"
```

### Response
```json
{
  "prediction": 0.5000,
  "status": "success"
}
```

## 🎯 Risk Levels
- **🟢 Low Risk:** < 0.3
- **🟡 Medium Risk:** 0.3 - 0.7
- **🔴 High Risk:** > 0.7

## 🔄 Workflows

### Development Workflow
1. Generate data → Train models → Test API → Launch dashboard
2. Iterate on simulation logic and model parameters

### Production Workflow
1. Train models on real equipment data
2. Deploy API to cloud service
3. Integrate with SCADA/monitoring systems
4. Connect Unity visualization

### Unity Integration
1. Import `DigitalTwinAI.cs` into Unity project
2. Attach script to equipment GameObject
3. Configure API URL and UI elements
4. Run simulation with real-time risk updates

## 📈 Performance Metrics

| Model | MSE | R² | Status |
|-------|-----|----|--------|
| Linear Regression | 0.0098 | 0.7777 | 🏆 Best |
| Decision Tree | 0.0123 | 0.7190 | Good |

## 🛠️ Technologies Used

- **Data Science:** pandas, numpy, scikit-learn
- **Web API:** FastAPI, uvicorn, pydantic
- **Visualization:** Streamlit, plotly
- **Game Engine:** Unity (C#)
- **ML Models:** Linear Regression, Decision Tree

## 🎮 Unity Setup

1. Create new Unity project
2. Import TextMeshPro package
3. Add `DigitalTwinAI.cs` to equipment object
4. Configure API URL and UI references
5. Add material with shader that supports color changes

## 🚀 Future Enhancements

- [ ] Add more ML models (Random Forest, Neural Networks)
- [ ] Implement model retraining pipeline
- [ ] Add authentication and rate limiting
- [ ] Containerize with Docker
- [ ] Deploy to cloud (AWS Lambda, GCP Cloud Run)
- [ ] Add time-series forecasting
- [ ] Integrate with IoT sensors
- [ ] Add alerting system

---

**Built with ❤️ for Industrial Digital Twin Applications**
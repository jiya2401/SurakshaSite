using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Networking;
using System.Text;
using TMPro;

[System.Serializable]
public class PredictionRequest
{
    public float speed;
    public float load;
    public float temperature;
}

[System.Serializable]
public class PredictionResponse
{
    public float prediction;
    public string status;
}

public class DigitalTwinAI : MonoBehaviour
{
    [Header("API Settings")]
    public string apiUrl = "http://localhost:8000/predict";

    [Header("Equipment Parameters")]
    public float speed = 60f;
    public float load = 50f;
    public float temperature = 75f;

    [Header("UI Elements")]
    public TextMeshProUGUI riskText;
    public TextMeshProUGUI statusText;
    public Renderer equipmentRenderer;

    [Header("Risk Visualization")]
    public Color lowRiskColor = Color.green;
    public Color mediumRiskColor = Color.yellow;
    public Color highRiskColor = Color.red;

    private float currentRisk = 0f;
    private bool isRequesting = false;

    void Start()
    {
        StartCoroutine(GetPrediction());
    }

    void Update()
    {
        // Simulate equipment parameters changing over time
        speed += Mathf.Sin(Time.time * 0.5f) * 5f;
        load += Mathf.Sin(Time.time * 0.3f) * 2f;
        temperature += Mathf.Sin(Time.time * 0.7f) * 3f;

        // Clamp values to realistic ranges
        speed = Mathf.Clamp(speed, 10f, 120f);
        load = Mathf.Clamp(load, 0f, 100f);
        temperature = Mathf.Clamp(temperature, 30f, 120f);

        // Update risk visualization
        UpdateRiskVisualization();
    }

    public void RequestPrediction()
    {
        if (!isRequesting)
        {
            StartCoroutine(GetPrediction());
        }
    }

    private IEnumerator GetPrediction()
    {
        isRequesting = true;
        statusText.text = "Requesting prediction...";

        PredictionRequest requestData = new PredictionRequest
        {
            speed = speed,
            load = load,
            temperature = temperature
        };

        string jsonData = JsonUtility.ToJson(requestData);

        using (UnityWebRequest request = new UnityWebRequest(apiUrl, "POST"))
        {
            byte[] bodyRaw = Encoding.UTF8.GetBytes(jsonData);
            request.uploadHandler = new UploadHandlerRaw(bodyRaw);
            request.downloadHandler = new DownloadHandlerBuffer();
            request.SetRequestHeader("Content-Type", "application/json");

            yield return request.SendWebRequest();

            if (request.result == UnityWebRequest.Result.Success)
            {
                string responseText = request.downloadHandler.text;
                PredictionResponse response = JsonUtility.FromJson<PredictionResponse>(responseText);

                currentRisk = response.prediction;
                riskText.text = $"Risk: {currentRisk:F4}";
                statusText.text = "Prediction received";

                Debug.Log($"Prediction: {currentRisk}");
            }
            else
            {
                Debug.LogError($"API Error: {request.error}");
                statusText.text = $"Error: {request.error}";
                riskText.text = "Risk: N/A";
            }
        }

        isRequesting = false;
    }

    private void UpdateRiskVisualization()
    {
        Color riskColor;
        if (currentRisk < 0.3f)
        {
            riskColor = lowRiskColor;
        }
        else if (currentRisk < 0.7f)
        {
            riskColor = mediumRiskColor;
        }
        else
        {
            riskColor = highRiskColor;
        }

        if (equipmentRenderer != null)
        {
            equipmentRenderer.material.color = riskColor;
        }
    }

    // Method to manually set parameters (can be called from UI)
    public void SetParameters(float newSpeed, float newLoad, float newTemp)
    {
        speed = Mathf.Clamp(newSpeed, 10f, 120f);
        load = Mathf.Clamp(newLoad, 0f, 100f);
        temperature = Mathf.Clamp(newTemp, 30f, 120f);
    }
}
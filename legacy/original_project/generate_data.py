import numpy as np
import pandas as pd
import random

def generate_simulation_data(num_samples=1000):
    """
    Generate realistic simulation data for digital twin AI
    Based on industrial equipment simulation logic
    """
    data = []

    for _ in range(num_samples):
        # Base operating conditions
        base_speed = random.uniform(20, 100)  # RPM
        base_load = random.uniform(5, 95)     # Percentage
        base_temp = random.uniform(40, 100)   # Celsius

        # Add realistic variations and correlations
        # Higher speed tends to increase temperature
        speed_factor = (base_speed - 20) / 80
        temp_variation = random.gauss(0, 5) + speed_factor * 10

        # Higher load increases temperature and may affect speed
        load_factor = base_load / 100
        load_temp_effect = load_factor * 15
        speed_load_effect = random.gauss(0, 3) - load_factor * 5

        # Final values with constraints
        speed = max(10, min(120, base_speed + speed_load_effect))
        load = max(0, min(100, base_load + random.gauss(0, 2)))
        temperature = max(30, min(120, base_temp + temp_variation + load_temp_effect))

        # Risk calculation based on operating conditions
        # Risk increases with high temperature, high load, and extreme speeds
        temp_risk = max(0, (temperature - 70) / 50)  # Risk from temperature > 70°C
        load_risk = load / 100  # Higher load = higher risk
        speed_risk = abs(speed - 60) / 60  # Optimal speed around 60 RPM

        # Combined risk with some non-linear effects
        base_risk = (temp_risk * 0.4 + load_risk * 0.3 + speed_risk * 0.3)

        # Add random failure events (rare but possible)
        failure_event = random.random() < 0.02  # 2% chance
        if failure_event:
            base_risk += random.uniform(0.3, 0.8)

        # Add interaction effects
        interaction_risk = temp_risk * load_risk * 0.2
        total_risk = min(1.0, base_risk + interaction_risk)

        data.append({
            'speed': round(speed, 2),
            'load': round(load, 2),
            'temperature': round(temperature, 2),
            'risk': round(total_risk, 4)
        })

    return pd.DataFrame(data)

if __name__ == "__main__":
    # Generate and save simulation data
    df = generate_simulation_data(1000)
    df.to_csv("data/simulation_data.csv", index=False)
    print(f"Generated {len(df)} simulation samples")
    print("Sample data:")
    print(df.head())
    print("\nRisk distribution:")
    print(df['risk'].describe())
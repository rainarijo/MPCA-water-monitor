# =============================================
# generate_sample_data.py
# Run ONCE to create fake sensor data
# python generate_sample_data.py
# =============================================

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

print("Generating sample data...")
os.makedirs('data', exist_ok=True)

num  = 3 * 24 * 30
base = datetime(2025, 4, 1, 8, 0, 0)
timestamps = [base + timedelta(minutes=2 * i) for i in range(num)]

np.random.seed(42)
tank_levels, moistures, water_depths, temperatures, humidities = [], [], [], [], []
tank = 50.0

for t in timestamps:
    h = t.hour
    if h in [8, 9, 13, 14]:
        fill_rate = np.random.uniform(1.5, 3.0)
    elif h < 6 or h > 21:
        fill_rate = np.random.uniform(0, 0.2)
    else:
        fill_rate = np.random.uniform(0.3, 1.0)

    tank += fill_rate - 0.8
    tank  = np.clip(tank, 0, 100)

    water_depth = tank * 0.8 + np.random.uniform(-5, 5)
    water_depth = np.clip(water_depth, 0, 100)

    moisture = 1 if (tank > 90 and water_depth > 70) else (
               1 if np.random.random() < 0.015 else 0)

    temp = 26 + 4 * np.sin((h - 6) * np.pi / 12) + np.random.uniform(-0.5, 0.5)
    hum  = 60 + np.random.uniform(-5, 5)

    tank_levels.append(round(tank, 2))
    moistures.append(moisture)
    water_depths.append(round(water_depth, 2))
    temperatures.append(round(temp, 1))
    humidities.append(round(hum, 1))

df = pd.DataFrame({
    'timestamp':   timestamps,
    'tank_level':  tank_levels,
    'moisture':    moistures,
    'water_depth': water_depths,
    'temperature': temperatures,
    'humidity':    humidities
})

df.to_csv('data/sample_readings.csv', index=False)
print(f"Done! {len(df)} readings → data/sample_readings.csv")
print(f"Leak events: {df['moisture'].sum()}")
print("Now run: python START_HERE.py")

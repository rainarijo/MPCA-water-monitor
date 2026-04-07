# =============================================
# pattern_detector.py
# Analyses data, detects anomalies, predicts
# risky time slots, estimates water wasted
# =============================================

import pandas as pd
import numpy as np
from datetime import datetime
import os

REAL_DATA   = 'data/readings.csv'
SAMPLE_DATA = 'data/sample_readings.csv'
TANK_THRESHOLD  = 85.0
WATER_THRESHOLD = 70.0
MIN_SLOT_DATA   = 5

def get_data_file():
    if os.path.exists(REAL_DATA) and os.path.getsize(REAL_DATA) > 100:
        return REAL_DATA
    return SAMPLE_DATA

def load_data():
    path = get_data_file()
    if not os.path.exists(path):
        return None
    try:
        df = pd.read_csv(path, parse_dates=['timestamp'])
        if df.empty:
            return None
        df['hour']        = df['timestamp'].dt.hour
        df['minute_slot'] = (df['timestamp'].dt.minute // 10) * 10
        df['slot_label']  = (df['hour'].astype(str).str.zfill(2)
                             + ':' +
                             df['minute_slot'].astype(str).str.zfill(2))
        return df
    except Exception as e:
        print(f"Error: {e}")
        return None

def detect_current_anomaly(df):
    if df is None or len(df) < 2:
        return False, "Not enough data yet"
    recent    = df.tail(3)
    avg_tank  = recent['tank_level'].mean()
    avg_water = recent['water_depth'].mean()
    has_leak  = recent['moisture'].sum() > 0
    if has_leak:
        return True, "ACTIVE LEAK: Moisture detected on floor!"
    elif avg_tank > TANK_THRESHOLD and avg_water > WATER_THRESHOLD:
        return True, f"OVERFLOW RISK: Tank {avg_tank:.1f}%, Water {avg_water:.1f}%"
    elif avg_tank > TANK_THRESHOLD:
        return False, f"Tank nearly full ({avg_tank:.1f}%) — watching"
    else:
        return False, f"All clear. Tank: {avg_tank:.1f}%, Water: {avg_water:.1f}%"

def predict_risk_slots(df):
    if df is None or len(df) < MIN_SLOT_DATA:
        return []
    stats = df.groupby('slot_label').agg(
        avg_tank   = ('tank_level',  'mean'),
        avg_water  = ('water_depth', 'mean'),
        leak_count = ('moisture',    'sum'),
        n_readings = ('moisture',    'count')
    ).reset_index()
    stats = stats[stats['n_readings'] >= MIN_SLOT_DATA]
    stats['risk_score'] = (
        (stats['avg_tank']  > TANK_THRESHOLD).astype(int)  * 2 +
        (stats['avg_water'] > WATER_THRESHOLD).astype(int) * 2 +
        (stats['leak_count'] > 0).astype(int)              * 3
    )
    risky = stats[stats['risk_score'] >= 2].sort_values('risk_score', ascending=False)
    return [
        {
            'time_slot':  row['slot_label'],
            'risk_score': int(row['risk_score']),
            'avg_tank':   round(row['avg_tank'],  2),
            'avg_water':  round(row['avg_water'], 2),
            'past_leaks': int(row['leak_count'])
        }
        for _, row in risky.iterrows()
    ]

def estimate_water_wasted(df):
    if df is None or df.empty:
        return 0.0
    overflow    = df[(df['tank_level'] > TANK_THRESHOLD) & (df['water_depth'] > WATER_THRESHOLD)]
    ov_litres   = len(overflow) * 0.07
    leak_litres = df['moisture'].sum() * 0.5
    return round(ov_litres + leak_litres, 2)

def run_analysis():
    print("\n" + "=" * 50)
    print("  MPCA Water Monitor — Pattern Analysis")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)
    df = load_data()
    is_alert, msg = detect_current_anomaly(df)
    slots  = predict_risk_slots(df)
    wasted = estimate_water_wasted(df)
    print(f"\n[{'ALERT' if is_alert else 'OK'}] {msg}")
    print(f"\nPredicted risky slots:")
    if slots:
        for s in slots[:6]:
            print(f"  {s['time_slot']} | Risk: {s['risk_score']} | "
                  f"Tank: {s['avg_tank']}% | Past leaks: {s['past_leaks']}")
    else:
        print("  Need 2-3 days of data for predictions")
    print(f"\nWater wasted: {wasted} litres")
    if df is not None and not df.empty:
        print(f"\nSummary: {len(df)} readings | "
              f"{df['moisture'].sum()} leaks | "
              f"Avg tank: {df['tank_level'].mean():.1f}%")
    print("=" * 50)
    return df, is_alert, slots, wasted

if __name__ == "__main__":
    run_analysis()

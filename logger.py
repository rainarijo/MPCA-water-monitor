# =============================================
# logger.py
# Reads from Arduino, saves to data/readings.csv
# Run in Terminal 1 on demo day
# pip install pyserial pandas
# =============================================

import serial
import serial.tools.list_ports
import pandas as pd
import os, time
from datetime import datetime

OUTPUT_FILE = 'data/readings.csv'
BAUD_RATE   = 9600
HEADER      = ['timestamp','tank_level','moisture','water_depth','temperature','humidity']

def find_port():
    ports = list(serial.tools.list_ports.comports())
    for p in ports:
        if any(k in p.description for k in ['Arduino','CH340','USB Serial','USB-SERIAL']):
            print(f"Found Arduino on: {p.device}")
            return p.device
    print("\nCould not auto-detect. Available ports:")
    for i, p in enumerate(ports):
        print(f"  [{i}] {p.device} — {p.description}")
    if not ports:
        print("No ports found! Is Arduino plugged in via USB?")
        exit(1)
    idx = int(input("Enter number: "))
    return ports[idx].device

def setup_csv():
    os.makedirs('data', exist_ok=True)
    if not os.path.exists(OUTPUT_FILE):
        pd.DataFrame(columns=HEADER).to_csv(OUTPUT_FILE, index=False)
        print(f"Created: {OUTPUT_FILE}")
    else:
        print(f"Appending to: {OUTPUT_FILE}")

def parse(line):
    parts = line.strip().split(',')
    if len(parts) != 6:
        return None
    try:
        return {
            'timestamp':   datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'tank_level':  float(parts[1]),
            'moisture':    int(parts[2]),
            'water_depth': float(parts[3]),
            'temperature': float(parts[4]),
            'humidity':    float(parts[5])
        }
    except ValueError:
        return None

def main():
    print("=" * 50)
    print("  MPCA Water Monitor — Logger")
    print("  IMPORTANT: Close Arduino Serial Monitor first!")
    print("=" * 50)
    setup_csv()
    port = "COM6"

    try:
        ser = serial.Serial(port, BAUD_RATE, timeout=2)
        print(f"\nConnected! Logging to {OUTPUT_FILE}")
        print("Keep this window open. Press Ctrl+C to stop.\n")
        time.sleep(2)
        count = 0

        while True:
            if ser.in_waiting > 0:
                raw  = ser.readline().decode('utf-8', errors='ignore')
                data = parse(raw)
                if data:
                    pd.DataFrame([data]).to_csv(
                        OUTPUT_FILE, mode='a', header=False, index=False
                    )
                    count += 1
                    status = "!! LEAK ALERT !!" if data['moisture'] == 1 else "OK"
                    print(
                        f"[{data['timestamp']}] "
                        f"Tank: {data['tank_level']:.1f}% | "
                        f"Water: {data['water_depth']:.1f}% | "
                        f"Moisture: {data['moisture']} | "
                        f"Temp: {data['temperature']}C | "
                        f"{status}"
                    )

    except serial.SerialException as e:
        print(f"\nError: {e}")
        print("Make sure Arduino Serial Monitor is CLOSED before running this!")
    except KeyboardInterrupt:
        print(f"\nStopped. {count} readings saved.")
        if 'ser' in locals():
            ser.close()

if __name__ == "__main__":
    main()

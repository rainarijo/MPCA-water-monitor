# MPCA-water-monitor
Smart Campus Water Monitor
About the Project
This project is a real-time IoT-based water monitoring system built to reduce water wastage in educational institutions. It aligns with the United Nations Sustainable Development Goal 6 (Clean Water and Sanitation) by continuously tracking water tank levels, detecting overflow events and floor leaks, predicting high-risk time slots based on historical sensor patterns, and displaying all data on a live graphical dashboard. The system bridges embedded hardware running on an Arduino Uno R3 with a Python-based analytics and visualization layer on a host PC.
How It Works
Sensors connected to the Arduino measure tank fill level, water depth, floor moisture, ambient temperature, and humidity at regular intervals. The Arduino transmits this data as a comma-separated packet over USB Serial to a connected PC. A Python logger reads the serial stream and appends each reading to a CSV file. A pattern detection module then analyses this file to identify anomalies, score historical time slots by risk, and estimate the total volume of water wasted. A live Matplotlib dashboard visualizes all of this and refreshes automatically every three seconds.
Hardware Used
The system uses an Arduino Uno R3 as the microcontroller, two HC-SR04 ultrasonic sensors to measure tank fill level and water depth, a DHT22 sensor for ambient temperature and humidity logging, and a capacitive soil moisture sensor placed on the floor to detect physical leaks.
Software Requirements
Python 3.8 or later is required. The following packages are needed: pyserial, pandas, matplotlib, and numpy. These are installed automatically when you run START_HERE.py. The Arduino IDE is required to flash the sketch onto the board.
Getting Started
Clone or download this repository and open a terminal in the project folder. Run python START_HERE.py and follow the on-screen prompts. If you do not have an Arduino connected, choose Demo Mode to run the dashboard using pre-generated sample data. If your Arduino is connected and the sketch is already flashed, choose Live Mode to begin logging real sensor data. Make sure to close the Arduino Serial Monitor before starting Live Mode, as it will conflict with the logger.
Project Structure
START_HERE.py is the main entry point and handles dependency installation, data checks, and mode selection. logger.py reads data from the Arduino over Serial and saves it to a CSV file. pattern_detector.py analyses the saved data to detect anomalies, predict risky time slots, and estimate water wasted. dashboard.py renders the live graphical dashboard using Matplotlib. generate_sample_data.py creates three days of realistic simulated sensor data for use in Demo Mode.
Alert Logic
An overflow alert is raised when the average tank level across the last three readings exceeds 85 percent and the water depth simultaneously exceeds 70 percent. A leak alert is raised immediately if any of the last three readings shows the moisture sensor as wet. Predicted high-risk time slots are identified by grouping historical readings into ten-minute windows and scoring each window based on how often overflow conditions and past leaks have occurred during that period.
SDG 6 Alignment
This project directly contributes to SDG 6 by reducing preventable water loss through automated detection of overflow and leak events, enabling data-driven maintenance scheduling through predictive risk slot analysis, and providing quantitative waste estimates to support conservation decisions on campus.
Future Improvements
Planned enhancements include adding a solenoid valve for automatic tank shutoff, integrating SMS or push notifications for remote alerts, replacing the Arduino with an ESP32 for wireless data transmission, and incorporating a machine learning anomaly detection model once sufficient historical data has been collected.
License
This project was developed for academic purposes

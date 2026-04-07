# =============================================
# START_HERE.py
# Run this on demo day — does everything!
#
# HOW TO RUN (Windows):
#   1. Open Command Prompt
#   2. cd into this folder:
#      cd C:\path\to\mpca-final-v3\python
#   3. python START_HERE.py
# =============================================

import subprocess, sys, os, time

print("=" * 55)
print("  MPCA Smart Water Monitor — Startup")
print("=" * 55)

# Step 1: Install missing dependencies
print("\n[1/4] Checking dependencies...")
deps = {'serial':'pyserial', 'pandas':'pandas',
        'matplotlib':'matplotlib', 'numpy':'numpy'}
for imp, pkg in deps.items():
    try:
        __import__(imp)
    except ImportError:
        print(f"Installing {pkg}...")
        subprocess.run([sys.executable,'-m','pip','install', pkg], check=True)
print("Dependencies OK!")

# Step 2: Generate sample data if needed
print("\n[2/4] Checking data files...")
os.makedirs('data', exist_ok=True)
has_real   = os.path.exists('data/readings.csv') and os.path.getsize('data/readings.csv') > 100
has_sample = os.path.exists('data/sample_readings.csv')

if not has_real and not has_sample:
    print("No data found. Generating sample data...")
    import generate_sample_data
    print("Sample data ready!")
elif has_real:
    print("Live readings.csv found — dashboard will use real sensor data!")
else:
    print("Sample data found — dashboard will use sample_readings.csv")

# Step 3: Choose mode
print("\n[3/4] Choose mode:")
print("  [1] Demo mode   — dashboard only, no Arduino needed (sample data)")
print("  [2] Live mode   — Arduino connected, logger + dashboard")
print("  [3] Analysis    — print pattern analysis to terminal only")

choice = input("\nEnter 1, 2 or 3: ").strip()

if choice == '1':
    print("\n[4/4] Starting dashboard with sample data...")
    print("Close the window to exit.\n")
    import dashboard

elif choice == '2':
    print("\n[4/4] Starting logger in new window + dashboard...")
    print("MAKE SURE Arduino Serial Monitor is CLOSED first!\n")
    time.sleep(1)
    logger_path = os.path.join(os.getcwd(), 'logger.py')
    subprocess.Popen(
        f'start cmd /k python "{logger_path}"',
        shell=True
    )
    time.sleep(4)
    print("Logger started! Starting dashboard now...\n")
    import dashboard

elif choice == '3':
    print("\n[4/4] Running analysis...\n")
    from pattern_detector import run_analysis
    run_analysis()
    input("\nPress Enter to exit.")

else:
    print("Invalid choice. Run again and enter 1, 2 or 3.")
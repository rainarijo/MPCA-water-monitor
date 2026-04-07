# =============================================
# dashboard.py
# Live visual dashboard
# pip install matplotlib pandas numpy
# =============================================

import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.patches as mpatches
from matplotlib.animation import FuncAnimation
import pandas as pd
import numpy as np
from datetime import datetime
import sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pattern_detector import (
    load_data, detect_current_anomaly,
    predict_risk_slots, estimate_water_wasted
)

REFRESH_MS = 3000
C_OK    = '#2ecc71'
C_ALERT = '#e74c3c'
C_WARN  = '#f39c12'
C_BLUE  = '#3498db'
C_PURP  = '#9b59b6'
C_BG    = '#1a1a2e'
C_CARD  = '#16213e'
C_TEXT  = '#eaeaea'

def draw_status(ax, is_alert, message):
    ax.clear(); ax.set_facecolor(C_CARD)
    ax.set_xlim(0,1); ax.set_ylim(0,1); ax.axis('off')
    color = C_ALERT if is_alert else C_OK
    label = "ALERT" if is_alert else "ALL CLEAR"
    ax.add_patch(plt.Circle((0.5,0.58), 0.27, color=color))
    ax.text(0.5,0.58, label, ha='center', va='center',
            fontsize=9, fontweight='bold', color='white')
    msg = message[:38]+'...' if len(message)>38 else message
    ax.text(0.5,0.13, msg, ha='center', fontsize=7, color=C_TEXT)
    ax.set_title('System Status', color=C_TEXT, fontsize=9, pad=4)

def draw_waste(ax, litres):
    ax.clear(); ax.set_facecolor(C_CARD)
    ax.set_xlim(0,1); ax.set_ylim(0,1); ax.axis('off')
    ax.text(0.5,0.62, f"{litres:.1f}", ha='center',
            fontsize=30, fontweight='bold', color=C_WARN)
    ax.text(0.5,0.36, 'litres wasted', ha='center', fontsize=10, color=C_TEXT)
    ax.text(0.5,0.18, '(overflow + leaks)', ha='center', fontsize=7, color='gray')
    ax.set_title('Water Wasted', color=C_TEXT, fontsize=9, pad=4)

def draw_readings(ax, df):
    ax.clear(); ax.set_facecolor(C_CARD); ax.axis('off')
    ax.set_title('Latest Readings', color=C_TEXT, fontsize=9, pad=4)
    if df is None or df.empty:
        ax.text(0.5,0.5,'No data yet',ha='center',color='gray'); return
    r = df.iloc[-1]
    rows = [
        ('Tank level',  f"{r['tank_level']:.1f}%"),
        ('Water depth', f"{r['water_depth']:.1f}%"),
        ('Moisture',    'WET' if r['moisture']==1 else 'DRY'),
        ('Temperature', f"{r['temperature']:.1f} C"),
        ('Humidity',    f"{r['humidity']:.1f}%"),
    ]
    for i,(lbl,val) in enumerate(rows):
        y  = 0.82 - i*0.16
        vc = C_ALERT if (lbl=='Moisture' and val=='WET') else C_TEXT
        ax.text(0.05,y, lbl, fontsize=8, color='gray', va='center')
        ax.text(0.95,y, val, fontsize=8, color=vc,     va='center',
                ha='right', fontweight='bold')
        ax.axhline(y-0.06, color='#333355', lw=0.5, xmin=0.02, xmax=0.98)

def draw_chart(ax, df):
    ax.clear(); ax.set_facecolor(C_CARD)
    if df is None or df.empty:
        ax.text(0.5,0.5,'Waiting for data...',ha='center',color='gray'); return
    recent = df.tail(60)
    x = range(len(recent))
    ax.plot(x, recent['tank_level'],  color=C_BLUE, lw=1.5, label='Tank level %')
    ax.plot(x, recent['water_depth'], color=C_PURP, lw=1.5, ls='--', label='Water depth %')
    leaks = [i for i,v in enumerate(recent['moisture'].values) if v==1]
    if leaks:
        ax.scatter(leaks, [recent['tank_level'].iloc[i] for i in leaks],
                   color=C_ALERT, s=40, zorder=5, label='Leak')
    ax.axhline(85, color=C_WARN, lw=0.8, ls=':', alpha=0.7)
    ax.text(len(recent)-1, 86, 'alert threshold', fontsize=6, color=C_WARN, ha='right')
    ax.set_title('Tank Level & Water Depth (recent)', color=C_TEXT, fontsize=9, pad=4)
    ax.set_xlabel('Readings →', fontsize=7, color='gray')
    ax.tick_params(colors='gray', labelsize=7)
    ax.legend(fontsize=7, loc='upper left', facecolor=C_CARD, labelcolor=C_TEXT)
    for sp in ax.spines.values(): sp.set_edgecolor('#333355')

def draw_gauge(ax, df):
    ax.clear(); ax.set_facecolor(C_CARD)
    ax.set_xlim(-1.3,1.3); ax.set_ylim(-1.3,1.3)
    ax.set_aspect('equal'); ax.axis('off')
    ax.set_title('Tank Level', color=C_TEXT, fontsize=9, pad=4)
    level = df.iloc[-1]['tank_level'] if (df is not None and not df.empty) else 0
    theta_bg = np.linspace(np.pi, 2*np.pi, 100)
    ax.plot(np.cos(theta_bg), np.sin(theta_bg), color='#333355', lw=8)
    theta_f = np.linspace(np.pi, np.pi+(level/100)*np.pi, 100)
    fc = C_ALERT if level>85 else (C_WARN if level>70 else C_OK)
    ax.plot(np.cos(theta_f), np.sin(theta_f), color=fc, lw=8)
    angle = np.radians(180+(level/100)*180)
    ax.plot([0,0.7*np.cos(angle)],[0,0.7*np.sin(angle)], color='white', lw=2)
    ax.add_patch(plt.Circle((0,0), 0.07, color='white'))
    ax.text(0,-0.35, f'{level:.0f}%', ha='center', fontsize=16, fontweight='bold',
            color=C_ALERT if level>85 else C_TEXT)
    ax.text(-1.1,-1.1,'0%',  fontsize=7, color='gray')
    ax.text(0.75,-1.1,'100%',fontsize=7, color='gray')

def draw_predictions(ax, slots):
    ax.clear(); ax.set_facecolor(C_CARD)
    ax.set_title('Predicted high-risk time slots', color=C_TEXT, fontsize=9, pad=4)
    if not slots:
        ax.text(0.5,0.5,'Need 2-3 days of data for predictions',
                ha='center',va='center',color='gray',fontsize=9,
                transform=ax.transAxes)
        ax.axis('off'); return
    labels = [s['time_slot']  for s in slots[:8]]
    scores = [s['risk_score'] for s in slots[:8]]
    colors = [C_ALERT if s>=5 else C_WARN for s in scores]
    bars = ax.barh(labels, scores, color=colors, height=0.5)
    ax.set_xlabel('Risk score', fontsize=7, color='gray')
    ax.tick_params(colors='gray', labelsize=8)
    for bar,sc in zip(bars,scores):
        ax.text(bar.get_width()+0.05, bar.get_y()+bar.get_height()/2,
                str(sc), va='center', fontsize=7, color=C_TEXT)
    ax.legend(handles=[
        mpatches.Patch(color=C_ALERT, label='High risk'),
        mpatches.Patch(color=C_WARN,  label='Medium risk')
    ], fontsize=7, facecolor=C_CARD, labelcolor=C_TEXT, loc='lower right')
    for sp in ax.spines.values(): sp.set_edgecolor('#333355')

plt.style.use('dark_background')
fig = plt.figure(figsize=(14,8), facecolor=C_BG)
fig.suptitle('Smart Campus Water Monitor  |  SDG 6: Clean Water & Sanitation',
             fontsize=13, color=C_TEXT, fontweight='bold', y=0.98)
gs = gridspec.GridSpec(3,3, figure=fig,
                        hspace=0.45, wspace=0.35,
                        top=0.92, bottom=0.07, left=0.07, right=0.97)
ax_status   = fig.add_subplot(gs[0,0])
ax_waste    = fig.add_subplot(gs[0,1])
ax_readings = fig.add_subplot(gs[0,2])
ax_chart    = fig.add_subplot(gs[1,:2])
ax_gauge    = fig.add_subplot(gs[1,2])
ax_predict  = fig.add_subplot(gs[2,:])

def update(frame):
    df    = load_data()
    alert,msg = detect_current_anomaly(df)
    slots     = predict_risk_slots(df)
    wasted    = estimate_water_wasted(df)
    draw_status(ax_status, alert, msg)
    draw_waste(ax_waste, wasted)
    draw_readings(ax_readings, df)
    draw_chart(ax_chart, df)
    draw_gauge(ax_gauge, df)
    draw_predictions(ax_predict, slots)
    fig.texts = [t for t in fig.texts if 'Smart Campus' in t.get_text()]
    fig.text(0.97,0.01,
             f"Last updated: {datetime.now().strftime('%H:%M:%S')}",
             ha='right', fontsize=7, color='gray')

if __name__ == "__main__":
    if not os.path.exists('data/readings.csv') and not os.path.exists('data/sample_readings.csv'):
        print("No data! Run: python generate_sample_data.py first")
        sys.exit(1)
    src = "live data" if os.path.exists('data/readings.csv') else "sample data"
    print(f"Dashboard starting with {src}. Close window to exit.")
    ani = FuncAnimation(fig, update, interval=REFRESH_MS, cache_frame_data=False)
    plt.show()

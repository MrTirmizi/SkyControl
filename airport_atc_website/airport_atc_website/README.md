# SkyControl — Airport ATC Simulation Website

A local Flask website interface for the supplied Airport Runway & Air Traffic Control Python simulation.

## Features
- Dashboard counters for flights, waiting aircraft, landed aircraft, and active emergencies
- Runway occupancy and remaining-time display
- Flight registration with fuel and priority
- Priority queue and emergency escalation for waiting aircraft
- Manual one-minute simulation ticks and automatic run/pause controls
- Activity log and resettable demo scenario

## Run locally (Windows)
1. Install Python 3.10 or newer.
2. Extract this folder.
3. Open Command Prompt in this folder.
4. Run:
   ```bat
   py -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   py app.py
   ```
5. Open http://127.0.0.1:5000 in your browser.

## Run locally (macOS/Linux)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Then open http://127.0.0.1:5000.

The included `airport_atc.py` is the user's supplied simulation logic. The website adds a Flask API and browser dashboard around it. Simulation state is held in server memory and resets when the server restarts or Reset is clicked. The demo schedule loads sample flights at their scheduled simulation minutes.

**Important:** This is an educational simulation, not certified or suitable for real-world air traffic control.

## Visual preview
Open `preview.html` directly in a browser to view a static sample of the dashboard. The preview is for appearance only; use the Flask app for working controls and live simulation.

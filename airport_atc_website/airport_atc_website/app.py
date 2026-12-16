from flask import Flask, jsonify, render_template, request
from airport_atc import ControlTower, Flight, Priority

app = Flask(__name__)
tower = ControlTower()
scheduled = {
    1: [Flight('PK101', 60)],
    2: [Flight('EK202', 45), Flight('QR303', 50)],
    3: [Flight('PK404', 40, Priority.MEDICAL)],
    4: [Flight('VIP1', 55, Priority.VIP)],
    5: [Flight('TK505', 14)],
    6: [Flight('SV606', 8)],
    8: [Flight('BA707', 60)],
}

def snapshot():
    flights = []
    for f in tower.flights.values():
        flights.append({
            'id': f.flight_id, 'fuel': f.fuel, 'priority': f.priority.name,
            'status': f.status.value, 'arrival_tick': f.arrival_tick,
            'turnaround_left': f.turnaround_left
        })
    priority_order = {'MEDICAL': 1, 'LOW_FUEL': 2, 'VIP': 3, 'NORMAL': 4}
    flights.sort(key=lambda x: (x['status'] not in ('Waiting', 'Landing'), priority_order[x['priority']], x['id']))
    runway = tower.runway.occupant
    return {
        'clock': tower.clock,
        'flights': flights,
        'stats': {
            'total': len(flights),
            'waiting': sum(f['status'] == 'Waiting' for f in flights),
            'airborne_landing': sum(f['status'] == 'Landing' for f in flights),
            'landed': sum(f['status'] == 'Landed' for f in flights),
            'departed': sum(f['status'] == 'Departed' for f in flights),
            'emergencies': sum(f['priority'] != 'NORMAL' and f['status'] not in ('Departed', 'Diverted (fuel exhausted)') for f in flights),
            'diverted': sum(f['status'] == 'Diverted (fuel exhausted)' for f in flights),
        },
        'runway': {
            'available': tower.runway.available,
            'flight': runway.flight_id if runway else None,
            'operation': runway.status.value if runway else None,
            'remaining': tower.runway.busy_for
        },
        'landing_queue': [f.flight_id for f in sorted(tower.landing_queue)],
        'departure_queue': [f.flight_id for f in tower.departure_queue],
        'on_ground': [f.flight_id for f in tower.on_ground],
        'log': tower.log[-100:]
    }

@app.get('/')
def index():
    return render_template('index.html')

@app.get('/api/state')
def state():
    return jsonify(snapshot())

@app.post('/api/tick')
def tick():
    # Add arrivals scheduled for the next simulation minute, then advance one minute.
    next_tick = tower.clock + 1
    for flight in scheduled.pop(next_tick, []):
        tower.step_pre_arrival(flight)
    tower.step()
    return jsonify(snapshot())

@app.post('/api/run')
def run_ticks():
    data = request.get_json(silent=True) or {}
    count = max(1, min(int(data.get('ticks', 1)), 100))
    for _ in range(count):
        next_tick = tower.clock + 1
        for flight in scheduled.pop(next_tick, []):
            tower.step_pre_arrival(flight)
        tower.step()
    return jsonify(snapshot())

@app.post('/api/flight')
def add_flight():
    data = request.get_json(silent=True) or {}
    flight_id = str(data.get('flight_id', '')).strip().upper()
    try:
        fuel = int(data.get('fuel'))
        priority = Priority[str(data.get('priority', 'NORMAL')).upper()]
    except (ValueError, KeyError, TypeError):
        return jsonify({'error': 'Enter valid fuel minutes and priority.'}), 400
    if not flight_id or len(flight_id) > 12 or not flight_id.replace('-', '').isalnum():
        return jsonify({'error': 'Flight ID must be 1–12 letters/numbers (hyphens allowed).'}), 400
    if flight_id in tower.flights:
        return jsonify({'error': 'That flight ID already exists.'}), 400
    if not 1 <= fuel <= 600:
        return jsonify({'error': 'Fuel must be between 1 and 600 minutes.'}), 400
    tower.request_landing(Flight(flight_id, fuel, priority))
    return jsonify(snapshot())

@app.post('/api/emergency')
def emergency():
    data = request.get_json(silent=True) or {}
    flight_id = str(data.get('flight_id', '')).strip().upper()
    kind_name = str(data.get('kind', 'MEDICAL')).upper()
    if flight_id not in tower.flights:
        return jsonify({'error': 'Flight not found.'}), 404
    try:
        kind = Priority[kind_name]
    except KeyError:
        return jsonify({'error': 'Invalid emergency type.'}), 400
    flight = tower.flights[flight_id]
    if flight.status.name != 'WAITING':
        return jsonify({'error': 'Only flights waiting to land can be upgraded.'}), 400
    if kind >= flight.priority:
        return jsonify({'error': 'Choose a higher priority than the flight already has.'}), 400
    tower.declare_emergency(flight_id, kind)
    return jsonify(snapshot())

@app.post('/api/reset')
def reset():
    global tower, scheduled
    tower = ControlTower()
    scheduled = {
        1: [Flight('PK101', 60)], 2: [Flight('EK202', 45), Flight('QR303', 50)],
        3: [Flight('PK404', 40, Priority.MEDICAL)], 4: [Flight('VIP1', 55, Priority.VIP)],
        5: [Flight('TK505', 14)], 6: [Flight('SV606', 8)], 8: [Flight('BA707', 60)]
    }
    return jsonify(snapshot())

if __name__ == '__main__':
    app.run(debug=True)

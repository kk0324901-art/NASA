from flask import Flask, render_template, request, jsonify
import sqlite3
import requests
import os

app = Flask(__name__)

DATABASE = 'vegetation_monitor.db'
NASA_API_KEY = "4sUV4CpmmtAA78H6st6RWOInx7nofu3UhhogQUAk"

# Connect to SQLite DB and return connection
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

# Initialize DB and create table if not exists
def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS blooming_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            species TEXT NOT NULL,
            location TEXT NOT NULL,
            event_date TEXT NOT NULL,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            details TEXT
        )
    ''')
    conn.commit()
    conn.close()

# Home route serves main page
@app.route('/')
def index():
    return render_template('index.html')

# API route to fetch blooming events from DB
@app.route('/api/blooming_events', methods=['GET'])
def get_blooming_events():
    conn = get_db_connection()
    rows = conn.execute('SELECT * FROM blooming_events').fetchall()
    conn.close()
    events = [dict(row) for row in rows]
    return jsonify(events)

# API route to add new blooming event to DB
@app.route('/api/add_event', methods=['POST'])
def add_blooming_event():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No input data provided"}), 400

    # Validate required fields
    required = ['species', 'location', 'event_date', 'latitude', 'longitude']
    if any(field not in data or not data[field] for field in required):
        return jsonify({"error": "Missing required fields"}), 400

    conn = get_db_connection()
    conn.execute(
        '''
        INSERT INTO blooming_events (species, location, event_date, latitude, longitude, details)
        VALUES (?, ?, ?, ?, ?, ?)
        ''',
        (
            data['species'],
            data['location'],
            data['event_date'],
            data['latitude'],
            data['longitude'],
            data.get('details', '')
        )
    )
    conn.commit()
    conn.close()
    return jsonify({"message": "Blooming event added successfully"}), 201

# Example route fetching NASA imagery for given lat, lon, date (optional enhancement)
@app.route('/api/nasa_imagery', methods=['GET'])
def nasa_imagery():
    lat = request.args.get('lat')
    lon = request.args.get('lon')
    date = request.args.get('date')  # Format YYYY-MM-DD

    if not (lat and lon and date):
        return jsonify({"error": "Missing parameters"}), 400

    url = "https://api.nasa.gov/planetary/earth/imagery"
    params = {
        'lat': lat,
        'lon': lon,
        'date': date,
        'dim': 0.1,  # size of the image in degrees
        'api_key': NASA_API_KEY
    }
    response = requests.get(url, params=params)
    if response.status_code == 200:
        data = response.json()
        return jsonify(data)
    else:
        return jsonify({"error": "NASA API request failed", "status": response.status_code}), 500

if __name__ == '__main__':
    init_db()
    app.run(debug=True)

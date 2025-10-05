from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy
import sqlite3
import requests
import os

app = Flask(__name__)

# Configuration
app.secret_key = 'your_secret_key'  # Required for session handling
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///vegetation_monitor.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

NASA_API_KEY = "4sUV4CpmmtAA78H6st6RWOInx7nofu3UhhogQUAk"

# ---- User Model for Login/Signup ----
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

# ---- Manual DB connection for Bloom Events ----
def get_db_connection():
    conn = sqlite3.connect('vegetation_monitor.db')
    conn.row_factory = sqlite3.Row
    return conn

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

# ---- ROUTES ----

@app.route('/')
def index():
    if 'user' in session:
        return render_template('index.html')
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            session['user'] = username
            return redirect(url_for('index'))
        return "Invalid credentials. Try again."
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        hashed_pw = generate_password_hash(password)
        new_user = User(username=username, password=hashed_pw)
        db.session.add(new_user)
        db.session.commit()
        return redirect(url_for('login'))
    return render_template('signup.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))

@app.route('/api/blooming_events', methods=['GET'])
def get_blooming_events():
    conn = get_db_connection()
    rows = conn.execute('SELECT * FROM blooming_events').fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])

@app.route('/api/add_event', methods=['POST'])
def add_blooming_event():
    data = request.get_json()
    required = ['species', 'location', 'event_date', 'latitude', 'longitude']
    if any(field not in data for field in required):
        return jsonify({"error": "Missing required fields"}), 400

    conn = get_db_connection()
    conn.execute('''
        INSERT INTO blooming_events (species, location, event_date, latitude, longitude, details)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (
        data['species'],
        data['location'],
        data['event_date'],
        data['latitude'],
        data['longitude'],
        data.get('details', '')
    ))
    conn.commit()
    conn.close()
    return jsonify({"message": "Blooming event added successfully"}), 201

@app.route('/api/nasa_imagery', methods=['GET'])
def nasa_imagery():
    lat = request.args.get('lat')
    lon = request.args.get('lon')
    date = request.args.get('date')

    if not (lat and lon and date):
        return jsonify({"error": "Missing parameters"}), 400

    url = "https://api.nasa.gov/planetary/earth/imagery"
    params = {'lat': lat, 'lon': lon, 'date': date, 'dim': 0.1, 'api_key': NASA_API_KEY}
    response = requests.get(url, params=params)
    if response.status_code == 200:
        return jsonify(response.json())
    else:
        return jsonify({"error": "NASA API request failed", "status": response.status_code}), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        init_db()
    app.run(debug=True)

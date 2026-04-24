from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import os
from datetime import timedelta
import multiprocessing
import requests
from datetime import datetime

app = Flask(__name__, template_folder='Frontend')
app.config['SECRET_KEY'] = 'your-secret-key-change-this'
app.config['GOOGLE_CLIENT_ID'] = 'your_client_id'
app.config['GOOGLE_CLIENT_SECRET'] = 'your_client_secret'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///smartmirror.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=7)

# API Keys (Add your keys here)
app.config['OPENWEATHER_API_KEY'] = '953f5f6902a63e455db6c38acad91928'
app.config['NEWS_API_KEY'] = '9c4491e451b942ccb12d822735eebcc2'

db = SQLAlchemy(app)

# User Model
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    location = db.Column(db.String(100), default='London')
    
    def __repr__(self):
        return f'<User {self.username}>'

# Create database tables
with app.app_context():
    db.create_all()

# Mirror process functions
def startMirror():
    print("Smart Mirror is running")
    from main import start
    start()

def listenHotWord():
    print("Hotword detection is running")
    from Backend.features import hotword
    hotword()

# Routes
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/signup', methods=['POST'])
def signup():
    try:
        data = request.get_json()
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        
        if not username or not email or not password:
            return jsonify({'success': False, 'message': 'All fields are required'})
        
        if len(password) < 6:
            return jsonify({'success': False, 'message': 'Password must be at least 6 characters'})
        
        if User.query.filter_by(username=username).first():
            return jsonify({'success': False, 'message': 'Username already exists'})
        
        if User.query.filter_by(email=email).first():
            return jsonify({'success': False, 'message': 'Email already registered'})
        
        hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
        new_user = User(username=username, email=email, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Account created successfully'})
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'success': False, 'message': 'Username and password required'})
        
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password, password):
            session.permanent = True
            session['user_id'] = user.id
            session['username'] = user.username
            return jsonify({'success': True, 'message': 'Login successful'})
        else:
            return jsonify({'success': False, 'message': 'Invalid username or password'})
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    return render_template('dashboard.html', username=session.get('username'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/start-mirror')
def start_mirror():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    p1 = multiprocessing.Process(target=startMirror)
    p2 = multiprocessing.Process(target=listenHotWord)
    p1.start()
    p2.start()
    
    return jsonify({'success': True, 'message': 'Smart Mirror started successfully'})

# API Routes for Weather, News, and Calendar
@app.route('/api/weather')
def get_weather():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    try:
        user = User.query.get(session['user_id'])
        city = request.args.get('city', user.location)
        api_key = app.config['OPENWEATHER_API_KEY']
        
        # Current Weather
        url = f'http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric'
        response = requests.get(url)
        current_weather = response.json()
        
        # 5-day Forecast
        forecast_url = f'http://api.openweathermap.org/data/2.5/forecast?q={city}&appid={api_key}&units=metric'
        forecast_response = requests.get(forecast_url)
        forecast_data = forecast_response.json()
        
        return jsonify({
            'success': True,
            'current': current_weather,
            'forecast': forecast_data
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/news')
def get_news():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    try:
        api_key = app.config['NEWS_API_KEY']
        category = request.args.get('category', 'general')
        country = request.args.get('country', 'us')
        
        url = f'https://newsapi.org/v2/top-headlines?country={country}&category={category}&apiKey={api_key}'
        response = requests.get(url)
        news_data = response.json()
        
        return jsonify({
            'success': True,
            'articles': news_data.get('articles', [])[:10]
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/calendar')
def get_calendar():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    try:
        # Load credentials from session or database
        creds = None
        # Implement OAuth2 flow for user authentication
        
        service = build('calendar', 'v3', credentials=creds)
        
        # Get today's events
        now = datetime.utcnow().isoformat() + 'Z'
        events_result = service.events().list(
            calendarId='primary',
            timeMin=now,
            maxResults=10,
            singleEvents=True,
            orderBy='startTime'
        ).execute()
        
        events = events_result.get('items', [])
        
        formatted_events = []
        for event in events:
            start = event['start'].get('dateTime', event['start'].get('date'))
            formatted_events.append({
                'title': event['summary'],
                'time': start,
                'date': start
            })
        
        return jsonify({
            'success': True,
            'events': formatted_events
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
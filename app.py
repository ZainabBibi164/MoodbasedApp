from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, User, Mood
from datetime import datetime, timedelta, timezone
from collections import Counter
import os
from dotenv import load_dotenv
from chatterbot import ChatBot
from chatterbot.trainers import ChatterBotCorpusTrainer
import requests
import logging
import random

from dotenv import load_dotenv
from chatterbot.trainers import ListTrainer

import spacy
load_dotenv()




# Initialize ChatterBot
chatbot = ChatBot(
    'MoodBot',
    storage_adapter='chatterbot.storage.SQLStorageAdapter',
    database_uri='sqlite:///instance/chatterbot.sqlite3'
)

# Train it with basic English corpus
trainer = ChatterBotCorpusTrainer(chatbot)
trainer.train('chatterbot.corpus.english')
nlp = spacy.load("en_core_web_sm")
print("spaCy model loaded successfully!")
trainer = ListTrainer(chatbot)

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', os.urandom(24).hex())
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(os.path.abspath(os.path.dirname(__file__)), "instance", "mood.db")}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

os.makedirs(os.path.join(os.path.abspath(os.path.dirname(__file__)), 'instance'), exist_ok=True)
with app.app_context():
    db.create_all()
MOOD_QUOTES = {
    'happy.png': [
        "Keep smiling! 😄 Happiness looks good on you.",
        "Yay! Your joy is contagious!",
        "Life is brighter with your smile!"
    ],
    'sad.png': [
        "It’s okay to feel sad. Tomorrow will be better 🌦️",
        "Even clouds have silver linings. Hang in there!",
        "Sadness is temporary, you are stronger than you think."
    ],
    'stressed.png': [
        "Take a deep breath. You got this! 🧘",
        "Stress doesn’t last forever. Pause, relax, breathe.",
        "Small steps help conquer big stress."
    ],
    'calm.png': [
        "Stay serene. Your peace is powerful ✨",
        "Calm waters run deep. Enjoy the moment.",
        "Keep embracing the calmness within you."
    ],
    'anxious.png': [
        "It’s okay to feel anxious. You’re doing your best 🫂",
        "One step at a time. You are not alone.",
        "Breathe. You are capable of handling this."
    ],
    'excited.png': [
        "Woohoo! Channel your excitement! 🎉",
        "Such energy! Make something amazing happen today!",
        "Your excitement is inspiring! Keep it up!"
    ]
}

MOOD_ICONS = ['happy.png', 'sad.png', 'stressed.png', 'calm.png', 'anxious.png', 'excited.png']
MOOD_EMOJIS = {
    'happy.png': 'Smile', 'sad.png': 'Sad', 'stressed.png': 'Stressed',
    'calm.png': 'Calm', 'anxious.png': 'Anxious', 'excited.png': 'Excited'
}
MOOD_COLORS = {
    'happy.png': '#fefcbf', 'sad.png': '#dbeafe', 'stressed.png': '#fee2e2',
    'calm.png': '#b5e4d7', 'anxious.png': '#d6bcfa', 'excited.png': '#ffdac1'
}
MOOD_SCORES = {'happy.png': 5, 'sad.png': 1, 'stressed.png': 2, 'calm.png': 4, 'anxious.png': 2, 'excited.png': 5}

def get_user_moods(user_id, days=None):
    query = db.session.query(Mood).filter_by(user_id=user_id).order_by(Mood.date.desc())
    if days:
        cutoff = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=days)
        query = query.filter(Mood.date >= cutoff)
    return query.all()

def calculate_streak(user, mood_icon):
    moods = sorted([m for m in user.moods if m.mood_icon == mood_icon], key=lambda m: m.date, reverse=True)
    streak = 0
    for mood in moods:
        if (datetime.now(timezone.utc).replace(tzinfo=None) - mood.date).days <= streak:
            streak += 1
        else:
            break
    return streak

@app.route('/seed')
def seed():
    if not db.session.query(User).first():
        user = User(username='testuser')
        user.set_password('password')
        db.session.add(user)
        db.session.commit()
        dates = [datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=i) for i in range(10)]
        for i, date in enumerate(dates):
            mood = Mood(
                user_id=user.id,
                date=date,
                mood_icon=MOOD_ICONS[i % len(MOOD_ICONS)],
                note=f'Sample note {i}',
                is_public=(i % 2 == 0)
            )
            db.session.add(mood)
        db.session.commit()
        flash('Seeded test data!')
    return redirect(url_for('login'))

@app.route('/')
def index():
    return redirect(url_for('dashboard'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if db.session.query(User).filter_by(username=username).first():
            flash('Username already exists')
            return render_template('register.html')
        user = User(username=username)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash('Registered successfully')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = db.session.query(User).filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Invalid username or password')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/log', methods=['GET', 'POST'])
@login_required
def log():
    if request.method == 'POST':
        mood_icon = request.form['mood_icon']
        note = request.form.get('note', '')
        is_public = 'is_public' in request.form

        if mood_icon in MOOD_ICONS:
            mood = Mood(
                user_id=current_user.id,
                mood_icon=mood_icon,
                note=note,
                is_public=is_public
            )
            db.session.add(mood)
            current_user.current_mood = mood_icon
            db.session.commit()

            if mood_icon == 'happy.png':
                happy_streak = calculate_streak(current_user, 'happy.png')
                if happy_streak >= 7 and 'Happy Streak Hero' not in current_user.get_badges():
                    current_user.add_badge('Happy Streak Hero')
                    flash('New Badge: Happy Streak Hero!')

            flash('Mood logged successfully!')
            return redirect(url_for('dashboard'))

    return render_template('log.html', mood_icons=MOOD_ICONS, MOOD_EMOJIS=MOOD_EMOJIS)

@app.route('/dashboard')
@login_required
def dashboard():
    moods = get_user_moods(current_user.id, days=30)
    timeline = [{
        'id': m.id,
        'date': m.date,
        'weekday': m.date.strftime('%A'),
        'full_date': m.date.strftime('%B %d, %Y'),
        'icon': m.mood_icon,
        'emoji': MOOD_EMOJIS[m.mood_icon],
        'color': MOOD_COLORS[m.mood_icon],
        'note': m.note
    } for m in moods]

    today = datetime.now(timezone.utc).replace(tzinfo=None)
    year, month = today.year, today.month
    cal_start = datetime(year, month, 1)
    cal_end = (cal_start + timedelta(days=31)).replace(day=1) - timedelta(days=1)
    cal_moods = get_user_moods(current_user.id)
    cal_dict = {
        m.date.date(): {'icon': m.mood_icon, 'color': MOOD_COLORS[m.mood_icon]}
        for m in cal_moods if cal_start <= m.date <= cal_end
    }

    calendar_days = []
    current = cal_start
    while current <= cal_end:
        calendar_days.append(current.date())
        current += timedelta(days=1)

    badges = current_user.get_badges()
    weekly_moods = get_user_moods(current_user.id, days=7)
    if len(set(m.mood_icon for m in weekly_moods)) >= 5 and 'Mood Explorer' not in badges:
        current_user.add_badge('Mood Explorer')
        db.session.commit()
        flash('New Badge: Mood Explorer!')

    return render_template(
        'dashboard.html',
        timeline=timeline,
        calendar_days=calendar_days,
        cal_dict=cal_dict,
        badges=badges,
        today=today.date(),
        MOOD_EMOJIS=MOOD_EMOJIS,
        csrf_token=app.config['SECRET_KEY']
    )

@app.route('/calendar_detail/<int:year>/<int:month>/<int:day>')
@login_required
def calendar_detail(year, month, day):
    date = datetime(year, month, day)
    mood = db.session.query(Mood).filter(
        Mood.user_id == current_user.id,
        db.func.date(Mood.date) == date.date()
    ).first()
    if mood:
        return jsonify({
            'emoji': MOOD_EMOJIS[mood.mood_icon],
            'note': mood.note or 'No note',
            'full_date': date.strftime('%B %d, %Y')
        })
    return jsonify({'error': 'No mood logged'})

@app.route('/analytics')
@login_required
def analytics():
    moods = get_user_moods(current_user.id)
    this_month = datetime.now(timezone.utc).replace(day=1, tzinfo=None)
    month_moods = [m.mood_icon for m in moods if m.date >= this_month]
    most_common = Counter(month_moods).most_common(1)[0] if month_moods else None

    happy_streak = calculate_streak(current_user, 'happy.png')
    streak_celebration = f'Happy streak: {happy_streak} days!' if happy_streak >= 3 else None

    frequency = dict(Counter(m.mood_icon for m in moods))
    freq_labels = list(frequency.keys())
    freq_data = list(frequency.values())
    has_freq_data = bool(freq_data)

    week_start = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(weeks=1)
    weekly_moods = [m for m in moods if m.date >= week_start]
    trend_days = []
    trend_scores = []
    current = week_start.date()
    while current <= datetime.now(timezone.utc).replace(tzinfo=None).date():
        day_moods = [MOOD_SCORES[m.mood_icon] for m in weekly_moods if m.date.date() == current]
        avg_score = sum(day_moods) / len(day_moods) if day_moods else 0
        trend_days.append(current.strftime('%Y-%m-%d'))
        trend_scores.append(avg_score)
        current += timedelta(days=1)

    trend_pairs = list(zip(trend_days, trend_scores))

    return render_template(
        'analytics.html',
        most_common=most_common,
        happy_streak=happy_streak,
        streak_celebration=streak_celebration,
        freq_labels=freq_labels,
        freq_data=freq_data,
        has_freq_data=has_freq_data,
        trend_days=trend_days,
        trend_scores=trend_scores,
        trend_pairs=trend_pairs,
        has_trend_data=bool(trend_scores and any(s > 0 for s in trend_scores)),
        MOOD_EMOJIS=MOOD_EMOJIS,
        MOOD_COLORS=MOOD_COLORS
    )

@app.route('/feed')
def feed():
    public_moods = db.session.query(Mood).join(User).filter(Mood.is_public==True).order_by(Mood.date.desc()).limit(50).all()
    feed_items = [{
        'username': m.user.username,
        'date': m.date.strftime('%B %d, %Y'),
        'emoji': MOOD_EMOJIS[m.mood_icon],
        'note': (m.note[:50] + '...') if m.note and len(m.note) > 50 else m.note or ''
    } for m in public_moods]
    return render_template('feed.html', feed_items=feed_items)

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        current_user.share_streak = 'share_streak' in request.form
        current_user.avatar_type = request.form.get('avatar_type', 'male')
        current_user.share_profile = 'share_profile' in request.form
        db.session.commit()
        flash('Profile updated!')
        return redirect(url_for('profile'))

    happy_streak = calculate_streak(current_user, 'happy.png')
    return render_template('profile.html', happy_streak=happy_streak, badges=current_user.get_badges(),
                           share_streak=current_user.share_streak, avatar_type=current_user.avatar_type,
                           share_profile=current_user.share_profile, current_mood=current_user.current_mood,
                           MOOD_EMOJIS=MOOD_EMOJIS)

@app.route('/public_streaks')
def public_streaks():
    sharing_users = db.session.query(User).filter(User.share_streak == True).all()
    public_streaks = [{
        'username': user.username,
        'streak': calculate_streak(user, 'happy.png'),
        'emoji': MOOD_EMOJIS['happy.png']
    } for user in sharing_users if calculate_streak(user, 'happy.png') > 0]
    return render_template('public_streaks.html', public_streaks=public_streaks)

@app.route('/u/<username>')
def public_profile(username):
    user = db.session.query(User).filter_by(username=username).first_or_404()
    if not user.share_profile:
        flash('This profile is private.')
        return redirect(url_for('public_streaks'))
    recent_moods = db.session.query(Mood).filter_by(user_id=user.id, is_public=True).order_by(Mood.date.desc()).limit(5).all()
    return render_template('public_profile.html', user=user, recent_moods=recent_moods,
                           MOOD_EMOJIS=MOOD_EMOJIS, MOOD_COLORS=MOOD_COLORS)

@app.route('/delete_mood/<int:mood_id>', methods=['POST'])
@login_required
def delete_mood(mood_id):
    if request.form.get('csrf_token') != app.config['SECRET_KEY']:
        flash('Invalid CSRF token')
        return redirect(url_for('dashboard'))
    mood = db.session.query(Mood).filter_by(id=mood_id, user_id=current_user.id).first_or_404()
    db.session.delete(mood)
    latest_mood = db.session.query(Mood).filter_by(user_id=current_user.id).order_by(Mood.date.desc()).first()
    current_user.current_mood = latest_mood.mood_icon if latest_mood else 'happy.png'
    if calculate_streak(current_user, 'happy.png') < 7 and 'Happy Streak Hero' in current_user.get_badges():
        current_user.remove_badge('Happy Streak Hero')
    weekly_moods = get_user_moods(current_user.id, days=7)
    if len(set(m.mood_icon for m in weekly_moods)) < 5 and 'Mood Explorer' in current_user.get_badges():
        current_user.remove_badge('Mood Explorer')
    db.session.commit()
    flash('Mood deleted!')
    return redirect(url_for('dashboard'))
@app.route('/share_latest_mood')
@login_required
def share_latest_mood():
    latest_mood = (
        db.session.query(Mood)
        .filter_by(user_id=current_user.id)
        .order_by(Mood.date.desc())
        .first()
    )

    if not latest_mood:
        flash("You haven't logged any mood yet!")
        return redirect(url_for('log'))

    latest_mood.is_public = True
    db.session.commit()
    flash("Your latest mood is now shared on the community feed!")
    return redirect(url_for('feed'))
@app.route('/mood-quote')
@login_required
def mood_quote():
    recent_moods = get_user_moods(current_user.id, days=1)  # latest mood today
    if recent_moods:
        latest_mood = recent_moods[-1].mood_icon
    else:
        latest_mood = 'happy.png'  # default

    # Get a random quote based on mood
    quotes = MOOD_QUOTES.get(latest_mood, ["Keep going! You're doing great!"])
    quote = random.choice(quotes)

    return jsonify({'quote': quote})






if __name__ == '__main__':
    app.run(debug=True)
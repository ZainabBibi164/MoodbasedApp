# 🌸 MoodbasedApp — A Space to Understand and Share Your Moods

**MoodbasedApp** is a mood-tracking and emotional well-being web application built with Python and Flask. It helps people record their daily moods, reflect on their emotional patterns, and connect with others by sharing their feelings.

The idea behind this project is simple: sometimes, people experience emotions that are difficult to explain or share. I wanted to create a space where people could express how they feel, understand their emotional journey, and realize that they are not alone.

---

## 💡 Why I Created This Project

I created MoodbasedApp because I believe understanding our emotions is an important part of taking care of ourselves.

People often ask each other, "How are you?" but rarely get a real opportunity to express how they actually feel.

I wanted to build something that goes beyond simply recording happy or sad days. I wanted users to:

- Become more aware of their daily emotions.
- Recognize patterns in their moods over time.
- Reflect on their feelings and personal experiences.
- See shared moods from other people and feel a sense of connection.
- Remember that every emotion is valid and that nobody has to feel alone.

**My vision:** To make emotional expression easier and create a small community where people can understand and support one another.

---

## ✨ Features

### 😊 Daily Mood Tracking
- Record your current mood.
- Add personal notes and reflections.
- Keep a history of your mood entries.

### 📊 Mood Dashboard & Analytics
- View your mood history and timeline.
- Explore mood patterns through charts.
- Check your mood calendar and weekly trends.
- Reflect on your emotional progress.

### 🏆 Badges & Streaks
- Track positive mood streaks.
- Earn badges for engagement and consistency.
- Celebrate small steps in your emotional well-being journey.

### 🌍 Community Mood Sharing
- Share mood entries publicly.
- Explore moods shared by other users.
- View public profiles and community streaks.

### 🤖 MoodBot
- Interact with a chatbot for mood-related conversations.
- Get supportive suggestions and motivational responses.

### 👤 User Accounts & Profiles
- Register and log in securely.
- Manage your profile.
- Choose whether to share your profile and moods.

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| Flask-Login | User authentication |
| Flask-SQLAlchemy | Database management |
| SQLite | Database |
| HTML & Jinja2 | Page structure and templates |
| Tailwind CSS | Styling and responsive design |
| JavaScript | Interactive functionality |
| Chart.js | Mood analytics and charts |
| Font Awesome | Icons |
| Hugging Face API | AI chatbot integration |

---

## 📁 Project Structure

```text
MoodbasedApp/
│
├── app.py                 # Main Flask application
├── models.py              # Database models
├── requirements.txt       # Python dependencies
├── .gitignore             # Files excluded from Git
│
├── instance/
│   └── mood.db            # Local SQLite database
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
└── templates/
    ├── base.html
    ├── dashboard.html
    ├── log.html
    ├── analytics.html
    └── ...
```

---

## 🚀 How to Run the Project Locally

### 1. Clone the repository

```bash
git clone https://github.com/ZainabBibi164/MoodbasedApp.git
```

### 2. Open the project folder

```bash
cd MoodbasedApp
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure environment variables

Create a `.env` file in the project root:

```env
SECRET_KEY=your_secret_key
HUGGINGFACE_API_KEY=your_huggingface_api_key
```

Keep your actual `.env` file private. Never upload API keys or secret credentials to GitHub.

### 7. Run the application

```bash
python app.py
```

### 8. Open it in your browser

```text
http://127.0.0.1:5000
```

---

## 🔒 Privacy & Security

- User passwords are stored as password hashes.
- Environment variables are used for sensitive configuration.
- Users can choose whether to share their moods publicly.
- Private configuration files and local databases should not be committed to the public repository.

---

## 🌱 Future Improvements

MoodbasedApp is an evolving project. Some ideas I would love to explore include:

- More detailed emotional insights.
- Activity-based mood analysis.
- Energy-level tracking.
- Personalized mood-based recommendations.
- A more interactive and supportive community.
- Further improvements to the mobile experience.

---
## 🚧 Project Status

**MoodbasedApp is currently under development.**

This project is a continuous learning and development journey. New features, improvements, bug fixes, and enhancements are being added gradually.

The current version includes core mood-tracking and community features, while additional ideas and improvements are still being explored.

I'm continuously working on making MoodbasedApp more useful, interactive, user-friendly, and meaningful.

**Stay tuned — more improvements are coming!** 🌱
## ❤️ The Idea Behind the Code

This project is more than a coding exercise for me. It is an attempt to combine technology with something deeply human: our emotions.

I hope MoodbasedApp can remind people to pause, understand how they feel, and recognize that everyone experiences different emotional journeys.

**You don't have to feel happy every day. You just deserve a space where you can be honest about how you feel.**

---

## 👩‍💻 Author

**Zainab Bibi**

Created with curiosity, learning, and the belief that technology can make a positive difference in people's lives.

**GitHub:** [@ZainabBibi164](https://github.com/ZainabBibi164)

---

*If you find this project interesting, feel free to explore the repository, share feedback, or contribute ideas!* 🌷



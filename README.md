# 🧠 MindCampus — Student Mental Health & Stress Management App

> A Streamlit + AI + ML powered mental wellness companion built for college students.

---

## 🚀 Features

| Feature | Description |
|---|---|
| 💬 AI Chat Support | 24/7 chatbot powered by Claude API |
| 📊 Mood Tracker | Daily mood logging with Plotly trend charts |
| 🔥 Burnout Predictor | ML model (Random Forest) to predict burnout risk |
| 🤝 Peer Support | Match students seeking / offering peer support |
| 📚 Resources | Campus counseling contacts & national helplines |

---

## 🏗️ Project Structure

```
mental_health_app/
├── Home.py                  # Main entry point (login/dashboard)
├── pages/
│   ├── 1_Chat_Support.py
│   ├── 2_Mood_Tracker.py
│   ├── 3_Burnout_Check.py
│   ├── 4_Peer_Support.py
│   └── 5_Resources.py
├── app/                     # Core logic modules
├── models/                  # ML model files
├── utils/                   # DB, auth, helpers
├── assets/                  # CSS
├── data/                    # SQLite DB
└── tests/                   # Unit tests
```

---

## ⚙️ Setup

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/mental-health-campus-app.git
cd mental-health-campus-app

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up environment variables
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY

# 5. Run the app
streamlit run Home.py
```

---

## 🤖 ML Model

- **Algorithm:** Random Forest Classifier
- **Input:** Sleep hours, study hours, social score, stress level, missed classes, assignments done
- **Output:** Low / Medium / High burnout risk
- **Train:** `python models/train_model.py`

---

## 👥 Team

Built with ❤️ at [Hackathon Name] by [Team Name]

---

## 📄 License

MIT License
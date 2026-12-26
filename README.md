                                           **Krikbuzz Live – Live Cricket Match Centre with AI**
Krikbuzz Live is a full-stack cricket match centre that provides live-style cricket score updates, ball-by-ball commentary, match predictions, fan interaction and AI-powered assistance.
Features:
- Live Scoreboard: Displays runs, wickets, overs and run rate.
- Real-Time Updates: WebSocket-based live score updates.
- India vs Australia: Match scoreboard with batting and bowling statistics.
- Ball-by-Ball Commentary: Delivery updates with 4s, 6s, wickets and other outcomes.
- Next-Over Prediction: Predicts runs for the upcoming over.
- AI Commentary: AI-generated cricket commentary using Google Gemini.
- Fan Chat: Real-time fan communication with message moderation.
- AI Match Assistant: Ask questions about the match and receive AI-powered answers.
-----------------------------------------------------------------------------------------------------------------------------------------------------------------
Technologies Used:
Frontend:
- HTML
- CSS
- JavaScript
Backend:
- Python
- FastAPI
- WebSockets
- SQLAlchemy
AI Integration:
- Google Gemini API
Database:
- SQLite
-----------------------------------------------------------------------------------------------------------------------------------------------------------------
Project Structure:
Krikbuzz_Live/
│
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── auth.py
│   ├── matches.py
│   ├── predictions.py
│   ├── chat.py
│   ├── simulator.py
│   ├── ai_features.py
│   ├── leaderboard.py
│   └── ask_match.py
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── requirements.txt
├── .gitignore
└── test_ws.py

-----------------------------------------------------------------------------------------------------------------------------------------------------------------
Installation and Setup:
1. Clone the repository
  git clone https://github.com/Sanjanavallampally/Krikbuzz-Live.git
  cd Krikbuzz-Live
2. Create a virtual environment
  python -m venv venv
3. Activate the virtual environment
  Windows PowerShell:
  .\venv\Scripts\Activate.ps1
4. Install dependencies
  pip install -r requirements.txt
5. Configure environment variables
  Create a ".env" file in the project root:
  GEMINI_API_KEY=your_gemini_api_key
  Never share or upload your actual API key.
6. Start the backend
  python -m uvicorn backend.main:app --reload
  Backend URL: http://127.0.0.1:8000
  API Documentation: http://127.0.0.1:8000/docs
7. Run the frontend
  Open "frontend/index.html" using VS Code Live Server.
-------------------------------------------------------------------------------------------------------------------------------------------------------------------
How It Works:
Krikbuzz Live uses a Python FastAPI backend to manage match updates and application features. WebSockets deliver real-time updates to connected frontend clients. AI integration provides cricket commentary and match assistance.
Note: The current match scoreboard uses simulated cricket data for demonstration purposes, not an official live cricket data feed.

Project Objective:
To build an interactive cricket platform that combines real-time web technologies, AI-powered features and an engaging fan experience.

--------------------------------------------------------------------------------------------------------------------------------------------
##  Project Screenshots

### 1. Main Dashboard
![Dashboard](screenshots/dashboard.png)

### 2. Match Scoreboard
![Scoreboard](screenshots/scoreboard.png)

### 3. Batting and Bowling
![Batting and Bowling](screenshots/batting-bowling.png)

### 4. Ball-by-Ball Commentary
![Commentary](screenshots/commentary.png)

### 5. Fan Chat and AI Assistant
![Fan Chat and AI](screenshots/fan-chat-ai.png)

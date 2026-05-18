# Sora - Full-Stack AI Personal Assistant

A complete AI-powered personal assistant app with backend, Android frontend, and iOS-compatible design. Works with local LLMs via gork—no API keys required.

## 🎯 Features

### Core Features
- **💬 AI Chat**: Conversational AI assistant (Jarvis-like) powered by gork
- **📝 Notes**: Create, view, and manage notes
- **🔔 Reminders**: Set reminders with timestamps
- **📅 Daily Planning**: Organize your day with task lists
- **📊 Dashboard**: Quick overview of all activities

### Cross-Platform
- **Android**: Native Kotlin + Jetpack Compose UI
- **iOS Preview**: Design preview for iOS appearance
- **Web**: Optional React web interface
- **Responsive**: Works on phones and tablets

### Tech Stack
- **Backend**: Python FastAPI + SQLite
- **Android**: Kotlin + Jetpack Compose
- **Frontend**: React (optional)
- **AI**: gork (local LLM runner)
- **Hosting**: Self-hosted, free and open-source

## 🚀 Quick Start

### Backend Setup

1. **Create virtual environment** (Windows):
```bash
python -m venv venv
venv\Scripts\activate
```

2. **Install dependencies**:
```bash
cd backend
pip install -r requirements.txt
```

3. **Initialize database**:
```bash
python init_db.py
```

4. **Run backend server**:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Backend will run on: `http://localhost:8000`
API Docs: `http://localhost:8000/docs`

### Android Setup

1. **Open in Android Studio**: `android` folder
2. **Build and run** on emulator or device
3. **Ensure backend is running** and accessible from your device

### Frontend Setup (Optional Web)

1. **Navigate to frontend**:
```bash
cd frontend
npm install
npm start
```

Access at: `http://localhost:3000`

## 🤖 Gork Setup (AI)

1. **Install gork**: [Download from gork repo](https://github.com/gork-ai/gork)
2. **Download LLM**: Use Llama.cpp, Mistral, or other compatible models
3. **Start gork server**: Configure in `backend/llm_service.py`
4. **Connect backend**: Update `GORK_ENDPOINT` in `llm_service.py`

For now, the backend runs in **fallback mode** with intelligent responses without gork.

## 📱 API Endpoints

### Chat
- `POST /api/chat` - Send message to AI
- `GET /api/chat/history` - Get chat history
- `DELETE /api/chat/history` - Clear chat

### Notes
- `POST /api/notes` - Create note
- `GET /api/notes` - Get all notes
- `DELETE /api/notes/{id}` - Delete note

### Reminders
- `POST /api/reminders` - Create reminder
- `GET /api/reminders` - Get all reminders
- `DELETE /api/reminders/{id}` - Delete reminder

### Daily Planning
- `POST /api/plans` - Add task
- `GET /api/plans` - Get all tasks
- `PUT /api/plans/{id}` - Mark complete
- `DELETE /api/plans/{id}` - Delete task

### Dashboard
- `GET /api/dashboard` - Get summary

## 📋 Project Structure

```
Sora/
├── backend/
│   ├── main.py              # FastAPI app
│   ├── database.py          # Database operations
│   ├── models.py            # Data models
│   ├── llm_service.py       # LLM integration
│   ├── requirements.txt     # Python dependencies
│   └── init_db.py           # Database initialization
├── android/
│   ├── app/
│   │   └── src/main/java/com/sora/assistant/
│   │       ├── MainActivity.kt      # Main app
│   │       ├── api/ApiClient.kt     # API client
│   │       └── ui/                  # UI screens
│   └── build.gradle
├── frontend/                # React web app (optional)
├── README.md               # This file
└── SETUP.md                # Detailed setup guide
```

## 🎮 Android UI Screens

1. **Chat Screen**: Talk to Sora (like Jarvis)
2. **Notes Screen**: Manage all your notes
3. **Reminders Screen**: Set and manage reminders
4. **Daily Plan Screen**: Organize your tasks

All screens have iOS-compatible design previews.

## 🔐 Security & Privacy

- All data stored locally on your device and server
- No third-party API calls (except gork if configured)
- Self-hosted means full data privacy
- No account required

## 📞 Features in Development

- Voice input/output (Jarvis-style voice interaction)
- Calendar integration
- Email sync
- Weather integration
- Custom AI personality
- Multi-language support

## 🛠️ Troubleshooting

### Backend won't start
- Ensure Python 3.8+
- Check all dependencies installed: `pip install -r requirements.txt`
- Try using full path: `python -m uvicorn main:app --reload`

### Android can't reach backend
- Backend must be running
- Check firewall settings
- Use `10.0.2.2` instead of `localhost` if using Android emulator
- Ensure backend URL in ApiClient matches your setup

### Database errors
- Delete `sora.db` and re-run `python init_db.py`
- Check file permissions

## 📖 Documentation

- [Backend Setup](./backend/README.md)
- [Android Setup](./android/README.md)
- [API Documentation](./backend/main.py) - Available at `/docs` when backend runs
- [Detailed Setup Guide](./SETUP.md)

## 🤝 Contributing

This is a personal project. Feel free to fork and customize!

## 📄 License

This project is free and open-source.

---

**Built with ❤️ for personal productivity and AI assistance.**

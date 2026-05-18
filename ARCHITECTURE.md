# Sora Architecture Overview

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     SORA AI ASSISTANT                           │
└─────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────┐
│ USER DEVICES                                                      │
├──────────────────────┬──────────────────────┬────────────────────┤
│  Android App         │  iOS App (Web)       │  Web Browser       │
│  (Kotlin)            │  (React Preview)     │  (React)           │
│                      │                      │                    │
│  - Chat UI           │  - Chat UI           │  - Chat UI         │
│  - Notes Tab         │  - Notes Tab         │  - Notes Tab       │
│  - Reminders Tab     │  - Reminders Tab     │  - Reminders Tab   │
│  - Plan Tab          │  - Plan Tab          │  - Plan Tab        │
│                      │                      │                    │
│  ApiClient.kt        │  Jetpack Compose    │  React Components  │
└──────────┬───────────┴──────────┬───────────┴────────────┬───────┘
           │                      │                        │
           └──────────────────────┼────────────────────────┘
                                  │
                    ┌─────────────▼──────────────┐
                    │   HTTP/REST API            │
                    │   (FastAPI)                │
                    │   Port 8000                │
                    └─────────────┬──────────────┘
                                  │
        ┌─────────────────────────┼─────────────────────────┐
        │                         │                         │
    ┌───▼──────┐          ┌──────▼──────┐         ┌────────▼──────┐
    │  Models  │          │  Endpoints  │         │  LLM Service  │
    │          │          │             │         │               │
    │- Schemas│          │- /api/chat  │         │- gork         │
    │- Types  │          │- /api/notes │         │- Fallback     │
    └────┬─────┘          │- /api/plans │         └───────┬────────┘
         │                │- /api/*    │                 │
         │                └──────┬──────┘                 │
         │                       │                        │
         └───────────────┬───────┴────────────────────────┘
                         │
                  ┌──────▼──────────┐
                  │    Database     │
                  │    (SQLite)     │
                  │                 │
                  │  - Notes        │
                  │  - Reminders    │
                  │  - Plans        │
                  │  - Chat History │
                  └─────────────────┘
```

## Data Flow

### Chat Message Flow
```
1. User types message in Android Chat Screen
2. ApiClient.kt sends POST to /api/chat with message
3. Backend receives message
4. LLM Service (gork or fallback) processes
5. Response saved to chat_history table
6. JSON response sent back to Android
7. Android displays response in Chat UI
```

### Note Creation Flow
```
1. User clicks + button in Notes Screen
2. Shows dialog for note content
3. User enters text and clicks Save
4. ApiClient.kt sends POST to /api/notes
5. Backend creates note in database
6. Returns note ID
7. Android refreshes notes list
8. New note appears in UI
```

### Reminder Flow
```
1. User sets reminder in Reminders Screen
2. Enters message and time
3. ApiClient.kt sends POST to /api/reminders
4. Backend stores with timestamp
5. On scheduled time (backend can trigger)
6. Notification sent to user
7. User views in Android app
```

### Daily Plan Flow
```
1. User adds task in Plan Screen
2. ApiClient.kt sends POST to /api/plans
3. Backend stores task (uncompleted)
4. User can check/uncheck task
5. PUT request updates completed status
6. Dashboard shows completion progress
```

## API Endpoint Structure

```
/api/
├── /chat
│   ├── POST        Send message to AI
│   ├── GET         Get chat history
│   └── DELETE      Clear chat
│
├── /notes
│   ├── POST        Create note
│   ├── GET         Get all notes
│   └── DELETE/{id} Delete note
│
├── /reminders
│   ├── POST        Create reminder
│   ├── GET         Get all reminders
│   └── DELETE/{id} Delete reminder
│
├── /plans
│   ├── POST        Add task
│   ├── GET         Get all tasks
│   ├── PUT/{id}    Update task status
│   └── DELETE/{id} Delete task
│
└── /dashboard
    └── GET         Summary of all data
```

## Technology Stack

```
Frontend Layer
├── Android (Kotlin + Jetpack Compose)
├── iOS/Web (React/Preview)
└── Http Client Libraries

API Layer
├── FastAPI (Python)
├── Uvicorn ASGI Server
├── CORS Middleware
└── HTTP REST

Business Logic
├── LLM Service
│   ├── gork Integration
│   └── Fallback Responses
├── Chat History Management
└── Task Scheduling (future)

Data Layer
├── SQLite Database
├── CRUD Operations
└── Transaction Management

Optional AI Layer
├── gork (Local LLM Runner)
├── Llama.cpp / Mistral / Other LLMs
└── Custom Models
```

## Database Schema

```
notes
├── id (INTEGER, PRIMARY KEY)
├── content (TEXT)
└── created_at (TIMESTAMP)

reminders
├── id (INTEGER, PRIMARY KEY)
├── message (TEXT)
├── remind_at (TIMESTAMP)
└── created_at (TIMESTAMP)

daily_plans
├── id (INTEGER, PRIMARY KEY)
├── task (TEXT)
├── completed (BOOLEAN)
└── created_at (TIMESTAMP)

chat_history
├── id (INTEGER, PRIMARY KEY)
├── role (TEXT) - "user" or "assistant"
├── content (TEXT)
└── created_at (TIMESTAMP)
```

## Android App Architecture

```
MainActivity
└── SoraApp
    └── Scaffold
        ├── BottomNavigation (4 tabs)
        └── Content Screen
            ├── ChatScreen
            ├── NotesScreen
            ├── RemindersScreen
            └── DailyPlanScreen

UI Components
├── ChatBubble
├── NoteCard
├── ReminderCard
└── TaskCard

Services
├── ApiClient
│   ├── makeGet()
│   ├── makePost()
│   ├── makeDelete()
│   └── makePut()
```

## Deployment Options

### Option 1: Local Development
```
PC ─────┐
        ├─ Backend Server (FastAPI)
        ├─ SQLite Database
        └─ Android Emulator/Device (via USB)
```

### Option 2: Local Network
```
Android Device ─────┐
iOS Device ─────────┤─ Backend Server (PC/Server)
Web Browser ────────┘
(All on same WiFi)
```

### Option 3: Cloud Server
```
Android App ─┐
iOS App  ────┼─ Internet ─ VPS/Cloud Server
Web App  ────┤           (Backend)
             └─ Firewall/SSL
```

### Option 4: Home Server
```
Android Phone ─┐
IoT Devices ───┼─ Home Network ─ Raspberry Pi
Web Browser ───┤               (Backend)
               └─ LAN
```

## Security Layers

```
Connection
└─ HTTPS/SSL (optional, for remote)

Authentication
└─ API Key (future enhancement)

Database
└─ SQLite encryption (future)

Data Privacy
├─ No cloud sync (local only)
├─ User-controlled
└─ Self-hosted
```

---

This architecture ensures:
- ✅ Modularity (separate concerns)
- ✅ Scalability (can add features)
- ✅ Privacy (local/self-hosted)
- ✅ Cross-platform (Android, iOS design, Web)
- ✅ Offline capable (when properly configured)

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from fastapi import BackgroundTasks
from fastapi import WebSocket, WebSocketDisconnect
import uuid

# Support running as package (backend.main) or as top-level module for dev convenience.
try:
    # when run as `backend.main`
    from . import database
    from .models import (
        NoteCreate, Note, ReminderCreate, Reminder,
        ChatRequest, DailyPlanCreate, DailyPlan
    )
    from .llm_service import get_llm_response, reset_conversation, llm
    from .ai_orchestrator import respond, start_conversation, get_history
except Exception:
    # fallback when running from backend/ directory directly
    import database
    from models import (
        NoteCreate, Note, ReminderCreate, Reminder,
        ChatRequest, DailyPlanCreate, DailyPlan
    )
    from llm_service import get_llm_response, reset_conversation, llm

app = FastAPI(title="Sora AI Assistant", version="1.0.0")

# Initialize database
database.init_db()

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Root endpoint
@app.get("/")
def read_root():
    return {
        "message": "Sora AI Assistant Backend",
        "version": "1.0.0",
        "status": "running"
    }

# ============ NOTES ENDPOINTS ============
@app.post("/api/notes", response_model=dict)
def create_note(note: NoteCreate):
    """Create a new note"""
    try:
        note_id = database.add_note(note.content)
        return {"id": note_id, "message": "Note created successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/notes")
def get_notes():
    """Get all notes"""
    try:
        notes = database.get_all_notes()
        return {"notes": notes}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/notes/{note_id}")
def delete_note(note_id: int):
    """Delete a note"""
    try:
        database.delete_note(note_id)
        return {"message": "Note deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============ REMINDERS ENDPOINTS ============
@app.post("/api/reminders", response_model=dict)
def create_reminder(reminder: ReminderCreate):
    """Create a new reminder"""
    try:
        reminder_id = database.add_reminder(reminder.message, reminder.remind_at.isoformat())
        return {"id": reminder_id, "message": "Reminder created successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/reminders")
def get_reminders():
    """Get all reminders"""
    try:
        reminders = database.get_all_reminders()
        return {"reminders": reminders}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/reminders/{reminder_id}")
def delete_reminder(reminder_id: int):
    """Delete a reminder"""
    try:
        database.delete_reminder(reminder_id)
        return {"message": "Reminder deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============ DAILY PLANNING ENDPOINTS ============
@app.post("/api/plans", response_model=dict)
def create_daily_plan(plan: DailyPlanCreate):
    """Create a daily plan task"""
    try:
        plan_id = database.add_daily_plan(plan.task)
        return {"id": plan_id, "message": "Task added to daily plan"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/plans")
def get_daily_plans():
    """Get all daily plan tasks"""
    try:
        plans = database.get_all_daily_plans()
        return {"plans": plans}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/api/plans/{plan_id}")
def update_daily_plan(plan_id: int, completed: bool):
    """Mark a plan task as completed or incomplete"""
    try:
        database.update_daily_plan(plan_id, completed)
        return {"message": "Task updated successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/plans/{plan_id}")
def delete_daily_plan(plan_id: int):
    """Delete a daily plan task"""
    try:
        database.delete_daily_plan(plan_id)
        return {"message": "Task deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============ CHAT/AI ENDPOINTS ============
@app.post("/api/chat")
def chat(request: ChatRequest):
    """Send a message to the AI assistant"""
    try:
        # Use the orchestrator (which uses local gork adapter if available)
        conv_id = request.conversation_id or start_conversation('default')
        response = respond(conv_id, request.message)

        # Save to chat history
        database.add_chat_message("user", request.message)
        database.add_chat_message("assistant", response)

        return {
            "conversation_id": conv_id,
            "response": response,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============ GAME / API-KEY GATING ============
@app.post('/api/game/generate-key')
def generate_game_key(payload: dict = {}):
    """Generate an API key for the game. Optional payload {allowed_levels: '1,2,3'}"""
    try:
        key = str(uuid.uuid4())
        allowed = payload.get('allowed_levels') if isinstance(payload, dict) else None
        database.create_api_key(key, allowed)
        return { 'key': key, 'allowed_levels': allowed }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post('/api/game/validate-key')
def validate_game_key(payload: dict):
    try:
        key = payload.get('key')
        level = int(payload.get('level', 1))
        if not key:
            raise HTTPException(status_code=400, detail='key required')
        rec = database.get_api_key(key)
        if not rec:
            return {'valid': False, 'reason': 'not_found'}
        if rec['allowed_levels']:
            allowed = [int(x.strip()) for x in rec['allowed_levels'].split(',') if x.strip()]
            return {'valid': level in allowed}
        return {'valid': True}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post('/api/game/unlock')
def unlock_level(payload: dict):
    """Attempt to unlock a level using an API key. Returns locked/unlocked status."""
    try:
        key = payload.get('key')
        level = int(payload.get('level', 1))
        if not key:
            raise HTTPException(status_code=400, detail='key required')
        rec = database.get_api_key(key)
        if not rec:
            return {'unlocked': False, 'reason': 'invalid_key'}
        if rec['allowed_levels']:
            allowed = [int(x.strip()) for x in rec['allowed_levels'].split(',') if x.strip()]
            if level in allowed:
                return {'unlocked': True}
            return {'unlocked': False, 'reason': 'not_allowed'}
        return {'unlocked': True}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post('/api/game/score')
def submit_score(payload: dict):
    try:
        name = payload.get('name') or 'anon'
        score = int(payload.get('score', 0))
        level = int(payload.get('level', 1))
        database.add_score(name, score, level)
        return {'ok': True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get('/api/game/leaderboard')
def get_leaderboard():
    try:
        top = database.top_scores(20)
        return {'leaders': top}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.websocket('/ws/chat')
async def websocket_chat(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            data = await ws.receive_json()
            message = data.get('message')
            conv_id = data.get('conversation_id') or start_conversation('default')
            # send an initial ack with conv id
            await ws.send_json({'type': 'ack', 'conversation_id': conv_id})

            # stream response
            try:
                async for chunk in respond_stream(conv_id, message):
                    await ws.send_json({'type':'partial', 'chunk': chunk})
                # send done
                await ws.send_json({'type':'done', 'conversation_id': conv_id})
            except Exception as e:
                await ws.send_json({'type':'error', 'error': str(e)})
    except WebSocketDisconnect:
        return


# ============ RAG Endpoints (index + query) ============
@app.post("/api/rag/index")
def rag_index(payload: dict):
    """Index a document for RAG: expects {"key": "doc-key", "content": "full text", "metadata": {}}"""
    try:
        key = payload.get('key')
        content = payload.get('content')
        metadata = payload.get('metadata')
        if not key or not content:
            raise HTTPException(status_code=400, detail='key and content required')
        # store doc
        database.add_rag_doc(key, content, metadata and str(metadata))
        # compute and store vector
        from . import embeddings
        vec = embeddings.embed_text(content)
        embeddings.upsert_vector(key, vec, metadata={})
        return {"message": "indexed", "key": key}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post('/api/rag/query')
def rag_query(payload: dict):
    """Query RAG: expects {"query": "text"} returns list of matched docs"""
    try:
        q = payload.get('query')
        if not q:
            raise HTTPException(status_code=400, detail='query required')
        from . import embeddings
        qv = embeddings.embed_text(q)
        keys = embeddings.query_similar(qv, top_k=6)
        docs = [database.get_rag_doc_by_key(k) for k in keys]
        docs = [d for d in docs if d]
        return {"results": docs}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============ Voice Endpoints (TTS/STT stubs) ============
@app.post('/api/voice/tts')
def voice_tts(payload: dict):
    try:
        text = payload.get('text')
        if not text:
            raise HTTPException(status_code=400, detail='text required')
        from . import voice
        wav = voice.tts_speak(text)
        import base64
        b64 = base64.b64encode(wav).decode('ascii')
        return { 'audio_base64': b64 }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post('/api/voice/stt')
def voice_stt(payload: dict):
    try:
        audio_b64 = payload.get('audio_base64')
        if not audio_b64:
            raise HTTPException(status_code=400, detail='audio_base64 required')
        import base64
        wav = base64.b64decode(audio_b64)
        from . import voice
        text = voice.stt_transcribe(wav)
        return {'text': text}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# list rag docs
@app.get('/api/rag/docs')
def rag_list():
    try:
        docs = database.list_rag_docs()
        return {"docs": docs}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/chat/history")
def get_chat_history():
    """Get chat history"""
    try:
        history = database.get_chat_history()
        return {"history": history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/chat/history")
def clear_chat_history():
    """Clear chat history"""
    try:
        database.clear_chat_history()
        reset_conversation()
        return {"message": "Chat history cleared"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============ DASHBOARD ENDPOINTS ============
@app.get("/api/dashboard")
def get_dashboard():
    """Get dashboard summary"""
    try:
        notes = database.get_all_notes()
        reminders = database.get_all_reminders()
        plans = database.get_all_daily_plans()
        
        return {
            "summary": {
                "notes_count": len(notes),
                "reminders_count": len(reminders),
                "tasks_count": len(plans),
                "completed_tasks": sum(1 for p in plans if p['completed'])
            },
            "recent_notes": notes[:3],
            "upcoming_reminders": reminders[:3],
            "today_tasks": [p for p in plans if not p['completed']][:5]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============ GAME / API KEY ENDPOINTS ============
@app.post('/api/game/generate-key')
def game_generate_key(payload: dict):
    """Generate an API key for game progression. Payload: {"allowed_levels": [1,2,3]} (optional)"""
    try:
        import uuid
        key = payload.get('key') or str(uuid.uuid4())
        allowed = payload.get('allowed_levels')
        # store as comma-separated string
        allowed_str = None
        if isinstance(allowed, (list,tuple)):
            allowed_str = ','.join(str(int(x)) for x in allowed)
        database.create_api_key(key, allowed_str)
        return {'key': key, 'allowed_levels': allowed_str}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post('/api/game/validate-key')
def game_validate_key(payload: dict):
    """Validate API key for a given level. Payload: {"key":"...","level":1}"""
    try:
        key = payload.get('key')
        level = int(payload.get('level') or 0)
        if not key:
            raise HTTPException(status_code=400, detail='key required')
        row = database.get_api_key(key)
        if not row:
            return {'valid': False, 'reason': 'not_found'}
        if row.get('allowed_levels'):
            allowed = [int(x) for x in row['allowed_levels'].split(',') if x]
            if level and level not in allowed:
                return {'valid': False, 'reason': 'level_not_allowed'}
        return {'valid': True}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post('/api/game/unlock')
def game_unlock(payload: dict):
    """Attempt to unlock next level. Payload: {"key":"...","level":2} -> returns unlocked:true/false"""
    try:
        key = payload.get('key')
        level = int(payload.get('level') or 0)
        if not key:
            raise HTTPException(status_code=400, detail='key required')
        row = database.get_api_key(key)
        if not row:
            return {'unlocked': False, 'reason': 'invalid_key'}
        if row.get('allowed_levels'):
            allowed = [int(x) for x in row['allowed_levels'].split(',') if x]
            if level not in allowed:
                return {'unlocked': False, 'reason': 'not_allowed'}
        # unlocked
        return {'unlocked': True}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post('/api/game/score')
def game_score(payload: dict):
    """Submit a player score. payload: {"player":"name","score":123,"level":2}"""
    try:
        player = payload.get('player') or 'anonymous'
        score = int(payload.get('score') or 0)
        level = int(payload.get('level') or 0)
        database.add_score(player, score, level)
        return {'ok': True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get('/api/game/leaderboard')
def game_leaderboard():
    try:
        top = database.top_scores()
        return {'top': top}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

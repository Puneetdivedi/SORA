import requests
from typing import List, Dict, Any

# Configuration for gork/LLM endpoint
GORK_ENDPOINT = "http://localhost:8080/api/chat"  # Default gork endpoint
USE_LOCAL_LLM = True

# Fallback responses for when LLM is not available
FALLBACK_RESPONSES = {
    "hello": "Hey! I'm Sora, your AI assistant. How can I help you today?",
    "remind": "I've set a reminder for you. You'll get notified at the specified time.",
    "plan": "Great! Let's plan your day. What would you like to accomplish today?",
    "note": "I've saved your note. You can view it anytime in your notes section.",
    "time": f"I can help you manage your time better!",
    "help": "I can help with reminders, notes, daily planning, and answer your questions. What would you like?",
}

class LLMAssistant:
    def __init__(self, use_local: bool = True):
        self.use_local = use_local
        self.conversation_history: List[Dict[str, str]] = []

    def query(self, user_message: str) -> str:
        """Query the LLM and get a response"""
        self.conversation_history.append({"role": "user", "content": user_message})
        
        if self.use_local:
            response = self._query_local_llm(user_message)
        else:
            response = self._query_fallback(user_message)
        
        self.conversation_history.append({"role": "assistant", "content": response})
        return response

    def _query_local_llm(self, message: str) -> str:
        """Query gork or local LLM"""
        try:
            payload = {
                "messages": self.conversation_history,
                "model": "local",
                "max_tokens": 512
            }
            response = requests.post(GORK_ENDPOINT, json=payload, timeout=10)
            if response.status_code == 200:
                data = response.json()
                return data.get("response", "I couldn't process that.")
        except Exception as e:
            print(f"LLM Error: {e}")
        
        return self._query_fallback(message)

    def _query_fallback(self, message: str) -> str:
        """Use fallback responses when LLM is not available"""
        message_lower = message.lower()
        
        for key, response in FALLBACK_RESPONSES.items():
            if key in message_lower:
                return response
        
        return "I'm here to help! You can ask me questions, and I'll do my best to assist. Try asking about reminders, notes, or daily planning."

    def get_history(self) -> List[Dict[str, str]]:
        """Get conversation history"""
        return self.conversation_history

    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []

# Global LLM instance
llm = LLMAssistant(use_local=USE_LOCAL_LLM)

def get_llm_response(message: str, history: List[Dict[str, str]] = None) -> str:
    """Get LLM response"""
    if history:
        llm.conversation_history = history
    return llm.query(message)

def reset_conversation():
    """Reset conversation"""
    llm.clear_history()

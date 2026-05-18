"""Voice (STT/TTS) stubs for Sora.

This module provides interfaces for text-to-speech and speech-to-text.
Actual integration (VOSK, Coqui, or platform) should be wired by the deployer.
"""
from typing import Tuple

def tts_speak(text: str, voice: str = 'default') -> bytes:
    """Return WAV bytes for the synthesized speech. Placeholder returns empty bytes."""
    # Real implementation: call TTS engine and return binary audio
    return b''

def stt_transcribe(wav_bytes: bytes) -> str:
    """Return transcribed text from WAV bytes. Placeholder returns empty string."""
    return ''

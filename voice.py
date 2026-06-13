import os
import asyncio
import edge_tts
import pygame
import speech_recognition as sr
from config import WAKE_WORD

def speak(text: str) -> None:
    if not text:
        return
    print(f"\n[JARVIS]: {text}")
    try:
        async def _speak_async():
            # en-GB-RyanNeural is a highly realistic British male voice
            communicate = edge_tts.Communicate(text, "en-GB-RyanNeural")
            await communicate.save("temp_jarvis_audio.mp3")
        
        asyncio.run(_speak_async())
        
        # Play the audio using pygame
        pygame.mixer.init()
        pygame.mixer.music.load("temp_jarvis_audio.mp3")
        pygame.mixer.music.play()
        
        # Wait until audio finishes playing
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)
            
        pygame.mixer.quit()
        
    except Exception as e:
        print(f"\n[TTS ERROR]: {e}. Falling back to basic voice.")
        # Fallback to pyttsx3 if internet is down
        try:
            import pyttsx3
            engine = pyttsx3.init()
            engine.setProperty("rate", 175)
            engine.say(text)
            engine.runAndWait()
        except Exception as fallback_e:
            print(f"[FALLBACK TTS ERROR]: {fallback_e}")

def _transcribe_audio(audio_data, recognizer_obj) -> str:
    try:
        text = recognizer_obj.recognize_google(audio_data, language="en-IN")
        if text:
            print(f"[GOOGLE] {text}")
            return text.strip().lower()
    except sr.UnknownValueError:
        pass
    except sr.RequestError as e:
        print(f"[GOOGLE] Network error: {e}")
    except Exception as e:
        print(f"[GOOGLE] Error: {e}")
    return ""

def wait_for_wake_word() -> bool:
    if not WAKE_WORD:
        return True

    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 200
    recognizer.dynamic_energy_threshold = True
    recognizer.pause_threshold = 0.8

    print(f"\n[WAKE WORD] Say '{WAKE_WORD}'...")
    
    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=1.0)
            while True:
                try:
                    audio = recognizer.listen(source, timeout=5, phrase_time_limit=3)
                    text = _transcribe_audio(audio, recognizer)
                    if text and WAKE_WORD.lower() in text:
                        print(f"[WAKE WORD CONFIRMED]")
                        return True
                except sr.WaitTimeoutError:
                    continue
    except Exception as e:
        print(f"[MIC ERROR] {e}")
        return False

def listen_command() -> str:
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 200
    recognizer.dynamic_energy_threshold = True
    recognizer.pause_threshold = 1.0

    print("\n[LISTENING] Command...")
    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            try:
                audio = recognizer.listen(source, timeout=10, phrase_time_limit=8)
            except sr.WaitTimeoutError:
                print("[TIMEOUT] No command received.")
                return ""
    except Exception as e:
        print(f"[MIC ERROR] {e}")
        return ""

    text = _transcribe_audio(audio, recognizer)
    if text and WAKE_WORD and text.startswith(WAKE_WORD.lower()):
        text = text[len(WAKE_WORD):].strip()
    return text

def listen() -> str:
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 200
    recognizer.dynamic_energy_threshold = True
    recognizer.pause_threshold = 1.0

    try:
        with sr.Microphone() as source:
            print("\n[LISTENING] Say something...")
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.listen(source, timeout=8, phrase_time_limit=8)
    except sr.WaitTimeoutError:
        return ""

    text = _transcribe_audio(audio, recognizer)
    if text and WAKE_WORD and text.startswith(WAKE_WORD.lower()):
        text = text[len(WAKE_WORD):].strip()
    return text
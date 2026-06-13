import logging
from datetime import datetime
from executor import Executor
from llm_client import llm_understand, llm_warmup
from voice import speak, listen, wait_for_wake_word, listen_command
from config import LOG_FILE, WAKE_WORD

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def get_time_greeting() -> str:
    hour = datetime.now().hour
    if hour < 12:
        return "Good morning"
    elif hour < 18:
        return "Good afternoon"
    else:
        return "Good evening"

def manual_parse(command: str, voice_mode: bool = False) -> dict:
    """Simplified fallback parser (only used if LLM fails)."""
    cmd_lower = command.lower().strip()
    # Basic mapping to avoid complete failure
    if cmd_lower.startswith("open "):
        target = command[5:].strip()
        if any(x in target.lower() for x in [".com", ".org", "youtube", "google"]):
            url = target if target.startswith("http") else "https://" + target
            return {"action": "open_website", "params": {"url": url}, "jarvis_response": f"Opening {target}, sir."}
        else:
            return {"action": "open_app", "params": {"target": target}, "jarvis_response": f"Launching {target}, sir."}
    elif cmd_lower.startswith("close "):
        target = command[6:].strip()
        return {"action": "close_app", "params": {"target": target}, "jarvis_response": f"Closing {target}, sir."}
    elif cmd_lower.startswith("search "):
        query = command[7:].strip()
        return {"action": "search_web", "params": {"query": query}, "jarvis_response": f"Searching for {query} on the web, sir."}
    elif cmd_lower == "screenshot":
        return {"action": "take_screenshot", "params": {}, "jarvis_response": "Capturing the screen, sir."}
    elif cmd_lower == "lock":
        return {"action": "lock_system", "params": {}, "jarvis_response": "Locking your workstation, sir. Stay safe."}
    else:
        return {"action": "chat", "params": {"response": "I'm afraid I didn't catch that, sir. Could you rephrase?"}, "jarvis_response": "I'm afraid I didn't catch that, sir. Could you rephrase?"}

def main():
    executor = Executor()
    voice_mode = True
    use_wake_word = bool(WAKE_WORD)
    llm_online = llm_warmup()
    
    print("=========================================")
    print("           J.A.R.V.I.S. ONLINE           ")
    print("=========================================")
    if use_wake_word:
        print(f"Wake word active: say '{WAKE_WORD}' first.")
    if llm_online:
        print("Neural core (LLM) online. I'll respond with wit.")
    else:
        print("WARNING: LLM offline. Falling back to basic commands.")
    
    speak(f"{get_time_greeting()}, sir. J.A.R.V.I.S. at your service.")
    if llm_online:
        speak("Neural core synchronized. How may I assist you today?")
    else:
        speak("Operating in backup mode. Commands are limited.")
    
    while True:
        try:
            if voice_mode:
                if use_wake_word:
                    if not wait_for_wake_word():
                        continue
                    speak("Yes, sir?")
                    command = listen_command()
                else:
                    command = listen()
                if not command:
                    continue
            else:
                command = input("\nJarvis > ").strip()
                if not command:
                    continue

            cmd_lower = command.lower()
            if cmd_lower == "exit":
                speak("Powering down, sir. I'll be here when you need me. Farewell.")
                break
            if cmd_lower in ["toggle voice", "voice mode"]:
                voice_mode = not voice_mode
                status = "enabled" if voice_mode else "disabled"
                speak(f"Voice interface {status}, sir.")
                continue

            # Use LLM if available
            if llm_online:
                try:
                    payload = llm_understand(command)
                    # Speak the witty response first (jarvis_response)
                    witty_response = payload.get("jarvis_response")
                    if witty_response:
                        speak(witty_response)
                    # Execute the action (if any)
                    action = payload.get("action")
                    if action and action != "chat":
                        params = payload.get("params", {})
                        result = executor.execute({"action": action, "params": params})
                        if result.get("success"):
                            print(f"[ACTION SUCCESS] {result['message']}")
                            logging.info(f"Action {action}: {result['message']}")
                        else:
                            print(f"[ACTION FAILED] {result['message']}")
                            # Only speak error if witty response didn't cover it
                            if "failed" not in witty_response.lower():
                                speak("I encountered an issue, sir. Check the logs.")
                    elif action == "chat":
                        # Already spoken via jarvis_response
                        pass
                except Exception as e:
                    logging.error(f"LLM error: {e}")
                    speak("My neural processor hiccuped, sir. Using backup protocols.")
                    payload = manual_parse(command, voice_mode)
                    if payload.get("jarvis_response"):
                        speak(payload["jarvis_response"])
                    if payload.get("action") and payload["action"] != "chat":
                        result = executor.execute({"action": payload["action"], "params": payload.get("params", {})})
                        if not result.get("success"):
                            speak("Backup command also failed, sir.")
            else:
                # No LLM, use manual parser only
                payload = manual_parse(command, voice_mode)
                if payload.get("jarvis_response"):
                    speak(payload["jarvis_response"])
                if payload.get("action") and payload["action"] != "chat":
                    result = executor.execute({"action": payload["action"], "params": payload.get("params", {})})
                    if not result.get("success"):
                        speak("Command failed, sir.")

        except KeyboardInterrupt:
            print("\n[Interrupted] Type 'exit' to quit.")
        except Exception as e:
            logging.exception("Main loop error")
            print(f"Unexpected error: {e}")

if __name__ == "__main__":
    main()
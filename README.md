J.A.R.V.I.S. - Personal Voice Assistant
A sophisticated, AI-powered desktop voice assistant inspired by J.A.R.V.I.S. from the MCU. Unlike traditional rule-based assistants that rely on rigid "if-else" commands, this assistant utilizes a Large Language Model (LLM) to understand natural language, extract intent, and generate witty, context-aware, and human-like responses.

Built with Python, this project is optimized to run smoothly on low-end hardware (Intel i3, 8GB RAM) by offloading LLM inference to the cloud while maintaining lightning-fast execution locally.

✨ Key Features
Conversational AI Core: Powered by Groq (Llama 3.1 8B), the assistant understands nuanced commands and responds with a witty, British-accented JARVIS persona instead of robotic confirmations.
Hyper-Realistic Voice: Utilizes Microsoft Edge-TTS (en-GB-RyanNeural) for natural, human-sounding speech, with an automatic fallback to pyttsx3 for offline mode.
Universal OS Control: Simulates keyboard presses using PyAutoGUI to scroll in any application (Chrome, WhatsApp, File Explorer) based on voice commands.
System Management: Open/close applications, control volume, take screenshots, and manage system power (lock, sleep, shutdown).
Wake Word Detection: Listens for a customizable wake word to prevent unnecessary API calls and background noise triggers.
Secure Architecture: Implements environment variables (.env) for API key management, ensuring credentials never leak into version control.
🧠 Architecture & Pipeline
The assistant follows a modular pipeline to ensure separation of concerns and maintainability:

Speech-to-Text (STT): SpeechRecognition captures audio via microphone and transcribes it using Google Web Speech API.
NLP & Intent Extraction: The transcript is sent to the Groq Cloud LLM. A strict system prompt forces the LLM to return a JSON payload containing the action, params, and a jarvis_response.
Execution: The Executor module reads the JSON and dispatches the action to the corresponding Python function in Actions.
Text-to-Speech (TTS): The jarvis_response (the witty remark) is passed to Edge-TTS, which generates and plays the audio response.
[User Speech] -> [STT (Google)] -> [LLM (Groq)] -> [JSON Payload]                                                           |                                              [Executor (Router)]                                                 |            |                                        [System Action]    [TTS (Edge-TTS)]                                        (Open App/Scroll)  (Witty Reply)
🛠️ Tech Stack
Language: Python 3.x
LLM Engine: Groq API (Llama-3.1-8B-Instant)
Speech-to-Text: SpeechRecognition (Google Web Speech API)
Text-to-Speech: Edge-TTS, Pyttsx3 (Fallback)
GUI Automation: PyAutoGUI
Audio Processing: PyAudio, Pygame
Volume Control: Pycaw
🚀 Setup and Installation
Prerequisites
Python 3.8 or higher
A working microphone
A Groq API Key (Get one free at console.groq.com)
1. Clone the Repository
bash

git clone https://github.com/garvitpathak369/Jarvis.git
cd Jarvis
2. Install Dependencies
bash

pip install -r requirements.txt
(Note: If you don't have a requirements.txt, create one with the following:)

text

groq
SpeechRecognition
pyaudio
edge-tts
pygame
pyautogui
pyttsx3
pycaw
comtypes
Pillow
python-dotenv
3. Configure Environment Variables
Create a .env file in the root directory and add your Groq API key:

env

GROQ_API_KEY=gsk_your_api_key_here
4. Run the Assistant
bash

python main.py
🎤 Usage Examples
Voice Command
Action Triggered
JARVIS Response Example
"Hey Jarvis, open YouTube"	open_website	"Opening YouTube, sir. I trust you're not going to fall down a rabbit hole of cat videos again?"
"Scroll down a bit"	scroll_page	"Adjusting the view slightly downwards, sir."
"Set volume to 50"	control_volume	"Volume set to 50%, sir. Just loud enough to ignore the rest of the world."
"Take a screenshot"	take_screenshot	"Capturing the screen, sir."
"Tell me a joke"	chat	"Why don't scientists trust atoms? Because they make up everything, sir."

🔮 Future Scope
Conversational Memory: Implement short-term memory so JARVIS remembers context from previous sentences in the same session.
OCR Screen Reading: Integrate Tesseract OCR or PyTesseract to allow JARVIS to read text currently visible on the screen.
Smart Home IoT: Integrate with Home Assistant or local HTTP APIs to control smart lights and appliances.
Offline LLM Fallback: Integrate Ollama (Llama 3B) to automatically switch to a local model if the internet drops.
📄 License
This project is open-source and available under the MIT License.

***

**Pro-Tip for your B.Tech Viva:** When your professor asks, *"Why did you use Groq instead of running the LLM locally like Ollama?"* Your answer should be: *"Running LLMs locally requires heavy GPU/CPU resources which creates latency and lag on standard machines. By decoupling the NLP inference to Groq's cloud API, the assistant achieves sub-second response times while keeping the local CPU free for STT, TTS, and system execution. This mirrors how commercial voice assistants like Alexa and Siri operate."* 

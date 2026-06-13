import os
import urllib.request
import zipfile
import sys
from config import VOSK_MODEL_DIR, VOSK_MODEL_NAME

def download_vosk():
    """Download and extract the Vosk Indian English model."""
    os.makedirs(VOSK_MODEL_DIR, exist_ok=True)
    model_path = os.path.join(VOSK_MODEL_DIR, VOSK_MODEL_NAME)
    if os.path.exists(model_path):
        print(f"Model already exists at {model_path}")
        return True
    
    zip_url = f"https://alphacephei.com/vosk/models/{VOSK_MODEL_NAME}.zip"
    zip_path = os.path.join(VOSK_MODEL_DIR, f"{VOSK_MODEL_NAME}.zip")
    
    print(f"Downloading Vosk model from {zip_url}...")
    try:
        urllib.request.urlretrieve(zip_url, zip_path)
        print("Download complete. Extracting...")
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(VOSK_MODEL_DIR)
        os.remove(zip_path)
        print(f"Model extracted to {model_path}")
        return True
    except Exception as e:
        print(f"Failed to download model: {e}")
        print("Please download manually from the URL and extract to the vosk_model folder.")
        return False

if __name__ == "__main__":
    download_vosk()
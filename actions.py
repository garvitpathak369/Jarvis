import os
import shutil
import ctypes
import subprocess
import webbrowser
import winreg
from datetime import datetime
from PIL import ImageGrab
from config import APP_MAP, PROCESS_MAP, SCREENSHOT_DIR, FILE_SANDBOX_DIR

# NEW IMPORTS for scrolling
import pyautogui
import time

# Try to import volume control libraries, gracefully degrade if missing
try:
    from comtypes import CLSCTX_ALL
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    PYCAW_AVAILABLE = True
except ImportError:
    PYCAW_AVAILABLE = False
    print("[WARNING] pycaw not installed. Volume control will be disabled.")

def _find_app_path(app_name: str) -> str:
    path = shutil.which(app_name) or shutil.which(app_name + ".exe")
    if path:
        return path
    for suffix in ["", ".exe"]:
        reg_key_name = app_name if app_name.endswith(".exe") else app_name + suffix
        try:
            key_path = rf"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\{reg_key_name}"
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key_path) as key:
                val, _ = winreg.QueryValueEx(key, "")
                if val and os.path.exists(val):
                    return val
        except OSError:
            continue
    return None

def open_app(target: str) -> dict:
    if not target:
        return {"success": False, "message": "No application target specified.", "data": {}}
    target_key = target.lower().strip()
    app_path = APP_MAP.get(target_key, target_key)
    resolved_path = _find_app_path(app_path)
    if not resolved_path and not os.path.exists(app_path):
        return {"success": False, "message": f"Application '{target}' not found.", "data": {}}
    try:
        subprocess.Popen(resolved_path or app_path)
        return {"success": True, "message": f"Launched: {target}", "data": {"app_path": resolved_path or app_path}}
    except Exception as e:
        return {"success": False, "message": f"Failed to launch: {str(e)}", "data": {}}

def close_app(target: str) -> dict:
    if not target:
        return {"success": False, "message": "No target specified.", "data": {}}
    process_name = PROCESS_MAP.get(target.lower().strip(), target)
    if not process_name.endswith(".exe"):
        process_name += ".exe"
    try:
        result = subprocess.run(["taskkill", "/f", "/im", process_name], capture_output=True, text=True, shell=True)
        if result.returncode == 0:
            return {"success": True, "message": f"Closed {process_name}", "data": {}}
        return {"success": False, "message": f"Process {process_name} not running.", "data": {}}
    except Exception as e:
        return {"success": False, "message": f"Error: {str(e)}", "data": {}}

def search_web(query: str) -> dict:
    if not query:
        return {"success": False, "message": "No query.", "data": {}}
    webbrowser.open(f"https://www.google.com/search?q={query.strip()}")
    return {"success": True, "message": f"Searched: {query}", "data": {}}

def open_website(url: str) -> dict:
    if not url:
        return {"success": False, "message": "No URL.", "data": {}}
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    webbrowser.open(url)
    return {"success": True, "message": f"Opened {url}", "data": {}}

def take_screenshot(filename: str = None) -> dict:
    try:
        os.makedirs(SCREENSHOT_DIR, exist_ok=True)
        if not filename:
            filename = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        elif not filename.lower().endswith((".png", ".jpg", ".jpeg")):
            filename += ".png"
        path = os.path.join(SCREENSHOT_DIR, filename)
        ImageGrab.grab().save(path)
        return {"success": True, "message": f"Screenshot saved: {path}", "data": {"filepath": path}}
    except Exception as e:
        return {"success": False, "message": f"Screenshot failed: {str(e)}", "data": {}}

def shutdown_system(confirmed: bool = False) -> dict:
    if not confirmed:
        return {"success": False, "message": "Confirmation required.", "data": {}}
    os.system("shutdown /s /t 10")
    return {"success": True, "message": "Shutting down in 10 seconds.", "data": {}}

def restart_system(confirmed: bool = False) -> dict:
    if not confirmed:
        return {"success": False, "message": "Confirmation required.", "data": {}}
    os.system("shutdown /r /t 10")
    return {"success": True, "message": "Restarting in 10 seconds.", "data": {}}

def sleep_system() -> dict:
    try:
        ctypes.windll.PowrProf.SetSuspendState(0, 1, 0)
        return {"success": True, "message": "Going to sleep.", "data": {}}
    except Exception as e:
        return {"success": False, "message": f"Sleep failed: {str(e)}", "data": {}}

def lock_system() -> dict:
    try:
        ctypes.windll.user32.LockWorkStation()
        return {"success": True, "message": "Workstation locked.", "data": {}}
    except Exception as e:
        return {"success": False, "message": f"Lock failed: {str(e)}", "data": {}}

def control_volume(mode: str, level: int = None) -> dict:
    if not PYCAW_AVAILABLE:
        return {"success": False, "message": "Volume control requires pycaw.", "data": {}}
    try:
        volume = AudioUtilities.GetSpeakers().EndpointVolume
        if mode in ["mute", "unmute", "toggle_mute"]:
            if mode == "mute":
                volume.SetMute(1, None)
            elif mode == "unmute":
                volume.SetMute(0, None)
            else:
                volume.SetMute(0 if volume.GetMute() else 1, None)
            return {"success": True, "message": f"Audio {mode}d.", "data": {}}
        if volume.GetMute():
            volume.SetMute(0, None)
        current = round(volume.GetMasterVolumeLevelScalar() * 100)
        if mode == "set" and level is not None:
            new_level = max(0, min(100, level))
            volume.SetMasterVolumeLevelScalar(new_level / 100.0, None)
            return {"success": True, "message": f"Volume set to {new_level}%.", "data": {"previous": current, "current": new_level}}
        elif mode == "up":
            step = level or 10
            new = min(100, current + step)
            volume.SetMasterVolumeLevelScalar(new / 100.0, None)
            return {"success": True, "message": f"Volume increased to {new}%.", "data": {}}
        elif mode == "down":
            step = level or 10
            new = max(0, current - step)
            volume.SetMasterVolumeLevelScalar(new / 100.0, None)
            return {"success": True, "message": f"Volume decreased to {new}%.", "data": {}}
        else:
            return {"success": False, "message": "Invalid volume mode.", "data": {}}
    except Exception as e:
        return {"success": False, "message": f"Volume error: {str(e)}", "data": {}}

def _validate_sandbox_path(filename: str) -> str:
    os.makedirs(FILE_SANDBOX_DIR, exist_ok=True)
    sandbox_abs = os.path.abspath(FILE_SANDBOX_DIR)
    target_abs = os.path.abspath(os.path.join(FILE_SANDBOX_DIR, filename))
    if not target_abs.startswith(sandbox_abs):
        raise PermissionError("Path traversal denied.")
    return target_abs

def create_file(filename: str, content: str = "") -> dict:
    if not filename:
        return {"success": False, "message": "No filename.", "data": {}}
    try:
        path = _validate_sandbox_path(filename)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return {"success": True, "message": f"Created {filename}", "data": {"path": path}}
    except Exception as e:
        return {"success": False, "message": str(e), "data": {}}

def delete_file(filename: str) -> dict:
    if not filename:
        return {"success": False, "message": "No filename.", "data": {}}
    try:
        path = _validate_sandbox_path(filename)
        if not os.path.exists(path):
            return {"success": False, "message": "File not found.", "data": {}}
        os.remove(path)
        return {"success": True, "message": f"Deleted {filename}", "data": {}}
    except Exception as e:
        return {"success": False, "message": str(e), "data": {}}

def rename_file(old_name: str, new_name: str) -> dict:
    if not old_name or not new_name:
        return {"success": False, "message": "Both names required.", "data": {}}
    try:
        old_path = _validate_sandbox_path(old_name)
        new_path = _validate_sandbox_path(new_name)
        if not os.path.exists(old_path):
            return {"success": False, "message": "Source not found.", "data": {}}
        if os.path.exists(new_path):
            return {"success": False, "message": "Destination already exists.", "data": {}}
        os.rename(old_path, new_path)
        return {"success": True, "message": f"Renamed to {new_name}", "data": {}}
    except Exception as e:
        return {"success": False, "message": str(e), "data": {}}

# ==========================================
# NEW UNIVERSAL SCROLLING FUNCTION
# ==========================================
def scroll_page(direction: str = "down", amount: int = 3) -> dict:
    """
    Simulates keyboard scrolling on the currently active window.
    Amount determines how many times the key is pressed.
    """
    try:
        time.sleep(0.5) # Grace period so TTS doesn't overlap
        
        if direction.lower() in ["down", "bottom"]:
            for _ in range(amount):
                pyautogui.press('pagedown')
                time.sleep(0.2)
                
        elif direction.lower() in ["up", "top"]:
            for _ in range(amount):
                pyautogui.press('pageup')
                time.sleep(0.2)
                
        return {"success": True, "message": f"Scrolled {direction} {amount} times.", "data": {}}
        
    except Exception as e:
        return {"success": False, "message": f"Scroll error: {str(e)}", "data": {}}
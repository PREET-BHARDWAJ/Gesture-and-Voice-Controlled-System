import speech_recognition as sr
import pyautogui
import subprocess
import sys
import os
import webbrowser
from datetime import datetime
from virtual_keyboard import CustomKeyboard

# Keep track of keyboard process and voice assistant state
keyboard_process = None
voice_active = True  # Flag to control voice assistant loop

def start_voice_control():
    global keyboard_process, voice_active
    r = sr.Recognizer()

    while voice_active:
        try:
            with sr.Microphone() as source:
                print("🎙 Listening...")
                audio = r.listen(source)

            cmd = r.recognize_google(audio).lower()
            print(f"🗣 You said: {cmd}")

            # --------- MOUSE ACTIONS ----------
            if "click" in cmd and "right" not in cmd and "double" not in cmd:
                pyautogui.click()
                print("✅ Left Click")
            elif "right click" in cmd:
                pyautogui.rightClick()
                print("✅ Right Click")
            elif "double click" in cmd:
                pyautogui.doubleClick()
                print("✅ Double Click")

            # --------- KEYBOARD ----------
            if "open keyboard" in cmd:
                CustomKeyboard.open_keyboard()

            elif "close keyboard" in cmd:
                CustomKeyboard.close_keyboard()

            # --------- APPLICATIONS ----------
            elif "open notepad" in cmd:
                os.system("notepad")
            elif "open google" in cmd:
                webbrowser.open("https://www.google.com")

            # --------- TIME ----------
            elif "time" in cmd:
                now = datetime.now().strftime("%H:%M:%S")
                print(f"Current time: {now}")

            # --------- STOP VOICE ASSISTANT ----------
            elif "and" in cmd or "stop" in cmd:
                voice_active = False
                print(" *****Voice assistant stopped")
                if keyboard_process and keyboard_process.poll() is None:
                    keyboard_process.terminate()
                    keyboard_process = None
                break

                # --------- EXIT PROGRAM (Global Shutdown) ----------
            elif any(word in cmd for word in ["exit program", "exit", "close program", "stop system"]):
                print("👋 Goodbye!")
                os._exit(0)

        except sr.UnknownValueError:
            print("❌ Could not understand audio")
        except sr.RequestError as e:
            print(f"❌ Speech recognition error; {e}")

if __name__ == "__main__":
    start_voice_control()

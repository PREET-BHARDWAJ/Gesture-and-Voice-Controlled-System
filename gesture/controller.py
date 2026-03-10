import pyautogui
import time
from gesture.gestures import Gest
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
import subprocess
import sys

pyautogui.FAILSAFE = False

class Controller:
    prev_hand = None
    flag = False

    # Scroll
    scroll_accumulator = 0
    SCROLL_THRESHOLD = 40

    # Volume (ROCK gesture)
    volume_prev_y = None
    VOLUME_STEP = 0.05
    VOLUME_DELAY = 0.3
    last_volume_time = 0

    # Voice (PALM hold)
    palm_start_time = None
    voice_triggered = False
    VOICE_HOLD_TIME = 4  # seconds

    # ---------------- POSITION ----------------
    @staticmethod
    def get_position(hand):
        sx, sy = pyautogui.size()
        x = int(hand.landmark[9].x * sx)
        y = int(hand.landmark[9].y * sy)

        if Controller.prev_hand is None:
            Controller.prev_hand = (x, y)

        dx = x - Controller.prev_hand[0]
        dy = y - Controller.prev_hand[1]
        Controller.prev_hand = (x, y)

        return dx, dy

    # ---------------- VOLUME ----------------
    @staticmethod
    def change_volume(delta):
        try:
            volume = AudioUtilities.GetSpeakers().EndpointVolume
            current = volume.GetMasterVolumeLevelScalar()
            current = max(0.0, min(1.0, current + delta))
            volume.SetMasterVolumeLevelScalar(current, None)
        except Exception as e:
            print("Volume Error:", e)

    # ---------------- VOICE ----------------
    @staticmethod
    def start_voice_assistant():
        try:
            subprocess.Popen([sys.executable, "voice_control.py"])
            print("🎤 Voice Assistant Activated")
        except Exception as e:
            print("Voice Error:", e)

    # ---------------- MAIN HANDLER ----------------
    @staticmethod
    def handle_controls(gesture, hand):

        # ---------- PALM → VOICE ----------
        if gesture == Gest.PALM:
            now = time.time()
            if Controller.palm_start_time is None:
                Controller.palm_start_time = now
                Controller.voice_triggered = False
            else:
                held_time = now - Controller.palm_start_time
                if held_time >= Controller.VOICE_HOLD_TIME and not Controller.voice_triggered:
                    Controller.start_voice_assistant()
                    Controller.voice_triggered = True
            return
        else:
            # Reset if hand leaves PALM gesture
            Controller.palm_start_time = None
            Controller.voice_triggered = False

        dx, dy = Controller.get_position(hand)

        # ---------- CURSOR ----------
        if gesture == Gest.V_GEST:
            Controller.flag = True
            px, py = pyautogui.position()
            pyautogui.moveTo(px + dx * 2, py + dy * 2, duration=0.01)

        # ---------- SCROLL ----------
        elif gesture == Gest.FIST:
            Controller.scroll_accumulator += -dy * 8
            if abs(Controller.scroll_accumulator) > Controller.SCROLL_THRESHOLD:
                pyautogui.scroll(int(Controller.scroll_accumulator))
                Controller.scroll_accumulator = 0

        # ---------- VOLUME (ROCK GESTURE) ----------
        elif gesture == Gest.ROCK:
            y = hand.landmark[8].y
            if Controller.volume_prev_y is None:
                Controller.volume_prev_y = y
                return

            dy = Controller.volume_prev_y - y
            Controller.volume_prev_y = y

            now = time.time()
            if now - Controller.last_volume_time < Controller.VOLUME_DELAY:
                return

            if dy > 0.03:
                Controller.change_volume(+Controller.VOLUME_STEP)
                Controller.last_volume_time = now
                print("🔊 Volume Up")
            elif dy < -0.03:
                Controller.change_volume(-Controller.VOLUME_STEP)
                Controller.last_volume_time = now
                print("🔉 Volume Down")
        else:
            Controller.volume_prev_y = None

        # ---------- LEFT CLICK ----------
        if gesture == Gest.INDEX and Controller.flag:
            pyautogui.click()
            Controller.flag = False

        # ---------- RIGHT CLICK ----------
        elif gesture == Gest.MID and Controller.flag:
            pyautogui.rightClick()
            Controller.flag = False

        # ---------- DOUBLE CLICK ----------
        elif gesture == Gest.TWO_FINGER_CLOSED and Controller.flag:
            pyautogui.doubleClick()
            Controller.flag = False

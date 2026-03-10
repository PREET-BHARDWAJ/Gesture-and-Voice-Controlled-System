import tkinter as tk
from PIL import Image, ImageTk
import cv2
import mediapipe as mp
import pyttsx3
import time
import subprocess
from google.protobuf.json_format import MessageToDict
import sys

from gesture.hand_recognition import HandRecog
from gesture.gestures import Gest, HLabel
from gesture.controller import Controller

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils


class SmartGestureControlSystem:

    def __init__(self):

        self.root = tk.Tk()
        self.root.title("Visionary HCI App")
        self.root.geometry("1050x680")
        self.root.configure(bg="#020617")

        self.cap = None
        self.running = False
        self.voice_process = None

        # FPS variables
        self.prev_time = time.time()
        self.frame_count = 0

        # Gesture stabilization
        self.prev_gesture = None
        self.gesture_count = 0
        self.gesture_threshold = 5

        self.engine = pyttsx3.init()

        self.create_ui()

    # ---------- Button Style ----------

    def create_button(self, parent, text, color, command):

        btn = tk.Button(
            parent,
            text=text,
            font=("Segoe UI", 12, "bold"),
            bg=color,
            fg="white",
            width=17,
            height=2,
            bd=0,
            cursor="hand2",
            command=command
        )

        def on_enter(e):
            btn["bg"] = "#38bdf8"

        def on_leave(e):
            btn["bg"] = color

        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)

        return btn

    # ---------- UI ----------

    def create_ui(self):

        title = tk.Label(
            self.root,
            text="GESTURE & VOICE CONTROLLED SYSTEM",
            font=("Segoe UI", 22, "bold"),
            fg="#22d3ee",
            bg="#020617"
        )
        title.pack(pady=10)

        camera_container = tk.Frame(self.root, bg="#020617")
        camera_container.pack()

        camera_border = tk.Frame(camera_container, bg="#22d3ee", padx=3, pady=3)
        camera_border.pack()

        camera_frame = tk.Frame(camera_border, width=760, height=360, bg="black")
        camera_frame.pack()
        camera_frame.pack_propagate(False)

        self.camera = tk.Label(
            camera_frame,
            text="Camera Preview",
            font=("Segoe UI", 18),
            fg="gray",
            bg="black"
        )
        self.camera.pack(expand=True)

        # Status Panel
        status_panel = tk.Frame(self.root, bg="#0f172a", padx=20, pady=10)
        status_panel.pack(pady=15)

        self.status = tk.Label(
            status_panel,
            text="Status : Offline",
            font=("Segoe UI", 13, "bold"),
            fg="#ef4444",
            bg="#0f172a"
        )
        self.status.pack(side="left", padx=20)

        self.gesture = tk.Label(
            status_panel,
            text="Gesture : None",
            font=("Segoe UI", 13, "bold"),
            fg="#22d3ee",
            bg="#0f172a"
        )
        self.gesture.pack(side="left", padx=20)

        self.fps_label = tk.Label(
            status_panel,
            text="FPS : 0",
            font=("Segoe UI", 13, "bold"),
            fg="#facc15",
            bg="#0f172a"
        )
        self.fps_label.pack(side="left", padx=20)

        # Buttons
        btn_frame = tk.Frame(self.root, bg="#020617")
        btn_frame.pack(pady=20)

        self.start_btn = self.create_button(
            btn_frame,
            "Start Gesture",
            "#3b82f6",
            self.toggle_gesture
        )
        self.start_btn.grid(row=0, column=0, padx=10)

        self.create_button(
            btn_frame,
            "Voice Control",
            "#6366f1",
            self.run_voice
        ).grid(row=0, column=1, padx=10)

        self.create_button(
            btn_frame,
            "Virtual Keyboard",
            "#ef4444",
            self.open_keyboard
        ).grid(row=0, column=2, padx=10)

        self.create_button(
            btn_frame,
            "Terminate",
            "#f97316",
            self.terminate_system
        ).grid(row=0, column=3, padx=10)

        footer = tk.Frame(self.root, bg="#020617")
        footer.pack(side="bottom", fill="x", pady=10)

        tk.Label(
            footer,
            text="@2026// PNLD SYSTEM",
            font=("Segoe UI", 10, "bold"),
            fg="#94a3b8",
            bg="#020617"
        ).pack()

    # ---------- Toggle Gesture ----------

    def toggle_gesture(self):

        if not self.running:
            self.start_system()
            self.start_btn.config(text="Stop Gesture", bg="#ef4444")
        else:
            self.stop_system()
            self.start_btn.config(text="Start Gesture", bg="#3b82f6")

    # ---------- Voice ----------

    def run_voice(self):
        self.voice_process = subprocess.Popen([sys.executable, "voice_control.py"])

    # ---------- Virtual Keyboard ----------

    def open_keyboard(self):
        from virtual_keyboard import CustomKeyboard
        CustomKeyboard.open_keyboard()

    # ---------- Hand Classification ----------

    def classify_hands(self, results):

        left, right = None, None

        for idx, hand in enumerate(results.multi_handedness):

            label = MessageToDict(hand)['classification'][0]['label']

            if label == 'Right':
                right = results.multi_hand_landmarks[idx]
            else:
                left = results.multi_hand_landmarks[idx]

        return right, left

    # ---------- Start System ----------

    def start_system(self):

        self.cap = cv2.VideoCapture(0)

        if not self.cap.isOpened():
            self.status.config(text="Camera Not Found", fg="red")
            return

        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        self.running = True
        self.status.config(text="Status : Online", fg="lime")

        self.handmajor = HandRecog(HLabel.MAJOR)
        self.handminor = HandRecog(HLabel.MINOR)

        self.hands = mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            model_complexity=0,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )

        self.update_camera()

    # ---------- Stop System ----------

    def stop_system(self):

        self.running = False

        if self.cap:
            self.cap.release()
            self.cap = None

        self.camera.configure(image="", text="Camera Preview")
        self.status.config(text="Status : Offline", fg="#ef4444")

    # ---------- Camera Loop ----------

    def update_camera(self):

        if not self.running:
            return

        ret, frame = self.cap.read()

        if ret:

            frame = cv2.flip(frame, 1)
            frame = cv2.resize(frame, (760, 360))

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.hands.process(rgb)

            if results and results.multi_hand_landmarks:

                right, left = self.classify_hands(results)

                self.handmajor.update_hand_result(right)
                self.handminor.update_hand_result(left)

                self.handmajor.set_finger_state()
                self.handminor.set_finger_state()

                gesture = self.handminor.get_gesture()

                if gesture == Gest.PINCH_MINOR:
                    Controller.handle_controls(gesture, self.handminor.hand_result)
                else:
                    gesture = self.handmajor.get_gesture()
                    Controller.handle_controls(gesture, self.handmajor.hand_result)

                # Gesture Stabilization
                if gesture == self.prev_gesture:
                    self.gesture_count += 1
                else:
                    self.gesture_count = 0

                self.prev_gesture = gesture

                if self.gesture_count > self.gesture_threshold:
                    self.gesture.config(
                        text=f"Gesture : {gesture}",
                        fg="#22c55e" if gesture != "None" else "#22d3ee"
                    )

                for hand in results.multi_hand_landmarks:
                    mp_drawing.draw_landmarks(
                        frame,
                        hand,
                        mp_hands.HAND_CONNECTIONS
                    )

            # Smooth FPS
            self.frame_count += 1
            current = time.time()

            if current - self.prev_time >= 1:
                fps = self.frame_count
                self.fps_label.config(text=f"FPS : {fps}")
                self.frame_count = 0
                self.prev_time = current

            display = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            img = Image.fromarray(display)
            imgtk = ImageTk.PhotoImage(img)

            self.camera.imgtk = imgtk
            self.camera.configure(image=imgtk, text="")

        self.root.after(10, self.update_camera)

    # ---------- Terminate ----------

    def terminate_system(self):

        self.running = False

        if self.cap:
            self.cap.release()

        if self.voice_process:
            self.voice_process.terminate()

        self.root.destroy()

    # ---------- Run ----------

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = SmartGestureControlSystem()
    app.run()
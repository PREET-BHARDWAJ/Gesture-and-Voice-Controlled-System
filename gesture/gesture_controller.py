import cv2
import mediapipe as mp
from google.protobuf.json_format import MessageToDict

from gesture.hand_recognition import HandRecog
from gesture.gestures import Gest, HLabel
from gesture.controller import Controller


mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils


class GestureController:

    def __init__(self):

        self.cap = cv2.VideoCapture(0)

        self.hands = mp_hands.Hands(max_num_hands=2)

        self.handmajor = HandRecog(HLabel.MAJOR)
        self.handminor = HandRecog(HLabel.MINOR)

    # ================= CLASSIFY HAND =================

    def classify_hands(self, results):

        left, right = None, None

        for idx, hand in enumerate(results.multi_handedness):

            label = MessageToDict(hand)['classification'][0]['label']

            if label == 'Right':
                right = results.multi_hand_landmarks[idx]
            else:
                left = results.multi_hand_landmarks[idx]

        return right, left

    # ================= GET FRAME FOR UI =================

    def get_frame(self):

        success, frame = self.cap.read()

        if not success:
            return None

        frame = cv2.flip(frame, 1)

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        result = self.hands.process(rgb)

        if result.multi_hand_landmarks:

            right, left = self.classify_hands(result)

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

            for h in result.multi_hand_landmarks:
                mp_drawing.draw_landmarks(frame, h, mp_hands.HAND_CONNECTIONS)

        return frame

    # ================= RELEASE CAMERA =================

    def release(self):

        self.cap.release()
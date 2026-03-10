import os
import subprocess

class CustomKeyboard:

    @staticmethod
    def open_keyboard():
        try:
            subprocess.Popen("osk.exe", shell=True)
            print("🖥️ System On-Screen Keyboard Opened")
        except Exception as e:
            print("Keyboard open error:", e)

    @staticmethod
    def close_keyboard():
        try:
            os.system("taskkill /F /IM osk.exe /T")
            print("--> System On-Screen Keyboard Closed Successfully <--")
        except Exception as e:
            print(f"Error while closing keyboard: {e}")


if __name__ == "__main__":
    CustomKeyboard.open_keyboard()

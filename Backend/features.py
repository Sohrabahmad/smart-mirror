

import os
import re
import sqlite3
import struct
import time
import webbrowser
from playsound import playsound
import eel
import pyaudio
import pyautogui as autogui

from Backend.command import speak
from Backend.config import ASSISTANT_NAME
import pywhatkit as kit
import pvporcupine

from Backend.helper import extract_yt_term 

# ✅ ADD THIS IMPORT
from Backend.emotion_detection import start_emotion_detection

conn = sqlite3.connect("mirror.db")
cursor = conn.cursor()


# =========================
# 🔊 Assistant Sound
# =========================
@eel.expose
def playAssistantSound():
    music_dir="Frontend\\assests\\audio\\mirrormusic1.mp3"
    playsound(music_dir)


# =========================
# 😄 EMOTION DETECTION COMMAND (NEW)
# =========================
def detectEmotionCommand(query):
    if "detect my face" in query or "emotion detection" in query:
        speak("Starting emotion detection")
        start_emotion_detection()
        return True   # ✅ important
    return False


# =========================
# 🖥️ OPEN COMMAND
# =========================
def openCommand(query):

    # ✅ FIRST CHECK EMOTION COMMAND
    if detectEmotionCommand(query):
        return

    query = query.replace(ASSISTANT_NAME, "")
    query = query.replace("open", "")
    query = query.lower().strip()

    if query != "":
        try:
            cursor.execute(
                'SELECT path FROM sys_command WHERE name = ?',
                (query,)
            )
            results = cursor.fetchall()

            if results:
                speak("Opening " + query)
                os.startfile(results[0][0])

            else:
                cursor.execute(
                    'SELECT url FROM web_command WHERE name = ?',
                    (query,)
                )
                results = cursor.fetchall()

                if results:
                    speak("Opening " + query)
                    webbrowser.open(results[0][0])
                else:
                    speak("Opening " + query)
                    try:
                        os.system("start " + query)
                    except:
                        speak("Not found")
        except Exception as e:
            speak("Something went wrong")
            print("Error:", e)


# =========================
# ▶️ YOUTUBE
# =========================
def playYoutube(query):

    # ✅ ALSO CHECK HERE (important)
    if detectEmotionCommand(query):
        return

    search_term = extract_yt_term(query)
    if not search_term:
        search_term = query

    speak("Playing " + search_term + " on youtube")
    kit.playonyt(search_term)


# =========================
# 🎤 HOTWORD DETECTION
# =========================
def hotword():
    porcupine = None
    paud = None
    audio_stream = None
    try:
        porcupine = pvporcupine.create(keywords=["jarvis", "alexa"])

        paud = pyaudio.PyAudio()
        audio_stream = paud.open(
            rate=porcupine.sample_rate,
            channels=1,
            format=pyaudio.paInt16,
            input=True,
            frames_per_buffer=porcupine.frame_length
        )

        print("Listening for hotwords: 'jarvis' or 'alexa'...")

        while True:
            pcm = audio_stream.read(porcupine.frame_length, exception_on_overflow=False)
            pcm = struct.unpack_from("h" * porcupine.frame_length, pcm)

            keyword_index = porcupine.process(pcm)

            if keyword_index >= 0:
                print("Hotword detected!")

                autogui.keyDown("win")
                autogui.press("j")
                time.sleep(2)
                autogui.keyUp("win")

    except KeyboardInterrupt:
        print("Stopped by user.")
    except Exception as e:
        print("Error:", e)
    finally:
        if porcupine is not None:
            porcupine.delete()
        if audio_stream is not None:
            audio_stream.close()
        if paud is not None:
            paud.terminate()
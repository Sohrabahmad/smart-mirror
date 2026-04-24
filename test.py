import struct
import pyaudio
import pvporcupine
import pyautogui
import time

def hotword():
    try:
        # ✅ No access key needed in v1.9.5
        porcupine = pvporcupine.create(
            keyword_paths=[
                r"C:\Users\Dell\Documents\project\Smart Mirror\Frontend\assests\ok-mirror_en_windows_v3_0_0.ppn"
            ]
        )

        pa = pyaudio.PyAudio()
        audio_stream = pa.open(
            rate=porcupine.sample_rate,
            channels=1,
            format=pyaudio.paInt16,
            input=True,
            frames_per_buffer=porcupine.frame_length
        )

        print("✅ Listening for hotword: 'mirror'...")

        while True:
            pcm = audio_stream.read(porcupine.frame_length, exception_on_overflow=False)
            pcm = struct.unpack_from("h" * porcupine.frame_length, pcm)
            result = porcupine.process(pcm)

            if result:
                print("🎤 Hotword detected!")
                pyautogui.keyDown("win")
                pyautogui.press("j")
                time.sleep(2)
                pyautogui.keyUp("win")

    except KeyboardInterrupt:
        print("🛑 Stopped by user.")
    finally:
        if porcupine:
            porcupine.delete()
        if audio_stream:
            audio_stream.close()
        if pa:
            pa.terminate()

if __name__ == "__main__":
    hotword()

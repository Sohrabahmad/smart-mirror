import cv2
import numpy as np
from tensorflow.keras.models import load_model
import tkinter as tk

# ✅ Load Haar Cascade
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
)

# ✅ Load trained model
model = load_model(r"C:\Users\Dell\Desktop\Smart Mirror\Backend\emotion_model.keras")

# ✅ Emotion classes
classes = ['Angry', 'Disgust', 'Fear', 'Happy', 'Neutral', 'Sad', 'Surprise']


# =========================
# ✅ PREPROCESS FUNCTION
# =========================
def preprocess_face(face_img):
    face = cv2.resize(face_img, (48, 48))
    face = face / 255.0
    face = np.expand_dims(face, axis=-1)
    face = np.expand_dims(face, axis=0)
    return face


# =========================
# ✅ PREDICT FUNCTION
# =========================
def predict_emotion(face_img):
    processed = preprocess_face(face_img)
    prediction = model.predict(processed, verbose=0)
    return classes[np.argmax(prediction)]


# =========================
# ✅ MAIN FUNCTION (IMPORTANT)
# =========================
def start_emotion_detection():

    window_name = "Emotion Detection"

    # Create window
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)

    # Set window size
    window_width = 800
    window_height = 600
    cv2.resizeWindow(window_name, window_width, window_height)

    # Show dummy frame to force window creation
    dummy = np.zeros((window_height, window_width, 3), dtype=np.uint8)
    cv2.imshow(window_name, dummy)
    cv2.waitKey(1)

    # Get screen size
    root = tk.Tk()
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    root.destroy()

    # Center position
    x_pos = int((screen_width - window_width) / 2)
    y_pos = int((screen_height - window_height) / 2)

    cv2.moveWindow(window_name, x_pos, y_pos)

    # Bring to front
    cv2.setWindowProperty(window_name, cv2.WND_PROP_TOPMOST, 1)

    # Start webcam
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Error: Camera not working")
        return

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Resize frame
        frame = cv2.resize(frame, (window_width, window_height))

        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # Detect faces
        faces = face_cascade.detectMultiScale(gray, minNeighbors=10)

        for (x, y, w, h) in faces:
            face_gray = gray[y:y+h, x:x+w]
            label = predict_emotion(face_gray)

            # Draw rectangle
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)

            # Show emotion label
            cv2.putText(frame, label, (x, y-10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9,
                        (0, 255, 0), 2)

        # Show output
        cv2.imshow(window_name, frame)

        # Press Q to exit
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Cleanup
    cap.release()
    cv2.destroyAllWindows()




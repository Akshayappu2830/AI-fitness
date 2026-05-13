import cv2
import mediapipe as mp
import numpy as np
from datetime import datetime
from backend.database.db import db
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose

# Function to calculate angle
def calculate_angle(a, b, c):
    a = np.array(a)
    b = np.array(b)
    c = np.array(c)

    radians = np.arctan2(c[1]-b[1], c[0]-b[0]) - \
              np.arctan2(a[1]-b[1], a[0]-b[0])

    angle = np.abs(radians * 180.0 / np.pi)

    if angle > 180:
        angle = 360 - angle

    return angle

cap = cv2.VideoCapture(0)

counter = 0
stage = None
feedback = ""
last_saved_reps = 0

with mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5) as pose:
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        # Convert to RGB
        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(image)

        try:
            landmarks = results.pose_landmarks.landmark

            # Get coordinates (LEFT arm)
            shoulder = [landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].x,
                        landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].y]

            elbow = [landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].x,
                     landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].y]

            wrist = [landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].x,
                     landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].y]

            # Calculate angle
            angle = calculate_angle(shoulder, elbow, wrist)

            # -------------------------------
            # REP COUNT LOGIC
            # -------------------------------
            if angle > 160:
                stage = "down"

            if angle < 40 and stage == "down":
                stage = "up"
                counter += 1

                print("Counter:", counter, "Last:", last_saved_reps)

    # ✅ SAVE HERE (inside this block)
                if counter != last_saved_reps:
                     print("Saving...")
                     db.workouts.insert_one({
                        "reps": counter,
                        "time": datetime.now()
                     })
                     print("Saved to DB:", counter)
                     last_saved_reps = counter  

            # -------------------------------
            # FEEDBACK LOGIC
            # -------------------------------
            if angle > 160:
                feedback = "Lower your arm fully"
            elif angle < 40:
                feedback = "Good rep!"
            else:
                feedback = "Lift higher"

        except:
            pass

        # -------------------------------
        # DISPLAY
        # -------------------------------
        cv2.putText(frame, f'Reps: {counter}', (10, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)

        cv2.putText(frame, feedback, (10, 100),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 2)

        # Draw skeleton
        if results.pose_landmarks:
            mp_drawing.draw_landmarks(
                frame,
                results.pose_landmarks,
                mp_pose.POSE_CONNECTIONS
            )

        cv2.imshow("AI Fitness Trainer", frame)

        if cv2.waitKey(10) & 0xFF == ord('q'):
            break

cap.release()
cv2.destroyAllWindows()
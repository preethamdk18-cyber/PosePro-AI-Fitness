import cv2
import mediapipe as mp
import numpy as np
import time
import math

# MediaPipe setup
BaseOptions = mp.tasks.BaseOptions
PoseLandmarker = mp.tasks.vision.PoseLandmarker
PoseLandmarkerOptions = mp.tasks.vision.PoseLandmarkerOptions
RunningMode = mp.tasks.vision.RunningMode

MODEL_PATH = "models/pose_landmarker_lite.task"

# Calculate angle between three body points
def calculate_angle(a, b, c):
    a = np.array(a)
    b = np.array(b)
    c = np.array(c)

    radians = math.atan2(c[1] - b[1], c[0] - b[0]) - \
              math.atan2(a[1] - b[1], a[0] - b[0])

    angle = abs(radians * 180.0 / math.pi)

    if angle > 180:
        angle = 360 - angle

    return angle


# Body skeleton connections
connections = [
    (11, 12), (11, 13), (13, 15),
    (12, 14), (14, 16),
    (11, 23), (12, 24), (23, 24),
    (23, 25), (25, 27), (27, 29),
    (27, 31), (24, 26), (26, 28),
    (28, 30), (28, 32)
]

# Squat variables
counter = 0
stage = "STANDING"
feedback = "Stand straight"

# Configure pose detector
options = PoseLandmarkerOptions(
    base_options=BaseOptions(
        model_asset_path=MODEL_PATH
    ),
    running_mode=RunningMode.VIDEO,
    num_poses=1
)

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Camera not working!")
    exit()

print("PosePro Squat Checker Started!")
print("Press Q to exit.")

try:
    with PoseLandmarker.create_from_options(options) as landmarker:

        while True:
            success, frame = camera.read()

            if not success:
                print("Cannot read camera!")
                break

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            image = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=rgb
            )

            timestamp = time.monotonic_ns() // 1_000_000

            result = landmarker.detect_for_video(
                image, timestamp
            )

            if result.pose_landmarks:

                landmarks = result.pose_landmarks[0]

                height, width, _ = frame.shape

                # Draw skeleton
                for start, end in connections:
                    p1 = landmarks[start]
                    p2 = landmarks[end]

                    if p1.visibility > 0.5 and p2.visibility > 0.5:
                        x1, y1 = int(p1.x * width), int(p1.y * height)
                        x2, y2 = int(p2.x * width), int(p2.y * height)

                        cv2.line(
                            frame, (x1, y1), (x2, y2),
                            (0, 255, 0), 3
                        )

                for point in landmarks:
                    if point.visibility > 0.5:
                        x = int(point.x * width)
                        y = int(point.y * height)
                        cv2.circle(frame, (x, y), 5, (0, 0, 255), -1)

                # Select the more visible leg
                left = [landmarks[23], landmarks[25], landmarks[27]]
                right = [landmarks[24], landmarks[26], landmarks[28]]

                left_visibility = min(p.visibility for p in left)
                right_visibility = min(p.visibility for p in right)

                leg = left if left_visibility >= right_visibility else right
                visibility = max(left_visibility, right_visibility)

                if visibility > 0.5:

                    hip = leg[0]
                    knee = leg[1]
                    ankle = leg[2]
                                        # Back posture measurement
                    shoulder_index = 11 if left_visibility >= right_visibility else 12
                    shoulder = landmarks[shoulder_index]

                    torso_angle = None

                    if shoulder.visibility > 0.5 and hip.visibility > 0.5:
                        torso_angle = math.degrees(
                            math.atan2(
                                abs(shoulder.x - hip.x),
                                abs(shoulder.y - hip.y)
                            )
                        )
                        back_feedback = "Back not visible"

                    if torso_angle is not None:
                        if torso_angle < 15:
                            back_feedback = "Good back posture"
                        elif torso_angle < 30:
                            back_feedback = "Slightly lean forward"
                        else:
                            back_feedback = "Keep your back straight"

                    angle = calculate_angle(
                        [hip.x, hip.y],
                        [knee.x, knee.y],
                        [ankle.x, ankle.y]
                    )

                    # Squat state detection
                    if angle > 160:
                        if stage == "DOWN":
                            counter += 1
                            stage = "STANDING"

                        feedback = "Good! Stand straight"

                    elif angle < 100:
                        stage = "DOWN"
                        feedback = "Squat detected!"

                    else:
                        feedback = "Keep moving"

                    cv2.putText(
                        frame,
                        f"Knee Angle: {int(angle)}",
                        (20, 90),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8,
                        (255, 255, 0),
                        2
                    )
                    if torso_angle is not None:
                        cv2.putText(
                            frame,
                            f"Back Angle: {int(torso_angle)}",
                            (20, 175),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.7,
                            (255, 255, 0),
                            2
                        )

                    cv2.putText(
                        frame,
                        back_feedback,
                        (20, 210),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (0, 255, 255),
                        2
                    )

                else:
                    feedback = "Move into camera view"

                cv2.putText(
                    frame,
                    f"Squats: {counter}",
                    (20, 45),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 255, 0),
                    3
                )

                cv2.putText(
                    frame,
                    feedback,
                    (20, 135),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 255),
                    2
                )

            else:
                cv2.putText(
                    frame,
                    "No body detected",
                    (20, 45),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 0, 255),
                    2
                )

            cv2.imshow("PosePro - Squat Checker", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

finally:
    camera.release()
    cv2.destroyAllWindows()

import cv2
import mediapipe as mp
import time

# MediaPipe Tasks setup
BaseOptions = mp.tasks.BaseOptions
PoseLandmarker = mp.tasks.vision.PoseLandmarker
PoseLandmarkerOptions = mp.tasks.vision.PoseLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

# Model location
MODEL_PATH = "models/pose_landmarker_lite.task"

# Body connections
connections = [
    (11, 12), (11, 13), (13, 15),
    (12, 14), (14, 16),
    (11, 23), (12, 24), (23, 24),
    (23, 25), (25, 27), (27, 29),
    (27, 31), (24, 26), (26, 28),
    (28, 30), (28, 32)
]

# Configure AI
options = PoseLandmarkerOptions(
    base_options=BaseOptions(
        model_asset_path=MODEL_PATH
    ),
    running_mode=VisionRunningMode.VIDEO,
    num_poses=1
)

# Open webcam
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Camera not working!")
    exit()

print("PosePro AI started!")
print("Press Q to exit.")

try:
    with PoseLandmarker.create_from_options(options) as landmarker:

        while True:
            success, frame = camera.read()

            if not success:
                print("Cannot read camera!")
                break

            rgb_frame = cv2.cvtColor(
                frame, cv2.COLOR_BGR2RGB
            )

            mp_image = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=rgb_frame
            )

            timestamp = time.monotonic_ns() // 1_000_000

            result = landmarker.detect_for_video(
                mp_image, timestamp
            )

            # Draw detected body
            if result.pose_landmarks:

                for landmarks in result.pose_landmarks:

                    height, width, _ = frame.shape

                    for start, end in connections:
                        p1 = landmarks[start]
                        p2 = landmarks[end]

                        if (p1.visibility > 0.5 and
                                p2.visibility > 0.5):

                            x1 = int(p1.x * width)
                            y1 = int(p1.y * height)
                            x2 = int(p2.x * width)
                            y2 = int(p2.y * height)

                            cv2.line(
                                frame,
                                (x1, y1),
                                (x2, y2),
                                (0, 255, 0),
                                3
                            )

                    for point in landmarks:
                        if point.visibility > 0.5:
                            x = int(point.x * width)
                            y = int(point.y * height)

                            cv2.circle(
                                frame,
                                (x, y),
                                5,
                                (0, 0, 255),
                                -1
                            )

                cv2.putText(
                    frame,
                    "BODY DETECTED",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 255, 0),
                    2
                )

            cv2.imshow(
                "PosePro - AI Body Detection",
                frame
            )

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

finally:
    camera.release()
    cv2.destroyAllWindows()


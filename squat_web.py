import streamlit as st
import cv2
import mediapipe as mp
import numpy as np
import av
import time
import math
from pathlib import Path
from streamlit_webrtc import VideoProcessorBase, webrtc_streamer


MODEL_PATH = str(
    Path(__file__).resolve().parent
    / "models"
    / "pose_landmarker_lite.task"
)

connections = [
    (11, 12), (11, 13), (13, 15),
    (12, 14), (14, 16),
    (11, 23), (12, 24), (23, 24),
    (23, 25), (25, 27), (27, 29),
    (27, 31), (24, 26), (26, 28),
    (28, 30), (28, 32)
]


def calculate_angle(a, b, c):
    a = np.array(a)
    b = np.array(b)
    c = np.array(c)

    radians = (
        math.atan2(c[1] - b[1], c[0] - b[0])
        - math.atan2(a[1] - b[1], a[0] - b[0])
    )

    angle = abs(radians * 180.0 / math.pi)

    if angle > 180:
        angle = 360 - angle

    return angle


class SquatProcessor(VideoProcessorBase):

    def __init__(self):
        self.counter = 0
        self.stage = "STANDING"
        self.feedback = "Stand straight"

        BaseOptions = mp.tasks.BaseOptions
        PoseLandmarker = mp.tasks.vision.PoseLandmarker
        PoseLandmarkerOptions = mp.tasks.vision.PoseLandmarkerOptions
        RunningMode = mp.tasks.vision.RunningMode

        options = PoseLandmarkerOptions(
            base_options=BaseOptions(
                model_asset_path=MODEL_PATH
            ),
            running_mode=RunningMode.VIDEO,
            num_poses=1
        )

        self.landmarker = PoseLandmarker.create_from_options(options)

    def recv(self, frame):

        image = frame.to_ndarray(format="bgr24")

        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb
        )

        timestamp = time.monotonic_ns() // 1_000_000

        result = self.landmarker.detect_for_video(
            mp_image, timestamp
        )

        height, width, _ = image.shape

        if result.pose_landmarks:

            landmarks = result.pose_landmarks[0]

            # Draw skeleton
            for start, end in connections:
                p1 = landmarks[start]
                p2 = landmarks[end]

                if p1.visibility > 0.5 and p2.visibility > 0.5:
                    x1, y1 = int(p1.x * width), int(p1.y * height)
                    x2, y2 = int(p2.x * width), int(p2.y * height)

                    cv2.line(
                        image, (x1, y1), (x2, y2),
                        (0, 255, 0), 3
                    )

            for point in landmarks:
                if point.visibility > 0.5:
                    x = int(point.x * width)
                    y = int(point.y * height)

                    cv2.circle(
                        image, (x, y), 5, (0, 0, 255), -1
                    )

            # Select more visible leg
            left = [
                landmarks[23],
                landmarks[25],
                landmarks[27]
            ]

            right = [
                landmarks[24],
                landmarks[26],
                landmarks[28]
            ]

            left_visibility = min(p.visibility for p in left)
            right_visibility = min(p.visibility for p in right)

            use_left = left_visibility >= right_visibility

            leg = left if use_left else right
            visibility = max(left_visibility, right_visibility)

            if visibility > 0.5:

                hip, knee, ankle = leg

                back_feedback = "Back not visible"
                torso_angle = None

                shoulder_index = 11 if use_left else 12
                shoulder = landmarks[shoulder_index]

                if shoulder.visibility > 0.5 and hip.visibility > 0.5:

                    torso_angle = math.degrees(
                        math.atan2(
                            abs(shoulder.x - hip.x),
                            abs(shoulder.y - hip.y)
                        )
                    )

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

                    if self.stage == "DOWN":
                        self.counter += 1
                        self.stage = "STANDING"

                    self.feedback = "Good! Stand straight"

                elif angle < 100:

                    self.stage = "DOWN"
                    self.feedback = "Squat detected!"

                else:
                    self.feedback = "Keep moving"

                cv2.putText(
                    image,
                    f"Knee Angle: {int(angle)}",
                    (20, 90),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (255, 255, 0),
                    2
                )

                if torso_angle is not None:
                    cv2.putText(
                        image,
                        f"Back Angle: {int(torso_angle)}",
                        (20, 175),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (255, 255, 0),
                        2
                    )

                cv2.putText(
                    image,
                    back_feedback,
                    (20, 210),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 255),
                    2
                )

            else:
                self.feedback = "Move into camera view"

            cv2.putText(
                image,
                f"Squats: {self.counter}",
                (20, 45),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                3
            )

            cv2.putText(
                image,
                self.feedback,
                (20, 135),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 255),
                2
            )

        else:
            cv2.putText(
                image,
                "No body detected",
                (20, 45),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 0, 255),
                2
            )

        return av.VideoFrame.from_ndarray(
            image, format="bgr24"
        )


def run_squat_checker():

    if not Path(MODEL_PATH).exists():
        st_error = "Pose model not found. Check models/pose_landmarker_lite.task."
        raise FileNotFoundError(st_error)

    webrtc_streamer(
        key="posepro-squat-camera",
        video_processor_factory=SquatProcessor,
        rtc_configuration={
            "iceServers": [
                {"urls": ["stun:stun.l.google.com:19302"]}
            ]
        },
        media_stream_constraints={
            "video": True,
            "audio": False
        },
        async_processing=True
    )

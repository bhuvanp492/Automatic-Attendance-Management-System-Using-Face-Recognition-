import math
import random
import time
from typing import Tuple, Dict, Any, Optional, List
import numpy as np
import cv2

class LivenessEngine:
    """
    Real-time Liveness Detection & Dynamic Anti-Spoofing Challenge System.
    Calculates EAR (Eye Aspect Ratio), MAR (Mouth Aspect Ratio), and 3D Head Pose (Yaw, Pitch, Roll).
    """

    CHALLENGES = ["BLINK", "TURN_LEFT", "TURN_RIGHT", "LOOK_UP", "SMILE"]

    def __init__(self, ear_threshold: float = 0.20, mar_threshold: float = 0.50):
        self.ear_threshold = ear_threshold
        self.mar_threshold = mar_threshold
        # Track challenge state per session token / client
        self.active_sessions: Dict[str, Dict[str, Any]] = {}

    def calculate_ear(self, landmarks_3d: np.ndarray) -> float:
        """
        Calculates Eye Aspect Ratio (EAR) from eye landmark points.
        """
        if len(landmarks_3d) < 468:
            return 0.3 # Default open eye fallback
        
        # Left eye indices in MediaPipe Face Mesh: [33, 160, 158, 133, 153, 144]
        # Right eye indices: [362, 385, 387, 263, 373, 380]
        def _eye_aspect_ratio(eye_pts):
            p1, p2, p3, p4, p5, p6 = eye_pts
            v1 = np.linalg.norm(p2 - p6)
            v2 = np.linalg.norm(p3 - p5)
            h = np.linalg.norm(p1 - p4)
            if h == 0:
                return 0.0
            return (v1 + v2) / (2.0 * h)

        left_pts = landmarks_3d[[33, 160, 158, 133, 153, 144]]
        right_pts = landmarks_3d[[362, 385, 387, 263, 373, 380]]

        left_ear = _eye_aspect_ratio(left_pts)
        right_ear = _eye_aspect_ratio(right_pts)

        return float((left_ear + right_ear) / 2.0)

    def calculate_mar(self, landmarks_3d: np.ndarray) -> float:
        """
        Calculates Mouth Aspect Ratio (MAR) for smile and mouth opening detection.
        """
        if len(landmarks_3d) < 468:
            return 0.0
        
        # Lip inner points in MediaPipe Face Mesh: 13 (top), 14 (bottom), 78 (left), 308 (right)
        p_top = landmarks_3d[13]
        p_bottom = landmarks_3d[14]
        p_left = landmarks_3d[78]
        p_right = landmarks_3d[308]

        vertical = np.linalg.norm(p_top - p_bottom)
        horizontal = np.linalg.norm(p_left - p_right)

        if horizontal == 0:
            return 0.0
        return float(vertical / horizontal)

    def calculate_head_pose(self, landmarks_3d: np.ndarray, img_w: int, img_h: int) -> Tuple[float, float, float]:
        """
        Estimates Pitch, Yaw, Roll angles (in degrees) using SolvePnP.
        """
        if len(landmarks_3d) < 468:
            return 0.0, 0.0, 0.0

        # Key 2D image points from landmarks
        # Nose tip: 1, Chin: 152, Left Eye Corner: 33, Right Eye Corner: 263, Left Mouth: 61, Right Mouth: 291
        image_points = np.array([
            (landmarks_3d[1][0] * img_w, landmarks_3d[1][1] * img_h),     # Nose tip
            (landmarks_3d[152][0] * img_w, landmarks_3d[152][1] * img_h), # Chin
            (landmarks_3d[33][0] * img_w, landmarks_3d[33][1] * img_h),   # Left eye left corner
            (landmarks_3d[263][0] * img_w, landmarks_3d[263][1] * img_h), # Right eye right corner
            (landmarks_3d[61][0] * img_w, landmarks_3d[61][1] * img_h),   # Left mouth corner
            (landmarks_3d[291][0] * img_w, landmarks_3d[291][1] * img_h)  # Right mouth corner
        ], dtype="double")

        # Generic 3D model points
        model_points = np.array([
            (0.0, 0.0, 0.0),             # Nose tip
            (0.0, -330.0, -65.0),        # Chin
            (-225.0, 170.0, -135.0),     # Left eye
            (225.0, 170.0, -135.0),      # Right eye
            (-150.0, -150.0, -125.0),    # Left mouth
            (150.0, -150.0, -125.0)      # Right mouth
        ])

        focal_length = img_w
        center = (img_w / 2, img_h / 2)
        camera_matrix = np.array([
            [focal_length, 0, center[0]],
            [0, focal_length, center[1]],
            [0, 0, 1]
        ], dtype="double")

        dist_coeffs = np.zeros((4, 1)) # Assuming no lens distortion

        success, rotation_vector, translation_vector = cv2.solvePnP(
            model_points, image_points, camera_matrix, dist_coeffs, flags=cv2.SOLVEPNP_ITERATIVE
        )

        if not success:
            return 0.0, 0.0, 0.0

        rotation_matrix, _ = cv2.Rodrigues(rotation_vector)
        proj_matrix = np.hstack((rotation_matrix, translation_vector))
        _, _, _, _, _, _, euler_angles = cv2.decomposeProjectionMatrix(proj_matrix)

        pitch = float(euler_angles[0][0])
        yaw = float(euler_angles[1][0])
        roll = float(euler_angles[2][0])

        return pitch, yaw, roll

    def get_or_create_session_challenge(self, session_id: str) -> str:
        """
        Retrieves or generates a new random liveness challenge for a given session.
        """
        if session_id not in self.active_sessions:
            challenge = random.choice(self.CHALLENGES)
            self.active_sessions[session_id] = {
                "challenge": challenge,
                "start_time": time.time(),
                "history": [],
                "completed": False,
                "blink_count": 0,
                "was_closed": False
            }
        return self.active_sessions[session_id]["challenge"]

    def evaluate_liveness(
        self,
        session_id: str,
        landmarks_3d: Optional[np.ndarray],
        img_w: int = 640,
        img_h: int = 480
    ) -> Dict[str, Any]:
        """
        Evaluates frame landmarks against the active session challenge.
        """
        if landmarks_3d is None or len(landmarks_3d) < 468:
            return {
                "verified": False,
                "challenge": self.get_or_create_session_challenge(session_id),
                "progress": 0.0,
                "reason": "No face landmarks detected"
            }

        sess = self.active_sessions.get(session_id)
        if not sess:
            self.get_or_create_session_challenge(session_id)
            sess = self.active_sessions[session_id]

        current_challenge = sess["challenge"]

        ear = self.calculate_ear(landmarks_3d)
        mar = self.calculate_mar(landmarks_3d)
        pitch, yaw, roll = self.calculate_head_pose(landmarks_3d, img_w, img_h)

        verified = False
        progress = 0.0

        if current_challenge == "BLINK":
            # Track blink transition (open -> closed -> open)
            if ear < self.ear_threshold:
                sess["was_closed"] = True
            elif sess["was_closed"] and ear >= self.ear_threshold:
                sess["blink_count"] += 1
                sess["was_closed"] = False

            blinks = sess["blink_count"]
            progress = min(1.0, blinks / 2.0)
            if blinks >= 2:
                verified = True

        elif current_challenge == "TURN_LEFT":
            # Yaw angle positive/negative check
            if yaw < -12.0:
                progress = 1.0
                verified = True
            else:
                progress = min(1.0, abs(yaw) / 12.0)

        elif current_challenge == "TURN_RIGHT":
            if yaw > 12.0:
                progress = 1.0
                verified = True
            else:
                progress = min(1.0, abs(yaw) / 12.0)

        elif current_challenge == "LOOK_UP":
            if pitch < -10.0:
                progress = 1.0
                verified = True
            else:
                progress = min(1.0, abs(pitch) / 10.0)

        elif current_challenge == "SMILE":
            if mar > self.mar_threshold or (landmarks_3d[308][0] - landmarks_3d[78][0]) > 0.45:
                progress = 1.0
                verified = True
            else:
                progress = min(1.0, mar / self.mar_threshold)

        if verified:
            sess["completed"] = True

        return {
            "verified": verified,
            "challenge": current_challenge,
            "progress": round(progress, 2),
            "ear": round(ear, 3),
            "mar": round(mar, 3),
            "head_pose": {"pitch": round(pitch, 1), "yaw": round(yaw, 1), "roll": round(roll, 1)}
        }

    def reset_session(self, session_id: str):
        if session_id in self.active_sessions:
            del self.active_sessions[session_id]

liveness_engine = LivenessEngine()

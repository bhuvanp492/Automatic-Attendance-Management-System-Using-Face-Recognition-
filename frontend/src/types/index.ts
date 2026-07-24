export interface User {
  uuid: string;
  email: string;
  full_name: string;
  role: string;
}

export interface Student {
  id: number;
  uuid: string;
  student_id: string;
  register_number: string;
  name: string;
  department: string;
  year: string;
  section: string;
  phone?: string;
  email?: string;
  is_active: boolean;
  has_face_enrolled: boolean;
  created_at: string;
}

export interface AttendanceLog {
  uuid: string;
  student_id: string;
  student_name: string;
  register_number: string;
  department: string;
  year: string;
  section: string;
  timestamp: string;
  date: string;
  status: string;
  confidence_score: number;
  liveness_verified: boolean;
  verification_method: string;
}

export interface DashboardMetrics {
  total_students: number;
  today_attendance: number;
  present_count: number;
  absent_count: number;
  recognition_accuracy: number;
  system_status: string;
  camera_status: string;
}

export interface FrameProcessResponse {
  face_detected: boolean;
  bounding_box?: { x: number; y: number; width: number; height: number };
  recognized: boolean;
  student_id?: string;
  student_name?: string;
  department?: string;
  confidence: number;
  liveness_status: string;
  current_challenge?: string;
  challenge_progress: number;
  attendance_marked: boolean;
  message: str;
}

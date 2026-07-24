import React, { useState, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { Camera, CheckCircle2, ShieldCheck, ArrowRight, RefreshCw, UserPlus, Lock } from 'lucide-react';
import { Card } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Badge } from '../components/ui/Badge';
import { api } from '../services/api';
import { useNotification } from '../context/NotificationContext';

export const Registration: React.FC = () => {
  const navigate = useNavigate();
  const { showToast } = useNotification();

  const [step, setStep] = useState<number>(1); // 1 = Form, 2 = Face Enrollment
  const [loading, setLoading] = useState<boolean>(false);
  const [createdStudentUuid, setCreatedStudentUuid] = useState<string>('');

  // Form State
  const [formData, setFormData] = useState({
    student_id: `STU${Math.floor(1000 + Math.random() * 9000)}`,
    register_number: `REG2024${Math.floor(100 + Math.random() * 900)}`,
    name: '',
    department: 'Computer Science',
    year: '3rd Year',
    section: 'A',
    phone: '',
    email: ''
  });

  // Multi-angle capture state
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const [capturedImages, setCapturedImages] = useState<string[]>([]);
  const [capturing, setCapturing] = useState<boolean>(false);

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleCreateStudent = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);

    try {
      const res = await api.post('/students', formData);
      setCreatedStudentUuid(res.data.uuid);
      showToast('Student Created', 'Proceeding to 30-Angle Face Enrollment Wizard', 'info');
      setStep(2);
      startCamera();
    } catch (err: any) {
      showToast('Creation Error', err.response?.data?.detail || 'Failed to save student', 'error');
    } finally {
      setLoading(false);
    }
  };

  const startCamera = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: { width: 640, height: 480 } });
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        videoRef.current.play();
      }
    } catch (err) {
      showToast('Camera Error', 'Could not open camera for enrollment', 'error');
    }
  };

  const captureNextAngle = () => {
    if (!videoRef.current || !canvasRef.current) return;
    const canvas = canvasRef.current;
    const video = videoRef.current;
    
    const ctx = canvas.getContext('2d');
    if (ctx && video.readyState === 4) {
      canvas.width = video.videoWidth || 640;
      canvas.height = video.videoHeight || 480;
      ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
      const b64 = canvas.toDataURL('image/jpeg', 0.85);

      setCapturedImages((prev) => {
        const next = [...prev, b64];
        if (next.length >= 30) {
          setCapturing(false);
        }
        return next;
      });
    }
  };

  const handleAutoCapture30 = () => {
    setCapturing(true);
    setCapturedImages([]);
    let count = 0;
    
    const interval = setInterval(() => {
      captureNextAngle();
      count++;
      if (count >= 30) {
        clearInterval(interval);
        setCapturing(false);
        showToast('Capture Complete', 'Captured 30 face angles', 'success');
      }
    }, 150);
  };

  const submitEnrollment = async () => {
    if (capturedImages.length < 5) {
      showToast('Insufficient Angles', 'Capture at least 10 face angles before submitting', 'error');
      return;
    }

    setLoading(true);
    try {
      const res = await api.post('/face/enroll-multi-angle', {
        student_uuid: createdStudentUuid,
        images_base64: capturedImages
      });

      showToast('Enrollment Successful!', res.data.message, 'success');
      navigate('/students');
    } catch (err: any) {
      showToast('Enrollment Failed', err.response?.data?.detail || 'Could not process embeddings', 'error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Student Enrollment Wizard</h1>
        <p className="text-sm text-slate-500">Register new student and generate AES-256 encrypted face vector embeddings</p>
      </div>

      {/* Progress Steps Header */}
      <div className="flex items-center justify-between bg-white p-4 rounded-2xl border border-slate-200 shadow-xs">
        <div className="flex items-center gap-3">
          <div className={`w-8 h-8 rounded-full flex items-center justify-center font-bold text-sm ${step === 1 ? 'bg-primary-600 text-white' : 'bg-emerald-500 text-white'}`}>
            1
          </div>
          <span className="font-semibold text-sm text-slate-800">Student Information</span>
        </div>
        <div className="w-12 h-0.5 bg-slate-200" />
        <div className="flex items-center gap-3">
          <div className={`w-8 h-8 rounded-full flex items-center justify-center font-bold text-sm ${step === 2 ? 'bg-primary-600 text-white' : 'bg-slate-200 text-slate-600'}`}>
            2
          </div>
          <span className="font-semibold text-sm text-slate-800">30-Angle Face Capture & AES Encryption</span>
        </div>
      </div>

      {/* STEP 1: Student Demographics Form */}
      {step === 1 && (
        <Card>
          <form onSubmit={handleCreateStudent} className="space-y-6">
            <h3 className="font-bold text-slate-800 text-lg flex items-center gap-2">
              <UserPlus className="w-5 h-5 text-primary-600" />
              Student Profile Details
            </h3>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Student ID *</label>
                <input
                  type="text"
                  name="student_id"
                  required
                  value={formData.student_id}
                  onChange={handleInputChange}
                  className="w-full px-3 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm font-medium"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Register Number *</label>
                <input
                  type="text"
                  name="register_number"
                  required
                  value={formData.register_number}
                  onChange={handleInputChange}
                  className="w-full px-3 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm font-medium"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Full Name *</label>
                <input
                  type="text"
                  name="name"
                  required
                  placeholder="e.g. Eleanor Vance"
                  value={formData.name}
                  onChange={handleInputChange}
                  className="w-full px-3 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm font-medium"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Department *</label>
                <select
                  name="department"
                  value={formData.department}
                  onChange={handleInputChange}
                  className="w-full px-3 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm font-medium"
                >
                  <option value="Computer Science">Computer Science</option>
                  <option value="Information Tech">Information Tech</option>
                  <option value="Electronics">Electronics</option>
                  <option value="Mechanical">Mechanical</option>
                  <option value="Civil">Civil</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Academic Year</label>
                <select
                  name="year"
                  value={formData.year}
                  onChange={handleInputChange}
                  className="w-full px-3 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm font-medium"
                >
                  <option value="1st Year">1st Year</option>
                  <option value="2nd Year">2nd Year</option>
                  <option value="3rd Year">3rd Year</option>
                  <option value="4th Year">4th Year</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Section</label>
                <input
                  type="text"
                  name="section"
                  value={formData.section}
                  onChange={handleInputChange}
                  className="w-full px-3 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm font-medium"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Email Address</label>
                <input
                  type="email"
                  name="email"
                  placeholder="student@univ.edu"
                  value={formData.email}
                  onChange={handleInputChange}
                  className="w-full px-3 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm font-medium"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Phone Number</label>
                <input
                  type="text"
                  name="phone"
                  placeholder="+1 555-0199"
                  value={formData.phone}
                  onChange={handleInputChange}
                  className="w-full px-3 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm font-medium"
                />
              </div>
            </div>

            <div className="flex justify-end pt-4 border-t border-slate-100">
              <Button type="submit" disabled={loading} variant="primary">
                Save & Proceed to Camera Capture
                <ArrowRight className="w-4 h-4" />
              </Button>
            </div>
          </form>
        </Card>
      )}

      {/* STEP 2: Multi-Angle Face Capture Wizard */}
      {step === 2 && (
        <Card className="space-y-6">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="font-bold text-slate-800 text-lg">Multi-Angle Face Enrollment</h3>
              <p className="text-xs text-slate-500">Rotate head slightly (Front, Left, Right, Up, Down) to capture 30 frames</p>
            </div>
            <Badge variant="success">
              <Lock className="w-3.5 h-3.5 mr-1" /> AES-256 Vector Encryption
            </Badge>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="md:col-span-2 relative bg-slate-950 rounded-2xl overflow-hidden min-h-[360px] flex items-center justify-center">
              <video ref={videoRef} className="w-full h-auto rounded-2xl object-cover" playsInline muted />
              <canvas ref={canvasRef} className="hidden" />

              {/* Angle Guide Overlay */}
              <div className="absolute inset-0 border-4 border-dashed border-primary-500/40 rounded-2xl pointer-events-none flex items-center justify-center">
                <div className="w-48 h-64 border-2 border-primary-400 rounded-full opacity-60" />
              </div>
            </div>

            <div className="space-y-4 flex flex-col justify-between">
              <div>
                <h4 className="font-semibold text-slate-800 text-sm mb-2">Capture Progress</h4>
                <div className="w-full bg-slate-100 h-3 rounded-full overflow-hidden mb-2">
                  <div
                    className="bg-primary-600 h-full transition-all duration-300"
                    style={{ width: `${(capturedImages.length / 30) * 100}%` }}
                  />
                </div>
                <span className="text-xs font-bold text-slate-600">{capturedImages.length} / 30 Frames Captured</span>

                <div className="mt-4 p-3 bg-blue-50 rounded-xl text-xs text-blue-900 leading-relaxed">
                  <strong>Privacy Assurance:</strong> Raw camera frames are analyzed in memory only. Once 512D embeddings are encrypted with AES-256 GCM, transient raw frames are permanently deleted.
                </div>
              </div>

              <div className="space-y-2">
                <Button onClick={handleAutoCapture30} disabled={capturing} className="w-full" variant="primary">
                  {capturing ? 'Capturing Angles...' : 'Start 30-Angle Burst Capture'}
                </Button>
                <Button onClick={submitEnrollment} disabled={loading || capturedImages.length < 5} className="w-full" variant="secondary">
                  Encrypt & Save Face Model
                </Button>
              </div>
            </div>
          </div>
        </Card>
      )}
    </div>
  );
};

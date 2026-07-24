import React, { useRef, useState, useEffect } from 'react';
import { Camera, ShieldAlert, CheckCircle2, RefreshCw, Zap, Eye } from 'lucide-react';
import { Card } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Badge } from '../components/ui/Badge';
import { api } from '../services/api';
import { useNotification } from '../context/NotificationContext';
import { FrameProcessResponse } from '../types';

export const LiveCamera: React.FC = () => {
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  
  const [streamActive, setStreamActive] = useState<boolean>(false);
  const [fps, setFps] = useState<number>(0);
  const [latency, setLatency] = useState<number>(0);
  const [lastResponse, setLastResponse] = useState<FrameProcessResponse | null>(null);

  const { showToast } = useNotification();
  const processingRef = useRef<boolean>(false);

  useEffect(() => {
    startCamera();
    return () => {
      stopCamera();
    };
  }, []);

  const startCamera = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { width: 640, height: 480, facingMode: 'user' }
      });
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        videoRef.current.play();
        setStreamActive(true);
      }
    } catch (err) {
      showToast('Camera Error', 'Could not access webcam stream', 'error');
    }
  };

  const stopCamera = () => {
    if (videoRef.current && videoRef.current.srcObject) {
      const stream = videoRef.current.srcObject as MediaStream;
      stream.getTracks().forEach((track) => track.stop());
      setStreamActive(false);
    }
  };

  // Frame processing loop
  useEffect(() => {
    if (!streamActive) return;

    let frameCount = 0;
    let lastTime = performance.now();

    const interval = setInterval(async () => {
      if (processingRef.current || !videoRef.current || !canvasRef.current) return;

      const video = videoRef.current;
      const canvas = canvasRef.current;
      if (video.readyState !== 4) return;

      processingRef.current = true;
      const startTime = performance.now();

      // Capture frame to canvas
      const ctx = canvas.getContext('2d');
      if (ctx) {
        canvas.width = video.videoWidth || 640;
        canvas.height = video.videoHeight || 480;
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
        
        const b64Image = canvas.toDataURL('image/jpeg', 0.8);

        try {
          const res = await api.post('/face/process-frame', { image_base64: b64Image });
          const data: FrameProcessResponse = res.data;
          setLastResponse(data);

          // Draw Bounding Box & HUD on Canvas
          drawOverlay(ctx, data, canvas.width, canvas.height);

          if (data.attendance_marked) {
            showToast(
              'Attendance Marked!',
              `${data.student_name} (${data.department}) - Confidence ${(data.confidence * 100).toFixed(1)}%`,
              'success'
            );
          }
        } catch (err) {
          // Ignore transient stream errors
        }
      }

      const endTime = performance.now();
      setLatency(Math.round(endTime - startTime));

      frameCount++;
      if (endTime - lastTime >= 1000) {
        setFps(frameCount);
        frameCount = 0;
        lastTime = endTime;
      }

      processingRef.current = false;
    }, 200);

    return () => clearInterval(interval);
  }, [streamActive]);

  const drawOverlay = (
    ctx: CanvasRenderingContext2D,
    data: FrameProcessResponse,
    width: number,
    height: number
  ) => {
    ctx.clearRect(0, 0, width, height);

    if (data.face_detected && data.bounding_box) {
      const { x, y, width: bw, height: bh } = data.bounding_box;

      // Color coding: Green = Recognized, Yellow = Verifying Liveness, Red = Unknown
      let strokeColor = '#3B82F6'; // Blue default verifying
      if (data.attendance_marked || (data.recognized && data.liveness_status === 'VERIFIED')) {
        strokeColor = '#10B981'; // Green
      } else if (data.liveness_status === 'PENDING') {
        strokeColor = '#F59E0B'; // Yellow
      } else if (!data.recognized) {
        strokeColor = '#EF4444'; // Red
      }

      // Draw bounding box corners
      ctx.strokeStyle = strokeColor;
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.rect(x, y, bw, bh);
      ctx.stroke();

      // Label background card
      const labelText = data.recognized ? `${data.student_name} (${(data.confidence * 100).toFixed(0)}%)` : 'Unknown Subject';
      ctx.fillStyle = strokeColor;
      ctx.fillRect(x, y - 30, bw, 30);

      ctx.fillStyle = '#FFFFFF';
      ctx.font = 'bold 14px Inter, sans-serif';
      ctx.fillText(labelText, x + 8, y - 10);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Real-Time AI Camera Stream</h1>
          <p className="text-sm text-slate-500">Sub-100ms Face Recognition & Anti-Spoofing Liveness Challenge</p>
        </div>
        <div className="flex items-center gap-3">
          <Button onClick={streamActive ? stopCamera : startCamera} variant={streamActive ? 'danger' : 'primary'}>
            <Camera className="w-4 h-4" />
            {streamActive ? 'Stop Stream' : 'Start Stream'}
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Camera Video Feed Viewport */}
        <div className="lg:col-span-2 space-y-4">
          <Card className="relative overflow-hidden p-2 bg-slate-950 border-slate-800 rounded-3xl min-h-[480px] flex items-center justify-center">
            <video
              ref={videoRef}
              className="w-full h-auto rounded-2xl object-cover"
              playsInline
              muted
            />
            <canvas
              ref={canvasRef}
              className="absolute inset-0 w-full h-full pointer-events-none rounded-2xl"
            />

            {!streamActive && (
              <div className="absolute inset-0 flex flex-col items-center justify-center text-slate-400 bg-slate-950/90 gap-3">
                <Camera className="w-12 h-12 text-slate-600 animate-bounce" />
                <p className="text-sm font-medium">Camera Feed Offline</p>
                <Button size="sm" onClick={startCamera}>Start Camera</Button>
              </div>
            )}

            {/* Dynamic HUD Prompt Overlay */}
            {streamActive && lastResponse?.current_challenge && (
              <div className="absolute top-6 left-1/2 -translate-x-1/2 bg-slate-900/85 backdrop-blur-md px-5 py-2.5 rounded-full border border-white/20 text-white flex items-center gap-3 shadow-2xl">
                <Zap className="w-5 h-5 text-amber-400 animate-pulse" />
                <div>
                  <span className="text-xs text-slate-400 block font-medium uppercase tracking-wider">Liveness Challenge</span>
                  <span className="text-sm font-bold text-amber-300">
                    Action required: {lastResponse.current_challenge.replace('_', ' ')}
                  </span>
                </div>
                <div className="w-16 bg-slate-700 h-2 rounded-full overflow-hidden">
                  <div 
                    className="bg-amber-400 h-full transition-all duration-200" 
                    style={{ width: `${(lastResponse.challenge_progress || 0) * 100}%` }}
                  />
                </div>
              </div>
            )}
          </Card>
        </div>

        {/* Real-time Status Panel */}
        <div className="space-y-4">
          <Card>
            <h3 className="font-bold text-slate-800 text-base mb-4 flex items-center gap-2">
              <Eye className="w-5 h-5 text-primary-600" />
              Live Detection Status
            </h3>

            <div className="space-y-4 text-sm">
              <div className="flex justify-between items-center pb-2 border-b border-slate-100">
                <span className="text-slate-500">Face Detected</span>
                <Badge variant={lastResponse?.face_detected ? 'success' : 'neutral'}>
                  {lastResponse?.face_detected ? 'Active' : 'Searching'}
                </Badge>
              </div>

              <div className="flex justify-between items-center pb-2 border-b border-slate-100">
                <span className="text-slate-500">Liveness State</span>
                <Badge variant={lastResponse?.liveness_status === 'VERIFIED' ? 'success' : 'warning'}>
                  {lastResponse?.liveness_status ?? 'PENDING'}
                </Badge>
              </div>

              <div className="flex justify-between items-center pb-2 border-b border-slate-100">
                <span className="text-slate-500">Recognition Confidence</span>
                <span className="font-bold text-slate-800">
                  {lastResponse ? `${(lastResponse.confidence * 100).toFixed(1)}%` : '0%'}
                </span>
              </div>

              <div className="flex justify-between items-center pb-2 border-b border-slate-100">
                <span className="text-slate-500">Matched Student</span>
                <span className="font-semibold text-primary-600">
                  {lastResponse?.student_name ?? '—'}
                </span>
              </div>

              <div className="flex justify-between items-center">
                <span className="text-slate-500">Stream Metrics</span>
                <span className="text-xs font-mono text-slate-400">
                  {fps} FPS | {latency}ms
                </span>
              </div>
            </div>
          </Card>

          <Card className="bg-primary-900 text-white">
            <h4 className="font-bold text-white text-sm mb-2 flex items-center gap-2">
              <ShieldAlert className="w-4 h-4 text-emerald-400" />
              Anti-Spoofing Security Active
            </h4>
            <p className="text-xs text-slate-300 leading-relaxed">
              Photo & video spoofing protection enabled. Attendance will only log once dynamic challenge EAR & 3D head pose criteria are met.
            </p>
          </Card>
        </div>
      </div>
    </div>
  );
};

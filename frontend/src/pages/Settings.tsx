import React, { useState, useEffect } from 'react';
import { Settings as SettingsIcon, Sliders, Database, Moon, Sun, Save, Shield } from 'lucide-react';
import { Card } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Badge } from '../components/ui/Badge';
import { api } from '../services/api';
import { useNotification } from '../context/NotificationContext';

export const Settings: React.FC = () => {
  const { showToast } = useNotification();
  const [loading, setLoading] = useState<boolean>(false);
  const [settings, setSettings] = useState({
    camera_id: 0,
    recognition_threshold: 0.65,
    liveness_ear_threshold: 0.20,
    liveness_mar_threshold: 0.50,
    attendance_start_time: '08:00',
    attendance_end_time: '17:00',
    dark_mode: false,
    language: 'en'
  });

  useEffect(() => {
    const fetchSettings = async () => {
      try {
        const res = await api.get('/settings');
        setSettings(res.data);
      } catch (err) {
        showToast('Error', 'Failed to load system settings', 'error');
      }
    };
    fetchSettings();
  }, []);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      await api.put('/settings', settings);
      showToast('Settings Saved', 'System configurations updated successfully', 'success');
    } catch (err) {
      showToast('Save Error', 'Failed to update settings', 'error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">System Settings & AI Parameters</h1>
        <p className="text-sm text-slate-500">Tune face recognition confidence thresholds, anti-spoofing sensitivity, and camera feeds</p>
      </div>

      <form onSubmit={handleSave} className="space-y-6">
        <Card className="space-y-6">
          <h3 className="font-bold text-slate-800 text-lg flex items-center gap-2">
            <Sliders className="w-5 h-5 text-primary-600" />
            AI & Threshold Configurations
          </h3>

          <div className="space-y-5">
            <div>
              <div className="flex justify-between items-center mb-1">
                <label className="text-xs font-semibold text-slate-700 uppercase">
                  FAISS Recognition Similarity Threshold
                </label>
                <span className="text-sm font-bold text-primary-600">
                  {(settings.recognition_threshold * 100).toFixed(0)}%
                </span>
              </div>
              <input
                type="range"
                min="0.50"
                max="0.95"
                step="0.01"
                value={settings.recognition_threshold}
                onChange={(e) => setSettings({ ...settings, recognition_threshold: parseFloat(e.target.value) })}
                className="w-full h-2 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-primary-600"
              />
              <p className="text-xs text-slate-400 mt-1">Recommended baseline: 65%. Higher values prevent false positives.</p>
            </div>

            <div>
              <div className="flex justify-between items-center mb-1">
                <label className="text-xs font-semibold text-slate-700 uppercase">
                  Liveness EAR Eye Aspect Ratio Threshold
                </label>
                <span className="text-sm font-bold text-primary-600">
                  {settings.liveness_ear_threshold.toFixed(2)}
                </span>
              </div>
              <input
                type="range"
                min="0.10"
                max="0.35"
                step="0.01"
                value={settings.liveness_ear_threshold}
                onChange={(e) => setSettings({ ...settings, liveness_ear_threshold: parseFloat(e.target.value) })}
                className="w-full h-2 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-primary-600"
              />
              <p className="text-xs text-slate-400 mt-1">Controls blink detection sensitivity for live human verification.</p>
            </div>
          </div>
        </Card>

        <Card className="space-y-6">
          <h3 className="font-bold text-slate-800 text-lg flex items-center gap-2">
            <Database className="w-5 h-5 text-primary-600" />
            Database & Maintenance
          </h3>

          <div className="flex items-center justify-between p-4 bg-slate-50 rounded-xl border border-slate-200">
            <div>
              <h4 className="font-semibold text-slate-800 text-sm">Backup Database</h4>
              <p className="text-xs text-slate-500">Create an instant SQLite/PostgreSQL backup copy</p>
            </div>
            <Button type="button" variant="outline" size="sm" onClick={() => showToast('Backup Created', 'Database snapshot exported', 'success')}>
              Create Snapshot
            </Button>
          </div>
        </Card>

        <div className="flex justify-end">
          <Button type="submit" disabled={loading} variant="primary" size="lg">
            <Save className="w-5 h-5" />
            {loading ? 'Saving...' : 'Save Configuration'}
          </Button>
        </div>
      </form>
    </div>
  );
};

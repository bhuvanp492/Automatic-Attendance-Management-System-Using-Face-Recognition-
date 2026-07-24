import React, { useState, useEffect } from 'react';
import { ClipboardList, Download, Search, CheckCircle2, ShieldAlert, FileSpreadsheet, FileText } from 'lucide-react';
import { Card } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Badge } from '../components/ui/Badge';
import { api } from '../services/api';
import { AttendanceLog } from '../types';
import { useNotification } from '../context/NotificationContext';

export const AttendanceLogs: React.FC = () => {
  const { showToast } = useNotification();
  const [logs, setLogs] = useState<AttendanceLog[]>([]);
  const [search, setSearch] = useState<string>('');
  const [department, setDepartment] = useState<string>('');
  const [loading, setLoading] = useState<boolean>(true);

  const fetchLogs = async () => {
    setLoading(true);
    try {
      const res = await api.get('/attendance/logs', {
        params: {
          search: search || undefined,
          department: department || undefined
        }
      });
      setLogs(res.data);
    } catch (err) {
      showToast('Error', 'Failed to fetch attendance logs', 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLogs();
  }, [department]);

  const handleExport = async (format: 'CSV' | 'XLSX' | 'PDF') => {
    try {
      const res = await api.post('/reports/export', null, {
        params: { report_type: 'Daily', file_format: format, department: department || undefined }
      });
      
      showToast('Report Generated', `Downloading ${format} attendance file`, 'success');
      window.open(`http://localhost:8000${res.data.download_url}`, '_blank');
    } catch (err) {
      showToast('Export Error', 'Could not generate report file', 'error');
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Attendance Records</h1>
          <p className="text-sm text-slate-500">Real-time attendance logbook with anti-spoofing verification badges</p>
        </div>
        <div className="flex items-center gap-2">
          <Button onClick={() => handleExport('CSV')} variant="outline" size="sm">
            <FileText className="w-4 h-4" /> CSV
          </Button>
          <Button onClick={() => handleExport('XLSX')} variant="outline" size="sm">
            <FileSpreadsheet className="w-4 h-4" /> Excel
          </Button>
          <Button onClick={() => handleExport('PDF')} variant="secondary" size="sm">
            <Download className="w-4 h-4" /> PDF Report
          </Button>
        </div>
      </div>

      {/* Search & Filters */}
      <Card className="p-4">
        <div className="flex flex-col sm:flex-row items-center gap-4">
          <div className="relative flex-1 w-full">
            <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              placeholder="Search attendance by student name, ID or reg number..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && fetchLogs()}
              className="w-full pl-10 pr-4 py-2 bg-slate-50 border border-slate-200 rounded-xl text-sm font-medium"
            />
          </div>

          <div className="flex items-center gap-3 w-full sm:w-auto">
            <select
              value={department}
              onChange={(e) => setDepartment(e.target.value)}
              className="px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-sm font-medium"
            >
              <option value="">All Departments</option>
              <option value="Computer Science">Computer Science</option>
              <option value="Information Tech">Information Tech</option>
              <option value="Electronics">Electronics</option>
            </select>
            <Button onClick={fetchLogs} variant="outline" size="sm">Refresh</Button>
          </div>
        </div>
      </Card>

      {/* Table */}
      <Card className="overflow-hidden p-0">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm text-slate-600">
            <thead className="bg-slate-50 text-slate-700 font-semibold border-b border-slate-200">
              <tr>
                <th className="px-6 py-4">Student</th>
                <th className="px-6 py-4">Department</th>
                <th className="px-6 py-4">Timestamp & Date</th>
                <th className="px-6 py-4">Status</th>
                <th className="px-6 py-4">AI Score</th>
                <th className="px-6 py-4">Liveness Verification</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {logs.map((log) => (
                <tr key={log.uuid} className="hover:bg-slate-50/80 transition">
                  <td className="px-6 py-4">
                    <div className="font-semibold text-slate-800">{log.student_name}</div>
                    <div className="text-xs font-mono text-slate-400">{log.student_id} • {log.register_number}</div>
                  </td>
                  <td className="px-6 py-4">{log.department}</td>
                  <td className="px-6 py-4 text-xs font-medium">
                    <div>{new Date(log.timestamp).toLocaleTimeString()}</div>
                    <div className="text-slate-400">{log.date}</div>
                  </td>
                  <td className="px-6 py-4">
                    <Badge variant={log.status === 'Present' ? 'success' : 'danger'}>
                      {log.status}
                    </Badge>
                  </td>
                  <td className="px-6 py-4">
                    <div className="flex items-center gap-2">
                      <div className="w-16 bg-slate-100 h-2 rounded-full overflow-hidden">
                        <div
                          className="bg-primary-600 h-full"
                          style={{ width: `${(log.confidence_score * 100).toFixed(0)}%` }}
                        />
                      </div>
                      <span className="font-mono text-xs font-bold text-slate-700">
                        {(log.confidence_score * 100).toFixed(1)}%
                      </span>
                    </div>
                  </td>
                  <td className="px-6 py-4">
                    {log.liveness_verified ? (
                      <Badge variant="success">
                        <CheckCircle2 className="w-3.5 h-3.5 mr-1" /> EAR + Head Pose Passed
                      </Badge>
                    ) : (
                      <Badge variant="warning">
                        <ShieldAlert className="w-3.5 h-3.5 mr-1" /> Manual Override
                      </Badge>
                    )}
                  </td>
                </tr>
              ))}
              {logs.length === 0 && !loading && (
                <tr>
                  <td colSpan={6} className="px-6 py-8 text-center text-slate-400 font-medium">
                    No attendance records found for today.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </Card>
    </div>
  );
};

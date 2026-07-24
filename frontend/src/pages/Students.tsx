import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Users, Search, Plus, Filter, ShieldCheck, CheckCircle2, XCircle, Trash2 } from 'lucide-react';
import { Card } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Badge } from '../components/ui/Badge';
import { api } from '../services/api';
import { Student } from '../types';
import { useNotification } from '../context/NotificationContext';

export const Students: React.FC = () => {
  const navigate = useNavigate();
  const { showToast } = useNotification();

  const [students, setStudents] = useState<Student[]>([]);
  const [search, setSearch] = useState<string>('');
  const [department, setDepartment] = useState<string>('');
  const [loading, setLoading] = useState<boolean>(true);

  const fetchStudents = async () => {
    setLoading(true);
    try {
      const res = await api.get('/students', {
        params: {
          search: search || undefined,
          department: department || undefined
        }
      });
      setStudents(res.data);
    } catch (err) {
      showToast('Error', 'Failed to fetch student directory', 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStudents();
  }, [department]);

  const handleDelete = async (uuid: string) => {
    if (!confirm('Are you sure you want to deactivate this student record?')) return;
    try {
      await api.delete(`/students/${uuid}`);
      showToast('Student Deactivated', 'Student removed from active directory', 'success');
      fetchStudents();
    } catch (err) {
      showToast('Error', 'Failed to delete student', 'error');
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Student Directory</h1>
          <p className="text-sm text-slate-500">Manage registered students & face enrollment status</p>
        </div>
        <Button onClick={() => navigate('/registration')} variant="primary">
          <Plus className="w-4 h-4" />
          Enroll New Student
        </Button>
      </div>

      {/* Filter Bar */}
      <Card className="p-4">
        <div className="flex flex-col sm:flex-row items-center gap-4">
          <div className="relative flex-1 w-full">
            <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              placeholder="Search by name, student ID, register number..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && fetchStudents()}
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
              <option value="Mechanical">Mechanical</option>
            </select>
            <Button onClick={fetchStudents} variant="outline" size="sm">Search</Button>
          </div>
        </div>
      </Card>

      {/* Directory Table */}
      <Card className="overflow-hidden p-0">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm text-slate-600">
            <thead className="bg-slate-50 text-slate-700 font-semibold border-b border-slate-200">
              <tr>
                <th className="px-6 py-4">Student Name</th>
                <th className="px-6 py-4">Student ID</th>
                <th className="px-6 py-4">Register No.</th>
                <th className="px-6 py-4">Department</th>
                <th className="px-6 py-4">Year & Sec</th>
                <th className="px-6 py-4">Face Model Status</th>
                <th className="px-6 py-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {students.map((student) => (
                <tr key={student.uuid} className="hover:bg-slate-50/80 transition">
                  <td className="px-6 py-4 font-semibold text-slate-800 flex items-center gap-3">
                    <div className="w-9 h-9 rounded-full bg-primary-100 text-primary-700 flex items-center justify-center font-bold">
                      {student.name.charAt(0)}
                    </div>
                    {student.name}
                  </td>
                  <td className="px-6 py-4 font-mono text-xs">{student.student_id}</td>
                  <td className="px-6 py-4 font-mono text-xs">{student.register_number}</td>
                  <td className="px-6 py-4">{student.department}</td>
                  <td className="px-6 py-4 text-xs font-medium">{student.year} - {student.section}</td>
                  <td className="px-6 py-4">
                    {student.has_face_enrolled ? (
                      <Badge variant="success">
                        <CheckCircle2 className="w-3.5 h-3.5 mr-1" /> AES-256 Vector Stored
                      </Badge>
                    ) : (
                      <Badge variant="warning">
                        <XCircle className="w-3.5 h-3.5 mr-1" /> Pending Enrollment
                      </Badge>
                    )}
                  </td>
                  <td className="px-6 py-4 text-right">
                    <button
                      onClick={() => handleDelete(student.uuid)}
                      className="text-red-500 hover:text-red-700 p-1.5 rounded-lg hover:bg-red-50 transition"
                      title="Deactivate Student"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </td>
                </tr>
              ))}
              {students.length === 0 && !loading && (
                <tr>
                  <td colSpan={7} className="px-6 py-8 text-center text-slate-400 font-medium">
                    No student records found. Click "Enroll New Student" to get started.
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

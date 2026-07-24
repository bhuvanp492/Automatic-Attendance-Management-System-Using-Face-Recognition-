import React, { useState } from 'react';
import { FileSpreadsheet, Download, FileText, Calendar, Filter } from 'lucide-react';
import { Card } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Badge } from '../components/ui/Badge';
import { api } from '../services/api';
import { useNotification } from '../context/NotificationContext';

export const Reports: React.FC = () => {
  const { showToast } = useNotification();
  const [reportType, setReportType] = useState<string>('Daily');
  const [fileFormat, setFileFormat] = useState<'CSV' | 'XLSX' | 'PDF'>('XLSX');
  const [department, setDepartment] = useState<string>('');
  const [loading, setLoading] = useState<boolean>(false);

  const handleGenerateReport = async () => {
    setLoading(true);
    try {
      const res = await api.post('/reports/export', null, {
        params: {
          report_type: reportType,
          file_format: fileFormat,
          department: department || undefined
        }
      });
      showToast('Report Generated', `Successfully generated ${reportType} report`, 'success');
      window.open(`http://localhost:8000${res.data.download_url}`, '_blank');
    } catch (err) {
      showToast('Export Error', 'Failed to generate report file', 'error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Downloadable Reports Generator</h1>
        <p className="text-sm text-slate-500">Export compliance attendance records in CSV, Excel XLSX, or formatted PDF</p>
      </div>

      <Card className="space-y-6">
        <h3 className="font-bold text-slate-800 text-lg flex items-center gap-2">
          <FileSpreadsheet className="w-5 h-5 text-primary-600" />
          Export Parameters
        </h3>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1.5 uppercase">Report Type</label>
            <select
              value={reportType}
              onChange={(e) => setReportType(e.target.value)}
              className="w-full px-3.5 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm font-medium"
            >
              <option value="Daily">Daily Attendance Summary</option>
              <option value="Department">Department Wise Audit</option>
              <option value="Monthly">Monthly Turnout Report</option>
            </select>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1.5 uppercase">File Format</label>
            <select
              value={fileFormat}
              onChange={(e: any) => setFileFormat(e.target.value)}
              className="w-full px-3.5 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm font-medium"
            >
              <option value="XLSX">Excel Spreadsheet (.xlsx)</option>
              <option value="CSV">Comma Separated (.csv)</option>
              <option value="PDF">Document PDF (.pdf)</option>
            </select>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1.5 uppercase">Department Filter</label>
            <select
              value={department}
              onChange={(e) => setDepartment(e.target.value)}
              className="w-full px-3.5 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm font-medium"
            >
              <option value="">All Departments</option>
              <option value="Computer Science">Computer Science</option>
              <option value="Information Tech">Information Tech</option>
              <option value="Electronics">Electronics</option>
              <option value="Mechanical">Mechanical</option>
            </select>
          </div>
        </div>

        <div className="pt-4 border-t border-slate-100 flex justify-end">
          <Button onClick={handleGenerateReport} disabled={loading} variant="primary" size="lg">
            <Download className="w-5 h-5" />
            {loading ? 'Generating File...' : 'Generate & Download Report'}
          </Button>
        </div>
      </Card>
    </div>
  );
};

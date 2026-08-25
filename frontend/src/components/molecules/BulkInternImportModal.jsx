import React, { useState } from 'react';
import { Modal } from './Modal';
import { Button } from '../atoms/Button';
import { Alert } from './Alert';
import { managerService } from '../../services/managerService';
import {
  Download,
  UploadCloud,
  FileSpreadsheet,
  CheckCircle2,
  AlertCircle,
  Users,
  Trash2,
  Check,
  X,
  Sparkles,
} from 'lucide-react';

export const BulkInternImportModal = ({ isOpen, onClose, onImportSuccess }) => {
  const [file, setFile] = useState(null);
  const [previewRows, setPreviewRows] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [resultSummary, setResultSummary] = useState(null);

  // 1. Download Sample CSV Template
  const handleDownloadTemplate = () => {
    const csvContent =
      'first_name,last_name,email,password,phone,college,major,start_date,end_date\n' +
      'Rahul,Sharma,rahul.sharma@example.com,Welcome@123,+91 9876543210,IIT Bombay,Computer Science,2026-08-01,2026-11-30\n' +
      'Ananya,Verma,ananya.verma@example.com,Welcome@123,+91 9876543211,BITS Pilani,AI & Data Science,2026-08-01,2026-11-30\n' +
      'Siddharth,Patel,siddharth.patel@example.com,Welcome@123,+91 9876543212,NIT Trichy,Frontend React,2026-08-15,2026-12-15\n' +
      'Bhumika,Rai,bhumika.rai@example.com,Welcome@123,+91 9876543213,IIT Delhi,Full Stack Web,2026-09-01,2026-12-31';

    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', 'interns_bulk_registration_template.csv');
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
  };

  // 2. Client-side CSV Parsing for Live Preview
  const parseCSVClient = (text) => {
    const lines = text.split(/\r?\n/).filter((l) => l.trim().length > 0);
    if (lines.length <= 1) return [];

    const headers = lines[0].split(',').map((h) => h.trim().toLowerCase().replace(/"/g, ''));
    const rows = [];

    for (let i = 1; i < lines.length; i++) {
      // Split by comma ignoring commas inside quotes
      const values = lines[i].split(/,(?=(?:(?:[^"]*"){2})*[^"]*$)/).map((v) => v.trim().replace(/"/g, ''));
      if (values.length === 0 || !values.some((v) => v.length > 0)) continue;

      const rowObj = {};
      headers.forEach((h, idx) => {
        rowObj[h] = values[idx] || '';
      });

      const fn = rowObj.first_name || rowObj.fname || '';
      const ln = rowObj.last_name || rowObj.lname || '';
      const name = rowObj.full_name || rowObj.name || `${fn} ${ln}`.trim();
      const email = rowObj.email || rowObj.mail || '';

      rows.push({
        rowNumber: i + 1,
        name: name || 'N/A',
        email: email,
        phone: rowObj.phone || rowObj.contact || 'N/A',
        college: rowObj.college || rowObj.university || 'General',
        major: rowObj.major || rowObj.domain || 'General',
        startDate: rowObj.start_date || rowObj.start || '',
        endDate: rowObj.end_date || rowObj.end || '',
        isValid: email && name && email.includes('@'),
      });
    }
    return rows;
  };

  const handleFileSelect = (selectedFile) => {
    if (!selectedFile) return;
    if (!selectedFile.name.toLowerCase().endsWith('.csv')) {
      setError('Please select a valid .csv file format.');
      return;
    }

    setError('');
    setResultSummary(null);
    setFile(selectedFile);

    const reader = new FileReader();
    reader.onload = (e) => {
      const text = e.target.result;
      const parsed = parseCSVClient(text);
      if (parsed.length === 0) {
        setError('The selected CSV file has no valid data rows.');
      }
      setPreviewRows(parsed);
    };
    reader.readAsText(selectedFile);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileSelect(e.dataTransfer.files[0]);
    }
  };

  // 3. Submit Batch Upload to Backend
  const handleConfirmUpload = async () => {
    if (!file) {
      setError('Please upload a CSV file.');
      return;
    }

    try {
      setLoading(true);
      setError('');
      setResultSummary(null);

      const formData = new FormData();
      formData.append('file', file);

      const res = await managerService.bulkUploadInterns(formData);
      const data = res.data;

      setResultSummary(data);
      if (data.successful_count > 0 && onImportSuccess) {
        onImportSuccess();
      }
    } catch (err) {
      setError(
        err.response?.data?.message ||
        err.response?.data?.data?.details ||
        err.message ||
        'Failed to process bulk CSV registration.'
      );
    } finally {
      setLoading(false);
    }
  };

  const resetState = () => {
    setFile(null);
    setPreviewRows([]);
    setError('');
    setResultSummary(null);
    onClose();
  };

  return (
    <Modal isOpen={isOpen} onClose={resetState} title="Bulk CSV Intern Registration">
      <div className="flex flex-col gap-5 max-h-[80vh] overflow-y-auto pr-1">
        {error && <Alert type="error" message={error} />}

        {/* Step 1: Template Download Info Banner */}
        <div className="p-4 bg-gradient-to-r from-blue-50 to-indigo-50 border border-blue-200 rounded-xl flex items-center justify-between flex-wrap gap-3">
          <div className="flex items-center gap-3">
            <div className="p-2.5 bg-royal-blue text-white rounded-lg shadow-xs shrink-0">
              <FileSpreadsheet className="w-5 h-5" />
            </div>
            <div>
              <h4 className="text-sm font-bold text-gray-900">Need the Standard CSV Template?</h4>
              <p className="text-xs text-gray-600">
                Download our pre-formatted template with headers and sample records.
              </p>
            </div>
          </div>
          <Button
            variant="secondary"
            size="sm"
            onClick={handleDownloadTemplate}
            className="gap-2 bg-white text-royal-blue border-blue-300 hover:bg-blue-50 text-xs font-bold"
          >
            <Download className="w-4 h-4" /> Download Template (.csv)
          </Button>
        </div>

        {/* Step 2: Upload Zone / Drag and Drop */}
        {!resultSummary && (
          <div
            onDragOver={(e) => e.preventDefault()}
            onDrop={handleDrop}
            className={`border-2 border-dashed rounded-2xl p-6 text-center transition-all ${
              file
                ? 'border-emerald-400 bg-emerald-50/30'
                : 'border-gray-300 hover:border-royal-blue bg-gray-50/60'
            }`}
          >
            <input
              type="file"
              accept=".csv"
              id="csv-upload-input"
              className="hidden"
              onChange={(e) => handleFileSelect(e.target.files?.[0])}
            />

            {file ? (
              <div className="flex items-center justify-between bg-white p-3.5 rounded-xl border border-emerald-200 shadow-xs max-w-lg mx-auto">
                <div className="flex items-center gap-3 min-w-0">
                  <FileSpreadsheet className="w-8 h-8 text-emerald-600 shrink-0" />
                  <div className="text-left min-w-0">
                    <span className="font-bold text-sm text-gray-900 block truncate">{file.name}</span>
                    <span className="text-xs text-gray-500">
                      {Math.round(file.size / 1024)} KB • {previewRows.length} candidates detected
                    </span>
                  </div>
                </div>
                <button
                  type="button"
                  onClick={() => {
                    setFile(null);
                    setPreviewRows([]);
                  }}
                  className="p-1.5 text-gray-400 hover:text-red-500 rounded-lg hover:bg-gray-100 transition-fast"
                  title="Remove file"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            ) : (
              <label htmlFor="csv-upload-input" className="cursor-pointer block">
                <UploadCloud className="w-12 h-12 text-royal-blue mx-auto mb-2 opacity-80" />
                <span className="font-bold text-sm text-gray-900 block">
                  Click to select CSV file or drag & drop here
                </span>
                <span className="text-xs text-gray-500 mt-1 block">
                  Supports .csv files with up to 500 intern records at once
                </span>
              </label>
            )}
          </div>
        )}

        {/* Step 3: Interactive Client-Side Preview Table */}
        {previewRows.length > 0 && !resultSummary && (
          <div className="flex flex-col gap-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-gray-700 flex items-center gap-1.5">
                <Users className="w-4 h-4 text-royal-blue" />
                Detected Records ({previewRows.length})
              </span>
              <span className="text-[11px] text-gray-500">
                Ready for batch processing
              </span>
            </div>

            <div className="max-h-56 overflow-y-auto border border-gray-200 rounded-xl shadow-2xs">
              <table className="w-full text-left text-xs text-gray-700">
                <thead className="bg-gray-100/80 text-gray-800 font-semibold sticky top-0 border-b border-gray-200">
                  <tr>
                    <th className="py-2 px-3">#</th>
                    <th className="py-2 px-3">Intern Name</th>
                    <th className="py-2 px-3">Email Address</th>
                    <th className="py-2 px-3">College</th>
                    <th className="py-2 px-3">Major / Stream</th>
                    <th className="py-2 px-3 text-center">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100 bg-white">
                  {previewRows.map((r) => (
                    <tr key={r.rowNumber} className="hover:bg-gray-50">
                      <td className="py-2 px-3 font-mono text-gray-400">{r.rowNumber}</td>
                      <td className="py-2 px-3 font-bold text-gray-900">{r.name}</td>
                      <td className="py-2 px-3 text-gray-600 font-mono text-[11px]">{r.email}</td>
                      <td className="py-2 px-3 text-gray-600 truncate max-w-[120px]">{r.college}</td>
                      <td className="py-2 px-3 text-gray-600 truncate max-w-[120px]">{r.major}</td>
                      <td className="py-2 px-3 text-center">
                        {r.isValid ? (
                          <span className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded bg-emerald-50 text-emerald-700 text-[10px] font-bold">
                            <Check className="w-3 h-3 text-emerald-600" /> Valid
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded bg-red-50 text-red-700 text-[10px] font-bold">
                            <X className="w-3 h-3 text-red-600" /> Invalid
                          </span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* Step 4: Final Summary Report View */}
        {resultSummary && (
          <div className="flex flex-col gap-4 p-5 bg-gray-50 border border-gray-200 rounded-2xl">
            <div className="flex items-center gap-3">
              <div className="p-2.5 bg-emerald-600 text-white rounded-xl shadow-xs">
                <CheckCircle2 className="w-6 h-6" />
              </div>
              <div>
                <h3 className="text-base font-extrabold text-gray-900">
                  Bulk Registration Complete!
                </h3>
                <p className="text-xs text-gray-500">
                  Welcome credentials emails have been queued and dispatched.
                </p>
              </div>
            </div>

            {/* Statistics Cards */}
            <div className="grid grid-cols-3 gap-3">
              <div className="p-3 bg-white border border-gray-200 rounded-xl text-center">
                <span className="text-xs text-gray-500 block">Total Processed</span>
                <span className="text-xl font-bold text-gray-900">{resultSummary.total_processed}</span>
              </div>
              <div className="p-3 bg-white border border-emerald-200 rounded-xl text-center">
                <span className="text-xs text-emerald-700 block font-semibold">Registered</span>
                <span className="text-xl font-bold text-emerald-600">{resultSummary.successful_count}</span>
              </div>
              <div className="p-3 bg-white border border-red-200 rounded-xl text-center">
                <span className="text-xs text-red-700 block font-semibold">Skipped / Failed</span>
                <span className="text-xl font-bold text-red-600">{resultSummary.failed_count}</span>
              </div>
            </div>

            {/* Error Table if any rows failed */}
            {resultSummary.errors && resultSummary.errors.length > 0 && (
              <div className="flex flex-col gap-2">
                <span className="text-xs font-bold text-red-700 flex items-center gap-1">
                  <AlertCircle className="w-3.5 h-3.5" /> Skipped Rows ({resultSummary.errors.length}):
                </span>
                <div className="max-h-40 overflow-y-auto border border-red-200 rounded-xl bg-red-50/40 p-2 text-xs divide-y divide-red-100">
                  {resultSummary.errors.map((err, idx) => (
                    <div key={idx} className="py-1.5 flex items-center justify-between text-red-800">
                      <span>
                        <strong>Row #{err.row}:</strong> {err.email || err.name || 'Record'}
                      </span>
                      <span className="text-[11px] font-medium text-red-600 bg-red-100 px-2 py-0.5 rounded">
                        {err.reason}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {/* Modal Actions */}
        <div className="flex items-center justify-end gap-3 border-t border-gray-100 pt-3">
          {resultSummary ? (
            <Button variant="primary" onClick={resetState}>
              Done & Close
            </Button>
          ) : (
            <>
              <Button variant="secondary" onClick={resetState} disabled={loading}>
                Cancel
              </Button>
              <Button
                variant="primary"
                onClick={handleConfirmUpload}
                disabled={!file || previewRows.length === 0 || loading}
                className="gap-2"
              >
                {loading ? (
                  <>
                    <span className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                    <span>Processing Batch...</span>
                  </>
                ) : (
                  <>
                    <Sparkles className="w-4 h-4" />
                    <span>Register All ({previewRows.length} Interns)</span>
                  </>
                )}
              </Button>
            </>
          )}
        </div>
      </div>
    </Modal>
  );
};

import React, { useEffect, useState, useRef } from 'react';
import { DashboardLayout } from '../../components/layouts/DashboardLayout';
import { DataTable } from '../../components/organisms/DataTable';
import { Card } from '../../components/molecules/Card';
import { Button } from '../../components/atoms/Button';
import { Badge } from '../../components/atoms/Badge';
import { Alert } from '../../components/molecules/Alert';
import { internService } from '../../services/internService';
import {
  LogIn,
  LogOut,
  Wifi,
  WifiOff,
  Clock,
  ShieldCheck,
  ShieldAlert,
  Radio,
  Timer,
  CheckCircle2,
  Calendar,
} from 'lucide-react';

export const InternAttendancePage = () => {
  const [records, setRecords] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(false);
  const [message, setMessage] = useState(null);

  // WiFi Geofence & Timer State
  const [networkInfo, setNetworkInfo] = useState({
    is_office_network: false,
    client_ip: 'Checking network...',
    network_name: 'Yash Client Corporate Network',
    network_ssid: 'Checking WiFi...',
    is_checked_in: false,
    is_checked_out: false,
    is_timer_running: false,
    active_session_seconds: 0,
    today_status: 'ABSENT',
    check_in_time: null,
    check_out_time: null,
    total_logged_minutes: 0,
  });

  const [sessionSeconds, setSessionSeconds] = useState(0);
  const timerRef = useRef(null);

  const fetchNetworkStatus = async () => {
    try {
      const res = await internService.getNetworkStatus();
      if (res.data) {
        setNetworkInfo(res.data);
        setSessionSeconds(res.data.active_session_seconds || 0);
      }
    } catch (err) {
      console.error('Failed to fetch network status', err);
    }
  };

  const fetchAttendance = async () => {
    try {
      setLoading(true);
      const res = await internService.getAttendanceHistory({ page, page_size: 10 });
      setRecords(res.data?.items || []);
      setTotal(res.data?.total || 0);
    } catch (err) {
      console.error('Failed to fetch attendance', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchNetworkStatus();
    fetchAttendance();

    // Periodic network liveness check every 30 seconds
    const netInterval = setInterval(fetchNetworkStatus, 30000);
    return () => clearInterval(netInterval);
  }, [page]);

  // Real-time ticking stopwatch timer
  useEffect(() => {
    if (networkInfo.is_timer_running && networkInfo.is_office_network) {
      timerRef.current = setInterval(() => {
        setSessionSeconds((prev) => prev + 1);
      }, 1000);
    } else {
      if (timerRef.current) clearInterval(timerRef.current);
    }
    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
    };
  }, [networkInfo.is_timer_running, networkInfo.is_office_network]);

  const handleAttendanceAction = async (actionType) => {
    if (!networkInfo.is_office_network) {
      setMessage({
        type: 'error',
        text: `❌ Attendance Blocked: You must be connected to '${networkInfo.network_ssid}' to mark attendance.`,
      });
      return;
    }

    setMessage(null);
    setActionLoading(true);
    try {
      const res = await internService.markAttendance(actionType);
      setMessage({
        type: 'success',
        text: res.message || `${actionType === 'check_in' ? 'Check In' : 'Check Out'} recorded successfully!`,
      });
      await fetchNetworkStatus();
      fetchAttendance();
    } catch (err) {
      setMessage({
        type: 'error',
        text: err.response?.data?.message || err.response?.data?.data?.details || 'Attendance action failed',
      });
    } finally {
      setActionLoading(false);
    }
  };

  // Format seconds to HH : MM : SS
  const formatTimer = (totalSecs) => {
    const hours = Math.floor(totalSecs / 3600);
    const mins = Math.floor((totalSecs % 3600) / 60);
    const secs = totalSecs % 60;
    return {
      hh: String(hours).padStart(2, '0'),
      mm: String(mins).padStart(2, '0'),
      ss: String(secs).padStart(2, '0'),
    };
  };

  const timerDigits = formatTimer(sessionSeconds);

  const columns = [
    { header: 'Date', key: 'date', render: (r) => r.date },
    {
      header: 'Check In Time',
      key: 'check_in_time',
      render: (r) => (
        <span className="font-mono text-xs font-semibold text-gray-800">
          {r.check_in_time || 'N/A'}
        </span>
      ),
    },
    {
      header: 'Check Out Time',
      key: 'check_out_time',
      render: (r) => (
        <span className="font-mono text-xs font-semibold text-gray-800">
          {r.check_out_time || '—'}
        </span>
      ),
    },
    {
      header: 'Verified Network',
      key: 'network_name',
      render: (r) => (
        <div className="flex items-center gap-1.5 text-xs text-gray-600">
          <Wifi className="w-3.5 h-3.5 text-emerald-600 shrink-0" />
          <span className="truncate max-w-[140px] font-medium">{r.network_name || 'Office WiFi'}</span>
        </div>
      ),
    },
    {
      header: 'Logged Working Hours',
      key: 'total_working_minutes',
      render: (r) => {
        const mins = r.total_working_minutes || 0;
        const hrs = Math.floor(mins / 60);
        const remMins = mins % 60;
        return (
          <span className="text-xs font-mono font-bold text-royal-blue bg-blue-50 px-2 py-0.5 rounded border border-blue-200">
            {mins > 0 ? `${hrs}h ${remMins}m` : 'In Progress'}
          </span>
        );
      },
    },
    {
      header: 'Status',
      key: 'status',
      render: (r) => (
        <Badge
          variant={
            r.status === 'PRESENT'
              ? 'success'
              : r.status === 'HALF_DAY'
              ? 'info'
              : r.status === 'LEAVE'
              ? 'warning'
              : 'danger'
          }
        >
          {r.status}
        </Badge>
      ),
    },
  ];

  return (
    <DashboardLayout activePageTitle="Daily Attendance">
      <div className="flex flex-col gap-6">
        {/* Page Header */}
        <div className="flex items-center justify-between flex-wrap gap-4">
          <div>
            <h1 className="text-2xl font-extrabold text-gray-900">Attendance & WiFi Session</h1>
            <p className="text-sm text-gray-500">
              Verified corporate WiFi geofencing with live connected working session timer
            </p>
          </div>

          {/* Real-time Network Pill Badge */}
          <div
            className={`flex items-center gap-2.5 px-4 py-2 rounded-xl border transition-all ${
              networkInfo.is_office_network
                ? 'bg-emerald-50 border-emerald-300 text-emerald-800'
                : 'bg-red-50 border-red-300 text-red-800'
            }`}
          >
            {networkInfo.is_office_network ? (
              <>
                <span className="relative flex h-3 w-3">
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                  <span className="relative inline-flex rounded-full h-3 w-3 bg-emerald-500"></span>
                </span>
                <Wifi className="w-4 h-4 text-emerald-600" />
                <div className="text-xs">
                  <span className="font-bold block">Connected to Office WiFi</span>
                  <span className="text-[10px] text-emerald-600 font-mono">
                    {networkInfo.network_ssid} ({networkInfo.client_ip})
                  </span>
                </div>
              </>
            ) : (
              <>
                <WifiOff className="w-4 h-4 text-red-600" />
                <div className="text-xs">
                  <span className="font-bold block">Unauthorized Network</span>
                  <span className="text-[10px] text-red-600 font-mono">
                    Connect to Office WiFi to enable attendance
                  </span>
                </div>
              </>
            )}
          </div>
        </div>

        {message && <Alert type={message.type} message={message.text} />}

        {/* Network Warning Banner if disconnected */}
        {!networkInfo.is_office_network && (
          <div className="p-4 bg-red-50 border-2 border-red-200 rounded-2xl flex items-center gap-3.5 text-red-800">
            <div className="p-2.5 bg-red-100 rounded-xl shrink-0">
              <ShieldAlert className="w-6 h-6 text-red-600" />
            </div>
            <div className="text-xs">
              <h4 className="font-bold text-sm text-red-900">Attendance Blocked: Outside Office Network</h4>
              <p className="mt-0.5 text-red-700">
                You are currently connected via an external IP ({networkInfo.client_ip}). To log attendance, please connect your device to the official office WiFi network <strong>{networkInfo.network_ssid}</strong>.
              </p>
            </div>
          </div>
        )}

        {/* Live WiFi Working Session Timer & Check-In Widget */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Main Stopwatch Timer Card */}
          <Card hover={false} className="lg:col-span-2 bg-gradient-to-br from-slate-900 via-indigo-950 to-slate-900 text-white p-6 rounded-2xl border border-indigo-800/40 shadow-md flex flex-col justify-between">
            <div className="flex items-center justify-between border-b border-indigo-800/60 pb-4">
              <div className="flex items-center gap-2.5">
                <div className="p-2 bg-royal-blue/30 rounded-lg border border-blue-400/30">
                  <Timer className="w-5 h-5 text-blue-300" />
                </div>
                <div>
                  <h3 className="text-base font-bold text-white">Live Office Session Timer</h3>
                  <span className="text-xs text-indigo-300 block">
                    {networkInfo.is_timer_running
                      ? '⏱️ Active Working Session on Office WiFi'
                      : networkInfo.is_checked_out
                      ? '✅ Today’s Session Completed'
                      : '⏳ Ready to Check In'}
                  </span>
                </div>
              </div>

              <span
                className={`text-xs px-2.5 py-1 rounded-full font-bold uppercase tracking-wider ${
                  networkInfo.today_status === 'PRESENT'
                    ? 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/40'
                    : networkInfo.today_status === 'HALF_DAY'
                    ? 'bg-blue-500/20 text-blue-300 border border-blue-500/40'
                    : 'bg-gray-700/40 text-gray-300 border border-gray-600'
                }`}
              >
                {networkInfo.today_status}
              </span>
            </div>

            {/* Digital Clock Display */}
            <div className="py-8 flex flex-col items-center justify-center gap-3">
              <div className="flex items-center gap-3 font-mono">
                <div className={`border px-5 py-4 rounded-2xl text-center shadow-inner ${
                  !networkInfo.is_office_network
                    ? 'bg-slate-800/60 border-red-500/40 text-gray-400'
                    : networkInfo.is_timer_running
                    ? 'bg-slate-800/90 border-emerald-500/40 text-white'
                    : 'bg-slate-800/90 border-indigo-500/30 text-white'
                }`}>
                  <span className="text-4xl sm:text-5xl font-black tracking-wider block">
                    {timerDigits.hh}
                  </span>
                  <span className="text-[10px] text-indigo-300 uppercase tracking-widest mt-1 block">Hours</span>
                </div>
                <span className={`text-3xl font-black ${networkInfo.is_timer_running && networkInfo.is_office_network ? 'text-emerald-400 animate-pulse' : 'text-gray-500'}`}>:</span>
                <div className={`border px-5 py-4 rounded-2xl text-center shadow-inner ${
                  !networkInfo.is_office_network
                    ? 'bg-slate-800/60 border-red-500/40 text-gray-400'
                    : networkInfo.is_timer_running
                    ? 'bg-slate-800/90 border-emerald-500/40 text-white'
                    : 'bg-slate-800/90 border-indigo-500/30 text-white'
                }`}>
                  <span className="text-4xl sm:text-5xl font-black tracking-wider block">
                    {timerDigits.mm}
                  </span>
                  <span className="text-[10px] text-indigo-300 uppercase tracking-widest mt-1 block">Minutes</span>
                </div>
                <span className={`text-3xl font-black ${networkInfo.is_timer_running && networkInfo.is_office_network ? 'text-emerald-400 animate-pulse' : 'text-gray-500'}`}>:</span>
                <div className={`border px-5 py-4 rounded-2xl text-center shadow-inner ${
                  !networkInfo.is_office_network
                    ? 'bg-slate-800/60 border-red-500/40 text-gray-400'
                    : networkInfo.is_timer_running
                    ? 'bg-slate-800/90 border-emerald-500/40 text-emerald-400'
                    : 'bg-slate-800/90 border-indigo-500/30 text-emerald-400'
                }`}>
                  <span className="text-4xl sm:text-5xl font-black tracking-wider block">
                    {timerDigits.ss}
                  </span>
                  <span className="text-[10px] text-indigo-300 uppercase tracking-widest mt-1 block">Seconds</span>
                </div>
              </div>

              {!networkInfo.is_office_network && (
                <span className="text-xs font-bold text-red-300 bg-red-950/80 px-3 py-1 rounded-full border border-red-700/60 animate-pulse flex items-center gap-1.5 mt-2">
                  <WifiOff className="w-3.5 h-3.5 text-red-400" />
                  <span>WiFi Disconnected — Timer Paused / Inactive</span>
                </span>
              )}
            </div>

            {/* Timestamps & Info Footer */}
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 border-t border-indigo-800/60 pt-4 text-xs">
              <div>
                <span className="text-indigo-300 text-[11px] block">Check-In Time</span>
                <span className="font-bold text-white font-mono">{networkInfo.check_in_time || 'Not yet'}</span>
              </div>
              <div>
                <span className="text-indigo-300 text-[11px] block">Check-Out Time</span>
                <span className="font-bold text-white font-mono">{networkInfo.check_out_time || '—'}</span>
              </div>
              <div>
                <span className="text-indigo-300 text-[11px] block">Verified SSID</span>
                <span className={`font-bold truncate block ${networkInfo.is_office_network ? 'text-emerald-300' : 'text-red-400'}`}>
                  {networkInfo.network_ssid}
                </span>
              </div>
            </div>
          </Card>

          {/* Action Card: Check-In / Check-Out Controls */}
          <Card hover={false} className="bg-white border border-gray-200 p-6 rounded-2xl flex flex-col justify-between gap-6 shadow-xs">
            <div>
              <div className="flex items-center gap-2 font-bold text-sm mb-1">
                {networkInfo.is_office_network ? (
                  <span className="text-emerald-700 flex items-center gap-1.5">
                    <ShieldCheck className="w-4 h-4 text-emerald-600" />
                    <span>Geofence Status: Verified (Yash Client)</span>
                  </span>
                ) : (
                  <span className="text-red-700 flex items-center gap-1.5">
                    <ShieldAlert className="w-4 h-4 text-red-600" />
                    <span>Geofence Status: Unauthorized Network</span>
                  </span>
                )}
              </div>
              <h3 className="text-lg font-extrabold text-gray-900">Mark Daily Attendance</h3>
              <p className="text-xs text-gray-500 mt-1.5 leading-relaxed">
                {networkInfo.is_office_network
                  ? "Connected to Yash Client WiFi. Check in to start your live working timer."
                  : `Currently connected to an unauthorized network (${networkInfo.network_ssid}). Attendance & timer will remain stopped until you connect to the Yash Client WiFi.`}
              </p>
            </div>

            <div className="flex flex-col gap-3">
              <Button
                variant="primary"
                size="lg"
                onClick={() => handleAttendanceAction('check_in')}
                disabled={
                  actionLoading ||
                  !networkInfo.is_office_network ||
                  networkInfo.is_checked_in
                }
                className="w-full gap-2 py-3 text-sm font-bold shadow-sm"
              >
                <LogIn className="w-4 h-4" />
                {!networkInfo.is_office_network
                  ? '🔒 Connect to Yash Client WiFi'
                  : networkInfo.is_checked_in
                  ? 'Checked In Today ✓'
                  : 'Check In'}
              </Button>

              <Button
                variant="secondary"
                size="lg"
                onClick={() => handleAttendanceAction('check_out')}
                disabled={
                  actionLoading ||
                  !networkInfo.is_office_network ||
                  !networkInfo.is_checked_in ||
                  networkInfo.is_checked_out
                }
                className="w-full gap-2 py-3 text-sm font-bold border-gray-300 hover:bg-gray-100"
              >
                <LogOut className="w-4 h-4" />
                {networkInfo.is_checked_out ? 'Checked Out Today ✓' : 'Check Out'}
              </Button>
            </div>

            <div className="p-3 bg-gray-50 rounded-xl border border-gray-200 text-[11px] text-gray-600 flex items-center gap-2">
              <Radio className={`w-3.5 h-3.5 shrink-0 ${networkInfo.is_office_network ? 'text-emerald-600 animate-pulse' : 'text-red-500'}`} />
              <span>
                {networkInfo.is_office_network
                  ? 'Timer is running actively on Yash Client WiFi.'
                  : 'Timer is stopped. Connect to Yash Client WiFi to activate.'}
              </span>
            </div>
          </Card>
        </div>

        {/* History Table */}
        <DataTable
          columns={columns}
          data={records}
          total={total}
          page={page}
          pageSize={10}
          onPageChange={setPage}
          searchPlaceholder="Search attendance date..."
          loading={loading}
        />
      </div>
    </DashboardLayout>
  );
};

import React from 'react';
import { Gauge, Activity, AlertTriangle, ShieldCheck, Clock, UserCheck } from 'lucide-react';

export const AIWorkloadForecast = ({ forecast, loading }) => {
  if (loading) {
    return (
      <div className="bg-white border border-gray-100 rounded-2xl p-6 shadow-sm flex flex-col items-center justify-center min-h-[200px] gap-2 animate-pulse">
        <Activity className="w-6 h-6 text-primary animate-spin" />
        <p className="text-sm font-semibold text-gray-700">AI forecasting team sprint capacity & workload...</p>
      </div>
    );
  }

  if (!forecast) return null;

  const { overall_team_health, average_utilization_pct, intern_workloads, rebalancing_recommendations, summary } = forecast;

  const healthColors = {
    OPTIMAL: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    BALANCED: 'bg-blue-50 text-blue-700 border-blue-200',
    OVERLOADED: 'bg-amber-50 text-amber-700 border-amber-200',
    AT_RISK: 'bg-rose-50 text-rose-700 border-rose-200',
  }[overall_team_health] || 'bg-blue-50 text-blue-700 border-blue-200';

  const riskColors = {
    LOW: 'bg-emerald-100 text-emerald-800',
    MODERATE: 'bg-blue-100 text-blue-800',
    HIGH: 'bg-amber-100 text-amber-800',
    CRITICAL: 'bg-rose-100 text-rose-800',
  };

  return (
    <div className="bg-white border border-gray-100 rounded-2xl p-6 shadow-sm flex flex-col gap-5">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2.5">
          <div className="p-2 bg-emerald-50 text-emerald-600 rounded-xl">
            <Gauge className="w-5 h-5" />
          </div>
          <div>
            <h3 className="font-bold text-gray-900 text-base">AI Sprint Workload & Burnout Forecast</h3>
            <p className="text-xs text-gray-500">{summary}</p>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <span className={`px-3 py-1 text-xs font-bold rounded-full border ${healthColors}`}>
            {overall_team_health} HEALTH
          </span>
          <div className="flex flex-col items-end">
            <span className="text-xl font-black text-gray-900 leading-none">{average_utilization_pct}%</span>
            <span className="text-[10px] text-gray-400 font-semibold uppercase">Avg Capacity</span>
          </div>
        </div>
      </div>

      {/* Intern Workloads List */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        {intern_workloads?.map((item) => (
          <div key={item.intern_id} className="p-3.5 bg-gray-50/70 border border-gray-100 rounded-xl flex flex-col gap-2 text-xs">
            <div className="flex items-center justify-between">
              <span className="font-bold text-gray-900 text-sm">{item.intern_name}</span>
              <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${riskColors[item.burnout_risk] || 'bg-gray-100 text-gray-700'}`}>
                {item.burnout_risk} RISK
              </span>
            </div>

            {/* Progress Bar */}
            <div className="flex flex-col gap-1">
              <div className="flex justify-between text-[11px] text-gray-500 font-medium">
                <span>{item.assigned_tasks_count} Active Tasks (~{item.total_estimated_hours} hrs)</span>
                <span className="font-bold text-gray-700">{item.capacity_utilization_pct}%</span>
              </div>
              <div className="w-full bg-gray-200 h-2 rounded-full overflow-hidden">
                <div
                  className={`h-full rounded-full transition-all duration-500 ${
                    item.capacity_utilization_pct > 100
                      ? 'bg-rose-500'
                      : item.capacity_utilization_pct > 80
                      ? 'bg-amber-500'
                      : 'bg-primary'
                  }`}
                  style={{ width: `${Math.min(100, item.capacity_utilization_pct)}%` }}
                />
              </div>
            </div>

            <p className="text-[11px] text-gray-600 bg-white p-2 rounded-lg border border-gray-100">
              💡 <strong>Suggested Action:</strong> {item.suggested_action}
            </p>
          </div>
        ))}
      </div>

      {/* Rebalancing Recommendations */}
      {rebalancing_recommendations && rebalancing_recommendations.length > 0 && (
        <div className="p-3 bg-blue-50/50 rounded-xl border border-blue-100 flex flex-col gap-1 text-xs">
          <span className="font-bold text-primary text-[11px] uppercase tracking-wide">
            Sprint Rebalancing Insights:
          </span>
          <div className="flex flex-col gap-1 text-gray-700 text-[11px]">
            {rebalancing_recommendations.map((rec, rIdx) => (
              <span key={rIdx}>• {rec}</span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

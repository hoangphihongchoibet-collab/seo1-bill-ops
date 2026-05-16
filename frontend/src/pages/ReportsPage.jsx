import { useState, useEffect, useMemo, useCallback } from 'react';
import {
  BarChart3, FileText, Users, Tag, Globe, Wallet,
  Calendar, History as HistoryIcon, TrendingUp,
} from 'lucide-react';
import toast from 'react-hot-toast';
import reportsService from '../services/reportsService';
import HistoryTab from '../components/reports/HistoryTab';

// ---------- Date preset helpers ----------
// Use local date (NOT toISOString — that converts to UTC and shifts by tz offset).
const fmt = (d) => {
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, '0');
  const day = String(d.getDate()).padStart(2, '0');
  return `${y}-${m}-${day}`;
};

const getPresetRange = (preset) => {
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  const end = new Date(today);

  switch (preset) {
    case 'today':
      return { start: fmt(today), end: fmt(end) };
    case '7d': {
      const s = new Date(today); s.setDate(s.getDate() - 6);
      return { start: fmt(s), end: fmt(end) };
    }
    case '30d': {
      const s = new Date(today); s.setDate(s.getDate() - 29);
      return { start: fmt(s), end: fmt(end) };
    }
    case 'month': {
      const s = new Date(today.getFullYear(), today.getMonth(), 1);
      return { start: fmt(s), end: fmt(end) };
    }
    case 'quarter': {
      const q = Math.floor(today.getMonth() / 3);
      const s = new Date(today.getFullYear(), q * 3, 1);
      return { start: fmt(s), end: fmt(end) };
    }
    case 'year': {
      const s = new Date(today.getFullYear(), 0, 1);
      return { start: fmt(s), end: fmt(end) };
    }
    case 'all':
    default:
      return { start: '', end: '' };
  }
};

const PRESETS = [
  { id: 'today', label: 'Hôm nay' },
  { id: '7d', label: '7 ngày' },
  { id: '30d', label: '30 ngày' },
  { id: 'month', label: 'Tháng này' },
  { id: 'quarter', label: 'Quý này' },
  { id: 'year', label: 'Năm nay' },
  { id: 'all', label: 'Tất cả' },
];

const CURRENCIES = [
  { value: 'all', label: 'Tất cả' },
  { value: 'USDT', label: 'USDT' },
  { value: 'VND', label: 'VND' },
  { value: 'USD', label: 'USD' },
];

// ---------- Utils ----------
const formatNumber = (n, currency) => {
  if (n == null) return '-';
  const locale = currency === 'VND' ? 'vi-VN' : 'en-US';
  return new Intl.NumberFormat(locale, { maximumFractionDigits: 2 }).format(n);
};

// ---------- Component ----------
const ReportsPage = () => {
  const [activeTab, setActiveTab] = useState('history'); // 'history' | 'aggregate'
  const [preset, setPreset] = useState('30d');
  const [startDate, setStartDate] = useState(() => getPresetRange('30d').start);
  const [endDate, setEndDate] = useState(() => getPresetRange('30d').end);
  const [currency, setCurrency] = useState('all');

  const [summary, setSummary] = useState(null);
  const [loadingSummary, setLoadingSummary] = useState(false);

  // Compute filter object for API calls.
  // Convert local date strings → UTC ISO datetime range so backend
  // (which compares against UTC `created_at`) matches correctly regardless of tz.
  const filters = useMemo(() => ({
    start_date: startDate ? new Date(`${startDate}T00:00:00`).toISOString() : undefined,
    end_date: endDate ? new Date(`${endDate}T23:59:59.999`).toISOString() : undefined,
    currency,
  }), [startDate, endDate, currency]);

  // Update dates when preset clicked
  const handlePreset = (id) => {
    setPreset(id);
    const { start, end } = getPresetRange(id);
    setStartDate(start);
    setEndDate(end);
  };

  // Switching to custom dates clears preset highlight
  const handleStartChange = (v) => {
    setStartDate(v);
    setPreset('custom');
  };
  const handleEndChange = (v) => {
    setEndDate(v);
    setPreset('custom');
  };

  // Load summary
  const loadSummary = useCallback(async () => {
    try {
      setLoadingSummary(true);
      const data = await reportsService.getSummary(filters);
      setSummary(data);
    } catch (err) {
      toast.error('Lỗi tải tổng quan: ' + (err.response?.data?.error || err.message));
    } finally {
      setLoadingSummary(false);
    }
  }, [filters]);

  useEffect(() => {
    loadSummary();
  }, [loadSummary]);

  return (
    <div className="py-6 px-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-5 flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900 mb-0.5">Khu Báo Cáo</h1>
            <p className="text-sm text-amber-600">⚠️ Đang phát triển — chưa hoàn thiện</p>
          </div>
        </div>

        {/* KPI Cards */}
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-2 mb-5">
          <KpiCard
            icon={<FileText className="w-3.5 h-3.5 text-blue-400" />}
            label="Phiếu"
            value={summary?.invoice_count ?? 0}
            tone="slate"
            loading={loadingSummary}
          />
          <KpiCard
            icon={<TrendingUp className="w-3.5 h-3.5 text-emerald-300" />}
            label={currency === 'all' ? 'Tổng (mixed)' : `Tổng ${currency}`}
            value={currency === 'all' ? '—' : formatNumber(summary?.total_amount, currency)}
            tone="emerald"
            loading={loadingSummary}
            title={currency === 'all' ? 'Chọn 1 currency để xem tổng tiền chính xác' : undefined}
          />
          <KpiCard
            icon={<Users className="w-3.5 h-3.5 text-purple-300" />}
            label="Người đề xuất"
            value={summary?.people_count ?? 0}
            tone="purple"
            loading={loadingSummary}
          />
          <KpiCard
            icon={<Tag className="w-3.5 h-3.5 text-amber-300" />}
            label="Thương hiệu"
            value={summary?.brand_count ?? 0}
            tone="amber"
            loading={loadingSummary}
          />
          <KpiCard
            icon={<Globe className="w-3.5 h-3.5 text-cyan-300" />}
            label="Domain"
            value={summary?.domain_count ?? 0}
            tone="cyan"
            loading={loadingSummary}
          />
        </div>

        {/* Filter Bar */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4 mb-4">
          <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-3">
            {/* Date presets */}
            <div className="flex items-center flex-wrap gap-1.5">
              <Calendar className="w-3.5 h-3.5 text-gray-500 mr-1" />
              {PRESETS.map((p) => (
                <button
                  key={p.id}
                  onClick={() => handlePreset(p.id)}
                  className={`px-2.5 py-1 text-xs rounded-md font-medium transition-colors ${
                    preset === p.id
                      ? 'bg-blue-600 text-white'
                      : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                  }`}
                >
                  {p.label}
                </button>
              ))}
            </div>

            {/* Custom range + currency */}
            <div className="flex items-center flex-wrap gap-2">
              <input
                type="date"
                value={startDate}
                onChange={(e) => handleStartChange(e.target.value)}
                className="px-2 py-1 text-xs border border-gray-300 rounded-md focus:ring-1 focus:ring-blue-500 focus:border-transparent"
              />
              <span className="text-xs text-gray-400">→</span>
              <input
                type="date"
                value={endDate}
                onChange={(e) => handleEndChange(e.target.value)}
                className="px-2 py-1 text-xs border border-gray-300 rounded-md focus:ring-1 focus:ring-blue-500 focus:border-transparent"
              />

              <div className="flex items-center gap-1 ml-2 pl-2 border-l border-gray-200">
                <Wallet className="w-3.5 h-3.5 text-gray-500" />
                <select
                  value={currency}
                  onChange={(e) => setCurrency(e.target.value)}
                  className="px-2 py-1 text-xs border border-gray-300 rounded-md focus:ring-1 focus:ring-blue-500 focus:border-transparent bg-white"
                >
                  {CURRENCIES.map((c) => (
                    <option key={c.value} value={c.value}>{c.label}</option>
                  ))}
                </select>
              </div>
            </div>
          </div>
        </div>

        {/* Tabs */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 overflow-hidden">
          <div className="border-b border-gray-200 px-4 flex items-center">
            <TabButton
              active={activeTab === 'history'}
              onClick={() => setActiveTab('history')}
              icon={<HistoryIcon className="w-3.5 h-3.5" />}
              label="Lịch sử phiếu"
            />
            <TabButton
              active={activeTab === 'aggregate'}
              onClick={() => setActiveTab('aggregate')}
              icon={<BarChart3 className="w-3.5 h-3.5" />}
              label="Chi phí theo..."
            />
          </div>

          <div className="p-4">
            {activeTab === 'history' ? (
              <HistoryTab filters={filters} />
            ) : (
              <AggregateTabPlaceholder filters={filters} />
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

// ---------- Subcomponents ----------
const toneClasses = {
  slate: 'bg-slate-900 border-slate-700 text-slate-400',
  emerald: 'bg-emerald-900 border-emerald-700 text-emerald-200',
  purple: 'bg-purple-900 border-purple-700 text-purple-200',
  amber: 'bg-amber-900 border-amber-700 text-amber-200',
  cyan: 'bg-cyan-900 border-cyan-700 text-cyan-200',
};

const KpiCard = ({ icon, label, value, tone = 'slate', loading, title }) => (
  <div className={`${toneClasses[tone]} border rounded-lg p-3 shadow-sm`} title={title}>
    <div className="flex items-center space-x-1.5 mb-1.5">
      {icon}
      <p className="text-[10px] font-medium uppercase tracking-wider">{label}</p>
    </div>
    <p className="text-lg font-bold text-white truncate" title={String(value)}>
      {loading ? '…' : value}
    </p>
  </div>
);

const TabButton = ({ active, onClick, icon, label }) => (
  <button
    onClick={onClick}
    className={`flex items-center space-x-1.5 px-4 py-2.5 text-xs font-medium border-b-2 -mb-px transition-colors ${
      active
        ? 'border-blue-600 text-blue-600'
        : 'border-transparent text-gray-600 hover:text-gray-900'
    }`}
  >
    {icon}
    <span>{label}</span>
  </button>
);

const AggregateTabPlaceholder = ({ filters }) => (
  <div className="text-center py-10">
    <BarChart3 className="w-10 h-10 text-gray-300 mx-auto mb-2" />
    <p className="text-sm text-gray-600 font-medium">Chi phí theo... — đang phát triển</p>
    <p className="text-xs text-gray-400 mt-1">
      Filter: {filters.start_date || 'all'} → {filters.end_date || 'all'} | {filters.currency}
    </p>
  </div>
);

export default ReportsPage;

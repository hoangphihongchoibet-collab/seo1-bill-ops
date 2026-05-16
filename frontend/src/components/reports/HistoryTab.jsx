import { useState, useEffect, useMemo, useCallback } from 'react';
import { Search, ArrowUpDown, ArrowUp, ArrowDown, ChevronLeft, ChevronRight, Loader2, Eye, RefreshCw } from 'lucide-react';
import toast from 'react-hot-toast';
import reportsService from '../../services/reportsService';
import InvoicePreviewModal from './InvoicePreviewModal';

const PER_PAGE = 20;

const formatAmount = (n, currency) => {
  if (n == null) return '-';
  const locale = currency === 'VND' ? 'vi-VN' : 'en-US';
  return new Intl.NumberFormat(locale, { maximumFractionDigits: 2 }).format(n);
};

const formatDate = (iso) => {
  if (!iso) return '-';
  const d = new Date(iso);
  return d.toLocaleString('vi-VN', {
    day: '2-digit', month: '2-digit', year: 'numeric',
    hour: '2-digit', minute: '2-digit',
  });
};

const useDebounced = (value, ms = 300) => {
  const [v, setV] = useState(value);
  useEffect(() => {
    const t = setTimeout(() => setV(value), ms);
    return () => clearTimeout(t);
  }, [value, ms]);
  return v;
};

const SortHeader = ({ label, field, sortBy, sortDir, onSort, align = 'left' }) => {
  const active = sortBy === field;
  const Icon = !active ? ArrowUpDown : sortDir === 'asc' ? ArrowUp : ArrowDown;
  return (
    <button
      onClick={() => onSort(field)}
      className={`flex items-center gap-1 text-[10px] font-semibold text-gray-600 uppercase tracking-wider hover:text-gray-900 ${
        align === 'right' ? 'justify-end w-full' : ''
      }`}
    >
      <span>{label}</span>
      <Icon className={`w-3 h-3 ${active ? 'text-blue-600' : 'text-gray-400'}`} />
    </button>
  );
};

const HistoryTab = ({ filters }) => {
  const [search, setSearch] = useState('');
  const debouncedSearch = useDebounced(search, 300);

  const [page, setPage] = useState(1);
  const [sortBy, setSortBy] = useState('created_at');
  const [sortDir, setSortDir] = useState('desc');

  const [data, setData] = useState({ invoices: [], total: 0, pages: 0 });
  const [loading, setLoading] = useState(false);

  const [selectedId, setSelectedId] = useState(null);

  // Reset to page 1 whenever filters/search/sort change
  useEffect(() => { setPage(1); }, [filters, debouncedSearch, sortBy, sortDir]);

  const queryParams = useMemo(() => ({
    ...filters,
    q: debouncedSearch || undefined,
    page,
    per_page: PER_PAGE,
    sort_by: sortBy,
    sort_dir: sortDir,
  }), [filters, debouncedSearch, page, sortBy, sortDir]);

  const loadInvoices = useCallback(async () => {
    try {
      setLoading(true);
      const res = await reportsService.listInvoices(queryParams);
      setData(res);
    } catch (err) {
      toast.error('Lỗi tải danh sách: ' + (err.response?.data?.error || err.message));
    } finally {
      setLoading(false);
    }
  }, [queryParams]);

  useEffect(() => { loadInvoices(); }, [loadInvoices]);

  const handleSort = (field) => {
    if (sortBy === field) {
      setSortDir((d) => (d === 'asc' ? 'desc' : 'asc'));
    } else {
      setSortBy(field);
      setSortDir('desc');
    }
  };

  const handleDeleted = (id) => {
    setData((d) => ({
      ...d,
      invoices: d.invoices.filter((inv) => inv.id !== id),
      total: Math.max(0, d.total - 1),
    }));
  };

  return (
    <div>
      {/* Search */}
      <div className="flex items-center gap-2 mb-3">
        <div className="relative flex-1 max-w-md">
          <Search className="w-3.5 h-3.5 text-gray-400 absolute left-2.5 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Tìm theo người đề xuất, thương hiệu, domain..."
            className="w-full pl-7 pr-3 py-1.5 text-xs border border-gray-300 rounded-md focus:ring-1 focus:ring-blue-500 focus:border-transparent"
          />
        </div>
        <div className="text-xs text-gray-500 ml-auto flex items-center gap-2">
          {loading ? (
            <span className="flex items-center gap-1"><Loader2 className="w-3 h-3 animate-spin" /> Đang tải...</span>
          ) : (
            <>Tổng: <span className="font-semibold text-gray-900">{data.total}</span> phiếu</>
          )}
          <button
            onClick={loadInvoices}
            disabled={loading}
            className="flex items-center gap-1 px-2 py-1 text-xs font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            title="Tải lại danh sách"
          >
            <RefreshCw className={`w-3 h-3 ${loading ? 'animate-spin' : ''}`} />
            <span>Refresh</span>
          </button>
        </div>
      </div>

      {/* Table */}
      <div className="overflow-x-auto border border-gray-200 rounded-md">
        <table className="w-full">
          <thead className="bg-slate-50 border-b border-gray-200">
            <tr>
              <th className="px-3 py-2 text-left w-16">
                <span className="text-[10px] font-semibold text-gray-600 uppercase tracking-wider">ID</span>
              </th>
              <th className="px-3 py-2 text-left">
                <SortHeader label="Ngày tạo" field="created_at" sortBy={sortBy} sortDir={sortDir} onSort={handleSort} />
              </th>
              <th className="px-3 py-2 text-left">
                <span className="text-[10px] font-semibold text-gray-600 uppercase tracking-wider">Người đề xuất</span>
              </th>
              <th className="px-3 py-2 text-left">
                <span className="text-[10px] font-semibold text-gray-600 uppercase tracking-wider">Loại DV</span>
              </th>
              <th className="px-3 py-2 text-right">
                <SortHeader label="Tổng tiền" field="total_amount" sortBy={sortBy} sortDir={sortDir} onSort={handleSort} align="right" />
              </th>
              <th className="px-3 py-2 text-left">
                <span className="text-[10px] font-semibold text-gray-600 uppercase tracking-wider">Currency</span>
              </th>
              <th className="px-3 py-2 text-left">
                <span className="text-[10px] font-semibold text-gray-600 uppercase tracking-wider">Thanh toán</span>
              </th>
              <th className="px-3 py-2 text-center w-20">
                <span className="text-[10px] font-semibold text-gray-600 uppercase tracking-wider">Xem</span>
              </th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {data.invoices.length === 0 && !loading ? (
              <tr>
                <td colSpan={8} className="px-3 py-10 text-center text-sm text-gray-500">
                  Không có phiếu nào khớp điều kiện
                </td>
              </tr>
            ) : (
              data.invoices.map((inv) => (
                <tr
                  key={inv.id}
                  className="hover:bg-blue-50/40 cursor-pointer transition-colors"
                  onClick={() => setSelectedId(inv.id)}
                >
                  <td className="px-3 py-2 text-xs font-mono text-gray-500">#{inv.id}</td>
                  <td className="px-3 py-2 text-xs text-gray-700 whitespace-nowrap">{formatDate(inv.created_at)}</td>
                  <td className="px-3 py-2 text-xs font-medium text-gray-900">{inv.nguoi_de_xuat || '-'}</td>
                  <td className="px-3 py-2 text-xs text-gray-700">{inv.loai_dich_vu || '-'}</td>
                  <td className="px-3 py-2 text-xs font-semibold text-gray-900 text-right whitespace-nowrap">
                    {formatAmount(inv.total_amount, inv.currency)}
                  </td>
                  <td className="px-3 py-2">
                    <CurrencyBadge currency={inv.currency} />
                  </td>
                  <td className="px-3 py-2 text-xs text-gray-600 truncate max-w-[160px]" title={inv.payment_wallet_type}>
                    {inv.payment_wallet_type || '-'}
                  </td>
                  <td className="px-3 py-2 text-center">
                    <Eye className="w-3.5 h-3.5 text-gray-400 inline" />
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {/* Pagination */}
      {data.pages > 1 && (
        <div className="flex items-center justify-between mt-3">
          <div className="text-xs text-gray-500">
            Trang {page} / {data.pages}
          </div>
          <div className="flex items-center gap-1">
            <button
              onClick={() => setPage((p) => Math.max(1, p - 1))}
              disabled={page === 1 || loading}
              className="p-1.5 text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
            >
              <ChevronLeft className="w-3.5 h-3.5" />
            </button>
            <span className="text-xs text-gray-700 px-2">{page}</span>
            <button
              onClick={() => setPage((p) => Math.min(data.pages, p + 1))}
              disabled={page >= data.pages || loading}
              className="p-1.5 text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
            >
              <ChevronRight className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>
      )}

      {selectedId != null && (
        <InvoicePreviewModal
          invoiceId={selectedId}
          onClose={() => setSelectedId(null)}
          onDeleted={handleDeleted}
        />
      )}
    </div>
  );
};

const CurrencyBadge = ({ currency }) => {
  if (!currency) return <span className="text-xs text-gray-400">-</span>;
  const tones = {
    USDT: 'bg-emerald-100 text-emerald-800',
    VND: 'bg-amber-100 text-amber-800',
    USD: 'bg-blue-100 text-blue-800',
  };
  return (
    <span className={`px-1.5 py-0.5 text-[10px] font-medium rounded ${tones[currency] || 'bg-gray-100 text-gray-700'}`}>
      {currency}
    </span>
  );
};

export default HistoryTab;

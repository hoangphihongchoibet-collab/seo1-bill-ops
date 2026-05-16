import { useEffect, useState } from 'react';
import { X, Copy, Trash2, Loader2, Calendar, User, Wallet, Hash } from 'lucide-react';
import toast from 'react-hot-toast';
import reportsService from '../../services/reportsService';

const InvoicePreviewModal = ({ invoiceId, onClose, onDeleted }) => {
  const [invoice, setInvoice] = useState(null);
  const [loading, setLoading] = useState(true);
  const [deleting, setDeleting] = useState(false);

  useEffect(() => {
    let active = true;
    setLoading(true);
    reportsService.getInvoice(invoiceId)
      .then((data) => {
        if (active) setInvoice(data);
      })
      .catch((err) => {
        toast.error('Lỗi tải phiếu: ' + (err.response?.data?.error || err.message));
        onClose();
      })
      .finally(() => active && setLoading(false));
    return () => { active = false; };
  }, [invoiceId, onClose]);

  // Close on Escape
  useEffect(() => {
    const onKey = (e) => e.key === 'Escape' && onClose();
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [onClose]);

  const handleCopy = async () => {
    if (!invoice?.invoice_text) return;
    try {
      await navigator.clipboard.writeText(invoice.invoice_text);
      toast.success('Đã copy nội dung phiếu');
    } catch {
      toast.error('Không thể copy. Vui lòng copy thủ công.');
    }
  };

  const handleDelete = async () => {
    if (!window.confirm(`Xoá phiếu #${invoice.id}? Hành động này không thể hoàn tác.`)) return;
    try {
      setDeleting(true);
      await reportsService.deleteInvoice(invoice.id);
      toast.success('Đã xoá phiếu');
      onDeleted?.(invoice.id);
      onClose();
    } catch (err) {
      toast.error('Lỗi xoá: ' + (err.response?.data?.error || err.message));
    } finally {
      setDeleting(false);
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4"
      onClick={onClose}
    >
      <div
        className="bg-white rounded-lg shadow-xl max-w-3xl w-full max-h-[90vh] flex flex-col"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="flex items-start justify-between p-4 border-b border-gray-200">
          <div className="flex-1 min-w-0">
            {loading ? (
              <div className="text-sm text-gray-500 flex items-center gap-2">
                <Loader2 className="w-4 h-4 animate-spin" />
                Đang tải...
              </div>
            ) : invoice ? (
              <>
                <h3 className="text-base font-bold text-gray-900 mb-1.5">
                  Phiếu #{invoice.id}
                </h3>
                <div className="flex flex-wrap gap-x-4 gap-y-1 text-xs text-gray-600">
                  <span className="flex items-center gap-1">
                    <User className="w-3 h-3" /> {invoice.nguoi_de_xuat || '-'}
                  </span>
                  <span className="flex items-center gap-1">
                    <Hash className="w-3 h-3" /> {invoice.loai_dich_vu || '-'}
                  </span>
                  <span className="flex items-center gap-1">
                    <Calendar className="w-3 h-3" />
                    {invoice.created_at
                      ? new Date(invoice.created_at).toLocaleString('vi-VN')
                      : '-'}
                  </span>
                  <span className="flex items-center gap-1 font-medium text-gray-900">
                    <Wallet className="w-3 h-3" />
                    {new Intl.NumberFormat(invoice.currency === 'VND' ? 'vi-VN' : 'en-US').format(invoice.total_amount || 0)} {invoice.currency || ''}
                  </span>
                </div>
              </>
            ) : null}
          </div>
          <button
            onClick={onClose}
            className="p-1 text-gray-400 hover:text-gray-700 hover:bg-gray-100 rounded transition-colors ml-2"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Body */}
        <div className="flex-1 overflow-y-auto p-4">
          {loading ? (
            <div className="text-center py-10 text-sm text-gray-500">
              <Loader2 className="w-6 h-6 animate-spin mx-auto mb-2" />
              Đang tải nội dung...
            </div>
          ) : invoice?.invoice_text ? (
            <pre className="bg-slate-50 border border-slate-200 rounded-md p-3 text-xs font-mono whitespace-pre-wrap text-gray-800 overflow-x-auto">
              {invoice.invoice_text}
            </pre>
          ) : (
            <div className="text-center py-10 text-sm text-gray-500">
              Phiếu này không có nội dung
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="flex items-center justify-between p-3 border-t border-gray-200 bg-gray-50">
          <button
            onClick={handleDelete}
            disabled={loading || deleting || !invoice}
            className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-red-600 bg-white border border-red-200 rounded-md hover:bg-red-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            {deleting ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Trash2 className="w-3.5 h-3.5" />}
            <span>Xoá phiếu</span>
          </button>
          <div className="flex items-center gap-2">
            <button
              onClick={onClose}
              className="px-3 py-1.5 text-xs font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 transition-colors"
            >
              Đóng
            </button>
            <button
              onClick={handleCopy}
              disabled={loading || !invoice?.invoice_text}
              className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-white bg-blue-600 rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              <Copy className="w-3.5 h-3.5" />
              <span>Copy</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default InvoicePreviewModal;

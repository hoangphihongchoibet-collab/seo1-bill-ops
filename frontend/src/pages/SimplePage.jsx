import { useState, useEffect } from 'react';
import { Upload, FileText, TrendingUp, DollarSign, CheckCircle, Info, Tag, Check, X, AlertCircle } from 'lucide-react';
import FileUpload from '../components/shared/FileUpload';
import LoadingSpinner from '../components/shared/LoadingSpinner';
import ErrorAlert from '../components/shared/ErrorAlert';
import InvoiceCard from '../components/InvoiceCard';
import invoiceService from '../services/invoiceService';
import { getErrorMessage } from '../utils/helpers';

const STORAGE_KEY = 'bill_webapp_invoices';

const SimplePage = () => {
  // Load invoices from localStorage on mount
  const [invoices, setInvoices] = useState(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      return saved ? JSON.parse(saved) : [];
    } catch (error) {
      console.error('Error loading invoices from localStorage:', error);
      return [];
    }
  });
  const [processing, setProcessing] = useState(false);
  const [error, setError] = useState('');
  const [uploadCount, setUploadCount] = useState(0);

  // Save invoices to localStorage whenever they change
  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(invoices));
    } catch (error) {
      console.error('Error saving invoices to localStorage:', error);
    }
  }, [invoices]);

  const handleFileSelect = async (selectedFile) => {
    setError('');
    setProcessing(true);

    try {
      // Auto-generate invoice immediately
      const result = await invoiceService.createInvoice(selectedFile, {
        linkNghiemThu: '',
        nghiemThuType: 'Nghiệm thu trước',
        paymentWalletType: 'USDT - BEP20',
        paymentAddress: '',  // Empty to use payment info from CSV
      });

      // Add invoice to list
      setInvoices(prev => [...prev, {
        id: Date.now(), // Temporary ID for frontend
        fileName: selectedFile.name,
        invoice: result.invoice,
      }]);

      setUploadCount(prev => prev + 1);
    } catch (err) {
      console.error('Error:', err);
      setError(getErrorMessage(err));
    } finally {
      setProcessing(false);
    }
  };

  const handleRemoveInvoice = (id) => {
    setInvoices(prev => prev.filter(inv => inv.id !== id));
  };

  const handleUpdateInvoice = (id, updatedInvoice) => {
    setInvoices(prev => prev.map(inv =>
      inv.id === id ? { ...inv, invoice: updatedInvoice } : inv
    ));
  };

  // Calculate statistics with currency separation
  const calculateStats = () => {
    const totalInvoices = invoices.length;
    let totalUSDT = 0;
    let totalUSD = 0;
    let totalVND = 0;
    let totalItems = 0;
    let totalWebsites = 0;

    invoices.forEach(inv => {
      // Parse invoice text to extract total amount and currency
      const lines = inv.invoice.invoice_text.split('\n');
      const totalLine = lines.find(line => line.startsWith('Tổng phiếu thanh toán:'));
      if (totalLine) {
        const match = totalLine.match(/[\d,]+/);
        const amount = match ? parseFloat(match[0].replace(/,/g, '')) : 0;

        // Detect currency
        if (totalLine.includes('USDT')) {
          totalUSDT += amount;
        } else if (totalLine.includes('USD')) {
          totalUSD += amount;
        } else if (totalLine.includes('VND') || totalLine.includes('VNĐ')) {
          totalVND += amount;
        }
      }

      // Count brands/items
      totalItems += inv.invoice.groups?.length || 0;

      // Count websites (items in all groups)
      inv.invoice.groups?.forEach(group => {
        totalWebsites += group.items?.length || 0;
      });
    });

    return { totalInvoices, totalUSDT, totalUSD, totalVND, totalItems, totalWebsites };
  };

  const stats = calculateStats();

  return (
    <div className="py-8 px-6">
      <div className="max-w-7xl mx-auto">
        {/* Header - Crypto Style */}
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-gray-900 mb-1">Khu Tạo Phiếu Thanh Toán</h1>
          <p className="text-sm text-gray-500">Tạo phiếu thanh toán nhanh hơn từ file CSV</p>
        </div>

        {/* Statistics Cards - Crypto Dashboard Style */}
        {invoices.length > 0 && (
          <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-2 mb-6">
            {/* Total Invoices */}
            <div className="bg-slate-900 border border-slate-700 rounded-lg p-3 shadow-lg">
              <div className="flex items-center space-x-1.5 mb-1.5">
                <FileText className="w-3.5 h-3.5 text-blue-400" />
                <p className="text-[10px] font-medium text-slate-400 uppercase tracking-wider">Phiếu</p>
              </div>
              <p className="text-xl font-bold text-white">{stats.totalInvoices}</p>
            </div>

            {/* Total Brands */}
            <div className="bg-slate-900 border border-slate-700 rounded-lg p-3 shadow-lg">
              <div className="flex items-center space-x-1.5 mb-1.5">
                <Tag className="w-3.5 h-3.5 text-purple-400" />
                <p className="text-[10px] font-medium text-slate-400 uppercase tracking-wider">Thương hiệu</p>
              </div>
              <p className="text-xl font-bold text-white">{stats.totalItems}</p>
            </div>

            {/* Total Websites */}
            <div className="bg-slate-900 border border-slate-700 rounded-lg p-3 shadow-lg">
              <div className="flex items-center space-x-1.5 mb-1.5">
                <TrendingUp className="w-3.5 h-3.5 text-green-400" />
                <p className="text-[10px] font-medium text-slate-400 uppercase tracking-wider">Website</p>
              </div>
              <p className="text-xl font-bold text-white">{stats.totalWebsites}</p>
            </div>

            {/* USDT */}
            {stats.totalUSDT > 0 && (
              <div className="bg-emerald-900 border border-emerald-700 rounded-lg p-3 shadow-lg">
                <div className="flex items-center space-x-1.5 mb-1.5">
                  <DollarSign className="w-3.5 h-3.5 text-emerald-300" />
                  <p className="text-[10px] font-medium text-emerald-200 uppercase tracking-wider">USDT</p>
                </div>
                <p className="text-lg font-bold text-white">{new Intl.NumberFormat('en-US').format(stats.totalUSDT)}</p>
              </div>
            )}

            {/* USD */}
            {stats.totalUSD > 0 && (
              <div className="bg-blue-900 border border-blue-700 rounded-lg p-3 shadow-lg">
                <div className="flex items-center space-x-1.5 mb-1.5">
                  <DollarSign className="w-3.5 h-3.5 text-blue-300" />
                  <p className="text-[10px] font-medium text-blue-200 uppercase tracking-wider">USD</p>
                </div>
                <p className="text-lg font-bold text-white">{new Intl.NumberFormat('en-US').format(stats.totalUSD)}</p>
              </div>
            )}

            {/* VND */}
            {stats.totalVND > 0 && (
              <div className="bg-amber-900 border border-amber-700 rounded-lg p-3 shadow-lg">
                <div className="flex items-center space-x-1.5 mb-1.5">
                  <DollarSign className="w-3.5 h-3.5 text-amber-300" />
                  <p className="text-[10px] font-medium text-amber-200 uppercase tracking-wider">VND</p>
                </div>
                <p className="text-lg font-bold text-white">{new Intl.NumberFormat('vi-VN').format(stats.totalVND)}</p>
              </div>
            )}
          </div>
        )}

        {error && <ErrorAlert message={error} onClose={() => setError('')} />}

        {/* Upload Section - Always visible */}
        <div className="bg-white border border-gray-200 rounded-lg shadow-sm p-4 mb-4">
          <div className="flex items-center space-x-1.5 mb-3">
            <Upload className="w-4 h-4 text-blue-600" />
            <h2 className="text-sm font-semibold text-gray-900">
              {invoices.length === 0 ? 'Tải CSV' : 'Tải thêm file'}
            </h2>
          </div>

          <FileUpload
            onFileSelect={handleFileSelect}
            disabled={processing}
            key={uploadCount} // Reset FileUpload after each successful upload
          />

          {processing && (
            <div className="mt-4 flex flex-col items-center justify-center py-6">
              <LoadingSpinner size="md" />
              <p className="mt-3 text-sm text-gray-600">Đang xử lý...</p>
            </div>
          )}

          {/* Instructions */}
          {invoices.length === 0 && (
            <div className="mt-4 bg-amber-50 border border-amber-300 rounded-lg p-4">
              <div className="flex items-start space-x-2.5">
                <Info className="w-5 h-5 text-amber-600 mt-0.5 shrink-0" />
                <div className="flex-1">
                  <h3 className="text-sm font-bold text-amber-900 mb-2.5">Lưu Ý Quan Trọng:</h3>
                  <ul className="text-xs text-amber-900 space-y-2">
                    <li className="flex items-start">
                      <AlertCircle className="w-3.5 h-3.5 text-green-600 mt-0.5 mr-2 shrink-0" />
                      <span className="text-green-700"><strong className="font-semibold">File nghiệm thụ:</strong> Tool sẽ lấy thông tin từ các trường dữ liệu trong file nghiệm thu để sinh phiếu, nên phải đảm bảo file nghiệm thu phải chính xác</span>
                    </li>
                    <li className="flex items-start">
                      <Check className="w-3.5 h-3.5 text-green-600 mt-0.5 mr-2 shrink-0" />
                      <span className="text-green-700"><strong className="font-semibold">Textlink và Guest Post:</strong> Tool sẽ lấy chính xác số lượng từ file CSV</span>
                    </li>
                    <li className="flex items-start">
                      <X className="w-3.5 h-3.5 text-red-600 mt-0.5 mr-2 shrink-0" />
                      <span className="text-red-700"><strong className="font-semibold">Content và Backlink:</strong> Anh em cần <strong className="underline">thay đổi số lượng + tên gói, Số lượng bài viết</strong> vì tool không lấy được dữ liệu trong file nghiệm thu để điền chính xác</span>
                    </li>
                    <li className="flex items-start">
                      <X className="w-3.5 h-3.5 text-red-600 mt-0.5 mr-2 shrink-0" />
                      <span className="text-red-700"><strong className="font-semibold">Mục đích:</strong> Nếu chưa đúng thì anh em sửa lại nhé</span>
                    </li>

                    <li className="flex items-start">
                      <Tag className="w-3.5 h-3.5 text-amber-600 mt-0.5 mr-2 shrink-0" />
                      <span><strong className="font-semibold">Brandcode:</strong> Các mã brand đã được lưu trong tab "Brandcode", Trường hợp thiếu thì anh em có thể thêm mã bên khu đó nhé!</span>
                    </li>
                    <li className="flex items-start">
                      <Info className="w-3.5 h-3.5 text-amber-600 mt-0.5 mr-2 shrink-0" />
                      <span>Click vào từng phiếu để xem chi tiết, chỉnh sửa inline và copy nội dung</span>
                    </li>
                  </ul>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Invoices List */}
        {invoices.length > 0 && (
          <div className="space-y-3">
            <div className="flex items-center justify-between mb-2">
              <div className="flex items-center space-x-1.5">
                <CheckCircle className="w-4 h-4 text-green-600" />
                <h2 className="text-sm font-semibold text-gray-900">
                  Kết quả ({invoices.length})
                </h2>
              </div>
            </div>

            {invoices.map((item) => (
              <InvoiceCard
                key={item.id}
                invoice={item.invoice}
                fileName={item.fileName}
                onRemove={() => handleRemoveInvoice(item.id)}
                onUpdate={(updated) => handleUpdateInvoice(item.id, updated)}
              />
            ))}
          </div>
        )}

        {/* Empty State */}
        {invoices.length === 0 && !processing && (
          <div className="text-center py-16">
            <div className="inline-flex items-center justify-center w-20 h-20 bg-blue-100 rounded-full mb-4">
              <Upload className="w-10 h-10 text-blue-600" />
            </div>
            <p className="text-gray-600 text-lg font-medium mb-1">Chưa có phiếu nào</p>
            <p className="text-gray-500 text-sm">Upload file CSV để bắt đầu tạo phiếu thanh toán</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default SimplePage;

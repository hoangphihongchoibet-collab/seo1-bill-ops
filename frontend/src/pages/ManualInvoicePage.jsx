import { useState, useEffect } from 'react';
import { Trash2, FileCheck, Clipboard, FileText, TrendingUp, DollarSign, Tag, Info, Zap, Calculator, AlertCircle, Banknote, Link2, ChevronDown } from 'lucide-react';
import toast from 'react-hot-toast';
import invoiceService from '../services/invoiceService';
import InvoiceCard from '../components/InvoiceCard';

const STORAGE_KEY = 'bill_webapp_manual_invoices';

const COLUMNS = [
  { key: 'stt', label: 'STT', type: 'number', width: 60 },
  { key: 'ngay_len_phieu', label: 'Ngày lên phiếu', type: 'date', width: 120 },
  { key: 'nguoi_de_xuat', label: 'Người đề xuất', type: 'text', width: 120 },
  { key: 'sub_nhom', label: 'Sub nhóm', type: 'text', width: 100 },
  { key: 'ten_group_lam_viec_tele', label: 'Tên Group làm việc tele', type: 'text', width: 180 },
  { key: 'telegram_os', label: 'Telegram OS', type: 'text', width: 120 },
  { key: 'site_dich_vu', label: 'Site dịch vụ', type: 'text', width: 150 },
  { key: 'loai_dich_vu', label: 'Loại dịch vụ', type: 'text', width: 150 },
  { key: 'thuong_hieu', label: 'Thương hiệu', type: 'text', width: 120 },
  { key: 'phan_loai_brand', label: 'Phân loại Brand', type: 'text', width: 120 },
  { key: 'domain', label: 'DOMAIN', type: 'text', width: 150 },
  { key: 'anchor', label: 'ANCHOR', type: 'text', width: 120 },
  { key: 'goi_dich_vu', label: 'Gói dịch vụ', type: 'text', width: 120 },
  { key: 'vi_tri', label: 'Vị trí', type: 'text', width: 100 },
  { key: 'muc_dich', label: 'Text mới/Gia hạn', type: 'text', width: 130 },
  { key: 'ngay_len_text', label: 'Ngày lên text', type: 'date', width: 120 },
  { key: 'ngay_het_han', label: 'Ngày hết hạn', type: 'date', width: 120 },
  { key: 'nguyen_gia', label: 'Giá gốc', type: 'number', width: 120 },
  { key: 'chiet_khau', label: 'Giảm', type: 'number', width: 100 },
  { key: 'thanh_tien', label: 'Thanh Toán', type: 'number', width: 120, calculated: true },
  { key: 'don_vi_tien_te', label: 'Đơn vị tiền tệ', type: 'text', width: 100 },
  { key: 'ty_gia', label: 'Tỷ giá', type: 'number', width: 100 },
  { key: 'thanh_tien_vnd', label: 'Thành tiền (VND)', type: 'number', width: 130 },
  { key: 'link_bao_gia', label: 'Link File báo giá', type: 'text', width: 150 },
  { key: 'link_hoan_thanh', label: 'Link File hoàn thành', type: 'text', width: 150 },
  { key: 'note', label: 'Note', type: 'text', width: 150 },
  { key: 'thong_tin_thanh_toan', label: 'THÔNG TIN THANH TOÁN', type: 'text', width: 180 }
];

const ManualInvoicePage = () => {
  const [rows, setRows] = useState([createEmptyRow(1)]);
  const [loading, setLoading] = useState(false);
  const [createdInvoices, setCreatedInvoices] = useState([]);
  const [isInstructionsExpanded, setIsInstructionsExpanded] = useState(false);

  // Load invoices from localStorage on mount
  useEffect(() => {
    const saved = localStorage.getItem(STORAGE_KEY);
    if (saved) {
      try {
        const parsed = JSON.parse(saved);
        setCreatedInvoices(parsed);
      } catch (err) {
        console.error('Error loading saved invoices:', err);
      }
    }
  }, []);

  // Save invoices to localStorage whenever they change
  useEffect(() => {
    if (createdInvoices.length > 0) {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(createdInvoices));
    }
  }, [createdInvoices]);

  function createEmptyRow(stt) {
    const row = { stt };
    COLUMNS.forEach(col => {
      if (col.key !== 'stt') {
        row[col.key] = col.type === 'number' ? 0 : '';
      }
    });
    return row;
  }

  // Convert date from dd/MM/yyyy to yyyy-MM-dd
  // Parse many date formats from Google Sheets / Excel paste into yyyy-MM-dd.
  // Handles dd/MM/yyyy (VN default), yyyy-MM-dd, dd-MM-yyyy, dd.MM.yyyy, 2-digit
  // year, no-leading-zero, ISO with time, US m/d/y (when d > 12 disambiguates),
  // and English text formats like "30 Dec 2025" / "Dec 30, 2025".
  // Returns '' if no format matches.
  const convertDateFormat = (input) => {
    if (input == null) return '';
    const raw = String(input).trim();
    if (!raw) return '';

    // Strip time portion ("2025-12-30T00:00:00" or "2025-12-30 00:00:00")
    const s = raw.split(/[T ]/)[0];

    // 1. yyyy-MM-dd / yyyy/MM/dd / yyyy.MM.dd
    let m = s.match(/^(\d{4})[/\-.](\d{1,2})[/\-.](\d{1,2})$/);
    if (m) {
      const [, y, mo, d] = m;
      const day = parseInt(d, 10);
      const month = parseInt(mo, 10);
      if (month >= 1 && month <= 12 && day >= 1 && day <= 31) {
        return `${y}-${String(month).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
      }
    }

    // 2. d/m/y or d-m-y or d.m.y (with 2- or 4-digit year)
    m = s.match(/^(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{2,4})$/);
    if (m) {
      let [, a, b, y] = m;
      if (y.length === 2) y = (parseInt(y, 10) >= 70 ? '19' : '20') + y;
      const ai = parseInt(a, 10);
      const bi = parseInt(b, 10);
      let day, month;
      if (ai > 12 && bi <= 12) { day = ai; month = bi; }       // clearly d/m
      else if (bi > 12 && ai <= 12) { day = bi; month = ai; }  // clearly m/d (US)
      else if (ai <= 12 && bi <= 12) { day = ai; month = bi; } // ambiguous → VN default
      else return '';
      if (day < 1 || day > 31 || month < 1 || month > 12) return '';
      return `${y}-${String(month).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
    }

    // 3. Text formats: "Dec 30, 2025", "30 Dec 2025", etc.
    const parsed = new Date(s);
    if (!isNaN(parsed.getTime())) {
      const y = parsed.getFullYear();
      const mo = String(parsed.getMonth() + 1).padStart(2, '0');
      const d = String(parsed.getDate()).padStart(2, '0');
      return `${y}-${mo}-${d}`;
    }

    return '';
  };

  // Parse clipboard data (tab-separated from Excel/Google Sheets)
  const parseClipboardData = (text) => {
    const lines = text.trim().split('\n');
    const parsedRows = [];

    lines.forEach((line, index) => {
      const values = line.split('\t'); // Tab-separated values from Excel/Sheets

      if (values.length > 0) {
        const row = createEmptyRow(index + 1);

        // Map values to columns
        COLUMNS.forEach((col, colIndex) => {
          if (values[colIndex] !== undefined) {
            let value = values[colIndex].trim();

            // Handle number fields
            if (col.type === 'number') {
              // Handle discount field (chiet_khau) - support multiple formats
              if (col.key === 'chiet_khau') {
                // Get nguyen_gia (already parsed or being parsed)
                const nguyen_gia = row.nguyen_gia || parseFloat(values[COLUMNS.findIndex(c => c.key === 'nguyen_gia')]) || 0;

                // Parse discount: supports "10%", 0.1 (as 10%), or 100 (absolute)
                if (value.includes('%')) {
                  // Case 1: String with % (e.g., "10%")
                  const pct = parseFloat(value.replace('%', '').replace(/,/g, ''));
                  row[col.key] = (pct / 100) * nguyen_gia;
                } else {
                  const numValue = parseFloat(value.replace(/,/g, '').replace(/"/g, '')) || 0;
                  // Case 2: Decimal 0-1 (e.g., 0.1 = 10%)
                  if (numValue > 0 && numValue < 1) {
                    row[col.key] = numValue * nguyen_gia;
                  } else {
                    // Case 3: Absolute value
                    row[col.key] = numValue;
                  }
                }
              } else {
                // Other number fields - standard parsing
                value = value.replace(/,/g, '').replace(/"/g, '');
                row[col.key] = parseFloat(value) || 0;
              }
            } else if (col.type === 'date') {
              // Convert date format from dd/MM/yyyy to yyyy-MM-dd
              row[col.key] = convertDateFormat(value);
            } else {
              row[col.key] = value;
            }
          }
        });

        // Auto-calculate thanh_tien
        row.thanh_tien = (parseFloat(row.nguyen_gia) || 0) - (parseFloat(row.chiet_khau) || 0);

        parsedRows.push(row);
      }
    });

    return parsedRows;
  };

  // Handle paste from clipboard
  const handlePasteFromClipboard = async () => {
    try {
      const text = await navigator.clipboard.readText();

      if (!text) {
        toast.error('Clipboard trống! Hãy copy dữ liệu từ Excel/Google Sheets trước.');
        return;
      }

      const parsedRows = parseClipboardData(text);

      if (parsedRows.length === 0) {
        toast.error('Không thể parse dữ liệu từ clipboard. Đảm bảo bạn đã copy từ Excel/Google Sheets.');
        return;
      }

      setRows(parsedRows);
      toast.success(`Đã paste thành công ${parsedRows.length} dòng từ clipboard!`);
    } catch (err) {
      toast.error('Lỗi khi đọc clipboard: ' + err.message);
    }
  };

  const removeRow = (index) => {
    if (rows.length === 1) {
      alert('Phải có ít nhất 1 dòng!');
      return;
    }
    const newRows = rows.filter((_, i) => i !== index);
    // Re-calculate STT
    newRows.forEach((row, i) => {
      row.stt = i + 1;
    });
    setRows(newRows);
  };

  const handleCellChange = (rowIndex, columnKey, value) => {
    const newRows = [...rows];
    newRows[rowIndex][columnKey] = value;

    // Auto-calculate "Thanh Toán" = Giá gốc - Giảm
    if (columnKey === 'nguyen_gia' || columnKey === 'chiet_khau') {
      const nguyen_gia = parseFloat(newRows[rowIndex].nguyen_gia) || 0;
      const chiet_khau = parseFloat(newRows[rowIndex].chiet_khau) || 0;
      newRows[rowIndex].thanh_tien = nguyen_gia - chiet_khau;
    }

    setRows(newRows);
  };

  const handleCreateInvoice = async () => {
    setLoading(true);

    try {
      // Validate data
      if (!rows || rows.length === 0) {
        toast.error('Không có dữ liệu để tạo phiếu');
        setLoading(false);
        return;
      }

      // Check required fields
      const firstRow = rows[0];
      if (!firstRow.nguoi_de_xuat || !firstRow.loai_dich_vu || !firstRow.thuong_hieu || !firstRow.phan_loai_brand || !firstRow.domain) {
        toast.error('Vui lòng điền đầy đủ các trường bắt buộc: Người đề xuất, Loại dịch vụ, Thương hiệu, Phân loại Brand, Domain');
        setLoading(false);
        return;
      }

      // Group rows by Telegram OS (prioritize) or Tên Group làm việc tele
      const groupedRows = {};
      rows.forEach(row => {
        // Use Telegram OS first, fallback to Tên Group làm việc tele
        const groupKey = row.telegram_os || row.ten_group_lam_viec_tele || 'Default Group';

        if (!groupedRows[groupKey]) {
          groupedRows[groupKey] = [];
        }
        groupedRows[groupKey].push(row);
      });

      const groupKeys = Object.keys(groupedRows);
      console.log(`Detected ${groupKeys.length} groups:`, groupKeys);

      // Create invoices for each group
      const newInvoices = [];
      let successCount = 0;
      let failCount = 0;

      for (const [index, groupKey] of groupKeys.entries()) {
        try {
          const groupRows = groupedRows[groupKey];

          // Prepare items data for API
          const items = groupRows.map(row => ({
            nguoi_de_xuat: row.nguoi_de_xuat || '',
            loai_dich_vu: row.loai_dich_vu || '',
            thuong_hieu: row.thuong_hieu || '',
            phan_loai_brand: row.phan_loai_brand || '',
            domain: row.domain || '',
            site_dich_vu: row.site_dich_vu || '',
            muc_dich: row.muc_dich || '',
            ngay_len_text: row.ngay_len_text || null,
            ngay_het_han: row.ngay_het_han || null,
            nguyen_gia: parseFloat(row.nguyen_gia) || 0,
            chiet_khau: parseFloat(row.chiet_khau) || 0,
            thanh_tien: parseFloat(row.thanh_tien) || 0,
            don_vi_tien_te: row.don_vi_tien_te || 'VND',
            ty_gia: parseFloat(row.ty_gia) || 0,
            thanh_tien_vnd: parseFloat(row.thanh_tien_vnd) || 0,
            link_bao_gia: row.link_bao_gia || '',
            link_hoan_thanh: row.link_hoan_thanh || '',
            thong_tin_thanh_toan: row.thong_tin_thanh_toan || ''
          }));

          // Metadata
          const metadata = {
            link_nghiem_thu: '',
            nghiem_thu_type: 'Nghiệm thu trước',
            payment_wallet_type: 'USDT - BEP20',
            payment_address: groupRows[0].thong_tin_thanh_toan || 'Chưa cung cấp',
            link_bao_gia: groupRows[0].link_bao_gia || ''
          };

          // Call API
          const response = await invoiceService.createManualInvoice(items, metadata);

          console.log(`Invoice ${index + 1}/${groupKeys.length} created for group: ${groupKey}`);

          // Add to list
          const newInvoiceEntry = {
            id: response.invoice.id,
            timestamp: Date.now(),
            fileName: `${groupKey} (${groupRows.length} items)`,
            invoice: response.invoice
          };

          newInvoices.push(newInvoiceEntry);
          successCount++;

        } catch (err) {
          console.error(`Error creating invoice for group ${groupKey}:`, err);
          failCount++;
        }
      }

      // Update state with all new invoices
      if (newInvoices.length > 0) {
        setCreatedInvoices([...newInvoices, ...createdInvoices]);
      }

      // Show result message
      if (successCount === groupKeys.length) {
        toast.success(`Đã tạo thành công ${successCount} phiếu từ ${groupKeys.length} nhóm!`);
      } else if (successCount > 0) {
        toast.success(`Đã tạo thành công ${successCount}/${groupKeys.length} phiếu. ${failCount} phiếu thất bại.`);
      } else {
        toast.error('Không thể tạo phiếu nào. Vui lòng kiểm tra lại dữ liệu.');
      }

      // Scroll to preview
      setTimeout(() => {
        document.getElementById('invoice-preview')?.scrollIntoView({ behavior: 'smooth' });
      }, 100);
    } catch (err) {
      console.error('Error creating invoice:', err);
      toast.error(err.response?.data?.error || err.message || 'Có lỗi xảy ra khi tạo phiếu');
    } finally {
      setLoading(false);
    }
  };

  // Calculate statistics
  const calculateStats = () => {
    const totalInvoices = createdInvoices.length;
    let totalUSDT = 0;
    let totalUSD = 0;
    let totalVND = 0;
    let totalItems = 0;
    let totalWebsites = 0;

    createdInvoices.forEach(inv => {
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
          <h1 className="text-2xl font-bold text-gray-900 mb-1">Khu Tạo Phiếu Mới</h1>
          <p className="text-sm text-gray-500">Copy/Paste dữ liệu từ Excel hoặc Sheet để tạo phiếu thanh toán</p>
        </div>

        {/* Statistics Cards - Crypto Dashboard Style */}
        {createdInvoices.length > 0 && (
          <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-2 mb-6">
            {/* Total Invoices */}
            <div className="bg-slate-900 border border-slate-700 rounded-lg p-3 shadow-sm">
              <div className="flex items-center space-x-1.5 mb-1.5">
                <FileText className="w-3.5 h-3.5 text-blue-400" />
                <p className="text-[10px] font-medium text-slate-400 uppercase tracking-wider">Phiếu</p>
              </div>
              <p className="text-xl font-bold text-white">{stats.totalInvoices}</p>
            </div>

            {/* Total Brands */}
            <div className="bg-slate-900 border border-slate-700 rounded-lg p-3 shadow-sm">
              <div className="flex items-center space-x-1.5 mb-1.5">
                <Tag className="w-3.5 h-3.5 text-purple-400" />
                <p className="text-[10px] font-medium text-slate-400 uppercase tracking-wider">Thương hiệu</p>
              </div>
              <p className="text-xl font-bold text-white">{stats.totalItems}</p>
            </div>

            {/* Total Websites */}
            <div className="bg-slate-900 border border-slate-700 rounded-lg p-3 shadow-sm">
              <div className="flex items-center space-x-1.5 mb-1.5">
                <TrendingUp className="w-3.5 h-3.5 text-green-400" />
                <p className="text-[10px] font-medium text-slate-400 uppercase tracking-wider">Website</p>
              </div>
              <p className="text-xl font-bold text-white">{stats.totalWebsites}</p>
            </div>

            {/* USDT */}
            {stats.totalUSDT > 0 && (
              <div className="bg-emerald-900 border border-emerald-700 rounded-lg p-3 shadow-sm">
                <div className="flex items-center space-x-1.5 mb-1.5">
                  <DollarSign className="w-3.5 h-3.5 text-emerald-300" />
                  <p className="text-[10px] font-medium text-emerald-200 uppercase tracking-wider">USDT</p>
                </div>
                <p className="text-lg font-bold text-white">{new Intl.NumberFormat('en-US').format(stats.totalUSDT)}</p>
              </div>
            )}

            {/* USD */}
            {stats.totalUSD > 0 && (
              <div className="bg-blue-900 border border-blue-700 rounded-lg p-3 shadow-sm">
                <div className="flex items-center space-x-1.5 mb-1.5">
                  <DollarSign className="w-3.5 h-3.5 text-blue-300" />
                  <p className="text-[10px] font-medium text-blue-200 uppercase tracking-wider">USD</p>
                </div>
                <p className="text-lg font-bold text-white">{new Intl.NumberFormat('en-US').format(stats.totalUSD)}</p>
              </div>
            )}

            {/* VND */}
            {stats.totalVND > 0 && (
              <div className="bg-amber-900 border border-amber-700 rounded-lg p-3 shadow-sm">
                <div className="flex items-center space-x-1.5 mb-1.5">
                  <DollarSign className="w-3.5 h-3.5 text-amber-300" />
                  <p className="text-[10px] font-medium text-amber-200 uppercase tracking-wider">VND</p>
                </div>
                <p className="text-lg font-bold text-white">{new Intl.NumberFormat('vi-VN').format(stats.totalVND)}</p>
              </div>
            )}
          </div>
        )}

        {/* Action Buttons and Messages */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4 mb-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <button
                onClick={handlePasteFromClipboard}
                className="flex items-center space-x-1.5 px-4 py-2 bg-purple-600 text-white text-sm font-medium rounded-md hover:bg-purple-700 transition-colors"
              >
                <Clipboard className="w-4 h-4" />
                <span>Paste từ Excel</span>
              </button>
              <button
                onClick={handleCreateInvoice}
                disabled={loading || rows.length === 0}
                className="flex items-center space-x-1.5 px-4 py-2 bg-green-600 text-white text-sm font-medium rounded-md hover:bg-green-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <FileCheck className="w-4 h-4" />
                <span>{loading ? 'Đang tạo...' : 'Tạo Phiếu'}</span>
              </button>
            </div>
          </div>
        </div>

        {/* Spreadsheet Table */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full border-collapse">
              <thead>
                <tr className="bg-slate-800">
                  <th className="sticky left-0 z-20 bg-slate-800 border border-slate-600 px-2 py-2 text-xs font-semibold text-white text-center w-16">
                    Xóa
                  </th>
                  {COLUMNS.map((col) => (
                    <th
                      key={col.key}
                      style={{ minWidth: col.width }}
                      className="border border-slate-600 px-2 py-2 text-xs font-semibold text-white text-left"
                    >
                      {col.label}
                      {col.calculated && <span className="ml-1 text-yellow-300">(Auto)</span>}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {rows.map((row, rowIndex) => (
                  <tr key={rowIndex} className="hover:bg-gray-50">
                    {/* Delete Button */}
                    <td className="sticky left-0 z-10 bg-white border border-gray-300 px-2 py-1 text-center">
                      <button
                        onClick={() => removeRow(rowIndex)}
                        className="p-1 text-red-600 hover:bg-red-50 rounded transition-colors"
                        title="Xóa dòng"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </td>

                    {/* Data Cells */}
                    {COLUMNS.map((col) => (
                      <td
                        key={col.key}
                        className="border border-gray-300 px-1 py-1"
                        style={{ minWidth: col.width }}
                      >
                        <input
                          type={col.type}
                          value={row[col.key]}
                          onChange={(e) => handleCellChange(rowIndex, col.key, e.target.value)}
                          disabled={col.calculated}
                          className={`w-full px-2 py-1.5 text-xs border-0 focus:outline-none focus:ring-1 focus:ring-blue-500 rounded ${
                            col.calculated ? 'bg-yellow-50 text-gray-700 font-medium' : 'bg-white'
                          }`}
                          placeholder={col.calculated ? 'Auto' : ''}
                        />
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Instructions - Simple & Clean */}
        <div className="mt-4 bg-white border border-gray-200 rounded-lg shadow-sm overflow-hidden">
          <button
            onClick={() => setIsInstructionsExpanded(!isInstructionsExpanded)}
            className="w-full flex items-center justify-between p-4 hover:bg-gray-50 transition-colors"
          >
            <div className="flex items-center space-x-2.5">
              <Info className="w-4 h-4 text-blue-600" />
              <h3 className="text-sm font-semibold text-gray-900">Hướng Dẫn Nhanh</h3>
            </div>
            <ChevronDown className={`w-4 h-4 text-gray-500 transition-transform duration-200 ${isInstructionsExpanded ? 'rotate-180' : ''}`} />
          </button>

          {isInstructionsExpanded && (
            <div className="px-4 pb-4 pt-2 space-y-2.5 border-t border-gray-100">
            {/* Quick Method */}
            <div className="flex items-start space-x-2.5">
              <Zap className="w-3.5 h-3.5 text-amber-500 mt-0.5 shrink-0" />
              <div className="flex-1">
                <p className="text-xs font-semibold text-gray-900">Paste từ Excel/Sheets (Khuyên dùng)</p>
                <p className="text-xs text-gray-600 mt-0.5">Copy dữ liệu → Nhấn "Paste từ Excel" → Tự động điền</p>
              </div>
            </div>

            {/* Auto Multi-Invoice */}
            <div className="flex items-start space-x-2.5">
              <AlertCircle className="w-3.5 h-3.5 text-green-500 mt-0.5 shrink-0" />
              <div className="flex-1">
                <p className="text-xs font-semibold text-gray-900">Tự động tạo nhiều phiếu</p>
                <p className="text-xs text-gray-600 mt-0.5">Phát hiện Telegram OS/Tên Group khác nhau</p>
              </div>
            </div>

            {/* Auto Calculate */}
            <div className="flex items-start space-x-2.5">
              <Calculator className="w-3.5 h-3.5 text-indigo-500 mt-0.5 shrink-0" />
              <div className="flex-1">
                <p className="text-xs font-semibold text-gray-900">Tính toán chính xác</p>
                <p className="text-xs text-gray-600 mt-0.5">Tổng bill được tính tự động theo từng nhóm</p>
              </div>
            </div>

            {/* Exchange Rate */}
            <div className="flex items-start space-x-2.5">
              <Banknote className="w-3.5 h-3.5 text-emerald-500 mt-0.5 shrink-0" />
              <div className="flex-1">
                <p className="text-xs font-semibold text-gray-900">Tỷ giá USDT realtime</p>
                <p className="text-xs text-gray-600 mt-0.5">API Binance P2P - Cập nhật liên tục</p>
              </div>
            </div>

            {/* Link Nghiem Thu */}
            <div className="flex items-start space-x-2.5">
              <Link2 className="w-3.5 h-3.5 text-red-500 mt-0.5 shrink-0" />
              <div className="flex-1">
                <p className="text-xs font-semibold text-gray-900">Nhập link nghiệm thu</p>
                <p className="text-xs text-gray-600 mt-0.5">Mở phiếu → Nhập link → Mới copy được</p>
              </div>
            </div>
            </div>
          )}
        </div>

        {/* Invoice Preview */}
        {createdInvoices.length > 0 && (
          <div id="invoice-preview" className="mt-6 space-y-4">
            <h3 className="text-lg font-bold text-gray-900 mb-3">
              Các phiếu đã tạo ({createdInvoices.length}):
            </h3>
            {createdInvoices.map((entry) => (
              <InvoiceCard
                key={entry.id}
                invoice={entry.invoice}
                fileName={entry.fileName}
                onRemove={() => {
                  const updated = createdInvoices.filter(i => i.id !== entry.id);
                  setCreatedInvoices(updated);
                  if (updated.length === 0) {
                    localStorage.removeItem(STORAGE_KEY);
                  }
                }}
                onUpdate={(updatedInvoice) => {
                  const updated = createdInvoices.map(i =>
                    i.id === entry.id ? { ...i, invoice: updatedInvoice } : i
                  );
                  setCreatedInvoices(updated);
                }}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default ManualInvoicePage;

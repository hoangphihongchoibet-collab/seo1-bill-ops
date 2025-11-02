import { useState } from 'react';
import PropTypes from 'prop-types';
import { FileText, Copy, Edit3, ChevronDown, X, Save, Check, Tag } from 'lucide-react';
import { copyToClipboard } from '../utils/helpers';

const InvoiceCard = ({ invoice, fileName, onRemove, onUpdate }) => {
  const [isExpanded, setIsExpanded] = useState(false);
  const [isEditing, setIsEditing] = useState(false);
  const [editedText, setEditedText] = useState(invoice.invoice_text || '');
  const [copySuccess, setCopySuccess] = useState(false);
  const [linkNghiemThu, setLinkNghiemThu] = useState('');

  const handleCopy = async () => {
    const success = await copyToClipboard(editedText);
    if (success) {
      setCopySuccess(true);
      setTimeout(() => setCopySuccess(false), 2000);
    }
  };

  const handleSaveEdit = () => {
    onUpdate({ ...invoice, invoice_text: editedText });
    setIsEditing(false);
  };

  const handleCancelEdit = () => {
    setEditedText(invoice.invoice_text || '');
    setIsEditing(false);
  };

  const handleLinkNghiemThuChange = (newLink) => {
    setLinkNghiemThu(newLink);

    // Auto-update invoice text with new link
    let updatedText = editedText;
    const linkPattern = /Link nghiệm thu \([^)]+\): .+$/m;

    if (linkPattern.test(updatedText)) {
      updatedText = updatedText.replace(linkPattern, (match) => {
        const typeMatch = match.match(/\(([^)]+)\)/);
        const type = typeMatch ? typeMatch[1] : 'Nghiệm thu trước';
        return `Link nghiệm thu (${type}): ${newLink || '(chưa có)'}`;
      });
    }

    setEditedText(updatedText);
    onUpdate({ ...invoice, invoice_text: updatedText });
  };

  // Extract summary info from invoice
  const getSummaryInfo = () => {
    const text = invoice.invoice_text || '';
    const lines = text.split('\n');

    // Find total line
    const totalLine = lines.find(line => line.includes('Tổng phiếu thanh toán:'));
    let total = 'N/A';
    let currency = '';

    if (totalLine) {
      total = totalLine.replace('Tổng phiếu thanh toán:', '').trim();
      // Extract currency
      if (totalLine.includes('USDT')) currency = 'USDT';
      else if (totalLine.includes('USD')) currency = 'USD';
      else if (totalLine.includes('VND') || totalLine.includes('VNĐ')) currency = 'VND';
    }

    // Get brand details
    const brandDetails = [];
    let websiteCount = 0;

    if (invoice.groups && Array.isArray(invoice.groups)) {
      invoice.groups.forEach(group => {
        const classificationCode = group.classification_code || group.group_name;
        const itemCount = group.items?.length || 0;
        brandDetails.push({ name: classificationCode, count: itemCount });
        websiteCount += itemCount;
      });
    }

    return { total, currency, brandDetails, websiteCount };
  };

  const { total, currency, brandDetails, websiteCount } = getSummaryInfo();

  // Get currency color for light theme
  const getCurrencyColor = () => {
    switch(currency) {
      case 'USDT': return 'text-teal-600';
      case 'USD': return 'text-blue-600';
      case 'VND': return 'text-amber-600';
      default: return 'text-gray-600';
    }
  };

  return (
    <div className="bg-white rounded-lg border border-gray-200 hover:border-gray-300 transition-all duration-200 overflow-hidden shadow-sm">
      {/* Header - Compact & Clean */}
      <div className="p-3 flex items-center justify-between border-b border-gray-200 bg-gray-50">
        <div className="flex items-center space-x-3 flex-1 min-w-0">
          <div className="w-8 h-8 bg-blue-50 rounded flex items-center justify-center shrink-0">
            <FileText className="w-4 h-4 text-blue-600" />
          </div>
          <div className="flex-1 min-w-0">
            <h3 className="text-sm font-semibold text-gray-900 truncate">{fileName}</h3>
            <div className="flex items-center space-x-2 text-xs text-gray-600 mt-0.5">
              <span>{websiteCount} sites</span>
              <span>•</span>
              <span className={`font-medium ${getCurrencyColor()}`}>{total}</span>
            </div>
          </div>
        </div>

        {/* Action buttons */}
        <div className="flex items-center space-x-1 ml-3">
          {copySuccess && (
            <div className="flex items-center space-x-1 text-xs text-emerald-600 font-medium mr-2">
              <Check className="w-3 h-3" />
            </div>
          )}
          <button
            onClick={handleCopy}
            className="p-1.5 text-gray-500 hover:text-blue-600 hover:bg-blue-50 rounded transition-colors"
            title="Sao chép"
          >
            <Copy className="w-3.5 h-3.5" />
          </button>
          <button
            onClick={() => setIsEditing(!isEditing)}
            className={`p-1.5 rounded transition-colors ${
              isEditing
                ? 'text-emerald-600 bg-emerald-50'
                : 'text-gray-500 hover:text-emerald-600 hover:bg-emerald-50'
            }`}
            title="Chỉnh sửa"
          >
            <Edit3 className="w-3.5 h-3.5" />
          </button>
          <button
            onClick={() => setIsExpanded(!isExpanded)}
            className="p-1.5 text-gray-500 hover:text-blue-600 hover:bg-blue-50 rounded transition-colors"
            title={isExpanded ? "Thu gọn" : "Mở rộng"}
          >
            <ChevronDown className={`w-3.5 h-3.5 transition-transform ${isExpanded ? 'rotate-180' : ''}`} />
          </button>
          <button
            onClick={onRemove}
            className="p-1.5 text-gray-500 hover:text-red-600 hover:bg-red-50 rounded transition-colors"
            title="Xóa"
          >
            <X className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      {/* Brand chips - Always visible */}
      {brandDetails.length > 0 && (
        <div className="px-3 py-2 flex items-center flex-wrap gap-1.5 bg-slate-50 border-b border-gray-200">
          {brandDetails.map((brand, idx) => (
            <div
              key={idx}
              className="inline-flex items-center space-x-1 px-2 py-0.5 bg-white border border-gray-200 rounded text-xs shadow-sm"
            >
              <Tag className="w-3 h-3 text-purple-500" />
              <span className="font-semibold text-gray-900">{brand.name}</span>
              <span className="text-gray-400">·</span>
              <span className="text-gray-600">{brand.count}</span>
            </div>
          ))}
        </div>
      )}

      {/* Expanded content */}
      {isExpanded && (
        <div className="p-3 bg-gray-50 space-y-3">
          {/* Link Nghiệm Thu Input */}
          <div className="bg-white rounded border border-gray-200 p-3 shadow-sm">
            <label className="block text-xs font-semibold text-gray-700 mb-2">
              Link Nghiệm Thu
            </label>
            <input
              type="text"
              value={linkNghiemThu}
              onChange={(e) => handleLinkNghiemThuChange(e.target.value)}
              placeholder="Nhập link nghiệm thu..."
              className="w-full px-3 py-2 text-sm bg-white border border-gray-300 text-gray-900 placeholder-gray-400 rounded focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all"
            />
          </div>

          {/* Invoice Content */}
          {isEditing ? (
            <div className="space-y-2">
              <textarea
                value={editedText}
                onChange={(e) => setEditedText(e.target.value)}
                className="w-full h-96 p-3 font-mono text-xs bg-white border border-gray-300 text-gray-900 rounded focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none transition-all"
                placeholder="Chỉnh sửa nội dung phiếu..."
              />
              <div className="flex space-x-2">
                <button
                  onClick={handleSaveEdit}
                  className="px-3 py-1.5 text-sm bg-emerald-600 hover:bg-emerald-700 text-white rounded transition-colors font-semibold flex items-center space-x-1.5 shadow-sm"
                >
                  <Save className="w-3.5 h-3.5" />
                  <span>Lưu</span>
                </button>
                <button
                  onClick={handleCancelEdit}
                  className="px-3 py-1.5 text-sm bg-gray-200 hover:bg-gray-300 text-gray-700 rounded transition-colors font-semibold flex items-center space-x-1.5"
                >
                  <X className="w-3.5 h-3.5" />
                  <span>Hủy</span>
                </button>
              </div>
            </div>
          ) : (
            <div className="bg-white rounded border border-gray-200 p-3 shadow-sm">
              <pre className="whitespace-pre-wrap text-xs font-mono text-gray-800 leading-relaxed">
                {editedText}
              </pre>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

InvoiceCard.propTypes = {
  invoice: PropTypes.shape({
    id: PropTypes.number,
    invoice_text: PropTypes.string,
    groups: PropTypes.array,
  }).isRequired,
  fileName: PropTypes.string.isRequired,
  onRemove: PropTypes.func.isRequired,
  onUpdate: PropTypes.func.isRequired,
};

export default InvoiceCard;

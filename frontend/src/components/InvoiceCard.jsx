import { useState, useEffect } from 'react';
import PropTypes from 'prop-types';
import { FileText, Copy, Edit3, ChevronDown, X, Save, Check, Tag, CheckCircle, XCircle } from 'lucide-react';
import { copyToClipboard } from '../utils/helpers';

const InvoiceCard = ({ invoice, fileName, onRemove, onUpdate }) => {
  const [isExpanded, setIsExpanded] = useState(false);
  const [isEditing, setIsEditing] = useState(false);
  const [editedText, setEditedText] = useState(invoice.invoice_text || '');
  const [copySuccess, setCopySuccess] = useState(false);

  // Extract link from invoice text on mount
  const extractLinkFromText = (text) => {
    const linkPattern = /Link nghiệm thu \([^)]+\): (.+)$/m;
    const match = text.match(linkPattern);
    if (match && match[1] && match[1] !== '(chưa có)') {
      return match[1].trim();
    }
    return '';
  };

  const [linkNghiemThu, setLinkNghiemThu] = useState(extractLinkFromText(invoice.invoice_text || ''));

  // Update link when invoice changes
  useEffect(() => {
    const link = extractLinkFromText(invoice.invoice_text || '');
    setLinkNghiemThu(link);
    setEditedText(invoice.invoice_text || '');
  }, [invoice.invoice_text]);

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
    <div className="bg-white rounded-lg border border-gray-200 hover:border-blue-300 hover:shadow-sm transition-all overflow-hidden">
      {/* Header - Minimal & Modern */}
      <div className="p-3.5 flex items-center justify-between">
        <div className="flex items-center space-x-2.5 flex-1 min-w-0">
          <FileText className="w-4 h-4 text-blue-600 shrink-0" />
          <div className="flex-1 min-w-0">
            <h3 className="text-sm font-medium text-gray-900 truncate">{fileName}</h3>
            <div className="flex items-center gap-2 text-xs text-gray-500 mt-0.5">
              <span className="flex items-center gap-1">
                <Tag className="w-3 h-3" />
                {websiteCount}
              </span>
              <span>•</span>
              <span className={`font-semibold ${getCurrencyColor()}`}>{total}</span>
              <span>•</span>
              {linkNghiemThu ? (
                <span className="flex items-center gap-1 text-emerald-600">
                  <CheckCircle className="w-3 h-3" />
                  <span className="text-[10px] font-medium">Link OK</span>
                </span>
              ) : (
                <span className="flex items-center gap-1 text-red-600">
                  <XCircle className="w-3 h-3" />
                  <span className="text-[10px] font-medium">Chưa link</span>
                </span>
              )}
            </div>
          </div>
        </div>

        {/* Action buttons */}
        <div className="flex items-center gap-1 ml-2">
          {copySuccess && <Check className="w-3.5 h-3.5 text-emerald-500" />}
          <button
            onClick={handleCopy}
            className="p-1.5 text-gray-400 hover:text-blue-600 hover:bg-blue-50 rounded transition-colors"
            title="Copy"
          >
            <Copy className="w-3.5 h-3.5" />
          </button>
          <button
            onClick={() => setIsEditing(!isEditing)}
            className={`p-1.5 rounded transition-colors ${
              isEditing ? 'text-emerald-600 bg-emerald-50' : 'text-gray-400 hover:text-emerald-600 hover:bg-emerald-50'
            }`}
            title="Edit"
          >
            <Edit3 className="w-3.5 h-3.5" />
          </button>
          <button
            onClick={() => setIsExpanded(!isExpanded)}
            className="p-1.5 text-gray-400 hover:text-gray-600 hover:bg-gray-50 rounded transition-colors"
            title={isExpanded ? "Collapse" : "Expand"}
          >
            <ChevronDown className={`w-3.5 h-3.5 transition-transform ${isExpanded ? 'rotate-180' : ''}`} />
          </button>
          <button
            onClick={onRemove}
            className="p-1.5 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded transition-colors"
            title="Remove"
          >
            <X className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      {/* Brand chips - Compact */}
      {brandDetails.length > 0 && (
        <div className="px-3.5 pb-3 flex items-center flex-wrap gap-1.5">
          {brandDetails.map((brand, idx) => (
            <span
              key={idx}
              className="inline-flex items-center gap-1 px-2 py-0.5 bg-purple-50 text-purple-700 rounded-md text-[11px] font-medium"
            >
              {brand.name} × {brand.count}
            </span>
          ))}
        </div>
      )}

      {/* Expanded content */}
      {isExpanded && (
        <div className="border-t border-gray-100 bg-gray-50 p-3.5 space-y-3">
          {/* Link Input */}
          <div>
            <label className="block text-xs font-medium text-gray-700 mb-1.5">Link Nghiệm Thu</label>
            <input
              type="text"
              value={linkNghiemThu}
              onChange={(e) => handleLinkNghiemThuChange(e.target.value)}
              placeholder="Nhập link..."
              className="w-full px-3 py-2 text-sm border border-gray-200 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>

          {/* Invoice Content */}
          {isEditing ? (
            <div className="space-y-2">
              <textarea
                value={editedText}
                onChange={(e) => setEditedText(e.target.value)}
                className="w-full h-80 p-3 font-mono text-xs border border-gray-200 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
                placeholder="Edit content..."
              />
              <div className="flex gap-2">
                <button
                  onClick={handleSaveEdit}
                  className="px-3 py-1.5 text-xs bg-emerald-600 hover:bg-emerald-700 text-white rounded-md font-medium flex items-center gap-1.5"
                >
                  <Save className="w-3 h-3" />
                  Lưu
                </button>
                <button
                  onClick={handleCancelEdit}
                  className="px-3 py-1.5 text-xs bg-gray-200 hover:bg-gray-300 text-gray-700 rounded-md font-medium flex items-center gap-1.5"
                >
                  <X className="w-3 h-3" />
                  Hủy
                </button>
              </div>
            </div>
          ) : (
            <div className="bg-white border border-gray-200 rounded-md p-3">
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

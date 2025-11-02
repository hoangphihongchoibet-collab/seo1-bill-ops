import { useState, useEffect } from 'react';
import { Activity, AlertCircle, CheckCircle, Clock, FileText, Search } from 'lucide-react';
import LoadingSpinner from '../components/shared/LoadingSpinner';
import ErrorAlert from '../components/shared/ErrorAlert';

const ActivityLogsPage = () => {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [filter, setFilter] = useState('all'); // all, success, error
  const [searchTerm, setSearchTerm] = useState('');

  useEffect(() => {
    loadLogs();
  }, []);

  const loadLogs = async () => {
    try {
      setLoading(true);
      setError('');
      const response = await fetch('/api/activity-logs');
      if (!response.ok) {
        throw new Error('Failed to fetch logs');
      }
      const data = await response.json();
      setLogs(data.logs || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const getStatusIcon = (status) => {
    if (status === 'success') {
      return <CheckCircle className="w-4 h-4 text-green-500" />;
    } else if (status === 'error') {
      return <AlertCircle className="w-4 h-4 text-red-500" />;
    }
    return <Activity className="w-4 h-4 text-gray-500" />;
  };

  const getStatusBadge = (status) => {
    if (status === 'success') {
      return (
        <span className="px-2 py-0.5 text-[10px] font-medium bg-green-100 text-green-800 rounded">
          Thành công
        </span>
      );
    } else if (status === 'error') {
      return (
        <span className="px-2 py-0.5 text-[10px] font-medium bg-red-100 text-red-800 rounded">
          Lỗi
        </span>
      );
    }
    return (
      <span className="px-2 py-0.5 text-[10px] font-medium bg-gray-100 text-gray-800 rounded">
        {status}
      </span>
    );
  };

  const filteredLogs = logs.filter(log => {
    // Filter by status
    if (filter !== 'all' && log.status !== filter) {
      return false;
    }
    // Filter by search term
    if (searchTerm && !log.action.toLowerCase().includes(searchTerm.toLowerCase()) &&
        !log.filename?.toLowerCase().includes(searchTerm.toLowerCase())) {
      return false;
    }
    return true;
  });

  const stats = {
    total: logs.length,
    success: logs.filter(l => l.status === 'success').length,
    error: logs.filter(l => l.status === 'error').length,
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  return (
    <div className="py-6 px-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-gray-900 mb-1">Khu Theo Dõi Phiếu</h1>
          <p className="text-sm text-gray-500">Khu này đang phát triển</p>
        </div>

        {/* Statistics Cards - Crypto Style */}
        <div className="grid grid-cols-3 gap-2 mb-6">
          <div className="bg-slate-900 border border-slate-700 rounded-lg p-3 shadow-lg">
            <div className="flex items-center space-x-1.5 mb-1.5">
              <Activity className="w-3.5 h-3.5 text-blue-400" />
              <p className="text-[10px] font-medium text-slate-400 uppercase tracking-wider">Tổng</p>
            </div>
            <p className="text-xl font-bold text-white">{stats.total}</p>
          </div>
          <div className="bg-emerald-900 border border-emerald-700 rounded-lg p-3 shadow-lg">
            <div className="flex items-center space-x-1.5 mb-1.5">
              <CheckCircle className="w-3.5 h-3.5 text-emerald-300" />
              <p className="text-[10px] font-medium text-emerald-200 uppercase tracking-wider">Thành công</p>
            </div>
            <p className="text-xl font-bold text-white">{stats.success}</p>
          </div>
          <div className="bg-red-900 border border-red-700 rounded-lg p-3 shadow-lg">
            <div className="flex items-center space-x-1.5 mb-1.5">
              <AlertCircle className="w-3.5 h-3.5 text-red-300" />
              <p className="text-[10px] font-medium text-red-200 uppercase tracking-wider">Lỗi</p>
            </div>
            <p className="text-xl font-bold text-white">{stats.error}</p>
          </div>
        </div>

        {error && <ErrorAlert message={error} onClose={() => setError('')} />}

        {/* Filters */}
        <div className="bg-white rounded-lg shadow-[0_1px_2px_rgba(0,0,0,0.04)] p-4 mb-4 border border-gray-200">
          <div className="flex items-center justify-between space-x-4">
            {/* Search */}
            <div className="flex-1 relative">
              <Search className="w-4 h-4 text-gray-400 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                placeholder="Tìm kiếm hành động hoặc tên file..."
                className="w-full pl-9 pr-3 py-1.5 text-sm border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>

            {/* Filter buttons */}
            <div className="flex items-center space-x-1.5">
              <button
                onClick={() => setFilter('all')}
                className={`px-3 py-1.5 text-xs rounded-md font-medium transition-colors ${
                  filter === 'all'
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                Tất cả
              </button>
              <button
                onClick={() => setFilter('success')}
                className={`px-3 py-1.5 text-xs rounded-md font-medium transition-colors ${
                  filter === 'success'
                    ? 'bg-green-600 text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                Thành công
              </button>
              <button
                onClick={() => setFilter('error')}
                className={`px-3 py-1.5 text-xs rounded-md font-medium transition-colors ${
                  filter === 'error'
                    ? 'bg-red-600 text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                Lỗi
              </button>
            </div>
          </div>
        </div>

        {/* Logs Table */}
        <div className="bg-white rounded-lg shadow-[0_1px_3px_rgba(0,0,0,0.06)] overflow-hidden border border-gray-200">
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-slate-50 border-b border-gray-200">
                <tr>
                  <th className="px-4 py-2 text-left text-[10px] font-semibold text-gray-600 uppercase tracking-wider">
                    Trạng thái
                  </th>
                  <th className="px-4 py-2 text-left text-[10px] font-semibold text-gray-600 uppercase tracking-wider">
                    Hành động
                  </th>
                  <th className="px-4 py-2 text-left text-[10px] font-semibold text-gray-600 uppercase tracking-wider">
                    Tên file
                  </th>
                  <th className="px-4 py-2 text-left text-[10px] font-semibold text-gray-600 uppercase tracking-wider">
                    Chi tiết
                  </th>
                  <th className="px-4 py-2 text-left text-[10px] font-semibold text-gray-600 uppercase tracking-wider">
                    Thời gian
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {filteredLogs.map((log) => (
                  <tr key={log.id} className="hover:bg-slate-50">
                    <td className="px-4 py-2.5 whitespace-nowrap">
                      <div className="flex items-center space-x-1.5">
                        {getStatusIcon(log.status)}
                        {getStatusBadge(log.status)}
                      </div>
                    </td>
                    <td className="px-4 py-2.5">
                      <span className="text-xs font-medium text-gray-900">{log.action}</span>
                    </td>
                    <td className="px-4 py-2.5">
                      <div className="flex items-center space-x-1.5">
                        <FileText className="w-3 h-3 text-gray-400" />
                        <span className="text-xs text-gray-600">{log.filename || '-'}</span>
                      </div>
                    </td>
                    <td className="px-4 py-2.5">
                      <div className="text-xs text-gray-600 space-y-0.5">
                        {log.items_count && (
                          <div>Số mục: {log.items_count}</div>
                        )}
                        {log.total_amount && (
                          <div>Số tiền: {log.total_amount.toLocaleString()} {log.currency}</div>
                        )}
                        {log.error_message && (
                          <div className="text-red-600 truncate max-w-xs" title={log.error_message}>
                            {log.error_message}
                          </div>
                        )}
                      </div>
                    </td>
                    <td className="px-4 py-2.5 whitespace-nowrap">
                      <div className="flex items-center space-x-1.5 text-xs text-gray-500">
                        <Clock className="w-3 h-3" />
                        <span>{new Date(log.created_at).toLocaleString()}</span>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {filteredLogs.length === 0 && (
            <div className="text-center py-12">
              <div className="inline-flex items-center justify-center w-16 h-16 bg-gray-100 rounded-full mb-3">
                <Activity className="w-8 h-8 text-gray-400" />
              </div>
              <p className="text-sm font-medium text-gray-600 mb-1">Không tìm thấy nhật ký</p>
              <p className="text-xs text-gray-500">
                {searchTerm || filter !== 'all'
                  ? 'Thử điều chỉnh bộ lọc của bạn'
                  : 'Nhật ký hoạt động sẽ xuất hiện ở đây'}
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default ActivityLogsPage;

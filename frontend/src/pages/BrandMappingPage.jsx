import { useState, useEffect } from 'react';
import { Plus, Save, X, Edit3, Trash2, Power, Check, Info, Tag } from 'lucide-react';
import brandMappingService from '../services/brandMappingService';
import LoadingSpinner from '../components/shared/LoadingSpinner';
import ErrorAlert from '../components/shared/ErrorAlert';
import { getErrorMessage } from '../utils/helpers';

const BrandMappingPage = () => {
  const [mappings, setMappings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [editingId, setEditingId] = useState(null);
  const [editForm, setEditForm] = useState({ classificationCode: '', groupName: '' });
  const [isAdding, setIsAdding] = useState(false);
  const [newMapping, setNewMapping] = useState({ classificationCode: '', groupName: '' });
  const [successMessage, setSuccessMessage] = useState('');

  useEffect(() => {
    loadMappings();
  }, []);

  const loadMappings = async () => {
    try {
      setLoading(true);
      setError('');
      const data = await brandMappingService.getMappings();
      setMappings(data);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  const handleAdd = async () => {
    if (!newMapping.classificationCode || !newMapping.groupName) {
      setError('Vui lòng nhập đầy đủ thông tin');
      return;
    }

    try {
      setError('');
      await brandMappingService.createMapping(newMapping);
      setSuccessMessage('Thêm brand mapping thành công!');
      setTimeout(() => setSuccessMessage(''), 3000);
      setIsAdding(false);
      setNewMapping({ classificationCode: '', groupName: '' });
      loadMappings();
    } catch (err) {
      setError(getErrorMessage(err));
    }
  };

  const handleEdit = (mapping) => {
    setEditingId(mapping.id);
    setEditForm({
      classificationCode: mapping.classification_code,
      groupName: mapping.group_name,
    });
  };

  const handleSaveEdit = async (id) => {
    try {
      setError('');
      await brandMappingService.updateMapping(id, editForm);
      setSuccessMessage('Cập nhật thành công!');
      setTimeout(() => setSuccessMessage(''), 3000);
      setEditingId(null);
      loadMappings();
    } catch (err) {
      setError(getErrorMessage(err));
    }
  };

  const handleCancelEdit = () => {
    setEditingId(null);
    setEditForm({ classificationCode: '', groupName: '' });
  };

  const handleDelete = async (id, code) => {
    if (!window.confirm(`Bạn có chắc muốn xóa brand mapping "${code}"?`)) {
      return;
    }

    try {
      setError('');
      await brandMappingService.deleteMapping(id);
      setSuccessMessage('Xóa thành công!');
      setTimeout(() => setSuccessMessage(''), 3000);
      loadMappings();
    } catch (err) {
      setError(getErrorMessage(err));
    }
  };

  const handleToggleActive = async (id, currentStatus) => {
    try {
      setError('');
      await brandMappingService.updateMapping(id, {
        isActive: !currentStatus,
      });
      setSuccessMessage(`${!currentStatus ? 'Kích hoạt' : 'Vô hiệu hóa'} thành công!`);
      setTimeout(() => setSuccessMessage(''), 3000);
      loadMappings();
    } catch (err) {
      setError(getErrorMessage(err));
    }
  };

  // Determine display type (BC/AC code or name)
  const getDisplayValue = (groupName) => {
    if (groupName.startsWith('BC') || groupName.startsWith('AC')) {
      return { value: groupName, type: 'code', color: 'text-blue-600 font-mono' };
    }
    return { value: groupName, type: 'name', color: 'text-gray-700' };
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
          <h1 className="text-2xl font-bold text-gray-900 mb-1">Khu Quản Lý Brandcode</h1>
          <p className="text-sm text-gray-500">Quản lý và theo dõi Brandcode</p>
        </div>

        {/* Statistics Cards - Crypto Style */}
        <div className="grid grid-cols-3 gap-2 mb-6">
          <div className="bg-slate-900 border border-slate-700 rounded-lg p-3 shadow-lg">
            <div className="flex items-center space-x-1.5 mb-1.5">
              <Tag className="w-3.5 h-3.5 text-purple-400" />
              <p className="text-[10px] font-medium text-slate-400 uppercase tracking-wider">Tổng</p>
            </div>
            <p className="text-xl font-bold text-white">{mappings.length}</p>
          </div>
          <div className="bg-emerald-900 border border-emerald-700 rounded-lg p-3 shadow-lg">
            <div className="flex items-center space-x-1.5 mb-1.5">
              <Check className="w-3.5 h-3.5 text-emerald-300" />
              <p className="text-[10px] font-medium text-emerald-200 uppercase tracking-wider">Hoạt động</p>
            </div>
            <p className="text-xl font-bold text-white">
              {mappings.filter(m => m.is_active).length}
            </p>
          </div>
          <div className="bg-slate-800 border border-slate-600 rounded-lg p-3 shadow-lg">
            <div className="flex items-center space-x-1.5 mb-1.5">
              <Power className="w-3.5 h-3.5 text-slate-400" />
              <p className="text-[10px] font-medium text-slate-300 uppercase tracking-wider">Vô hiệu</p>
            </div>
            <p className="text-xl font-bold text-white">
              {mappings.filter(m => !m.is_active).length}
            </p>
          </div>
        </div>

        {error && <ErrorAlert message={error} onClose={() => setError('')} />}
        {successMessage && (
          <div className="mb-3 bg-green-50 border border-green-200 rounded-lg p-3 flex items-center justify-center space-x-1.5 text-green-800">
            <Check className="w-4 h-4" />
            <span className="text-sm font-medium">{successMessage}</span>
          </div>
        )}

        {/* Add New Button */}
        <div className="mb-4">
          {!isAdding ? (
            <button
              onClick={() => setIsAdding(true)}
              className="px-4 py-2 text-sm bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors font-medium flex items-center space-x-1.5 shadow-sm"
            >
              <Plus className="w-4 h-4" />
              <span>Thêm Brandcode</span>
            </button>
          ) : (
            <div className="bg-white rounded-lg shadow-[0_2px_8px_rgba(59,130,246,0.15)] p-4 border-2 border-blue-500">
              <h3 className="text-sm font-semibold mb-3 flex items-center space-x-1.5">
                <Plus className="w-4 h-4 text-blue-600" />
                <span>Brandcode Mới</span>
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3 mb-3">
                <div>
                  <label className="block text-xs font-medium text-gray-700 mb-1.5">
                    Thương Hiệu
                  </label>
                  <input
                    type="text"
                    value={newMapping.classificationCode}
                    onChange={(e) => setNewMapping({ ...newMapping, classificationCode: e.target.value.toUpperCase() })}
                    className="w-full px-3 py-1.5 text-sm border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    placeholder="NET88"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-gray-700 mb-1.5">
                    Thông Tin Mã
                  </label>
                  <input
                    type="text"
                    value={newMapping.groupName}
                    onChange={(e) => setNewMapping({ ...newMapping, groupName: e.target.value.toUpperCase() })}
                    className="w-full px-3 py-1.5 text-sm border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    placeholder="AC183423"
                  />
                </div>
              </div>
              <div className="flex space-x-2">
                <button
                  onClick={handleAdd}
                  className="px-3 py-1.5 text-xs bg-green-600 text-white rounded-md hover:bg-green-700 transition-colors font-medium flex items-center space-x-1.5 shadow-sm"
                >
                  <Save className="w-3.5 h-3.5" />
                  <span>Lưu</span>
                </button>
                <button
                  onClick={() => {
                    setIsAdding(false);
                    setNewMapping({ classificationCode: '', groupName: '' });
                  }}
                  className="px-3 py-1.5 text-xs bg-gray-200 text-gray-700 rounded-md hover:bg-gray-300 transition-colors font-medium flex items-center space-x-1.5"
                >
                  <X className="w-3.5 h-3.5" />
                  <span>Hủy</span>
                </button>
              </div>
            </div>
          )}
        </div>

    

        {/* Mappings Table */}
        <div className="bg-white rounded-lg shadow-[0_1px_3px_rgba(0,0,0,0.06)] overflow-hidden border border-gray-200">
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-slate-50 border-b border-gray-200">
                <tr>
                  <th className="px-4 py-2 text-left text-[10px] font-semibold text-gray-600 uppercase tracking-wider">
                    Thương Hiệu
                  </th>
                  <th className="px-4 py-2 text-left text-[10px] font-semibold text-gray-600 uppercase tracking-wider">
                    Thông Tin Mã
                  </th>
                  <th className="px-4 py-2 text-left text-[10px] font-semibold text-gray-600 uppercase tracking-wider">
                    Mã Hiện Thị Trên Phiếu
                  </th>
                  <th className="px-4 py-2 text-left text-[10px] font-semibold text-gray-600 uppercase tracking-wider">
                    Tình Trạng
                  </th>
                  <th className="px-4 py-2 text-right text-[10px] font-semibold text-gray-600 uppercase tracking-wider">
                    Hành Động
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {mappings.map((mapping) => {
                  const display = getDisplayValue(mapping.group_name);
                  const isEditing = editingId === mapping.id;

                  return (
                    <tr key={mapping.id} className={!mapping.is_active ? 'bg-gray-50 opacity-60' : 'hover:bg-slate-50'}>
                      <td className="px-4 py-2.5 whitespace-nowrap">
                        {isEditing ? (
                          <input
                            type="text"
                            value={editForm.classificationCode}
                            onChange={(e) => setEditForm({ ...editForm, classificationCode: e.target.value.toUpperCase() })}
                            className="px-2 py-1 text-xs border border-gray-300 rounded w-24 font-mono"
                          />
                        ) : (
                          <span className="text-xs font-mono font-semibold text-gray-900">
                            {mapping.classification_code}
                          </span>
                        )}
                      </td>
                      <td className="px-4 py-2.5">
                        {isEditing ? (
                          <input
                            type="text"
                            value={editForm.groupName}
                            onChange={(e) => setEditForm({ ...editForm, groupName: e.target.value.toUpperCase() })}
                            className="px-2 py-1 text-xs border border-gray-300 rounded w-full"
                          />
                        ) : (
                          <span className={`text-xs ${display.color}`}>{mapping.group_name}</span>
                        )}
                      </td>
                      <td className="px-4 py-2.5">
                        <span className={`text-xs ${display.color} font-semibold`}>
                          {display.value}
                        </span>
                        <span className="ml-1.5 text-[10px] text-gray-500">
                          ({display.type === 'code' ? 'Code' : 'Name'})
                        </span>
                      </td>
                      <td className="px-4 py-2.5 whitespace-nowrap">
                        {mapping.is_active ? (
                          <span className="px-2 py-0.5 text-[10px] font-medium bg-green-100 text-green-800 rounded">
                            Active
                          </span>
                        ) : (
                          <span className="px-2 py-0.5 text-[10px] font-medium bg-gray-100 text-gray-800 rounded">
                            Inactive
                          </span>
                        )}
                      </td>
                      <td className="px-4 py-2.5 whitespace-nowrap text-right">
                        {isEditing ? (
                          <div className="flex justify-end space-x-0.5">
                            <button
                              onClick={() => handleSaveEdit(mapping.id)}
                              className="p-1.5 text-green-600 hover:text-green-900 hover:bg-green-50 rounded-md transition-colors"
                              title="Save"
                            >
                              <Check className="w-3.5 h-3.5" />
                            </button>
                            <button
                              onClick={handleCancelEdit}
                              className="p-1.5 text-gray-600 hover:text-gray-900 hover:bg-gray-100 rounded-md transition-colors"
                              title="Cancel"
                            >
                              <X className="w-3.5 h-3.5" />
                            </button>
                          </div>
                        ) : (
                          <div className="flex justify-end space-x-0.5">
                            <button
                              onClick={() => handleEdit(mapping)}
                              className="p-1.5 text-blue-600 hover:text-blue-900 hover:bg-blue-50 rounded-md transition-colors"
                              title="Edit"
                            >
                              <Edit3 className="w-3.5 h-3.5" />
                            </button>
                            <button
                              onClick={() => handleToggleActive(mapping.id, mapping.is_active)}
                              className="p-1.5 text-gray-600 hover:text-gray-900 hover:bg-gray-100 rounded-md transition-colors"
                              title={mapping.is_active ? 'Deactivate' : 'Activate'}
                            >
                              <Power className="w-3.5 h-3.5" />
                            </button>
                            <button
                              onClick={() => handleDelete(mapping.id, mapping.classification_code)}
                              className="p-1.5 text-red-600 hover:text-red-900 hover:bg-red-50 rounded-md transition-colors"
                              title="Delete"
                            >
                              <Trash2 className="w-3.5 h-3.5" />
                            </button>
                          </div>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>

          {mappings.length === 0 && (
            <div className="text-center py-12">
              <div className="inline-flex items-center justify-center w-16 h-16 bg-gray-100 rounded-full mb-3">
                <Tag className="w-8 h-8 text-gray-400" />
              </div>
              <p className="text-sm font-medium text-gray-600 mb-1">No brand mappings</p>
              <p className="text-xs text-gray-500">Click "Add Mapping" to get started</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default BrandMappingPage;

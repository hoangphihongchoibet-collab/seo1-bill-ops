import api from './api';

const brandMappingService = {
  // Get all active mappings
  getMappings: async () => {
    const response = await api.get('/brand-mappings');
    return response.data;
  },

  // Get all mappings (including inactive) - admin only
  getAllMappings: async () => {
    const response = await api.get('/brand-mappings/all');
    return response.data;
  },

  // Create mapping - admin only
  createMapping: async (data) => {
    const response = await api.post('/brand-mappings', {
      classification_code: data.classificationCode,
      group_name: data.groupName,
    });
    return response.data;
  },

  // Update mapping - admin only
  updateMapping: async (id, data) => {
    const response = await api.put(`/brand-mappings/${id}`, {
      classification_code: data.classificationCode,
      group_name: data.groupName,
      is_active: data.isActive,
    });
    return response.data;
  },

  // Delete mapping - admin only
  deleteMapping: async (id) => {
    const response = await api.delete(`/brand-mappings/${id}`);
    return response.data;
  },
};

export default brandMappingService;
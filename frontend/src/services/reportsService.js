import api from './api';

const cleanParams = (obj) => {
  const out = {};
  Object.entries(obj || {}).forEach(([k, v]) => {
    if (v !== '' && v !== null && v !== undefined) out[k] = v;
  });
  return out;
};

const reportsService = {
  getSummary: async (filters = {}) => {
    const res = await api.get('/reports/summary', { params: cleanParams(filters) });
    return res.data;
  },

  listInvoices: async (filters = {}) => {
    const res = await api.get('/reports/invoices', { params: cleanParams(filters) });
    return res.data;
  },

  getInvoice: async (id) => {
    const res = await api.get(`/reports/invoices/${id}`);
    return res.data;
  },

  deleteInvoice: async (id) => {
    const res = await api.delete(`/reports/invoices/${id}`);
    return res.data;
  },

  aggregate: async (filters = {}) => {
    const res = await api.get('/reports/aggregate', { params: cleanParams(filters) });
    return res.data;
  },
};

export default reportsService;

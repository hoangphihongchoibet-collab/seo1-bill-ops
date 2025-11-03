import api from './api';

const invoiceService = {
  // Upload and validate CSV
  validateCSV: async (file) => {
    const formData = new FormData();
    formData.append('file', file);

    const response = await api.post('/upload/validate', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  // Create invoice from CSV
  createInvoice: async (file, data) => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('link_nghiem_thu', data.linkNghiemThu || '');
    formData.append('nghiem_thu_type', data.nghiemThuType);
    formData.append('payment_wallet_type', data.paymentWalletType);
    formData.append('payment_address', data.paymentAddress);

    const response = await api.post('/invoices', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  // Create invoice from manual JSON data
  createManualInvoice: async (items, metadata = {}) => {
    const response = await api.post('/invoices/manual', {
      items,
      metadata
    });
    return response.data;
  },

  // Get all invoices
  getInvoices: async (filter = 'all', page = 1, perPage = 20) => {
    const response = await api.get('/invoices', {
      params: { filter, page, per_page: perPage },
    });
    return response.data;
  },

  // Get invoice by ID
  getInvoiceById: async (id) => {
    const response = await api.get(`/invoices/${id}`);
    return response.data;
  },

  // Delete invoice
  deleteInvoice: async (id) => {
    const response = await api.delete(`/invoices/${id}`);
    return response.data;
  },
};

export default invoiceService;
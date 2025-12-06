import { X, CheckCircle, XCircle } from 'lucide-react';

const InvoiceDetailModal = ({ invoice, onClose }) => {
  const formatCurrency = (amount, currency = 'EUR') => {
    if (amount === null || amount === undefined) return 'N/A';
    const symbols = { EUR: '€', USD: '$', GBP: '£', INR: '₹' };
    const symbol = symbols[currency] || currency;
    return `${symbol}${Number(amount).toFixed(2)}`;
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-2xl max-w-4xl w-full max-h-[90vh] overflow-y-auto shadow-2xl">
        {/* Header */}
        <div className="sticky top-0 bg-white border-b border-gray-200 px-8 py-6 flex justify-between items-center">
          <h3 className="text-2xl font-bold text-gray-900">Invoice Details</h3>
          <button
            onClick={onClose}
            className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
          >
            <X className="w-6 h-6 text-gray-600" />
          </button>
        </div>

        {/* Content */}
        <div className="p-8 space-y-8">
          {/* Invoice Information */}
          <section>
            <h4 className="text-lg font-bold text-gray-900 mb-4">Invoice Information</h4>
            <div className="grid grid-cols-2 gap-4">
              <DetailItem label="Invoice Number" value={invoice.invoice_number} />
              <DetailItem label="Invoice Date" value={invoice.invoice_date} />
              <DetailItem label="Due Date" value={invoice.due_date} />
              <DetailItem label="Currency" value={invoice.currency} />
            </div>
          </section>

          {/* Parties */}
          <section>
            <h4 className="text-lg font-bold text-gray-900 mb-4">Parties</h4>
            <div className="grid grid-cols-2 gap-4">
              <DetailItem label="Seller" value={invoice.seller_name} />
              <DetailItem label="Buyer" value={invoice.buyer_name} />
              <DetailItem label="Seller Address" value={invoice.seller_address} />
              <DetailItem label="Buyer Address" value={invoice.buyer_address} />
            </div>
          </section>

          {/* Financial Details */}
          <section>
            <h4 className="text-lg font-bold text-gray-900 mb-4">Financial Details</h4>
            <div className="grid grid-cols-3 gap-4">
              <DetailItem 
                label="Net Total" 
                value={formatCurrency(invoice.net_total, invoice.currency)} 
              />
              <DetailItem 
                label="Tax Amount" 
                value={formatCurrency(invoice.tax_amount, invoice.currency)} 
              />
              <DetailItem 
                label="Gross Total" 
                value={formatCurrency(invoice.gross_total, invoice.currency)} 
                highlight 
              />
            </div>
          </section>

          {/* Validation Status */}
          <section>
            <h4 className="text-lg font-bold text-gray-900 mb-4">Validation Status</h4>
            <div className={`p-6 rounded-xl ${invoice.is_valid ? 'bg-green-50' : 'bg-red-50'}`}>
              <div className="flex items-center gap-3 mb-4">
                {invoice.is_valid ? (
                  <CheckCircle className="w-6 h-6 text-green-600" />
                ) : (
                  <XCircle className="w-6 h-6 text-red-600" />
                )}
                <span className={`text-lg font-bold ${invoice.is_valid ? 'text-green-900' : 'text-red-900'}`}>
                  {invoice.is_valid ? 'Valid Invoice' : 'Invalid Invoice'}
                </span>
              </div>

              {invoice.errors && invoice.errors.length > 0 && (
                <div className="mt-4">
                  <p className="font-semibold text-red-900 mb-2">Errors:</p>
                  <ul className="space-y-2">
                    {invoice.errors.map((error, i) => (
                      <li key={i} className="text-sm text-red-800 flex items-start gap-2">
                        <span className="text-red-600">•</span>
                        <span>{error}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {invoice.warnings && invoice.warnings.length > 0 && (
                <div className="mt-4">
                  <p className="font-semibold text-yellow-900 mb-2">Warnings:</p>
                  <ul className="space-y-2">
                    {invoice.warnings.map((warning, i) => (
                      <li key={i} className="text-sm text-yellow-800 flex items-start gap-2">
                        <span className="text-yellow-600">•</span>
                        <span>{warning}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          </section>
        </div>
      </div>
    </div>
  );
};

const DetailItem = ({ label, value, highlight = false }) => (
  <div className={`p-4 rounded-lg ${highlight ? 'bg-blue-50 border-2 border-blue-200' : 'bg-gray-50'}`}>
    <p className="text-sm text-gray-600 mb-1">{label}</p>
    <p className={`font-semibold ${highlight ? 'text-blue-900 text-lg' : 'text-gray-900'}`}>
      {value || 'N/A'}
    </p>
  </div>
);

export default InvoiceDetailModal;
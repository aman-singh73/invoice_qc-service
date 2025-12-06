import { Eye, CheckCircle, XCircle } from 'lucide-react';

const InvoiceTable = ({ results, showInvalidOnly, onViewDetails }) => {
  const filteredResults = showInvalidOnly
    ? results.filter((r) => !r.is_valid)
    : results;

  if (filteredResults.length === 0) {
    return (
      <div className="text-center py-12 text-gray-500">
        <p className="text-lg">No invoices to display</p>
      </div>
    );
  }

  const formatCurrency = (amount, currency = 'EUR') => {
    if (amount === null || amount === undefined) return 'N/A';
    const symbols = { EUR: '€', USD: '$', GBP: '£', INR: '₹' };
    const symbol = symbols[currency] || currency;
    return `${symbol}${Number(amount).toFixed(2)}`;
  };

  const truncate = (str, length = 30) => {
    if (!str) return 'N/A';
    return str.length > length ? str.substring(0, length) + '...' : str;
  };

  return (
    <div className="overflow-x-auto">
      <table className="w-full">
        <thead className="bg-gray-100 border-b-2 border-gray-200">
          <tr>
            <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700">Invoice ID</th>
            <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700">Status</th>
            <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700">Seller</th>
            <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700">Buyer</th>
            <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700">Amount</th>
            <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700">Date</th>
            <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700">Errors</th>
            <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700">Actions</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-200">
          {filteredResults.map((result, index) => (
            <tr key={index} className="hover:bg-gray-50 transition-colors">
              <td className="px-6 py-4 text-sm font-medium text-gray-900">
                {truncate(result.invoice_id, 20)}
              </td>
              <td className="px-6 py-4">
                {result.is_valid ? (
                  <span className="badge badge-success">
                    <CheckCircle className="w-4 h-4" />
                    Valid
                  </span>
                ) : (
                  <span className="badge badge-error">
                    <XCircle className="w-4 h-4" />
                    Invalid
                  </span>
                )}
              </td>
              <td className="px-6 py-4 text-sm text-gray-700">
                {truncate(result.seller_name, 25)}
              </td>
              <td className="px-6 py-4 text-sm text-gray-700">
                {truncate(result.buyer_name, 25)}
              </td>
              <td className="px-6 py-4 text-sm font-semibold text-gray-900">
                {formatCurrency(result.gross_total, result.currency)}
              </td>
              <td className="px-6 py-4 text-sm text-gray-700">
                {result.invoice_date || 'N/A'}
              </td>
              <td className="px-6 py-4">
                <div className="flex flex-wrap gap-1">
                  {result.errors.slice(0, 2).map((error, i) => (
                    <span key={i} className="badge badge-error text-xs">
                      {truncate(error, 25)}
                    </span>
                  ))}
                  {result.errors.length > 2 && (
                    <span className="badge badge-warning text-xs">
                      +{result.errors.length - 2} more
                    </span>
                  )}
                </div>
              </td>
              <td className="px-6 py-4">
                <button
                  onClick={() => onViewDetails(result, index)}
                  className="btn btn-secondary text-sm py-2"
                >
                  <Eye className="w-4 h-4" />
                  View
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

export default InvoiceTable;
import { FileText, CheckCircle, XCircle, TrendingUp } from 'lucide-react';

const SummaryCards = ({ summary }) => {
  const successRate = summary.total_invoices > 0
    ? ((summary.valid_invoices / summary.total_invoices) * 100).toFixed(1)
    : 0;

  const cards = [
    {
      label: 'Total Invoices',
      value: summary.total_invoices,
      icon: FileText,
      color: 'bg-blue-100 text-blue-600',
    },
    {
      label: 'Valid',
      value: summary.valid_invoices,
      icon: CheckCircle,
      color: 'bg-green-100 text-green-600',
    },
    {
      label: 'Invalid',
      value: summary.invalid_invoices,
      icon: XCircle,
      color: 'bg-red-100 text-red-600',
    },
    {
      label: 'Success Rate',
      value: `${successRate}%`,
      icon: TrendingUp,
      color: 'bg-purple-100 text-purple-600',
    },
  ];

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
      {cards.map((card, index) => (
        <div key={index} className="bg-gradient-to-br from-white to-gray-50 rounded-xl p-6 border border-gray-200 hover:shadow-lg transition-shadow">
          <div className="flex items-center justify-between mb-4">
            <div className={`p-3 rounded-lg ${card.color}`}>
              <card.icon className="w-6 h-6" />
            </div>
          </div>
          <p className="text-sm text-gray-600 mb-1">{card.label}</p>
          <p className="text-3xl font-bold text-gray-900">{card.value}</p>
        </div>
      ))}
    </div>
  );
};

export default SummaryCards;
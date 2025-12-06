import { AlertCircle } from 'lucide-react';

const ErrorBreakdown = ({ errorCounts }) => {
  const sortedErrors = Object.entries(errorCounts).sort((a, b) => b[1] - a[1]);

  return (
    <div className="bg-red-50 border border-red-200 rounded-xl p-6 mb-8">
      <div className="flex items-center gap-2 mb-4">
        <AlertCircle className="w-5 h-5 text-red-600" />
        <h3 className="text-lg font-bold text-red-900">Error Breakdown</h3>
      </div>
      
      <div className="space-y-3">
        {sortedErrors.map(([error, count], index) => (
          <div key={index} className="flex justify-between items-center p-3 bg-white rounded-lg">
            <span className="font-medium text-gray-700">{error}</span>
            <span className="px-3 py-1 bg-red-100 text-red-800 rounded-full font-bold text-sm">
              {count}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
};

export default ErrorBreakdown;
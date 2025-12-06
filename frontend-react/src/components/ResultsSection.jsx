import { Download, Filter, AlertCircle } from 'lucide-react';
import SummaryCards from './SummaryCards';
import ErrorBreakdown from './ErrorBreakdown';
import InvoiceTable from './InvoiceTable';

const ResultsSection = ({ results, showInvalidOnly, onToggleFilter, onExport, onViewDetails }) => {
  return (
    <div className="card animate-fade-in">
      {/* Header */}
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-2xl font-bold text-gray-900">Validation Results</h2>
        <div className="flex gap-3">
          <button onClick={onToggleFilter} className="btn btn-secondary">
            <Filter className="w-5 h-5" />
            {showInvalidOnly ? 'Show All' : 'Show Invalid Only'}
          </button>
          <button onClick={onExport} className="btn btn-secondary">
            <Download className="w-5 h-5" />
            Export Report
          </button>
        </div>
      </div>

      {/* Summary Cards */}
      <SummaryCards summary={results.summary} />

      {/* Error Breakdown */}
      {results.summary.error_counts && Object.keys(results.summary.error_counts).length > 0 && (
        <ErrorBreakdown errorCounts={results.summary.error_counts} />
      )}

      {/* Invoice Table */}
      <InvoiceTable
        results={results.results}
        showInvalidOnly={showInvalidOnly}
        onViewDetails={onViewDetails}
      />
    </div>
  );
};

export default ResultsSection;
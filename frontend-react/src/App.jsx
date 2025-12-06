import { useState, useEffect } from 'react';
import { FileText, Upload, CheckCircle, XCircle, AlertCircle, Download, Filter } from 'lucide-react';
import Header from './components/Header';
import UploadSection from './components/UploadSection';
import ResultsSection from './components/ResultsSection';
import InvoiceDetailModal from './components/InvoiceDetailModal';
import LoadingSpinner from './components/LoadingSpinner';
import { checkAPIHealth } from './services/api';

function App() {
  const [activeTab, setActiveTab] = useState('pdf');
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [selectedInvoice, setSelectedInvoice] = useState(null);
  const [apiStatus, setApiStatus] = useState('checking');
  const [showInvalidOnly, setShowInvalidOnly] = useState(false);

  // Check API health on mount
  useEffect(() => {
    const checkHealth = async () => {
      const status = await checkAPIHealth();
      setApiStatus(status ? 'connected' : 'disconnected');
    };
    checkHealth();
    
    // Check every 30 seconds
    const interval = setInterval(checkHealth, 30000);
    return () => clearInterval(interval);
  }, []);

  const handleValidationComplete = (validationResults) => {
    setResults(validationResults);
    setLoading(false);
  };

  const handleViewDetails = (invoice, index) => {
    setSelectedInvoice({ ...invoice, index });
  };

  const handleExport = () => {
    if (!results) return;
    
    const dataStr = JSON.stringify(results, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `validation-report-${Date.now()}.json`;
    link.click();
    URL.revokeObjectURL(url);
  };

  const toggleFilter = () => {
    setShowInvalidOnly(!showInvalidOnly);
  };

  return (
    <div className="min-h-screen pb-8">
      <Header apiStatus={apiStatus} />
      
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Upload Section */}
        <UploadSection
          activeTab={activeTab}
          setActiveTab={setActiveTab}
          setLoading={setLoading}
          onValidationComplete={handleValidationComplete}
        />

        {/* Loading Spinner */}
        {loading && <LoadingSpinner />}

        {/* Results Section */}
        {results && !loading && (
          <ResultsSection
            results={results}
            showInvalidOnly={showInvalidOnly}
            onToggleFilter={toggleFilter}
            onExport={handleExport}
            onViewDetails={handleViewDetails}
          />
        )}

        {/* Invoice Detail Modal */}
        {selectedInvoice && (
          <InvoiceDetailModal
            invoice={selectedInvoice}
            onClose={() => setSelectedInvoice(null)}
          />
        )}
      </div>

      {/* Footer */}
      <footer className="mt-12 text-center text-sm text-gray-600">
        <p>Invoice QC System v1.0 | Powered by React + FastAPI</p>
      </footer>
    </div>
  );
}

export default App;
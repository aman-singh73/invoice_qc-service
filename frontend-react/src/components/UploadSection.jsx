import { useState } from 'react';
import { FileText, Code, Upload as UploadIcon } from 'lucide-react';
import PDFUploadTab from './PDFUploadTab';
import JSONValidateTab from './JSONValidateTab';

const UploadSection = ({ activeTab, setActiveTab, setLoading, onValidationComplete }) => {
  return (
    <div className="card mb-8 animate-fade-in">
      <h2 className="text-2xl font-bold text-gray-900 mb-6">
        Upload & Validate
      </h2>

      {/* Tabs */}
      <div className="flex gap-2 border-b border-gray-200 mb-6">
        <button
          onClick={() => setActiveTab('pdf')}
          className={`flex items-center gap-2 px-6 py-3 font-semibold transition-all border-b-2 ${
            activeTab === 'pdf'
              ? 'text-blue-600 border-blue-600'
              : 'text-gray-600 border-transparent hover:text-blue-600'
          }`}
        >
          <FileText className="w-5 h-5" />
          Upload PDFs
        </button>
        <button
          onClick={() => setActiveTab('json')}
          className={`flex items-center gap-2 px-6 py-3 font-semibold transition-all border-b-2 ${
            activeTab === 'json'
              ? 'text-blue-600 border-blue-600'
              : 'text-gray-600 border-transparent hover:text-blue-600'
          }`}
        >
          <Code className="w-5 h-5" />
          Validate JSON
        </button>
      </div>

      {/* Tab Content */}
      {activeTab === 'pdf' ? (
        <PDFUploadTab setLoading={setLoading} onValidationComplete={onValidationComplete} />
      ) : (
        <JSONValidateTab setLoading={setLoading} onValidationComplete={onValidationComplete} />
      )}
    </div>
  );
};

export default UploadSection;
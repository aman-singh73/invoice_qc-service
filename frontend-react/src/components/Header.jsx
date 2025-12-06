import { FileText } from 'lucide-react';

const Header = ({ apiStatus }) => {
  const statusColors = {
    connected: 'bg-green-500',
    disconnected: 'bg-red-500',
    checking: 'bg-yellow-500'
  };

  return (
    <header className="bg-white shadow-lg mb-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <div className="bg-gradient-to-br from-blue-600 to-indigo-600 p-3 rounded-xl">
              <FileText className="w-8 h-8 text-white" />
            </div>
            <div>
              <h1 className="text-3xl font-bold text-gray-900">
                Invoice QC Console
              </h1>
              <p className="text-gray-600 mt-1">
                Extract, validate, and manage invoice quality
              </p>
            </div>
          </div>
          
          <div className="flex items-center gap-2">
            <span className="text-sm text-gray-600">API Status:</span>
            <div className={`w-3 h-3 rounded-full ${statusColors[apiStatus]} animate-pulse`} />
            <span className="text-sm font-medium text-gray-700 capitalize">
              {apiStatus}
            </span>
          </div>
        </div>
      </div>
    </header>
  );
};

export default Header;
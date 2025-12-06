const LoadingSpinner = () => {
  return (
    <div className="flex flex-col items-center justify-center py-16">
      <div className="relative w-20 h-20">
        <div className="absolute inset-0 border-4 border-blue-200 rounded-full"></div>
        <div className="absolute inset-0 border-4 border-blue-600 rounded-full border-t-transparent animate-spin"></div>
      </div>
      <p className="mt-6 text-lg font-semibold text-gray-700">Processing invoices...</p>
      <p className="mt-2 text-sm text-gray-500">This may take a few moments</p>
    </div>
  );
};

export default LoadingSpinner;
import { useState } from 'react';
import { CheckCircle } from 'lucide-react';
import { validateJSON } from '../services/api';

const JSONValidateTab = ({ setLoading, onValidationComplete }) => {
  const [jsonInput, setJsonInput] = useState('');

  const exampleJSON = `{
  "invoices": [
    {
      "invoice_number": "INV-001",
      "invoice_date": "2024-01-10",
      "due_date": "2024-01-25",
      "seller_name": "ACME Corp",
      "buyer_name": "Example Ltd",
      "currency": "EUR",
      "net_total": 1000.00,
      "tax_amount": 190.00,
      "gross_total": 1190.00
    }
  ]
}`;

  const handleValidate = async () => {
    if (!jsonInput.trim()) {
      alert('Please enter JSON data');
      return;
    }

    let jsonData;
    try {
      jsonData = JSON.parse(jsonInput);
    } catch (error) {
      alert(`Invalid JSON: ${error.message}`);
      return;
    }

    // Ensure correct structure
    if (!jsonData.invoices) {
      jsonData = { invoices: Array.isArray(jsonData) ? jsonData : [jsonData] };
    }

    setLoading(true);
    try {
      const results = await validateJSON(jsonData);
      onValidationComplete(results);
    } catch (error) {
      alert(`Error: ${error.message}`);
      setLoading(false);
    }
  };

  const loadExample = () => {
    setJsonInput(exampleJSON);
  };

  return (
    <div>
      <div className="mb-4 flex justify-between items-center">
        <label className="text-sm font-semibold text-gray-700">
          Paste your invoice JSON here:
        </label>
        <button
          onClick={loadExample}
          className="text-sm text-blue-600 hover:text-blue-700 font-medium"
        >
          Load Example
        </button>
      </div>

      <textarea
        value={jsonInput}
        onChange={(e) => setJsonInput(e.target.value)}
        placeholder={exampleJSON}
        className="w-full h-96 px-4 py-3 font-mono text-sm border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-y"
      />

      <button
        onClick={handleValidate}
        className="btn btn-primary mt-4 w-full py-3 text-lg"
      >
        <CheckCircle className="w-5 h-5" />
        Validate JSON
      </button>
    </div>
  );
};

export default JSONValidateTab;
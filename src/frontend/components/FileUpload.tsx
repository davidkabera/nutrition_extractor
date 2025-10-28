'use client';
import { useState } from 'react';

interface ExtractionResult {
  allergens: string[];
  nutritional_values: {
    energy: string;
    fat: string;
    carbohydrate: string;
    sugar: string;
    protein: string;
    sodium: string;
  };
  confidence: number;
  file_type: string;
}

export default function FileUpload() {
  const [file, setFile] = useState<File | null>(null);
  const [results, setResults] = useState<ExtractionResult | null>(null);
  const [loading, setLoading] = useState(false);

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
    }
  };

  const handleUpload = async () => {
    if (!file) return;

    setLoading(true);
    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch('http://localhost:8000/extract', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) throw new Error('Upload failed');
      
      const data = await response.json();
      setResults(data);
    } catch (error) {
      console.error('Error:', error);
      alert('Upload failed. Make sure backend is running on port 8000.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto p-6">
      <h1 className="text-3xl font-bold mb-6">Nutrition Data Extractor</h1>
      
      <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center mb-6">
        <input
          type="file"
          accept=".pdf"
          onChange={handleFileSelect}
          className="mb-4"
        />
        <button
          onClick={handleUpload}
          disabled={!file || loading}
          className="bg-blue-500 text-white px-6 py-2 rounded disabled:bg-gray-400"
        >
          {loading ? 'Processing...' : 'Extract Data'}
        </button>
      </div>

      {results && (
        <div className="grid grid-cols-2 gap-6">
          <div>
            <h2 className="text-xl font-semibold mb-3">Allergens</h2>
            <ul className="list-disc list-inside">
              {results.allergens.map((allergen, index) => (
                <li key={index} className="capitalize">{allergen}</li>
              ))}
            </ul>
          </div>
          
          <div>
            <h2 className="text-xl font-semibold mb-3">Nutritional Values</h2>
            <div className="space-y-2">
              {Object.entries(results.nutritional_values).map(([key, value]) => (
                <div key={key} className="flex justify-between">
                  <span className="capitalize">{key}:</span>
                  <span>{value}</span>
                </div>
              ))}
            </div>
          </div>
          
          <div className="col-span-2 text-sm text-gray-600">
            Confidence: {(results.confidence * 100).toFixed(1)}% | 
            File Type: {results.file_type}
          </div>
        </div>
      )}
    </div>
  );
}
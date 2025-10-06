import React, { useEffect, useState } from 'react';
import SummaryCard from './components/SummaryCard';
import HistogramChart from './components/HistogramChart';
import MapView from './components/MapView';

function App() {
  const [summary, setSummary] = useState(null);
  const [histogram, setHistogram] = useState(null);
  const [apiStatus, setApiStatus] = useState('');

  useEffect(() => {
    fetch('/api/summary')
      .then(res => res.json())
      .then(setSummary);
    fetch('/api/histogram')
      .then(res => res.json())
      .then(setHistogram);
  }, []);

  const testApi = () => {
    fetch('/api/summary')
      .then(res => res.json())
      .then(() => setApiStatus('API call successful!'))
      .catch(() => setApiStatus('API call failed!'));
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', background: '#f5f5f5', minHeight: '100vh' }}>
      <button style={{ margin: '16px', padding: '8px 16px' }} onClick={testApi}>Test API</button>
      {apiStatus && <div style={{ marginBottom: 16, color: apiStatus.includes('successful') ? 'green' : 'red' }}>{apiStatus}</div>}
      <SummaryCard summary={summary} />
      <HistogramChart histogram={histogram} />
      {/* Optional: Map overlay below */}
      {/* <div style={{ width: '100vw', height: '60vh', marginTop: 32 }}><MapView /></div> */}
    </div>
  );
}

export default App;

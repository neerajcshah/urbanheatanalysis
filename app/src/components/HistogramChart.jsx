import React from 'react';
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, Legend } from 'recharts';

const HistogramChart = ({ histogram }) => {
  if (!histogram) return null;
  // Prepare data for chart
  const data = histogram.urban.bins.slice(0, -1).map((bin, i) => ({
    bin: `${bin.toFixed(1)}-${histogram.urban.bins[i+1].toFixed(1)}`,
    Urban: histogram.urban.hist[i],
    Rural: histogram.rural.hist[i]
  }));

  return (
    <div style={{ background: '#fff', borderRadius: 8, boxShadow: '0 2px 8px rgba(0,0,0,0.1)', padding: 24, maxWidth: 700 }}>
      <h2>Temperature Histogram</h2>
      <ResponsiveContainer width="100%" height={300}>
        <BarChart data={data}>
          <XAxis dataKey="bin" angle={-45} textAnchor="end" height={60} interval={0} />
          <YAxis />
          <Tooltip />
          <Legend />
          <Bar dataKey="Urban" fill="#ff6600" />
          <Bar dataKey="Rural" fill="#0099ff" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
};

export default HistogramChart;

import React from 'react';

const SummaryCard = ({ summary }) => {
  if (!summary) return null;
  return (
    <div style={{
      background: '#fff',
      borderRadius: 8,
      boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
      padding: 24,
      marginBottom: 24,
      maxWidth: 400
    }}>
      <h2>Urban Heat Island Summary</h2>
      <p><strong>Urban mean temp:</strong> {summary.urban.mean.toFixed(2)} K</p>
      <p><strong>Rural mean temp:</strong> {summary.rural.mean.toFixed(2)} K</p>
      <p><strong>Difference:</strong> {summary.urban_rural_diff.toFixed(2)} K</p>
      <hr />
      <p><strong>Urban:</strong> min {summary.urban.min.toFixed(2)} K, max {summary.urban.max.toFixed(2)} K, std {summary.urban.std.toFixed(2)} K</p>
      <p><strong>Rural:</strong> min {summary.rural.min.toFixed(2)} K, max {summary.rural.max.toFixed(2)} K, std {summary.rural.std.toFixed(2)} K</p>
    </div>
  );
};

export default SummaryCard;

import React, { useState, useEffect } from 'react';
import axios from 'axios';

const SystemStatus = () => {
  const [status, setStatus] = useState(null);
  const [isVisible, setIsVisible] = useState(false);

  useEffect(() => {
    loadStatus();
  }, []);

  const loadStatus = async () => {
    try {
      const response = await axios.get('https://0d9fd49f2803.ngrok-free.app/system/status');
      setStatus(response.data);
    } catch (error) {
      console.error('Failed to load system status:', error);
    }
  };

  if (!status) return null;

  return (
    <div style={{ position: 'fixed', bottom: '80px', right: '20px', zIndex: 1000 }}>
      {isVisible ? (
        <div style={{
          background: 'rgba(0, 0, 0, 0.9)',
          border: '1px solid rgba(168, 85, 247, 0.3)',
          borderRadius: '12px',
          padding: '16px',
          minWidth: '280px',
          fontSize: '12px',
          color: '#ccc'
        }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '12px' }}>
            <span style={{ color: 'white', fontWeight: '600' }}>System Status</span>
            <button onClick={() => setIsVisible(false)} style={{ background: 'none', border: 'none', color: '#888', cursor: 'pointer' }}>✕</button>
          </div>
          <div style={{ marginBottom: '8px' }}>
            <span style={{ color: '#2ecc71' }}>●</span> {status.current_model}
          </div>
          <div style={{ marginBottom: '8px', fontSize: '11px', color: '#888' }}>
            Dataset: {status.dataset_size} samples
          </div>
          <div style={{ fontSize: '11px', color: '#888' }}>
            {status.dataset_composition?.nutrition}<br/>
            {status.dataset_composition?.exercise}
          </div>
          <div style={{ fontSize: '11px', color: '#888', marginTop: '8px' }}>
            Custom: {status.custom_model_status}
          </div>
        </div>
      ) : (
        <button 
          onClick={() => setIsVisible(true)}
          style={{
            background: 'rgba(168, 85, 247, 0.2)',
            border: '1px solid rgba(168, 85, 247, 0.3)',
            borderRadius: '20px',
            padding: '8px 12px',
            color: '#a855f7',
            fontSize: '11px',
            cursor: 'pointer'
          }}
        >
          ℹ️ System Info
        </button>
      )}
    </div>
  );
};

export default SystemStatus;

import React, { useState } from 'react';
import axios from 'axios';

const Login = ({ onLogin }) => {
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');

  const handleDemoLogin = async () => {
    setIsLoading(true);
    setError('');
    
    try {
      const response = await axios.post('https://0d9fd49f2803.ngrok-free.app/auth/demo-token');
      const { access_token } = response.data;
      onLogin(access_token);
    } catch (err) {
      setError('Failed to connect to AI Fitness Coach. Please try again.');
      console.error('Login error:', err);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="container">
      <div style={{ textAlign: 'center', paddingTop: '80px' }}>
        {/* Logo */}
        <div style={{ marginBottom: '40px' }}>
          <div className="logo" style={{ fontSize: '36px', marginBottom: '8px' }}>
            AGymtic AI
          </div>
          <div style={{ color: '#a855f7', fontSize: '16px', fontWeight: '500' }}>
            AI Fitness Coach
          </div>
        </div>

        {/* Welcome Text */}
        <h1 className="title" style={{ marginBottom: '12px' }}>
          Welcome Back
        </h1>
        <p className="subtitle">
          Your AI-powered fitness journey continues here
        </p>

        {/* Login Form */}
        <div style={{ marginTop: '48px', textAlign: 'left' }}>
          <div style={{ marginBottom: '16px' }}>
            <input 
              type="email" 
              placeholder="Email address" 
              className="input"
              defaultValue="demo@wyzfit.com"
              disabled
            />
          </div>
          
          <div style={{ marginBottom: '24px' }}>
            <input 
              type="password" 
              placeholder="Password" 
              className="input"
              defaultValue="••••••••"
              disabled
            />
          </div>

          {error && (
            <div className="error">
              {error}
            </div>
          )}

          <button 
            className="btn-primary"
            onClick={handleDemoLogin}
            disabled={isLoading}
            style={{ marginBottom: '16px' }}
          >
            {isLoading ? 'Connecting...' : 'Log In'}
          </button>

          <div style={{ textAlign: 'center', marginTop: '20px' }}>
            <span style={{ color: '#888', fontSize: '14px' }}>
              Demo Mode - Full AI Coaching Experience
            </span>
          </div>
        </div>

        {/* Features Preview */}
        <div style={{ marginTop: '40px', textAlign: 'center' }}>
          <div style={{ color: '#999', fontSize: '12px', marginBottom: '16px' }}>
            What you'll get:
          </div>
          <div style={{ display: 'flex', justifyContent: 'space-around' }}>
            <div style={{ textAlign: 'center' }}>
              <div style={{ fontSize: '20px', marginBottom: '4px' }}>🤖</div>
              <div style={{ fontSize: '12px', color: '#888' }}>AI Coach</div>
            </div>
            <div style={{ textAlign: 'center' }}>
              <div style={{ fontSize: '20px', marginBottom: '4px' }}>💪</div>
              <div style={{ fontSize: '12px', color: '#888' }}>Workouts</div>
            </div>
            <div style={{ textAlign: 'center' }}>
              <div style={{ fontSize: '20px', marginBottom: '4px' }}>📊</div>
              <div style={{ fontSize: '12px', color: '#888' }}>Progress</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Login;

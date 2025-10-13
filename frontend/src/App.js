import React, { useState, useEffect } from 'react';
import './App.css';
import Login from './components/Login';
import Dashboard from './components/Dashboard';
import Chat from './components/Chat';
import Exercises from './components/Exercises';
import SystemStatus from './components/SystemStatus';

function App() {
  const [currentView, setCurrentView] = useState('login');
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [token, setToken] = useState(null);
  const [exerciseContext, setExerciseContext] = useState(null);
  const [workoutContext, setWorkoutContext] = useState(null); // NEW

  useEffect(() => {
    const savedToken = localStorage.getItem('authToken');
    if (savedToken) {
      setToken(savedToken);
      setIsAuthenticated(true);
      setCurrentView('dashboard');
    }
  }, []);

  const handleLogin = (authToken) => {
    setToken(authToken);
    setIsAuthenticated(true);
    localStorage.setItem('authToken', authToken);
    setCurrentView('dashboard');
  };

  const handleLogout = () => {
    setToken(null);
    setIsAuthenticated(false);
    localStorage.removeItem('authToken');
    setCurrentView('login');
  };

  const clearExerciseContext = () => {
    setExerciseContext(null);
  };

  const clearWorkoutContext = () => {
    setWorkoutContext(null);
  };

  const renderCurrentView = () => {
    if (!isAuthenticated) {
      return <Login onLogin={handleLogin} />;
    }

    switch (currentView) {
      case 'dashboard':
        return (
          <Dashboard 
            onNavigate={setCurrentView} 
            token={token}
            setWorkoutContext={setWorkoutContext} // NEW
          />
        );
      case 'chat':
        return (
          <Chat 
            token={token} 
            onNavigate={setCurrentView}
            exerciseContext={exerciseContext}
            clearExerciseContext={clearExerciseContext}
            workoutContext={workoutContext} // NEW
            clearWorkoutContext={clearWorkoutContext} // NEW
          />
        );
      case 'exercises':
        return (
          <Exercises 
            token={token} 
            onNavigate={setCurrentView}
            setExerciseContext={setExerciseContext}
          />
        );
      default:
        return <Dashboard onNavigate={setCurrentView} token={token} />;
    }
  };

  return (
    <div className="App">
      {renderCurrentView()}
      {isAuthenticated && <SystemStatus />}
      {isAuthenticated && (
        <nav className="bottom-nav">
          <button
            onClick={() => setCurrentView('dashboard')}
            className={`nav-btn ${currentView === 'dashboard' ? 'active' : ''}`}
          >
            <span className="nav-icon">🏠</span>
            <span className="nav-text">Home</span>
          </button>
          <button
            onClick={() => setCurrentView('chat')}
            className={`nav-btn ${currentView === 'chat' ? 'active' : ''}`}
          >
            <span className="nav-icon">🤖</span>
            <span className="nav-text">AI Coach</span>
          </button>
          <button
            onClick={() => setCurrentView('exercises')}
            className={`nav-btn ${currentView === 'exercises' ? 'active' : ''}`}
          >
            <span className="nav-icon">💪</span>
            <span className="nav-text">Workouts</span>
          </button>
        </nav>
      )}
    </div>
  );
}

export default App;

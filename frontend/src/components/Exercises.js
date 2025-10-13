import React, { useState, useEffect } from 'react';
import axios from 'axios';

const Exercises = ({ token, onNavigate, setExerciseContext }) => {
  const [exercises, setExercises] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    console.log('Exercises component mounted with token:', token);
    loadExercises('chest');
  }, []);

  const loadExercises = async (query) => {
    console.log('Loading exercises for query:', query);
    setIsLoading(true);
    setError(null);
    
    try {
      const url = `https://0d9fd49f2803.ngrok-free.app/exercises/search?query=${query}&limit=10`;
      console.log('Fetching from:', url);
      
      const response = await axios.get(url, {
        headers: {
          'Authorization': `Bearer ${token}`, 'ngrok-skip-browser-warning': 'true'
        }
      });
      
      console.log('Exercises response:', response.data);
      setExercises(response.data.exercises || []);
    } catch (error) {
      console.error('Failed to load exercises:', error);
      console.error('Error details:', error.response?.data);
      setError(error.response?.data?.detail || 'Failed to load exercises');
    } finally {
      setIsLoading(false);
    }
  };

  const handleSearch = () => {
    if (searchQuery.trim()) {
      loadExercises(searchQuery.trim());
    }
  };

  const handleAskCoach = (exercise) => {
    const question = `I'd like to learn more about the ${exercise.name}. Can you explain the proper form, common mistakes to avoid, which muscles it targets, and any modifications for beginners?`;
    
    if (setExerciseContext) {
      setExerciseContext({
        question: question,
        exerciseName: exercise.name,
        muscleGroups: exercise.muscle_groups,
        instructions: exercise.instructions
      });
    }
    
    onNavigate('chat');
  };

  const quickFilters = [
    { label: 'Chest', query: 'chest' },
    { label: 'Back', query: 'back' },
    { label: 'Legs', query: 'legs' },
    { label: 'Arms', query: 'arms' },
    { label: 'Core', query: 'core' },
    { label: 'Cardio', query: 'cardio' }
  ];

  return (
    <div className="container">
      <div className="header">
        <button 
          onClick={() => onNavigate('dashboard')} 
          style={{ background: 'none', border: 'none', color: '#14b8a6', fontSize: '16px', cursor: 'pointer' }}
        >
          ← Back
        </button>
        <div className="logo">Exercise Library</div>
        <div style={{ width: '40px' }}></div>
      </div>

      <div style={{ marginBottom: '24px' }}>
        <h2 className="title" style={{ fontSize: '24px' }}>Find Your Perfect Workout</h2>
        <p className="subtitle">Browse 44+ exercises with AI-powered recommendations</p>
      </div>

      {/* Search Bar */}
      <div style={{ marginBottom: '20px' }}>
        <div style={{ display: 'flex', gap: '8px' }}>
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
            placeholder="Search exercises..."
            className="input"
            style={{ flex: 1 }}
          />
          <button 
            onClick={handleSearch}
            className="btn-primary"
            style={{ width: '80px', padding: '16px 12px' }}
          >
            🔍
          </button>
        </div>
      </div>

      {/* Quick Filters */}
      <div style={{ marginBottom: '24px' }}>
        <div style={{ color: '#888', fontSize: '14px', marginBottom: '12px' }}>
          Quick filters:
        </div>
        <div style={{ 
          display: 'flex', 
          flexWrap: 'wrap', 
          gap: '8px' 
        }}>
          {quickFilters.map((filter) => (
            <button
              key={filter.label}
              onClick={() => {
                setSearchQuery(filter.query);
                loadExercises(filter.query);
              }}
              className="btn-secondary"
              style={{ 
                padding: '8px 16px',
                fontSize: '13px',
                width: 'auto',
                flexShrink: 0
              }}
            >
              {filter.label}
            </button>
          ))}
        </div>
      </div>

      {/* Error Message */}
      {error && (
        <div style={{
          background: 'rgba(239, 68, 68, 0.1)',
          border: '1px solid rgba(239, 68, 68, 0.3)',
          color: '#ef4444',
          padding: '12px',
          borderRadius: '8px',
          marginBottom: '20px'
        }}>
          ⚠️ {error}
        </div>
      )}

      {/* Exercise Results */}
      <div style={{ paddingBottom: '100px' }}>
        {isLoading ? (
          <div className="loading">Loading exercises...</div>
        ) : exercises.length > 0 ? (
          <>
            <div style={{ color: '#888', fontSize: '14px', marginBottom: '16px' }}>
              Found {exercises.length} exercises
            </div>
            {exercises.map((exercise, index) => (
              <div key={index} className="exercise-card">
                <div className="exercise-name">{exercise.name}</div>
                
                <div className="exercise-meta">
                  <span className="meta-tag">{exercise.muscle_groups}</span>
                  <span className="meta-tag">
                    Score: {(Math.abs(exercise.relevance_score) * 100).toFixed(0)}%
                  </span>
                </div>
                
                <div className="exercise-desc">
                  {exercise.instructions}
                </div>

                <button
                  onClick={() => handleAskCoach(exercise)}
                  style={{
                    background: 'rgba(20, 184, 166, 0.2)',
                    border: '1px solid rgba(20, 184, 166, 0.3)',
                    color: '#14b8a6',
                    padding: '10px 18px',
                    borderRadius: '8px',
                    fontSize: '13px',
                    fontWeight: '500',
                    marginTop: '12px',
                    cursor: 'pointer',
                    width: '100%',
                    transition: 'all 0.3s ease'
                  }}
                  onMouseOver={(e) => {
                    e.target.style.background = 'rgba(20, 184, 166, 0.3)';
                    e.target.style.transform = 'translateY(-2px)';
                  }}
                  onMouseOut={(e) => {
                    e.target.style.background = 'rgba(20, 184, 166, 0.2)';
                    e.target.style.transform = 'translateY(0)';
                  }}
                >
                  Ask AI Coach about this exercise
                </button>
              </div>
            ))}
          </>
        ) : (
          <div style={{ textAlign: 'center', color: '#888', marginTop: '60px' }}>
            <div style={{ fontSize: '48px', marginBottom: '16px' }}>💪</div>
            <div style={{ fontSize: '18px', marginBottom: '8px' }}>No exercises found</div>
            <div style={{ fontSize: '14px' }}>Try searching for "chest", "legs", or "cardio"</div>
          </div>
        )}
      </div>
    </div>
  );
};

export default Exercises;

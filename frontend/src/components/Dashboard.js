import React, { useState, useEffect } from 'react';
import axios from 'axios';

const Dashboard = ({ onNavigate, token, setWorkoutContext }) => {
  const [showMoodCheck, setShowMoodCheck] = useState(true);
  const [mood, setMood] = useState('');
  const [workoutPlan, setWorkoutPlan] = useState(null);
  const [isGenerating, setIsGenerating] = useState(false);
  const [showWorkoutRecommendation, setShowWorkoutRecommendation] = useState(false);

  const generateWorkout = async () => {
    if (!mood.trim()) return;

    setIsGenerating(true);
    try {
      const response = await axios.post(
        'https://0d9fd49f2803.ngrok-free.app/generate-daily-workout',
        {
          user_id: 'demo_user',
          message: `Today I'm feeling ${mood.trim()}. Please consider my recent workout history.`
        },
        {
          headers: {
            'Authorization': `Bearer ${token}`, 'ngrok-skip-browser-warning': 'true',
            'Content-Type': 'application/json'
          }
        }
      );

      setWorkoutPlan(response.data);
      setShowWorkoutRecommendation(true);
      setShowMoodCheck(false);
    } catch (error) {
      console.error('Failed to generate workout:', error);
      // Fallback to regular dashboard
      setShowMoodCheck(false);
    } finally {
      setIsGenerating(false);
    }
  };
  const acceptWorkout = () => {
    const workoutMessage = `I'd like to start this workout plan. Please guide me through each exercise with proper form cues, rest periods, and motivation:\n\n${workoutPlan.workout_plan}\n\nLet's begin with the first exercise. What should I focus on?`;
  
    // Pass workout context to chat
    if (setWorkoutContext) {
      setWorkoutContext({
        question: workoutMessage,
        workoutPlan: workoutPlan.workout_plan,
        isWorkoutSession: true
      });
  }
  
    // Navigate to chat
    onNavigate('chat');
};

  const rejectWorkout = () => {
    setShowWorkoutRecommendation(false);
    setWorkoutPlan(null);
  };

  const moodOptions = [
    { emoji: '💪', label: 'Energetic', value: 'energetic and motivated' },
    { emoji: '😊', label: 'Good', value: 'good and ready to exercise' },
    { emoji: '😐', label: 'Neutral', value: 'neutral, looking for some motivation' },
    { emoji: '😴', label: 'Tired', value: 'tired but want to stay active' },
    { emoji: '😔', label: 'Low', value: 'low energy and need encouragement' }
  ];

  const fitnessGoals = [
    {
      icon: '🔥',
      title: 'Lose Weight',
      desc: 'Burn calories & get lean',
      action: () => onNavigate('chat')
    },
    {
      icon: '💪',
      title: 'Gain Muscle',
      desc: 'Build strength & size',
      action: () => onNavigate('exercises')
    },
    {
      icon: '🏃',
      title: 'Improve Fitness',
      desc: 'Enhance endurance',
      action: () => onNavigate('chat')
    },
    {
      icon: '🧘',
      title: 'Stay Healthy',
      desc: 'Maintain wellness',
      action: () => onNavigate('chat')
    }
  ];

  // Mood Check Screen
  if (showMoodCheck) {
    return (
      <div className="container">
        <div style={{ textAlign: 'center', paddingTop: '60px' }}>
          <div className="logo" style={{ fontSize: '32px', marginBottom: '24px' }}>AGymtic AI</div>

          <h1 className="title" style={{ marginBottom: '12px' }}>How are you feeling today?</h1>
          <p className="subtitle" style={{ marginBottom: '40px' }}>
            Your AI coach will create a personalized workout based on your mood and recent activity
          </p>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', marginBottom: '32px' }}>
            {moodOptions.map((option) => (
              <button
                key={option.value}
                onClick={() => setMood(option.value)}
                className={`btn-secondary ${mood === option.value ? 'active' : ''}`}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '16px',
                  padding: '16px 20px',
                  textAlign: 'left',
                  background: mood === option.value
                    ? 'rgba(20, 184, 166, 0.2)'
                    : 'rgba(255, 255, 255, 0.1)',
                  borderColor: mood === option.value
                    ? 'rgba(20, 184, 166, 0.5)'
                    : 'rgba(255, 255, 255, 0.2)',
                  color: mood === option.value ? '#14b8a6' : 'white'
                }}
              >
                <span style={{ fontSize: '24px' }}>{option.emoji}</span>
                <div>
                  <div style={{ fontWeight: '600', marginBottom: '4px' }}>{option.label}</div>
                  <div style={{ fontSize: '12px', opacity: 0.8 }}>
                    {option.value.split(' and ')[0]}
                  </div>
                </div>
              </button>
            ))}
          </div>

          <button
            onClick={generateWorkout}
            disabled={!mood || isGenerating}
            className="btn-primary"
            style={{
              opacity: !mood ? 0.5 : 1,
              marginBottom: '24px'
            }}
          >
            {isGenerating ? 'Generating Your Workout...' : 'Generate My Workout'}
          </button>

          <button
            onClick={() => setShowMoodCheck(false)}
            style={{
              background: 'none',
              border: 'none',
              color: '#888',
              fontSize: '14px',
              cursor: 'pointer'
            }}
          >
            Skip for now
          </button>
        </div>
      </div>
    );
  }

  // Workout Recommendation Screen
  if (showWorkoutRecommendation && workoutPlan) {
    return (
      <div className="container">
        <div className="header">
          <div className="logo">Your Workout</div>
          <button className="profile-btn">👤</button>
        </div>

        <div style={{ textAlign: 'center', marginBottom: '24px' }}>
          <h2 className="title" style={{ fontSize: '24px' }}>Recommended for You</h2>
          <p className="subtitle">
            Based on your mood and recent activity
          </p>
        </div>

        <div className="card">
          <div style={{ marginBottom: '16px' }}>
            <span style={{
              background: 'rgba(20, 184, 166, 0.2)',
              color: '#14b8a6',
              padding: '4px 12px',
              borderRadius: '12px',
              fontSize: '12px',
              fontWeight: '600'
            }}>
              Agents: {workoutPlan.agents_consulted?.join(', ')}
            </span>
          </div>

          <div style={{
            color: 'white',
            lineHeight: '1.6',
            marginBottom: '20px',
            whiteSpace: 'pre-wrap'
          }}>
            {workoutPlan.workout_plan}
          </div>

          <div style={{
            display: 'flex',
            gap: '12px',
            marginTop: '24px'
          }}>
            <button
              onClick={acceptWorkout}
              className="btn-primary"
              style={{ flex: 1 }}
            >
              Accept & Start Workout
            </button>
            <button
              onClick={rejectWorkout}
              className="btn-secondary"
              style={{ flex: 1 }}
            >
              Generate New Plan
            </button>
          </div>
        </div>

        <button
          onClick={() => setShowWorkoutRecommendation(false)}
          style={{
            background: 'none',
            border: 'none',
            color: '#888',
            fontSize: '14px',
            cursor: 'pointer',
            width: '100%',
            marginTop: '16px'
          }}
        >
          Skip to main dashboard
        </button>
      </div>
    );
  }

  // Regular Dashboard
  return (
    <div className="container">
      <div className="header">
        <div className="logo">AGymtic AI</div>
        <button className="profile-btn">👤</button>
      </div>

      <div style={{ marginBottom: '32px' }}>
        <h1 className="title">What's Your Main Fitness Goal?</h1>
        <p className="subtitle">
          Choose your goal to get personalized AI coaching
        </p>
      </div>

      <div className="dashboard-grid">
        {fitnessGoals.map((goal, index) => (
          <div
            key={index}
            className="feature-card"
            onClick={goal.action}
          >
            <span className="feature-icon">{goal.icon}</span>
            <div className="feature-title">{goal.title}</div>
            <div className="feature-desc">{goal.desc}</div>
          </div>
        ))}
      </div>

      <div style={{ marginTop: '40px' }}>
        <h3 className="section-title">Quick Actions</h3>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
          <button
            className="btn-secondary"
            onClick={() => setShowMoodCheck(true)}
            style={{ textAlign: 'left', padding: '16px' }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
              <span style={{ fontSize: '20px' }}>✨</span>
              <div>
                <div style={{ fontWeight: '600', marginBottom: '4px' }}>Get Today's Workout</div>
                <div style={{ fontSize: '12px', color: '#888' }}>AI-generated based on your mood & history</div>
              </div>
            </div>
          </button>

          <button
            className="btn-secondary"
            onClick={() => onNavigate('chat')}
            style={{ textAlign: 'left', padding: '16px' }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
              <span style={{ fontSize: '20px' }}>🤖</span>
              <div>
                <div style={{ fontWeight: '600', marginBottom: '4px' }}>Chat with AI Coach</div>
                <div style={{ fontSize: '12px', color: '#888' }}>Get personalized fitness guidance</div>
              </div>
            </div>
          </button>

          <button
            className="btn-secondary"
            onClick={() => onNavigate('exercises')}
            style={{ textAlign: 'left', padding: '16px' }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
              <span style={{ fontSize: '20px' }}>📚</span>
              <div>
                <div style={{ fontWeight: '600', marginBottom: '4px' }}>Browse Exercises</div>
                <div style={{ fontSize: '12px', color: '#888' }}>Explore 44+ exercises with instructions</div>
              </div>
            </div>
          </button>
        </div>
      </div>

      <div style={{ marginTop: '32px', textAlign: 'center', color: '#888', fontSize: '12px' }}>
        <div>Powered by Advanced AI Technology</div>
        <div style={{ marginTop: '4px' }}>Multi-Agent RAG System • ChatGPT Integration</div>
      </div>
    </div>
  );
  };

export default Dashboard;

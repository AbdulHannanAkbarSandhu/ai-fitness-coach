import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';

const Chat = ({ token, onNavigate, exerciseContext, clearExerciseContext, workoutContext, clearWorkoutContext }) => {
  const [messages, setMessages] = useState([
    {
      id: 1,
      text: "Hi! I'm your AI Fitness Coach. I'm here to help you reach your fitness goals with personalized guidance, exercise recommendations, and motivation. What would you like to work on today?",
      sender: 'ai',
      timestamp: new Date()
    }
  ]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef(null);
  const hasSentExerciseQuestion = useRef(false);
  const hasSentWorkoutQuestion = useRef(false);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Handle exercise context from Exercises page
  useEffect(() => {
    if (exerciseContext && exerciseContext.question && !hasSentExerciseQuestion.current) {
      setInputMessage(exerciseContext.question);
      hasSentExerciseQuestion.current = true;
      
      const timer = setTimeout(() => {
        sendMessage(exerciseContext.question);
        if (clearExerciseContext) {
          clearExerciseContext();
        }
      }, 500);

      return () => clearTimeout(timer);
    }
  }, [exerciseContext]);

  // Handle workout context from Dashboard
  useEffect(() => {
    if (workoutContext && workoutContext.question && !hasSentWorkoutQuestion.current) {
      setInputMessage(workoutContext.question);
      hasSentWorkoutQuestion.current = true;
      
      const timer = setTimeout(() => {
        sendMessage(workoutContext.question);
        if (clearWorkoutContext) {
          clearWorkoutContext();
        }
      }, 500);

      return () => clearTimeout(timer);
    }
  }, [workoutContext]);

  // Reset the flags when navigating away and back
  useEffect(() => {
    return () => {
      hasSentExerciseQuestion.current = false;
      hasSentWorkoutQuestion.current = false;
    };
  }, []);

  const sendMessage = async (messageText) => {
    const textToSend = messageText || inputMessage.trim();
    
    if (!textToSend || isLoading) return;

    const userMessage = {
      id: Date.now(),
      text: textToSend,
      sender: 'user',
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsLoading(true);

    try {
      const response = await axios.post(
        'https://0d9fd49f2803.ngrok-free.app/chat',
        {
          user_id: 'demo_user',
          message: textToSend
        },
        {
          headers: {
            'Authorization': `Bearer ${token}`, 'ngrok-skip-browser-warning': 'true',
            'Content-Type': 'application/json'
          }
        }
      );

      const aiMessage = {
        id: Date.now() + 1,
        text: response.data.message,
        sender: 'ai',
        timestamp: new Date(),
        agents: response.data.agents_consulted,
        suggestions: response.data.follow_up_suggestions
      };

      setMessages(prev => [...prev, aiMessage]);
    } catch (error) {
      console.error('Chat error:', error);
      const errorMessage = {
        id: Date.now() + 1,
        text: "I'm having trouble responding right now. Please try again in a moment.",
        sender: 'ai',
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const quickActions = [
    "I want beginner chest exercises",
    "I'm feeling demotivated",
    "Create a 30-minute workout plan",
    "Help me with proper form"
  ];

  return (
    <div className="chat-container">
      <div className="header">
        <button 
          onClick={() => onNavigate('dashboard')} 
          style={{ background: 'none', border: 'none', color: '#14b8a6', fontSize: '16px', cursor: 'pointer' }}
        >
          ← Back
        </button>
        <div className="logo">AI Coach</div>
        <div style={{ width: '40px' }}></div>
      </div>

      <div className="chat-messages">
        {messages.map((message) => (
          <div key={message.id} className={`message ${message.sender}`}>
            <div className={`message-bubble ${message.sender}`}>
              <div>{message.text}</div>
              
              {message.agents && (
                <div style={{ 
                  marginTop: '8px', 
                  fontSize: '11px', 
                  color: '#14b8a6',
                  fontWeight: '500'
                }}>
                  Agents: {message.agents.join(', ')}
                </div>
              )}
              
              {message.suggestions && message.suggestions.length > 0 && (
                <div style={{ marginTop: '12px' }}>
                  {message.suggestions.slice(0, 2).map((suggestion, idx) => (
                    <button
                      key={idx}
                      onClick={() => setInputMessage(suggestion)}
                      style={{
                        background: 'rgba(20, 184, 166, 0.2)',
                        border: '1px solid rgba(20, 184, 166, 0.3)',
                        color: '#14b8a6',
                        padding: '6px 12px',
                        borderRadius: '12px',
                        fontSize: '12px',
                        margin: '4px 4px 0 0',
                        cursor: 'pointer'
                      }}
                    >
                      {suggestion}
                    </button>
                  ))}
                </div>
              )}
            </div>
            <div style={{ 
              fontSize: '11px', 
              color: '#666', 
              marginTop: '4px',
              alignSelf: message.sender === 'user' ? 'flex-end' : 'flex-start'
            }}>
              {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
            </div>
          </div>
        ))}
        
        {isLoading && (
          <div className="message ai">
            <div className="message-bubble ai">
              <div className="loading">AI Coach is thinking...</div>
            </div>
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>

      {/* Quick Actions */}
      <div style={{ 
        position: 'fixed', 
        bottom: '140px', 
        left: '20px', 
        right: '20px',
        maxWidth: '440px',
        margin: '0 auto',
        display: messages.length <= 1 ? 'block' : 'none'
      }}>
        <div style={{ color: '#888', fontSize: '14px', marginBottom: '12px' }}>
          Try asking:
        </div>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
          {quickActions.map((action, idx) => (
            <button
              key={idx}
              onClick={() => setInputMessage(action)}
              style={{
                background: 'rgba(255, 255, 255, 0.1)',
                border: '1px solid rgba(255, 255, 255, 0.2)',
                color: '#ccc',
                padding: '8px 12px',
                borderRadius: '16px',
                fontSize: '13px',
                cursor: 'pointer',
                transition: 'all 0.3s ease'
              }}
              onMouseOver={(e) => {
                e.target.style.background = 'rgba(20, 184, 166, 0.2)';
                e.target.style.borderColor = 'rgba(20, 184, 166, 0.5)';
                e.target.style.color = '#14b8a6';
              }}
              onMouseOut={(e) => {
                e.target.style.background = 'rgba(255, 255, 255, 0.1)';
                e.target.style.borderColor = 'rgba(255, 255, 255, 0.2)';
                e.target.style.color = '#ccc';
              }}
            >
              {action}
            </button>
          ))}
        </div>
      </div>

      <div className="chat-input-container">
        <input
          type="text"
          value={inputMessage}
          onChange={(e) => setInputMessage(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="Ask your AI coach anything..."
          className="chat-input"
          disabled={isLoading}
        />
        <button 
          onClick={() => sendMessage()}
          className="send-btn"
          disabled={isLoading || !inputMessage.trim()}
        >
          ➤
        </button>
      </div>
    </div>
  );
};

export default Chat;

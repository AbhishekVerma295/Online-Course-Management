import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { studentAPI, instructorAPI } from '../services/api';

const Login = ({ setUser, setUserType }) => {
  const navigate = useNavigate();
  const [formData, setFormData] = useState({
    email: '',
    password: '',
  });
  const [userType, setSelectedUserType] = useState('student');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const api = userType === 'student' ? studentAPI : instructorAPI;
      const response = await api.login(formData);
      
      if (response.data.access_token) {
        localStorage.setItem('access_token', response.data.access_token);
        localStorage.setItem('user_type', userType);
        localStorage.setItem('user', JSON.stringify(response.data));
        
        setUser(response.data);
        setUserType(userType);
        
        navigate(userType === 'student' ? '/dashboard' : '/instructor-dashboard');
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Login failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-dark-primary flex items-center justify-center px-4">
      <div className="card w-full max-w-md">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-gradient mb-2">Welcome Back</h1>
          <p className="text-dark-muted">Sign in to continue learning</p>
        </div>

        {error && (
          <div className="bg-red-500/10 border border-red-500/30 text-red-400 px-4 py-3 rounded-lg mb-6">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-6">
          {/* User Type Selection */}
          <div className="flex bg-dark-primary rounded-lg p-1">
            <button
              type="button"
              onClick={() => setSelectedUserType('student')}
              className={`flex-1 py-2 rounded-md text-sm font-medium transition-colors ${
                userType === 'student'
                  ? 'bg-primary-500 text-white'
                  : 'text-dark-muted hover:text-dark-text'
              }`}
            >
              Student
            </button>
            <button
              type="button"
              onClick={() => setSelectedUserType('instructor')}
              className={`flex-1 py-2 rounded-md text-sm font-medium transition-colors ${
                userType === 'instructor'
                  ? 'bg-primary-500 text-white'
                  : 'text-dark-muted hover:text-dark-text'
              }`}
            >
              Instructor
            </button>
          </div>

          {/* Email Field */}
          <div>
            <label className="block text-sm font-medium text-dark-text mb-2">
              Email
            </label>
            <input
              type="email"
              value={formData.email}
              onChange={(e) => setFormData({ ...formData, email: e.target.value })}
              className="input-field w-full"
              placeholder="Enter your email"
              required
            />
          </div>

          {/* Password Field */}
          <div>
            <label className="block text-sm font-medium text-dark-text mb-2">
              Password
            </label>
            <input
              type="password"
              value={formData.password}
              onChange={(e) => setFormData({ ...formData, password: e.target.value })}
              className="input-field w-full"
              placeholder="Enter your password"
              required
            />
          </div>

          {/* Submit Button */}
          <button
            type="submit"
            disabled={loading}
            className="btn-primary w-full disabled:opacity-50"
          >
            {loading ? 'Signing in...' : 'Sign In'}
          </button>
        </form>

        <div className="mt-6 text-center">
          <p className="text-dark-muted text-sm">
            Don't have an account?{' '}
            <Link to="/register" className="text-primary-500 hover:text-primary-400 font-medium">
              Sign up
            </Link>
          </p>
        </div>

        {/* Demo credentials */}
        <div className="mt-8 pt-6 border-t border-dark-accent">
          <p className="text-dark-muted text-xs text-center mb-2">Demo Credentials:</p>
          <div className="text-dark-muted text-xs text-center space-y-1">
            <p><strong>Student:</strong> john.smith@email.com / password123</p>
            <p><strong>Instructor:</strong> robert.anderson@university.edu / password123</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Login;

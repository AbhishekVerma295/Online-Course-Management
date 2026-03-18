import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { studentAPI, instructorAPI } from '../services/api';

const Register = () => {
  const navigate = useNavigate();
  const [formData, setFormData] = useState({
    FirstName: '',
    LastName: '',
    Email: '',
    Phone: '',
    Password: '',
    ConfirmPassword: '',
    Bio: '',
  });
  const [userType, setSelectedUserType] = useState('student');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    if (formData.Password !== formData.ConfirmPassword) {
      setError('Passwords do not match');
      return;
    }

    if (formData.Password.length < 8) {
      setError('Password must be at least 8 characters long');
      return;
    }

    setLoading(true);

    try {
      const api = userType === 'student' ? studentAPI : instructorAPI;
      const { ConfirmPassword, ...data } = formData;
      
      await api.register({
        ...data,
        InstructorID: userType === 'instructor' ? 1 : undefined,
        Password: formData.Password,
      });

      navigate('/login');
    } catch (err) {
      setError(err.response?.data?.detail || 'Registration failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  return (
    <div className="min-h-screen bg-dark-primary flex items-center justify-center px-4 py-8">
      <div className="card w-full max-w-md">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-gradient mb-2">Create Account</h1>
          <p className="text-dark-muted">Join our learning community today</p>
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

          {/* Name Fields */}
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-dark-text mb-2">
                First Name
              </label>
              <input
                type="text"
                name="FirstName"
                value={formData.FirstName}
                onChange={handleChange}
                className="input-field w-full"
                placeholder="John"
                required
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-dark-text mb-2">
                Last Name
              </label>
              <input
                type="text"
                name="LastName"
                value={formData.LastName}
                onChange={handleChange}
                className="input-field w-full"
                placeholder="Doe"
                required
              />
            </div>
          </div>

          {/* Email Field */}
          <div>
            <label className="block text-sm font-medium text-dark-text mb-2">
              Email
            </label>
            <input
              type="email"
              name="Email"
              value={formData.Email}
              onChange={handleChange}
              className="input-field w-full"
              placeholder="john@example.com"
              required
            />
          </div>

          {/* Phone Field */}
          <div>
            <label className="block text-sm font-medium text-dark-text mb-2">
              Phone (Optional)
            </label>
            <input
              type="tel"
              name="Phone"
              value={formData.Phone}
              onChange={handleChange}
              className="input-field w-full"
              placeholder="+1 555-123-4567"
            />
          </div>

          {/* Bio Field (Instructor only) */}
          {userType === 'instructor' && (
            <div>
              <label className="block text-sm font-medium text-dark-text mb-2">
                Bio
              </label>
              <textarea
                name="Bio"
                value={formData.Bio}
                onChange={handleChange}
                className="input-field w-full h-20 resize-none"
                placeholder="Tell us about yourself and your expertise..."
                required={userType === 'instructor'}
              />
            </div>
          )}

          {/* Password Fields */}
          <div>
            <label className="block text-sm font-medium text-dark-text mb-2">
              Password
            </label>
            <input
              type="password"
              name="Password"
              value={formData.Password}
              onChange={handleChange}
              className="input-field w-full"
              placeholder="Enter password (min 8 characters)"
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-dark-text mb-2">
              Confirm Password
            </label>
            <input
              type="password"
              name="ConfirmPassword"
              value={formData.ConfirmPassword}
              onChange={handleChange}
              className="input-field w-full"
              placeholder="Confirm your password"
              required
            />
          </div>

          {/* Submit Button */}
          <button
            type="submit"
            disabled={loading}
            className="btn-primary w-full disabled:opacity-50"
          >
            {loading ? 'Creating account...' : 'Create Account'}
          </button>
        </form>

        <div className="mt-6 text-center">
          <p className="text-dark-muted text-sm">
            Already have an account?{' '}
            <Link to="/login" className="text-primary-500 hover:text-primary-400 font-medium">
              Sign in
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
};

export default Register;

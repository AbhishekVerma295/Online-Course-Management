import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import Navbar from './components/Navbar';
import Home from './pages/Home';
import Login from './pages/Login';
import Register from './pages/Register';
import Dashboard from './pages/Dashboard';
import InstructorDashboard from './pages/InstructorDashboard';
import CourseCatalog from './pages/CourseCatalog';
import CourseDetail from './pages/CourseDetail';
import CourseViewer from './pages/CourseViewer';
import CertificateViewer from './pages/CertificateViewer';

const ProtectedRoute = ({ children, userType }) => {
  const token = localStorage.getItem('access_token');
  const storedUserType = localStorage.getItem('user_type');
  
  if (!token) {
    return <Navigate to="/login" replace />;
  }
  
  if (userType && storedUserType !== userType) {
    return <Navigate to="/" replace />;
  }
  
  return children;
};

function App() {
  const [user, setUser] = useState(null);
  const [userType, setUserType] = useState(null);

  useEffect(() => {
    const token = localStorage.getItem('access_token');
    const storedUser = localStorage.getItem('user');
    const storedUserType = localStorage.getItem('user_type');
    
    if (token && storedUser) {
      setUser(JSON.parse(storedUser));
      setUserType(storedUserType);
    }
  }, []);

  const handleLogin = (userData, type) => {
    setUser(userData);
    setUserType(type);
  };

  const handleLogout = () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('user');
    localStorage.removeItem('user_type');
    setUser(null);
    setUserType(null);
  };

  return (
    <Router>
      <div className="min-h-screen bg-dark-primary">
        <Navbar user={user} onLogout={handleLogout} />
        <Routes>
          <Route path="/" element={<Home />} />
          <Route 
            path="/login" 
            element={
              <Login setUser={handleLogin} setUserType={setUserType} />
            } 
          />
          <Route path="/register" element={<Register />} />
          
          {/* Student Routes */}
          <Route
            path="/dashboard"
            element={
              <ProtectedRoute userType="student">
                <Dashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/courses"
            element={<CourseCatalog />}
          />
          <Route
            path="/course/:id"
            element={<CourseDetail />}
          />
          <Route
            path="/course/:id/learn"
            element={
              <ProtectedRoute userType="student">
                <CourseViewer />
              </ProtectedRoute>
            }
          />
          <Route
            path="/certificates"
            element={
              <ProtectedRoute userType="student">
                <CertificateViewer />
              </ProtectedRoute>
            }
          />
          
          {/* Instructor Routes */}
          <Route
            path="/instructor-dashboard"
            element={
              <ProtectedRoute userType="instructor">
                <InstructorDashboard />
              </ProtectedRoute>
            }
          />
          
          {/* Fallback */}
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;

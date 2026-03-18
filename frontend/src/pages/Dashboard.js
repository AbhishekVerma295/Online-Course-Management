import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import CourseCard from '../components/CourseCard';
import ProgressBar from '../components/ProgressBar';
import { courseAPI, progressAPI, certificateAPI, studentAPI } from '../services/api';

const Dashboard = () => {
  const [courses, setCourses] = useState([]);
  const [certificates, setCertificates] = useState([]);
  const [progressData, setProgressData] = useState({});
  const [stats, setStats] = useState({
    totalCourses: 0,
    completedCourses: 0,
    inProgressCourses: 0,
    totalCertificates: 0,
  });
  const [loading, setLoading] = useState(true);
  const [user, setUser] = useState(null);

  useEffect(() => {
    const userData = JSON.parse(localStorage.getItem('user'));
    setUser(userData);
    fetchDashboardData(userData?.StudentID);
  }, []);

  const fetchDashboardData = async (studentId) => {
    try {
      // Fetch enrolled courses
      const coursesResponse = await courseAPI.getStudentCourses();
      const enrolledCourses = coursesResponse.data || [];
      setCourses(enrolledCourses);

      // Fetch certificates
      const certificatesResponse = await certificateAPI.getStudentCertificates(studentId);
      setCertificates(certificatesResponse.data || []);

      // Calculate stats
      const completed = enrolledCourses.filter(c => c.CourseStatus === 'Completed').length;
      const inProgress = enrolledCourses.filter(c => c.CourseStatus === 'Active').length;
      
      setStats({
        totalCourses: enrolledCourses.length,
        completedCourses: completed,
        inProgressCourses: inProgress,
        totalCertificates: certificatesResponse.data?.length || 0,
      });

      // Fetch progress for each course
      const progressPromises = enrolledCourses.map(course => 
        progressAPI.getProgressSummary(studentId, course.CourseID)
      );
      
      const progressResults = await Promise.all(progressPromises);
      const progressMap = {};
      enrolledCourses.forEach((course, index) => {
        progressMap[course.CourseID] = progressResults[index].data;
      });
      setProgressData(progressMap);

    } catch (error) {
      console.error('Error fetching dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-dark-primary pt-20 px-4">
        <div className="max-w-7xl mx-auto">
          <div className="animate-pulse">
            <div className="h-8 bg-dark-secondary rounded w-1/3 mb-4" />
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
              {[1, 2, 3, 4].map(i => (
                <div key={i} className="card h-24" />
              ))}
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-dark-primary pt-20 px-4 pb-8">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-dark-text mb-2">
            Welcome back, {user?.FirstName}! 👋
          </h1>
          <p className="text-dark-muted">
            Here's what's happening with your learning journey.
          </p>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <div className="card">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-dark-muted text-sm">Total Courses</p>
                <p className="text-2xl font-bold text-dark-text">{stats.totalCourses}</p>
              </div>
              <div className="w-12 h-12 bg-primary-500/20 rounded-lg flex items-center justify-center">
                <span className="text-2xl">📚</span>
              </div>
            </div>
          </div>

          <div className="card">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-dark-muted text-sm">In Progress</p>
                <p className="text-2xl font-bold text-yellow-400">{stats.inProgressCourses}</p>
              </div>
              <div className="w-12 h-12 bg-yellow-500/20 rounded-lg flex items-center justify-center">
                <span className="text-2xl">▶️</span>
              </div>
            </div>
          </div>

          <div className="card">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-dark-muted text-sm">Completed</p>
                <p className="text-2xl font-bold text-green-400">{stats.completedCourses}</p>
              </div>
              <div className="w-12 h-12 bg-green-500/20 rounded-lg flex items-center justify-center">
                <span className="text-2xl">✅</span>
              </div>
            </div>
          </div>

          <div className="card">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-dark-muted text-sm">Certificates</p>
                <p className="text-2xl font-bold text-primary-400">{stats.totalCertificates}</p>
              </div>
              <div className="w-12 h-12 bg-primary-500/20 rounded-lg flex items-center justify-center">
                <span className="text-2xl">🏆</span>
              </div>
            </div>
          </div>
        </div>

        {/* Main Content Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* My Courses Section */}
          <div className="lg:col-span-2 space-y-6">
            <div className="flex justify-between items-center">
              <h2 className="text-2xl font-bold text-dark-text">My Courses</h2>
              <Link to="/courses" className="text-primary-500 hover:text-primary-400 text-sm font-medium">
                Browse All Courses →
              </Link>
            </div>

            {courses.length === 0 ? (
              <div className="card text-center py-12">
                <p className="text-dark-muted mb-4">You haven't enrolled in any courses yet.</p>
                <Link to="/courses" className="btn-primary">
                  Explore Courses
                </Link>
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {courses.map((course) => (
                  <CourseCard
                    key={course.CourseID}
                    course={course}
                    enrolled={true}
                    showProgress={true}
                    progress={progressData[course.CourseID]}
                  />
                ))}
              </div>
            )}
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Certificates Section */}
            <div className="card">
              <h3 className="text-lg font-semibold text-dark-text mb-4">My Certificates</h3>
              {certificates.length === 0 ? (
                <p className="text-dark-muted text-sm">
                  Complete a course to earn your first certificate!
                </p>
              ) : (
                <div className="space-y-3">
                  {certificates.slice(0, 3).map((cert) => (
                    <div
                      key={cert.CertificateID}
                      className="flex items-center space-x-3 p-3 bg-dark-primary rounded-lg"
                    >
                      <div className="w-10 h-10 bg-primary-500/20 rounded-lg flex items-center justify-center">
                        <span className="text-primary-400 text-lg">📜</span>
                      </div>
                      <div className="flex-1 min-w-0">
                        <p className="text-dark-text font-medium text-sm truncate">
                          {cert.CourseTitle}
                        </p>
                        <p className="text-dark-muted text-xs">
                          {new Date(cert.IssueDate).toLocaleDateString()}
                        </p>
                      </div>
                    </div>
                  ))}
                </div>
              )}
              {certificates.length > 3 && (
                <Link to="/certificates" className="text-primary-500 text-sm mt-4 block">
                  View all certificates →
                </Link>
              )}
            </div>

            {/* Quick Actions */}
            <div className="card">
              <h3 className="text-lg font-semibold text-dark-text mb-4">Quick Actions</h3>
              <div className="space-y-2">
                <Link
                  to="/courses"
                  className="flex items-center space-x-3 p-3 bg-dark-primary rounded-lg hover:bg-dark-accent transition-colors"
                >
                  <span className="text-xl">🔍</span>
                  <span className="text-dark-text">Find New Courses</span>
                </Link>
                <Link
                  to="/profile"
                  className="flex items-center space-x-3 p-3 bg-dark-primary rounded-lg hover:bg-dark-accent transition-colors"
                >
                  <span className="text-xl">👤</span>
                  <span className="text-dark-text">Update Profile</span>
                </Link>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;

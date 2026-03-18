import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { instructorAPI, courseAPI, moduleAPI, lessonAPI } from '../services/api';

const InstructorDashboard = () => {
  const [courses, setCourses] = useState([]);
  const [stats, setStats] = useState({
    totalCourses: 0,
    totalStudents: 0,
    totalModules: 0,
    totalLessons: 0,
  });
  const [loading, setLoading] = useState(true);
  const [user, setUser] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    const userData = JSON.parse(localStorage.getItem('user'));
    const userType = localStorage.getItem('user_type');
    
    if (!userData || userType !== 'instructor') {
      navigate('/login');
      return;
    }
    
    setUser(userData);
    fetchDashboardData(userData.InstructorID);
  }, []);

  const fetchDashboardData = async (instructorId) => {
    try {
      // Fetch instructor's courses
      const coursesResponse = await courseAPI.getCoursesByInstructor(instructorId);
      const myCourses = coursesResponse.data || [];
      setCourses(myCourses);

      // Calculate stats
      let totalStudents = 0;
      let totalModules = 0;
      let totalLessons = 0;

      for (const course of myCourses) {
        totalStudents += course.EnrollmentCount || 0;
        
        try {
          const modulesResponse = await moduleAPI.getByCourse(course.CourseID);
          const modules = modulesResponse.data || [];
          totalModules += modules.length;

          for (const module of modules) {
            const lessonsResponse = await lessonAPI.getByModule(module.ModuleID);
            totalLessons += lessonsResponse.data?.length || 0;
          }
        } catch (err) {
          console.log(`Error fetching modules/lessons for course ${course.CourseID}`);
        }
      }

      setStats({
        totalCourses: myCourses.length,
        totalStudents,
        totalModules,
        totalLessons,
      });
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteCourse = async (courseId) => {
    if (!window.confirm('Are you sure you want to delete this course?')) return;

    try {
      await courseAPI.delete(courseId);
      fetchDashboardData(user.InstructorID);
    } catch (error) {
      console.error('Error deleting course:', error);
      alert('Failed to delete course');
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
            Instructor Dashboard
          </h1>
          <p className="text-dark-muted">
            Welcome back, {user?.FirstName}! Manage your courses and track student progress.
          </p>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <div className="card">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-dark-muted text-sm">My Courses</p>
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
                <p className="text-dark-muted text-sm">Total Students</p>
                <p className="text-2xl font-bold text-primary-400">{stats.totalStudents}</p>
              </div>
              <div className="w-12 h-12 bg-primary-500/20 rounded-lg flex items-center justify-center">
                <span className="text-2xl">👨‍🎓</span>
              </div>
            </div>
          </div>

          <div className="card">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-dark-muted text-sm">Modules</p>
                <p className="text-2xl font-bold text-yellow-400">{stats.totalModules}</p>
              </div>
              <div className="w-12 h-12 bg-yellow-500/20 rounded-lg flex items-center justify-center">
                <span className="text-2xl">📁</span>
              </div>
            </div>
          </div>

          <div className="card">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-dark-muted text-sm">Lessons</p>
                <p className="text-2xl font-bold text-green-400">{stats.totalLessons}</p>
              </div>
              <div className="w-12 h-12 bg-green-500/20 rounded-lg flex items-center justify-center">
                <span className="text-2xl">▶️</span>
              </div>
            </div>
          </div>
        </div>

        {/* Quick Actions */}
        <div className="card mb-8">
          <h2 className="text-lg font-semibold text-dark-text mb-4">Quick Actions</h2>
          <div className="flex flex-wrap gap-4">
            <Link to="/create-course" className="btn-primary">
              <span className="mr-2">+</span> Create New Course
            </Link>
            <Link to="/profile" className="btn-secondary">
              Edit Profile
            </Link>
          </div>
        </div>

        {/* My Courses */}
        <div>
          <div className="flex justify-between items-center mb-6">
            <h2 className="text-xl font-bold text-dark-text">My Courses</h2>
          </div>

          {courses.length === 0 ? (
            <div className="card text-center py-12">
              <p className="text-dark-muted mb-4">
                You haven't created any courses yet.
              </p>
              <Link to="/create-course" className="btn-primary">
                Create Your First Course
              </Link>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {courses.map((course) => (
                <div key={course.CourseID} className="card">
                  <div className="h-32 bg-gradient-to-br from-primary-500/20 to-primary-600/20 rounded-lg mb-4 flex items-center justify-center">
                    <span className="text-4xl">📚</span>
                  </div>
                  
                  <h3 className="font-semibold text-dark-text mb-2">{course.Title}</h3>
                  <p className="text-dark-muted text-sm mb-4 line-clamp-2">
                    {course.Description || 'No description'}
                  </p>

                  <div className="flex items-center justify-between text-sm text-dark-muted mb-4">
                    <span>{course.Level}</span>
                    <span>{course.EnrollmentCount || 0} students</span>
                  </div>

                  <div className="flex gap-2">
                    <Link
                      to={`/course/${course.CourseID}`}
                      className="btn-secondary flex-1 text-sm text-center"
                    >
                      View
                    </Link>
                    <Link
                      to={`/edit-course/${course.CourseID}`}
                      className="btn-primary flex-1 text-sm text-center"
                    >
                      Edit
                    </Link>
                    <button
                      onClick={() => handleDeleteCourse(course.CourseID)}
                      className="px-3 py-2 bg-red-500/20 text-red-400 rounded-lg hover:bg-red-500/30 transition-colors"
                    >
                      🗑️
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default InstructorDashboard;

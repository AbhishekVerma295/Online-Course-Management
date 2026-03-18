import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import CourseCard from '../components/CourseCard';
import { courseAPI } from '../services/api';

const Home = () => {
  const [courses, setCourses] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchCourses();
  }, []);

  const fetchCourses = async () => {
    try {
      const response = await courseAPI.getAll();
      setCourses(response.data.slice(0, 6)); // Show only first 6 courses
    } catch (error) {
      console.error('Error fetching courses:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-dark-primary min-h-screen">
      {/* Hero Section */}
      <section className="relative overflow-hidden py-20 px-4">
        <div className="absolute inset-0 bg-gradient-to-br from-primary-500/10 via-transparent to-primary-600/5" />
        
        <div className="relative max-w-7xl mx-auto text-center">
          <h1 className="text-5xl md:text-6xl font-bold text-gradient mb-6 animate-fade-in">
            Learn Without Limits
          </h1>
          <p className="text-xl text-dark-muted mb-8 max-w-2xl mx-auto">
            Join thousands of learners worldwide. Master new skills with expert-led courses 
            in programming, design, business, and more.
          </p>
          <div className="flex justify-center space-x-4">
            <Link to="/courses" className="btn-primary text-lg px-8 py-3">
              Explore Courses
            </Link>
            <Link to="/register" className="btn-secondary text-lg px-8 py-3">
              Get Started Free
            </Link>
          </div>
        </div>
      </section>

      {/* Stats Section */}
      <section className="py-12 border-y border-dark-accent">
        <div className="max-w-7xl mx-auto px-4">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8 text-center">
            <div>
              <p className="text-3xl font-bold text-primary-400">100+</p>
              <p className="text-dark-muted">Expert Courses</p>
            </div>
            <div>
              <p className="text-3xl font-bold text-primary-400">50+</p>
              <p className="text-dark-muted">Instructors</p>
            </div>
            <div>
              <p className="text-3xl font-bold text-primary-400">10K+</p>
              <p className="text-dark-muted">Active Students</p>
            </div>
            <div>
              <p className="text-3xl font-bold text-primary-400">95%</p>
              <p className="text-dark-muted">Satisfaction Rate</p>
            </div>
          </div>
        </div>
      </section>

      {/* Featured Courses */}
      <section className="py-16 px-4">
        <div className="max-w-7xl mx-auto">
          <div className="flex justify-between items-center mb-8">
            <h2 className="text-3xl font-bold text-dark-text">Featured Courses</h2>
            <Link to="/courses" className="text-primary-500 hover:text-primary-400 font-medium">
              View All →
            </Link>
          </div>

          {loading ? (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {[1, 2, 3].map((i) => (
                <div key={i} className="card animate-pulse">
                  <div className="h-40 bg-dark-accent rounded-lg mb-4" />
                  <div className="h-6 bg-dark-accent rounded mb-2" />
                  <div className="h-4 bg-dark-accent rounded mb-4" />
                  <div className="h-8 bg-dark-accent rounded" />
                </div>
              ))}
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {courses.map((course) => (
                <CourseCard key={course.CourseID} course={course} />
              ))}
            </div>
          )}
        </div>
      </section>

      {/* Features Section */}
      <section className="py-16 px-4 border-y border-dark-accent">
        <div className="max-w-7xl mx-auto">
          <h2 className="text-3xl font-bold text-center text-dark-text mb-12">
            Why Choose Our Platform?
          </h2>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div className="card text-center">
              <div className="w-16 h-16 bg-primary-500/20 rounded-full flex items-center justify-center mx-auto mb-4">
                <span className="text-2xl">🎯</span>
              </div>
              <h3 className="text-xl font-semibold text-dark-text mb-2">Expert-Led Courses</h3>
              <p className="text-dark-muted">
                Learn from industry experts with years of real-world experience.
              </p>
            </div>
            
            <div className="card text-center">
              <div className="w-16 h-16 bg-primary-500/20 rounded-full flex items-center justify-center mx-auto mb-4">
                <span className="text-2xl">📊</span>
              </div>
              <h3 className="text-xl font-semibold text-dark-text mb-2">Track Your Progress</h3>
              <p className="text-dark-muted">
                Monitor your learning journey with detailed progress tracking and analytics.
              </p>
            </div>
            
            <div className="card text-center">
              <div className="w-16 h-16 bg-primary-500/20 rounded-full flex items-center justify-center mx-auto mb-4">
                <span className="text-2xl">🏆</span>
              </div>
              <h3 className="text-xl font-semibold text-dark-text mb-2">Earn Certificates</h3>
              <p className="text-dark-muted">
                Receive verified certificates upon course completion to showcase your skills.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-16 px-4">
        <div className="max-w-4xl mx-auto text-center">
          <h2 className="text-3xl md:text-4xl font-bold text-dark-text mb-4">
            Ready to Start Learning?
          </h2>
          <p className="text-dark-muted text-lg mb-8">
            Join thousands of students already learning on our platform. 
            Start your journey today!
          </p>
          <Link to="/register" className="btn-primary text-lg px-8 py-3">
            Create Free Account
          </Link>
        </div>
      </section>
    </div>
  );
};

export default Home;

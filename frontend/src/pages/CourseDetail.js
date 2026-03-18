import React, { useEffect, useState } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import ProgressBar from '../components/ProgressBar';
import { courseAPI, moduleAPI, enrollmentAPI, progressAPI } from '../services/api';

const CourseDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [course, setCourse] = useState(null);
  const [modules, setModules] = useState([]);
  const [isEnrolled, setIsEnrolled] = useState(false);
  const [progressSummary, setProgressSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [enrolling, setEnrolling] = useState(false);
  const user = JSON.parse(localStorage.getItem('user'));

  useEffect(() => {
    fetchCourseData();
  }, [id]);

  const fetchCourseData = async () => {
    try {
      // Fetch course details
      const courseResponse = await courseAPI.getById(id);
      setCourse(courseResponse.data);

      // Fetch modules
      const modulesResponse = await moduleAPI.getByCourse(id);
      setModules(modulesResponse.data || []);

      // Check if user is enrolled
      if (user) {
        try {
          const enrollmentsResponse = await enrollmentAPI.getStudentEnrollments(user.StudentID);
          const enrolled = enrollmentsResponse.data?.some(e => e.CourseID === parseInt(id));
          setIsEnrolled(enrolled);

          if (enrolled) {
            const progressResponse = await progressAPI.getProgressSummary(user.StudentID, id);
            setProgressSummary(progressResponse.data);
          }
        } catch (err) {
          console.log('Not enrolled or error checking enrollment');
        }
      }
    } catch (error) {
      console.error('Error fetching course:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleEnroll = async () => {
    if (!user) {
      navigate('/login');
      return;
    }

    setEnrolling(true);
    try {
      await enrollmentAPI.enroll({
        StudentID: user.StudentID,
        CourseID: parseInt(id)
      });
      setIsEnrolled(true);
      // Refresh to get progress
      fetchCourseData();
    } catch (error) {
      console.error('Error enrolling:', error);
      alert('Failed to enroll in course');
    } finally {
      setEnrolling(false);
    }
  };

  const getLevelColor = (level) => {
    const colors = {
      'Beginner': 'bg-green-500/20 text-green-400 border-green-500/30',
      'Intermediate': 'bg-yellow-500/20 text-yellow-400 border-yellow-500/30',
      'Advanced': 'bg-red-500/20 text-red-400 border-red-500/30',
    };
    return colors[level] || colors['Beginner'];
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-dark-primary pt-20 px-4">
        <div className="max-w-7xl mx-auto">
          <div className="animate-pulse">
            <div className="h-64 bg-dark-secondary rounded-xl mb-8" />
            <div className="h-8 bg-dark-secondary rounded w-1/3 mb-4" />
            <div className="h-4 bg-dark-secondary rounded w-1/2" />
          </div>
        </div>
      </div>
    );
  }

  if (!course) {
    return (
      <div className="min-h-screen bg-dark-primary pt-20 px-4">
        <div className="max-w-7xl mx-auto text-center py-20">
          <p className="text-dark-muted mb-4">Course not found</p>
          <Link to="/courses" className="btn-primary">
            Browse Courses
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-dark-primary pt-20 px-4 pb-8">
      <div className="max-w-7xl mx-auto">
        {/* Course Header */}
        <div className="card mb-8">
          <div className="flex flex-col md:flex-row gap-8">
            {/* Course Image */}
            <div className="w-full md:w-80 h-48 bg-gradient-to-br from-primary-500/20 to-primary-600/20 rounded-xl flex items-center justify-center flex-shrink-0">
              <span className="text-8xl">📚</span>
            </div>

            {/* Course Info */}
            <div className="flex-1">
              <div className="flex items-center gap-3 mb-3">
                <span className={`px-3 py-1 rounded-full text-xs font-medium border ${getLevelColor(course.Level)}`}>
                  {course.Level}
                </span>
                <span className="text-dark-muted text-sm">
                  {course.ModuleCount} modules • {course.EnrollmentCount} students
                </span>
              </div>

              <h1 className="text-3xl font-bold text-dark-text mb-4">{course.Title}</h1>
              <p className="text-dark-muted mb-6">{course.Description}</p>

              <div className="flex items-center gap-4 mb-6">
                <div className="flex items-center gap-2">
                  <div className="w-10 h-10 bg-primary-500 rounded-full flex items-center justify-center">
                    <span className="text-white font-semibold">
                      {course.InstructorName?.[0]}
                    </span>
                  </div>
                  <div>
                    <p className="text-dark-text font-medium">{course.InstructorName}</p>
                    <p className="text-dark-muted text-sm">Instructor</p>
                  </div>
                </div>
              </div>

              {/* Progress or Enroll Button */}
              {isEnrolled ? (
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="text-dark-text font-medium">Your Progress</span>
                    <span className="text-primary-400 font-bold">
                      {progressSummary?.progress_percentage || 0}%
                    </span>
                  </div>
                  <ProgressBar
                    progress={progressSummary?.completed_lessons || 0}
                    total={progressSummary?.total_lessons || 0}
                    showText={false}
                    showPercentage={false}
                  />
                  <p className="text-dark-muted text-sm">
                    {progressSummary?.completed_lessons || 0} of {progressSummary?.total_lessons || 0} lessons completed
                  </p>
                  <button
                    onClick={() => navigate(`/course/${id}/learn`)}
                    className="btn-primary w-full md:w-auto"
                  >
                    {progressSummary?.completed_lessons > 0 ? 'Continue Learning' : 'Start Learning'}
                  </button>
                </div>
              ) : (
                <button
                  onClick={handleEnroll}
                  disabled={enrolling}
                  className="btn-primary disabled:opacity-50"
                >
                  {enrolling ? 'Enrolling...' : 'Enroll Now - Free'}
                </button>
              )}
            </div>
          </div>
        </div>

        {/* Course Content */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Modules List */}
          <div className="lg:col-span-2">
            <h2 className="text-xl font-bold text-dark-text mb-4">Course Content</h2>
            <div className="space-y-4">
              {modules.map((module, index) => (
                <div key={module.ModuleID} className="card">
                  <div className="flex items-center justify-between mb-3">
                    <div className="flex items-center gap-3">
                      <span className="w-8 h-8 bg-primary-500 rounded-lg flex items-center justify-center text-white font-bold">
                        {index + 1}
                      </span>
                      <h3 className="font-semibold text-dark-text">{module.ModuleTitle}</h3>
                    </div>
                    <span className="text-dark-muted text-sm">
                      {module.LessonCount} lessons
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            <div className="card">
              <h3 className="font-semibold text-dark-text mb-4">What you'll learn</h3>
              <ul className="space-y-2 text-dark-muted text-sm">
                <li className="flex items-start gap-2">
                  <span className="text-green-400 mt-0.5">✓</span>
                  <span>Comprehensive understanding of {course.Title}</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-green-400 mt-0.5">✓</span>
                  <span>Hands-on projects and exercises</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-green-400 mt-0.5">✓</span>
                  <span>Certificate of completion</span>
                </li>
              </ul>
            </div>

            <div className="card">
              <h3 className="font-semibold text-dark-text mb-4">Requirements</h3>
              <ul className="space-y-2 text-dark-muted text-sm">
                <li className="flex items-start gap-2">
                  <span className="text-primary-400">•</span>
                  <span>No prior experience needed for beginner courses</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-primary-400">•</span>
                  <span>Computer with internet access</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-primary-400">•</span>
                  <span>Willingness to learn</span>
                </li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default CourseDetail;

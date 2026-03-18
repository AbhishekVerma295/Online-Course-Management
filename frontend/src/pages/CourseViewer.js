import React, { useEffect, useState } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import ModuleList from '../components/ModuleList';
import ProgressBar from '../components/ProgressBar';
import { courseAPI, moduleAPI, lessonAPI, progressAPI } from '../services/api';

const CourseViewer = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [course, setCourse] = useState(null);
  const [modules, setModules] = useState([]);
  const [lessons, setLessons] = useState([]);
  const [activeLesson, setActiveLesson] = useState(null);
  const [progress, setProgress] = useState([]);
  const [loading, setLoading] = useState(true);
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

      // Fetch all lessons
      const lessonsData = [];
      for (const module of modulesResponse.data || []) {
        try {
          const lessonsResponse = await lessonAPI.getByModule(module.ModuleID);
          lessonsData.push(...(lessonsResponse.data || []));
        } catch (err) {
          console.log(`Error fetching lessons for module ${module.ModuleID}`);
        }
      }
      setLessons(lessonsData);

      // Fetch progress
      try {
        const progressResponse = await progressAPI.getCourseProgress(user.StudentID, id);
        setProgress(progressResponse.data || []);
      } catch (err) {
        console.log('Error fetching progress');
      }

      // Set first lesson as active if available
      if (lessonsData.length > 0) {
        setActiveLesson(lessonsData[0]);
      }
    } catch (error) {
      console.error('Error fetching course data:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleLessonClick = async (lesson) => {
    setActiveLesson(lesson);
    
    // Mark as in progress if not started
    const existingProgress = progress.find(p => p.LessonID === lesson.LessonID);
    if (!existingProgress || existingProgress.ProgressStatus === 'Not Started') {
      try {
        await progressAPI.markLessonInProgress(user.StudentID, lesson.LessonID);
        // Refresh progress
        const progressResponse = await progressAPI.getCourseProgress(user.StudentID, id);
        setProgress(progressResponse.data || []);
      } catch (err) {
        console.log('Error marking lesson as in progress');
      }
    }
  };

  const handleMarkComplete = async () => {
    if (!activeLesson) return;

    try {
      await progressAPI.markLessonCompleted(user.StudentID, activeLesson.LessonID);
      
      // Refresh progress
      const progressResponse = await progressAPI.getCourseProgress(user.StudentID, id);
      setProgress(progressResponse.data || []);
      
      // Check if course is complete
      const isCourseCompleted = await progressAPI.isCourseCompleted(user.StudentID, id);
      if (isCourseCompleted.data?.is_completed) {
        alert('Congratulations! You have completed the course. A certificate has been generated.');
      }
      
      // Navigate to next lesson
      const currentIndex = lessons.findIndex(l => l.LessonID === activeLesson.LessonID);
      if (currentIndex < lessons.length - 1) {
        setActiveLesson(lessons[currentIndex + 1]);
      }
    } catch (err) {
      console.error('Error marking lesson complete:', err);
    }
  };

  const getLessonStatus = (lessonId) => {
    const lessonProgress = progress.find(p => p.LessonID === lessonId);
    return lessonProgress?.ProgressStatus || 'Not Started';
  };

  const calculateProgress = () => {
    if (lessons.length === 0) return 0;
    const completed = progress.filter(p => p.ProgressStatus === 'Completed').length;
    return Math.round((completed / lessons.length) * 100);
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-dark-primary pt-20">
        <div className="animate-pulse">
          <div className="h-screen bg-dark-secondary" />
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-dark-primary pt-16">
      {/* Course Header */}
      <div className="bg-dark-secondary border-b border-dark-accent px-4 py-4">
        <div className="max-w-7xl mx-auto">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
            <div>
              <h1 className="text-xl font-bold text-dark-text">{course?.Title}</h1>
              <p className="text-dark-muted text-sm">{course?.InstructorName}</p>
            </div>
            <div className="flex items-center gap-4">
              <div className="flex-1 md:w-64">
                <ProgressBar
                  progress={calculateProgress()}
                  total={100}
                  showText={false}
                  showPercentage={false}
                />
                <p className="text-dark-muted text-xs mt-1">
                  {calculateProgress()}% Complete
                </p>
              </div>
              <Link to="/dashboard" className="btn-secondary text-sm">
                Exit Course
              </Link>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto flex flex-col lg:flex-row h-[calc(100vh-8rem)]">
        {/* Sidebar - Module List */}
        <div className="lg:w-80 bg-dark-secondary border-r border-dark-accent overflow-y-auto">
          <ModuleList
            modules={modules}
            lessons={lessons}
            progress={progress}
            activeLesson={activeLesson}
            onLessonClick={handleLessonClick}
          />
        </div>

        {/* Video Player Area */}
        <div className="flex-1 bg-dark-primary p-4 overflow-y-auto">
          {activeLesson ? (
            <div className="max-w-4xl mx-auto">
              {/* Video Player */}
              <div className="aspect-video bg-dark-secondary rounded-xl mb-6 flex items-center justify-center">
                <div className="text-center">
                  <div className="text-6xl mb-4">▶️</div>
                  <p className="text-dark-muted">Video content would play here</p>
                  <p className="text-dark-muted text-sm mt-2">
                    Duration: {activeLesson?.DurationMinutes} minutes
                  </p>
                </div>
              </div>

              {/* Lesson Info */}
              <div className="card">
                <div className="flex items-start justify-between mb-4">
                  <div>
                    <h2 className="text-2xl font-bold text-dark-text mb-2">
                      {activeLesson?.LessonTitle}
                    </h2>
                    <p className="text-dark-muted">
                      Lesson {activeLesson?.LessonNumber} • {activeLesson?.DurationMinutes} minutes
                    </p>
                  </div>
                  <div className="flex items-center gap-2">
                    <span
                      className={`px-3 py-1 rounded-full text-xs font-medium ${
                        getLessonStatus(activeLesson?.LessonID) === 'Completed'
                          ? 'bg-green-500/20 text-green-400'
                          : getLessonStatus(activeLesson?.LessonID) === 'In Progress'
                          ? 'bg-yellow-500/20 text-yellow-400'
                          : 'bg-dark-accent text-dark-muted'
                      }`}
                    >
                      {getLessonStatus(activeLesson?.LessonID)}
                    </span>
                  </div>
                </div>

                {/* Lesson Description */}
                <div className="prose prose-invert max-w-none mb-6">
                  <p className="text-dark-text">
                    This lesson covers important concepts related to {course?.Title}. 
                    Watch the video content and complete any exercises to mark this lesson as complete.
                  </p>
                </div>

                {/* Navigation Buttons */}
                <div className="flex justify-between items-center pt-4 border-t border-dark-accent">
                  <button
                    onClick={() => {
                      const currentIndex = lessons.findIndex(l => l.LessonID === activeLesson?.LessonID);
                      if (currentIndex > 0) {
                        handleLessonClick(lessons[currentIndex - 1]);
                      }
                    }}
                    disabled={lessons.findIndex(l => l.LessonID === activeLesson?.LessonID) === 0}
                    className="btn-secondary disabled:opacity-50 text-sm"
                  >
                    ← Previous Lesson
                  </button>

                  {getLessonStatus(activeLesson?.LessonID) !== 'Completed' && (
                    <button
                      onClick={handleMarkComplete}
                      className="btn-primary text-sm"
                    >
                      Mark as Complete ✓
                    </button>
                  )}

                  <button
                    onClick={() => {
                      const currentIndex = lessons.findIndex(l => l.LessonID === activeLesson?.LessonID);
                      if (currentIndex < lessons.length - 1) {
                        handleLessonClick(lessons[currentIndex + 1]);
                      }
                    }}
                    disabled={lessons.findIndex(l => l.LessonID === activeLesson?.LessonID) === lessons.length - 1}
                    className="btn-secondary disabled:opacity-50 text-sm"
                  >
                    Next Lesson →
                  </button>
                </div>
              </div>
            </div>
          ) : (
            <div className="flex items-center justify-center h-full">
              <p className="text-dark-muted">No lessons available</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default CourseViewer;

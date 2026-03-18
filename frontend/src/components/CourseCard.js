import React from 'react';
import { Link } from 'react-router-dom';
import clsx from 'clsx';

const CourseCard = ({ course, showProgress = false, progress = null, enrolled = false }) => {
  const levelColors = {
    'Beginner': 'bg-green-500/20 text-green-400 border-green-500/30',
    'Intermediate': 'bg-yellow-500/20 text-yellow-400 border-yellow-500/30',
    'Advanced': 'bg-red-500/20 text-red-400 border-red-500/30',
  };

  return (
    <div className="card hover-lift group">
      <div className="relative">
        {/* Course Image Placeholder */}
        <div className="w-full h-40 bg-gradient-to-br from-primary-500/20 to-primary-600/20 rounded-lg mb-4 flex items-center justify-center">
          <div className="text-6xl">📚</div>
        </div>

        {/* Level Badge */}
        <span className={clsx(
          'absolute top-2 right-2 px-3 py-1 rounded-full text-xs font-medium border',
          levelColors[course.Level] || levelColors['Beginner']
        )}>
          {course.Level}
        </span>
      </div>

      <div className="space-y-3">
        <h3 className="text-lg font-semibold text-dark-text group-hover:text-primary-500 transition-colors">
          {course.Title}
        </h3>

        <p className="text-dark-muted text-sm line-clamp-2">
          {course.Description || 'No description available'}
        </p>

        <div className="flex items-center justify-between text-sm text-dark-muted">
          <span>Instructor: {course.InstructorName || 'Unknown'}</span>
          <span>{course.ModuleCount || 0} modules</span>
        </div>

        {showProgress && progress && (
          <div className="space-y-2">
            <div className="flex items-center justify-between text-sm">
              <span className="text-dark-muted">Progress</span>
              <span className="text-primary-400 font-medium">{progress.progress_percentage}%</span>
            </div>
            <div className="progress-bar">
              <div
                className="progress-fill"
                style={{ width: `${progress.progress_percentage}%` }}
              />
            </div>
            <p className="text-dark-muted text-xs">
              {progress.completed_lessons} of {progress.total_lessons} lessons completed
            </p>
          </div>
        )}

        <div className="flex items-center justify-between pt-2">
          <span className="text-dark-muted text-xs">
            {course.EnrollmentCount || 0} students enrolled
          </span>

          {enrolled ? (
            <Link
              to={`/course/${course.CourseID}`}
              className="btn-primary text-sm"
            >
              Continue Learning
            </Link>
          ) : (
            <Link
              to={`/course/${course.CourseID}`}
              className="btn-secondary text-sm"
            >
              View Details
            </Link>
          )}
        </div>
      </div>
    </div>
  );
};

export default CourseCard;

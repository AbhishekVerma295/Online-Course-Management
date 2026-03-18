import React, { useState } from 'react';
import clsx from 'clsx';

const ModuleList = ({ modules, activeModule, onModuleClick, lessons, progress, onLessonClick, activeLesson }) => {
  const [expandedModules, setExpandedModules] = useState(
    modules.reduce((acc, module) => ({ ...acc, [module.ModuleID]: true }), {})
  );

  const toggleModule = (moduleId) => {
    setExpandedModules(prev => ({
      ...prev,
      [moduleId]: !prev[moduleId]
    }));
  };

  const getLessonProgress = (lessonId) => {
    return progress?.find(p => p.LessonID === lessonId)?.ProgressStatus || 'Not Started';
  };

  const getModuleProgress = (moduleId) => {
    const moduleLessons = lessons?.filter(l => l.ModuleID === moduleId) || [];
    if (moduleLessons.length === 0) return 0;
    
    const completed = moduleLessons.filter(l => getLessonProgress(l.LessonID) === 'Completed').length;
    return Math.round((completed / moduleLessons.length) * 100);
  };

  return (
    <div className="space-y-4">
      {modules.map((module, index) => (
        <div key={module.ModuleID} className="card overflow-hidden">
          {/* Module Header */}
          <button
            onClick={() => toggleModule(module.ModuleID)}
            className="w-full flex items-center justify-between p-4 hover:bg-dark-accent/50 transition-colors"
          >
            <div className="flex items-center space-x-3">
              <span className="text-primary-500 font-bold text-lg">{index + 1}</span>
              <div className="text-left">
                <h3 className="font-semibold text-dark-text">{module.ModuleTitle}</h3>
                <p className="text-dark-muted text-sm">
                  {module.LessonCount || 0} lessons
                </p>
              </div>
            </div>
            
            <div className="flex items-center space-x-3">
              <div className="w-20">
                <div className="progress-bar h-1">
                  <div
                    className="progress-fill"
                    style={{ width: `${getModuleProgress(module.ModuleID)}%` }}
                  />
                </div>
                <p className="text-xs text-dark-muted mt-1">
                  {getModuleProgress(module.ModuleID)}%
                </p>
              </div>
              
              <svg
                className={clsx(
                  'w-5 h-5 text-dark-muted transition-transform',
                  expandedModules[module.ModuleID] ? 'rotate-180' : ''
                )}
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
              </svg>
            </div>
          </button>

          {/* Lessons List */}
          {expandedModules[module.ModuleID] && (
            <div className="border-t border-dark-accent">
              {lessons
                ?.filter(lesson => lesson.ModuleID === module.ModuleID)
                .map((lesson, lessonIndex) => {
                  const status = getLessonProgress(lesson.LessonID);
                  const isActive = activeLesson?.LessonID === lesson.LessonID;
                  
                  return (
                    <button
                      key={lesson.LessonID}
                      onClick={() => onLessonClick(lesson)}
                      className={clsx(
                        'w-full flex items-center space-x-3 p-3 hover:bg-dark-accent/30 transition-colors border-b border-dark-accent/50 last:border-b-0',
                        isActive ? 'bg-primary-500/10 border-l-4 border-l-primary-500' : 'border-l-4 border-l-transparent'
                      )}
                    >
                      {/* Lesson Status Icon */}
                      <div className={clsx(
                        'w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium',
                        status === 'Completed' ? 'bg-green-500/20 text-green-400' :
                        status === 'In Progress' ? 'bg-yellow-500/20 text-yellow-400' :
                        'bg-dark-accent text-dark-muted'
                      )}>
                        {status === 'Completed' ? '✓' :
                         status === 'In Progress' ? '▶' :
                         lessonIndex + 1}
                      </div>

                      <div className="flex-1 text-left">
                        <p className={clsx(
                          'font-medium',
                          isActive ? 'text-primary-400' : 'text-dark-text'
                        )}>
                          {lesson.LessonTitle}
                        </p>
                        <p className="text-dark-muted text-xs">
                          {lesson.DurationMinutes} min
                        </p>
                      </div>

                      {status === 'Completed' && (
                        <span className="text-green-400 text-xs">Completed</span>
                      )}
                    </button>
                  );
                })}
            </div>
          )}
        </div>
      ))}
    </div>
  );
};

export default ModuleList;

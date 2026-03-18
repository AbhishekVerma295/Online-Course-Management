from .students import router as student_router
from .instructors import router as instructor_router
from .courses import router as course_router
from .modules import router as module_router
from .lessons import router as lesson_router
from .enrollments import router as enrollment_router
from .progress import router as progress_router
from .certificates import router as certificate_router

__all__ = [
    'student_router',
    'instructor_router', 
    'course_router',
    'module_router',
    'lesson_router',
    'enrollment_router',
    'progress_router',
    'certificate_router'
]

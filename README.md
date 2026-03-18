# Online Learning Management System

A comprehensive, full-stack Learning Management System (LMS) built with FastAPI, React, and MySQL.

## Project Structure

```
course_platform_project/
├── database/
│   ├── schema.sql          # Complete SQL database schema
│   └── seed_data.sql       # Sample data for testing
├── backend/
│   ├── app.py              # FastAPI main application
│   ├── config.py           # Configuration settings
│   ├── requirements.txt    # Python dependencies
│   ├── models/             # Database models
│   │   ├── database.py     # Database connection
│   │   ├── student.py      # Student model
│   │   ├── instructor.py   # Instructor model
│   │   ├── course.py       # Course model
│   │   ├── module.py       # Module model
│   │   ├── lesson.py       # Lesson model
│   │   ├── enrollment.py   # Enrollment model
│   │   ├── progress.py     # Progress model
│   │   └── certificate.py  # Certificate model
│   ├── routes/             # API routes
│   │   ├── students.py     # Student endpoints
│   │   ├── instructors.py  # Instructor endpoints
│   │   ├── courses.py      # Course endpoints
│   │   ├── modules.py      # Module endpoints
│   │   ├── lessons.py      # Lesson endpoints
│   │   ├── enrollments.py  # Enrollment endpoints
│   │   ├── progress.py     # Progress endpoints
│   │   └── certificates.py # Certificate endpoints
│   └── services/           # Business logic
│       └── auth.py         # Authentication service
└── frontend/
    ├── package.json        # Node.js dependencies
    ├── tailwind.config.js  # Tailwind CSS config
    └── src/
        ├── App.js          # Main React application
        ├── index.js        # React entry point
        ├── index.css       # Global styles (Tailwind)
        ├── components/       # React components
        │   ├── Navbar.js
        │   ├── Sidebar.js
        │   ├── CourseCard.js
        │   ├── ProgressBar.js
        │   ├── ModuleList.js
        │   └── LessonPlayer.js
        ├── pages/          # React pages
        │   ├── Home.js
        │   ├── Login.js
        │   ├── Register.js
        │   ├── Dashboard.js
        │   ├── InstructorDashboard.js
        │   ├── CourseCatalog.js
        │   ├── CourseDetail.js
        │   ├── CourseViewer.js
        │   └── CertificateViewer.js
        └── services/
            └── api.js      # API integration

```

## Technology Stack

### Backend
- **FastAPI** - Modern, fast Python web framework
- **MySQL** - Relational database
- **python-jose** - JWT token authentication
- **passlib** - Password hashing
- **mysql-connector-python** - MySQL database driver
- **pydantic** - Data validation

### Frontend
- **React 18** - Modern React with hooks
- **React Router** - Client-side routing
- **Tailwind CSS** - Utility-first CSS framework
- **Axios** - HTTP client
- **Headless UI** - Accessible UI components

## Entity-Relationship Diagram

The system implements the following entities and relationships:

### Entities
- **Student** - Learners who enroll in courses
- **Instructor** - Teachers who create and manage courses
- **Course** - Learning content with modules and lessons
- **Module** - Sections of a course
- **Lesson** - Individual learning units
- **Enrollment** - Student course registrations
- **Progress** - Student learning progress tracking
- **Certificate** - Course completion certificates

### Relationships
- Student → Enrollment → Course (Many-to-Many)
- Instructor → Course (One-to-Many)
- Course → Module (One-to-Many)
- Module → Lesson (One-to-Many)
- Student → Progress → Lesson (Many-to-Many)
- Student → Certificate → Course (Many-to-Many)

## API Endpoints

### Authentication
- `POST /students/register` - Register new student
- `POST /students/login` - Student login
- `POST /instructors/register` - Register new instructor
- `POST /instructors/login` - Instructor login

### Students
- `GET /students/profile` - Get student profile
- `PUT /students/profile` - Update student profile

### Instructors
- `GET /instructors/profile` - Get instructor profile
- `PUT /instructors/profile` - Update instructor profile

### Courses
- `GET /courses` - List all courses
- `GET /courses/{id}` - Get course details
- `POST /courses` - Create new course (instructor)
- `PUT /courses/{id}` - Update course (instructor)
- `DELETE /courses/{id}` - Delete course (instructor)

### Enrollments
- `POST /enrollments` - Enroll in course
- `GET /enrollments/student/{student_id}` - Get student enrollments
- `PUT /enrollments/{id}` - Update enrollment status

### Progress
- `POST /progress/student/{student_id}/lesson/{lesson_id}` - Update progress
- `GET /progress/student/{student_id}/course/{course_id}` - Get course progress
- `GET /progress/student/{student_id}/course/{course_id}/summary` - Progress summary

### Certificates
- `GET /certificates/student/{student_id}` - Get student certificates
- `POST /certificates` - Generate certificate

## Installation

### Prerequisites
- Python 3.8+
- Node.js 16+
- MySQL 5.7+
- npm or yarn

### 1. Database Setup

```bash
# Login to MySQL
mysql -u root -p

# Create database
CREATE DATABASE learning_management_system;

# Exit MySQL
exit

# Import schema
cd database
mysql -u root -p learning_management_system < schema.sql

# Import seed data (optional)
mysql -u root -p learning_management_system < seed_data.sql
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment (optional but recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure database connection in config.py
# Edit config.py with your MySQL credentials

# Run the application
python app.py
```

The backend will start on `http://localhost:8000`

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

The frontend will start on `http://localhost:3000`

## Demo Accounts

After importing seed data, you can use these accounts:

### Student Account
- **Email:** john.smith@email.com
- **Password:** password123

### Instructor Account
- **Email:** robert.anderson@university.edu
- **Password:** password123

## Features

### For Students
- Browse course catalog with search and filter
- Enroll in courses
- Track learning progress
- Watch lessons with progress tracking
- Earn certificates upon completion
- Download certificates as PDF
- View enrollment history

### For Instructors
- Create and manage courses
- Add modules and lessons
- View student enrollments
- Track course statistics
- Update course content
- View student progress

### System Features
- JWT-based authentication
- Role-based access control
- Progress tracking per lesson
- Auto-generated certificates
- Responsive dark mode UI
- RESTful API design
- Database normalization
- Input validation
- Error handling

## Database Schema

The database follows 3NF (Third Normal Form) with:
- Primary keys on all tables
- Foreign key constraints
- Proper indexing for performance
- Check constraints for data integrity
- Unique constraints where appropriate

## Security Features

- Password hashing with bcrypt
- JWT token authentication
- CORS configuration
- Input validation with Pydantic
- SQL injection prevention via parameterized queries
- XSS protection via React's built-in features

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is open source and available under the MIT License.

## Support

For issues or questions, please refer to the documentation or create an issue in the repository.

---

**Built with ❤️ for educational purposes**

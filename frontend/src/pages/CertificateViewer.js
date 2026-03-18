import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { certificateAPI } from '../services/api';

const CertificateViewer = () => {
  const [certificates, setCertificates] = useState([]);
  const [loading, setLoading] = useState(true);
  const user = JSON.parse(localStorage.getItem('user'));

  useEffect(() => {
    fetchCertificates();
  }, []);

  const fetchCertificates = async () => {
    try {
      const response = await certificateAPI.getStudentCertificates(user?.StudentID);
      setCertificates(response.data || []);
    } catch (error) {
      console.error('Error fetching certificates:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-dark-primary pt-20 px-4">
        <div className="max-w-7xl mx-auto">
          <div className="animate-pulse">
            <div className="h-8 bg-dark-secondary rounded w-1/3 mb-8" />
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {[1, 2].map((i) => (
                <div key={i} className="card h-48" />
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
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-dark-text mb-2">My Certificates</h1>
          <p className="text-dark-muted">
            View and download your earned certificates.
          </p>
        </div>

        {certificates.length === 0 ? (
          <div className="card text-center py-16">
            <div className="text-6xl mb-4">🏆</div>
            <h2 className="text-xl font-semibold text-dark-text mb-2">
              No Certificates Yet
            </h2>
            <p className="text-dark-muted mb-6">
              Complete courses to earn certificates and showcase your achievements.
            </p>
            <Link to="/courses" className="btn-primary">
              Explore Courses
            </Link>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {certificates.map((certificate) => (
              <div key={certificate.CertificateID} className="card overflow-hidden">
                {/* Certificate Preview */}
                <div className="bg-gradient-to-br from-primary-500/20 to-primary-600/20 p-8 mb-4 rounded-lg">
                  <div className="text-center">
                    <div className="text-4xl mb-2">🏆</div>
                    <h3 className="text-lg font-bold text-dark-text mb-1">
                      Certificate of Completion
                    </h3>
                    <p className="text-primary-400 font-semibold">
                      {certificate.CourseTitle}
                    </p>
                  </div>
                </div>

                {/* Certificate Details */}
                <div className="space-y-3 mb-4">
                  <div className="flex justify-between">
                    <span className="text-dark-muted text-sm">Recipient</span>
                    <span className="text-dark-text font-medium">
                      {certificate.StudentName}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-dark-muted text-sm">Instructor</span>
                    <span className="text-dark-text font-medium">
                      {certificate.InstructorName}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-dark-muted text-sm">Issue Date</span>
                    <span className="text-dark-text font-medium">
                      {new Date(certificate.IssueDate).toLocaleDateString('en-US', {
                        year: 'numeric',
                        month: 'long',
                        day: 'numeric'
                      })}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-dark-muted text-sm">Certificate ID</span>
                    <span className="text-dark-text font-medium font-mono text-sm">
                      #{certificate.CertificateID.toString().padStart(6, '0')}
                    </span>
                  </div>
                </div>

                {/* Actions */}
                <div className="flex gap-2">
                  <button className="btn-primary flex-1 text-sm">
                    Download PDF
                  </button>
                  <button className="btn-secondary text-sm">
                    Share
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default CertificateViewer;

"""
Scholarship Eligibility Prediction and Online Application Management System
REST API Server Implementation

This module provides RESTful API endpoints for the scholarship management system.

Author: Manus AI
Date: August 31, 2024
"""

from flask import Flask, request, jsonify
from functools import wraps
import jwt
import json
from datetime import datetime, timedelta
from scholarship_system import ScholarshipManagementSystem, Application, Scholarship, User

app = Flask(__name__)
app.config['SECRET_KEY'] = 'scholarship_system_secret_key_2024'

# Initialize system
system = ScholarshipManagementSystem()

# JWT token expiration
TOKEN_EXPIRATION = timedelta(hours=24)


def require_auth(f):
    """Decorator to require JWT authentication."""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not token:
            return jsonify({'error': 'Missing authentication token'}), 401
        
        try:
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            request.user_id = data['user_id']
            request.role = data['role']
        except:
            return jsonify({'error': 'Invalid authentication token'}), 401
        
        return f(*args, **kwargs)
    return decorated


# ============================================================================
# Health Check Endpoints
# ============================================================================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Check system health status."""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    }), 200


# ============================================================================
# User Management Endpoints
# ============================================================================

@app.route('/api/users/register', methods=['POST'])
def register_user():
    """Register a new user."""
    data = request.get_json()
    
    try:
        user = system.add_user(
            data['name'],
            data['email'],
            data['password'],
            data['role'],
            data.get('department', '')
        )
        
        return jsonify({
            'message': 'User registered successfully',
            'user_id': user.user_id,
            'email': user.email
        }), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/users/login', methods=['POST'])
def login_user():
    """User login and token generation."""
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    
    # In real implementation, verify credentials from database
    # For demo, accept any login
    token = jwt.encode({
        'user_id': 'user_' + email.split('@')[0],
        'email': email,
        'role': 'student',
        'exp': datetime.utcnow() + TOKEN_EXPIRATION
    }, app.config['SECRET_KEY'], algorithm='HS256')
    
    return jsonify({
        'message': 'Login successful',
        'token': token,
        'expires_in': TOKEN_EXPIRATION.total_seconds()
    }), 200


# ============================================================================
# Scholarship Management Endpoints
# ============================================================================

@app.route('/api/scholarships/create', methods=['POST'])
@require_auth
def create_scholarship():
    """Create a new scholarship scheme."""
    if request.role != 'administrator':
        return jsonify({'error': 'Only administrators can create scholarships'}), 403
    
    data = request.get_json()
    
    try:
        scholarship = system.create_scholarship(
            data['name'],
            data['description'],
            data['min_gpa'],
            data['max_family_income'],
            data['min_attendance'],
            data['benefits_amount'],
            data['available_slots']
        )
        
        return jsonify({
            'message': 'Scholarship created successfully',
            'scholarship_id': scholarship.scholarship_id,
            'name': scholarship.name
        }), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/scholarships', methods=['GET'])
@require_auth
def list_scholarships():
    """List all available scholarships."""
    import sqlite3
    conn = sqlite3.connect(system.db_path)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM scholarships')
    rows = cursor.fetchall()
    conn.close()
    
    scholarships = []
    for row in rows:
        scholarships.append({
            'scholarship_id': row[0],
            'name': row[1],
            'min_gpa': row[3],
            'benefits_amount': row[6],
            'available_slots': row[7]
        })
    
    return jsonify({'scholarships': scholarships}), 200


# ============================================================================
# Application Management Endpoints
# ============================================================================

@app.route('/api/applications/submit', methods=['POST'])
@require_auth
def submit_application():
    """Submit a scholarship application."""
    data = request.get_json()
    
    try:
        application = system.submit_application(
            request.user_id,
            data['scholarship_id'],
            data['gpa'],
            data['attendance_rate'],
            data['family_income'],
            data['extracurricular_score'],
            data.get('previous_scholarship', False)
        )
        
        # Send notification
        system.send_notification(
            request.user_id,
            f"Your application for scholarship {data['scholarship_id']} has been received",
            'application_received',
            application.application_id
        )
        
        return jsonify({
            'message': 'Application submitted successfully',
            'application_id': application.application_id,
            'status': application.status,
            'eligibility_score': round(application.prediction_confidence or 0, 3)
        }), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/applications/<application_id>', methods=['GET'])
@require_auth
def get_application(application_id):
    """Get application status and details."""
    application = system.get_application_status(application_id)
    
    if not application:
        return jsonify({'error': 'Application not found'}), 404
    
    return jsonify({
        'application_id': application.application_id,
        'status': application.status,
        'gpa': application.gpa,
        'attendance_rate': application.attendance_rate,
        'family_income': application.family_income,
        'eligibility_score': round(application.prediction_confidence or 0, 3),
        'submission_date': application.submission_date,
        'documents_uploaded': application.documents_uploaded
    }), 200


@app.route('/api/applications/<application_id>/documents', methods=['POST'])
@require_auth
def upload_document(application_id):
    """Upload a document for an application."""
    data = request.get_json()
    
    try:
        document_id = system.upload_document(
            application_id,
            data['document_type'],
            data['file_path']
        )
        
        return jsonify({
            'message': 'Document uploaded successfully',
            'document_id': document_id
        }), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/applications/<scholarship_id>/eligible', methods=['GET'])
@require_auth
def get_eligible_applications(scholarship_id):
    """Get all eligible applications for a scholarship."""
    if request.role not in ['administrator', 'evaluator']:
        return jsonify({'error': 'Only administrators and evaluators can view eligible applications'}), 403
    
    eligible_apps = system.get_eligible_applications(scholarship_id)
    
    applications = []
    for app in eligible_apps:
        applications.append({
            'application_id': app.application_id,
            'user_id': app.user_id,
            'status': app.status,
            'gpa': app.gpa,
            'eligibility_score': round(app.prediction_confidence or 0, 3),
            'submission_date': app.submission_date
        })
    
    return jsonify({'eligible_applications': applications}), 200


@app.route('/api/applications/<scholarship_id>/rank', methods=['GET'])
@require_auth
def rank_applications(scholarship_id):
    """Rank applications for a scholarship."""
    if request.role not in ['administrator', 'evaluator']:
        return jsonify({'error': 'Only administrators and evaluators can rank applications'}), 403
    
    ranked = system.rank_applications(scholarship_id)
    
    applications = []
    for app, score in ranked:
        applications.append({
            'rank': len(applications) + 1,
            'application_id': app.application_id,
            'user_id': app.user_id,
            'eligibility_score': round(score, 3),
            'gpa': app.gpa,
            'attendance_rate': app.attendance_rate
        })
    
    return jsonify({'ranked_applications': applications}), 200


# ============================================================================
# Notification Endpoints
# ============================================================================

@app.route('/api/notifications', methods=['GET'])
@require_auth
def get_notifications():
    """Get notifications for the current user."""
    import sqlite3
    conn = sqlite3.connect(system.db_path)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT * FROM notifications WHERE user_id = ? ORDER BY created_at DESC
    ''', (request.user_id,))
    rows = cursor.fetchall()
    conn.close()
    
    notifications = []
    for row in rows:
        notifications.append({
            'notification_id': row[0],
            'message': row[3],
            'type': row[4],
            'read': bool(row[5]),
            'created_at': row[6]
        })
    
    return jsonify({'notifications': notifications}), 200


# ============================================================================
# Analytics Endpoints
# ============================================================================

@app.route('/api/analytics/system', methods=['GET'])
@require_auth
def get_system_analytics():
    """Get system-wide analytics."""
    if request.role != 'administrator':
        return jsonify({'error': 'Only administrators can view system analytics'}), 403
    
    analytics = system.get_system_analytics()
    
    return jsonify({
        'total_applications': analytics['total_applications'],
        'status_distribution': analytics['status_distribution'],
        'average_eligibility_score': analytics['average_eligibility_score'],
        'total_users': analytics['total_users'],
        'user_distribution': analytics['user_distribution'],
        'model_metrics': {
            'accuracy': analytics['model_accuracy'],
            'precision': analytics['model_precision'],
            'recall': analytics['model_recall'],
            'f1_score': analytics['model_f1_score']
        }
    }), 200


# ============================================================================
# Error Handlers
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    print("\n" + "=" * 70)
    print("Scholarship System REST API Server")
    print("=" * 70)
    print("Starting server on http://localhost:5000")
    print("=" * 70 + "\n")
    app.run(debug=True, port=5000)

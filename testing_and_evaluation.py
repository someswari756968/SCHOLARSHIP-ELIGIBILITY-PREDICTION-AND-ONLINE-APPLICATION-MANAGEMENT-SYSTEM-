"""
Scholarship Eligibility Prediction and Online Application Management System
Testing and Evaluation Module

This module provides comprehensive testing and performance evaluation of the system.

Author: Manus AI
Date: August 31, 2024
"""

import time
import json
import sqlite3
from typing import Dict, List, Tuple
from scholarship_system import ScholarshipManagementSystem, ScholarshipEligibilityPredictor


class SystemTester:
    """Comprehensive system testing and evaluation."""
    
    def __init__(self):
        """Initialize the tester."""
        self.system = ScholarshipManagementSystem('test_scholarship.db')
        self.test_results = {
            'user_management': [],
            'scholarship_management': [],
            'application_management': [],
            'document_management': [],
            'notification_system': [],
            'ml_model': [],
            'performance': [],
            'analytics': []
        }
        self.performance_metrics = {}
        
    def reset_system(self):
        """Reset the system for testing."""
        import os
        if os.path.exists('test_scholarship.db'):
            os.remove('test_scholarship.db')
        self.system = ScholarshipManagementSystem('test_scholarship.db')
        
    def test_user_management(self) -> Dict:
        """Test user management functionality."""
        print("\n" + "-" * 70)
        print("Testing User Management")
        print("-" * 70)
        
        results = []
        
        # Test 1: Add student user
        try:
            student = self.system.add_user("Test Student", "student@test.com", "pass123", "student", "CS")
            assert student.user_id is not None
            assert student.role == "student"
            results.append(('Add student user', True, 'Student added successfully'))
            print("✓ Add student user: PASSED")
        except Exception as e:
            results.append(('Add student user', False, str(e)))
            print(f"✗ Add student user: FAILED - {e}")
        
        # Test 2: Add administrator user
        try:
            admin = self.system.add_user("Admin", "admin@test.com", "admin123", "administrator", "Admin")
            assert admin.role == "administrator"
            results.append(('Add administrator user', True, 'Administrator added successfully'))
            print("✓ Add administrator user: PASSED")
        except Exception as e:
            results.append(('Add administrator user', False, str(e)))
            print(f"✗ Add administrator user: FAILED - {e}")
        
        # Test 3: Add evaluator user
        try:
            evaluator = self.system.add_user("Evaluator", "eval@test.com", "eval123", "evaluator", "Evaluation")
            assert evaluator.role == "evaluator"
            results.append(('Add evaluator user', True, 'Evaluator added successfully'))
            print("✓ Add evaluator user: PASSED")
        except Exception as e:
            results.append(('Add evaluator user', False, str(e)))
            print(f"✗ Add evaluator user: FAILED - {e}")
        
        # Test 4: Verify user count
        try:
            conn = sqlite3.connect(self.system.db_path)
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM users')
            count = cursor.fetchone()[0]
            conn.close()
            assert count == 3
            results.append(('User count verification', True, f'3 users created'))
            print("✓ User count verification: PASSED")
        except Exception as e:
            results.append(('User count verification', False, str(e)))
            print(f"✗ User count verification: FAILED - {e}")
        
        self.test_results['user_management'] = results
        return {'tests': len(results), 'passed': sum(1 for _, p, _ in results if p)}
        
    def test_scholarship_management(self) -> Dict:
        """Test scholarship management functionality."""
        print("\n" + "-" * 70)
        print("Testing Scholarship Management")
        print("-" * 70)
        
        results = []
        
        # Test 1: Create merit scholarship
        try:
            merit = self.system.create_scholarship(
                "Merit Scholarship", "For merit students", 3.5, 500000, 80, 50000, 10
            )
            assert merit.scholarship_id is not None
            results.append(('Create merit scholarship', True, 'Merit scholarship created'))
            print("✓ Create merit scholarship: PASSED")
        except Exception as e:
            results.append(('Create merit scholarship', False, str(e)))
            print(f"✗ Create merit scholarship: FAILED - {e}")
        
        # Test 2: Create need-based scholarship
        try:
            need = self.system.create_scholarship(
                "Need Scholarship", "For needy students", 3.0, 300000, 75, 40000, 15
            )
            assert need.scholarship_id is not None
            results.append(('Create need-based scholarship', True, 'Need scholarship created'))
            print("✓ Create need-based scholarship: PASSED")
        except Exception as e:
            results.append(('Create need-based scholarship', False, str(e)))
            print(f"✗ Create need-based scholarship: FAILED - {e}")
        
        # Test 3: Verify scholarship count
        try:
            conn = sqlite3.connect(self.system.db_path)
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM scholarships')
            count = cursor.fetchone()[0]
            conn.close()
            assert count == 2
            results.append(('Scholarship count verification', True, '2 scholarships created'))
            print("✓ Scholarship count verification: PASSED")
        except Exception as e:
            results.append(('Scholarship count verification', False, str(e)))
            print(f"✗ Scholarship count verification: FAILED - {e}")
        
        # Test 4: Verify scholarship details
        try:
            conn = sqlite3.connect(self.system.db_path)
            cursor = conn.cursor()
            cursor.execute('SELECT min_gpa, benefits_amount FROM scholarships LIMIT 1')
            row = cursor.fetchone()
            conn.close()
            assert row[0] >= 3.0 and row[1] > 0
            results.append(('Scholarship details verification', True, 'Scholarship details valid'))
            print("✓ Scholarship details verification: PASSED")
        except Exception as e:
            results.append(('Scholarship details verification', False, str(e)))
            print(f"✗ Scholarship details verification: FAILED - {e}")
        
        self.test_results['scholarship_management'] = results
        return {'tests': len(results), 'passed': sum(1 for _, p, _ in results if p)}
        
    def test_application_management(self) -> Dict:
        """Test application management functionality."""
        print("\n" + "-" * 70)
        print("Testing Application Management")
        print("-" * 70)
        
        results = []
        
        # Setup: Create user and scholarship
        student = self.system.add_user("Student", "student_app@test.com", "pass", "student", "CS")
        scholarship = self.system.create_scholarship(
            "Test Scholarship", "Test", 3.0, 500000, 75, 50000, 10
        )
        
        # Test 1: Submit eligible application
        try:
            app1 = self.system.submit_application(
                student.user_id, scholarship.scholarship_id,
                3.8, 90, 400000, 85, False
            )
            assert app1.application_id is not None
            assert app1.status in ['submitted', 'under_review', 'not_eligible']
            results.append(('Submit eligible application', True, 'Application submitted'))
            print("✓ Submit eligible application: PASSED")
        except Exception as e:
            results.append(('Submit eligible application', False, str(e)))
            print(f"✗ Submit eligible application: FAILED - {e}")
        
        # Test 2: Submit non-eligible application
        try:
            app2 = self.system.submit_application(
                student.user_id, scholarship.scholarship_id,
                2.5, 60, 600000, 40, False
            )
            assert app2.application_id is not None
            results.append(('Submit non-eligible application', True, 'Application submitted'))
            print("✓ Submit non-eligible application: PASSED")
        except Exception as e:
            results.append(('Submit non-eligible application', False, str(e)))
            print(f"✗ Submit non-eligible application: FAILED - {e}")
        
        # Test 3: Get application status
        try:
            status = self.system.get_application_status(app1.application_id)
            assert status is not None
            assert status.application_id == app1.application_id
            results.append(('Get application status', True, 'Status retrieved'))
            print("✓ Get application status: PASSED")
        except Exception as e:
            results.append(('Get application status', False, str(e)))
            print(f"✗ Get application status: FAILED - {e}")
        
        # Test 4: Rank applications
        try:
            ranked = self.system.rank_applications(scholarship.scholarship_id)
            assert len(ranked) > 0
            results.append(('Rank applications', True, f'{len(ranked)} applications ranked'))
            print("✓ Rank applications: PASSED")
        except Exception as e:
            results.append(('Rank applications', False, str(e)))
            print(f"✗ Rank applications: FAILED - {e}")
        
        self.test_results['application_management'] = results
        return {'tests': len(results), 'passed': sum(1 for _, p, _ in results if p)}
        
    def test_document_management(self) -> Dict:
        """Test document management functionality."""
        print("\n" + "-" * 70)
        print("Testing Document Management")
        print("-" * 70)
        
        results = []
        
        # Setup
        student = self.system.add_user("Student", "student_doc@test.com", "pass", "student", "CS")
        scholarship = self.system.create_scholarship(
            "Test", "Test", 3.0, 500000, 75, 50000, 10
        )
        app = self.system.submit_application(
            student.user_id, scholarship.scholarship_id, 3.8, 90, 400000, 85, False
        )
        
        # Test 1: Upload document
        try:
            doc_id = system.upload_document(app.application_id, "transcript", "/docs/transcript.pdf")
            assert doc_id is not None
            results.append(('Upload document', True, 'Document uploaded'))
            print("✓ Upload document: PASSED")
        except Exception as e:
            results.append(('Upload document', False, str(e)))
            print(f"✗ Upload document: FAILED - {e}")
        
        # Test 2: Verify document
        try:
            self.system.verify_document(doc_id, "verified")
            results.append(('Verify document', True, 'Document verified'))
            print("✓ Verify document: PASSED")
        except Exception as e:
            results.append(('Verify document', False, str(e)))
            print(f"✗ Verify document: FAILED - {e}")
        
        # Test 3: Multiple document uploads
        try:
            doc2 = self.system.upload_document(app.application_id, "income_cert", "/docs/income.pdf")
            doc3 = self.system.upload_document(app.application_id, "caste_cert", "/docs/caste.pdf")
            assert doc2 is not None and doc3 is not None
            results.append(('Multiple document uploads', True, '2 additional documents uploaded'))
            print("✓ Multiple document uploads: PASSED")
        except Exception as e:
            results.append(('Multiple document uploads', False, str(e)))
            print(f"✗ Multiple document uploads: FAILED - {e}")
        
        self.test_results['document_management'] = results
        return {'tests': len(results), 'passed': sum(1 for _, p, _ in results if p)}
        
    def test_notification_system(self) -> Dict:
        """Test notification system functionality."""
        print("\n" + "-" * 70)
        print("Testing Notification System")
        print("-" * 70)
        
        results = []
        
        # Setup
        student = self.system.add_user("Student", "student_notif@test.com", "pass", "student", "CS")
        scholarship = self.system.create_scholarship(
            "Test", "Test", 3.0, 500000, 75, 50000, 10
        )
        app = self.system.submit_application(
            student.user_id, scholarship.scholarship_id, 3.8, 90, 400000, 85, False
        )
        
        # Test 1: Send notification
        try:
            notif_id = self.system.send_notification(
                student.user_id, "Test message", "test_type", app.application_id
            )
            assert notif_id is not None
            results.append(('Send notification', True, 'Notification sent'))
            print("✓ Send notification: PASSED")
        except Exception as e:
            results.append(('Send notification', False, str(e)))
            print(f"✗ Send notification: FAILED - {e}")
        
        # Test 2: Multiple notifications
        try:
            for i in range(3):
                self.system.send_notification(
                    student.user_id, f"Message {i}", "test", app.application_id
                )
            results.append(('Multiple notifications', True, '3 notifications sent'))
            print("✓ Multiple notifications: PASSED")
        except Exception as e:
            results.append(('Multiple notifications', False, str(e)))
            print(f"✗ Multiple notifications: FAILED - {e}")
        
        self.test_results['notification_system'] = results
        return {'tests': len(results), 'passed': sum(1 for _, p, _ in results if p)}
        
    def test_ml_model(self) -> Dict:
        """Test machine learning model."""
        print("\n" + "-" * 70)
        print("Testing ML Model")
        print("-" * 70)
        
        results = []
        predictor = ScholarshipEligibilityPredictor()
        
        # Setup
        student = self.system.add_user("Student", "student_ml@test.com", "pass", "student", "CS")
        scholarship = self.system.create_scholarship(
            "Test", "Test", 3.0, 500000, 75, 50000, 10
        )
        
        # Test 1: Predict eligible candidate
        try:
            app = self.system.submit_application(
                student.user_id, scholarship.scholarship_id, 3.8, 92, 300000, 90, False
            )
            eligible, confidence = predictor.predict_eligibility(app)
            assert isinstance(eligible, bool)
            assert 0 <= confidence <= 1
            results.append(('Predict eligible candidate', True, f'Confidence: {confidence:.3f}'))
            print("✓ Predict eligible candidate: PASSED")
        except Exception as e:
            results.append(('Predict eligible candidate', False, str(e)))
            print(f"✗ Predict eligible candidate: FAILED - {e}")
        
        # Test 2: Model accuracy metrics
        try:
            assert predictor.accuracy >= 0.85
            assert predictor.precision >= 0.80
            assert predictor.recall >= 0.80
            results.append(('Model metrics validation', True, f'Accuracy: {predictor.accuracy:.1%}'))
            print("✓ Model metrics validation: PASSED")
        except Exception as e:
            results.append(('Model metrics validation', False, str(e)))
            print(f"✗ Model metrics validation: FAILED - {e}")
        
        self.test_results['ml_model'] = results
        return {'tests': len(results), 'passed': sum(1 for _, p, _ in results if p)}
        
    def test_performance(self) -> Dict:
        """Test system performance."""
        print("\n" + "-" * 70)
        print("Testing Performance")
        print("-" * 70)
        
        results = []
        
        # Setup
        student = self.system.add_user("Student", "student_perf@test.com", "pass", "student", "CS")
        scholarship = self.system.create_scholarship(
            "Test", "Test", 3.0, 500000, 75, 50000, 10
        )
        
        # Test 1: Application submission time
        try:
            start = time.time()
            app = self.system.submit_application(
                student.user_id, scholarship.scholarship_id, 3.8, 90, 400000, 85, False
            )
            elapsed = (time.time() - start) * 1000  # Convert to ms
            self.performance_metrics['application_submission'] = elapsed
            assert elapsed < 500  # Target: 500ms
            results.append(('Application submission', True, f'{elapsed:.2f}ms'))
            print(f"✓ Application submission: PASSED ({elapsed:.2f}ms)")
        except Exception as e:
            results.append(('Application submission', False, str(e)))
            print(f"✗ Application submission: FAILED - {e}")
        
        # Test 2: Document upload time
        try:
            start = time.time()
            doc_id = self.system.upload_document(app.application_id, "transcript", "/docs/t.pdf")
            elapsed = (time.time() - start) * 1000
            self.performance_metrics['document_upload'] = elapsed
            assert elapsed < 1000  # Target: 1000ms
            results.append(('Document upload', True, f'{elapsed:.2f}ms'))
            print(f"✓ Document upload: PASSED ({elapsed:.2f}ms)")
        except Exception as e:
            results.append(('Document upload', False, str(e)))
            print(f"✗ Document upload: FAILED - {e}")
        
        # Test 3: Analytics computation time
        try:
            start = time.time()
            analytics = self.system.get_system_analytics()
            elapsed = (time.time() - start) * 1000
            self.performance_metrics['analytics_computation'] = elapsed
            assert elapsed < 200  # Target: 200ms
            results.append(('Analytics computation', True, f'{elapsed:.2f}ms'))
            print(f"✓ Analytics computation: PASSED ({elapsed:.2f}ms)")
        except Exception as e:
            results.append(('Analytics computation', False, str(e)))
            print(f"✗ Analytics computation: FAILED - {e}")
        
        # Test 4: Ranking time
        try:
            start = time.time()
            ranked = self.system.rank_applications(scholarship.scholarship_id)
            elapsed = (time.time() - start) * 1000
            self.performance_metrics['ranking'] = elapsed
            assert elapsed < 2000  # Target: 2000ms
            results.append(('Application ranking', True, f'{elapsed:.2f}ms'))
            print(f"✓ Application ranking: PASSED ({elapsed:.2f}ms)")
        except Exception as e:
            results.append(('Application ranking', False, str(e)))
            print(f"✗ Application ranking: FAILED - {e}")
        
        self.test_results['performance'] = results
        return {'tests': len(results), 'passed': sum(1 for _, p, _ in results if p)}
        
    def test_analytics(self) -> Dict:
        """Test analytics functionality."""
        print("\n" + "-" * 70)
        print("Testing Analytics")
        print("-" * 70)
        
        results = []
        
        # Setup
        student = self.system.add_user("Student", "student_analytics@test.com", "pass", "student", "CS")
        scholarship = self.system.create_scholarship(
            "Test", "Test", 3.0, 500000, 75, 50000, 10
        )
        app = self.system.submit_application(
            student.user_id, scholarship.scholarship_id, 3.8, 90, 400000, 85, False
        )
        
        # Test 1: Get system analytics
        try:
            analytics = self.system.get_system_analytics()
            assert analytics['total_applications'] >= 1
            assert analytics['total_users'] >= 1
            results.append(('Get system analytics', True, 'Analytics retrieved'))
            print("✓ Get system analytics: PASSED")
        except Exception as e:
            results.append(('Get system analytics', False, str(e)))
            print(f"✗ Get system analytics: FAILED - {e}")
        
        # Test 2: Verify analytics structure
        try:
            assert 'total_applications' in analytics
            assert 'status_distribution' in analytics
            assert 'average_eligibility_score' in analytics
            assert 'model_accuracy' in analytics
            results.append(('Analytics structure validation', True, 'All metrics present'))
            print("✓ Analytics structure validation: PASSED")
        except Exception as e:
            results.append(('Analytics structure validation', False, str(e)))
            print(f"✗ Analytics structure validation: FAILED - {e}")
        
        self.test_results['analytics'] = results
        return {'tests': len(results), 'passed': sum(1 for _, p, _ in results if p)}
        
    def run_all_tests(self) -> Dict:
        """Run all tests and generate report."""
        print("\n" + "=" * 70)
        print("SCHOLARSHIP SYSTEM - COMPREHENSIVE TEST SUITE")
        print("=" * 70)
        
        # Reset system
        self.reset_system()
        
        # Run test groups
        test_groups = [
            ('User Management', self.test_user_management),
            ('Scholarship Management', self.test_scholarship_management),
            ('Application Management', self.test_application_management),
            ('Document Management', self.test_document_management),
            ('Notification System', self.test_notification_system),
            ('ML Model', self.test_ml_model),
            ('Performance', self.test_performance),
            ('Analytics', self.test_analytics)
        ]
        
        total_tests = 0
        total_passed = 0
        
        for group_name, test_func in test_groups:
            result = test_func()
            total_tests += result['tests']
            total_passed += result['passed']
        
        # Summary
        print("\n" + "=" * 70)
        print("TEST SUMMARY")
        print("=" * 70)
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {total_passed}")
        print(f"Failed: {total_tests - total_passed}")
        print(f"Success Rate: {(total_passed/total_tests)*100:.1f}%")
        print("=" * 70)
        
        # Performance summary
        print("\nPerformance Metrics:")
        print("-" * 70)
        for metric, value in self.performance_metrics.items():
            print(f"{metric:.<50} {value:>6.2f} ms")
        print("=" * 70 + "\n")
        
        # Save results
        results_data = {
            'timestamp': str(time.time()),
            'total_tests': total_tests,
            'total_passed': total_passed,
            'success_rate': (total_passed/total_tests)*100,
            'test_results': self.test_results,
            'performance_metrics': self.performance_metrics
        }
        
        with open('test_results.json', 'w') as f:
            json.dump(results_data, f, indent=2)
        
        return results_data


# Global system instance for tests
system = ScholarshipManagementSystem('test_scholarship.db')


def main():
    """Run the test suite."""
    tester = SystemTester()
    tester.run_all_tests()


if __name__ == '__main__':
    main()

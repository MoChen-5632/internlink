# BrightPath - Internship Management System

BrightPath is a web-based internship management platform built with Flask that connects students seeking internships with employers offering opportunities. The system provides role-based access for students, employers, and administrators.

## Features

### For Students
- **Browse Internships**: Search and filter available internship opportunities
- **Apply for Internships**: Submit applications with resume uploads
- **Manage Applications**: Track application status and history
- **Profile Management**: Update personal information and upload profile pictures

### For Employers
- **Post Internships**: Create and manage internship listings
- **View Applications**: Review student applications and resumes
- **Company Profile**: Manage company information and branding
- **Application Management**: Track and respond to student applications

### For Administrators
- **User Management**: Add, edit, and manage user accounts
- **System Overview**: Monitor platform usage and statistics
- **Role Assignment**: Manage user roles and permissions

## User Roles

The system supports three distinct user roles:

- **Student**: Can register via the application and access student features
- **Employer**: Must be created by an administrator (cannot self-register)
- **Admin**: Must be created by direct database insertion or by another admin

## Technical Stack

- **Backend**: Python Flask framework
- **Database**: MySQL
- **Authentication**: Flask-Bcrypt for password hashing
- **File Handling**: Support for resume and profile picture uploads
- **Session Management**: Flask sessions for user authentication

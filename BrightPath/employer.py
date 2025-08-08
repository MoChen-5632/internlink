from BrightPath import app
from BrightPath import db
from flask import redirect, render_template, session, url_for, request, flash
from flask_bcrypt import Bcrypt
import os
import time
from werkzeug.utils import secure_filename

# Create bcrypt instance for password hashing
flask_bcrypt = Bcrypt(app)

@app.route('/employer/home')
def employer_home():
     """Staff Homepage endpoint.

     Methods:
     - get: Renders the homepage for the current staff user, or an "Access
          Denied" 403: Forbidden page if the current user has a different role.

     If the user is not logged in, requests will redirect to the login page.
     """
     if 'loggedin' not in session:
          return redirect(url_for('login'))
     elif session['role']!='employer':
          return render_template('access_denied.html'), 403

     return render_template('employer_home.html')

@app.route('/employer/my-internships')
def employer_my_internships():
    """Display internships posted by the current employer's organization."""
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    elif session['role'] != 'employer':
        return render_template('access_denied.html'), 403
    
    user_id = session['user_id']
    
    # Get internships posted by this employer's organization
    query = '''
        SELECT i.internship_id, i.title, i.description, i.location, i.duration, 
               i.category, i.deadline, e.company_name
        FROM internship i
        JOIN employer e ON i.company_id = e.emp_id
        WHERE e.user_id = %s
        ORDER BY i.title
    '''
    
    with db.get_cursor() as cursor:
        cursor.execute(query, (user_id,))
        internships = cursor.fetchall()
    
    return render_template('employer_MyInternship.html', internships=internships)

@app.route('/employer/view-internship/<int:internship_id>')
def employer_view_internship(internship_id):
    """View student applicants for a specific internship."""
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    elif session['role'] != 'employer':
        return render_template('access_denied.html'), 403
    
    user_id = session['user_id']
    
    with db.get_cursor() as cursor:
        # First, verify this internship belongs to the current employer's organization
        internship_check_query = '''
            SELECT i.title, e.company_name
            FROM internship i
            JOIN employer e ON i.company_id = e.emp_id
            WHERE i.internship_id = %s AND e.user_id = %s
        '''
        cursor.execute(internship_check_query, (internship_id, user_id))
        internship_info = cursor.fetchone()
        
        if not internship_info:
            return render_template('access_denied.html'), 403
        
        # Get all applications for this internship with student details
        applications_query = '''
            SELECT s.student_id, u.user_id as student_user_id, u.full_name, s.university, s.course, 
                   a.Coverletter, a.app_resume_path, a.status, a.feedback
            FROM application a
            JOIN student s ON a.student_id = s.student_id
            JOIN user u ON s.user_id = u.user_id
            WHERE a.internship_id = %s
            ORDER BY u.full_name
        '''
        cursor.execute(applications_query, (internship_id,))
        applications = cursor.fetchall()
    
    return render_template('employer_internship_details.html', 
                         internship_id=internship_id,
                         internship_title=internship_info['title'],
                         company_name=internship_info['company_name'],
                         applications=applications)

@app.route('/employer/view-applications')
def employer_view_applications():
    """View all applications for internships posted by the employer's organization with search/filter."""
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    elif session['role'] != 'employer':
        return render_template('access_denied.html'), 403
    
    user_id = session['user_id']
    
    # Get search/filter parameters
    search_name = request.args.get('search_name', '').strip()
    search_title = request.args.get('search_title', '').strip()
    filter_status = request.args.get('filter_status', '')
    
    # Build the query with optional filters
    query = '''
        SELECT s.student_id, u.full_name as applicant_name, s.university, s.course,
               i.internship_id, i.title as internship_title, i.location, i.duration,
               a.Coverletter, a.app_resume_path, a.status, a.feedback,
               e.company_name
        FROM application a
        JOIN student s ON a.student_id = s.student_id
        JOIN user u ON s.user_id = u.user_id
        JOIN internship i ON a.internship_id = i.internship_id
        JOIN employer e ON i.company_id = e.emp_id
        WHERE e.user_id = %s
    '''
    params = [user_id]
    
    # Add search filters
    if search_name:
        query += ' AND u.full_name LIKE %s'
        params.append(f'%{search_name}%')
    
    if search_title:
        query += ' AND i.title LIKE %s'
        params.append(f'%{search_title}%')
    
    if filter_status:
        query += ' AND a.status = %s'
        params.append(filter_status)
    
    query += ' ORDER BY u.full_name, i.title'
    
    with db.get_cursor() as cursor:
        cursor.execute(query, params)
        applications = cursor.fetchall()
        
        # Get employer's company name for display
        cursor.execute('SELECT company_name FROM employer WHERE user_id = %s', (user_id,))
        employer_info = cursor.fetchone()
        company_name = employer_info['company_name'] if employer_info else 'Your Organization'
        
        # Get distinct values for filter dropdowns
        cursor.execute('''
            SELECT DISTINCT a.status
            FROM application a
            JOIN internship i ON a.internship_id = i.internship_id
            JOIN employer e ON i.company_id = e.emp_id
            WHERE e.user_id = %s
            ORDER BY a.status
        ''', (user_id,))
        statuses = [row['status'] for row in cursor.fetchall()]
    
    return render_template('employer_Viewapp.html', 
                         applications=applications,
                         company_name=company_name,
                         search_name=search_name,
                         search_title=search_title,
                         filter_status=filter_status,
                         available_statuses=statuses)

@app.route('/employer/update-status', methods=['POST'])
def employer_update_status():
    """Update application status."""
    if 'loggedin' not in session:
        flash('Please log in to continue.', 'error')
        return redirect(url_for('login'))
    elif session['role'] not in ['employer', 'admin']:
        flash('Access denied.', 'error')
        return render_template('access_denied.html'), 403
    
    new_status = request.form.get('status')
    internship_id = request.form.get('internship_id')
    student_id = request.form.get('student_id')
    
    if not new_status or not internship_id or not student_id:
        flash('Missing required information.', 'error')
        return redirect(url_for('employer_view_internship', internship_id=internship_id))
    
    # Validate status
    valid_statuses = ['pending', 'accepted', 'rejected']
    if new_status not in valid_statuses:
        flash('Invalid status selected.', 'error')
        return redirect(url_for('employer_view_internship', internship_id=internship_id))
    
    user_id = session['user_id']
    
    try:
        with db.get_cursor() as cursor:
            if session['role'] == 'admin':
                # Admin can update any application
                update_query = '''
                    UPDATE application 
                    SET status = %s 
                    WHERE student_id = %s AND internship_id = %s
                '''
                cursor.execute(update_query, (new_status, student_id, internship_id))
            else:
                # Verify this application belongs to an internship from the current employer's organization
                verify_query = '''
                    SELECT a.student_id
                    FROM application a
                    JOIN internship i ON a.internship_id = i.internship_id
                    JOIN employer e ON i.company_id = e.emp_id
                    WHERE a.student_id = %s AND a.internship_id = %s AND e.user_id = %s
                '''
                cursor.execute(verify_query, (student_id, internship_id, user_id))
                if not cursor.fetchone():
                    flash('Access denied - application not found.', 'error')
                    return redirect(url_for('employer_view_internship', internship_id=internship_id))
                
                # Update the application status
                update_query = '''
                    UPDATE application 
                    SET status = %s 
                    WHERE student_id = %s AND internship_id = %s
                '''
                cursor.execute(update_query, (new_status, student_id, internship_id))
            
            if cursor.rowcount > 0:
                flash(f'Application status updated to {new_status}.', 'success')
            else:
                flash('Failed to update application status.', 'error')
                
    except Exception as e:
        flash('An error occurred while updating the status.', 'error')
    
    # Redirect based on user role
    if session['role'] == 'admin':
        return redirect(url_for('admin_view_applications', internship_id=internship_id))
    else:
        return redirect(url_for('employer_view_internship', internship_id=internship_id))

@app.route('/employer/update-feedback', methods=['POST'])
def employer_update_feedback():
    """Update application feedback."""
    if 'loggedin' not in session:
        flash('Please log in to continue.', 'error')
        return redirect(url_for('login'))
    elif session['role'] not in ['employer', 'admin']:
        flash('Access denied.', 'error')
        return render_template('access_denied.html'), 403
    
    new_feedback = request.form.get('feedback', '').strip()
    internship_id = request.form.get('internship_id')
    student_id = request.form.get('student_id')
    
    if not internship_id or not student_id:
        flash('Missing required information.', 'error')
        return redirect(url_for('employer_my_internships'))
    
    user_id = session['user_id']
    
    try:
        with db.get_cursor() as cursor:
            if session['role'] == 'admin':
                # Admin can update any application
                update_query = '''
                    UPDATE application 
                    SET feedback = %s 
                    WHERE student_id = %s AND internship_id = %s
                '''
                cursor.execute(update_query, (new_feedback, student_id, internship_id))
            else:
                # Verify this application belongs to an internship from the current employer's organization
                verify_query = '''
                    SELECT a.student_id
                    FROM application a
                    JOIN internship i ON a.internship_id = i.internship_id
                    JOIN employer e ON i.company_id = e.emp_id
                    WHERE a.student_id = %s AND a.internship_id = %s AND e.user_id = %s
                '''
                cursor.execute(verify_query, (student_id, internship_id, user_id))
                if not cursor.fetchone():
                    flash('Access denied - application not found.', 'error')
                    return redirect(url_for('employer_view_internship', internship_id=internship_id))
                
                # Update the application feedback
                update_query = '''
                    UPDATE application 
                    SET feedback = %s 
                    WHERE student_id = %s AND internship_id = %s
                '''
                cursor.execute(update_query, (new_feedback, student_id, internship_id))
            
            if cursor.rowcount > 0:
                flash('Feedback updated successfully.', 'success')
            else:
                flash('Failed to update feedback.', 'error')
                
    except Exception as e:
        flash('An error occurred while updating the feedback.', 'error')
    
    # Redirect based on user role
    if session['role'] == 'admin':
        return redirect(url_for('admin_view_applications', internship_id=internship_id))
    else:
        return redirect(url_for('employer_view_internship', internship_id=internship_id))



@app.route('/employer/profile')
def employer_profile():
    """Display employer profile."""
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    elif session['role'] != 'employer':
        return render_template('access_denied.html'), 403
    
    user_id = session['user_id']
    
    # Get current profile data
    with db.get_cursor() as cursor:
        query = '''
            SELECT u.user_id, u.username, u.email, u.full_name, u.profile_image,
                   e.company_name, e.company_description, e.website, e.logo_path
            FROM user u
            JOIN employer e ON u.user_id = e.user_id
            WHERE u.user_id = %s
        '''
        cursor.execute(query, (user_id,))
        profile = cursor.fetchone()
        
        if not profile:
            flash('Profile not found.', 'error')
            return redirect(url_for('employer_home'))
    
    return render_template('employer_profile.html', profile=profile)

@app.route('/employer/profile/edit', methods=['POST'])
def employer_edit_profile():
    """Handle profile editing for individual fields."""
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    elif session['role'] != 'employer':
        return render_template('access_denied.html'), 403
    
    user_id = session['user_id']
    field = request.form.get('field')
    value = request.form.get('value', '').strip()
    
    if not field:
        flash('Invalid field.', 'error')
        return redirect(url_for('employer_profile'))
    
    # Validate required fields
    if field in ['full_name', 'company_name'] and not value:
        flash(f'{field.replace("_", " ").title()} is required.', 'error')
        return redirect(url_for('employer_profile'))
    
    try:
        with db.get_cursor() as cursor:
            if field == 'full_name':
                cursor.execute('UPDATE user SET full_name = %s WHERE user_id = %s', (value, user_id))
            elif field == 'company_name':
                cursor.execute('UPDATE employer SET company_name = %s WHERE user_id = %s', (value, user_id))
            elif field == 'website':
                cursor.execute('UPDATE employer SET website = %s WHERE user_id = %s', (value, user_id))
            elif field == 'company_description':
                cursor.execute('UPDATE employer SET company_description = %s WHERE user_id = %s', (value, user_id))
            else:
                flash('Invalid field.', 'error')
                return redirect(url_for('employer_profile'))
            
            flash(f'{field.replace("_", " ").title()} updated successfully!', 'success')
    except Exception as e:
        flash(f'Error updating {field}: {str(e)}', 'error')
    
    return redirect(url_for('employer_profile'))

@app.route('/employer/profile/update-photo', methods=['POST'])
def employer_update_photo():
    """Update employer profile photo."""
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    elif session['role'] != 'employer':
        return render_template('access_denied.html'), 403
    
    user_id = session['user_id']
    profile_image = request.files.get('profile_image')
    
    if not profile_image or not profile_image.filename:
        flash('Please select a photo to upload.', 'error')
        return redirect(url_for('employer_profile'))
    
    allowed_extensions = {'.jpg', '.jpeg', '.png', '.gif'}
    file_ext = os.path.splitext(profile_image.filename)[1].lower()
    
    if file_ext not in allowed_extensions:
        flash('Profile photo must be a JPG, PNG, or GIF image.', 'error')
        return redirect(url_for('employer_profile'))
    
    try:
        # Create uploads directory if it doesn't exist
        current_dir = os.path.dirname(os.path.abspath(__file__))
        uploads_dir = os.path.join(current_dir, 'uploads')
        if not os.path.exists(uploads_dir):
            os.makedirs(uploads_dir)
        
        # Generate unique filename
        timestamp = str(int(time.time()))
        profile_image_filename = f"profile_{user_id}_{timestamp}{file_ext}"
        image_path = os.path.join(uploads_dir, profile_image_filename)
        profile_image.save(image_path)
        
        # Update database
        with db.get_cursor() as cursor:
            cursor.execute('''
                UPDATE user 
                SET profile_image = %s 
                WHERE user_id = %s
            ''', (profile_image_filename, user_id))
            
        flash('Profile photo updated successfully!', 'success')
        
    except Exception as e:
        flash('An error occurred while updating your photo.', 'error')
    
    return redirect(url_for('employer_profile'))

@app.route('/employer/profile/remove-photo', methods=['POST'])
def employer_remove_photo():
    """Remove employer profile photo."""
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    elif session['role'] != 'employer':
        return render_template('access_denied.html'), 403
    
    user_id = session['user_id']
    
    try:
        with db.get_cursor() as cursor:
            cursor.execute('''
                UPDATE user 
                SET profile_image = NULL 
                WHERE user_id = %s
            ''', (user_id,))
            
        flash('Profile photo removed successfully!', 'success')
        
    except Exception as e:
        flash('An error occurred while removing your photo.', 'error')
    
    return redirect(url_for('employer_profile'))

@app.route('/employer/profile/update-details', methods=['POST'])
def employer_update_details():
    """Update employer profile details."""
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    elif session['role'] != 'employer':
        return render_template('access_denied.html'), 403
    
    user_id = session['user_id']
    full_name = request.form.get('full_name', '').strip()
    company_name = request.form.get('company_name', '').strip()
    company_description = request.form.get('company_description', '').strip()
    company_website = request.form.get('company_website', '').strip()
    
    # Validation
    if not full_name:
        flash('Full name is required.', 'error')
        return redirect(url_for('employer_profile'))
    if not company_name:
        flash('Company name is required.', 'error')
        return redirect(url_for('employer_profile'))
    
    try:
        with db.get_cursor() as cursor:
            # Update user table
            cursor.execute('''
                UPDATE user 
                SET full_name = %s 
                WHERE user_id = %s
            ''', (full_name, user_id))
            
            # Update employer table
            cursor.execute('''
                UPDATE employer 
                SET company_name = %s, company_description = %s, website = %s
                WHERE user_id = %s
            ''', (company_name, company_description, company_website, user_id))
            
        flash('Profile details updated successfully!', 'success')
        
    except Exception as e:
        flash('An error occurred while updating your details.', 'error')
    
    return redirect(url_for('employer_profile'))

@app.route('/employer/profile/update-logo', methods=['POST'])
def employer_update_logo():
    """Update company logo."""
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    elif session['role'] != 'employer':
        return render_template('access_denied.html'), 403
    
    user_id = session['user_id']
    company_logo = request.files.get('company_logo')
    
    if not company_logo or not company_logo.filename:
        flash('Please select a logo to upload.', 'error')
        return redirect(url_for('employer_profile'))
    
    allowed_extensions = {'.jpg', '.jpeg', '.png', '.gif'}
    file_ext = os.path.splitext(company_logo.filename)[1].lower()
    
    if file_ext not in allowed_extensions:
        flash('Company logo must be a JPG, PNG, or GIF image.', 'error')
        return redirect(url_for('employer_profile'))
    
    try:
        # Create uploads directory if it doesn't exist
        current_dir = os.path.dirname(os.path.abspath(__file__))
        uploads_dir = os.path.join(current_dir, 'uploads')
        if not os.path.exists(uploads_dir):
            os.makedirs(uploads_dir)
        
        # Generate unique filename
        timestamp = str(int(time.time()))
        company_logo_filename = f"company_logo_{user_id}_{timestamp}{file_ext}"
        logo_path = os.path.join(uploads_dir, company_logo_filename)
        company_logo.save(logo_path)
        
        # Update database
        with db.get_cursor() as cursor:
            cursor.execute('''
                UPDATE employer 
                SET logo_path = %s
                WHERE user_id = %s
            ''', (company_logo_filename, user_id))
            
        flash('Company logo updated successfully!', 'success')
        
    except Exception as e:
        flash('An error occurred while updating the logo.', 'error')
    
    return redirect(url_for('employer_profile'))


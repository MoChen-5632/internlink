from BrightPath import app
from BrightPath import db
from flask import redirect, render_template, session, url_for, request, flash

@app.route('/admin/home')
def admin_home():
     """Admin Homepage endpoint.

     Methods:
     - get: Renders the homepage for the current admin user, or an "Access
          Denied" 403: Forbidden page if the current user has a different role.

     If the user is not logged in, requests will redirect to the login page.
     """
     if 'loggedin' not in session:
          return redirect(url_for('login'))
     elif session['role']!='admin':
          return render_template('access_denied.html'), 403

     return render_template('admin_home.html')

@app.route('/admin/browse-internships')
def admin_browse_internships():
     """Admin Browse Internships endpoint.
     
     Uses the same interface as students to browse internships.
     """
     if 'loggedin' not in session:
          return redirect(url_for('login'))
     elif session['role'] != 'admin':
          return render_template('access_denied.html'), 403
     
     # Get filter parameters from URL
     category_filter = request.args.get('category', '')
     location_filter = request.args.get('location', '')
     duration_filter = request.args.get('duration', '')
     
     # Build SQL query with filters
     query = '''
         SELECT i.internship_id, i.title, i.location, i.duration, i.category, e.company_name
         FROM internship i
         JOIN employer e ON i.company_id = e.emp_id
         WHERE 1=1
     '''
     params = []
     
     if category_filter:
         query += ' AND i.category = %s'
         params.append(category_filter)
     
     if location_filter:
         query += ' AND i.location = %s'
         params.append(location_filter)
     
     if duration_filter:
         query += ' AND i.duration = %s'
         params.append(duration_filter)
     
     query += ' ORDER BY i.title'
     
     with db.get_cursor() as cursor:
         # Get filtered internships
         cursor.execute(query, params)
         internships = cursor.fetchall()
         
         # Get distinct values for filter dropdowns
         cursor.execute('SELECT DISTINCT category FROM internship ORDER BY category')
         categories = [row['category'] for row in cursor.fetchall()]
         
         cursor.execute('SELECT DISTINCT location FROM internship ORDER BY location')
         locations = [row['location'] for row in cursor.fetchall()]
         
         cursor.execute('SELECT DISTINCT duration FROM internship ORDER BY duration')
         durations = [row['duration'] for row in cursor.fetchall()]
     
     return render_template('student_browse.html', 
                          internships=internships,
                          categories=categories,
                          locations=locations,
                          durations=durations,
                          selected_category=category_filter,
                          selected_location=location_filter,
                          selected_duration=duration_filter)

@app.route('/admin/application-status')
def admin_application_status():
     """Admin Application Status endpoint.
     
     Shows all applications in the system for admin oversight.
     """
     if 'loggedin' not in session:
          return redirect(url_for('login'))
     elif session['role'] != 'admin':
          return render_template('access_denied.html'), 403
     
     # Get all applications in the system with student details
     query = '''
         SELECT i.title, a.status, a.feedback, a.Coverletter, a.app_resume_path, 
                emp.company_name, u.full_name as student_name, u.username as student_username
         FROM application a
         JOIN student s ON a.student_id = s.student_id
         JOIN user u ON s.user_id = u.user_id
         JOIN internship i ON a.internship_id = i.internship_id
         JOIN employer emp ON i.company_id = emp.emp_id
         ORDER BY i.title, u.full_name
     '''
     
     with db.get_cursor() as cursor:
         cursor.execute(query)
         applications = cursor.fetchall()
     
     return render_template('student_myapp.html', applications=applications)

@app.route('/admin/view-applications')
def admin_view_applications():
     """Admin View Applications endpoint.
     
     Allows admin to view applications for any internship in the system.
     """
     if 'loggedin' not in session:
          return redirect(url_for('login'))
     elif session['role'] != 'admin':
          return render_template('access_denied.html'), 403
     
     # Get selected internship and search/filter parameters
     selected_internship = request.args.get('internship_id', '')
     search_name = request.args.get('search_name', '').strip()
     search_title = request.args.get('search_title', '').strip()
     filter_status = request.args.get('filter_status', '')
     
     applications = []
     company_name = "All Organizations"
     
     # Get all internships for dropdown
     with db.get_cursor() as cursor:
         cursor.execute('''
             SELECT i.internship_id, i.title, e.company_name
             FROM internship i
             JOIN employer e ON i.company_id = e.emp_id
             ORDER BY e.company_name, i.title
         ''')
         all_internships = cursor.fetchall()
     
     # If an internship is selected, get its applications
     if selected_internship:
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
             WHERE i.internship_id = %s
         '''
         params = [selected_internship]
         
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
         
         query += ' ORDER BY u.full_name'
         
         with db.get_cursor() as cursor:
             cursor.execute(query, params)
             applications = cursor.fetchall()
             
             # Get the selected internship details
             cursor.execute('''
                 SELECT i.title, e.company_name
                 FROM internship i
                 JOIN employer e ON i.company_id = e.emp_id
                 WHERE i.internship_id = %s
             ''', (selected_internship,))
             internship_info = cursor.fetchone()
             if internship_info:
                 company_name = f"{internship_info['company_name']} - {internship_info['title']}"
             
             # Get distinct statuses for the selected internship
             cursor.execute('''
                 SELECT DISTINCT a.status
                 FROM application a
                 WHERE a.internship_id = %s
                 ORDER BY a.status
             ''', (selected_internship,))
             statuses = [row['status'] for row in cursor.fetchall()]
     else:
         # No internship selected, get all available statuses
         with db.get_cursor() as cursor:
             cursor.execute('SELECT DISTINCT status FROM application ORDER BY status')
             statuses = [row['status'] for row in cursor.fetchall()]
     
     return render_template('employer_Viewapp.html', 
                          applications=applications,
                          company_name=company_name,
                          search_name=search_name,
                          search_title=search_title,
                          filter_status=filter_status,
                          available_statuses=statuses,
                          all_internships=all_internships,
                          selected_internship=selected_internship)

@app.route('/admin/user-management')
def admin_user_management():
     """Admin User Management endpoint.
     
     Provides interface for managing users in the system.
     """
     if 'loggedin' not in session:
          return redirect(url_for('login'))
     elif session['role'] != 'admin':
          return render_template('access_denied.html'), 403
     
     # Get search/filter parameters
     first_name = request.args.get('first_name', '').strip()
     last_name = request.args.get('last_name', '').strip()
     role = request.args.get('role', '').strip()
     status = request.args.get('status', '').strip()
     
     # Build the query
     base_query = '''
         SELECT user_id, username, full_name, email, role, status
         FROM user 
         WHERE 1=1
     '''
     
     params = []
     
     # Add filters
     if first_name and last_name:
         # Search for both first and last name in full_name
         base_query += ' AND (full_name LIKE %s AND full_name LIKE %s)'
         params.append(f'%{first_name}%')
         params.append(f'%{last_name}%')
     elif first_name:
         # Search for first name (typically at beginning)
         base_query += ' AND full_name LIKE %s'
         params.append(f'{first_name}%')
     elif last_name:
         # Search for last name (typically at end)
         base_query += ' AND full_name LIKE %s'
         params.append(f'%{last_name}')
     
     if role:
         base_query += ' AND role = %s'
         params.append(role)
     
     if status:
         base_query += ' AND status = %s'
         params.append(status)
     
     # Order by username
     base_query += ' ORDER BY username'
     
     try:
         with db.get_cursor() as cursor:
             cursor.execute(base_query, params)
             users = cursor.fetchall()
             
     except Exception as e:
         flash(f'Error retrieving users: {str(e)}', 'error')
         users = []
     
     return render_template('admin_user_mgmt.html', users=users)

@app.route('/admin/toggle-user-status', methods=['POST'])
def admin_toggle_user_status():
     """Toggle user active/inactive status."""
     if 'loggedin' not in session:
          return redirect(url_for('login'))
     elif session['role'] != 'admin':
          return render_template('access_denied.html'), 403
     
     user_id = request.form.get('user_id')
     action = request.form.get('action')
     
     if not user_id or not action:
         flash('Invalid request.', 'error')
         return redirect(url_for('admin_user_management'))
     
     # Prevent admin from deactivating themselves
     if int(user_id) == session['user_id']:
         flash('You cannot deactivate your own account.', 'error')
         return redirect(url_for('admin_user_management'))
     
     try:
         with db.get_cursor() as cursor:
             # Get user details first
             cursor.execute('SELECT username, role FROM user WHERE user_id = %s', (user_id,))
             user = cursor.fetchone()
             
             if not user:
                 flash('User not found.', 'error')
                 return redirect(url_for('admin_user_management'))
             
             # Update status
             if action == 'activate':
                 new_status = 'active'
                 cursor.execute('UPDATE user SET status = %s WHERE user_id = %s', (new_status, user_id))
                 flash(f'User {user["username"]} has been activated successfully.', 'success')
             elif action == 'deactivate':
                 new_status = 'inactive'
                 cursor.execute('UPDATE user SET status = %s WHERE user_id = %s', (new_status, user_id))
                 flash(f'User {user["username"]} has been deactivated successfully.', 'warning')
             else:
                 flash('Invalid action.', 'error')
                 
     except Exception as e:
         flash(f'Error updating user status: {str(e)}', 'error')
     
     return redirect(url_for('admin_user_management'))

@app.route('/admin/profile')
def admin_profile():
    """Admin Profile page endpoint.
    
    Methods:
    - get: Renders the admin profile page for the current admin user.
    
    If the user is not logged in, requests will redirect to the login page.
    """
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    elif session['role'] != 'admin':
        return render_template('access_denied.html'), 403
    
    user_id = session['user_id']
    
    # Get admin profile data
    with db.get_cursor() as cursor:
        query = '''
            SELECT user_id, username, email, full_name, profile_image
            FROM user
            WHERE user_id = %s
        '''
        cursor.execute(query, (user_id,))
        profile = cursor.fetchone()
        
        if not profile:
            flash('Profile not found.', 'error')
            return redirect(url_for('admin_home'))
    
    return render_template('admin_profile.html', profile=profile)

@app.route('/admin/profile/edit', methods=['POST'])
def admin_edit_profile():
    """Handle admin profile editing for individual fields."""
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    elif session['role'] != 'admin':
        return render_template('access_denied.html'), 403
    
    user_id = session['user_id']
    field = request.form.get('field')
    value = request.form.get('value', '').strip()
    
    if not field:
        flash('Invalid field.', 'error')
        return redirect(url_for('admin_profile'))
    
    # Validate required fields
    if field in ['full_name', 'email'] and not value:
        flash(f'{field.replace("_", " ").title()} is required.', 'error')
        return redirect(url_for('admin_profile'))
    
    # Email validation
    if field == 'email':
        import re
        if not re.match(r'[^@]+@[^@]+\.[^@]+', value):
            flash('Please enter a valid email address.', 'error')
            return redirect(url_for('admin_profile'))
    
    try:
        with db.get_cursor() as cursor:
            if field == 'full_name':
                cursor.execute('UPDATE user SET full_name = %s WHERE user_id = %s', (value, user_id))
            elif field == 'email':
                cursor.execute('UPDATE user SET email = %s WHERE user_id = %s', (value, user_id))
            else:
                flash('Invalid field.', 'error')
                return redirect(url_for('admin_profile'))
            
            flash(f'{field.replace("_", " ").title()} updated successfully!', 'success')
    except Exception as e:
        flash(f'Error updating {field}: {str(e)}', 'error')
    
    return redirect(url_for('admin_profile'))

@app.route('/admin/upload-photo', methods=['POST'])
def upload_admin_photo():
    """Handle admin profile photo upload."""
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    elif session['role'] != 'admin':
        return render_template('access_denied.html'), 403
    
    if 'photo' not in request.files:
        flash('No photo selected.', 'error')
        return redirect(url_for('admin_profile'))
    
    photo = request.files['photo']
    
    if photo.filename == '':
        flash('No photo selected.', 'error')
        return redirect(url_for('admin_profile'))
    
    if photo:
        import os
        import time
        from werkzeug.utils import secure_filename
        
        # Validate file type
        allowed_extensions = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'}
        if '.' not in photo.filename or \
           photo.filename.rsplit('.', 1)[1].lower() not in allowed_extensions:
            flash('Please upload a valid image file (PNG, JPG, JPEG, GIF, BMP, WEBP).', 'error')
            return redirect(url_for('admin_profile'))
        
        # Generate unique filename
        filename = secure_filename(photo.filename)
        timestamp = str(int(time.time()))
        name, ext = os.path.splitext(filename)
        new_filename = f"profile_{session['user_id']}_{timestamp}{ext}"
        
        # Create uploads directory if it doesn't exist
        upload_dir = os.path.join(app.root_path, 'uploads')
        if not os.path.exists(upload_dir):
            os.makedirs(upload_dir)
        
        try:
            # Remove old profile image if exists
            with db.get_cursor() as cursor:
                cursor.execute('SELECT profile_image FROM user WHERE user_id = %s', (session['user_id'],))
                old_profile = cursor.fetchone()
                
                if old_profile and old_profile['profile_image']:
                    old_file_path = os.path.join(upload_dir, old_profile['profile_image'])
                    if os.path.exists(old_file_path):
                        os.remove(old_file_path)
                
                # Save new image
                photo.save(os.path.join(upload_dir, new_filename))
                
                # Update database
                cursor.execute('UPDATE user SET profile_image = %s WHERE user_id = %s', 
                              (new_filename, session['user_id']))
                
                flash('Profile photo updated successfully!', 'success')
        except Exception as e:
            flash(f'Error uploading photo: {str(e)}', 'error')
    
    return redirect(url_for('admin_profile'))

@app.route('/admin/remove-photo', methods=['POST'])
def remove_admin_photo():
    """Handle admin profile photo removal."""
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    elif session['role'] != 'admin':
        return render_template('access_denied.html'), 403
    
    try:
        with db.get_cursor() as cursor:
            # Get current profile image
            cursor.execute('SELECT profile_image FROM user WHERE user_id = %s', (session['user_id'],))
            profile = cursor.fetchone()
            
            if profile and profile['profile_image']:
                # Remove file from filesystem
                import os
                upload_dir = os.path.join(app.root_path, 'uploads')
                file_path = os.path.join(upload_dir, profile['profile_image'])
                if os.path.exists(file_path):
                    os.remove(file_path)
                
                # Update database
                cursor.execute('UPDATE user SET profile_image = NULL WHERE user_id = %s', (session['user_id'],))
                
                flash('Profile photo removed successfully!', 'success')
            else:
                flash('No profile photo to remove.', 'info')
    except Exception as e:
        flash(f'Error removing photo: {str(e)}', 'error')
    
    return redirect(url_for('admin_profile'))
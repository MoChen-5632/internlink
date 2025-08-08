from BrightPath import app
from BrightPath import db
from flask import redirect, render_template, session, url_for, request, flash, jsonify, send_from_directory
import os
import time

@app.route('/student/home')
def student_home():
     """Customer Homepage endpoint.

     Methods:
     - get: Renders the homepage for the current customer, or an "Access
          Denied" 403: Forbidden page if the current user has a different role.

     If the user is not logged in, requests will redirect to the login page.
     """
     # Note: You'll need to use "logged in" and role checks like the ones below
     # on every single endpoint that should be restricted to logged-in users,
     # or users with a certain role. Otherwise, anyone who knows the URL can
     # access that page.
     #
     # In this example we've just repeated the code everywhere (you'll see the
     # same checks in staff.py and admin.py), but it would be a great idea to
     # extract these checks into reusable functions. You could place them in
     # user.py with the rest of the login system, for example, and import them
     # into other modules as necessary.
     #
     # One common way to implement login and role checks in Flask is with "View
     # Decorators", such as the "login_required" example in the official
     # tutorial [1]. If you choose to use that approach, you'll need to adapt
     # it a little to our project, as we don't store the username in `g.user`.
     #
     # References:
     # [1] https://flask.palletsprojects.com/en/stable/patterns/viewdecorators/

     if 'loggedin' not in session:
          # The user isn't logged in, so redirect them to the login page.
          return redirect(url_for('login'))
     elif session['role']!='student':
          # The user isn't logged in with a student account, so return an
          # "Access Denied" page instead. We don't do a redirect here, because
          # we're not sending them somewhere else: just delivering an
          # alternative page.
          # 
          # Note: the '403' below returns HTTP status code 403: Forbidden to the
          # browser, indicating that the user was not allowed to access the
          # requested page.
          return render_template('access_denied.html'), 403

     return render_template('student_home.html')

@app.route('/student/browse-internships')
def browse_internships():
    """Browse internships with filtering capabilities."""
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    elif session['role'] != 'student':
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

@app.route('/student/apply/<int:internship_id>', methods=['POST'])
def apply_internship(internship_id):
    """Handle internship application submission."""
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    elif session['role'] != 'student':
        return render_template('access_denied.html'), 403
    
    user_id = session['user_id']
    cover_letter = request.form.get('cover_letter', '').strip()
    
    # Validate cover letter is not empty and meets minimum length
    if not cover_letter:
        flash('Cover letter is required.', 'danger')
        return redirect(url_for('apply_form', internship_id=internship_id))
    elif len(cover_letter) < 20:
        flash('Cover letter must be at least 20 characters long.', 'danger')
        return redirect(url_for('apply_form', internship_id=internship_id))
    
    try:
        with db.get_cursor() as cursor:
            # Get student_id from student table using user_id
            cursor.execute('SELECT student_id, resume_path FROM student WHERE user_id = %s', (user_id,))
            student_row = cursor.fetchone()
            
            if not student_row:
                flash('Student profile not found. Please contact support.', 'danger')
                return redirect(url_for('browse_internships'))
            
            student_id = student_row['student_id']
            current_resume = student_row['resume_path']
            
            # Handle resume upload for application
            application_resume_path = current_resume
            if 'resume' in request.files:
                resume_file = request.files['resume']
                if resume_file and resume_file.filename:
                    if resume_file.filename.lower().endswith('.pdf'):
                        # Ensure uploads directory exists inside BrightPath folder
                        current_dir = os.path.dirname(os.path.abspath(__file__))
                        uploads_dir = os.path.join(current_dir, 'uploads')
                        if not os.path.exists(uploads_dir):
                            os.makedirs(uploads_dir)
                        
                        # Generate unique filename for application
                        timestamp = str(int(time.time()))
                        application_resume_filename = f"resume_{user_id}_{timestamp}.pdf"
                        resume_path = os.path.join(uploads_dir, application_resume_filename)
                        resume_file.save(resume_path)
                        application_resume_path = application_resume_filename
                        
                        # Also update student's main resume path
                        cursor.execute('''
                            UPDATE student SET resume_path = %s WHERE user_id = %s
                        ''', (application_resume_filename, user_id))
                    else:
                        flash('Resume must be a PDF file.', 'danger')
                        return redirect(url_for('apply_form', internship_id=internship_id))
            
            # Check if student has already applied
            cursor.execute('''
                SELECT student_id FROM application 
                WHERE student_id = %s AND internship_id = %s
            ''', (student_id, internship_id))
            
            if cursor.fetchone():
                flash('You have already applied for this internship.', 'warning')
            else:
                # Insert new application with cover letter and resume
                cursor.execute('''
                    INSERT INTO application (student_id, internship_id, Coverletter, app_resume_path, status)
                    VALUES (%s, %s, %s, %s, 'pending')
                ''', (student_id, internship_id, cover_letter, application_resume_path))
                
                # Success message with details
                resume_msg = f" with resume '{application_resume_path}'" if application_resume_path else ""
                flash(f'Application submitted successfully{resume_msg}! Your cover letter and details have been saved.', 'success')
                
    except Exception as e:
        print(f"Application submission error: {e}")  # For debugging
        flash(f'Error submitting application: {str(e)}', 'danger')
    
    return redirect(url_for('browse_internships'))

@app.route('/student/my-applications')
def my_applications():
    """View student's application status."""
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    elif session['role'] != 'student':
        return render_template('access_denied.html'), 403
    
    user_id = session['user_id']
    
    # Get student's applications with internship details
    query = '''
        SELECT i.title, a.status, a.feedback, a.Coverletter, a.app_resume_path, e.company_name
        FROM application a
        JOIN student s ON a.student_id = s.student_id
        JOIN internship i ON a.internship_id = i.internship_id
        JOIN employer e ON i.company_id = e.emp_id
        WHERE s.user_id = %s
        ORDER BY i.title
    '''
    
    with db.get_cursor() as cursor:
        cursor.execute(query, (user_id,))
        applications = cursor.fetchall()
    
    return render_template('student_myapp.html', applications=applications)

@app.route('/student/apply-form/<int:internship_id>')
def apply_form(internship_id):
    """Show application form for a specific internship."""
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    elif session['role'] != 'student':
        return render_template('access_denied.html'), 403
    
    user_id = session['user_id']
    
    # Get internship details
    internship_query = '''
        SELECT i.internship_id, i.title, i.description, i.location, i.duration, i.deadline,
               e.company_name
        FROM internship i
        JOIN employer e ON i.company_id = e.emp_id
        WHERE i.internship_id = %s
    '''
    
    # Get student details
    student_query = '''
        SELECT u.full_name, u.email, s.university, s.course, s.resume_path
        FROM user u
        JOIN student s ON u.user_id = s.user_id
        WHERE u.user_id = %s
    '''
    
    with db.get_cursor() as cursor:
        # Get internship details
        cursor.execute(internship_query, (internship_id,))
        internship = cursor.fetchone()
        
        if not internship:
            flash('Internship not found.', 'danger')
            return redirect(url_for('browse_internships'))
        
        # Get student details
        cursor.execute(student_query, (user_id,))
        student = cursor.fetchone()
        
        if not student:
            flash('Student profile not found.', 'danger')
            return redirect(url_for('browse_internships'))
    
    return render_template('student_apply.html', internship=internship, student=student)

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    """Serve uploaded files."""
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    
    # Security: Only allow access to PDF files
    if not filename.lower().endswith('.pdf'):
        return "File not found", 404
    
    # Serve files from BrightPath/uploads directory
    current_dir = os.path.dirname(os.path.abspath(__file__))
    uploads_dir = os.path.join(current_dir, 'uploads')
    return send_from_directory(uploads_dir, filename)

@app.route('/student/profile')
def student_profile():
    """Display student profile."""
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    elif session['role'] != 'student':
        return render_template('access_denied.html'), 403
    
    user_id = session['user_id']
    
    # Get user and student details
    query = '''
        SELECT u.user_id, u.username, u.email, u.full_name, u.profile_image,
               s.university, s.course, s.resume_path
        FROM user u
        JOIN student s ON u.user_id = s.user_id
        WHERE u.user_id = %s
    '''
    
    with db.get_cursor() as cursor:
        cursor.execute(query, (user_id,))
        profile = cursor.fetchone()
        
        if not profile:
            flash('Profile not found.', 'danger')
            return redirect(url_for('student_home'))
    
    return render_template('student_profile.html', profile=profile)

@app.route('/student/profile/edit', methods=['POST'])
def edit_student_profile():
    """Handle profile editing."""
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    elif session['role'] != 'student':
        return render_template('access_denied.html'), 403
    
    user_id = session['user_id']
    field = request.form.get('field')
    value = request.form.get('value', '').strip()
    
    if not field or not value:
        flash('Invalid field or value.', 'danger')
        return redirect(url_for('student_profile'))
    
    try:
        with db.get_cursor() as cursor:
            if field == 'full_name':
                cursor.execute('UPDATE user SET full_name = %s WHERE user_id = %s', (value, user_id))
            elif field == 'university':
                cursor.execute('UPDATE student SET university = %s WHERE user_id = %s', (value, user_id))
            elif field == 'course':
                cursor.execute('UPDATE student SET course = %s WHERE user_id = %s', (value, user_id))
            else:
                flash('Invalid field.', 'danger')
                return redirect(url_for('student_profile'))
            
            flash(f'{field.replace("_", " ").title()} updated successfully!', 'success')
    except Exception as e:
        flash(f'Error updating {field}: {str(e)}', 'danger')
    
    return redirect(url_for('student_profile'))

@app.route('/student/profile/upload-resume', methods=['POST'])
def upload_student_resume():
    """Handle resume upload."""
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    elif session['role'] != 'student':
        return render_template('access_denied.html'), 403
    
    user_id = session['user_id']
    
    if 'resume' not in request.files:
        flash('No resume file selected.', 'danger')
        return redirect(url_for('student_profile'))
    
    resume_file = request.files['resume']
    if not resume_file.filename:
        flash('No resume file selected.', 'danger')
        return redirect(url_for('student_profile'))
    
    if not resume_file.filename.lower().endswith('.pdf'):
        flash('Resume must be a PDF file.', 'danger')
        return redirect(url_for('student_profile'))
    
    try:
        # Ensure uploads directory exists
        current_dir = os.path.dirname(os.path.abspath(__file__))
        uploads_dir = os.path.join(current_dir, 'uploads')
        if not os.path.exists(uploads_dir):
            os.makedirs(uploads_dir)
        
        # Generate unique filename
        timestamp = str(int(time.time()))
        resume_filename = f"resume_{user_id}_{timestamp}.pdf"
        resume_path = os.path.join(uploads_dir, resume_filename)
        resume_file.save(resume_path)
        
        # Update database
        with db.get_cursor() as cursor:
            cursor.execute('UPDATE student SET resume_path = %s WHERE user_id = %s', (resume_filename, user_id))
        
        flash('Resume uploaded successfully!', 'success')
    except Exception as e:
        flash(f'Error uploading resume: {str(e)}', 'danger')
    
    return redirect(url_for('student_profile'))

@app.route('/student/profile/upload-photo', methods=['POST'])
def upload_student_photo():
    """Handle profile photo upload."""
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    elif session['role'] != 'student':
        return render_template('access_denied.html'), 403
    
    user_id = session['user_id']
    
    if 'photo' not in request.files:
        flash('No photo file selected.', 'danger')
        return redirect(url_for('student_profile'))
    
    photo_file = request.files['photo']
    if not photo_file.filename:
        flash('No photo file selected.', 'danger')
        return redirect(url_for('student_profile'))
    
    # Check file type
    allowed_extensions = {'.jpg', '.jpeg', '.png', '.gif'}
    file_ext = os.path.splitext(photo_file.filename.lower())[1]
    if file_ext not in allowed_extensions:
        flash('Photo must be JPG, PNG, or GIF format.', 'danger')
        return redirect(url_for('student_profile'))
    
    try:
        # Ensure uploads directory exists
        current_dir = os.path.dirname(os.path.abspath(__file__))
        uploads_dir = os.path.join(current_dir, 'uploads')
        if not os.path.exists(uploads_dir):
            os.makedirs(uploads_dir)
        
        # Generate unique filename
        timestamp = str(int(time.time()))
        photo_filename = f"profile_{user_id}_{timestamp}{file_ext}"
        photo_path = os.path.join(uploads_dir, photo_filename)
        photo_file.save(photo_path)
        
        # Update database
        with db.get_cursor() as cursor:
            cursor.execute('UPDATE user SET profile_image = %s WHERE user_id = %s', (photo_filename, user_id))
        
        flash('Profile photo updated successfully!', 'success')
    except Exception as e:
        flash(f'Error uploading photo: {str(e)}', 'danger')
    
    return redirect(url_for('student_profile'))

@app.route('/student/profile/remove-photo', methods=['POST'])
def remove_student_photo():
    """Remove profile photo."""
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    elif session['role'] != 'student':
        return render_template('access_denied.html'), 403
    
    user_id = session['user_id']
    
    try:
        with db.get_cursor() as cursor:
            cursor.execute('UPDATE user SET profile_image = NULL WHERE user_id = %s', (user_id,))
        flash('Profile photo removed successfully!', 'success')
    except Exception as e:
        flash(f'Error removing photo: {str(e)}', 'danger')
    
    return redirect(url_for('student_profile'))


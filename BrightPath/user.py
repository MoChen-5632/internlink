from BrightPath import app
from BrightPath import db
from flask import redirect, render_template, request, session, url_for, flash
from flask_bcrypt import Bcrypt
import re
import os
import time
from werkzeug.utils import secure_filename

# Create an instance of the Bcrypt class, which we'll be using to hash user
# passwords during login and registration.
flask_bcrypt = Bcrypt(app)

# Default role assigned to new users upon registration (now explicitly set to 'student' with 'active' status).
DEFAULT_USER_ROLE = 'student'
DEFAULT_USER_STATUS = 'active'

def user_home_url():
    """Generates a URL to the homepage for the currently logged-in user.
    
    If the user is not logged in, this returns the URL for the login page
    instead. If the user appears to be logged in, but the role stored in their
    session cookie is invalid (i.e. not a recognised role), it returns the URL
    for the logout page to clear that invalid session data."""
    if 'loggedin' in session:
        role = session.get('role', None)

        if role=='student':
            home_endpoint='student_home'
        elif role=='employer':
            home_endpoint='employer_home'
        elif role=='admin':
            home_endpoint='admin_home'
        else:
            home_endpoint = 'logout'
    else:
        home_endpoint = 'login'
    
    return url_for(home_endpoint)

@app.route('/')
def root():
    """Root endpoint (/)
    
    Methods:
    - get: Redirects guests to the login page, and redirects logged-in users to
        their own role-specific homepage.
    """
    return redirect(user_home_url())

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page endpoint.

    Methods:
    - get: Renders the login page.
    - post: Attempts to log the user in using the credentials supplied via the
        login form, and either:
        - Redirects the user to their role-specific homepage (if successful)
        - Renders the login page again with an error message (if unsuccessful).
    
    If the user is already logged in, both get and post requests will redirect
    to their role-specific homepage.
    """
    if 'loggedin' in session:
         return redirect(user_home_url())

    if request.method=='POST' and 'username' in request.form and 'password' in request.form:
        # Get the login details submitted by the user.
        username = request.form['username']
        password = request.form['password']

        # Attempt to validate the login details against the database.
        with db.get_cursor() as cursor:
            # Try to retrieve the account details for the specified username.
            #
            # Note: we use a Python multiline string (triple quote) here to
            # make the query more readable in source code. This is just a style
            # choice: the line breaks are ignored by MySQL, and it would be
            # equally valid to put the whole SQL statement on one line like we
            # do at the beginning of the `signup` function.
            cursor.execute('''
                           SELECT user_id, username, password_hash, role, status
                           FROM user
                           WHERE username = %s;
''', (username,))
            account = cursor.fetchone()
            
            if account is not None:
                # Check if the user account is active
                if account['status'] != 'active':
                    # User account is inactive, deny login
                    return render_template('login.html',
                                           username=username,
                                           account_inactive=True)
                
                # We found a matching account: now we need to check whether the
                # password they supplied matches the hash in our database.
                password_hash = account['password_hash']
                
                if flask_bcrypt.check_password_hash(password_hash, password):
                    # Password is correct. Save the user's ID, username, and role
                    # as session data, which we can access from other routes to
                    # determine who's currently logged in.
                    # 
                    # Users can potentially see and edit these details using their
                    # web browser. However, the session cookie is signed with our
                    # app's secret key. That means if they try to edit the cookie
                    # to impersonate another user, the signature will no longer
                    # match and Flask will know the session data is invalid.
                    session['loggedin'] = True
                    session['user_id'] = account['user_id']
                    session['username'] = account['username']
                    session['role'] = account['role']

                    return redirect(user_home_url())
                else:
                    # Password is incorrect. Re-display the login form, keeping
                    # the username provided by the user so they don't need to
                    # re-enter it. We also set a `password_invalid` flag that
                    # the template uses to display a validation message.
                    return render_template('login.html',
                                           username=username,
                                           password_invalid=True)
            else:
                # We didn't find an account in the database with this username.
                # Re-display the login form, keeping the username so the user
                # can see what they entered (otherwise, they might just keep
                # trying the same thing). We also set a `username_invalid` flag
                # that tells the template to display an appropriate message.
                #
                # Note: In this example app, we tell the user if the user
                # account doesn't exist. Many websites (e.g. Google, Microsoft)
                # do this, but other sites display a single "Invalid username
                # or password" message to prevent an attacker from determining
                # whether a username exists or not. Here, we accept that risk
                # to provide more useful feedback to the user.
                return render_template('login.html', 
                                       username=username,
                                       username_invalid=True)

    # This was a GET request, or an invalid POST (no username and/or password),
    # so we just render the login form with no pre-populated details or flags.
    return render_template('login.html')

@app.route('/signup', methods=['GET','POST'])
def signup():
    """Signup (registration) page endpoint.

    Methods:
    - get: Renders the signup page.
    - post: Attempts to create a new user account using the details supplied
        via the signup form, then renders the signup page again with a welcome
        message (if successful) or one or more error message(s) explaining why
        signup could not be completed.

    If the user is already logged in, both get and post requests will redirect
    to their role-specific homepage.
    """
    if 'loggedin' in session:
         return redirect(user_home_url())
    
    if request.method == 'POST' and 'username' in request.form and 'email' in request.form and 'password' in request.form and 'confirm_password' in request.form and 'full_name' in request.form and 'university' in request.form and 'course' in request.form:
        # Get the details submitted via the form on the signup page, and store
        # the values in temporary local variables for ease of access.
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form.get('confirm_password', '')
        full_name = request.form['full_name']
        university = request.form['university']
        course = request.form['course']
        
        # Handle file uploads
        profile_image = request.files.get('profile_image')
        resume = request.files.get('resume')

        # We start by assuming that everything is okay. If we encounter any
        # errors during validation, we'll store an error message in one or more
        # of these variables so we can pass them through to the template.
        username_error = None
        email_error = None
        password_error = None
        confirm_password_error = None
        full_name_error = None
        university_error = None
        course_error = None
        profile_image_error = None
        resume_error = None

        # Check whether there's an account with this username in the database.
        with db.get_cursor() as cursor:
            cursor.execute('SELECT user_id FROM user WHERE username = %s;',
                           (username,))
            account_already_exists = cursor.fetchone() is not None
        
        # Validate the username, ensuring that it's unique (as we just checked
        # above) and meets the naming constraints of our web app.
        if account_already_exists:
            username_error = 'An account already exists with this username.'
        elif len(username) > 50:
            # The user should never see this error during normal conditions,
            # because we set a maximum length of 20 on the input field in the
            # template. However, a user or attacker could easily override that
            # and submit a longer value, so we need to handle that case.
            username_error = 'Your username cannot exceed 50 characters.'
        elif not re.match(r'[A-Za-z0-9]+', username):
            username_error = 'Your username can only contain letters and numbers.'            

        # Validate the new user's email address. Note: The regular expression
        # we use here isn't a perfect check for a valid address, but is
        # sufficient for this example.
        if len(email) > 100:
            # As above, the user should never see this error under normal
            # conditions because we set a maximum input length in the template.
            email_error = 'Your email address cannot exceed 100 characters.'
        elif not re.match(r'[^@]+@[^@]+\.[^@]+', email):
            email_error = 'Invalid email address.'
                
        # Validate password. Think about what other constraints might be useful
        # here for security (e.g. requiring a certain mix of character types,
        # or avoiding overly-common passwords). Make sure that you clearly
        # communicate any rules to the user, either through hints on the signup
        # page or with clear error messages here.
        #
        # Note: Unlike the username and email address, we don't enforce a
        # maximum password length. Because we'll be storing a hash of the
        # password in our database, and not the password itself, it doesn't
        # matter how long a password the user chooses. Whether it's 8 or 800
        # characters, the hash will always be the same length.
        if len(password) < 8:
            password_error = 'Password must be at least 8 characters long.'
        elif not re.search(r'[A-Z]', password):
            password_error = 'Password must contain at least one uppercase letter.'
        elif not re.search(r'[a-z]', password):
            password_error = 'Password must contain at least one lowercase letter.'
        elif not re.search(r'[0-9]', password):
            password_error = 'Password must contain at least one number.'
        elif not re.search(r'[!@#$%^&*()_+\-=\[\]{};:"\\|,.<>\/?]', password):
            password_error = 'Password must contain at least one special character (!@#$%^&*()_+-=[]{}|;:,.<>?).'
        
        # Validate password confirmation
        if not confirm_password_error and not password_error and password != confirm_password:
            confirm_password_error = 'Passwords do not match.'
        
        # Validate full name - only letters, spaces, apostrophes, hyphens, and periods
        if len(full_name) > 100:
            full_name_error = 'Full name cannot exceed 100 characters.'
        elif not re.match(r"^[A-Za-z\s'\-\.]+$", full_name):
            full_name_error = 'Full name can only contain letters, spaces, apostrophes, hyphens, and periods.'
        elif len(full_name.strip()) == 0:
            full_name_error = 'Please enter your full name.'
        
        # Validate university
        if len(university) > 100:
            university_error = 'University name cannot exceed 100 characters.'
        elif len(university.strip()) == 0:
            university_error = 'Please enter your university.'
        
        # Validate course
        if len(course) > 100:
            course_error = 'Course name cannot exceed 100 characters.'
        elif len(course.strip()) == 0:
            course_error = 'Please enter your course.'
        
        # Validate profile image (optional)
        if profile_image and profile_image.filename:
            allowed_image_extensions = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'}
            if '.' not in profile_image.filename or \
               profile_image.filename.rsplit('.', 1)[1].lower() not in allowed_image_extensions:
                profile_image_error = 'Profile image must be a valid image file (PNG, JPG, JPEG, GIF, BMP, WEBP).'
        
        # Validate resume (optional)
        if resume and resume.filename:
            if not resume.filename.lower().endswith('.pdf'):
                resume_error = 'Resume must be a PDF file.'
                
        if (username_error or email_error or password_error or confirm_password_error or 
            full_name_error or university_error or course_error or profile_image_error or resume_error):
            # One or more errors were encountered, so send the user back to the
            # signup page with their username and email address pre-populated.
            # For security reasons, we never send back the password they chose.
            return render_template('signup.html',
                                   username=username,
                                   email=email,
                                   full_name=full_name,
                                   university=university,
                                   course=course,
                                   username_error=username_error,
                                   email_error=email_error,
                                   password_error=password_error,
                                   confirm_password_error=confirm_password_error,
                                   full_name_error=full_name_error,
                                   university_error=university_error,
                                   course_error=course_error,
                                   profile_image_error=profile_image_error,
                                   resume_error=resume_error)
        else:
            # The new account details are valid. Hash the user's new password
            # and create their account in the database.
            password_hash = flask_bcrypt.generate_password_hash(password)
            
            # Handle file uploads
            profile_image_filename = None
            resume_filename = None
            
            # Create uploads directory if it doesn't exist
            upload_dir = os.path.join(app.root_path, 'uploads')
            if not os.path.exists(upload_dir):
                os.makedirs(upload_dir)
            
            # Save profile image if provided
            if profile_image and profile_image.filename:
                profile_image_filename = secure_filename(profile_image.filename)
                # Add timestamp to avoid filename conflicts
                timestamp = str(int(time.time()))
                name, ext = os.path.splitext(profile_image_filename)
                profile_image_filename = f"{name}_{timestamp}{ext}"
                profile_image.save(os.path.join(upload_dir, profile_image_filename))
            
            # Save resume if provided
            if resume and resume.filename:
                resume_filename = secure_filename(resume.filename)
                # Add timestamp to avoid filename conflicts
                timestamp = str(int(time.time()))
                name, ext = os.path.splitext(resume_filename)
                resume_filename = f"{name}_{timestamp}{ext}"
                resume.save(os.path.join(upload_dir, resume_filename))
            
            # Note: In this example, we just assume the SQL INSERT statement
            # below will run successfully. But what if it doesn't?
            #
            # If the INSERT fails for any reason, MySQL Connector will throw an
            # exception and the user will receive a generic error page. We
            # should implement our own error handling here to deal with that
            # possibility, and display a more useful message to the user.
            with db.get_cursor() as cursor:
                # Insert basic user information into user table
                cursor.execute('''
                               INSERT INTO user (username, password_hash, email, full_name, profile_image, role, status)
                               VALUES (%s, %s, %s, %s, %s, %s, %s);
                               ''',
                               (username, password_hash, email, full_name.strip(), profile_image_filename, 'student', 'active'))
                
                # Get the user_id of the newly created user
                user_id = cursor.lastrowid
                
                # Insert student-specific information into student table
                cursor.execute('''
                               INSERT INTO student (user_id, university, course, resume_path)
                               VALUES (%s, %s, %s, %s);
                               ''',
                               (user_id, university.strip(), course.strip(), resume_filename))
            
            # Now that registration is complete, send the user back to the
            # signup page. We set the `signup_successful` flag to display a
            # post-signup message.
            return render_template('signup.html', signup_successful=True)            

    # This was a GET request, or an invalid POST (no username, email, password,
    # confirm_password, full_name, university, and/or course). Render the signup page with no pre-populated form fields or
    # error messages.
    return render_template('signup.html')

@app.route('/profile')
def profile():
    """User Profile page endpoint.

    Methods:
    - get: Renders the user profile page for the current user.

    If the user is not logged in, requests will redirect to the login page.
    """
    if 'loggedin' not in session:
         return redirect(url_for('login'))

    # Retrieve user profile from the database.
    with db.get_cursor() as cursor:
        cursor.execute('SELECT username, email, role FROM user WHERE user_id = %s;',
                       (session['user_id'],))
        profile = cursor.fetchone()

    return render_template('student_profile.html', profile=profile)

@app.route('/change-password', methods=['GET', 'POST'])
def change_password():
    """Change password page endpoint.
    
    Methods:
    - get: Renders the change password page.
    - post: Processes the password change request with validation.
    
    If the user is not logged in, requests will redirect to the login page.
    """
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        current_password = request.form.get('current_password', '')
        new_password = request.form.get('new_password', '')
        repeat_password = request.form.get('repeat_password', '')
        
        # Initialize error variables
        current_password_error = None
        new_password_error = None
        repeat_password_error = None
        
        # Validate current password
        if not current_password:
            current_password_error = 'Current password is required.'
        else:
            # Check if current password is correct
            with db.get_cursor() as cursor:
                cursor.execute('SELECT password_hash FROM user WHERE user_id = %s', (session['user_id'],))
                user = cursor.fetchone()
                
                if not user or not flask_bcrypt.check_password_hash(user['password_hash'], current_password):
                    current_password_error = 'Current password is incorrect.'
        
        # Validate new password with same constraints as registration
        if not new_password:
            new_password_error = 'New password is required.'
        elif len(new_password) < 8:
            new_password_error = 'Password must be at least 8 characters long.'
        elif not re.search(r'[A-Z]', new_password):
            new_password_error = 'Password must contain at least one uppercase letter.'
        elif not re.search(r'[a-z]', new_password):
            new_password_error = 'Password must contain at least one lowercase letter.'
        elif not re.search(r'[0-9]', new_password):
            new_password_error = 'Password must contain at least one number.'
        elif not re.search(r'[!@#$%^&*()_+\-=\[\]{};:"\\|,.<>\/?]', new_password):
            new_password_error = 'Password must contain at least one special character (!@#$%^&*()_+-=[]{}|;:,.<>?).'
        elif current_password and new_password == current_password:
            new_password_error = 'New password must be different from your current password.'
        
        # Validate password confirmation
        if not repeat_password:
            repeat_password_error = 'Please confirm your new password.'
        elif new_password and repeat_password != new_password:
            repeat_password_error = 'Password confirmation does not match.'
        
        # If there are any errors, render the form again with error messages
        if current_password_error or new_password_error or repeat_password_error:
            return render_template('change_password.html',
                                 current_password_error=current_password_error,
                                 new_password_error=new_password_error,
                                 repeat_password_error=repeat_password_error)
        
        # All validations passed, update the password
        try:
            new_password_hash = flask_bcrypt.generate_password_hash(new_password)
            
            with db.get_cursor() as cursor:
                cursor.execute('UPDATE user SET password_hash = %s WHERE user_id = %s',
                             (new_password_hash, session['user_id']))
            
            flash('Password changed successfully! Please use your new password for future logins.', 'success')
            
            # Redirect back to appropriate profile page
            if session['role'] == 'student':
                return redirect(url_for('student_profile'))
            elif session['role'] == 'employer':
                return redirect(url_for('employer_profile'))
            elif session['role'] == 'admin':
                return redirect(url_for('admin_profile'))
            else:
                return redirect(url_for('admin_home'))
                
        except Exception as e:
            flash(f'Error changing password: {str(e)}', 'error')
            return render_template('change_password.html')
    
    # GET request - just render the form
    return render_template('change_password.html')

@app.route('/logout')
def logout():
    """Logout endpoint.

    Methods:
    - get: Logs the current user out (if they were logged in to begin with),
        and redirects them to the login page.
    """
    # Note that nothing actually happens on the server when a user logs out: we
    # just remove the cookie from their web browser. They could technically log
    # back in by manually restoring the cookie we've just deleted. In a high-
    # security web app, you may need additional protections against this (e.g.
    # keeping a record of active sessions on the server side).
    session.pop('loggedin', None)
    session.pop('user_id', None)
    session.pop('username', None)
    session.pop('role', None)
    
    return redirect(url_for('login'))
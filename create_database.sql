CREATE TABLE user (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash CHAR(60) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL,
    profile_image VARCHAR(255),
    role ENUM('student', 'employer', 'admin') NOT NULL,
    status ENUM('active', 'inactive') NOT NULL
);

-- Create student table
CREATE TABLE student (
    student_id INT PRIMARY KEY NOT NULL AUTO_INCREMENT,
    user_id INT NOT NULL,
    university VARCHAR(100),
    course VARCHAR(100),
    resume_path VARCHAR(255),
    FOREIGN KEY (user_id) REFERENCES user(user_id)
);

-- Create employer table
CREATE TABLE employer (
    emp_id INT PRIMARY KEY NOT NULL AUTO_INCREMENT,
    user_id INT NOT NULL,
    company_name VARCHAR(100) NOT NULL,
    company_description TEXT,
    website VARCHAR(100),
    logo_path VARCHAR(255),
    FOREIGN KEY (user_id) REFERENCES user(user_id)
);

CREATE TABLE admin (
    admin_id INT PRIMARY KEY NOT NULL AUTO_INCREMENT,
    user_id INT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES user(user_id)
);

-- Create internship table
CREATE TABLE internship (
    internship_id INT PRIMARY KEY NOT NULL AUTO_INCREMENT,
    company_id INT NOT NULL,
    title VARCHAR(100) NOT NULL,
    description TEXT NOT NULL,
    category Enum('Part-time', 'Full-time') NOT NULL,
    location VARCHAR(100),
    duration VARCHAR(50),
    skills_required TEXT,
    deadline DATE,
    stipend VARCHAR(50),
    number_of_openings INT,
    additional_req TEXT,
    
    FOREIGN KEY (company_id) REFERENCES employer(emp_id)
);

-- Create application table
CREATE TABLE application (
    student_id INT NOT NULL,
    internship_id INT NOT NULL,
    Coverletter TEXT,
    app_resume_path VARCHAR(255),
    status ENUM('pending', 'accepted', 'rejected') NOT NULL,
    feedback TEXT,
    FOREIGN KEY (student_id) REFERENCES student(student_id),
    FOREIGN KEY (internship_id) REFERENCES internship(internship_id)
);


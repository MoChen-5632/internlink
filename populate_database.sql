
-- Insert 2 administrators into user table
INSERT INTO user (username, full_name, email, password_hash, profile_image, role, status) VALUES
('smitha', 'Alice Smith', 'alice.smith@brightpath.nz', '$2b$12$K4sw.3Eto/FbMD8UNuT8W.oPgDb9PJ/OlkNe9d5LtaZ3tc3nGUm4O', NULL, 'admin', 'active'),
('johnsonb', 'Bob Johnson', 'bob.johnson@brightpath.nz', '$2b$12$lCo9CCkCzGHS9RnzsvspXuoKg6mmk2nKO/7ZEfyhzmConSv.1fnB.', NULL, 'admin', 'active');

-- Insert 2 administrators into admin table (user_id 1 and 2)
INSERT INTO admin (user_id) VALUES
(1),
(2);

-- Insert 5 employers into user table
INSERT INTO user (username, full_name, email, password_hash, profile_image, role, status) VALUES
('browne', 'Emma Brown', 'emma.brown@xero.com', '$2b$12$eEAcGkpbsvYup2FYvOY07eviiRrLV0VAAnr1MpmXhpp3IqGVHMxLm', NULL, 'employer', 'active'),
('wilsonl', 'Liam Wilson', 'liam.wilson@fonterra.com', '$2b$12$XGaxCfRw2uoqQ8lidVTTU.RrzQ30E2gH41mGCdm9ONy6u3q0H7olS', NULL, 'employer', 'active'),
('tayloro', 'Olivia Taylor', 'olivia.taylor@trademe.co.nz', '$2b$12$CMhfttINV8ELQc13qhp09ub5DyUMk61EA5PnBN5Nx4MSq3NhCtqU2', NULL, 'employer', 'active'),
('harrisn', 'Noah Harris', 'noah.harris@fphcare.com', '$2b$12$3EDsQEnCaD0FbZOwpdX6l.i83l3e3Za5EAETHGlBizjnkimZYXpR.', NULL, 'employer', 'active'),
('martina', 'Ava Martin', 'ava.martin@kiwibank.co.nz', '$2b$12$HxTN4vM0TwnvMTJ4AxpL7.IeFPqxMC832dAbOvsmjtTDdq7YBAPbC', NULL, 'employer', 'active');

-- Insert 5 employers into employer table (user_id 3-7)
INSERT INTO employer (user_id, company_name, company_description, website, logo_path) VALUES
(3, 'Xero', 'Cloud-based accounting software company for small and medium-sized businesses', 'https://www.xero.com', NULL),
(4, 'Fonterra', 'Multinational dairy cooperative and one of the world\'s largest dairy exporters', 'https://www.fonterra.com', NULL),
(5, 'Trade Me', 'New Zealand\'s largest online marketplace and classified advertising website', 'https://www.trademe.co.nz', NULL),
(6, 'Fisher & Paykel Healthcare', 'Medical device company specializing in respiratory care and acute care products', 'https://www.fphcare.com', NULL),
(7, 'Kiwibank', 'New Zealand-owned bank providing personal and business banking services', 'https://www.kiwibank.co.nz', NULL);

-- Insert 20 students into user table
INSERT INTO user (username, full_name, email, password_hash, profile_image, role, status) VALUES
('kingc', 'Charlotte King', 'charlotte.king@aucklanduni.ac.nz', '$2b$12$EXJro1H0.q3NF8U9Ex2SkuoDrVQ6zMO1pLyVQxUoTWKe5.QN02WO6', NULL, 'student', 'active'),
('leej', 'James Lee', 'james.lee@otago.ac.nz', '$2b$12$au5Gq3vrfK8AN3OmU68uL.NLods9.IcQVK0IL0gW1ReDqDbXTEEtm', NULL, 'student', 'active'),
('walkera', 'Amelia Walker', 'amelia.walker@canterbury.ac.nz', '$2b$12$aK2n59irmgqtu0SwDfTy0egaCxzF6LYVe7DNAR5jX.nR65wNeszPe', NULL, 'student', 'active'),
('hallb', 'Benjamin Hall', 'benjamin.hall@waikato.ac.nz', '$2b$12$ItyfcK4IPPuujUtXHwDDz.Hya1wEpvuXPWQ83n51G4SdCXo8Tn2Hi', NULL, 'student', 'active'),
('allenm', 'Mia Allen', 'mia.allen@massey.ac.nz', '$2b$12$Lx5e5bbLtaJjNi6380AabeJeEb56Tad8B7vY5FId/GSGyWRUA0hri', NULL, 'student', 'active'),
('youngl', 'Lucas Young', 'lucas.young@victoria.ac.nz', '$2b$12$qEYoojVvCg/liSSz3umhy.sBulXnnwp0wpwW2POD6UFMyAKsNPeWq', NULL, 'student', 'active'),
('scotte', 'Ella Scott', 'ella.scott@lincoln.ac.nz', '$2b$12$fEdt4AqKQdTWURLAzAQC7OfsPsloiZvX5/Yyu9J.ZLFJ.qbTPnBf2', NULL, 'student', 'active'),
('greenh', 'Henry Green', 'henry.green@aut.ac.nz', '$2b$12$wWpEJEqfZJAD5zs8W5HD3.BfNidsPfigTe.YdrOOA224z75MdbZei', NULL, 'student', 'active'),
('adamss', 'Sophie Adams', 'sophie.adams@aucklanduni.ac.nz', '$2b$12$K/bWMZH1O4jIbnnxRiRLsuj6nqn2IOMmHGstWEWAGxKJkLecuOKnS', NULL, 'student', 'active'),
('bakerj', 'Jack Baker', 'jack.baker@otago.ac.nz', '$2b$12$Y33eKgGg65.B3jY0LUJytuKRge7KLcdxgtTByrtn1GI4cKNsp27c2', NULL, 'student', 'active'),
('cartere', 'Emily Carter', 'emily.carter@canterbury.ac.nz', '$2b$12$8iIqhOoqiqKHcJ33njQozuquSKNyI0u/mr4/BAvPlFNoJlPjrFUg.', NULL, 'student', 'active'),
('evansw', 'William Evans', 'william.evans@waikato.ac.nz', '$2b$12$Olvioav98EFHIAfMIOesWe2pQ9YAM8e9PY.pHB688ngXxguqcDPhq', NULL, 'student', 'active'),
('turnerg', 'Grace Turner', 'grace.turner@massey.ac.nz', '$2b$12$qhjamlXKlXqvTw19b7xfn.CDzAo6iCgRCrSX34Yn3BJrdNCAJAjla', NULL, 'student', 'active'),
('phillipsl', 'Leo Phillips', 'leo.phillips@victoria.ac.nz', '$2b$12$FrIhXqRvOrbq6Q.pU3eYJOZEmwBbwnfeCahNCMNRr8Xrh2OKKFpbu', NULL, 'student', 'active'),
('parkerc', 'Chloe Parker', 'chloe.parker@lincoln.ac.nz', '$2b$12$X1LKC25wWYJKowa8KeCFMeFHOymOP.lGnOwbddjMo3xx7hDCGHuVe', NULL, 'student', 'active'),
('campbella', 'Alexander Campbell', 'alexander.campbell@aut.ac.nz', '$2b$12$R8iTd.apeE/d7YcTJWO1UO5T.IftL7kXUy8ug3oCtGs7ZYoDwcRUq', NULL, 'student', 'active'),
('mitchelli', 'Isabella Mitchell', 'isabella.mitchell@aucklanduni.ac.nz', '$2b$12$GfD26sjt4k95C/rGn/AUheP7Zht21SoXzUiPUhnd9wTMIXNHlx3sm', NULL, 'student', 'active'),
('robertsm', 'Mason Roberts', 'mason.roberts@otago.ac.nz', '$2b$12$eIAx00Ecp4zkPD.SyhnqCezYGj2WMoSBqvhc37.OIv77B1vbgxbdW', NULL, 'student', 'active'),
('collinsh', 'Harper Collins', 'harper.collins@canterbury.ac.nz', '$2b$12$km2bi0jwqqqm3ekAni/7QewQmiKmVzlP2n3rLN9mgOBnStc/7H6Ka', NULL, 'student', 'active'),
('stewarte', 'Ethan Stewart', 'ethan.stewart@waikato.ac.nz', '$2b$12$V2B.ha4dtugspvg6fk/VquM3hecEkGJG.4Pw22IxjkvG7/nvT9QJe', NULL, 'student', 'active');

-- Insert 20 students into student table (user_id 8-27)
INSERT INTO student (user_id, university, course, resume_path) VALUES
(8, 'University of Auckland', 'Computer Science', NULL),
(9, 'University of Otago', 'Information Science', NULL),
(10, 'University of Canterbury', 'Software Engineering', NULL),
(11, 'University of Waikato', 'Data Science', NULL),
(12, 'Massey University', 'Business Information Systems', NULL),
(13, 'Victoria University of Wellington', 'Cyber Security', NULL),
(14, 'Lincoln University', 'Agricultural Science', NULL),
(15, 'Auckland University of Technology', 'IT Service Science', NULL),
(16, 'University of Auckland', 'Artificial Intelligence', NULL),
(17, 'University of Otago', 'Bioinformatics', NULL),
(18, 'University of Canterbury', 'Computer Engineering', NULL),
(19, 'University of Waikato', 'Software Development', NULL),
(20, 'Massey University', 'Information Technology', NULL),
(21, 'Victoria University of Wellington', 'Network Engineering', NULL),
(22, 'Lincoln University', 'Environmental Science', NULL),
(23, 'Auckland University of Technology', 'Web Development', NULL),
(24, 'University of Auckland', 'Data Analytics', NULL),
(25, 'University of Otago', 'Health Informatics', NULL),
(26, 'University of Canterbury', 'Robotics', NULL),
(27, 'University of Waikato', 'Cloud Computing', NULL);

-- Insert 20 internships from the 5 companies
INSERT INTO internship (company_id, title, description, category, location, duration, skills_required, deadline, stipend, number_of_openings, additional_req) VALUES
-- Xero internships (company_id = 1)
(1, 'Software Development Intern', 'Work on cloud-based accounting software features and API development', 'Full-time', 'Wellington', '12 weeks', 'Java, React, REST APIs, Agile development', '2024-03-15', '$800/week', 2, 'Portfolio of personal projects required'),
(1, 'Data Analytics Intern', 'Analyze customer usage patterns and create business intelligence dashboards', 'Full-time', 'Auckland', '10 weeks', 'Python, SQL, Tableau, Data visualization', '2024-03-20', '$750/week', 1, 'Experience with statistical analysis preferred'),
(1, 'DevOps Engineering Intern', 'Support cloud infrastructure and CI/CD pipeline development', 'Part-time', 'Wellington',  '14 weeks', 'AWS, Docker, Kubernetes, Jenkins', '2024-03-10', '$850/week', 1, 'AWS certification preferred'),
(1, 'UX/UI Design Intern', 'Design user interfaces for accounting software features', 'Part-time', 'Auckland', '12 weeks',  'Figma, Adobe Creative Suite, User research', '2024-03-25', '$700/week', 2, 'Design portfolio showcasing mobile and web projects'),

-- Fonterra internships (company_id = 2)
(2, 'Supply Chain Analytics Intern', 'Optimize dairy supply chain using data analytics and machine learning', 'Full-time', 'Auckland', '16 weeks', 'Python, R, Excel, Supply chain knowledge', '2024-04-01', '$650/week', 1, 'Interest in agricultural technology'),
(2, 'Agricultural Technology Intern', 'Develop IoT solutions for dairy farm monitoring and automation','Full-time', 'Hamilton', '12 weeks', 'IoT, Sensors, Arduino, Data analysis', '2024-03-30', '$700/week', 2, 'Background in agricultural or environmental science'),
(2, 'Quality Assurance Intern', 'Implement quality control systems for dairy product testing', 'Part-time', 'Palmerston North', '10 weeks', 'Laboratory skills, Statistical analysis, Quality systems', '2024-04-05', '$600/week', 1, 'Chemistry or food science background preferred'),
(2, 'Digital Marketing Intern', 'Manage social media campaigns for Fonterra brands', 'Part-time', 'Auckland', '8 weeks', 'Social media, Content creation, Marketing analytics', '2024-04-10', '$550/week', 1, 'Portfolio of social media campaigns'),

-- Trade Me internships (company_id = 3)
(3, 'Full Stack Developer Intern', 'Build new features for New Zealand\'s largest marketplace platform', 'Part-time', 'Wellington', '12 weeks', 'C#, .NET, JavaScript, SQL Server', '2024-03-18', '$800/week', 3, 'Experience with e-commerce platforms preferred'),
(3, 'Mobile App Development Intern', 'Develop features for Trade Me mobile applications', 'Full-time', 'Wellington', '14 weeks', 'Swift, Kotlin, React Native, Mobile UI/UX', '2024-03-22', '$780/week', 2, 'Published mobile app or strong portfolio'),
(3, 'Data Science Intern', 'Build recommendation engines and fraud detection systems', 'Part-time', 'Wellington', '16 weeks', 'Python, Machine Learning, TensorFlow, Big Data', '2024-03-12', '$850/week', 1, 'Machine learning project experience required'),
(3, 'Cybersecurity Intern', 'Strengthen platform security and conduct vulnerability assessments', 'Full-time', 'Wellington', '12 weeks', 'Penetration testing, Security frameworks, Risk assessment', '2024-03-28', '$820/week', 1, 'Security certification or relevant coursework'),

-- Fisher & Paykel Healthcare internships (company_id = 4)
(4, 'Biomedical Engineering Intern', 'Design and test respiratory care medical devices', 'Full-time', 'Auckland', '16 weeks', 'CAD, MATLAB, Medical device regulations, Testing protocols', '2024-04-15', '$750/week', 2, 'Engineering degree with biomedical focus'),
(4, 'Software Engineering Intern', 'Develop embedded software for medical devices', 'Full-time', 'Auckland', '14 weeks', 'C++, Embedded systems, Real-time programming, Medical standards', '2024-04-08', '$800/week', 1, 'Experience with embedded systems required'),
(4, 'Data Analytics Intern', 'Analyze clinical data to improve device performance and patient outcomes', 'Full-time', 'Auckland', '12 weeks', 'R, Python, Statistical analysis, Clinical data', '2024-04-12', '$720/week', 1, 'Healthcare or statistics background preferred'),
(4, 'Regulatory Affairs Intern', 'Support medical device regulatory submissions and compliance', 'Part-time', 'Auckland', '10 weeks', 'Regulatory knowledge, Documentation, Attention to detail', '2024-04-20', '$650/week', 1, 'Interest in healthcare regulation'),

-- Kiwibank internships (company_id = 5)
(5, 'Fintech Development Intern', 'Build digital banking features and mobile payment solutions', 'Part-time', 'Wellington', '12 weeks', 'Java, Spring, Microservices, Financial systems', '2024-03-14', '$780/week', 2, 'Interest in financial technology'),
(5, 'Cybersecurity Analyst Intern', 'Monitor and respond to security threats in banking systems', 'Part-time', 'Wellington', '14 weeks', 'Security monitoring, Incident response, Risk analysis', '2024-03-16', '$800/week', 1, 'Cybersecurity coursework or certification'),
(5, 'Data Analyst Intern', 'Analyze customer financial data to improve banking services', 'Full-time', 'Auckland', '10 weeks', 'SQL, Python, Banking analytics, Customer insights', '2024-03-21', '$720/week', 1, 'Experience with financial data preferred'),
(5, 'Digital Marketing Intern', 'Develop digital marketing campaigns for banking products', 'Full-time', 'Wellington', '8 weeks', 'Digital marketing, SEO, Content strategy, Analytics', '2024-03-26', '$600/week', 1, 'Marketing or communications background');


-- Updated INSERT statements for application table with Coverletter and resume_path
INSERT INTO application (student_id, internship_id, Coverletter, app_resume_path, status, feedback) VALUES
-- Multiple applications for popular internships
(1, 1, 'I am excited to apply for the Software Development Intern position. My experience with Java and React makes me a strong candidate for this role.', 'resume_1.pdf', 'pending', NULL),
(2, 1, 'Dear Hiring Manager, I am passionate about cloud-based accounting software and would love to contribute to your development team. My portfolio demonstrates my technical abilities.', 'resume_2.pdf', 'accepted', 'Strong technical skills and impressive portfolio'),
(3, 9, 'I am writing to express my interest in the Full Stack Developer position at Trade Me. My experience with C# and .NET aligns perfectly with your requirements.', 'resume_3.pdf', 'pending', NULL),
(4, 9, 'Dear Trade Me team, I am excited about the opportunity to work on New Zealand''s largest marketplace platform. My e-commerce background would be valuable.', 'resume_4.pdf', 'pending', NULL),
(5, 9, 'I would like to apply for the Full Stack Developer internship. Although I am still developing my mobile skills, I am eager to learn and contribute.', 'resume_5.pdf', 'rejected', 'Lacks required mobile development experience'),
(6, 11, 'Dear Hiring Manager, I am passionate about data science and machine learning. My background in TensorFlow and Python makes me ideal for this role.', 'resume_6.pdf', 'accepted', 'Excellent machine learning background'),
(7, 3, 'I am interested in the DevOps Engineering Intern position at Xero. My knowledge of AWS and Docker would contribute to your cloud infrastructure.', 'resume_7.pdf', 'pending', NULL),
(8, 3, 'Dear Xero team, I am excited about cloud infrastructure and CI/CD pipelines. I am committed to expanding my AWS expertise.', 'resume_8.pdf', 'rejected', 'Insufficient AWS experience'),
(9, 6, 'I am writing to apply for the Agricultural Technology Intern position. My interest in IoT and sustainable technology aligns with Fonterra''s mission.', 'resume_9.pdf', 'pending', NULL),
(10, 6, 'Dear Fonterra team, I am passionate about agricultural innovation and would love to develop IoT solutions for dairy farm automation.', 'resume_10.pdf', 'accepted', 'Great fit for agricultural technology role'),
(11, 13, 'I am excited to apply for the Biomedical Engineering Intern position. My CAD skills and interest in medical devices make me a strong candidate.', 'resume_11.pdf', 'pending', NULL),
(12, 16, 'Dear Kiwibank team, I am passionate about fintech and digital banking. My Java and Spring experience would contribute to your development projects.', 'resume_12.pdf', 'accepted', 'Strong fintech interest and Java skills'),
(13, 12, 'I would like to apply for the Cybersecurity Intern position. My interest in platform security and risk assessment aligns with your needs.', 'resume_13.pdf', 'pending', NULL),
(14, 2, 'Dear Xero team, I am interested in the Data Analytics Intern position. I am eager to work with customer usage patterns and business intelligence.', 'resume_14.pdf', 'rejected', 'Looking for more advanced data visualization skills'),
(15, 17, 'I am writing to express my interest in the Cybersecurity Analyst Intern position at Kiwibank. My coursework in cybersecurity prepares me for this role.', 'resume_15.pdf', 'pending', NULL),
(16, 17, 'Dear Kiwibank team, I am passionate about banking security and incident response. I would love to contribute to your cybersecurity efforts.', 'resume_16.pdf', 'pending', NULL),
(17, 5, 'I am excited to apply for the Supply Chain Analytics Intern position. My analytical skills and interest in agricultural technology make me ideal for this role.', 'resume_17.pdf', 'accepted', 'Excellent analytical skills for supply chain optimization'),
(18, 19, 'Dear Kiwibank team, I am interested in the Data Analyst Intern position. My SQL and Python skills would contribute to your customer insights projects.', 'resume_18.pdf', 'pending', NULL),
(19, 20, 'I would like to apply for the Digital Marketing Intern position. My background in digital marketing and SEO aligns with your requirements.', 'resume_19.pdf', 'pending', NULL),
(20, 4, 'Dear Xero team, I am passionate about UX/UI design and would love to work on accounting software interfaces. I am committed to improving my user research skills.', 'resume_20.pdf', 'rejected', 'Portfolio needs more user research examples');
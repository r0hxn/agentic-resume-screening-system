"""
Script to generate sample PDF resumes for testing.
Run this to create test resumes in the samples/resumes folder.
"""
import os
import fitz  # PyMuPDF


def create_pdf_resume(filename: str, content: str):
    """Create a simple PDF resume with the given content."""
    doc = fitz.open()
    page = doc.new_page()
    
    # Insert text
    text_rect = fitz.Rect(50, 50, 550, 800)
    page.insert_textbox(text_rect, content, fontsize=11, fontname="helv")
    
    # Save
    output_path = os.path.join("samples", "resumes", filename)
    doc.save(output_path)
    doc.close()
    print(f"[OK] Created: {output_path}")


# Sample resume 1: Strong Backend Engineer (Good Fit)
backend_resume = """
ALEX JOHNSON
Backend Software Engineer

Email: alex.johnson@email.com
Phone: (555) 123-4567
LinkedIn: linkedin.com/in/alexjohnson
GitHub: github.com/alexjohnson

SUMMARY
Experienced backend engineer with 5 years of expertise in Python, building scalable APIs and microservices. Passionate about clean code and system design.

EXPERIENCE

Senior Backend Engineer | TechCorp Inc. | 2021 - Present (3 years)
- Designed and implemented RESTful APIs serving 10M+ requests/day using FastAPI
- Built microservices architecture with Docker and Kubernetes
- Managed PostgreSQL databases with query optimization
- Implemented CI/CD pipelines using GitHub Actions
- Led a team of 4 engineers on payment integration project

Backend Developer | StartupXYZ | 2019 - 2021 (2 years)
- Developed Python backend services using Django REST Framework
- Integrated RabbitMQ for async task processing
- Deployed services to AWS (EC2, RDS, S3)
- Wrote comprehensive unit and integration tests

SKILLS
Languages: Python, JavaScript, SQL, Go
Frameworks: FastAPI, Django, Flask
Databases: PostgreSQL, MySQL, Redis, MongoDB
Tools: Docker, Kubernetes, Git, GitHub Actions
Cloud: AWS (EC2, RDS, S3, Lambda), GCP basics
Other: REST APIs, Microservices, System Design, Agile/Scrum

EDUCATION
B.S. Computer Science | State University | 2019
GPA: 3.7/4.0

CERTIFICATIONS
- AWS Certified Developer Associate
- Python Professional Certificate
"""

# Sample resume 2: Junior Frontend Developer (Partial Fit for Backend role)
frontend_resume = """
SARAH MARTINEZ
Frontend Developer

Email: sarah.m@email.com
Phone: (555) 987-6543

SUMMARY
Creative frontend developer with 2 years of experience building responsive web applications with React and modern JavaScript.

EXPERIENCE

Frontend Developer | WebAgency | 2022 - Present (2 years)
- Built responsive web applications using React.js and TypeScript
- Implemented state management with Redux
- Integrated REST APIs for data fetching
- Created reusable component library
- Collaborated with designers for pixel-perfect implementations

Web Development Intern | LocalBusiness | 2021 - 2022 (1 year)
- Built landing pages using HTML, CSS, JavaScript
- Basic Python scripting for data tasks
- Learned Git version control

SKILLS
Frontend: React.js, TypeScript, JavaScript, HTML5, CSS3
State Management: Redux, Context API
Styling: Tailwind CSS, SASS, CSS Modules
Tools: Git, npm, Webpack, Figma
Basic: Python, REST APIs, SQL

EDUCATION
B.A. Web Development | Community College | 2021

PROJECTS
- E-commerce Site: React + Node.js shopping platform
- Portfolio Website: Personal site with animations
"""

# Sample resume 3: Marketing Professional (Poor Fit for Engineering)
marketing_resume = """
MICHAEL BROWN
Marketing Manager

Email: m.brown@email.com
Phone: (555) 456-7890

SUMMARY
Results-driven marketing professional with 6 years of experience in digital marketing, brand management, and content strategy.

EXPERIENCE

Marketing Manager | BrandCo | 2020 - Present (4 years)
- Led digital marketing campaigns with $1M+ budget
- Increased social media engagement by 150%
- Managed team of 5 marketing specialists
- Developed content strategy across channels
- Analyzed marketing metrics and KPIs

Marketing Specialist | AdAgency | 2018 - 2020 (2 years)
- Created marketing content for Fortune 500 clients
- Managed email marketing campaigns
- Conducted market research and competitor analysis
- Used CRM tools (Salesforce, HubSpot)

SKILLS
Marketing: Digital Marketing, SEO, SEM, Social Media
Tools: Google Analytics, HubSpot, Salesforce, Mailchimp
Content: Copywriting, Content Strategy, Brand Management
Other: Team Leadership, Budget Management, Data Analysis

EDUCATION
MBA Marketing | Business School | 2018
B.A. Communications | University | 2016

CERTIFICATIONS
- Google Analytics Certified
- HubSpot Inbound Marketing
"""

if __name__ == "__main__":
    # Create sample resumes
    create_pdf_resume("backend_engineer.pdf", backend_resume)
    create_pdf_resume("frontend_developer.pdf", frontend_resume)
    create_pdf_resume("marketing_manager.pdf", marketing_resume)
    print("\n[SUCCESS] All sample resumes created successfully!")


# ResumeIQ AI

An AI-powered full-stack resume analysis platform that helps job seekers evaluate resumes against job descriptions, identify skill gaps, and prepare for interviews using Google Gemini AI.

![React](https://img.shields.io/badge/React-Frontend-61DAFB)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688)
![Python](https://img.shields.io/badge/Python-3.13-3776AB)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-4169E1)
![Gemini](https://img.shields.io/badge/Google-Gemini_AI-4285F4)
![Deployment](https://img.shields.io/badge/Deployment-Live-brightgreen)

## Live Demo

- **Website:** https://resume-iq-ai-delta.vercel.app/
- **Backend API:** https://resumeiq-ai-xw59.onrender.com/
- **API Documentation:** https://resumeiq-ai-xw59.onrender.com/docs

> The application uses free-tier cloud hosting. The backend may take 50 seconds or more to respond after periods of inactivity.

## Project Overview

ResumeIQ AI simplifies the job application process by providing personalized resume feedback, estimated job compatibility scores, actionable recommendations, and downloadable PDF reports.

The platform includes secure user authentication, persistent PostgreSQL storage, private analysis history, and daily AI usage limits.

It is designed as an end-to-end full-stack portfolio project demonstrating frontend development, backend engineering, database management, generative AI integration, authentication, and cloud deployment.

## Features

- AI-powered resume analysis using Google Gemini
- Resume and job description comparison
- Estimated job compatibility score
- Matching and missing skills identification
- Professional summary generation
- Resume strengths and weaknesses analysis
- Personalized improvement recommendations
- AI-generated interview questions
- Downloadable PDF analysis reports
- User registration and login
- JWT-based authentication
- Argon2 password hashing
- Private analysis history
- Saved report retrieval and deletion
- Persistent cloud database
- PDF file validation
- API rate limiting
- Persistent daily AI quota protection
- Basic personal information redaction
- Responsive mobile-friendly interface
- Centralized API error handling

## Technology Stack

| Category | Technology |
|----------|------------|
| Frontend | React.js, JavaScript, HTML, CSS |
| Build Tool | Vite |
| Backend | Python, FastAPI |
| Generative AI | Google Gemini |
| Database | PostgreSQL |
| Database Hosting | Neon |
| Database Driver | Psycopg |
| Authentication | JWT, Argon2 |
| PDF Extraction | PyMuPDF |
| PDF Generation | jsPDF |
| Rate Limiting | SlowAPI |
| API Documentation | Swagger UI |
| Frontend Hosting | Vercel |
| Backend Hosting | Render |
| Version Control | Git, GitHub |

## System Architecture

```mermaid
flowchart TD
    A[User] --> B[React Frontend - Vercel]
    B -->|HTTPS REST API| C[FastAPI Backend - Render]
    C --> D[JWT Authentication]
    C --> E[PDF Validation and Text Extraction]
    E --> F[Personal Information Redaction]
    F --> G[Google Gemini AI]
    G --> C
    C --> H[PostgreSQL - Neon]
    C --> I[Persistent AI Quota Protection]
    I --> H
    C --> B
    B --> J[Analysis Dashboard]
    J --> K[Downloadable PDF Report]
    H --> C
```

## How It Works

1. Register or log in to the application.
2. Upload a resume in PDF format.
3. Enter the target job description.
4. The backend validates the request and checks AI usage limits.
5. Resume text is extracted using PyMuPDF.
6. Basic email and phone number redaction is performed.
7. Google Gemini analyzes the resume against the job description.
8. The application displays structured feedback and an estimated match score.
9. Users can download their analysis as a PDF report.
10. Reports are saved in the user's private analysis history when database saving succeeds.

## Project Structure

```text
ResumeIQ-AI/
|
|-- backend/
|   |-- ai_quota.py
|   |-- analyzer.py
|   |-- auth.py
|   |-- database.py
|   |-- error_handlers.py
|   |-- main.py
|   |-- rate_limiter.py
|   |-- routes_auth.py
|   |-- requirements.txt
|   |-- .env.example
|
|-- frontend/
|   |-- public/
|   |-- src/
|   |   |-- App.jsx
|   |   |-- App.css
|   |   |-- Auth.jsx
|   |   |-- Auth.css
|   |   |-- History.jsx
|   |   |-- downloadReport.js
|   |   |-- main.jsx
|   |   |-- index.css
|   |-- package.json
|   |-- vite.config.js
|   |-- .env.example
|
|-- screenshots/
|-- .gitignore
|-- README.md
```

## Installation and Setup

### Prerequisites

- Python 3.13
- Node.js 22
- npm
- Git
- Google Gemini API key
- PostgreSQL database or Neon account

### 1. Clone the Repository

```bash
git clone https://github.com/SomrajS/ResumeIQ-AI.git
cd ResumeIQ-AI
```

### 2. Backend Setup

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create a `.env` file inside the backend directory.

```env
GEMINI_API_KEY=your_gemini_api_key_here
JWT_SECRET_KEY=your_generated_secret_key_here
DATABASE_URL=your_postgresql_connection_string_here
FRONTEND_URL=http://localhost:5173
GLOBAL_AI_DAILY_LIMIT=10
USER_AI_DAILY_LIMIT=3
```

Generate a secure JWT secret:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Store the generated secret in the backend `.env` file.

Initialize the database:

```bash
python database.py
```

Start the backend server:

```bash
python -m uvicorn main:app --reload
```

Backend URL:

http://127.0.0.1:8000

Swagger API documentation:

http://127.0.0.1:8000/docs

### 3. Frontend Setup

Open a separate terminal from the repository root.

```bash
cd frontend
npm install
```

Create a `.env` file inside the frontend directory.

```env
VITE_API_URL=http://127.0.0.1:8000
```

Start the frontend:

```bash
npm run dev
```

Frontend URL:

http://localhost:5173

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | / | Backend health check |
| POST | /register | Register a new user |
| POST | /login | Authenticate a user |
| GET | /me | Get authenticated user |
| POST | /extract-resume | Extract PDF resume text |
| POST | /analyze-resume | Generate AI resume analysis |
| GET | /history | Retrieve private analysis history |
| GET | /history/{analysis_id} | Retrieve a saved report |
| DELETE | /history/{analysis_id} | Delete a saved report |

## Database Integration

The application uses PostgreSQL hosted on Neon for persistent cloud storage.

Database functionality includes:

- User account storage
- Hashed password storage
- Resume analysis history
- Structured JSON analysis results
- User-specific report retrieval
- Report deletion
- Persistent AI usage tracking
- Parameterized SQL queries

The project was originally developed using SQLite and subsequently migrated to PostgreSQL for cloud deployment.

## Security Features

- Argon2 password hashing
- JWT-based access tokens
- Authenticated API endpoints
- User-specific database queries
- Parameterized SQL queries
- Environment variable management
- PDF file size and format validation
- API rate limiting
- Persistent daily AI quota protection
- Basic email and phone number redaction
- Restricted CORS configuration
- HTTPS communication in production
- Exclusion of confidential files from Git

API keys, database credentials, and JWT secrets must never be committed to the repository.

## AI Usage and Quota Protection

The application implements configurable daily AI usage limits to help prevent excessive API consumption.

| Configuration | Example Limit |
|---------------|---------------|
| Global daily AI analysis limit | 10 |
| Per-user daily AI analysis limit | 3 |
| Maximum PDF file size | 5 MB |
| Maximum job description length | 15,000 characters |

Daily AI usage is tracked persistently in PostgreSQL.

Additional request-level rate limiting is implemented using SlowAPI.

Actual limits depend on the deployed environment configuration and Google Gemini API quotas.

## Cloud Deployment

| Component | Platform | Plan |
|-----------|----------|------|
| Frontend | Vercel | Hobby |
| Backend | Render | Free |
| Database | Neon | Free |
| AI Integration | Google Gemini | Free-tier usage |
| Source Code | GitHub | Public repository |

### Backend Deployment - Render

| Setting | Value |
|---------|-------|
| Runtime | Python |
| Root Directory | backend |
| Build Command | pip install -r requirements.txt |
| Start Command | python -m uvicorn main:app --host 0.0.0.0 --port $PORT |
| Health Check Path | / |
| Instance Type | Free |

Backend environment variables are configured securely through the Render dashboard.

### Frontend Deployment - Vercel

| Setting | Value |
|---------|-------|
| Framework | Vite |
| Root Directory | frontend |
| Install Command | npm install |
| Build Command | npm run build |
| Output Directory | dist |

Frontend environment variable:

```env
VITE_API_URL=https://resumeiq-ai-xw59.onrender.com
```

The backend `FRONTEND_URL` environment variable is configured with the production Vercel website URL.

## Production Build

```bash
cd frontend
npm run build
npm run preview
```

## Deployment Status

- [x] Frontend development
- [x] Backend development
- [x] Google Gemini AI integration
- [x] JWT authentication
- [x] PostgreSQL database migration
- [x] Private analysis history
- [x] PDF report generation
- [x] Responsive user interface
- [x] Persistent AI quota protection
- [x] GitHub repository setup
- [x] Render backend deployment
- [x] Vercel frontend deployment
- [x] Neon cloud database integration
- [x] Public website deployment
- [ ] Comprehensive automated testing
- [ ] Advanced production security hardening

## Website Screenshots

### Login Page

![Login](screenshots/login.png)

### Registration Page

![Registration](screenshots/register.png)

### Homepage

![Homepage](screenshots/home.png)

### Resume Analyzer

![Analyzer](screenshots/analyzer.png)

### Resume Match Score

![Match Score](screenshots/match_score.png)

### Skill Gap Analysis

![Skills Analysis](screenshots/skills_analysis.png)

### AI Recommendations

![Recommendations](screenshots/recommendations.png)

### Interview Preparation

![Interview Questions](screenshots/interview_questions.png)

### Analysis History

![History](screenshots/history.png)

### PDF Report

![PDF Report](screenshots/pdf_report.png)

### Mobile Responsive View

![Mobile View](screenshots/mobile-view.png)

## Key Learning Outcomes

This project demonstrates practical experience in:

- Full-stack web application development
- REST API design and integration
- Generative AI API integration
- User authentication and authorization
- Relational database design
- SQLite to PostgreSQL migration
- PDF document processing
- Responsive frontend development
- API usage and quota management
- Cloud deployment and configuration
- Environment variable management
- Git and GitHub version control
- Application debugging and troubleshooting

## Future Enhancements

- AI-powered resume rewriting
- Cover letter generation
- Professional resume templates
- Interview preparation chatbot
- OAuth authentication
- Password reset functionality
- Email verification
- Persistent distributed request rate limiting
- Automated testing and CI/CD
- Improved personal information redaction
- Account and personal data deletion controls
- Advanced monitoring and observability

## Privacy and Limitations

- Resume text and job descriptions are sent to Google Gemini for analysis.
- Users should remove sensitive personal information before uploading documents.
- Basic email and phone number redaction does not guarantee complete anonymization.
- Users should review Google's applicable AI data usage and privacy terms.
- The generated match score is an AI-based estimate, not an official ATS score or a guarantee of employment.
- AI-generated recommendations may contain errors and should be reviewed before use.
- Free-tier hosting may introduce cold starts, resource limitations, and service interruptions.
- AI analysis availability depends on application limits and provider quotas.
- Free-tier availability and provider policies may change.
- This application is a portfolio project and requires additional security hardening before unrestricted production use.

## Author

**Somraj Sarkar**

B.Tech in Information Technology

Vellore Institute of Technology (VIT), Vellore

- GitHub: https://github.com/SomrajS
- Live Project: https://resume-iq-ai-delta.vercel.app/

## Acknowledgements

- Google Gemini
- FastAPI
- React
- Vite
- PostgreSQL
- Neon
- Render
- Vercel
- PyMuPDF
- jsPDF
- SlowAPI

---

Developed by Somraj Sarkar as a full-stack AI-powered portfolio project.


# ResumeIQ AI

An AI-powered full-stack resume analysis platform that helps job seekers evaluate their resumes against job descriptions, identify skill gaps, and prepare for interviews using Google Gemini AI.

## Project Overview

ResumeIQ AI simplifies the job application process by providing personalized resume feedback, estimated job compatibility scores, actionable recommendations, and downloadable PDF reports.

The application includes user authentication and private analysis history, allowing users to manage their previous resume assessments.

## Features

- AI-powered resume analysis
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
- PDF file validation
- API rate limiting
- Responsive mobile-friendly interface
- Centralized API error handling

## Technology Stack

| Category | Technology |
|----------|------------|
| Frontend | React.js, JavaScript, HTML, CSS |
| Build Tool | Vite |
| Backend | Python, FastAPI |
| Generative AI | Google Gemini |
| Database | SQLite |
| Authentication | JWT, Argon2 |
| PDF Extraction | PyMuPDF |
| PDF Generation | jsPDF |
| Rate Limiting | SlowAPI |
| API Documentation | Swagger UI |
| Version Control | Git, GitHub |

## System Architecture

```mermaid
flowchart TD
    A[User] --> B[React Frontend]
    B --> C[FastAPI Backend]
    C --> D[JWT Authentication]
    C --> E[PDF Text Extraction]
    E --> F[Google Gemini AI]
    F --> C
    C --> G[SQLite Database]
    C --> B
    B --> H[Analysis Dashboard]
    H --> I[Downloadable PDF Report]
```

## How It Works

1. Register or log in to the application.
2. Upload a resume in PDF format.
3. Enter the target job description.
4. The backend validates and extracts resume text.
5. Google Gemini analyzes the resume against the job description.
6. The application displays structured feedback and an estimated match score.
7. Users can download their analysis as a PDF report.
8. Reports are saved in the user's private analysis history when database saving succeeds.

## Project Structure

```text
ResumeIQ-AI/
|
|-- backend/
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

Create a `.env` file using `.env.example` as a reference.

```env
GEMINI_API_KEY=your_gemini_api_key_here
JWT_SECRET_KEY=your_generated_secret_key_here
```

Generate a secure JWT secret:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Store the generated secret in the backend `.env` file.

Start the backend server:

```bash
python -m uvicorn main:app --reload
```

Backend URL:

http://127.0.0.1:8000

Swagger API documentation:

http://127.0.0.1:8000/docs

### 3. Frontend Setup

Open a separate terminal.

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

## Security Features

- Argon2 password hashing
- JWT-based access tokens
- Authenticated API endpoints
- User-specific database queries
- Environment variable management
- PDF file size and format validation
- API rate limiting
- Basic email and phone number redaction
- Restricted CORS configuration
- Exclusion of confidential files from Git

## API Rate Limits

| Endpoint | Limit |
|----------|-------|
| Resume Analysis | 3/minute and 10/day |
| Login | 5/minute |
| Registration | 3/minute |
| PDF Extraction | 5/minute |
| History Retrieval | 30/minute |
| Report Deletion | 10/minute |

Rate limits are IP-based and stored in memory.

## Production Build

```bash
cd frontend
npm run build
npm run preview
```

## Deployment Status

- Frontend development: Completed
- Backend development: Completed
- AI integration: Completed
- Database integration: Completed
- Authentication: Completed
- Local production build: Completed
- Public deployment: Planned

## Future Enhancements

- AI-powered resume rewriting
- Cover letter generation
- Resume templates
- Interview preparation chatbot
- OAuth authentication
- Password reset functionality
- PostgreSQL database integration
- Persistent distributed rate limiting
- Automated testing and CI/CD
- Improved personal information redaction

## Privacy and Limitations

Resume text and job descriptions are sent to Google Gemini for analysis. Users should remove sensitive personal information before uploading documents.

The generated match score is an AI-based estimate, not an official ATS score or a guarantee of employment.

AI-generated recommendations may contain errors and should be reviewed before use.

The current application is a portfolio project and requires additional security hardening before unrestricted production use.

## Author

**Somraj Sarkar**

B.Tech in Information Technology

Vellore Institute of Technology (VIT), Vellore

GitHub: https://github.com/SomrajS

## Acknowledgements

- Google Gemini
- FastAPI
- React
- Vite
- PyMuPDF
- jsPDF
- SlowAPI



## 📸 Website Screenshots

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

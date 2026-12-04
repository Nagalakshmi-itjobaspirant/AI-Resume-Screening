# AI Resume Screening & Candidate Shortlisting System

## Project Overview

The **AI Resume Screening & Candidate Shortlisting System** is an intelligent application designed to automate the initial resume screening process. It analyzes candidate resumes against a given job description, identifies relevant skills, calculates matching scores, and ranks candidates to help recruiters shortlist suitable applicants efficiently.

The system uses pretrained BERT embeddings and skill-based matching to evaluate resume relevance.

## Features

- Upload multiple candidate resumes in PDF format
- Bulk resume screening using ZIP file uploads
- Extract resume text automatically
- Analyze resumes against a job description
- Generate semantic similarity scores using BERT embeddings
- Identify matching technical skills
- Calculate a hybrid resume matching score
- Rank candidates based on their matching scores
- Display candidate details in a recruiter-friendly dashboard
- REST API built with FastAPI
- Interactive API testing through Swagger UI

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend development |
| BERT | Text embeddings and semantic similarity |
| FastAPI | REST API development |
| PyPDF2 | PDF text extraction |
| NumPy | Numerical operations |
| Scikit-learn | Cosine similarity |
| HTML | Frontend structure |
| CSS | Frontend styling |
| JavaScript | Frontend functionality |
| VS Code | Development environment |

## How It Works

1. The recruiter uploads candidate resumes in PDF or ZIP format.
2. The system extracts text from the resumes.
3. The recruiter provides a job description.
4. Pretrained BERT generates text embeddings for resumes and the job description.
5. The system calculates semantic similarity between each resume and the job description.
6. Required skills are identified and compared with candidate skills.
7. A hybrid matching score is calculated using semantic similarity and skill coverage.
8. Candidates are ranked based on their matching scores.

### Matching Score

The system combines semantic similarity and skill coverage:

`Final Match Score = (Semantic Similarity × 0.20) + (Skill Coverage × 0.80)`

This score is intended to support initial screening and does not represent a definitive assessment of a candidate's qualifications.

## Project Structure

```text
AI-Resume-Screening/
│
├── Frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── main.py
├── FINALPROJECT(2).ipynb
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Nagalakshmi-itjobaspirant/AI-Resume-Screening.git
cd AI-Resume-Screening
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Virtual Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

Install the packages used by the application:

```bash
pip install fastapi uvicorn python-multipart PyPDF2 transformers torch numpy scikit-learn
```

### 5. Run the Backend

```bash
python -m uvicorn main:app --reload
```

### 6. Access the API

Open the Swagger documentation:

http://127.0.0.1:8000/docs

### 7. Run the Frontend

Open the `Frontend` folder in VS Code and run `index.html` using the Live Server extension.

## Future Enhancements

- Improve resume parsing and candidate information extraction
- Expand skill detection using NLP techniques
- Add candidate filtering by experience, education, and technical skills
- Integrate database storage for candidate profiles
- Improve dashboard analytics and reporting
- Explore advanced resume classification and ranking models

## Disclaimer

This project is an AI-assisted resume screening prototype intended to support recruiters during the initial screening process. Its matching scores should not be used as the sole basis for hiring decisions.

## Author

**Nagalakshmi Thupakula**

MCA Graduate | 2026

GitHub: [Nagalakshmi-itjobaspirant](https://github.com/Nagalakshmi-itjobaspirant)

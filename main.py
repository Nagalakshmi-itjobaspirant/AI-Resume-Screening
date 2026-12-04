
import zipfile
from io import BytesIO
from types import SimpleNamespace
from fastapi.openapi.utils import get_openapi
import re
import torch

from transformers import AutoTokenizer, AutoModel
from sklearn.metrics.pairwise import cosine_similarity
from PyPDF2 import PdfReader
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel


# -------------------------------
# 1. Load BERT Model
# -------------------------------

MODEL_NAME = "bert-base-uncased"

app = FastAPI()

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModel.from_pretrained(MODEL_NAME)

model.eval()


# -------------------------------
# 2. CORS Configuration
# -------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -------------------------------
# 3. BERT Embedding Function
# -------------------------------

def get_bert_embeddings(text):

    inputs = tokenizer(
        text,
        padding=True,
        truncation=True,
        max_length=512,
        return_tensors="pt"
    )

    with torch.no_grad():
        outputs = model(**inputs)

    embeddings = outputs.last_hidden_state[:, 0, :]

    return embeddings.numpy()


# -------------------------------
# 4. Home API
# -------------------------------

@app.get("/")
def home():

    return {
        "message": "AI Resume Screening API is running"
    }


# -------------------------------
# 5. Basic Resume API
# -------------------------------

class ResumeData(BaseModel):
    name: str
    skills: str


@app.post("/screen-resume")
def screen_resume(data: ResumeData):

    return {
        "candidate_name": data.name,
        "candidate_skills": data.skills,
        "message": "Resume received successfully"
    }


# -------------------------------
# 6. Skills List
# -------------------------------

skills_list = [
    "Java", "Python", "C", "C++",
    "JavaScript", "HTML", "CSS", "SQL",
    "BERT", "NLP", "Git", "GitHub",
    "Machine Learning", "FastAPI"
]


# -------------------------------
# 7. Process One Resume
# -------------------------------

def analyze_resume(file, job_description):

    reader = PdfReader(file.file)

    resume_text = ""

    for page in reader.pages:
        resume_text += page.extract_text() or ""

    # Extract Email
    email_match = re.search(
        r'[\w.-]+@[\w.-]+\.\w+',
        resume_text
    )

    email = email_match.group() if email_match else "Not found"

    # Extract Phone
    phone_match = re.search(
        r'\b[6-9]\d{9}\b',
        resume_text
    )

    phone = phone_match.group() if phone_match else "Not found"

    # Extract Candidate Name
    # Extract Candidate Name
    # Extract Candidate Name
    name_match = re.search(
        r'(?m)^([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)\s*$',
        resume_text
    )

    candidate_name = (
        name_match.group(1).strip()
        if name_match
        else "Not found"
    )

    
    # -------------------------------
    # Extract Skills from Resume
    # -------------------------------

    extracted_skills = []

    for skill in skills_list:

        if re.search(
            r'\b' + re.escape(skill) + r'\b',
            resume_text,
            re.IGNORECASE
        ):
            extracted_skills.append(skill)

    # -------------------------------
    # Extract Required Skills from JD
    # -------------------------------

    required_skills = []

    for skill in skills_list:

        if re.search(
            r'\b' + re.escape(skill) + r'\b',
            job_description,
            re.IGNORECASE
        ):
            required_skills.append(skill)

    # -------------------------------
    # Find Matched Skills
    # -------------------------------

    matched_skills = []

    for skill in extracted_skills:

        if skill in required_skills:
            matched_skills.append(skill)

    # -------------------------------
    # Calculate Skill Coverage
    # -------------------------------

    if len(required_skills) > 0:

        skill_coverage = (
            len(matched_skills) / len(required_skills)
        ) * 100

    else:

        skill_coverage = 0

    # -------------------------------
    # Generate BERT Embeddings
    # -------------------------------

    resume_embedding = get_bert_embeddings(resume_text)

    jd_embedding = get_bert_embeddings(job_description)

    # -------------------------------
    # Calculate Semantic Similarity
    # -------------------------------

    similarity_score = cosine_similarity(
        resume_embedding,
        jd_embedding
    )

    semantic_similarity = float(
        similarity_score[0][0] * 100
    )

    # Keep Similarity Between 0 and 100
    semantic_similarity = max(
        0,
        min(100, semantic_similarity)
    )

    # -------------------------------
    # Calculate Hybrid Match Score
    # -------------------------------

    match_percentage = (
        semantic_similarity * 0.20
        +
        skill_coverage * 0.80
    )

    match_percentage = round(match_percentage, 2)

    # -------------------------------
    # Return Candidate Details
    # -------------------------------

    return {
        "filename": file.filename,
        "candidate_name": candidate_name,
        "email": email,
        "phone": phone,
        "skills": extracted_skills,
        "required_skills": required_skills,
        "matched_skills": matched_skills,
        "skill_coverage": round(skill_coverage, 2),
        "semantic_similarity": round(semantic_similarity, 2),
        "match_percentage": match_percentage,
        "resume_text": resume_text,
        "message": "Resume parsed successfully"
    }


# -------------------------------
# 8. Bulk Resume Screening API
# -------------------------------

@app.post("/upload-resume")
async def upload_resume(
    files: list[UploadFile] = File(...),
    job_description: str = Form(...)
):

    results = []
    errors = []

    # Analyze Every Uploaded Resume
    for file in files:

        try:

            candidate_result = analyze_resume(
                file,
                job_description
            )

            results.append(candidate_result)

        except Exception as error:

            errors.append({
                "filename": file.filename,
                "error": str(error)
            })

        finally:
            await file.close()

    # Sort Candidates by Hybrid Match Score
    results.sort(
        key=lambda candidate: candidate["match_percentage"],
        reverse=True
    )

    # Assign Rank to Each Candidate
    for index, candidate in enumerate(results):

        candidate["rank"] = index + 1

    # Return Ranked Candidate Results
    return {
        "total_resumes": len(files),
        "screened_count": len(results),
        "failed_count": len(errors),
        "results": results,
        "errors": errors,
        "message": "Bulk resume screening completed"
    }


# -------------------------------
# 9. Custom Swagger File Upload UI
# -------------------------------

def custom_openapi():

    if app.openapi_schema:
        return app.openapi_schema

    schema = get_openapi(
        title=app.title,
        version=app.version,
        routes=app.routes
    )

    for component in schema.get(
        "components", {}
    ).get("schemas", {}).values():

        for prop in component.get(
            "properties", {}
        ).values():

            if prop.get(
                "contentMediaType"
            ) == "application/octet-stream":

                prop.pop(
                    "contentMediaType", None
                )

                prop["format"] = "binary"

            items = prop.get("items", {})

            if items.get(
                "contentMediaType"
            ) == "application/octet-stream":

                items.pop(
                    "contentMediaType", None
                )

                items["format"] = "binary"

    app.openapi_schema = schema

    return app.openapi_schema


app.openapi = custom_openapi


# -------------------------------
# 10. Bulk Resume Screening from ZIP
# -------------------------------

@app.post("/upload-zip")
async def upload_zip(
    zip_file: UploadFile = File(...),
    job_description: str = Form(...)
):

    results = []
    errors = []

    try:

        with zipfile.ZipFile(
            zip_file.file
        ) as archive:

            pdf_files = [
                name for name in archive.namelist()
                if name.lower().endswith(".pdf")
                and not name.startswith("__MACOSX/")
                and not name.endswith("/")
            ]

            # Analyze Every PDF in ZIP
            for pdf_name in pdf_files:

                try:

                    # Read PDF from ZIP
                    pdf_data = archive.read(
                        pdf_name
                    )

                    # Create File-Like Object
                    resume_file = SimpleNamespace(
                        filename=pdf_name.split("/")[-1],
                        file=BytesIO(pdf_data)
                    )

                    # Analyze Resume
                    candidate_result = analyze_resume(
                        resume_file,
                        job_description
                    )

                    results.append(
                        candidate_result
                    )

                except Exception as error:

                    errors.append({
                        "filename": pdf_name,
                        "error": str(error)
                    })

    except zipfile.BadZipFile:

        return {
            "message": "Invalid ZIP file. Please upload a valid ZIP archive.",
            "results": [],
            "errors": []
        }

    # Sort Candidates by Hybrid Score
    results.sort(
        key=lambda candidate: candidate["match_percentage"],
        reverse=True
    )

    # Assign Rank
    for index, candidate in enumerate(results):

        candidate["rank"] = index + 1

    # Return Results
    return {
        "total_resumes": len(pdf_files),
        "screened_count": len(results),
        "failed_count": len(errors),
        "results": results,
        "errors": errors,
        "message": "ZIP resume screening completed"
    }

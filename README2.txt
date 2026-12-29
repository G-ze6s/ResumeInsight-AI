What this project is
This is a web application with two parts:
- Streamlit provides the web interface: a page where you upload a resume, paste a job description, view the analysis, and download a JSON report.
- FastAPI provides the backend REST API that accepts the upload and job description, runs the analysis, and returns structured results.
FastAPI is integrated. The Streamlit dashboard sends requests to it. They run as two local processes: FastAPI usually at http://127.0.0.1:8000, and Streamlit at http://localhost:8501.
What the analysis does
The app extracts selectable text from PDF and DOCX files. It detects configured technical skills and aliases, classifies job skills as required, preferred, or unspecified where the wording is clear, compares resume and job skills, and calculates keyword, semantic, and skill-match scores. The weighted score uses 40% skill match, 30% semantic similarity, and 30% keyword similarity.

It also reports matching, missing, and additional skills; detects common resume sections; and provides recommendations tied to resume evidence. Optional Ollama support can generate extra suggestions locally if Ollama is installed, running, and has the configured model available. The built-in analysis and recommendations work without Ollama.

The score describes text and skill relevance according to this app’s formula. It does not predict hiring success. A skill omitted from a resume is treated as missing evidence, not proof that the candidate does not have it.
Main technologies
- FastAPI for the REST API and Pydantic validation
- Streamlit for the interactive dashboard
- PyMuPDF and python-docx for resume text extraction
- spaCy for taxonomy-based phrase and alias matching
- scikit-learn for TF-IDF and cosine similarity
- Sentence Transformers for semantic similarity
- Plotly and Pandas for dashboard charts
- Ollama, optionally, for local recommendation wording
- pytest for automated tests
API endpoints
- GET /api/health checks whether the API is running.
- POST /api/resume/upload validates and extracts a PDF or DOCX and returns a temporary ID.
- POST /api/resume/analyze accepts that ID and a job description, then returns scores, skills, gaps, sections, and recommendations.
Uploaded resume text is kept in process memory temporarily; it is not saved to disk by default. The current upload size limit is 5 MB and stored text expires after 30 minutes.
Limitations
Image-only PDFs need OCR, which is not included. Skill and section detection depend on the configured taxonomy and recognizable headings, so they can miss paraphrases or unusual formatting. Semantic matching requires a one-time download of the embedding model. Ollama requires a separate local installation and downloaded model.



## **AI Resume Analyzer – Simple Explanation**

This project is an **AI-based application that checks how well a candidate's resume matches a particular job description.**

In simple words, it helps job seekers understand whether their resume contains the skills and experience required for a job.

### **1. How does it work?**

Imagine you are applying for a Python Developer job.

1. **Upload Resume:** Upload your resume in PDF or DOCX format.
2. **Enter Job Description:** Copy and paste the job description.
3. **Analyze Resume:** The system reads your resume and identifies your skills.
4. **Compare Skills:** It compares your resume skills with the skills required by the job.
5. **Generate Results:** It displays a matching score, missing skills, and suggestions to improve your resume.

### **2. What technologies are used?**

| Technology            | Purpose                             |
| --------------------- | ----------------------------------- |
| Python                | Main programming language           |
| FastAPI               | Backend API                         |
| Streamlit             | Frontend dashboard                  |
| spaCy                 | Skill detection and text processing |
| TF-IDF                | Measures text similarity            |
| Sentence Transformers | Understands semantic similarity     |
| PyPDF                 | Extracts text from PDF              |
| python-docx           | Extracts text from DOCX             |
| Ollama                | Optional local AI suggestions       |

### **3. What are the main features?**

- **Resume Matching Score:** Gives a score between 0 and 100 based on resume relevance.
- **Skill Detection:** Identifies technical skills such as Python, Java, SQL, etc.
- **Missing Skills:** Shows which skills are required by the job but missing from your resume.
- **Additional Skills:** Identifies skills in your resume that are not requested in the job description.
- **Improvement Suggestions:** Recommends ways to improve your resume.
- **JSON Report:** Allows you to download the analysis results.

### **4. Simple example**

Suppose the job requires:

- Python
- SQL
- Machine Learning
- FastAPI
- Pandas

Your resume contains:

- Python
- SQL
- Pandas
- Java

**Example analysis result**

Resume relevance score

# **72/100**

**Matching skills**

Python · SQL · Pandas

**Missing skills**

Machine Learning · FastAPI

**Additional skills**

Java

*The score is illustrative, not an actual calculation.*

### **5. What is the main purpose of this project?**

The main purpose is to **automatically analyze resumes and help candidates identify skill gaps so they can improve their resumes according to specific job requirements.**

### **6. How can you explain this project in an interview?**

You can say:

"My project is an AI Resume Analyzer developed using Python. It analyzes a candidate's resume and compares it with a given job description. It extracts text from PDF and DOCX files, identifies technical skills, calculates similarity using TF-IDF and Sentence Transformers, and generates a relevance score. It also identifies missing skills and provides recommendations to improve the resume. I used FastAPI for the backend and Streamlit for the frontend."

**In one sentence:** This project helps candidates understand how well their resume matches a job and what they need to improve to become a better fit.
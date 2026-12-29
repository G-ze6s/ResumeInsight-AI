"""Streamlit dashboard for the AI Resume Analyzer API."""

import json

import pandas as pd
import plotly.express as px
import requests
import streamlit as st

from app.config import API_BASE_URL, MAX_UPLOAD_BYTES

st.set_page_config(page_title="AI Resume Analyzer", page_icon="📄", layout="wide")
st.title("AI Resume Analyzer")
st.caption("Evidence based comparison of your resume with a job description")
st.info("The relevance score is application-defined. It is not a hiring probability or recruiter score.")

with st.form("analysis_form"):
    uploaded_file = st.file_uploader("Resume file", type=["pdf", "docx"])
    job_description = st.text_area("Job description", height=240, max_chars=50_000)
    use_ollama = st.checkbox("Add optional local Ollama suggestions")
    analyze_clicked = st.form_submit_button("Analyze resume", type="primary", use_container_width=True)


def show_error(response: requests.Response) -> None:
    try:
        detail = response.json().get("detail", "The API returned an error.")
    except (ValueError, AttributeError):
        detail = "The API returned an error."
    st.error(str(detail))


if analyze_clicked:
    if uploaded_file is None:
        st.error("Choose a PDF or DOCX resume first.")
    elif uploaded_file.size > MAX_UPLOAD_BYTES:
        st.error(f"The resume is larger than the {MAX_UPLOAD_BYTES // (1024 * 1024)} MB limit.")
    elif len(job_description.strip()) < 20:
        st.error("Paste a job description with at least 20 characters.")
    else:
        try:
            with st.spinner("Extracting and comparing resume and job description…"):
                upload = requests.post(
                    f"{API_BASE_URL}/api/resume/upload",
                    files={"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)},
                    timeout=60,
                )
                if not upload.ok:
                    show_error(upload)
                    st.stop()
                response = requests.post(
                    f"{API_BASE_URL}/api/resume/analyze",
                    json={"resume_id": upload.json()["resume_id"], "job_description": job_description,
                          "use_ollama": use_ollama},
                    timeout=600,
                )
                if not response.ok:
                    show_error(response)
                    st.stop()
                st.session_state["analysis_result"] = response.json()
        except requests.ConnectionError:
            st.error(f"Cannot reach API at {API_BASE_URL}. Start FastAPI and retry.")
        except requests.Timeout:
            st.error("Analysis timed out. The first model run may need to download embedding weights.")
        except requests.RequestException as exc:
            st.error(f"Request failed ({exc.__class__.__name__}). Check the API and retry.")


result = st.session_state.get("analysis_result")
if result:
    scores = result["scores"]
    st.divider()
    overview, skills_tab, sections_tab, advice_tab, report_tab = st.tabs(
        ["Overview", "Skills and keywords", "Resume sections", "Recommendations", "Download report"]
    )

    with overview:
        st.subheader("Match score")
        cols = st.columns(4)
        for col, label, value in zip(
            cols,
            ["Overall", "Skill overlap", "Semantic similarity", "Keyword similarity"],
            [scores["overall_score"], scores["skill_match"], scores["semantic_similarity"], scores["keyword_similarity"]],
        ):
            col.metric(label, f"{value:.1f}%")
        st.caption(f"Formula: {scores['formula']}. {scores['interpretation']}")
        score_frame = pd.DataFrame({
            "Component": ["Skill overlap", "Semantic similarity", "Keyword similarity"],
            "Score": [scores["skill_match"], scores["semantic_similarity"], scores["keyword_similarity"]],
        })
        st.plotly_chart(px.bar(score_frame, x="Component", y="Score", range_y=[0, 100]), use_container_width=True)
        st.subheader("Job requirement priority")
        priority_cols = st.columns(3)
        for col, title, key in zip(priority_cols, ["Required", "Preferred", "Unspecified"],
                                   ["required_skills", "preferred_skills", "unspecified_skills"]):
            col.markdown(f"**{title}**")
            col.write(", ".join(result[key]) or "None detected")

    with skills_tab:
        st.subheader("Skills detected by category")
        categories = sorted(set(result["resume_skills_by_category"]) | set(result["job_skills_by_category"]))
        chart_data = pd.DataFrame([
            {"Category": category.replace("_", " ").title(), "Resume": len(result["resume_skills_by_category"].get(category, [])),
             "Job description": len(result["job_skills_by_category"].get(category, []))}
            for category in categories
        ])
        if not chart_data.empty:
            st.plotly_chart(px.bar(chart_data, x="Category", y=["Resume", "Job description"], barmode="group"),
                            use_container_width=True)
        else:
            st.info("No skills from the current taxonomy were detected.")
        st.subheader("Skill comparison")
        for title, key in [
            ("Matching", "matching_skills"), ("Missing required", "missing_required_skills"),
            ("Missing preferred", "missing_preferred_skills"),
            ("Missing, priority unspecified", "missing_unspecified_skills"),
            ("Additional resume skills", "additional_resume_skills"),
            ("Explicitly disclaimed in resume", "explicitly_disclaimed_skills"),
            ("Job keywords", "job_keywords"),
            ("Job keywords supported by resume evidence", "truthful_keywords"),
        ]:
            st.markdown(f"**{title}**")
            st.write(", ".join(result[key]) or "None detected")

    with sections_tab:
        st.subheader("Detected resume sections")
        sections = result["detected_sections"]
        st.write(", ".join(name.title() for name in sections) or "No standard headings detected")
        st.markdown("**Sections not detected**")
        st.write(", ".join(name.title() for name in result["missing_sections"]) or "All tracked sections detected")
        if sections:
            for name, lines in sections.items():
                with st.expander(name.title()):
                    st.text("\n".join(lines) if lines else "Heading found; no following text was extracted.")
        st.caption("Section detection uses recognizable headings and may miss unusual heading names.")

    with advice_tab:
        st.subheader("Evidence based recommendations")
        if result["recommendations"]:
            for item in result["recommendations"]:
                with st.expander(f"{item['priority']} · {item['skill']} ({item['evidence_status']})", expanded=True):
                    st.write(item["suggestion"])
        else:
            st.success("No skill gaps were detected from the configured taxonomy.")
        st.subheader("Optional Ollama suggestions")
        st.caption(result["ollama_status"])
        if result["ollama_recommendations"]:
            st.write(result["ollama_recommendations"])

    with report_tab:
        st.write("The JSON report contains score components, categorized skills, gaps, sections, and recommendations.")
        report = json.dumps(result, indent=2, ensure_ascii=False).encode("utf-8")
        st.download_button("Download analysis report (JSON)", report, "resume_analysis_report.json",
                           "application/json", use_container_width=True)

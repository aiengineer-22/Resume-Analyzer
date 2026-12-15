
import streamlit as st
import requests

# ---------------- CONFIG ----------------

API_URL = "http://127.0.0.1:8000/analyzer"

st.set_page_config(
    page_title="Resume Analyzer",
    page_icon="📄",
    layout="wide"
)

# ---------------- CSS ----------------

st.markdown("""
<style>
    .block-container {
        max-width: 950px;
        padding-top: 2.5rem;
    }

    .main-title {
        font-size: 2.2rem;
        font-weight: 700;
        margin-bottom: 5px;
    }

    .subtitle {
        color: #888;
        font-size: 15px;
        margin-bottom: 30px;
    }

    .result-section {
        background: rgba(128,128,128,0.08);
        padding: 20px;
        border-radius: 12px;
        margin-top: 15px;
    }

    div.stButton > button {
        width: 100%;
        height: 48px;
        border-radius: 8px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)


# ---------------- HEADER ----------------

st.markdown(
    '<div class="main-title">Resume Analyzer</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Analyze your resume against a job description using AI.</div>',
    unsafe_allow_html=True
)

st.divider()


# ---------------- INPUTS ----------------

st.subheader("Upload Resume")

resume = st.file_uploader(
    "Choose your resume image",
    type=["png", "jpg", "jpeg"],
    accept_multiple_files=False
)

st.subheader("Job Description")

jd = st.text_area(
    "Paste or edit the job description below",
    placeholder="Paste the complete job description here...",
    height=220
)

st.write("")

# ---------------- ANALYZE ----------------

if st.button("Analyze Resume", type="primary"):

    if resume is None:
        st.error("Please upload your resume.")
    
    elif not jd.strip():
        st.error("Please enter a job description.")

    else:
        files = {
            "resume": (
                resume.name,
                resume.getvalue(),
                resume.type
            )
        }

        data = {
            "jd": jd
        }

        with st.spinner("Analyzing your resume..."):

            try:
                response = requests.post(
                    API_URL,
                    files=files,
                    data=data,
                    timeout=180
                )

                response.raise_for_status()

                result = response.json()

                st.session_state["analysis"] = result.get(
                    "Output", "No analysis returned."
                )

                st.session_state["filename"] = result.get(
                    "file name", resume.name
                )

            except requests.exceptions.ConnectionError:
                st.error("Cannot connect to FastAPI. Make sure your backend is running.")

            except requests.exceptions.Timeout:
                st.error("Request timed out. Please try again.")

            except requests.exceptions.HTTPError:
                st.error(f"API Error: {response.text}")

            except Exception as e:
                st.error(f"Something went wrong: {e}")


# ---------------- RESULTS ----------------

if "analysis" in st.session_state:

    st.divider()

    st.subheader("Analysis Results")

    st.caption(f"Resume: {st.session_state['filename']}")

    st.markdown(st.session_state["analysis"])

    st.download_button(
        label="Download Analysis",
        data=st.session_state["analysis"],
        file_name="resume_analysis.md",
        mime="text/markdown",
        use_container_width=True
    )

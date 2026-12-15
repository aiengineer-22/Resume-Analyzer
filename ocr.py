from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from groq import Groq
import os 
from dotenv import load_dotenv
import base64

load_dotenv()

app = FastAPI(title= "Resume Analyzer")

client = Groq(api_key= os.getenv("GROQ_API_KEY"))

@app.get('/')
def Home():
    return "Welcome, How Can I help with your Resume"


@app.post('/analyzer')
def analyze_resume(resume: UploadFile = File(...), jd: str = Form(...)):
    if resume.content_type not in ['image/png', 'image/jpg', 'image/jpeg']:
        raise HTTPException(status_code = 415, deatil= "only png , jpeg and jpg are allowed.")
    image_bytes = resume.file.read()

    base64_image = base64.b64encode(image_bytes).decode("utf-8")

    # url ----> data:[MIME_TYPE];base64,[BASE_DATA]
    image_data_url = f"data:{resume.content_type};base64,{base64_image}"

    completion = client.chat.completions.create(
    model="qwen/qwen3.8-27b",
    messages=[
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": f""" 
                    You are an expert resume analyzer. Analyze the uploaded resume against this job description {jd}
                    Provide the following information:
                    1. Resume Summary 
                    2. Matching Skills
                    3. Missing Skills
                    4. Relevent Experience
                    5. Resume Improvement Suggestions
                    6. Overall match score outof 100
                    7. Donot imagine things or answer anything not related to job description 

                    Give me honest and strict analysis
                    do not invent/assume qualifications or experience
                    Return your answer in clear, well organized sections
                   """
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": image_data_url
                    }
                }
            ]
        }
    ],
    temperature=0 # 
    )
    analysis = completion.choices[0].message.content

    return {
        "file name":resume.filename,
        "Output": analysis
    }


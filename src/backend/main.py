from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import os
import tempfile
import PyPDF2
import pdf2image
import pytesseract
from openai import OpenAI
import json
import io
from dotenv import load_dotenv


load_dotenv()

# Initialize OpenAI client (you'll need an API key)
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def is_scanned_pdf(file_content: bytes) -> bool:
    """Check if PDF is scanned (image-based) or text-based"""
    try:
        pdf_file = io.BytesIO(file_content)
        reader = PyPDF2.PdfReader(pdf_file)
        
        # If we can extract text and it has reasonable length, it's text-based
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        
        # If text is very short, likely scanned PDF
        return len(text.strip()) < 50
    except:
        return True  # Assume scanned if we can't read

def extract_text_from_pdf(file_content: bytes, filename: str) -> str:
    """Extract text from PDF, using OCR if scanned"""
    try:
        if is_scanned_pdf(file_content):
            # Use OCR for scanned PDFs
            images = pdf2image.convert_from_bytes(file_content)
            text = ""
            for image in images:
                text += pytesseract.image_to_string(image) + "\n"
            return text
        else:
            # Extract text directly for digital PDFs
            pdf_file = io.BytesIO(file_content)
            reader = PyPDF2.PdfReader(pdf_file)
            text = ""
            for page in reader.pages:
                text += page.extract_text() or ""
            return text
    except Exception as e:
        raise Exception(f"PDF processing error: {str(e)}")

def extract_nutrition_with_ai(text: str) -> dict:
    """Use AI to extract allergens and nutritional values from text"""
    
    prompt = f"""
    Analyze the following food product text and extract ALLERGENS and NUTRITIONAL VALUES.
    
    TEXT TO ANALYZE:
    {text}
    
    ALLERGENS to look for (return ONLY if mentioned):
    - gluten
    - egg
    - crustaceans
    - fish
    - peanut
    - soy
    - milk
    - tree nuts
    - celery
    - mustard
    
    NUTRITIONAL VALUES to extract (return actual values found, use "N/A" if not found):
    - energy (in kcal or kJ)
    - fat (in g)
    - carbohydrate (in g)
    - sugar (in g)
    - protein (in g)
    - sodium (in mg or g)
    
    Return ONLY valid JSON format with this exact structure:
    {{
        "allergens": ["list", "of", "detected", "allergens"],
        "nutritional_values": {{
            "energy": "value with unit",
            "fat": "value with unit",
            "carbohydrate": "value with unit",
            "sugar": "value with unit",
            "protein": "value with unit",
            "sodium": "value with unit"
        }},
        "confidence": 0.95
    }}
    
    Only include allergens that are explicitly mentioned. For nutritional values, extract the actual numbers and units.
    """
    
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",  # or "gpt-4" if available
            messages=[
                {"role": "system", "content": "You are a nutrition data extraction expert. Extract only the information that is explicitly stated in the text."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1
        )
        
        result_text = response.choices[0].message.content.strip()
        
        # Parse JSON response
        return json.loads(result_text)
        
    except Exception as e:
        raise Exception(f"AI extraction error: {str(e)}")

@app.get("/")
async def root():
    return {"message": "Nutrition Extractor API is running!"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/extract")
async def extract_nutrition(file: UploadFile = File(...)):
    try:
        # Validate file type
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(
                status_code=400, 
                detail="Only PDF files are allowed"
            )
        
        # Read file content
        file_content = await file.read()
        
        # Extract text from PDF
        extracted_text = extract_text_from_pdf(file_content, file.filename)
        
        if not extracted_text.strip():
            raise HTTPException(
                status_code=400,
                detail="Could not extract any text from the PDF"
            )
        
        # Use AI to extract nutrition data
        extracted_data = extract_nutrition_with_ai(extracted_text)
        
        # Add file type information
        extracted_data["file_type"] = "scanned" if is_scanned_pdf(file_content) else "digital"
        extracted_data["file_name"] = file.filename
        extracted_data["text_length"] = len(extracted_text)
        
        return JSONResponse(content=extracted_data)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Processing error: {str(e)}"
        )
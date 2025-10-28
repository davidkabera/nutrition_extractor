
Information on project set up and configuration

 Create a venv in the backend folder

    Install dependancies
    pip install fastapi uvicorn python-multipart
    pip install pypdf2 pdf2image pytesseract pillow

    place api-key for model gpt-4o in .env


Project Description

The goal of the task is to develop a web application capable of automatically extracting allergens and nutritional values from PDF documents containing food product descriptions.

The PDFs may be:

* real PDFs, or
* scanned (image-based) PDFs.

The documents are unstructured, meaning the information may appear in tables or lists.
The objective is to extract and present this data in a structured format (e.g., JSON, table).

Development Requirements

* The web application should allow file selection on the frontend.
* The backend should process the file (with the help of AI, LLM).
* The frontend should display the extracted data in a structured format.

frontend technology:
Next.js.

Data to Extract

Allergens:
Gluten, Egg, Crustaceans, Fish, Peanut, Soy, Milk, Tree nuts, Celery, Mustard

Nutritional values:
Energy, Fat, Carbohydrate, Sugar, Protein, Sodium

# EduGen AI Classwork Studio

AI-powered Streamlit application that automatically generates classwork questions from PDF, TXT files, or pasted study material. Designed for teachers, students, coaching institutes, and educational organizations to create worksheets faster with modern AI.

---

## Overview

EduGen AI Classwork Studio transforms raw study material into structured academic worksheets using OCR, NLP, and Large Language Models. Users can upload scanned PDFs, text documents, or directly paste content, then generate different types of questions with custom difficulty, subject, and class settings.

The platform also includes history tracking, dashboard analytics, export options, and API configuration.

---

## Key Features

### AI Question Generation

Generate structured classwork instantly from educational content.

Supported question formats:

* MCQ
* Fill in the Blanks
* True / False
* Short Answer
* Long Answer
* Mixed Mode

---

### Smart Input Methods

Supports multiple content sources:

* Upload PDF files
* Upload TXT files
* Paste chapter notes directly
* OCR support for scanned PDFs

---

### Custom Question Controls

Users can configure:

* Subject selection
* Class / Grade selection
* Difficulty Level:

  * Easy
  * Medium
  * Hard
* Number of Questions
* Mixed mode generation

---

### Chapter Summary

Automatically creates chapter summaries before generating questions.

---

### Export Options

Download generated worksheets in:

* PDF
* JSON
* TXT

---

### History Management

Track all previous generations with:

* Search filters
* Subject filters
* Difficulty filters
* View full result
* Delete records
* Re-download exports

---

### Dashboard Analytics

Visual reports include:

* Total generations
* Most used subject
* Recent activity
* Usage by difficulty
* Usage by subject

---

### Settings Page

Manage:

* OpenRouter API key
* Active AI model
* SQLite database status
* Record count

---

## UI Design

Modern EdTech themed interface using:

* Navy Blue
* Gold
* Light clean background
* Responsive layout
* Sidebar navigation

---

## Tech Stack

### Frontend

* Streamlit
* HTML
* CSS

### Backend / Logic

* Python

### AI / NLP

* OpenRouter API
* Gemma Models
* Llama Models

### OCR / File Processing

* Tesseract OCR
* pdfplumber
* pdf2image
* PyMuPDF

### Database

* SQLite

### Charts / Data

* Pandas
* Plotly

---

## Project Structure

```text
EduGen-AI-Classwork-Studio/
│── frontend/
│   ├── streamlit_app.py
│   ├── components/
│   ├── pages/
│   ├── styles/
│   └── services/
│
│── backend/
│── database/
│   └── classwork.db
│
│── utils/
│── requirements.txt
│── .env
│── README.md
```

---

## Installation Guide

### 1. Clone Repository

```bash
git clone https://github.com/MdAshrafhussain889/EduGen-AI-Classwork-Studio.git
cd EduGen-AI-Classwork-Studio
```

---

### 2. Create Virtual Environment

```bash
python -m venv venv
```

---

### 3. Activate Environment

#### Windows

```bash
venv\Scripts\activate
```

#### Linux / Mac

```bash
source venv/bin/activate
```

---

### 4. Install Requirements

```bash
pip install -r requirements.txt
```

---

### 5. (Windows Only) Install System Tools

#### Tesseract OCR

Download and install:

[https://github.com/UB-Mannheim/tesseract/wiki](https://github.com/UB-Mannheim/tesseract/wiki)

#### Poppler

Download and extract:

[https://github.com/oschwartz10612/poppler-windows/releases](https://github.com/oschwartz10612/poppler-windows/releases)

After installation update `.env`

```env
TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
POPPLER_PATH=C:\poppler-25.12.0\Library\bin
```

---

### 6. Configure API Key

Create `.env`

```env
OPENROUTER_API_KEY=your_api_key_here
MODEL_NAME=openrouter/auto
```

---

### 7. Run Application

```bash
streamlit run frontend/streamlit_app.py
```

Open browser:

```text
http://localhost:8501
```

---

## Example Workflow

1. Upload chapter PDF
2. Select subject = Science
3. Select Grade = 10
4. Choose Medium difficulty
5. Select MCQ or Mixed Mode
6. Click Generate Questions
7. Export worksheet

---

## Use Cases

* Teachers creating assignments
* Students preparing for exams
* Coaching institutes
* School worksheet automation
* Chapter revision practice
* Smart digital classroom tools

---

## Future Improvements

* Login System
* Cloud Deployment
* Multi-language Support
* Batch Upload PDFs
* Editable Questions
* Word Export
* Admin Dashboard
* Student Portal

---

## Screenshots

* Generate Page
* History Page
* Dashboard
* Settings

<img width="1914" height="986" alt="image" src="https://github.com/user-attachments/assets/e4aa12ed-f3f8-43e9-be65-75c6942110e0" />
<img width="1912" height="988" alt="image" src="https://github.com/user-attachments/assets/8648e34a-cc15-4764-ac32-78a715c8f761" />
<img width="1907" height="986" alt="image" src="https://github.com/user-attachments/assets/a592e857-27ec-4edc-9218-396c519a66cb" />
<img width="1904" height="979" alt="image" src="https://github.com/user-attachments/assets/02309792-d2b8-41ef-a04c-8047bad4349b" />
<img width="1897" height="992" alt="image" src="https://github.com/user-attachments/assets/5993b1b2-d22e-4531-b6bc-c34d66624fc4" />






---

## Author

**MD Ashraf Hussain**

GitHub:
[https://github.com/MdAshrafhussain889](https://github.com/MdAshrafhussain889)




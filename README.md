# 🎯 Agentic Resume Screening & Shortlisting Assistant

An intelligent, multi-agent system that evaluates job candidates by analyzing their resumes against job requirements. Built with Python, LangGraph, and Google's **Gemini 2.5 Flash** AI.

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                        Resume Screening System                       │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│   ┌──────────────┐    ┌──────────────┐    ┌──────────────┐         │
│   │   Resume     │    │   Skills     │    │    Job       │         │
│   │   (PDF/DOCX) │    │  Extractor   │    │ Requirements │         │
│   └──────┬───────┘    │    Agent     │    │    Agent     │         │
│          │            └──────┬───────┘    └──────┬───────┘         │
│          ▼                   │                   │                  │
│   ┌──────────────┐          │                   │                  │
│   │  Document    │          │                   │                  │
│   │  Parser      │──────────┤                   │                  │
│   │  Agent       │          │                   │                  │
│   └──────────────┘          ▼                   ▼                  │
│                      ┌─────────────────────────────┐               │
│                      │      Matching Agent         │               │
│                      │  (Compare & Score)          │               │
│                      └─────────────┬───────────────┘               │
│                                    │                                │
│                                    ▼                                │
│                      ┌─────────────────────────────┐               │
│                      │   Recommendation Agent      │               │
│                      │  (Final Decision + Reasoning)│              │
│                      └─────────────┬───────────────┘               │
│                                    │                                │
│                                    ▼                                │
│                      ┌─────────────────────────────┐               │
│                      │        JSON Output          │               │
│                      │  match_score, recommendation│               │
│                      │  confidence, reasoning      │               │
│                      └─────────────────────────────┘               │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

## 🤖 Agent Design

### 1. Document Parser Agent
- **Purpose**: Parse resume files (PDF/DOCX) and extract raw text
- **Input**: File path to resume
- **Output**: Extracted text content, file metadata
- **Libraries**: PyMuPDF (PDF), python-docx (DOCX)
- **Error Handling**: Returns error state if file is unreadable or unsupported

### 2. Skills Extractor Agent
- **Purpose**: Use LLM to identify candidate skills, experience, and qualifications
- **Input**: Raw resume text from Document Parser
- **Output**: Structured JSON with skills, experience years, education, projects
- **State Passed**: `candidate_profile` dictionary

### 3. Job Requirements Agent  
- **Purpose**: Parse job description to identify required vs preferred qualifications
- **Input**: Job description text
- **Output**: Structured JSON with required_skills, preferred_skills, min_experience
- **State Passed**: `job_requirements` dictionary

### 4. Matching Agent
- **Purpose**: Compare candidate profile against job requirements
- **Input**: `candidate_profile` + `job_requirements` from previous agents
- **Output**: Detailed match analysis with scores per category
- **Scoring Weights**:
  - Required skills: 50%
  - Experience match: 25%
  - Education match: 15%
  - Preferred skills: 10%

### 5. Recommendation Agent
- **Purpose**: Make final hiring recommendation with confidence and reasoning
- **Input**: Match analysis from Matching Agent
- **Output**: Final JSON with match_score, recommendation, confidence, reasoning_summary
- **Decision Logic**:
  - Score ≥ 0.70 → "Proceed to technical interview"
  - Score 0.50-0.70 → "Needs manual review"
  - Score < 0.50 → "Reject"

## 📦 Installation & Setup

### Prerequisites
- Python 3.8 or higher
- A free Google AI Studio API key

### Step 1: Clone the Repository
```bash
```bash
# Clone this repository
git clone <repository-url>
cd <repository-directory>
```
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Set Up API Key
Get a free API key from [Google AI Studio](https://aistudio.google.com/)

### Step 3: Set Up API Key
1. Get a free API key from [Google AI Studio](https://aistudio.google.com/)
2. Create a file named `.env` in the root directory
3. Add your API key to the file:
   ```env
   GOOGLE_API_KEY=your_api_key_here
   ```
   (Alternatively, you can set `GOOGLE_API_KEY` as an environment variable)

### Step 4: Create Sample Resumes (Optional)
```bash
python create_samples.py
```

## 🚀 Usage

### Basic Usage
```bash
# With resume and inline job description
python main.py --resume path/to/resume.pdf --job "We need a Python developer with 3+ years experience"

# With job description from file
python main.py --resume resume.pdf --job-file samples/job_descriptions/backend_engineer.txt

# Save output to file
python main.py --resume resume.pdf --job "..." --output result.json

# Run demo with sample data
python main.py --demo
```

### Example Commands
```bash
# Test a backend engineer resume against backend job
python main.py -r samples/resumes/backend_engineer.pdf -jf samples/job_descriptions/backend_engineer.txt -o output.json

# Test a frontend resume against backend job (partial fit)
python main.py -r samples/resumes/frontend_developer.pdf -jf samples/job_descriptions/backend_engineer.txt

# Test a marketing resume against engineering job (poor fit)
python main.py -r samples/resumes/marketing_manager.pdf -jf samples/job_descriptions/backend_engineer.txt
```

### Running Tests
To verify the system and see a comprehensive test report:
```bash
python test_suite.py
```

## 📊 Output Format

The system outputs a JSON object with the following fields:

```json
{
  "match_score": 0.76,
  "recommendation": "Proceed to technical interview",
  "requires_human": true,
  "confidence": 0.81,
  "reasoning_summary": "Strong backend skills with Python and Django. Limited exposure to large-scale system design. Recommend interview to assess scaling knowledge."
}
```

| Field | Type | Description |
|-------|------|-------------|
| `match_score` | 0.0-1.0 | How well the candidate fits (0 = no fit, 1 = perfect) |
| `recommendation` | String | Suggested next step |
| `requires_human` | Boolean | Should a human double-check this decision? |
| `confidence` | 0.0-1.0 | System's confidence in its decision |
| `reasoning_summary` | String | Human-readable explanation |

## 🧪 Sample Inputs & Outputs

### Test Case 1: Good Fit (Backend Engineer → Backend Role)

**Input:**
- Resume: `samples/resumes/backend_engineer.pdf`
- Job: `samples/job_descriptions/backend_engineer.txt`

**Expected Output:**
```json
{
  "match_score": 0.85,
  "recommendation": "Proceed to technical interview",
  "requires_human": false,
  "confidence": 0.88,
  "reasoning_summary": "Strong match with 5 years Python experience, FastAPI expertise, and AWS deployment skills. Meets all required qualifications and most preferred skills. Highly recommended for interview."
}
```

### Test Case 2: Partial Fit (Frontend Developer → Backend Role)

**Input:**
- Resume: `samples/resumes/frontend_developer.pdf`  
- Job: `samples/job_descriptions/backend_engineer.txt`

**Expected Output:**
```json
{
  "match_score": 0.52,
  "recommendation": "Needs manual review",
  "requires_human": true,
  "confidence": 0.65,
  "reasoning_summary": "Has JavaScript/TypeScript skills and basic Python knowledge, but lacks deep backend experience. Missing PostgreSQL, Docker, and API design expertise. Consider for junior role or if willing to train."
}
```

### Test Case 3: Poor Fit (Marketing Manager → Backend Role)

**Input:**
- Resume: `samples/resumes/marketing_manager.pdf`
- Job: `samples/job_descriptions/backend_engineer.txt`

**Expected Output:**
```json
{
  "match_score": 0.12,
  "recommendation": "Reject - Does not meet minimum requirements",
  "requires_human": false,
  "confidence": 0.92,
  "reasoning_summary": "No relevant technical skills for backend engineering. Background is in marketing with no programming experience. Does not meet any of the required technical qualifications."
}
```

## ⚖️ Trade-offs & Assumptions

### Design Decisions

| Decision | Rationale |
|----------|-----------|
| **LangGraph for orchestration** | Provides structured agent workflow with state management and conditional routing. Mentioned as bonus in assignment. |
| **Gemini API** | Free tier available via Google AI Studio. No cost to run the assignment. |
| **Weighted scoring** | Transparent and explainable. Required skills weighted highest (50%) as they're must-haves. |
| **Conservative `requires_human` flag** | Set to true when confidence < 0.6 or score is near thresholds. Better to flag uncertain cases for review. |
| **PDF parsing with PyMuPDF** | Fast, reliable, and works well with most resume formats. |

### Assumptions

1. **Resume quality**: Assumes resumes are well-formatted and contain relevant information. Very messy or image-only PDFs may have extraction issues.

2. **Language**: Assumes resumes and job descriptions are in English.

3. **Skills matching**: Uses LLM-based semantic matching rather than exact string matching. "Python" matches "Python 3" and "python programming".

4. **Experience parsing**: Relies on LLM to calculate total experience from individual job durations.

## 🛡️ Error Handling

The system handles various error cases gracefully:

- **File not found**: Returns error recommendation with `requires_human: true`
- **Unsupported file format**: Only PDF and DOCX supported; others trigger error state
- **LLM API failures**: Fallback to algorithmic matching when LLM fails
- **Parsing failures**: Empty/malformed PDFs handled with appropriate error messages
- **Missing data**: If skills extraction fails, system still attempts to provide recommendation with reduced confidence

## 📁 Project Structure

```
.
├── main.py                    # CLI entry point
├── orchestrator.py            # LangGraph workflow coordinator
├── config.py                  # Configuration settings
├── state.py                   # State definitions (TypedDict/Pydantic)
├── prompts.py                 # LLM prompt templates
├── requirements.txt           # Python dependencies
├── create_samples.py          # Generate sample PDFs
├── README.md                  # This file
│
├── agents/
│   ├── __init__.py
│   ├── document_parser.py     # Document Parser Agent
│   ├── skills_extractor.py    # Skills Extractor Agent
│   ├── job_requirements.py    # Job Requirements Agent
│   ├── matching.py            # Matching Agent
│   └── recommendation.py      # Recommendation Agent
│
└── samples/
    ├── resumes/               # Sample resume PDFs
    ├── job_descriptions/      # Sample job description files
    └── outputs/               # Sample output files
```

## 🔮 Future Improvements

If I had more time, I would add:

1. **Batch Processing**: Screen multiple resumes against a single job description
2. **Web UI**: Simple Flask/FastAPI interface for easier testing
3. **Caching**: Cache LLM responses to avoid redundant API calls
4. **More File Formats**: Support for TXT, HTML, and LinkedIn profile exports
5. **Skill Synonyms**: Enhanced skill matching with synonym database
6. **Custom Weights**: Allow configurable scoring weights per job type
7. **Audit Trail**: Save full agent execution trace for debugging
8. **A/B Testing**: Compare recommendations against human decisions to improve prompts

## 🤝 AI Tool Usage

This project was built using AI coding assistants:

- **Code Generation**: Used for boilerplate, error handling patterns, and documentation
- **Prompt Engineering**: Iterated on LLM prompts to improve extraction accuracy
- **Verification**: All generated code was reviewed, tested, and modified as needed

Key modifications made to AI-generated code:
- Added robust JSON parsing with fallbacks
- Implemented algorithmic matching as LLM fallback
- Enhanced error handling for edge cases
- Refined prompt templates for better extraction

---

## 📝 License

This project is submitted as part of the Pitcrew Backend Engineering Assignment.

---

Built with ❤️ for Pitcrew

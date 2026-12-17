# AI Personalized Learning Tutor 📚

An AI-powered personalized learning application built using Python, Streamlit, and Google Gemini API. It helps students understand study materials, practice quizzes, revise through flashcards, and track their learning progress.

## 🚀 Features

- **Study Material Upload:** Upload PDF and TXT files.
- **AI Topic Explanation:** Ask questions and get explanations based on uploaded study material.
- **AI Quiz Generator:** Generate multiple-choice questions with adaptive difficulty.
- **Flashcard Generator:** Create question-and-answer flashcards for revision.
- **Teach-Back Evaluation:** Explain a topic in your own words and receive AI feedback.
- **Learning Progress Tracking:** Monitor quiz scores, accuracy, and weak topics.
- **Personalized Study Plan:** Generate a study plan based on learning performance.

## 🛠️ Technologies Used

- Python
- Streamlit
- Google Gemini API
- ChromaDB
- Pandas
- PyPDF

## ⚙️ How It Works

1. Upload PDF or TXT study material.
2. The application extracts and splits the text into smaller chunks.
3. ChromaDB stores the text chunks for retrieval.
4. When a question is asked, relevant content is retrieved using RAG.
5. Gemini generates explanations, quizzes, flashcards, and evaluations.
6. Learning performance is saved in `progress.json`.
7. The application identifies weak topics and suggests a personalized study plan.

## 📂 Project Structure

```text
AI_Learning_Tutor/
│
├── learning_tutor.py
├── requirements.txt
├── README.md
└── .gitignore
```

## 💻 Installation & Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the project folder

```bash
cd AI-Personalized-Learning-Tutor
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the environment

Windows:

```powershell
.venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure Gemini API Key

Get your API key from Google AI Studio.

Windows PowerShell:

```powershell
$env:GEMINI_API_KEY="YOUR_API_KEY"
```

### 7. Run the application

```bash
streamlit run learning_tutor.py
```

## 🧠 GenAI Concepts Demonstrated

- Retrieval-Augmented Generation (RAG)
- Large Language Models (LLMs)
- Prompt Engineering
- Adaptive Learning
- AI-based Evaluation
- Vector Database
- Learning Progress Tracking

## 🔮 Future Improvements

- Persistent vector database storage
- Support for more document formats
- User login and individual learning profiles
- Advanced learning analytics
- Export quizzes and flashcards
- Improved PDF support with OCR

## 👩‍💻 Author

Created as a Generative AI and Python portfolio project.
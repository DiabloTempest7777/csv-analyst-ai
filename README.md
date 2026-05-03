# 📊 CSV Analyst AI

An AI-powered web app that lets you upload any CSV file
and ask questions in plain English to get instant answers,
SQL queries, and visualizations.

## 🚀 Features
- Upload any CSV file
- Ask questions in natural language
- Auto-generates SQL queries using Groq AI
- Executes SQL on a local SQLite database
- Returns plain English answers
- Auto-generates charts and visualizations
- Download query results as CSV
- Beautiful Black & Gold themed UI

## 🛠️ Tech Stack
- **Frontend:** Streamlit
- **AI/LLM:** Groq (llama-3.3-70b-versatile)
- **Database:** SQLite
- **Data Processing:** Pandas
- **Visualization:** Matplotlib
- **Framework:** LangChain

## ⚙️ Setup Instructions

### 1. Clone the project
cd csv_analyst_app

### 2. Create virtual environment
python -m venv .venv
.venv\Scripts\activate.bat

### 3. Install packages
pip install -r requirements.txt

### 4. Run the app
streamlit run app.py

### 5. Usage
- Enter your Groq API key in the sidebar
- Upload any CSV file
- Type your question
- Click Analyze Now!

## 📁 Project Structure
csv_analyst_app/
├── app.py              # Main Streamlit app
├── requirements.txt    # Python dependencies
├── README.md          # Project documentation
├── .gitignore         # Git ignore rules
└── data/              # Sample CSV files
    └── sales_data.csv

## 🔒 Security
- Read-only SQL queries only
- No INSERT, UPDATE, DELETE or DROP allowed
- API key stored as environment variable
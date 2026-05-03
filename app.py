import streamlit as st
import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import matplotlib
import os
import re
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="CSV Analyst AI",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────
# BLACK & GOLD CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
    /* ── Base ── */
    .stApp {
        background-color: #0a0a0a;
        color: #f0d060;
    }

    /* ── Sidebar ── */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #111111, #1a1500);
        border-right: 1px solid #c9a84c;
    }
    [data-testid="stSidebar"] * {
        color: #f0d060 !important;
        -webkit-text-fill-color: #f0d060 !important;
    }

    /* ── Header ── */
    .header-card {
        background: linear-gradient(135deg, #1a1200, #3a2c00, #1a1200);
        border: 2px solid #c9a84c;
        padding: 35px;
        border-radius: 16px;
        text-align: center;
        margin-bottom: 30px;
        box-shadow: 0 0 40px rgba(201, 168, 76, 0.3);
    }
    .header-card h1 {
        font-size: 2.8em;
        font-weight: 900;
        color: #f0d060;
        margin: 0;
        letter-spacing: 3px;
        text-shadow: 0 0 20px rgba(240, 208, 96, 0.5);
    }
    .header-card p {
        color: #c9a84c;
        font-size: 1.05em;
        margin-top: 10px;
    }

    /* ── Section Cards ── */
    .section-card {
        background: #111111;
        border: 1px solid #c9a84c;
        border-radius: 14px;
        padding: 20px 25px;
        margin-bottom: 20px;
        box-shadow: 0 0 15px rgba(201, 168, 76, 0.1);
    }
    .section-title {
        font-size: 1.2em;
        font-weight: 700;
        color: #f0d060;
        margin-bottom: 10px;
    }

    /* ── Stat Cards ── */
    .stat-card {
        background: #111111;
        border: 1px solid #c9a84c;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        box-shadow: 0 0 10px rgba(201,168,76,0.15);
    }
    .stat-number {
        font-size: 2em;
        font-weight: 800;
        color: #f0d060;
        text-shadow: 0 0 10px rgba(240,208,96,0.4);
    }
    .stat-label {
        color: #c9a84c;
        font-size: 0.85em;
        margin-top: 4px;
    }

    /* ── Answer Box ── */
    .answer-box {
        background: linear-gradient(135deg, #1a1200, #2a2000);
        border: 1px solid #f0d060;
        border-radius: 12px;
        padding: 20px 25px;
        color: #f0d060;
        font-size: 1.05em;
        font-weight: 500;
        line-height: 1.7;
        box-shadow: 0 0 20px rgba(240,208,96,0.2);
    }

    /* ── SQL Box ── */
    .sql-box {
        background: #0d0d0d;
        border-left: 4px solid #f0d060;
        border-radius: 8px;
        padding: 15px 20px;
        font-family: 'Courier New', monospace;
        color: #f0d060;
        font-size: 0.95em;
        overflow-x: auto;
        box-shadow: inset 0 0 10px rgba(0,0,0,0.5);
    }

    /* ── Question Pills ── */
    .question-pill {
        background: #1a1500;
        border: 1px solid #c9a84c;
        border-radius: 20px;
        padding: 6px 14px;
        font-size: 0.85em;
        color: #f0d060;
        display: inline-block;
        margin: 4px;
    }

    /* ── ALL Inputs ── */
    div[data-baseweb="input"] {
        background-color: #1a1500 !important;
        border: 1px solid #c9a84c !important;
        border-radius: 10px !important;
    }
    div[data-baseweb="input"] input {
        background-color: #1a1500 !important;
        color: #f0d060 !important;
        -webkit-text-fill-color: #f0d060 !important;
        caret-color: #f0d060 !important;
        font-size: 1em !important;
    }
    input:-webkit-autofill,
    input:-webkit-autofill:hover,
    input:-webkit-autofill:focus {
        -webkit-box-shadow: 0 0 0px 1000px #1a1500 inset !important;
        -webkit-text-fill-color: #f0d060 !important;
    }

    /* ── Analyze Button ── */
    .stButton button {
        background: linear-gradient(90deg, #c9a84c, #f0d060, #c9a84c) !important;
        color: #000000 !important;
        -webkit-text-fill-color: #000000 !important;
        border: none !important;
        border-radius: 10px !important;
        font-size: 1.1em !important;
        font-weight: 800 !important;
        padding: 12px 30px !important;
        width: 100% !important;
        letter-spacing: 1px !important;
        box-shadow: 0 4px 20px rgba(201,168,76,0.4) !important;
        transition: all 0.3s ease !important;
    }
    .stButton button:hover {
        box-shadow: 0 6px 30px rgba(240,208,96,0.6) !important;
        transform: translateY(-2px) !important;
    }

    /* ── Download Button ── */
    .stDownloadButton button {
        background: linear-gradient(90deg, #1a1500, #2a2000) !important;
        color: #f0d060 !important;
        -webkit-text-fill-color: #f0d060 !important;
        border: 1px solid #c9a84c !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        width: 100% !important;
    }

    /* ── File Uploader ── */
    [data-testid="stFileUploader"] {
        background: #111111;
        border: 2px dashed #c9a84c;
        border-radius: 12px;
        padding: 10px;
    }
    [data-testid="stFileUploadDropzone"] {
        background-color: #1a1500 !important;
        border-radius: 10px !important;
    }
    [data-testid="stFileUploadDropzone"] * {
        color: #f0d060 !important;
        -webkit-text-fill-color: #f0d060 !important;
    }
    [data-testid="stFileUploadDropzone"] button {
        background: linear-gradient(90deg, #c9a84c, #f0d060) !important;
        color: #000000 !important;
        -webkit-text-fill-color: #000000 !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 700 !important;
    }
    [data-testid="stFileUploadDropzone"] svg {
        fill: #f0d060 !important;
        stroke: #f0d060 !important;
    }

    /* ── Dataframe ── */
    [data-testid="stDataFrame"] {
        border: 1px solid #c9a84c !important;
        border-radius: 10px !important;
        overflow: hidden;
    }

    /* ── Expander ── */
    [data-testid="stExpander"] {
        background: #111111 !important;
        border: 1px solid #c9a84c !important;
        border-radius: 10px !important;
    }
    [data-testid="stExpander"] summary {
        color: #f0d060 !important;
    }

    /* ── Alerts ── */
    .stSuccess {
        background: #1a2500 !important;
        border: 1px solid #4caf50 !important;
        color: #a5d6a7 !important;
        border-radius: 10px !important;
    }
    .stError {
        background: #250000 !important;
        border: 1px solid #f44336 !important;
        border-radius: 10px !important;
    }
    .stWarning {
        background: #1a1200 !important;
        border: 1px solid #c9a84c !important;
        border-radius: 10px !important;
    }
    .stInfo {
        background: #001a25 !important;
        border: 1px solid #29b6f6 !important;
        border-radius: 10px !important;
    }

    /* ── Scrollbar ── */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: #0a0a0a; }
    ::-webkit-scrollbar-thumb {
        background: #c9a84c;
        border-radius: 3px;
    }

    /* ── Hide Streamlit Branding ── */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────
st.markdown("""
<div class="header-card">
    <h1>👑 CSV Analyst AI</h1>
    <p>Upload any CSV → Ask questions in plain English → Get instant answers & charts</p>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Configuration")
    st.markdown("---")

    api_key = st.text_input(
        "🔑 Groq API Key",
        type="password",
        placeholder="gsk_..."
    )

    if api_key:
        os.environ["GROQ_API_KEY"] = api_key
        st.success("✅ API Key Connected!")
    else:
        st.warning("⚠️ Enter your Groq API key")

    st.markdown("---")
    st.markdown("### 📌 How to Use")
    st.markdown("""
    1. 🔑 Enter your Groq API key
    2. 📁 Upload a CSV file
    3. 💬 Type your question
    4. 🔍 Click Analyze
    5. 📊 See results & charts!
    """)

    st.markdown("---")
    st.markdown("### 💡 Tips")
    st.markdown("""
    - Ask about totals & averages
    - Ask for top/bottom rankings
    - Ask to compare categories
    - Ask about trends over time
    """)

    st.markdown("---")
    st.markdown(
        "<div style='text-align:center; color:#c9a84c; font-size:0.8em;'>"
        "Built with Streamlit + Groq AI"
        "</div>",
        unsafe_allow_html=True
    )

# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────
def load_csv_to_sqlite(df, db_path="data/database.db", table_name="uploaded_data"):
    conn = sqlite3.connect(db_path)
    df.to_sql(table_name, conn, if_exists="replace", index=False)
    conn.close()
    return db_path, table_name

def get_schema(db_path, table_name):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info({table_name})")
    schema = cursor.fetchall()
    conn.close()
    return ", ".join([f"{row[1]} ({row[2]})" for row in schema])

def generate_sql(question, schema, table_name, api_key):
    llm = ChatGroq(model="llama-3.3-70b-versatile", api_key=api_key, temperature=0)
    prompt = f"""
You are an expert SQL assistant. Convert the user's question into a valid SQLite SQL query.

Table name: {table_name}
Columns: {schema}

Rules:
- Use ONLY SQLite syntax
- Query ONLY the table named '{table_name}'
- Return ONLY the SQL query, nothing else
- No explanations, no markdown, no backticks
- NEVER use INSERT, UPDATE, DELETE, or DROP
- Always use SELECT statements only

User question: {question}

SQL Query:"""
    response = llm.invoke([HumanMessage(content=prompt)])
    sql = response.content.strip()
    sql = re.sub(r"```sql|```", "", sql).strip()
    return sql

def run_sql(sql, db_path):
    conn = sqlite3.connect(db_path)
    try:
        result_df = pd.read_sql_query(sql, conn)
    except Exception as e:
        conn.close()
        raise e
    conn.close()
    return result_df

def generate_answer(question, sql, result_df, api_key):
    llm = ChatGroq(model="llama-3.3-70b-versatile", api_key=api_key, temperature=0)
    prompt = f"""
You are a helpful data analyst assistant.
The user asked: {question}
The SQL query used was: {sql}
The result of the query was:
{result_df.to_string(index=False)}

Important rules for your answer:
- NEVER suggest DELETE, DROP, UPDATE or INSERT queries
- NEVER tell the user how to modify or delete data
- Only talk about what the data shows
- If the result is empty, just say no results were found
- Give a short, clear, friendly answer in 2-3 sentences only
"""
    response = llm.invoke([HumanMessage(content=prompt)])
    return response.content.strip()

def create_chart(result_df):
    if result_df.empty or len(result_df.columns) < 2:
        st.info("ℹ️ Not enough data to create a chart.")
        return

    numeric_cols = result_df.select_dtypes(include='number').columns.tolist()
    text_cols    = result_df.select_dtypes(exclude='number').columns.tolist()

    if not numeric_cols:
        st.info("ℹ️ No numeric data found to chart.")
        return

    x_col = text_cols[0] if text_cols else result_df.columns[0]
    y_col = numeric_cols[0]

    # Black & Gold chart theme
    matplotlib.rcParams.update({
        'figure.facecolor': '#0a0a0a',
        'axes.facecolor':   '#111111',
        'axes.edgecolor':   '#c9a84c',
        'axes.labelcolor':  '#f0d060',
        'xtick.color':      '#f0d060',
        'ytick.color':      '#f0d060',
        'text.color':       '#f0d060',
        'grid.color':       '#2a2000',
        'grid.alpha':       0.6,
    })

    fig, ax = plt.subplots(figsize=(10, 5))

    gold_shades = ['#f0d060', '#c9a84c', '#a07830', '#f5e090', '#d4b860',
                   '#e8c840', '#b89040', '#fce880', '#c0a050', '#e0c060']

    if len(result_df) <= 8:
        colors = gold_shades[:len(result_df)]
        bars = ax.bar(
            result_df[x_col].astype(str),
            result_df[y_col],
            color=colors,
            edgecolor='#0a0a0a',
            linewidth=0.8,
            width=0.6
        )
        for bar, val in zip(bars, result_df[y_col]):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + max(result_df[y_col]) * 0.01,
                f'{val:,.0f}',
                ha='center', va='bottom',
                color='#f0d060', fontsize=9, fontweight='bold'
            )
    else:
        ax.plot(
            result_df[x_col].astype(str),
            result_df[y_col],
            color='#f0d060',
            linewidth=2.5,
            marker='o',
            markersize=7,
            markerfacecolor='#c9a84c',
            markeredgecolor='#f0d060'
        )
        ax.fill_between(
            range(len(result_df)),
            result_df[y_col],
            alpha=0.15,
            color='#f0d060'
        )

    ax.set_xlabel(x_col, fontsize=11, labelpad=10)
    ax.set_ylabel(y_col, fontsize=11, labelpad=10)
    ax.set_title(
        f"{y_col} by {x_col}",
        fontsize=14, fontweight='bold',
        pad=15, color='#f0d060'
    )
    ax.grid(axis='y', linestyle='--', alpha=0.4)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#c9a84c')
    ax.spines['bottom'].set_color('#c9a84c')

    plt.xticks(rotation=45, ha='right', fontsize=9)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()

# ─────────────────────────────────────────────
# MAIN UI
# ─────────────────────────────────────────────

# STEP 1 — Upload
st.markdown("""
<div class="section-card">
    <div class="section-title">📁 Step 1 — Upload Your CSV File</div>
</div>
""", unsafe_allow_html=True)

uploaded_file = st.file_uploader(
    "Drop your CSV file here",
    type=["csv"],
    help="Upload any CSV file to start analyzing"
)

if uploaded_file:
    df = pd.read_csv(uploaded_file)
    db_path, table_name = load_csv_to_sqlite(df)
    schema = get_schema(db_path, table_name)

    # Stat cards
    c1, c2, c3, c4 = st.columns(4)
    for col, number, label in zip(
        [c1, c2, c3, c4],
        [df.shape[0], df.shape[1],
         df.isnull().sum().sum(),
         uploaded_file.name.split('.')[-1].upper()],
        ["Total Rows", "Columns", "Missing Values", "File Type"]
    ):
        with col:
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{number}</div>
                <div class="stat-label">{label}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    with st.expander("👀 Preview Data", expanded=True):
        st.dataframe(df.head(10), use_container_width=True)

    # STEP 2 — Ask
    st.markdown("""
    <div class="section-card">
        <div class="section-title">💬 Step 2 — Ask a Question</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div style="margin-bottom:15px;">
        <span style="color:#c9a84c; font-size:0.9em;">💡 Try asking:</span><br><br>
        <span class="question-pill">What is the total sales by category?</span>
        <span class="question-pill">Which region has the highest sales?</span>
        <span class="question-pill">Show top 5 products by quantity</span>
        <span class="question-pill">Which month had highest revenue?</span>
        <span class="question-pill">How many orders were cancelled?</span>
    </div>
    """, unsafe_allow_html=True)

    question = st.text_input(
        "Your question:",
        placeholder="e.g. What is the total sales by category?",
        label_visibility="collapsed"
    )

    # Safety check for dangerous keywords
    DANGEROUS_KEYWORDS = [
        "delete", "drop", "update", "insert",
        "truncate", "alter", "modify", "remove all",
        "erase", "wipe", "destroy"
    ]

    if st.button("👑 Analyze Now", use_container_width=True):
        if not api_key:
            st.error("❌ Please enter your Groq API key in the sidebar!")
        elif not question:
            st.error("❌ Please type a question first!")
        elif any(word in question.lower() for word in DANGEROUS_KEYWORDS):
            st.markdown("""
            <div style="background:#1a0000; border:1px solid #ff4444;
            border-radius:12px; padding:20px; margin-top:10px;">
                <div style="color:#ff4444; font-size:1.2em;
                font-weight:700;">🚫 Query Not Allowed!</div>
                <div style="color:#ffaaaa; margin-top:8px;">
                This app only allows <b>read-only</b> questions about your data.<br>
                Questions that delete, modify or alter data are not permitted.
                </div>
                <div style="color:#f0d060; margin-top:10px;">
                💡 Try asking things like:<br>
                • "What is the average house price?"<br>
                • "Which category has the most sales?"<br>
                • "Show top 5 records by price"
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            with st.spinner("✨ AI is analyzing your data..."):
                try:
                    sql       = generate_sql(question, schema, table_name, api_key)
                    result_df = run_sql(sql, db_path)
                    answer    = generate_answer(question, sql, result_df, api_key)

                    st.markdown("---")
                    st.markdown("""
                    <div class="section-title" style="font-size:1.5em; margin-bottom:20px;">
                        📋 Results
                    </div>""", unsafe_allow_html=True)

                    # Answer
                    st.markdown("**🗣️ Answer**")
                    st.markdown(
                        f'<div class="answer-box">{answer}</div>',
                        unsafe_allow_html=True
                    )
                    st.markdown("<br>", unsafe_allow_html=True)

                    # SQL
                    st.markdown("**🔍 SQL Query Generated**")
                    st.markdown(
                        f'<div class="sql-box">{sql}</div>',
                        unsafe_allow_html=True
                    )
                    st.markdown("<br>", unsafe_allow_html=True)

                    # Table + Chart
                    col_left, col_right = st.columns([1, 1.5])
                    with col_left:
                        st.markdown("**📊 Query Result**")
                        st.dataframe(result_df, use_container_width=True)
                        st.download_button(
                            label="📥 Download Results as CSV",
                            data=result_df.to_csv(index=False),
                            file_name="query_result.csv",
                            mime="text/csv"
                        )
                    with col_right:
                        st.markdown("**📈 Visualization**")
                        create_chart(result_df)

                except Exception as e:
                    st.error(f"❌ Something went wrong: {str(e)}")
                    st.info("💡 Try rephrasing your question more clearly.")

else:
    st.markdown("""
    <div style="text-align:center; padding:60px 20px; color:#c9a84c;">
        <div style="font-size:4em;">👑</div>
        <div style="font-size:1.2em; margin-top:10px; color:#f0d060;">
            Upload a CSV file above to get started
        </div>
        <div style="font-size:0.9em; margin-top:8px; color:#c9a84c;">
            Supports any CSV with headers
        </div>
    </div>
    """, unsafe_allow_html=True)
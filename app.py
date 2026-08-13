# Imports

import sqlite3
from pathlib import Path
import streamlit as st
import ollama


# Page Setup

st.set_page_config(
    page_title="CareQuery AI",
    layout="wide"
)


# Database Path

DB_PATH = Path(__file__).parent / "healthcare.db"


# Custom Styling

st.markdown("""
<style>

.stApp {
    background-color: #f4f7fb;
}

.block-container {
    max-width: 1180px;
    padding-top: 1.8rem;
    padding-bottom: 2rem;
}

[data-testid="stSidebar"] {
    background-color: #edf3f8;
    border-right: 1px solid #d7e1ea;
}

[data-testid="stSidebar"] h1 {
    color: #14395f;
    font-size: 28px;
    font-weight: 700;
}

[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #14395f;
    font-size: 19px;
    font-weight: 650;
}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label {
    font-size: 15px;
}

.main-header {
    background: linear-gradient(90deg, #14395f, #2b6b9c);
    padding: 30px 34px;
    border-radius: 14px;
    margin-bottom: 18px;
    box-shadow: 0 6px 18px rgba(20, 57, 95, 0.12);
}

.main-title {
    color: white;
    font-size: 40px;
    font-weight: 750;
    margin-bottom: 4px;
}

.main-subtitle {
    color: #e7f0f7;
    font-size: 18px;
    margin-bottom: 10px;
}

.status-line {
    color: #cfe1ef;
    font-size: 14px;
}

.info-card {
    background-color: white;
    border: 1px solid #dce5ed;
    border-radius: 12px;
    padding: 18px 22px;
    margin-bottom: 22px;
    color: #334155;
    font-size: 16px;
    line-height: 1.6;
}

.stChatMessage {
    background-color: white;
    border: 1px solid #dfe7ee;
    border-radius: 12px;
    padding: 10px;
    margin-bottom: 12px;
}

.stChatMessage p {
    font-size: 17px;
    line-height: 1.6;
}

.kpi-card {
    background-color: white;
    border: 1px solid #dce5ed;
    border-radius: 14px;
    padding: 24px 26px;
    margin-top: 12px;
    margin-bottom: 14px;
    box-shadow: 0 4px 14px rgba(15, 45, 75, 0.08);
}

.kpi-label {
    font-size: 14px;
    color: #64748b;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    margin-bottom: 8px;
}

.kpi-value {
    font-size: 36px;
    font-weight: 750;
    color: #14395f;
}

.verification-text {
    font-size: 13px;
    color: #64748b;
    margin-top: 8px;
}

.empty-state {
    background-color: white;
    border: 1px solid #dce5ed;
    border-radius: 14px;
    padding: 24px;
    margin-top: 18px;
}

.empty-title {
    font-size: 20px;
    font-weight: 700;
    color: #14395f;
    margin-bottom: 6px;
}

.empty-text {
    font-size: 15px;
    color: #5f6f7f;
}

.stButton button {
    font-size: 15px;
    font-weight: 600;
    min-height: 42px;
    border-radius: 8px;
}

[data-testid="stChatInput"] textarea {
    font-size: 16px;
}

[data-testid="stDataFrame"] {
    border-radius: 10px;
}

footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# Database Functions

def get_schema():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT sql
        FROM sqlite_master
        WHERE type = 'table'
    """)

    tables = cursor.fetchall()
    conn.close()

    return "\n".join(
        table[0]
        for table in tables
        if table[0]
    )


def get_sample_values():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
    """)

    tables = cursor.fetchall()
    sample_values = []

    for table in tables:
        table_name = table[0]

        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()

        for column in columns:
            column_name = column[1]
            column_type = column[2]

            if column_type.upper() == "TEXT":

                cursor.execute(f"""
                    SELECT COUNT(DISTINCT {column_name})
                    FROM {table_name}
                """)

                unique_count = cursor.fetchone()[0]

                if unique_count <= 20:

                    cursor.execute(f"""
                        SELECT DISTINCT {column_name}
                        FROM {table_name}
                        WHERE {column_name} IS NOT NULL
                    """)

                    values = [
                        row[0]
                        for row in cursor.fetchall()
                    ]

                    sample_values.append(
                        f"{table_name}.{column_name}: {values}"
                    )

    conn.close()

    return "\n".join(sample_values)


def run_query(sql_query):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(sql_query)

    rows = cursor.fetchall()
    columns = [column[0] for column in cursor.description]

    conn.close()

    return columns, rows


# AI Function

def ask_agent(question):

    schema = get_schema()
    sample_values = get_sample_values()

    sql_prompt = f"""
You are a SQLite SQL assistant.

Database schema:

{schema}

Sample values found in the database:

{sample_values}

Convert the user's question into the simplest correct SQLite SELECT query.

Rules:
- Only return SQL.
- Only use SELECT statements.
- Use exact table names and exact column names from the schema.
- Never invent tables or columns.
- Use database values when interpreting the question.
- Do not assume values that are not present.
- Do not add filters unless the user asks for them.
- Do not add date filters unless the user asks for a date or time period.
- Do not JOIN tables unless the question requires multiple tables.
- Select only the columns needed to answer the question.
- Give calculated columns clear and readable aliases.
- Use SQLite syntax.

Question:
{question}
"""

    response = ollama.chat(
        model="llama3.2:latest",
        messages=[
            {
                "role": "user",
                "content": sql_prompt
            }
        ]
    )

    sql_query = response["message"]["content"]

    sql_query = sql_query.replace("```sql", "")
    sql_query = sql_query.replace("```", "")
    sql_query = sql_query.strip()

    if not sql_query.lower().startswith("select"):
        raise ValueError("Only SELECT queries are allowed.")

    columns, rows = run_query(sql_query)

    result = [
        dict(zip(columns, row))
        for row in rows
    ]

    if not result:
        return (
            "No matching records were found for that question.",
            sql_query,
            result
        )

    answer_prompt = f"""
You are a healthcare data assistant.

Question:
{question}

Verified query result:
{result}

Answer the question using only the verified query result.

Rules:
- Do not calculate or invent any numbers.
- Use numbers exactly as returned in the result.
- Do not add information that is not present in the result.
- Give a short, clear, and professional answer.
- Do not mention SQL or the database.
"""

    answer_response = ollama.chat(
        model="llama3.2:latest",
        messages=[
            {
                "role": "user",
                "content": answer_prompt
            }
        ]
    )

    answer = answer_response["message"]["content"]

    return answer, sql_query, result


# Display Functions

def show_result_card(result):

    if len(result) == 1 and len(result[0]) == 1:

        column_name = list(result[0].keys())[0]
        value = list(result[0].values())[0]

        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">{column_name.replace("_", " ")}</div>
                <div class="kpi-value">{value}</div>
                <div class="verification-text">
                    Calculated directly from the synthetic healthcare dataset.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    else:

        st.dataframe(
            result,
            use_container_width=True,
            hide_index=True
        )


def show_verification(message, show_sql):

    with st.expander("View Query Result"):
        show_result_card(message["data"])

    if show_sql:
        with st.expander("View Generated SQL"):
            st.code(
                message["sql"],
                language="sql",
                wrap_lines=True
            )


# Session State

if "messages" not in st.session_state:
    st.session_state.messages = []


# Sidebar

st.sidebar.title("CareQuery AI")
st.sidebar.caption("Healthcare Data Assistant")

st.sidebar.subheader("Conversation")

if st.sidebar.button(
    "Clear Conversation",
    use_container_width=True
):
    st.session_state.messages = []
    st.rerun()

st.sidebar.subheader("Settings")

show_sql = st.sidebar.checkbox(
    "Show generated SQL"
)

st.sidebar.subheader("Example Questions")

example_questions = [
    "How many patients are there?",
    "How many visits are there?",
    "How many completed visits are there?",
    "How many no-show visits are there?",
    "What is the average visit duration?",
    "Which employee has the most visits?",
    "Which employee has the most no-shows?",
    "Which service has the most visits?",
    "Which department has the most visits?",
    "Which department has the most completed visits?",
    "Show the top 5 employees by completed visits.",
    "Show the top 5 services by visit count.",
    "How many male and female patients are there?",
    "Which service has the most no-shows?",
    "What was the busiest month?",
    "What is the average duration of completed visits?",
    "Which job title handles the most visits?",
    "How many visits occurred in each department?",
    "Which employee completed the most visits?",
    "Which service has the longest average visit duration?"
]

selected_question = st.sidebar.selectbox(
    "Select a question",
    example_questions
)

ask_example = st.sidebar.button(
    "Ask Selected Question",
    use_container_width=True
)


# Main Header

st.markdown("""
<div class="main-header">
    <div class="main-title">CareQuery AI</div>
    <div class="main-subtitle">
        Healthcare analytics through natural-language questions
    </div>
    <div class="status-line">
        Local AI Model &nbsp; | &nbsp; Secure Analytics &nbsp; | &nbsp; Synthetic Healthcare Data
    </div>
</div>
""", unsafe_allow_html=True)


st.markdown("""
<div class="info-card">
CareQuery AI lets users explore healthcare operational data without writing SQL.
Ask about visits, patients, employees, services, appointment activity, and performance trends.
</div>
""", unsafe_allow_html=True)


# Empty State

if len(st.session_state.messages) == 0:

    st.markdown("""
    <div class="empty-state">
        <div class="empty-title">Start exploring your healthcare data</div>
        <div class="empty-text">
            Select an example question from the sidebar or enter your own question below.
        </div>
    </div>
    """, unsafe_allow_html=True)


# Chat History

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.write(message["content"])

        if message["role"] == "assistant":

            st.caption(
                "Result verified against the synthetic healthcare dataset."
            )

            show_verification(
                message,
                show_sql
            )


# User Input

typed_question = st.chat_input(
    "Ask CareQuery AI a healthcare data question"
)


if ask_example:
    question = selected_question

elif typed_question:
    question = typed_question

else:
    question = None


# Process Question

if question:

    st.session_state.messages.append(
        {
            "role": "user",
            "content": question
        }
    )

    with st.chat_message("user"):
        st.write(question)

    try:

        with st.spinner("Analyzing healthcare data..."):

            answer, sql_query, result = ask_agent(
                question
            )

        assistant_message = {
            "role": "assistant",
            "content": answer,
            "sql": sql_query,
            "data": result
        }

        st.session_state.messages.append(
            assistant_message
        )

        with st.chat_message("assistant"):

            st.write(answer)

            st.caption(
                "Result verified against the synthetic healthcare dataset."
            )

            show_verification(
                assistant_message,
                show_sql
            )

    except Exception as error:

        st.error(
            f"Unable to process the question: {error}"
        )

        if "sql_query" in locals():

            with st.expander("View Generated SQL"):

                st.code(
                    sql_query,
                    language="sql",
                    wrap_lines=True
                )


# Footer

st.markdown("""
<br>
<div style="
    text-align:center;
    color:#7b8794;
    font-size:13px;
    padding-top:18px;
">
CareQuery AI &nbsp; | &nbsp; Local Healthcare Analytics Assistant &nbsp; | &nbsp; Synthetic Data Only
</div>
""", unsafe_allow_html=True)
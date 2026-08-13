# CareQuery AI

CareQuery AI is a healthcare analytics assistant that allows users to ask questions about synthetic healthcare data using natural language.

The application converts user questions into SQL, executes the SQL against a local database, and presents the verified results in a simple and professional interface.

## Features

- Ask healthcare data questions using natural language
- Automatically generate SQL queries
- Dynamically read the database schema
- Use actual database values to improve query accuracy
- Display verified query results
- Optional generated SQL display
- Maintain conversation history
- Clear conversation option
- Selectable example questions
- KPI cards for single-value results
- Tables for multi-row results
- Local AI using Ollama and Llama 3.2
- Synthetic healthcare data generated with Faker

## Technology Stack

- Python
- Streamlit
- SQLite
- Ollama
- Llama 3.2
- Faker

## How It Works

User Question

-> Llama 3.2 generates SQL

-> SQLite executes the query

-> Verified query result

-> CareQuery AI presents the answer

The database is the source of truth. The AI is used to interpret questions, generate SQL, and explain the returned results.

## Setup

Install the required packages:

    python -m pip install -r requirements.txt

Make sure Ollama and Llama 3.2 are available:

    ollama list

If needed:

    ollama pull llama3.2

## Create the Database

    python create_database.py

## Run the Application

    python -m streamlit run app.py

## Example Questions

- How many patients are there?
- How many visits are there?
- How many no-show visits are there?
- What is the average visit duration?
- Which employee has the most visits?
- Which service has the most visits?
- Which department has the most completed visits?
- Show the top 5 employees by completed visits.
- What was the busiest month?

## Data Privacy

All healthcare data in this project is synthetic and generated for demonstration purposes. No real patient information or protected health information is used.

## Purpose

CareQuery AI demonstrates how local AI, SQL, and healthcare analytics can be combined to let users explore data using natural-language questions while keeping results transparent and verifiable.

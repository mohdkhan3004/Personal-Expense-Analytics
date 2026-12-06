# SpendWise — Personal Expense Analytics

A modern, interactive expense-tracking and analytics dashboard built with **Python, Streamlit, Pandas and Plotly**.

## Features

- Overview dashboard with total spend, transaction count, average transaction and daily average
- Date-range and category filters
- Interactive monthly spending area chart and category doughnut chart
- Transaction history with text search and category/payment filters
- Add and delete transactions
- Monthly budget planner with progress indicator and over-budget alert
- Category insights and monthly category comparison
- CSV upload is supported by preparing your own `data/expenses.csv` using the sample format
- Export filtered or complete transaction data to CSV
- Sample dataset included

## Project structure

```text
Personal_Expense_Analytics/
├── app.py
├── requirements.txt
├── README.md
└── data/
    └── expenses.csv
```

## Run on Windows

1. Install Python 3.10 or newer from https://www.python.org/downloads/.
2. Extract the ZIP file.
3. Open the project folder in VS Code or File Explorer.
4. Open PowerShell in this folder.
5. Create a virtual environment:

   ```powershell
   python -m venv .venv
   ```

6. Activate it:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, run this once in the current terminal:

   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\.venv\Scripts\Activate.ps1
   ```

7. Install dependencies:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

8. Start the dashboard:

   ```powershell
   python -m streamlit run app.py
   ```

9. Streamlit will display a local URL, usually `http://localhost:8501`. Open it in your browser.

## Dataset format

`data/expenses.csv` must contain these columns:

- `Date` — date such as `2025-01-02`
- `Category` — expense category
- `Description` — short transaction description
- `Amount` — numeric amount in INR
- `Payment Method` — UPI, Cash, Debit Card, etc.

You can replace the sample CSV with your own records while keeping these column names.

## Notes

- Transactions added or deleted in the app are kept in the current Streamlit session. Download the CSV to save your updated records permanently.
- The sample data is fictional and intended for demonstration.
- The dashboard uses Indian Rupees (₹). Update the `money()` function in `app.py` if you want another currency.

## Resume description

Developed **SpendWise**, an interactive personal expense analytics dashboard using Python, Pandas, Streamlit and Plotly. Implemented transaction management, category-wise spending analysis, monthly trend visualizations, budget tracking, KPI metrics, filtering and CSV export to help users understand spending patterns.

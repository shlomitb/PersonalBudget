# PersonalBudget

A local personal budgeting and expense-tracking application built with Python.

## Project Purpose

The goal of this application is to help manage, understand, and plan personal and household spending.

The application will replace a long-standing Excel-based budgeting workflow with a structured, maintainable application that supports historical expense analysis, budget planning, and future expense forecasting.

## Planned Features

- Import monthly credit-card transactions from Excel
- Import bank transactions from Excel
- Review, validate, and categorize imported transactions
- Detect potential duplicate transactions
- Manage expense categories and subcategories
- Add manual expenses, notes, and adjustments
- Analyze historical spending by month, year, category, and merchant
- Create and manage budgets
- Compare actual spending with planned budgets
- Plan for future expenses and household reserves
- Export transactions and reports to Excel
- Backup and restore application data

## Phase 1 setup

Use Python 3.11 or newer. In PyCharm, configure the project interpreter to use
the project `.venv` virtual environment. From the project directory, install
the project and development dependencies:

```powershell
python -m pip install -e ".[dev]"
```

Run the app in PyCharm with the module/script target `src/personal_budget/app.py`,
or from PowerShell:

```powershell
python -m streamlit run src/personal_budget/app.py --server.address 127.0.0.1
```

The Streamlit configuration also sets the server address to `127.0.0.1`. Do not
change it to a network interface without a separately reviewed security design.

Run automated tests with:

```powershell
python -m pytest
```

## Verified Development Environment

- Python: 3.14.0
- Operating system: Windows 11
- Test framework: Pytest
- Test result: 22 passed

Verified with:

```powershell
python --version
python -m pytest -v


## Local data and security

By default, application data is stored in `%LOCALAPPDATA%\PersonalBudget` on
Windows. Set `PERSONALBUDGET_DATA_DIR` to choose another writable directory
outside the source project. If the directory is unavailable, the app displays a
generic error and does not fall back to a project-local database.

SQLite does not encrypt its database file. Local storage does not by itself
provide encryption or complete security; protect the Windows account and any
copies of the data. Backup encryption is intentionally unresolved for the
later backup phase. The app does not transmit financial data externally and
does not log transaction details. Future Excel imports must treat workbooks as
untrusted input and must not execute macros or follow external workbook links.

Generated databases, journals, backups, workbooks, exports, temporary import
files, and logs are excluded by `.gitignore`. Tests and fixtures must use
synthetic data only.

## Application Characteristics

- Local Windows application
- Local database and data storage
- No cloud dependency or financial account synchronization
- Designed for accuracy, transparency, maintainability, and ease of use

## Development

The application will be developed incrementally, with requirements review, architecture design, implementation, and automated testing at each stage.

See `REQUIREMENTS.md` for the detailed functional and technical requirements.

## Project Status

Phase 1 foundation is implemented. Transaction workflows, Excel import,
reporting, budgets, bank reconciliation, historical migration, reserves, and
budget scenarios are not yet implemented.

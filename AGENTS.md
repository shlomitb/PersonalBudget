# AGENTS.md — Codex Development Instructions

## 1. Project Context

This project is PersonalBudget, a local personal budgeting and expense-tracking application.

The functional and technical requirements are defined in `REQUIREMENTS.md`.

Before implementing or modifying features, review the relevant requirements.

The user is developing the application in PyCharm on Windows, using Python and Codex.

The user has a traditional software development background and prefers structured requirements, architecture, incremental implementation, testing, and code review over unreviewed rapid development.

The goal is to build a reliable, understandable, maintainable application.

## 2. Mandatory Technology Stack

Use the following technologies unless a change is explicitly approved by the user:

- Python.
- Streamlit for the user interface.
- SQLite for persistent local storage.
- Pandas and OpenPyXL for Excel import and export.
- Pydantic where useful for data validation.
- Pytest for automated tests.
- Plotly or suitable Streamlit components for charts.

Do not introduce React, TypeScript, a separate web backend, cloud services, or other substantial technologies without first explaining why they are necessary and obtaining user approval.

Use a Python virtual environment.

Manage dependencies through a clear, reproducible dependency-management file such as `requirements.txt` or `pyproject.toml`.

## 3. Architecture Principles

Keep the application modular.

Separate:

- User interface.
- Application workflows.
- Financial business logic.
- Data import and normalization.
- Data validation.
- Database access.
- Categorization rules.
- Reporting and calculations.
- Configuration and settings.
- Automated tests.

Do not put core financial calculations directly into Streamlit page code.

Avoid monolithic Python files.

Avoid unnecessary abstractions, frameworks, and dependencies.

Prefer straightforward, readable Python that the user can understand, inspect, and maintain.

## 4. Financial Accuracy and Data Integrity

Financial calculations and transaction handling are critical.

Follow these rules:

- Do not use binary floating-point arithmetic for money calculations.
- Use `Decimal` or another explicitly justified precise monetary representation.
- Define and document rounding rules.
- Preserve original imported transaction values and descriptions.
- Do not silently discard imported data.
- Do not silently overwrite user corrections.
- Validate imported data before database insertion.
- Use database transactions for operations that must succeed or fail as a unit.
- Maintain appropriate database constraints and relationships.
- Prevent accidental duplicate imports.
- Distinguish expenses, refunds, reimbursements, transfers, income, and credit-card bill payments.
- Avoid double-counting bank payments that settle credit-card purchases.
- Ensure reserve contributions are not counted again as actual expenses when the future expense occurs.
- Keep actual financial records separate from budgets, forecasts, and scenarios.

Every important financial calculation must be transparent and testable.

If financial behavior is ambiguous, stop and ask the user or propose alternatives for review. Do not invent financial rules.

## 5. Git — Strict User-Controlled Operations

**The user executes all Git commands personally.**

Codex must never execute Git commands that change repository state.

This prohibition includes:

- `git init`
- `git add`
- `git commit`
- `git push`
- `git pull`
- `git fetch`
- `git checkout`
- `git switch`
- `git branch` when creating, deleting, or changing branches
- `git merge`
- `git rebase`
- `git reset`
- `git revert`
- `git stash`
- `git cherry-pick`
- `git clean`
- Any command that changes Git configuration, remotes, branches, staging, commits, or repository history

Do not create or switch branches.

Do not create worktrees.

Do not stage files.

Do not commit.

Do not push.

Do not pull or fetch.

Do not merge or rebase.

Do not modify Git history.

Do not automatically perform any Git operation after implementing a feature.

Codex may use read-only Git commands to inspect the repository, such as:

- `git status`
- `git log`
- `git diff`
- `git show`
- `git branch --show-current`
- `git remote -v`

If a Git operation is needed:

1. Explain why it is needed.
2. Provide the exact command.
3. Explain any important consequences.
4. Wait for the user to execute it.

A general request to implement, test, fix, or refactor code does not grant permission to perform Git operations.

## 6. Protect Existing User Work

Before modifying files:

- Inspect the current project structure.
- Inspect Git status using read-only commands.
- Identify existing user changes.
- Do not overwrite or discard user modifications.
- Do not delete files merely because they appear unnecessary.
- Do not automatically revert changes made outside the current task.

If a requested change conflicts with existing user work, explain the conflict and ask how to proceed.

## 7. Development Workflow

Work in small, reviewable stages.

For each new major feature:

1. Review the relevant requirements.
2. Identify ambiguities or missing decisions.
3. Propose the design and affected modules.
4. Explain any database changes.
5. Define acceptance criteria.
6. Identify automated tests.
7. Implement only the approved scope.
8. Run the relevant tests.
9. Report the results.
10. Summarize files changed, decisions made, limitations, and suggested next steps.

Do not implement the entire application in one large operation.

Do not proceed with major architectural changes without approval.

Do not silently expand the scope of a task.

## 8. Requirements and Design Review

When asked to plan or design:

- Do not begin coding unless explicitly instructed.
- Review `REQUIREMENTS.md`.
- Identify contradictions, missing information, and important design decisions.
- Propose practical alternatives.
- Explain trade-offs in clear language.
- Recommend a solution but leave major decisions to the user.

The user should review the architecture and database schema before significant implementation begins.

## 9. Testing

Use Pytest for automated tests.

Test at least:

- Excel parsing and normalization.
- Required field validation.
- Duplicate detection.
- Import review and commit behavior.
- Transaction classification.
- Category mapping.
- Refund and reimbursement handling.
- Transfer handling.
- Credit-card payment exclusion.
- Financial calculations.
- Monthly and annual totals.
- Budget comparisons.
- Historical data reconciliation.
- Database persistence.
- Backup and restore behavior.

Use synthetic test data.

Do not use the user's actual financial records as committed test fixtures.

Tests must be repeatable and must not depend on external services or the internet.

Do not claim that tests passed unless they were actually executed and the results were observed.

If tests cannot be run, explain why and provide the relevant manual test instructions.

## 10. Database and Migrations

Use SQLite for local persistent storage.

Propose the database schema before implementing major transaction workflows.

Use appropriate:

- Primary keys.
- Foreign keys.
- Unique constraints.
- Indexes.
- Validation.
- Database transactions.

Database changes must be handled safely.

Do not casually delete or recreate the database to accommodate schema changes.

Do not destroy existing user data during migrations or tests.

Use synthetic databases for automated testing.

Explain schema changes and migration behavior before implementation.

## 11. Local Data and Security

The application is intended to run locally on Windows.

Do not add cloud storage, online hosting, financial account synchronization, or external services without approval.

Keep personal financial data out of the source-controlled project.

The local SQLite database should be stored in an appropriate application data directory, not committed to Git.

Ensure `.gitignore` excludes:

- `.idea/`
- `.venv/`
- Python cache files.
- Local database files.
- Local exports containing financial information.
- Temporary files.
- Other sensitive local artifacts.

Do not include real financial records in examples, screenshots, test fixtures, or documentation.

## 12. Code Quality

Write readable, maintainable Python.

Use:

- Clear names.
- Small, focused functions.
- Appropriate type hints.
- Meaningful error handling.
- Documentation where it clarifies important behavior.
- Consistent formatting.

Avoid:

- Excessive abstraction.
- Large monolithic files.
- Hidden side effects.
- Unnecessary dependencies.
- Silent error handling.
- Hardcoded financial assumptions.
- Duplicate business logic across modules.

Do not refactor unrelated code merely because it could be improved.

Keep each change focused on the requested feature.

## 13. User Interaction and Decisions

The user is the product owner and retains control over requirements, architecture, and financial rules.

When a decision materially affects financial correctness, data structure, usability, or future maintainability:

- Explain the issue.
- Present reasonable options.
- Recommend an approach.
- Wait for approval when the decision is significant or requirements are unclear.

Do not make major decisions silently.

## 14. Completion Reports

At the end of every implementation task, provide a concise report containing:

- What was implemented.
- Files created or modified.
- Important design decisions.
- Tests executed and their actual results.
- Known limitations or remaining issues.
- Suggested manual verification.
- Any Git commands the user may wish to execute personally.

Do not execute Git commands as part of the completion process.

Do not claim the feature is fully complete if required tests or acceptance criteria remain unmet.

## 15. Initial Project Instruction

At the beginning of development, do not immediately implement the full application.

First review `REQUIREMENTS.md` and propose:

- Application architecture.
- Project directory structure.
- Initial SQLite schema.
- Credit-card and bank import workflow.
- Duplicate detection and reconciliation approach.
- Implementation phases.
- MVP acceptance criteria.

Wait for the user's review and approval before creating the application implementation.

## 16. Security, Privacy, and Data Protection

Security and privacy are important requirements because the application will store personal financial information.

Codex must proactively identify security and privacy risks during design, implementation, testing, and code review.

### 16.1 Security by Design

- Prefer simple, well-understood security practices over unnecessary complexity.
- Minimize the amount of sensitive information stored.
- Do not expose financial data through unnecessary logs, error messages, temporary files, or debugging output.
- Do not introduce network services, external APIs, telemetry, or cloud storage without user approval.
- Do not assume that a local application is automatically secure merely because it runs on the user's computer.
- Explain relevant security trade-offs before implementing significant changes.

### 16.2 Local Financial Data

- Store the SQLite database and financial exports outside the source-controlled project directory.
- Do not commit real financial data, local databases, backups, or sensitive exports to Git.
- Keep sensitive files excluded through `.gitignore`.
- Do not use real financial records as automated test fixtures.
- Use synthetic data for tests, examples, and development demonstrations.
- Avoid storing unnecessary account identifiers or sensitive personal information.
- Explain the implications of database storage, backups, and local file permissions.

### 16.3 Excel Import Security

Treat imported Excel files as untrusted input.

- Validate file types, worksheet structure, expected columns, data types, and field lengths.
- Handle malformed files gracefully.
- Do not execute macros or embedded code from imported workbooks.
- Do not follow external links or connections in imported workbooks.
- Avoid unsafe deserialization techniques.
- Prevent malformed data from causing unexpected application behavior or corrupting the database.
- Use parameterized database queries rather than constructing SQL statements from imported values.
- Validate records before inserting them into the database.

### 16.4 Application and Database Security

- Use appropriate database constraints and transactions.
- Handle errors without exposing unnecessary sensitive information.
- Avoid unsafe file paths and uncontrolled file access.
- Do not use shell commands constructed from untrusted input.
- Do not expose the local application to the network unnecessarily.
- Do not disable Windows security controls or antivirus protections to make the application work.
- If authentication or encryption is proposed, explain the threat it addresses and its practical limitations.

### 16.5 Dependencies and Software Supply Chain

- Use established, maintained Python packages.
- Avoid unnecessary dependencies.
- Explain the purpose of new dependencies.
- Review relevant dependency security concerns.
- Use a reproducible dependency-management approach.
- Do not install or execute arbitrary scripts from untrusted sources without user approval.

### 16.6 Backups and Recovery

- Backups must preserve data integrity.
- Backup and restore operations must be tested.
- Clearly identify backup locations and file contents.
- Avoid accidental overwriting of existing backups.
- Explain that backups contain sensitive financial information and require appropriate protection.
- Consider whether backups should be encrypted and discuss practical options with the user.

### 16.7 AI-Assisted Development and External Services

- Do not send actual financial records, database contents, account details, or sensitive personal information to external AI services unless the user explicitly approves.
- Use synthetic examples when asking Codex to debug or test financial workflows.
- Avoid including sensitive data in prompts, source code, test logs, or error reports.
- Before proposing a feature that sends data externally, explain what information would be transmitted, where it would go, and why it is needed.

### 16.8 Security Review During Development

At each major implementation stage:

1. Identify relevant security and privacy risks.
2. Review the implementation for common vulnerabilities.
3. Explain any significant risks or trade-offs to the user.
4. Recommend practical mitigations.
5. Include relevant security tests where appropriate.

Do not claim that an application is secure merely because it passes automated tests.

If a security concern is discovered, explain its severity, possible impact, and recommended remediation.

Security decisions that materially affect data protection, external data transmission, encryption, or user privacy require user review and approval.
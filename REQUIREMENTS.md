# PersonalBudget — Application Requirements

**Document status:** Initial requirements baseline  
**Application status:** Project setup; implementation has not started  
**Platform:** Local Windows application  
**Primary user:** One individual managing personal and household spending

## 1. Purpose

PersonalBudget is a local personal budgeting and expense-tracking application intended to replace a long-standing Excel-based budgeting workflow.

The application should help the user:

- Understand actual spending patterns based on historical financial records.
- Organize and categorize expenses.
- Analyze monthly and annual spending.
- Create realistic budgets based on historical spending and future expectations.
- Compare actual spending with planned budgets.
- Plan for irregular, exceptional, and future expenses.
- Explore alternative spending and budget scenarios.
- Maintain financial records and notes without relying on a manually maintained yearly Excel workbook.

The application must prioritize financial accuracy, transparency, data integrity, usability, and maintainability.

## 2. Scope

### 2.1 Included

The application should support:

- Importing monthly credit-card transactions from Excel.
- Importing bank transactions from Excel.
- Reviewing and validating imported transactions.
- Categorizing and classifying transactions.
- Detecting potential duplicate imports.
- Managing categories and subcategories.
- Recording manual expenses and other financial entries.
- Maintaining transaction notes and monthly notes.
- Analyzing historical spending.
- Creating monthly and annual budgets.
- Comparing actual spending with budgets.
- Estimating future spending based on historical information.
- Planning for future and exceptional expenses.
- Creating alternative budget scenarios.
- Exporting data and reports to Excel.
- Backing up and restoring application data.

### 2.2 Explicitly Excluded

This application is not intended to be a comprehensive financial planning or investment application.

The following are out of scope:

- Pension planning or pension account analysis.
- Israeli retirement benefits or Bituach Leumi calculations.
- US Social Security planning.
- Investment accounts, securities, or portfolio management.
- Investment income or investment withdrawal planning.
- Israeli or US tax calculations and tax reporting.
- Inheritance, trusts, or estate planning.
- Automatic bank or credit-card account synchronization.
- Initiating payments or financial transactions.
- Cloud hosting or cloud-based financial data storage.

The application focuses on spending, budgeting, historical analysis, and future expense planning.

## 3. User and Expense Ownership

The initial application is designed for a single user.

The user may wish to distinguish between:

- Personal expenses.
- Household expenses.
- Expenses paid by the user but shared with another household member.
- Expenses paid by another household member but relevant to the household budget.

The data model and application design should allow for ownership and expense-sharing concepts without requiring a multi-user application.

The exact rules for shared expenses and household contribution calculations remain an open design decision.

## 4. Financial Data Sources

### 4.1 Credit-Card Transactions — Primary Source

The main source of expense data is monthly Excel exports downloaded from the credit-card provider.

The export contains provider-defined transaction information and categories.

The application must:

- Import the Excel file without requiring manual reformatting.
- Preserve the original transaction information.
- Retain the provider's original category.
- Map provider categories to application-defined categories.
- Allow the user to correct categories and classifications.
- Preserve transaction date and billing date.
- Preserve the card identifier, such as the last four digits, where available.
- Preserve original and charged amounts and currencies when available.
- Handle regular billing transactions and immediate transactions.
- Identify refunds, cancellations, credits, and other non-expense transactions.
- Support importing multiple monthly files over time.

The exact monthly reporting convention must be configurable or agreed upon during design. The application should retain both transaction date and billing date so that the user can analyze spending according to either convention.

### 4.2 Bank Transactions — Secondary Source

The bank Excel export is used primarily to identify transactions not already represented by credit-card purchases.

Examples include:

- Checks.
- Transfers to service providers.
- Gardener or plumber payments.
- Direct debits.
- Bank fees.
- Other expenses paid directly from the bank account.

The application must preserve the original bank transaction details and allow classification and categorization.

Bank transactions must be handled carefully to prevent double-counting.

Examples:

- A payment from the bank account to settle a credit-card bill is not a new expense.
- A transfer between the user's own accounts is not an expense.
- A bank debit already represented by a credit-card purchase must not be counted twice.
- Refunds and reimbursements must be identified and handled appropriately.

### 4.3 Manual Entries

The user must be able to enter transactions manually.

Examples include:

- Cash expenses.
- Expenses not present in imported files.
- Adjustments or corrections.
- Expenses paid by another household member.
- Other financial records the user wishes to include.

Manual entries should support date, amount, description, category, classification, ownership, notes, and other relevant fields.

## 5. Transaction Classification

Every financial record must have an explicit classification.

Suggested classifications:

- Expense.
- Income or reimbursement.
- Refund or credit.
- Transfer between accounts.
- Credit-card bill payment.
- Excluded from spending analysis.
- Unclassified / requires review.

The application must distinguish between a transaction's classification and its expense category.

For example, a transaction can be classified as an expense and categorized as Utilities / Electricity.

A transaction classified as a transfer must not automatically be included in expense totals.

A credit-card bill payment must not be counted as an additional expense when the underlying card purchases have already been imported.

Unclassified records must be visible and easy to review.

## 6. Categories and Subcategories

The user must be able to define and maintain categories and subcategories.

The category system should be flexible rather than hardcoded.

The following is an initial suggested structure. It must be configurable and may be revised after examining historical data.

### 6.1 Food

- Groceries.
- Food and household food purchases.
- Eating out.
- Other food-related expenses.

### 6.2 Utilities and Household Services

- Water.
- Arnona.
- Electricity.
- Gas.
- Internet.
- Television.
- Telephone and mobile phone.
- Cleaning.
- Gardener.
- Water filter.
- Plumbing services.
- Other household services.

### 6.3 House Maintenance and Equipment

- Repairs.
- Air conditioning.
- Heating.
- Roof repairs.
- Electrical repairs.
- Furniture and household equipment.
- Pest control.
- Home insurance.
- Other maintenance.

### 6.4 Car and Transportation

- Fuel.
- Insurance.
- Repairs.
- Tires.
- Servicing.
- Registration and licensing.
- Road tolls.
- Other transportation expenses.

### 6.5 Health

- Health fund / Leumit.
- Private health insurance.
- Dental.
- Glasses and vision.
- Checkups.
- Hearing-related expenses.
- Other health expenses.

### 6.6 Vacations and Travel

- Domestic accommodation.
- International travel.
- Travel insurance.
- eSIM and communication.
- Transportation during travel.
- Other vacation expenses.

### 6.7 Lifestyle and Personal Expenses

- Haircuts.
- Classes.
- Hobbies.
- Art and creative activities.
- Books and culture.
- Exercise and recreation.
- Plants and gardening purchases.
- Gifts.
- Birthdays.
- Weddings.
- Other personal expenses.

### 6.8 Charity

- Tzedaka.
- Other charitable contributions.

### 6.9 Other

A configurable category for expenses that do not fit existing categories.

The application should allow adding, renaming, reorganizing, and disabling categories and subcategories without losing historical records.

## 7. Transaction Data Requirements

Each transaction record should support the following information, as applicable:

- Internal unique identifier.
- Transaction date.
- Billing date.
- Description or merchant.
- Original imported description.
- Original provider category.
- Application category and subcategory.
- Classification.
- Amount.
- Currency.
- Original amount and currency, when applicable.
- Payment source.
- Card or account identifier.
- Ownership or expense-sharing information.
- Import source.
- Import batch identifier.
- Notes.
- Tags or labels.
- User correction history or relevant audit information.
- Date the record was imported or created.

The exact schema should be proposed by Codex and reviewed before implementation.

Original imported values must not be silently overwritten by user categorization or normalization.

## 8. Import Workflow and Data Integrity

Imports must be designed as a controlled process.

The expected workflow is:

1. Select an Excel file.
2. Identify the file type and relevant worksheet.
3. Parse and normalize the data.
4. Validate required fields and data types.
5. Display a preview of imported records.
6. Identify potential duplicates and existing records.
7. Identify records requiring classification or categorization.
8. Allow the user to review and correct issues.
9. Commit accepted records to the database.
10. Provide a summary of imported, rejected, skipped, and flagged records.

The application must not silently discard data or commit invalid records without appropriate handling.

### 8.1 Duplicate Detection

Imported files may not contain a globally unique transaction identifier.

The application must therefore support duplicate detection using a combination of relevant fields, potentially including:

- Transaction date.
- Merchant or description.
- Amount and currency.
- Card or account identifier.
- Transaction type.
- Billing date.
- Provider reference, when available.

Duplicate detection must distinguish between confirmed duplicates and possible duplicates.

The application must not automatically discard transactions solely because they have the same date and amount.

The user must be able to review uncertain cases.

The import process should be repeatable: importing the same file twice must not silently double-count its transactions.

### 8.2 Import History

The application should maintain import history, including:

- File name.
- Source type.
- Import date.
- Number of records processed.
- Number of records accepted.
- Number of records skipped or rejected.
- Import warnings and errors.

## 9. Historical Excel Migration

The user has maintained yearly Excel budgeting workbooks for many years.

The historical workbooks contain monthly transaction sheets, notes, expense details, and manually organized annual summaries.

The existing workbook structure is inconsistent and should not dictate the design of the new application.

The application should support a separate historical migration process.

The migration should:

- Allow importing useful historical transaction-level data where available.
- Allow importing monthly or annual category totals where transaction-level records are unavailable.
- Preserve historical notes where feasible.
- Identify the source workbook, worksheet, and relevant period.
- Distinguish historical summary records from individual transactions.
- Avoid double-counting historical totals and imported transaction-level data.
- Provide a review and reconciliation process.
- Clearly identify historical data that has not been fully validated.

Historical migration is not required for the initial MVP if the core application is not yet stable.

The user does not intend to continue maintaining the old Excel workbook as the primary budgeting system.

## 10. Historical Spending Analysis

The application should support analysis of actual historical expenses.

The user should be able to view spending by:

- Month.
- Year.
- Category.
- Subcategory.
- Merchant or provider.
- Payment source.
- Ownership.
- Expense classification.
- Regular versus irregular expense.
- Exceptional or one-time expense.

The application should support:

- Monthly and annual totals.
- Category and subcategory totals.
- Comparisons between years.
- Monthly spending trends.
- Average spending over a selected historical period.
- Identification of unusually high or exceptional expenses.
- Filtering and drill-down to the underlying transactions.

All summary totals must be traceable to their underlying records.

## 11. Budget Planning

The application must allow the user to create budgets at category and subcategory level.

Budget support should include:

- Monthly budget amounts.
- Annual budget amounts.
- Categories with different amounts in different months.
- Actual spending versus planned spending.
- Remaining budget.
- Over-budget indicators.
- Annual and monthly summaries.

Budget values must be explicitly set or approved by the user.

The application must not silently change a budget based on spending history or forecasts.

## 12. Historical-Derived Budget Estimates

The application should help the user estimate future spending using historical data.

Possible estimation methods include:

- Average monthly spending over a selected period.
- Average annual spending.
- Recent-period average.
- Separate treatment of irregular or exceptional expenses.
- User-defined adjustments.

The application should clearly explain how an estimate was calculated.

Estimates are suggestions, not automatic budget changes.

The user must be able to review, modify, and approve suggested budget values.

## 13. Future Expenses and Reserves

The application should support planning for future expenses and irregular household costs.

Examples:

- Roof repairs.
- Air conditioning replacement.
- Heating equipment.
- Furniture.
- Major repairs.
- Other planned household projects.

Future expense planning should distinguish between:

1. Actual expense incurred.
2. Planned future expense.
3. Reserve or savings allocation intended to fund a future expense.

Reserve contributions are not actual expenses and must not be double-counted as spending when the eventual purchase or repair is recorded.

The application should allow the user to define:

- Expected expense.
- Estimated amount.
- Expected date or period.
- Priority.
- Funding or reserve plan.
- Notes.
- Actual cost when completed.

## 14. Budget Scenarios

The application should support multiple budget scenarios.

Examples:

- Current spending pattern.
- Realistic future budget.
- More comfortable budget.
- Reduced-spending scenario.
- Scenario incorporating planned major expenses.

Scenarios must be independent of actual transaction records.

Changing a scenario must not alter historical transactions or the primary budget.

The application should allow comparing scenarios by category and total annual spending.

Scenario planning may be implemented after the core budgeting workflow is stable.

## 15. Reports and Dashboard

The application should provide a useful dashboard and reporting interface.

Suggested dashboard information:

- Current month's spending.
- Current year's spending.
- Spending by category.
- Actual versus budget.
- Remaining budget.
- Recent transactions.
- Unclassified or unreconciled transactions.
- Import warnings.
- Upcoming planned expenses.

Reports should allow filtering by period and category and drilling down to transaction-level details.

The user should be able to export reports and underlying records to Excel.

## 16. Excel Import and Export

Excel is the primary external data exchange format.

The application should support:

- Importing credit-card Excel files.
- Importing bank Excel files.
- Exporting transaction records.
- Exporting monthly summaries.
- Exporting annual summaries.
- Exporting budget comparisons.
- Exporting future expense plans.
- Exporting historical analysis.

The export format should be clear, structured, and usable outside the application.

The application should not depend on a particular yearly workbook layout for its internal data storage.

## 17. User Interface

The interface should prioritize ease of use and clear financial information.

Suggested screens:

- Dashboard.
- Transactions.
- Import transactions.
- Import review and reconciliation.
- Categories and categorization rules.
- Manual transaction entry.
- Monthly spending analysis.
- Annual spending analysis.
- Budgets.
- Actual versus budget.
- Future expenses and reserves.
- Budget scenarios.
- Historical migration.
- Reports and Excel export.
- Settings and backup/restore.

The interface should allow users to move easily between summary information and underlying transaction records.

The design should avoid unnecessary complexity and excessive manual data entry.

## 18. Technology Stack

The preferred technology stack is:

- **Programming language:** Python.
- **User interface:** Streamlit.
- **Database:** SQLite.
- **Excel processing:** Pandas and OpenPyXL.
- **Data validation:** Pydantic where appropriate.
- **Automated testing:** Pytest.
- **Charts:** Plotly or suitable Streamlit chart components.
- **Development environment:** PyCharm.
- **Version control:** Git.
- **AI-assisted development:** Codex.

The user is familiar with Python and intends to develop the application in PyCharm with Codex.

The preferred stack should be followed unless Codex identifies a specific requirement that cannot be reasonably satisfied with it. Any proposed change must be explained and approved before implementation.

## 19. Architecture and Maintainability

The application must use a modular architecture.

The following concerns should be separated:

- User interface.
- Application workflows.
- Financial calculations and business rules.
- Excel import and export.
- Data validation and normalization.
- Database access.
- Categorization and matching rules.
- Reporting and analysis.
- Configuration and settings.
- Automated tests.

The UI must not contain the core financial calculations directly.

The database must be designed around structured transaction records and related entities rather than storing only monthly totals.

The architecture should support future enhancements without requiring a complete rewrite.

Avoid unnecessary frameworks, complex abstractions, and dependencies.

## 20. Local Operation and Data Protection

The initial application is intended for local use on Windows.

Requirements:

- Financial data stored locally.
- No cloud database.
- No automatic financial account synchronization.
- No online hosting requirement.
- No dependency on an internet connection during normal application use once installed.
- Backup and restore capability.
- Clear separation between source files and personal financial data.
- No real financial data in automated tests or example fixtures.
- No sensitive financial data committed to Git.

The application should use a local SQLite database stored in an appropriate data directory, not inside the source-controlled project files by default.

## 21. MVP — Minimum Viable Product

The initial MVP should include:

1. Local application setup and configuration.
2. SQLite database and data access layer.
3. Category and subcategory management.
4. Credit-card Excel import.
5. Bank Excel import.
6. Import validation and review.
7. Duplicate detection.
8. Transaction classification and categorization.
9. Manual transaction entry.
10. Transaction notes.
11. Monthly spending summary.
12. Annual spending summary.
13. Category and subcategory analysis.
14. Basic budget creation.
15. Actual versus budget reporting.
16. Excel export.
17. Backup and restore.
18. Automated tests for core financial logic and import workflows.

Historical migration, advanced forecasting, future expense reserves, and multiple budget scenarios should follow after the core transaction and budgeting workflows are reliable.

## 22. Development Process

The application must be developed incrementally.

Before implementation of major features, Codex should:

- Review the relevant requirements.
- Identify ambiguities.
- Propose the design.
- Explain data model changes.
- Define acceptance criteria.
- Identify relevant tests.

Each implementation stage should include:

- Implementation.
- Automated tests.
- Manual testing instructions.
- A summary of changes.
- Known limitations.
- Updated documentation where appropriate.

Codex must not silently make major financial-logic or architectural decisions when requirements are ambiguous.

The user will review and approve major design decisions before implementation.

## 23. Git and Version Control — User-Controlled Operations

The user retains complete control over Git and repository management.

Codex must never execute Git commands that change repository state.

This includes:

- Creating, switching, renaming, or deleting branches.
- Creating or deleting worktrees.
- Staging files.
- Committing changes.
- Pushing or pulling changes.
- Merging or rebasing branches.
- Resetting, reverting, or discarding changes.
- Stashing or applying stashes.
- Cherry-picking commits.
- Modifying Git configuration or remote settings.

Codex may inspect Git status and history using read-only commands.

Codex may recommend Git operations and provide exact commands for the user to execute.

Whenever a Git operation is needed, Codex must explain the recommended command and wait for the user to execute it independently.

Codex must not assume permission to execute a Git operation from a general instruction to implement, test, refactor, or fix code.

## 24. Open Design Decisions

The following decisions must be clarified during architecture design:

- Whether spending reports show full household expenses, the user's share, or both.
- How expenses paid by another household member should be represented.
- How shared expenses should be allocated.
- Whether multiple credit cards and bank accounts need to be supported from the beginning.
- How multi-currency transactions should be handled.
- Which date should be used for monthly spending reports by default.
- Whether historical data should be imported as transactions, summaries, or both.
- How refunds and reimbursements should be linked to original expenses.
- How credit-card bill payments should be identified and excluded from expense totals.
- How recurring future expenses should be represented.
- How historical averages should be calculated.
- How monthly reconciliation and closing should work.

Codex should identify these decisions, propose practical options, explain trade-offs, and request user approval where necessary.

## 25. Acceptance Criteria for the Application

The application should ultimately meet the following standards:

- Imported financial records are not silently lost.
- Reimporting a file does not silently duplicate its transactions.
- Expense totals are accurate and reproducible.
- Transfers and credit-card payments are not double-counted.
- Refunds and reimbursements are handled transparently.
- User corrections and category mappings persist.
- Monthly and annual reports can be traced to underlying records.
- Budgets and scenarios do not alter actual transaction history.
- Personal financial data remains local and is not committed to Git.
- Core financial calculations and import logic are covered by automated tests.
- The application is understandable, maintainable, and usable by the user without relying on Codex to operate it.
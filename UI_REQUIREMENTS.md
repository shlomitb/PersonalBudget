# PersonalBudget UI Requirements

**Version:** 1.0  
**Status:** Agreed requirements for the first UI release  
**Scope:** Phase 2 UI for the existing Category and Transaction Core

## 1. Purpose

Provide a simple local Streamlit interface for managing categories and transactions in PersonalBudget. The UI must use the existing business services and persistence layer rather than duplicating business rules.

## 2. Scope

### Included
- Home page / landing view
- Category listing and management
- Transaction entry, listing, filtering, details, editing, and deletion
- Basic validation and user-friendly error handling
- Tests for UI-facing behavior and any new service functionality required

### Excluded
- File imports or bank/card statement ingestion
- Reports, charts, budgets, or monthly/annual analysis
- Excel migration or export
- Reconciliation
- Future expense planning or scenario analysis
- Automatic currency conversion
- Cloud access or multi-user support

## 3. Application structure

The app should provide three clear sections:
- **Home:** concise landing page with navigation and a brief description of the app
- **Transactions:** add, view, filter, edit, and delete transactions
- **Categories:** view, create, rename, and deactivate categories

Use native Streamlit components. Keep UI code separate from business logic and persistence.

## 4. Category management

### Display
- Show expense and income categories separately.
- Show top-level categories and their subcategories in a readable hierarchy.
- Make active and inactive categories distinguishable.
- Existing transactions must continue to display their category even if it has since been deactivated.

### Create
- Allow creation of a top-level expense or income category.
- Allow creation of a subcategory under an active top-level category of the same type.
- Validate required names and prevent duplicate names at the same hierarchy level.
- Do not permit a subcategory beneath another subcategory.

### Rename and deactivate
- Allow renaming categories while preserving their IDs and historical transaction references.
- Allow deactivation rather than physical deletion.
- Inactive categories remain visible for historical use but cannot be selected for new transactions.
- Clearly indicate success or validation errors.

## 5. Transaction entry

### Fields
Provide controls for:
- Transaction type
- Transaction date (required)
- Billing date (optional)
- Description
- Positive amount
- Currency (ISO 4217 code; default may be configured)
- Category, where required
- Ownership: Personal or Household
- Optional household allocation amount
- Payment source
- Notes

### Transaction types and category behavior
- Expense: requires an active expense category.
- Refund and Reimbursement: require an active expense category and reduce spending in that category.
- Income: requires an active income category.
- Transfer and Credit-card payment: do not require a category.
- Excluded and Unclassified: may be uncategorized and must not silently count as expense or income.

Show category controls only when relevant to the selected transaction type, and restrict choices to active categories of the appropriate type.

### Validation and save behavior
- The user enters amounts as positive values; transaction type determines financial effect.
- Validate required fields, amount, date, currency, category/type match, ownership, and household allocation using the existing service rules.
- Household allocation is an explicit amount, optional, applies only to Household transactions, uses the same currency, and cannot exceed the transaction amount.
- Do not assume a 50/50 household split.
- Save only when the user explicitly submits the form.
- On success, show confirmation and clear/reset the form as appropriate.
- On failure, show a useful message and preserve entered values.
- Prevent accidental duplicate submission during Streamlit reruns.

## 6. Transaction list

- Show all transactions by default, newest transaction date first.
- Display date, description, type, amount, currency, category, ownership, and payment source.
- Make it possible to distinguish refunds/reimbursements and other non-expense transaction types.
- Provide filters for date range, transaction type, category, ownership, payment source, and currency.
- Provide a text search for description.
- Filters must not modify or delete stored data.
- If no transactions match, show a clear empty-state message.

## 7. Transaction details and editing

- Allow the user to view the full details of a selected transaction.
- Allow editing existing transactions.
- Editing must preserve the transaction ID and update the existing record rather than creating a duplicate.
- Apply the same validation rules as transaction creation.
- Editing requires an update operation in the transaction service and corresponding tests before UI wiring.

## 8. Transaction deletion

- Allow permanent deletion of a transaction.
- Require an explicit confirmation before deletion.
- Clearly state that deletion is permanent.
- After deletion, refresh the list and show confirmation.
- Do not implement a trash/recovery feature in this release.

## 9. Architecture and implementation constraints

- Use Streamlit for the UI.
- UI code calls the existing category and transaction services.
- Do not duplicate business validation in the UI as the authoritative validation layer.
- Keep database access and connection lifecycle consistent with the existing application foundation.
- Keep user data local; no external APIs, telemetry, or data transmission.
- Do not log sensitive transaction values.
- Use the existing schema and migrations; add migrations only when a requirement needs a schema change.
- Keep implementation modular but avoid unnecessary abstractions.

## 10. Testing requirements

- Unit tests for any new or changed service behavior.
- Tests for validation, persistence, and transaction update/delete behavior.
- UI tests where practical; otherwise test page/service integration through small testable functions and manually verify Streamlit flows.
- Use synthetic test data only.
- Confirm invalid input produces a visible error and does not persist a record.
- Confirm successful submission persists exactly one record.
- Confirm filtering affects displayed results only.
- Confirm inactive categories remain available for historical display but are not offered for new transactions.

## 11. Definition of Done

- Home, Transactions, and Categories sections are accessible and understandable.
- Category creation, rename, and deactivation work with correct validation.
- Transactions can be created, listed, filtered, viewed, edited, and permanently deleted with confirmation.
- Business rules are enforced by services.
- Tests pass.
- No sensitive or real financial data is included in tests, logs, or repository files.
- README is updated with instructions to run the UI and any new user-facing behavior.

## 12. Suggested implementation order

1. Add simple navigation and Home page; retain safe database initialization and error handling.
2. Display categories and add category creation.
3. Add category rename and deactivation.
4. Add transaction entry form and service integration.
5. Add transaction listing and sorting.
6. Add filters and description search.
7. Add transaction update service, tests, and edit UI.
8. Add transaction deletion confirmation.
9. Run full tests and manually verify key user workflows.

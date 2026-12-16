<!-- source: DeepWiki mcp.deepwiki.com · repo odoo/odoo · extra page Expenses · fetched 2026-11-17 -->

# Expenses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addons/hr/controllers/hr_org_chart.py](addons/hr/controllers/hr_org_chart.py)
- [addons/hr/static/src/fields/boolean_radio.js](addons/hr/static/src/fields/boolean_radio.js)
- [addons/hr_expense/models/__init__.py](addons/hr_expense/models/__init__.py)
- [addons/hr_expense/models/account_move.py](addons/hr_expense/models/account_move.py)
- [addons/hr_expense/models/hr_employee.py](addons/hr_expense/models/hr_employee.py)
- [addons/hr_expense/models/hr_expense.py](addons/hr_expense/models/hr_expense.py)
- [addons/hr_expense/models/hr_expense_product_job_position_limit.py](addons/hr_expense/models/hr_expense_product_job_position_limit.py)
- [addons/hr_expense/models/ir_attachment.py](addons/hr_expense/models/ir_attachment.py)
- [addons/hr_expense/models/product_product.py](addons/hr_expense/models/product_product.py)
- [addons/hr_expense/security/ir.access.csv](addons/hr_expense/security/ir.access.csv)
- [addons/hr_expense/tests/__init__.py](addons/hr_expense/tests/__init__.py)
- [addons/hr_expense/tests/test_expense_job_position_limits.py](addons/hr_expense/tests/test_expense_job_position_limits.py)
- [addons/hr_expense/tests/test_expenses.py](addons/hr_expense/tests/test_expenses.py)
- [addons/hr_expense/tests/test_expenses_access_rights.py](addons/hr_expense/tests/test_expenses_access_rights.py)
- [addons/hr_expense/tests/test_expenses_states.py](addons/hr_expense/tests/test_expenses_states.py)
- [addons/hr_expense/views/account_move_views.xml](addons/hr_expense/views/account_move_views.xml)
- [addons/hr_expense/views/hr_expense_views.xml](addons/hr_expense/views/hr_expense_views.xml)
- [addons/hr_expense/views/product_product_views.xml](addons/hr_expense/views/product_product_views.xml)
- [addons/point_of_sale/models/pos_category.py](addons/point_of_sale/models/pos_category.py)
- [addons/point_of_sale/views/pos_category_view.xml](addons/point_of_sale/views/pos_category_view.xml)
- [addons/point_of_sale/views/product_view.xml](addons/point_of_sale/views/product_view.xml)
- [addons/pos_self_order_qfpay/static/tests/tours/qfpay_self_tour.js](addons/pos_self_order_qfpay/static/tests/tours/qfpay_self_tour.js)
- [addons/product/models/product_product.py](addons/product/models/product_product.py)
- [addons/product/models/product_template.py](addons/product/models/product_template.py)
- [addons/product/tests/test_barcode.py](addons/product/tests/test_barcode.py)
- [addons/product/tests/test_variants.py](addons/product/tests/test_variants.py)
- [addons/product/views/product_template_views.xml](addons/product/views/product_template_views.xml)
- [addons/product/views/product_views.xml](addons/product/views/product_views.xml)
- [addons/product_expiry/views/product_template_views.xml](addons/product_expiry/views/product_template_views.xml)
- [addons/stock/models/res_partner.py](addons/stock/models/res_partner.py)
- [addons/stock/views/product_views.xml](addons/stock/views/product_views.xml)
- [addons/stock/views/stock_lot_views.xml](addons/stock/views/stock_lot_views.xml)
- [addons/stock_dropshipping/models/stock.py](addons/stock_dropshipping/models/stock.py)
- [addons/stock_dropshipping/models/stock_move_line.py](addons/stock_dropshipping/models/stock_move_line.py)
- [addons/website_sale/views/product_views.xml](addons/website_sale/views/product_views.xml)
- [doc/cla/corporate/akretion.md](doc/cla/corporate/akretion.md)

</details>



The expense system in Odoo enables employees to record, submit, approve, and get reimbursed for business-related costs. It integrates Human Resources (employee management) with Accounting (journal entries, payments) and analytic accounting to provide complete traceability and control over expenses.

## Overview

The core entity in the system is the `hr.expense` model, which represents a single incurred cost. The expenses go through a lifecycle starting from draft creation, submission for approval, approval, accounting posting, and payment reconciliation.

Key features include:

- **Payment Modes**: Expenses can be paid either by the employee (`own_account`), requiring reimbursement, or directly by the company (`company_account`), which affects how accounting entries and payments are handled [addons/hr_expense/models/hr_expense.py:204-207]().
- **Product-based Categories**: Products tagged with `can_be_expensed` act as expense categories and determine default accounts for expense lines [addons/hr_expense/models/hr_expense.py:98-106]().
- **Accounting Integration**: Upon posting, expenses generate corresponding `account.move` and `account.move.line` entries to record the financial impact in accounting [addons/hr_expense/models/account_move.py:12]().

Sources: [addons/hr_expense/models/hr_expense.py:98-106,204-207](), [addons/hr_expense/models/account_move.py:12]()

---

## Expense Lifecycle and States

The `hr.expense` entity transitions through a defined state machine reflecting expense processing stages. The state also limits who can execute specific operations, enforcing roles based on user groups identified as Employee, Officer, or Manager [addons/hr_expense/models/hr_expense.py:24-42]().

### State Transitions

| State       | Description                                         | Transition Methods                |
|-------------|-----------------------------------------------------|---------------------------------|
| draft       | Initial expense creation, editable by the creator  | `create()`, `write()`             |
| submitted   | Submitted to manager/officer for approval           | `action_submit()` [line 825-832]()|
| approved    | Manager/officer has validated the expense           | `action_approve()`                |
| posted      | Accounting entries have been created                 | `action_post()`                   |
| in_payment  | Payment registered but not cleared                    | Automated post-payment states    |
| paid        | Payment reconciled and expense closed                | Via payment reconciliations      |
| refused     | Expense rejected                                     | `action_refuse()` if implemented |

The transitions follow this general sequence:

```mermaid
flowchart LR
    D["Draft"]
    S["Submitted"]
    A["Approved"]
    P["Posted"]
    IP["In Payment"]
    PA["Paid"]
    R["Refused"]
    
    D -->|Submit| S
    S -->|Approve| A
    A -->|Post| P
    P -->|Payment registration| IP
    IP -->|Payment reconciliation| PA
    S -->|Refuse| R
```

Permissions (simplified):

- **Submit**: Employee, Officer related to employee, Manager always.
- **Approve/Refuse**: Officer related to employee, Manager always.
- **Post**: Billing accountant for approved expenses [addons/hr_expense/models/hr_expense.py:24-42]().

Sources: [addons/hr_expense/models/hr_expense.py:24-42,124-146,825-832]()

---

## Accounting Integration

The posting phase is where HR expenses transition into accounting entries, handled primarily by the `hr.expense.post.wizard`.

### Process Overview

- For `own_account` payment mode:
  - Generates a vendor bill payable to the employee’s `work_contact_id` partner.
  - The credit line of the journal entry points to the employee payable account.
  - Creates an `account.move` in draft state initially, to be validated/post later [addons/hr_expense/tests/test_expenses.py:113-117]().
  
- For `company_account` payment mode:
  - Creates a journal entry reflecting immediate or eventual payment from the company’s bank or credit card account.
  - The journal entry for company-paid expenses is usually posted immediately.
  - Expenses paid by the company cannot be batched into a single move; they generate one move per expense for clarity and audit [addons/hr_expense/models/account_move.py:30-35]().

- The accounting lines ensure that:
  - The employee’s partner is correctly referenced, preventing incorrect payment partner links.
  - Tax lines and analytic distributions are reflected in the expense move lines.

### Diagram: Expense to Accounting Mapping

```mermaid
graph TD
    subgraph HR_Space
        EXP["hr.expense"]
        EMP["hr.employee"]
    end
    
    subgraph Accounting_Space
        MOVE["account.move"]
        LINE_EXP["account.move.line (Expense)"]
        LINE_PAY["account.move.line (Payable/Payment)"]
        PAY["account.payment"]
    end
    
    EXP -- "action_post()" --> MOVE
    EXP -- "expense_id link" --> LINE_EXP
    EMP -- "work_contact_id => partner" --> MOVE
    MOVE -- "move lines" --> LINE_EXP
    MOVE -- "move lines" --> LINE_PAY
    PAY -- "reconciles" --> LINE_PAY
    PAY -- "links to" --> EXP
```

### Payment Posting and Locking

- Payments linked to expenses have locked fields (amount, journal, partner) to maintain data integrity once registered in the expense flow.
- Once an expense payment is fully reconciled, the expense moves to **paid** state [addons/hr_expense/models/account_payment.py:24-32]().

Sources: [addons/hr_expense/models/account_move.py:12-36,30-35,78-92](), [addons/hr_expense/models/account_move_line.py:12-18](), [addons/hr_expense/models/account_payment.py:10-32](), [addons/hr_expense/tests/test_expenses.py:113-117]()

---

## Expense Splitting

Expense splitting allows dividing a single expense into multiple parts for detailed analytic accounting, different products, or assignment to different employees.

### Implementation Details

- The transient model `hr.expense.split` serves as a wizard interface to define split parts.
- When a split is triggered, `default_get` copies attributes such as company, currency, and employee from the original expense [addons/hr_expense/wizard/hr_expense_split.py:17-32]().
- The wizard creates new `hr.expense` records from its lines using the `_get_values()` method:
  - Calculates amounts in company currency considering the original expense’s currency rate.
  - Ensures taxes and analytic distributions are recalculated and correctly set on each split expense [addons/hr_expense/wizard/hr_expense_split.py:70-78,103-117]().
- Original expense is linked to split expenses via `split_expense_origin_id` and split counts tracked [addons/hr_expense/models/hr_expense.py:153-158]().

### Diagram: Expense Splitting Flow

```mermaid
sequenceDiagram
    participant USER as "User / UI"
    participant SPLIT_WIZ as "hr.expense.split (Wizard)"
    participant EXP as "hr.expense (Original)"
    participant NEW_EXP as "hr.expense (Split Lines)"
    
    USER->>SPLIT_WIZ: Open split wizard (default_get)
    SPLIT_WIZ->>EXP: Read original expense data
    SPLIT_WIZ-->>USER: Display split form
    
    USER->>SPLIT_WIZ: Define split lines 
    SPLIT_WIZ->>NEW_EXP: Create new `hr.expense` records for each split line
    NEW_EXP->>EXP: Link with `split_expense_origin_id`
```

Sources: [addons/hr_expense/models/hr_expense.py:153-158](), [addons/hr_expense/wizard/hr_expense_split.py:17-32,70-78,103-117]()

---

## Data Flow: Email Import of Expenses

Expenses can be created automatically from incoming emails sent to expense alias addresses. The system parses the email subject and extracts product codes, amount, and currency when present.

### Parsing Logic

- The method `_parse_expense_subject()` uses regex on subject strings like `"ProductCode 120 USD"` to determine product and amounts [addons/hr_expense/models/hr_expense.py:94-102]().
- It supports different formats and multi-currency if enabled.
- Parsed data is matched against existing products by their `default_code`.
- Default company currency is used if currency info is missing.

### Diagram: Email Expense Creation Flow

```mermaid
sequenceDiagram
    participant MAIL as "Mail Gateway (message_new)"
    participant EXP as "hr.expense"
    participant PROD as "product.product"
    
    MAIL->>EXP: message_new(msg_dict)
    EXP->>EXP: _parse_expense_subject(subject)
    EXP->>PROD: search product by default_code
    EXP->>EXP: create(hr.expense) with parsed values
```

### Subject Parsing Examples

| Subject Example         | Parsed Result                              |
|------------------------|--------------------------------------------|
| `"product_a 100"`       | product=`product_a`, amount=100, currency=company currency |
| `"product_a $120"`      | product=`product_a`, amount=120, currency=USD             |

Sources: [addons/hr_expense/models/hr_expense.py:94-102](), [addons/hr_expense/tests/test_expenses_mail_import.py:110-149]()

---

## Technical Constraints and Validation

- **Company Consistency**: The `_check_company_auto` flag ensures expense records maintain correct company relations in multi-company environments [addons/hr_expense/models/hr_expense.py:47]().

- **Move Per Expense for Company Paid**: Expenses paid by the company are restricted to one accounting move per expense. This avoids blending different expense lines into a single journal entry for audit clarity [addons/hr_expense/models/account_move.py:30-35]().

- **Attachment Handling**:
  - Attachments linked to expenses cannot be deleted once the expense is submitted or approved, unless the user is superuser or has write access to the draft expense [addons/hr_expense/models/ir_attachment.py:10-27]().

- **Payment Locking**: Once payments are linked to expense accounting moves, key payment fields are read-only to prevent inconsistency [addons/hr_expense/models/account_payment.py:24-32]().

- **Role-Based Permissions**: State transitions are safeguarded with access rules that depend on managerial relations to employees and departments [addons/hr_expense/models/hr_expense.py:26-44]().

Sources: [addons/hr_expense/models/hr_expense.py:47-95](), [addons/hr_expense/models/account_move.py:30-35](), [addons/hr_expense/models/account_payment.py:24-32](), [addons/hr_expense/models/ir_attachment.py:9-27](), [addons/hr_expense/models/hr_expense.py:26-44]()

---

# Summary Diagram: Expense System Natural Language Concepts to Code Entities

```mermaid
graph LR
    subgraph Natural_Language_Space
        Sub["Submit Expense"]
        App["Approve Expense"]
        Post["Post to Accounting"]
        Pay["Register Payment"]
        Split["Split Expense"]
    end
    
    subgraph Code_Entity_Space
        HrExpense["hr.expense (models/hr_expense.py:26-2300)"]
        PostWizard["hr.expense.post.wizard (wizard/hr_expense_post.py)"]
        PaymentReg["account.payment.register (models/account_payment_register.py)"]
        SplitWizard["hr.expense.split (wizard/hr_expense_split.py)"]
        AccountMove["account.move (models/account_move.py)"]
        AccountPayment["account.payment (models/account_payment.py)"]
    end
    
    Sub -->|`action_submit()`| HrExpense
    App -->|`action_approve()`| HrExpense
    Post -->|`action_post()`| PostWizard
    Post -->|creates| AccountMove
    Pay -->|`_create_payments()`| PaymentReg
    Pay -->|linked to| AccountPayment
    Split -->|wizard UI| SplitWizard
    SplitWizard -->|creates| HrExpense
```

Sources: [addons/hr_expense/models/hr_expense.py:26-44,825-832](), [addons/hr_expense/wizard/hr_expense_post.py](), [addons/hr_expense/models/account_move.py](), [addons/hr_expense/models/account_payment.py](), [addons/hr_expense/wizard/hr_expense_split.py]()

---

# Summary

The HR Expense module in Odoo offers a tightly integrated system enabling employees to log expenses, submit them for manager approval, and seamlessly flow into accounting via generated journal entries and payment registrations. Its architecture enforces role-based access controls, multi-currency support, expense splitting, and tight attachment handling to safeguard data integrity and auditability. The key `hr.expense` model orchestrates the state-driven lifecycle and links with accounting and payment models to close the expense-to-payment cycle efficiently.

---

# References

- [addons/hr_expense/models/hr_expense.py:26-160,204-215,800-832]()
- [addons/hr_expense/models/account_move.py:12-36,78-92,30-35]()
- [addons/hr_expense/models/account_move_line.py:12-18]()
- [addons/hr_expense/models/account_payment.py:10-32]()
- [addons/hr_expense/models/ir_attachment.py:9-27]()
- [addons/hr_expense/wizard/hr_expense_split.py:17-32,70-78,103-117]()
- [addons/hr_expense/tests/test_expenses.py:90-130]()
- [addons/hr_expense/tests/test_expenses_mail_import.py:110-149]()

---


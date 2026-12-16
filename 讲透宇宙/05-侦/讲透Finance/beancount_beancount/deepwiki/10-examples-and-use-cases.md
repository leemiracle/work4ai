<!-- source: DeepWiki mcp.deepwiki.com · repo beancount/beancount · page 10 Examples and Use Cases · fetched 2026-11-12 -->

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.nginx.conf](.nginx.conf)
- [examples/README](examples/README)
- [examples/example.beancount](examples/example.beancount)
- [examples/simple/basic.beancount](examples/simple/basic.beancount)
- [examples/simple/starter.beancount](examples/simple/starter.beancount)
- [examples/vesting/vesting.beancount](examples/vesting/vesting.beancount)

</details>



## Purpose and Scope

This page provides a comprehensive overview of the example Beancount ledger files included in the repository, demonstrating common accounting patterns and real-world use cases. These examples serve as templates for new users and reference implementations for specific accounting scenarios.

For introductory tutorials on Beancount syntax and basic concepts, see [Getting Started](#1.2). For detailed documentation on directive types and their structure, see [Directives and Transactions](#2.4).

---

## Example Files Overview

The Beancount repository includes several example files organized in the `examples/` directory. Each file demonstrates different aspects of double-entry bookkeeping and accounting scenarios.

```mermaid
graph TD
    ExamplesDir["examples/"]
    
    ExamplesDir --> README["README<br/>Documentation"]
    ExamplesDir --> Example["example.beancount<br/>Auto-generated full example"]
    ExamplesDir --> SimpleDir["simple/<br/>Simple examples"]
    ExamplesDir --> TutorialDir["tutorial/<br/>Tutorial outputs"]
    ExamplesDir --> VestingDir["vesting/<br/>RSU tracking"]
    
    SimpleDir --> Starter["starter.beancount<br/>Template for new users"]
    SimpleDir --> Basic["basic.beancount<br/>Basic patterns"]
    
    VestingDir --> VestingFile["vesting.beancount<br/>RSU vesting example"]
```

**Sources:** [examples/README:1-19]()

| File | Purpose | Complexity | Use Case |
|------|---------|------------|----------|
| `simple/starter.beancount` | Initial template for new users | Minimal | Starting your own ledger |
| `simple/basic.beancount` | Common transaction patterns | Basic | Learning by example |
| `example.beancount` | Comprehensive auto-generated example | Full | Reference implementation |
| `vesting/vesting.beancount` | RSU vesting tracking | Specialized | Stock compensation |

**Sources:** [examples/README:1-19](), [examples/simple/starter.beancount:1-372](), [examples/simple/basic.beancount:1-644](), [examples/example.beancount:1-30](), [examples/vesting/vesting.beancount:1-124]()

---

## Starter Template Structure

The `starter.beancount` file provides a well-organized template for beginning your own ledger. It demonstrates the recommended file organization and initial setup patterns.

### File Organization Pattern

```mermaid
graph TB
    Root["starter.beancount"]
    
    Root --> Options["Options Section<br/>title, operating_currency"]
    Root --> General["General Accounts<br/>Equity:Opening-Balances"]
    Root --> Events["Events Section<br/>address, employer, location"]
    Root --> USA["USA Accounts"]
    Root --> Expenses["Expenses Categories"]
    Root --> Daybook["Cash Daybook"]
    
    USA --> BofA["BofA Bank"]
    USA --> Amex["American Express"]
    USA --> Fidelity["Fidelity Investments"]
    USA --> ETrade["E*Trade"]
    USA --> RealEstate["Brick Lane Home"]
    
    BofA --> Checking["Checking<br/>pad + balance"]
    BofA --> Savings["Savings<br/>pad + balance"]
    BofA --> Mortgage["Mortgage<br/>pad + balance"]
```

**Sources:** [examples/simple/starter.beancount:52-372]()

### Initial Account Setup Pattern

The starter template demonstrates the three-step pattern for initializing existing accounts:

1. **Open** the account with a constraint (optional)
2. **Pad** from `Equity:Opening-Balances` at the opening date
3. **Balance** assertion at a known statement date

```
2004-08-01 open Assets:US:BofABank:Checking     USD
2004-08-01 pad  Assets:US:BofABank:Checking  Equity:Opening-Balances
2013-12-22 balance  Assets:US:BofABank:Checking   973.03 USD
```

This pattern is repeated for each account type in [examples/simple/starter.beancount:107-148]().

**Sources:** [examples/simple/starter.beancount:94-148]()

---

## Basic Accounting Patterns

The `basic.beancount` file demonstrates fundamental transaction patterns used in day-to-day accounting.

### Banking Transaction Patterns

```mermaid
graph LR
    subgraph "Checking Account Transactions"
        SalaryDeposit["Salary Deposit<br/>Assets:Checking +<br/>Income:Salary -"]
        ATMWithdraw["ATM Withdrawal<br/>Assets:Checking -<br/>Assets:Cash +<br/>Expenses:Fees +"]
        BankFee["Bank Fees<br/>Assets:Checking -<br/>Expenses:Financial:Fees +"]
        Transfer["Internal Transfer<br/>Assets:Checking -<br/>Assets:Savings +"]
    end
    
    subgraph "Credit Card Transactions"
        Purchase["Purchase<br/>Liabilities:CreditCard -<br/>Expenses:* +"]
        Payment["Payment<br/>Assets:Checking -<br/>Liabilities:CreditCard +"]
    end
```

**Sources:** [examples/simple/basic.beancount:172-187](), [examples/simple/basic.beancount:191-208](), [examples/simple/basic.beancount:341-344]()

### Investment Transaction Patterns

The basic example demonstrates several investment accounting patterns:

| Pattern | Example | Key Features |
|---------|---------|--------------|
| Stock Purchase | Buy AAPL with cost basis | Uses `{cost}` notation, includes commissions |
| Stock Sale | Sell AAPL with gain/loss | Uses `{cost} @ price` notation |
| Dividend | Cash dividend from position | Simple income booking |
| Transfer to Brokerage | Move cash for investment | Internal transfer pattern |

**Example stock purchase:**
```
2008-01-08 * "Buy some Apple Computer"
  Assets:UTrade:Account:AAPL                     30 AAPL {185.40 USD}
  Assets:UTrade:Account
  Expenses:Financial:Commissions                        9.95 USD
```

**Sources:** [examples/simple/basic.beancount:403-407](), [examples/simple/basic.beancount:414-418]()

### Cash Management Pattern

A practical pattern for managing cash where individual transactions aren't tracked:

```mermaid
graph LR
    ATM["ATM Withdrawal<br/>Known amount"] --> Wallet["Assets:Cash"]
    Wallet --> Distribute["Periodic Distribution<br/>~80% Restaurant<br/>~20% Other"]
    Distribute --> Expenses["Expense Categories"]
    Wallet --> Balance["Balance Assertion<br/>Count wallet"]
```

This pattern is demonstrated in [examples/simple/basic.beancount:525-554]() where cash is periodically distributed to estimated expense categories.

**Sources:** [examples/simple/basic.beancount:506-554]()

---

## Auto-Generated Full Example

The `example.beancount` file is generated using the `bean-doctor example` command and provides a comprehensive demonstration of a realistic personal finance ledger spanning multiple years.

### File Structure and Scale

```mermaid
graph TB
    Example["example.beancount<br/>2013-2015, 3456 lines"]
    
    Example --> Options["Options<br/>title, operating_currency"]
    Example --> Commodities["Commodities<br/>USD, VMMXX, VACHR,<br/>VBMPX, ITOT, VHT,<br/>GLD, VEA, RGAGX"]
    Example --> Equity["Equity Accounts<br/>Opening-Balances,<br/>AccountsPayable"]
    Example --> Banking["Banking Section<br/>BofA Checking"]
    Example --> CreditCards["Credit Cards<br/>Chase Slate"]
    Example --> Employment["Employment Income<br/>Hooli salary + benefits"]
    Example --> Investments["Investment Accounts<br/>Vanguard, ETrade"]
    
    Banking --> MonthlyExpenses["Monthly Expenses<br/>Rent, utilities, fees"]
    Banking --> Transfers["Savings Transfers<br/>To investment accounts"]
    
    CreditCards --> Restaurants["Restaurant expenses"]
    CreditCards --> Groceries["Grocery expenses"]
    
    Employment --> Salary["Salary deposits"]
    Employment --> Vacation["Vacation accrual"]
    Employment --> RetirementMatch["401k matching"]
```

**Sources:** [examples/example.beancount:1-70]()

### Account Hierarchy Demonstrated

The example file demonstrates a well-structured account hierarchy:

**Assets:**
- `Assets:US:BofA:Checking` - Primary checking account
- `Assets:US:ETrade:Cash` - Brokerage cash account
- `Assets:US:Vanguard401k:*` - Retirement accounts by fund

**Liabilities:**
- `Liabilities:US:Chase:Slate` - Credit card
- `Liabilities:AccountsPayable` - General payables

**Income:**
- `Income:US:Hooli:Salary` - Employment income
- `Income:US:Hooli:GroupTermLife` - Benefits
- `Income:US:Hooli:Vacation` - PTO accrual

**Expenses:**
- `Expenses:Home:Rent` - Housing
- `Expenses:Home:Electricity` - Utilities
- `Expenses:Food:Restaurant` - Dining
- `Expenses:Financial:Fees` - Bank fees

**Sources:** [examples/example.beancount:71-913]()

### Monthly Recurring Transaction Pattern

The example demonstrates consistent monthly patterns:

```
2013-01-04 * "BANK FEES" "Monthly bank fee"
  Assets:US:BofA:Checking                           -4.00 USD
  Expenses:Financial:Fees                            4.00 USD

2013-01-06 * "RiverBank Properties" "Paying the rent"
  Assets:US:BofA:Checking                        -2400.00 USD
  Expenses:Home:Rent                              2400.00 USD
```

This pattern repeats monthly throughout [examples/example.beancount:84-911]().

**Sources:** [examples/example.beancount:84-194]()

---

## RSU Vesting Use Case

The `vesting.beancount` file demonstrates how to track Restricted Stock Unit (RSU) compensation, a common form of equity compensation in technology companies. This is the most specialized example file.

### RSU Tracking System Architecture

```mermaid
graph TB
    subgraph "Award Tracking"
        AwardCommodity["HOOL.UNVEST Commodity<br/>Represents unvested shares"]
        AwardGrant["Income:US:Hooli:Awards<br/>Initial RSU grant"]
        UnvestedAccount["Assets:US:Hooli:Unvested:*<br/>Per-award tracking accounts"]
    end
    
    subgraph "Vesting Event"
        VestingTrigger["Vesting Date Reached"]
        TaxWithholding["Tax Withholding<br/>Federal, State, SocSec,<br/>Medicare, City, SDI"]
        VestingIncome["Income:US:Hooli:RSU<br/>Taxable income"]
        RefundAccount["Assets:US:Hooli:RSURefund<br/>Rounding accumulation"]
    end
    
    subgraph "Share Conversion"
        ConversionTx["Conversion Transaction"]
        BrokerageAccount["Assets:US:Schwab:HOOL<br/>Actual shares"]
        VestedExpense["Expenses:Hooli:Vested<br/>Track vesting events"]
    end
    
    AwardGrant --> UnvestedAccount
    UnvestedAccount --> VestingTrigger
    VestingTrigger --> TaxWithholding
    VestingTrigger --> VestingIncome
    TaxWithholding --> RefundAccount
    VestingTrigger --> ConversionTx
    ConversionTx --> BrokerageAccount
    ConversionTx --> VestedExpense
    RefundAccount --> BrokerageAccount
```

**Sources:** [examples/vesting/vesting.beancount:1-124]()

### RSU Grant Pattern

When RSUs are granted, they're recorded as unvested shares:

```
2014-04-02 * "Award S0012345"
  Income:US:Hooli:Awards                -1680 HOOL.UNVEST
  Assets:US:Hooli:Unvested:S0012345      1680 HOOL.UNVEST

2014-04-02 open Assets:US:Hooli:Unvested:S0012345
```

Key aspects:
- Uses custom commodity `HOOL.UNVEST` (defined at [examples/vesting/vesting.beancount:7-8]())
- Separate sub-account per award (e.g., `S0012345`)
- Income is negative (credit account)
- Each award gets its own tracking account

**Sources:** [examples/vesting/vesting.beancount:15-27]()

### Vesting Event Pattern

When shares vest, two transactions occur:

**1. Tax withholding transaction:**
```
2015-05-27 * "Vesting Event - S0012345 - HOOL" #award-S0012345 ^392f97dd62d0
  doc: "2015-02-13.hooli.38745783.pdf"
  Income:US:Hooli:RSU                    -4597.95 USD
  Assets:US:Hooli:RSURefund               2458.97 USD
  Expenses:Taxes:TY2015:US:Medicare         66.68 USD
  Expenses:Taxes:TY2015:US:Federal        1149.48 USD
  Expenses:Taxes:TY2015:US:CityNYC         195.42 USD
  Expenses:Taxes:TY2015:US:SDI               0.00 USD
  Expenses:Taxes:TY2015:US:StateNY         442.32 USD
  Expenses:Taxes:TY2015:US:SocSec          285.08 USD
```

**2. Share conversion transaction:**
```
2015-05-25 * "Conversion into shares" ^392f97dd62d0
  Assets:US:Schwab:HOOL                        18 HOOL {131.3700 USD}
  Assets:US:Hooli:RSURefund
  Assets:US:Hooli:Unvested:S0012345           -35 HOOL.UNVEST
  Expenses:Hooli:Vested                        35 HOOL.UNVEST
```

Key aspects:
- Links transactions with `^392f97dd62d0` link
- Tags with `#award-S0012345` for filtering
- Tracks all tax components separately
- Uses refund account for shares sold to cover taxes
- Converts unvested commodity to actual shares

**Sources:** [examples/vesting/vesting.beancount:55-88]()

### RSU Refund Settlement Pattern

The `Assets:US:Hooli:RSURefund` account accumulates fractional share values when shares are sold to cover taxes. This gets settled when the employer issues the payment:

```
2015-06-13 * "HOOLI INC       PAYROLL" ^392f97dd62d0
  doc: "2015-02-13.hooli.38745783.pdf"
  Assets:US:Hooli:RSURefund                -94.31 USD
  Assets:US:Hooli:RSURefund                 -2.88 USD
  Assets:US:BofA:Checking                   97.19 USD

2015-06-14 balance Assets:US:Hooli:RSURefund  0 USD
```

The balance assertion ensures all proceeds are accounted for.

**Sources:** [examples/vesting/vesting.beancount:90-96]()

### Unvested Share Valuation

To track the value of unvested shares on your balance sheet, use price directives:

```
2015-06-02 price HOOL.UNVEST               132.4300 USD.UNVEST
```

Note the special price commodity `USD.UNVEST` to distinguish unvested share valuation from actual share prices.

**Sources:** [examples/vesting/vesting.beancount:109]()

---

## Common Accounting Patterns

### Pad and Balance Pattern

The most fundamental pattern for initializing accounts:

```mermaid
graph LR
    OpenDate["Account Opening Date<br/>Known or estimated"] --> PadDirective["pad Directive<br/>From Equity:Opening-Balances"]
    PadDirective --> BalanceAssertion["balance Directive<br/>At statement date"]
    BalanceAssertion --> OngoingTx["Ongoing Transactions"]
```

**Usage in code:**
```
2004-08-01 open   Assets:US:BofABank:Savings  USD
2004-08-01 pad    Assets:US:BofABank:Savings  Equity:Opening-Balances
2013-12-22 balance  Assets:US:BofABank:Savings  2402.81 USD
```

This pattern appears throughout all example files and is the recommended way to start tracking existing accounts without entering full historical transactions.

**Sources:** [examples/simple/starter.beancount:109-148](), [examples/simple/basic.beancount:150-155]()

### Event Tracking Pattern

Events track metadata changes over time:

```
2008-07-01 event "address" "12345 Brick Lane, New York City, NY 10011, USD"
2011-02-15 event "employer" "Boogle Tech Inc."
2013-12-22 event "location" "New York City, USA"
```

Common event types:
- `address` - Current residence
- `employer` - Current employer
- `location` - Current location (useful for expense categorization)

**Sources:** [examples/simple/starter.beancount:71-87]()

### Tag-Based Filtering Pattern

Use `pushtag`/`poptag` to mark transaction groups:

```
pushtag #ski-trip

2008-01-27 * "SUNONO" "fill'er up"
  Expenses:Car:Gas            40 USD
  Assets:Cash

2008-01-27 * "SKII" "Lift tickets"
  Expenses:Sports        120 USD
  Assets:Cash

poptag #ski-trip
```

All transactions between `pushtag` and `poptag` inherit the tag, allowing you to query expenses for specific trips or projects.

**Sources:** [examples/simple/basic.beancount:587-609]()

### Accounts Receivable Pattern

Track money owed to you:

```
2008-03-26 * "Bought an iPhone to Gilbert (had to use ATM)"
  Assets:AccountsReceivable                      431.92 USD
  Expenses:Financial:Fees                          3.00 USD
  Assets:Cash                           -434.92 USD

2008-04-02 * "Gilbert paid back for iPhone"
  Assets:Cash                            440.00 CAD
  Assets:AccountsReceivable                     -431.92 USD
  Assets:Cash
```

The A/R account tracks outstanding amounts. Note the currency exchange in the payback.

**Sources:** [examples/simple/basic.beancount:245-256]()

### Investment Account with Cost Basis

Pattern for tracking investment positions with tax implications:

```
; Open specific accounts per commodity
2011-03-15 open   Assets:US:ETrade:Investment:HOOL  HOOL
2011-03-15 open   Assets:US:ETrade:Investment:Cash  USD

; Purchase with cost basis
2013-02-03 * "Bought some stock"
  Assets:US:ETrade:Investment:HOOL         8 HOOL {701.20 USD}
  Expenses:Financial:Commissions         7.95 USD
  Assets:US:ETrade:Investment:Cash

; Balance assertions
2013-12-22 balance  Assets:US:ETrade:Investment:HOOL  12 HOOL
2013-12-22 price  HOOL   1101.02 USD
```

The `{cost}` notation preserves the book value for capital gains calculations. Separate accounts per commodity improve clarity.

**Sources:** [examples/simple/starter.beancount:196-243]()

### Mortgage Payment Pattern

Splitting payments between principal and interest:

```
2008-01-12 * "MORTGAGE PAYMENT"
  Assets:BestBank:Savings                                             -464.46 USD
  Liabilities:BestBank:Mortgage:Loan                                           171.01 USD
  Expenses:Home:Monthly:Loan-Interest
```

The payment reduces both the asset (savings) and liability (mortgage). The difference is booked to interest expense through interpolation.

**Sources:** [examples/simple/basic.beancount:303-332]()

---

## Example File Generation

The comprehensive `example.beancount` file is generated using the `bean-doctor` command:

```bash
bean-doctor example
```

This command generates a realistic multi-year ledger with:
- Multiple account types (checking, savings, credit cards, investments)
- Regular recurring transactions (salary, rent, utilities)
- Various expense categories
- Investment transactions with multiple commodities
- Balance assertions throughout

The generation logic can be found in the `beancount.scripts.doctor` module.

**Sources:** [examples/README:7-8]()

---

## Using Examples as Templates

### For New Users

1. **Start with `starter.beancount`**: Copy and modify for your account structure
2. **Reference `basic.beancount`**: See transaction patterns for common scenarios  
3. **Study `example.beancount`**: Understand a complete multi-year ledger

### For Specific Use Cases

| Use Case | Reference File | Key Sections |
|----------|---------------|--------------|
| Initial setup | `starter.beancount` | Lines 52-148 |
| Banking transactions | `basic.beancount` | Lines 141-299 |
| Investment tracking | `basic.beancount` | Lines 371-441 |
| Credit card management | `basic.beancount` | Lines 335-368 |
| RSU compensation | `vesting.beancount` | Entire file |
| Cash management | `basic.beancount` | Lines 506-644 |
| Multi-currency | `basic.beancount` | Lines 245-256 |

### Customization Steps

1. **Copy the template**:
   ```bash
   cp examples/simple/starter.beancount myfinances.beancount
   ```

2. **Update options**: Set your title and operating currencies at the top
3. **Modify account names**: Change institution names and account structure
4. **Set opening dates**: Use your actual account opening dates
5. **Update pad dates**: Set to just before your first known statement
6. **Add balance assertions**: Use your most recent statement balances
7. **Delete unused accounts**: Remove commented expense accounts you don't need

**Sources:** [examples/simple/starter.beancount:1-372](), [examples/README:1-19]()

---


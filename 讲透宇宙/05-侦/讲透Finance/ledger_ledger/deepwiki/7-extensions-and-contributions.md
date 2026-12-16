<!-- source: DeepWiki mcp.deepwiki.com · repo ledger/ledger · page 7 Extensions and Contributions · fetched 2026-11-12 -->

# Extensions and Contributions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dir-locals.el](.dir-locals.el)
- [contrib/non-profit-audit-reports/README](contrib/non-profit-audit-reports/README)
- [contrib/non-profit-audit-reports/bank-reconcilation.plx](contrib/non-profit-audit-reports/bank-reconcilation.plx)
- [contrib/non-profit-audit-reports/cash-receipts-and-disbursments-journals.plx](contrib/non-profit-audit-reports/cash-receipts-and-disbursments-journals.plx)
- [contrib/non-profit-audit-reports/csv2ods.py](contrib/non-profit-audit-reports/csv2ods.py)
- [contrib/non-profit-audit-reports/demo.sh](contrib/non-profit-audit-reports/demo.sh)
- [contrib/non-profit-audit-reports/fund-report.plx](contrib/non-profit-audit-reports/fund-report.plx)
- [contrib/non-profit-audit-reports/general-ledger-report.plx](contrib/non-profit-audit-reports/general-ledger-report.plx)
- [contrib/non-profit-audit-reports/ooolib2/__init__.py](contrib/non-profit-audit-reports/ooolib2/__init__.py)
- [contrib/non-profit-audit-reports/readcsv.py](contrib/non-profit-audit-reports/readcsv.py)
- [contrib/non-profit-audit-reports/summary-reports.plx](contrib/non-profit-audit-reports/summary-reports.plx)
- [contrib/raw/GenerateLatexExpeneseReport.pl](contrib/raw/GenerateLatexExpeneseReport.pl)
- [test/regress/1654.test](test/regress/1654.test)
- [test/regress/25A099C9.dat](test/regress/25A099C9.dat)
- [test/regress/640D3205.test](test/regress/640D3205.test)
- [test/regress/786A3DD0.test](test/regress/786A3DD0.test)
- [test/regress/89233B6D-a.dat](test/regress/89233B6D-a.dat)
- [test/regress/89233B6D-b.dat](test/regress/89233B6D-b.dat)
- [test/regress/89233B6D.test](test/regress/89233B6D.test)
- [test/regress/FDFBA165.test](test/regress/FDFBA165.test)
- [tools/update_copyright_year.sh](tools/update_copyright_year.sh)

</details>



This page documents the community-contributed extensions and tools that work with Ledger CLI. These include specialized reporting scripts, editor integrations, and various utilities that enhance Ledger's functionality. For information about the core Python integration, see [Python Integration](#5).

## Non-Profit Audit Reports

The `contrib/non-profit-audit-reports/` directory contains a collection of Perl and Python scripts designed to help non-profit organizations generate standardized financial reports commonly required for audits and financial oversight.

### Purpose and Overview

These scripts convert Ledger data into formatted reports suitable for accountants, auditors, and board members. They generate:

- Balance sheets
- Income statements
- Expense reports by category
- Restricted fund reports
- Cash receipts and disbursements journals
- Bank reconciliation reports
- General ledger reports with links to supporting documents

The reports are created in both CSV format and OpenDocument Spreadsheet (ODS) format.

### Architecture

The audit reporting system functions as a pipeline that extracts data from Ledger, processes it, and outputs formatted reports.

```mermaid
flowchart TD
    subgraph "Input"
        LedgerFiles["Ledger Journal Files"]
    end
    
    subgraph "Processing Scripts"
        SummaryReports["summary-reports.plx"]
        GeneralLedger["general-ledger-report.plx"]
        CashJournals["cash-receipts-and-disbursments-journals.plx"]
        FundReport["fund-report.plx"]
        BankRecon["bank-reconcilation.plx"]
    end
    
    subgraph "Format Conversion"
        CSV2ODS["csv2ods.py"]
    end
    
    subgraph "Output"
        CSV["CSV Reports"]
        ODS["ODS Spreadsheets"]
        ZIP["Portable ZIP Package"]
    end
    
    LedgerFiles --> Processing Scripts
    SummaryReports --> CSV
    GeneralLedger --> CSV
    CashJournals --> CSV
    FundReport --> CSV
    BankRecon --> CSV
    CSV --> CSV2ODS
    CSV2ODS --> ODS
    ODS --> ZIP
```

Sources: [contrib/non-profit-audit-reports/summary-reports.plx:1-466](), [contrib/non-profit-audit-reports/general-ledger-report.plx:1-224](), [contrib/non-profit-audit-reports/cash-receipts-and-disbursments-journals.plx:1-204](), [contrib/non-profit-audit-reports/fund-report.plx:1-236](), [contrib/non-profit-audit-reports/bank-reconcilation.plx:1-233](), [contrib/non-profit-audit-reports/csv2ods.py:1-242]()

### Component Details

```mermaid
classDiagram
    class summary_reports {
        Generate balance sheets
        Generate income statements
        Generate expense reports
        Calculate financial totals
    }
    
    class general_ledger_report {
        Generate chart of accounts
        Generate transaction listings
        Link to supporting documents
    }
    
    class cash_journals {
        Generate receipts journal
        Generate disbursements journal
        Group by account
    }
    
    class fund_report {
        Track restricted funds
        Report by fund category
        Calculate fund balances
    }
    
    class bank_reconciliation {
        Match bank statement totals
        Find uncleared transactions
        Generate variance reports
    }
    
    class csv2ods {
        Convert CSV to ODS
        Link to receipt images
        Generate portable package
    }
    
    summary_reports --> csv2ods: output files
    general_ledger_report --> csv2ods: output files
    cash_journals --> csv2ods: output files
    fund_report --> csv2ods: output files
    bank_reconciliation --> csv2ods: output files
```

Sources: [contrib/non-profit-audit-reports/summary-reports.plx:1-466](), [contrib/non-profit-audit-reports/general-ledger-report.plx:1-224](), [contrib/non-profit-audit-reports/cash-receipts-and-disbursments-journals.plx:1-204](), [contrib/non-profit-audit-reports/fund-report.plx:1-236](), [contrib/non-profit-audit-reports/bank-reconcilation.plx:1-233](), [contrib/non-profit-audit-reports/csv2ods.py:1-242]()

### Key Features

The scripts provide the following capabilities:

1. **Chart of Accounts Generation**
   - Automatically extracts the chart of accounts from Ledger data
   - Organizes accounts hierarchically
   - Maintains standard accounting order (Assets, Liabilities, Income, Expenses)

2. **Balance Sheet Generation**
   - Calculates starting and ending balances
   - Formats assets, liabilities and net assets
   - Performs sanity checks and cross-validation

3. **Income and Expense Reports**
   - Categorizes income by source
   - Groups expenses by functional category
   - Compares period-over-period changes

4. **Restricted Fund Tracking**
   - Tracks fund balances by project or restriction
   - Calculates changes to temporarily restricted net assets
   - Enforces balance verification and integrity checks

5. **Document Linking**
   - Associates transactions with supporting document files
   - Automatically includes scanned receipts in reports
   - Creates hyperlinks between spreadsheet entries and documentation

### Usage Instructions

The following demonstrates basic usage of these scripts:

```bash
# Generate a summary report for a fiscal year
./summary-reports.plx 2022/01/01 2023/01/01 -f ledger.dat

# Generate a general ledger report
./general-ledger-report.plx 2022/01/01 2023/01/01 -f ledger.dat

# Generate fund reports
./fund-report.plx 2022/01/01 2023/01/01 -f ledger.dat > fund-report.csv

# Convert CSV reports to ODS format
./csv2ods.py --csv general-ledger.csv

# Create a complete set of reports with the demo script
./demo.sh
```

Sources: [contrib/non-profit-audit-reports/demo.sh:1-46]()

### Dependencies

The scripts require:

- Ledger CLI (3.0 or higher)
- Perl with Math::BigFloat and Date::Manip modules
- Python (for csv2ods.py)
- ooolib2 Python library (for OpenDocument generation)
- Optional: pycrypto for file verification

These requirements are documented in the README file in the directory.

Sources: [contrib/non-profit-audit-reports/README:1-101]()

## Editor Integration

Ledger provides integration with several text editors to make working with journal files easier. The most extensive support is for Emacs.

### Emacs Integration

Ledger includes a `.dir-locals.el` file that provides Emacs configuration settings for working with the Ledger codebase. This configuration:

- Sets proper tab width and indentation for Ledger's coding style
- Configures sentence spacing
- Sets up GitHub issue linking
- Defines a custom C style for Ledger

```mermaid
graph TD
    subgraph "Emacs Configuration"
        DirLocals[".dir-locals.el"]
        LedgerMode["ledger-mode.el (External)"]
    end
    
    subgraph "Features"
        Indentation["Code Indentation"]
        Syntax["Syntax Highlighting"]
        BugRefs["Bug Reference Links"]
        Completion["Completion"]
        Navigation["Code Navigation"]
    end
    
    DirLocals --> Indentation
    DirLocals --> BugRefs
    LedgerMode --> Syntax
    LedgerMode --> Completion
    LedgerMode --> Navigation
```

Sources: [.dir-locals.el:1-36]()

The most important Emacs integration settings include:

```elisp
;; Tab and indentation settings
(tab-width . 2)
(c-basic-offset . 2)

;; GitHub issue linking
(bug-reference-url-format . "https://github.com/ledger/ledger/issues/%s")
```

Additionally, there is an external `ledger-mode` for Emacs (not included in the repository) that provides:

- Syntax highlighting for Ledger journal files
- Auto-completion of account names
- Context-aware transaction formatting
- Integration with the Ledger binary for reports
- Interactive report viewing within Emacs

### Other Editor Integrations

While not included in the main repository, community-developed integrations exist for other editors:

- Vim: Syntax highlighting and completion plugins
- Visual Studio Code: Ledger extensions providing syntax highlighting
- Sublime Text: Syntax highlighting packages

## LaTeX Expense Report Generator

The `contrib/raw/GenerateLatexExpenseReport.pl` script is a specialized tool for generating professional expense reports in PDF format using LaTeX.

### Overview

This script extracts expense data from a Ledger file, formats it into a structured LaTeX document, and then compiles it into a PDF. It's particularly useful for consultants, freelancers, or organizations that need to generate professional expense reports for clients or internal accounting.

```mermaid
graph TD
    subgraph "Input"
        LedgerData["Ledger Journal"]
        ReceiptImages["Receipt Images"]
    end
    
    subgraph "Processing"
        GenerateLatex["GenerateLatexExpenseReport.pl"]
        LatexCompiler["pdflatex"]
    end
    
    subgraph "Output"
        TexFile["Expense Report .tex"]
        PdfFile["Expense Report PDF"]
    end
    
    LedgerData --> GenerateLatex
    ReceiptImages --> GenerateLatex
    GenerateLatex --> TexFile
    TexFile --> LatexCompiler
    LatexCompiler --> PdfFile
```

Sources: [contrib/raw/GenerateLatexExpeneseReport.pl:1-429]()

### Key Features

1. **Itemized Expense Listings**
   - Chronological listing of all expenses
   - Categorization by expense type
   - Support for notes and explanations

2. **Category Summarization**
   - Totals by expense category
   - Automatic calculation of subtotals

3. **Meals Tracking**
   - Special handling for meal expenses
   - Daily and running totals for meals

4. **Receipt Inclusion**
   - Automatic embedding of scanned receipts
   - Visual verification of expenses

5. **Professional PDF Output**
   - Paginated, professional-looking reports
   - Proper formatting and typography
   - Headers, footers, and reference information

### Usage

```bash
# Basic usage
./GenerateLatexExpeneseReport.pl -e EXPENSECODE

# Options
# -c           Internal report
# -m           Suppress meals
# -v           View PDF on completion
# -a           Anonymous, omit header/footer
# -I           Image directory
# -e           Expense Report Code
```

## Update Copyright Year Tool

The repository also includes a utility script for maintaining copyright notices in the codebase.

The `tools/update_copyright_year.sh` script automatically updates the year in copyright statements throughout the source code. This helps maintainers ensure that copyright notices remain current without manual editing of each file.

```bash
# Update to current year
./tools/update_copyright_year.sh

# Update to specific year
./tools/update_copyright_year.sh 2023
```

Sources: [tools/update_copyright_year.sh:1-41]()

## Contribution Guidelines

While not explicitly documented in the files reviewed, the standard practice for contributing extensions to Ledger is:

1. Fork the repository on GitHub
2. Create a feature branch for your extension
3. Add your code to the appropriate directory, typically under `contrib/`
4. Include documentation and examples
5. Submit a pull request against the main repository

For detailed contribution guidelines, see the main Ledger documentation and GitHub repository.

---


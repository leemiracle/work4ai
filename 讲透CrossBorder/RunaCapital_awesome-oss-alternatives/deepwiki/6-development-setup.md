<!-- source: DeepWiki mcp.deepwiki.com · repo RunaCapital/awesome-oss-alternatives · page 6 Development Setup · fetched 2026-11-17 -->

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [add_company.py](add_company.py)
- [count.py](count.py)

</details>



This guide covers the process of setting up a local development environment for contributing to the Awesome OSS Alternatives repository. It includes instructions for installing dependencies, configuring your Git environment, running Python scripts locally, and testing changes before submission.

For information about contribution methods and requirements, see [Contributing to the List](#4). For details about the automation system that runs in production, see [Automation & Synchronization System](#3). For specific usage of the `add_company.py` CLI tool, see [Using add_company.py CLI](#4.4).

## Prerequisites

The repository requires the following software installed on your local machine:

| Tool | Version | Purpose |
|------|---------|---------|
| **Python** | 3.9+ | Running build and helper scripts |
| **Git** | 2.x+ | Version control and repository management |
| **Text Editor** | Any | Editing YAML files and README.md |
| **Node.js** (optional) | 18.x | Building Docusaurus website locally |
| **npm** (optional) | 8.x+ | Installing website dependencies |

The Python and Git requirements are mandatory for contributing to the data layer. Node.js is only necessary if you plan to test the Docusaurus website deployment locally (see [Website & Deployment](#5)).

**Sources:** Diagram 4 in high-level architecture overview

## Repository Setup

### Cloning the Repository

Clone the repository to your local machine using HTTPS or SSH:

```bash
# HTTPS
git clone https://github.com/RunaCapital/awesome-oss-alternatives.git

# SSH
git clone git@github.com:RunaCapital/awesome-oss-alternatives.git

cd awesome-oss-alternatives
```

### Repository Structure Overview

```mermaid
graph TB
    ROOT["Repository Root"]
    
    ROOT --> README["README.md<br/>(Main data file)"]
    ROOT --> SUBMISSIONS["submissions/<br/>(YAML data files)"]
    ROOT --> SCRIPTS["Python Scripts"]
    ROOT --> WORKFLOWS[".github/workflows/<br/>(GitHub Actions)"]
    ROOT --> WEBSITE["website/<br/>(Docusaurus config)"]
    ROOT --> CONFIG["Configuration Files"]
    
    SCRIPTS --> ADD["add_company.py"]
    SCRIPTS --> BUILD["build_readme.py"]
    SCRIPTS --> SORT["sort.py"]
    SCRIPTS --> CREATE["create_yamls.py"]
    SCRIPTS --> COUNT["count.py"]
    
    CONFIG --> GITIGNORE[".gitignore"]
    CONFIG --> CONTRIB["CONTRIBUTING.md"]
    
    SUBMISSIONS --> YAML1["company1.yaml"]
    SUBMISSIONS --> YAML2["company2.yaml"]
    SUBMISSIONS --> YAML3["..."]
    
    style README fill:#f9f9f9
    style SUBMISSIONS fill:#f9f9f9
    style SCRIPTS fill:#f9f9f9
```

**Sources:** Repository file structure, [.gitignore:1-144]()

## Python Environment Configuration

### Creating a Virtual Environment

It is recommended to use a Python virtual environment to isolate dependencies:

```bash
# Create virtual environment
python3 -m venv venv

# Activate on Linux/macOS
source venv/bin/activate

# Activate on Windows
venv\Scripts\activate
```

### Installing Python Dependencies

The repository uses minimal Python dependencies. The primary requirement is `pyyaml` for processing YAML files:

```bash
pip install pyyaml
```

For development purposes, you may also want to install optional tools:

```bash
# Optional: Code formatting
pip install black

# Optional: Linting
pip install pylint
```

### Verifying Installation

Test that Python scripts can execute successfully:

```bash
# Test the count script (simple validation)
python count.py

# Expected output: "Found companies in README: <number>"
```

The `count.py` script reads [README.md:1-*]() and counts entries by locating the table structure at [count.py:6-7]() and counting lines between the table header and end marker.

**Sources:** [count.py:1-16](), Diagram 4 technology stack

## Local Development Workflow

### Development Cycle Overview

```mermaid
graph LR
    CLONE["Clone Repository"]
    BRANCH["Create Feature Branch"]
    MODIFY["Modify Files"]
    TEST["Test Locally"]
    COMMIT["Commit Changes"]
    PUSH["Push to Fork"]
    PR["Create Pull Request"]
    
    CLONE --> BRANCH
    BRANCH --> MODIFY
    MODIFY --> TEST
    TEST --> COMMIT
    COMMIT --> PUSH
    PUSH --> PR
    
    TEST -.->|Issues Found| MODIFY
    
    subgraph "Local Environment"
        BRANCH
        MODIFY
        TEST
        COMMIT
    end
    
    subgraph "Remote"
        PUSH
        PR
    end
```

**Sources:** Standard Git workflow, [CONTRIBUTING.md]() principles

### Branch Management

Create a feature branch for your changes:

```bash
# Create and switch to new branch
git checkout -b add-company-name

# Or for updates
git checkout -b update-category-data
```

Branch naming conventions:
- `add-<company-name>` for new submissions
- `update-<category>` for modifications
- `fix-<issue>` for bug fixes

### File Modification Paths

The development workflow supports three modification approaches:

```mermaid
graph TB
    DEV["Developer"]
    
    subgraph "Approach 1: YAML Method"
        YAML_CREATE["Create .yaml file<br/>in submissions/"]
        YAML_COMMIT["Commit YAML file"]
    end
    
    subgraph "Approach 2: README Method"
        README_EDIT["Edit README.md<br/>table directly"]
        README_COMMIT["Commit README.md"]
    end
    
    subgraph "Approach 3: CLI Script Method"
        SCRIPT_RUN["Run add_company.py"]
        SCRIPT_INPUT["Interactive prompts"]
        SCRIPT_WRITE["Script writes to README.md"]
        SCRIPT_COMMIT["Commit README.md"]
    end
    
    DEV --> YAML_CREATE
    DEV --> README_EDIT
    DEV --> SCRIPT_RUN
    
    YAML_CREATE --> YAML_COMMIT
    README_EDIT --> README_COMMIT
    
    SCRIPT_RUN --> SCRIPT_INPUT
    SCRIPT_INPUT --> SCRIPT_WRITE
    SCRIPT_WRITE --> SCRIPT_COMMIT
    
    YAML_COMMIT --> TEST["Local Testing"]
    README_COMMIT --> TEST
    SCRIPT_COMMIT --> TEST
```

**Sources:** [add_company.py:1-164](), contribution workflow diagrams

## Testing Local Changes

### Manual Validation

Before committing changes, verify the following:

**For YAML Submissions:**
1. File is located in `submissions/` directory
2. Filename uses underscores: `Company_Name.yaml`
3. All required fields are present
4. YAML syntax is valid
5. GitHub stars count ≥ 100

**For README Modifications:**
1. Table formatting is preserved
2. Entries are alphabetically sorted by category, then company name
3. Links are properly formatted: `[text](url)`
4. Shield.io badges use correct syntax
5. No broken markdown syntax

### Testing with Helper Scripts

#### Running add_company.py Interactively

The `add_company.py` script can be used to test entry formatting locally:

```bash
python add_company.py
```

The script prompts for seven inputs sequentially ([add_company.py:116-159]()):

| Prompt Count | Field | Example Input |
|--------------|-------|---------------|
| 0 | `company_name` | `Metabase` |
| 1 | `category` | `Business Intelligence` |
| 2 | `description` | `Open-source analytics platform` |
| 3 | `link` | `https://www.metabase.com/` |
| 4 | `gh_link` | `https://github.com/metabase/metabase` |
| 5 | `alts_names` | `PowerBI, DataStudio, Tableau` |
| 6 | `alts_links` | `https://powerbi.microsoft.com/, ...` |

The script generates the formatted table row using [add_company.py:39-49]() and inserts it at the correct alphabetical position ([add_company.py:72-86]()).

#### Script Execution Flow

```mermaid
graph TD
    START["add_company_from_command_line()"]
    INPUT1["Prompt: company_name"]
    INPUT2["Prompt: category"]
    INPUT3["Prompt: description"]
    INPUT4["Prompt: link"]
    INPUT5["Prompt: gh_link"]
    INPUT6["Prompt: alts_names (split by comma)"]
    INPUT7["Prompt: alts_links (split by comma)"]
    
    CALL["add_new_company(**args)"]
    READ["Read README.md"]
    FIND["Find table boundaries"]
    PARSE["Extract existing entries"]
    CHECK{"Entry exists?"}
    SORT["Find insertion position"]
    FORMAT["create_new_line()"]
    INSERT["Insert at correct position"]
    WRITE["Write README.md"]
    RESULT["Return 'ok, added!'"]
    
    START --> INPUT1
    INPUT1 --> INPUT2
    INPUT2 --> INPUT3
    INPUT3 --> INPUT4
    INPUT4 --> INPUT5
    INPUT5 --> INPUT6
    INPUT6 --> INPUT7
    
    INPUT7 --> CALL
    CALL --> READ
    READ --> FIND
    FIND --> PARSE
    PARSE --> CHECK
    CHECK -->|Yes| RESULT_DUP["Return 'This entry already exists'"]
    CHECK -->|No| SORT
    SORT --> FORMAT
    FORMAT --> INSERT
    INSERT --> WRITE
    WRITE --> RESULT
```

**Sources:** [add_company.py:111-163](), [add_company.py:52-108]()

#### Helper Function Details

The script uses several helper functions to generate properly formatted markdown:

- **`get_repo_from_url(url)`** ([add_company.py:7-15]()): Extracts repository path from GitHub URL by finding `.com/` and taking the remainder
- **`create_shield_link(gh_link)`** ([add_company.py:33-36]()): Generates shields.io badge URL using pattern `https://img.shields.io/github/stars/{repo}?style=social`
- **`create_alternatives_md(names, links)`** ([add_company.py:18-30]()): Creates comma-separated markdown links in format `[name](link), [name2](link2)`
- **`create_new_line(...)`** ([add_company.py:39-49]()): Assembles complete table row with all columns

### Verifying Sort Order

After making changes, verify alphabetical ordering:

```bash
# Count entries
python count.py

# Manually inspect README.md table
# Entries should be sorted by:
# 1. Category (alphabetically)
# 2. Company name (alphabetically within category)
```

The sorting logic used by automation scripts expects entries formatted with category in the first column and company name in a markdown link ([count.py:6-9]()).

**Sources:** [count.py:1-16](), [add_company.py:65-80]()

## Git Configuration

### Setting Up Git Identity

Configure your Git identity before committing:

```bash
git config user.name "Your Name"
git config user.email "your.email@example.com"
```

### Ignored Files

The repository's `.gitignore` excludes common Python and development artifacts:

| Pattern | Purpose |
|---------|---------|
| `__pycache__/`, `*.pyc` | Python bytecode ([.gitignore:1-4]()) |
| `venv/`, `.venv`, `env/` | Virtual environments ([.gitignore:113-118]()) |
| `.idea/` | JetBrains IDE files ([.gitignore:7]()) |
| `*.xlsx` | Excel files ([.gitignore:11]()) |
| `index.html` | Local build artifacts ([.gitignore:143]()) |
| `build/`, `dist/` | Distribution packages ([.gitignore:15-31]()) |

**Sources:** [.gitignore:1-144]()

### Committing Changes

Use descriptive commit messages following this pattern:

```bash
# For new submissions
git add submissions/Company_Name.yaml
git commit -m "Add Company Name to Category category"

# For README updates
git add README.md
git commit -m "Update Company Name description in Category"

# For using the CLI script
git add README.md
git commit -m "Add Company Name via add_company.py"
```

## Working with Python Scripts

### Script Dependencies Map

```mermaid
graph TB
    README_FILE["README.md"]
    YAML_FILES["submissions/*.yaml"]
    
    ADD_PY["add_company.py"]
    BUILD_PY["build_readme.py"]
    SORT_PY["sort.py"]
    CREATE_PY["create_yamls.py"]
    COUNT_PY["count.py"]
    
    PYYAML["pyyaml library"]
    
    ADD_PY -->|writes| README_FILE
    ADD_PY -->|reads| README_FILE
    
    BUILD_PY -->|reads| YAML_FILES
    BUILD_PY -->|writes| README_FILE
    BUILD_PY -.->|requires| PYYAML
    
    SORT_PY -->|reads| README_FILE
    
    CREATE_PY -->|writes| YAML_FILES
    CREATE_PY -.->|requires| PYYAML
    
    COUNT_PY -->|reads| README_FILE
    
    subgraph "Local Development Scripts"
        ADD_PY
        COUNT_PY
    end
    
    subgraph "Automation Scripts (GitHub Actions)"
        BUILD_PY
        SORT_PY
        CREATE_PY
    end
```

**Sources:** Diagram 4 technology stack, script file references

### Running Scripts Manually

While `build_readme.py`, `sort.py`, and `create_yamls.py` are primarily designed for GitHub Actions automation (see [Automation & Synchronization System](#3)), they can be run locally for testing:

```bash
# Generate README from YAML files
python build_readme.py

# Sort and extract README data
python sort.py

# Create YAML files from README
python create_yamls.py
```

**Note:** These scripts are executed automatically by GitHub Actions workflows upon PR merge. Manual execution is typically unnecessary unless testing synchronization logic locally.

### CLI Tool Functionality

The `add_company.py` script provides the most user-friendly local development experience. Key features:

1. **Interactive Prompts**: Guided data entry for all required fields
2. **Automatic Formatting**: Generates properly formatted markdown table rows
3. **Smart Insertion**: Maintains alphabetical sort order automatically
4. **Duplicate Detection**: Prevents duplicate entries ([add_company.py:75-76]())
5. **Shield Badge Generation**: Creates GitHub star badges automatically

**Sources:** [add_company.py:1-164]()

## Pre-Commit Validation Checklist

Before pushing changes, verify:

- [ ] **Inclusion Criteria Met**: 100+ GitHub stars, appropriate category, known competitors
- [ ] **YAML Syntax Valid**: If submitting YAML, ensure proper indentation and structure
- [ ] **Markdown Valid**: No broken links, proper table formatting
- [ ] **Sort Order Correct**: Entries alphabetically ordered by category then company
- [ ] **Shield Badges Working**: GitHub links resolve correctly
- [ ] **No Merge Conflicts**: Branch is up-to-date with main
- [ ] **Descriptive Commit Message**: Clear explanation of changes

For detailed inclusion criteria, see [Inclusion Criteria](#4.1).

**Sources:** [CONTRIBUTING.md]() guidelines, diagram 3 validation criteria

## Common Development Tasks

### Adding a New Company

**Via CLI Script:**
```bash
python add_company.py
# Follow interactive prompts
git add README.md
git commit -m "Add [Company] to [Category]"
```

**Via YAML File:**
```bash
# Create file: submissions/Company_Name.yaml
# Add required fields
git add submissions/Company_Name.yaml
git commit -m "Add [Company] to [Category]"
```

### Updating an Existing Entry

```bash
# Edit README.md or corresponding YAML file
git add README.md  # or submissions/Company_Name.yaml
git commit -m "Update [Company] description"
```

### Testing Entry Count

```bash
# Verify total entries
python count.py
```

The count script identifies the table by searching for the marker `|Category|Company|Description|GitHub Stars|Alternative to|` ([count.py:6]()) and counts all lines until the end marker.

**Sources:** [count.py:1-16](), [add_company.py:59-63]()

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Import Error: `pyyaml` | Missing dependency | Run `pip install pyyaml` |
| Script Not Found | Wrong directory | Ensure you're in repository root |
| "Entry Already Exists" | Duplicate submission | Check existing entries in README.md |
| Incorrect Sort Order | Manual editing error | Use `add_company.py` or verify alphabetical order |
| Encoding Errors | Non-UTF-8 characters | Ensure files use UTF-8 encoding |

### Debugging add_company.py

The script provides minimal error handling. Common debugging steps:

1. **Verify README.md exists**: Script reads from current directory
2. **Check table markers**: Script expects exact table header format ([add_company.py:59-60]())
3. **Validate input format**: Alternative names/links should be comma-separated
4. **Review extraction logic**: Category extraction uses `find_cat()` lambda ([add_company.py:66]())

**Sources:** [add_company.py:52-108]()

## Next Steps

After setting up your development environment:

1. Review [Inclusion Criteria](#4.1) to understand submission requirements
2. Choose your preferred [contribution method](#4)
3. Test changes locally using the workflows described above
4. Create a pull request following the guidelines in [Contributing to the List](#4)

For questions about the automation system that processes your submissions after merge, see [Automation & Synchronization System](#3).

**Sources:** Overall repository structure and workflow

---


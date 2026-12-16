<!-- source: DeepWiki mcp.deepwiki.com · repo josephmisiti/awesome-machine-learning · page 6 Contributing and Maintenance · fetched 2026-11-19 -->

# Contributing and Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/pull_R_packages.py](scripts/pull_R_packages.py)
- [scripts/requirements.txt](scripts/requirements.txt)

</details>



This document describes the maintenance model for the Awesome Machine Learning repository, including contribution guidelines, quality standards, automated tooling, and the review process. The repository operates through a hybrid maintenance approach combining community contributions with limited automation.

For details about the main library catalog structure, see [Organization and Navigation](#3.1). For information about educational resource management, see [Free Machine Learning Books](#4.1) and [Online Courses and Platforms](#4.2).

## Overview of Maintenance Model

The Awesome Machine Learning repository uses a **hybrid maintenance model** where the majority of curation is performed manually through community contributions, while a small automated component handles R package discovery. The repository owner [@josephmisiti](https://twitter.com/josephmisiti) serves as the primary maintainer and gatekeeper for all submissions.

**Maintenance Flow Diagram**

```mermaid
graph TB
    subgraph "Content Discovery"
        GitHub["GitHub Repositories<br/>Manual Discovery"]
        CRAN["CRAN ML View<br/>Automated Discovery"]
        MOOC["Online Courses<br/>Manual Discovery"]
        Books["Books & Publishers<br/>Manual Discovery"]
        Community_Resources["Community Sites<br/>Manual Discovery"]
    end
    
    subgraph "Automation Layer"
        Script["pull_R_packages.py"]
        Deps["requirements.txt<br/>pyquery, urllib3, codecs"]
    end
    
    subgraph "Manual Contribution Layer"
        Contributors["Community Contributors"]
        PRs["Pull Requests"]
        Maintainer["@josephmisiti"]
    end
    
    subgraph "Quality Assurance"
        Review["Manual Review"]
        Deprecation["Deprecation Check<br/>2-3 years inactive"]
        Taxonomy["Taxonomy Assignment<br/>Language + Domain"]
    end
    
    subgraph "Repository Content"
        README["README.md"]
        Supplementary["books.md<br/>courses.md<br/>blogs.md<br/>meetups.md<br/>events.md"]
    end
    
    CRAN --> Script
    Deps -.supports.-> Script
    Script -->|"Generates formatted output"| README
    
    GitHub --> Contributors
    MOOC --> Contributors
    Books --> Contributors
    Community_Resources --> Contributors
    
    Contributors --> PRs
    PRs --> Maintainer
    Maintainer --> Review
    
    Review --> Deprecation
    Review --> Taxonomy
    
    Deprecation --> README
    Deprecation --> Supplementary
    Taxonomy --> README
    Taxonomy --> Supplementary
```

Sources: [README.md:1-22](), [scripts/pull_R_packages.py:1-31](), [scripts/requirements.txt:1-16]()

## Contribution Guidelines

### Submission Process

Contributors submit new resources to the repository via pull requests. The primary contribution workflow is manual and community-driven.

**How to Contribute:**

The contribution instructions are stated in [README.md:5]():
```markdown
_If you want to contribute to this list (please do), send me a pull request or contact me [@josephmisiti](https://twitter.com/josephmisiti)._
```

**Submission Channels:**
1. **Pull Requests** (primary method) - Direct submission via GitHub PR
2. **Direct Contact** - Twitter contact with [@josephmisiti](https://twitter.com/josephmisiti)

**Contribution Process Flow**

```mermaid
flowchart TD
    Start["Contributor Discovers<br/>New ML Resource"]
    
    Fork["Fork Repository"]
    Clone["Clone to Local"]
    Branch["Create Feature Branch"]
    
    Identify["Identify Target File<br/>README.md or supplementary"]
    
    DecideFile{Which File?}
    
    READMEEdit["Edit README.md<br/>Add to Language Section<br/>Assign ML Domain Category"]
    SupplementaryEdit["Edit Supplementary File<br/>books.md / courses.md<br/>blogs.md / meetups.md<br/>events.md"]
    
    Format["Format Entry<br/>* [Name](URL) - Description"]
    Commit["Commit Changes"]
    Push["Push to Fork"]
    PR["Create Pull Request"]
    
    Review["@josephmisiti Reviews<br/>Quality Standards<br/>Taxonomy Correctness<br/>Link Validity"]
    
    Decision{Approved?}
    
    Merge["Merge to Master"]
    Feedback["Request Changes"]
    
    Start --> Fork
    Fork --> Clone
    Clone --> Branch
    Branch --> Identify
    Identify --> DecideFile
    
    DecideFile -->|"Library/Tool"| READMEEdit
    DecideFile -->|"Education/Community"| SupplementaryEdit
    
    READMEEdit --> Format
    SupplementaryEdit --> Format
    
    Format --> Commit
    Commit --> Push
    Push --> PR
    PR --> Review
    Review --> Decision
    
    Decision -->|"Yes"| Merge
    Decision -->|"No"| Feedback
    Feedback --> Format
```

Sources: [README.md:5]()

### Contribution Targets

Contributors can add resources to multiple target files:

| Target File | Content Type | Primary Taxonomy |
|-------------|--------------|------------------|
| `README.md` | ML libraries, frameworks, tools | Programming Language → ML Domain |
| `books.md` | Free ML books | Topic (ML, DL, NLP, Statistics, Math) |
| `courses.md` | Online courses | Platform and subject matter |
| `blogs.md` | Blogs, podcasts, newsletters, practice sites | Content format |
| `meetups.md` | Local meetup groups | Geographic location (city-based) |
| `events.md` | Professional conference platforms | Event platform |

Sources: [README.md:11-22]()

### Entry Formatting Standards

All entries in the repository follow a consistent markdown format:

```
* [Resource Name](URL) - Brief description.
```

**Formatting Requirements:**
- Bullet point (`*`) prefix
- Resource name in markdown link format
- URL pointing to official source
- Dash-separated description
- Description should be concise and factual
- Sentence capitalization for description

**Example from README.md:**
```markdown
* [Darknet](https://github.com/pjreddie/darknet) - Darknet is an open source neural network framework written in C and CUDA. It is fast, easy to install, and supports CPU and GPU computation.
```

Sources: [README.md:187]()

## Quality Standards and Deprecation

### Deprecation Criteria

The repository actively maintains quality by marking inactive projects as deprecated. The deprecation criteria are explicitly stated in [README.md:6-9]():

```markdown
Also, a listed repository should be deprecated if:

* Repository's owner explicitly says that "this library is not maintained".
* Not committed for a long time (2~3 years).
```

**Deprecation Trigger Conditions:**

| Condition | Threshold | Marking |
|-----------|-----------|---------|
| Explicit maintainer statement | Library declared unmaintained | `**[Deprecated]**` |
| Commit inactivity | 2-3 years without commits | `**[Deprecated]**` |

**Deprecation Marking Format:**

Deprecated entries are marked inline with markdown bold formatting:
```markdown
* [naive-apl](https://github.com/mattcunningham/naive-apl) - Naive Bayesian Classifier implementation in APL. **[Deprecated]**
```

Sources: [README.md:6-9](), [README.md:180]()

### Quality Control Decision Tree

```mermaid
flowchart TD
    NewSubmission["New Resource Submitted"]
    
    CheckOwner{Owner Declared<br/>Unmaintained?}
    CheckActivity{Last Commit<br/>Within 2-3 Years?}
    CheckLink{URL Valid<br/>and Accessible?}
    CheckTaxonomy{Correct Language<br/>and Domain<br/>Classification?}
    CheckDescription{Description<br/>Clear and<br/>Factual?}
    
    MarkDeprecated["Mark as **[Deprecated]**"]
    RejectInactive["Reject or Mark Deprecated"]
    RejectBrokenLink["Reject - Fix URL"]
    RequestTaxonomyFix["Request Category Correction"]
    RequestDescriptionFix["Request Description Improvement"]
    
    Accept["Accept and Merge"]
    
    NewSubmission --> CheckOwner
    CheckOwner -->|"Yes"| MarkDeprecated
    CheckOwner -->|"No"| CheckActivity
    
    CheckActivity -->|"No - Inactive"| RejectInactive
    CheckActivity -->|"Yes - Active"| CheckLink
    
    CheckLink -->|"No"| RejectBrokenLink
    CheckLink -->|"Yes"| CheckTaxonomy
    
    CheckTaxonomy -->|"No"| RequestTaxonomyFix
    CheckTaxonomy -->|"Yes"| CheckDescription
    
    CheckDescription -->|"No"| RequestDescriptionFix
    CheckDescription -->|"Yes"| Accept
    
    RequestTaxonomyFix --> CheckDescription
    RequestDescriptionFix --> Accept
```

Sources: [README.md:6-9]()

### Manual Link Verification

The repository does not employ automated link checking. Link validation is performed manually during the review process by the maintainer.

**Link Verification Process:**
1. Maintainer manually clicks submitted URLs during PR review
2. Verifies links point to legitimate ML resources
3. Checks for broken links, redirects, or domain issues
4. Requests corrections if links are invalid

This manual process is inferred from the absence of any automated link-checking scripts or GitHub Actions workflows in the repository.

Sources: [README.md:1-22]()

## Automated Tooling: R Package Scraper

### Script Overview

The repository contains one automation script: `pull_R_packages.py`, which scrapes R packages from the CRAN Machine Learning Task View. This represents the only automated content discovery mechanism in the repository.

**Script Purpose (from [scripts/pull_R_packages.py:3-7]()):**
```python
"""
    This script will scrape the r-project.org machine learning selection and
    format the packages in github markdown style for this
    awesome-machine-learning repo.
"""
```

### Script Architecture

**R Package Scraper Data Flow**

```mermaid
flowchart LR
    subgraph "External Data Source"
        CRAN["http://cran.r-project.org<br/>/web/views/MachineLearning.html"]
    end
    
    subgraph "Python Script: pull_R_packages.py"
        Import["Import Dependencies<br/>pyquery, urllib, codecs"]
        Fetch["Fetch CRAN ML View<br/>PyQuery URL Open"]
        Parse["Parse HTML<br/>Extract li elements"]
        Extract["Extract Package Data<br/>- package_name<br/>- package_link<br/>- package_description"]
        Format["Format as Markdown<br/>* [name](url) - description"]
        Write["Write to Packages.txt<br/>UTF-8 encoding"]
    end
    
    subgraph "Output"
        PackagesTxt["Packages.txt<br/>Formatted R Packages"]
    end
    
    CRAN --> Fetch
    Import --> Fetch
    Fetch --> Parse
    Parse --> Extract
    Extract --> Format
    Format --> Write
    Write --> PackagesTxt
```

Sources: [scripts/pull_R_packages.py:1-31]()

### Script Dependencies

The script requires three Python packages defined in [scripts/requirements.txt:1-3]():

```
pyquery
urllib3
codecs
```

**Dependency Roles:**

| Package | Purpose | Usage in Script |
|---------|---------|-----------------|
| `pyquery` | jQuery-like HTML parsing | Parse CRAN HTML, extract `<li>` and `<a>` elements |
| `urllib3` | HTTP client library | Open URLs and fetch HTML content |
| `codecs` | Character encoding/decoding | Write UTF-8 encoded output file |

Sources: [scripts/requirements.txt:1-16]()

### Script Implementation Details

**Code Structure Breakdown:**

```mermaid
flowchart TD
    subgraph "Initialization: Lines 1-16"
        Shebang["#!/usr/bin/python"]
        Docstring["Module docstring"]
        Imports["from pyquery import PyQuery<br/>import urllib<br/>import codecs<br/>import random"]
        OpenFile["text_file = codecs.open<br/>Packages.txt, UTF-8"]
        CreatePyQuery["d = pq(url=...<br/>opener=lambda...)"]
    end
    
    subgraph "Main Loop: Lines 18-30"
        Iterate["for e in d('li').items()"]
        ExtractName["package_name = e('a').html()"]
        ExtractLink["package_link = e('a')[0].attrib['href']"]
        CheckLink["if '..' in package_link"]
        ReplaceLink["Replace .. with full URL"]
        FetchDetail["dd = pq(url=package_link...)"]
        ExtractDesc["package_description = dd('h2').html()"]
        WriteEntry["text_file.write(...)<br/>Markdown formatted"]
    end
    
    Shebang --> Docstring
    Docstring --> Imports
    Imports --> OpenFile
    OpenFile --> CreatePyQuery
    CreatePyQuery --> Iterate
    
    Iterate --> ExtractName
    ExtractName --> ExtractLink
    ExtractLink --> CheckLink
    CheckLink -->|"Yes"| ReplaceLink
    CheckLink -->|"No"| ExtractDesc
    ReplaceLink --> FetchDetail
    FetchDetail --> ExtractDesc
    ExtractDesc --> WriteEntry
    WriteEntry --> Iterate
```

Sources: [scripts/pull_R_packages.py:1-31]()

**Key Code Entities:**

1. **File Handle:** `text_file` [scripts/pull_R_packages.py:14]()
   - Opens `Packages.txt` with UTF-8 encoding for output
   
2. **Main PyQuery Object:** `d` [scripts/pull_R_packages.py:15-16]()
   - Parses CRAN ML Task View HTML
   
3. **Package Data Extraction:** [scripts/pull_R_packages.py:18-28]()
   - `package_name`: Extracted from `<a>` HTML content
   - `package_link`: Extracted from `href` attribute
   - `package_description`: Fetched from package detail page `<h2>` tag
   
4. **Output Format:** [scripts/pull_R_packages.py:27-28]()
   ```python
   text_file.write(" [%s](%s) - %s \n" % (package_name, package_link,
                                          package_description))
   ```

### Script Limitations

The automation script has several notable limitations:

**Scope Limitations:**
- **Single Language Coverage:** Only handles R packages from CRAN
- **No Coverage for Python, Java, JavaScript, etc.:** The remaining 29+ languages are maintained manually
- **Limited Impact:** Script importance score is 4.28 compared to README.md's 1043.59, indicating minimal automation coverage

**Technical Limitations:**
- **No Integration:** Output file `Packages.txt` is separate from `README.md`; manual integration required
- **No Scheduling:** No automated execution mechanism (no cron job, GitHub Actions, or CI/CD)
- **Brittle Parsing:** Depends on specific HTML structure of CRAN website; breaks if CRAN changes layout
- **No Error Handling:** Script lacks try-catch blocks for network failures or parsing errors

**Manual Post-Processing Required:**
1. Execute script manually: `python scripts/pull_R_packages.py`
2. Review generated `Packages.txt` output
3. Manually copy relevant entries to [README.md](#3.3) R section
4. Apply taxonomy categorization (General ML, Data Analysis, etc.)
5. Verify links and descriptions

Sources: [scripts/pull_R_packages.py:1-31](), [scripts/requirements.txt:1-16]()

## Maintainer Role and Responsibilities

### Primary Maintainer

**Maintainer:** [@josephmisiti](https://twitter.com/josephmisiti)

The repository owner serves as the sole maintainer and gatekeeper for all contributions. The centralized maintenance model means all quality control decisions flow through one person.

**Maintainer Responsibilities:**

| Responsibility | Implementation |
|----------------|----------------|
| Pull Request Review | Manual review of all community submissions |
| Quality Assurance | Apply deprecation criteria and quality standards |
| Taxonomy Assignment | Ensure correct language and ML domain categorization |
| Link Verification | Manually verify submitted URLs |
| Merge Decisions | Final approval or rejection of contributions |
| Conflict Resolution | Handle disputed categorizations or rejections |

Sources: [README.md:5]()

### Review Process

**Pull Request Review Workflow**

```mermaid
stateDiagram-v2
    [*] --> PR_Submitted: Contributor opens PR
    
    PR_Submitted --> Initial_Review: @josephmisiti reviews
    
    Initial_Review --> Check_Quality: Evaluate submission
    
    Check_Quality --> Check_Deprecation: Quality acceptable
    Check_Quality --> Request_Changes: Quality issues found
    
    Check_Deprecation --> Check_Taxonomy: Not deprecated
    Check_Deprecation --> Reject: Deprecated project
    
    Check_Taxonomy --> Check_Formatting: Taxonomy correct
    Check_Taxonomy --> Request_Changes: Wrong category
    
    Check_Formatting --> Approve: Format correct
    Check_Formatting --> Request_Changes: Format issues
    
    Request_Changes --> PR_Updated: Contributor revises
    PR_Updated --> Initial_Review
    
    Approve --> Merged: Merge to master
    Merged --> [*]
    
    Reject --> Closed: Close PR
    Closed --> [*]
```

Sources: [README.md:5-9]()

## Taxonomy Assignment Process

### Multi-Dimensional Classification

Resources in `README.md` are classified using a two-dimensional taxonomy system:

**Taxonomy Dimensions:**
1. **Programming Language** (primary dimension)
2. **ML Domain/Subdomain** (secondary dimension)

**Example Taxonomy Path:**
```
README.md
  └── Python (Language)
       ├── Computer Vision (ML Domain)
       ├── Natural Language Processing (ML Domain)
       ├── General-Purpose Machine Learning (ML Domain)
       ├── Data Analysis / Data Visualization (ML Domain)
       ├── Neural Networks (ML Domain)
       ├── Survival Analysis (ML Domain)
       ├── Federated Learning (ML Domain)
       ├── Reinforcement Learning (ML Domain)
       └── Speech Recognition (ML Domain)
```

Sources: [README.md:125-136]()

### Common ML Domain Categories

The following ML domain categories are consistently used across language sections:

| ML Domain Category | Description | Common Languages |
|--------------------|-------------|------------------|
| General-Purpose Machine Learning | Frameworks, algorithms, toolkits | All languages |
| Computer Vision | Image processing, object detection, recognition | C, C++, Python, Go, Java |
| Natural Language Processing | Text processing, parsing, sentiment analysis | Python, Java, JavaScript, Go, C++ |
| Deep Learning | Neural networks, deep learning frameworks | Python, Java, Clojure, Rust |
| Data Analysis / Data Visualization | Statistical analysis, plotting, dataframes | Python, R, Julia, Java, Go |
| Reinforcement Learning | RL algorithms, agents, environments | Python, Go, C++ |
| Speech Recognition | Audio processing, ASR | Python, Java, C++ |
| Neural Networks | NN-specific implementations | Python, Scheme |

Sources: [README.md:25-173]()

### Taxonomy Assignment Guidelines

When reviewing contributions, the maintainer assigns taxonomy based on:

1. **Language Identification:**
   - Determine primary programming language of the library
   - Place in corresponding language section
   - Cross-language frameworks go in primary implementation language

2. **ML Domain Identification:**
   - Identify primary ML application area
   - Assign to appropriate subdomain subsection
   - Libraries spanning multiple domains go in "General-Purpose Machine Learning"

3. **Subdomain Creation:**
   - New subdomains can be created if sufficient resources exist
   - Subdomain must apply to multiple languages to justify inclusion
   - Examples of successful specialized subdomains: Federated Learning, Survival Analysis, Gesture Detection

Sources: [README.md:25-173]()

## Supplementary File Maintenance

### Books, Courses, and Community Resources

The supplementary markdown files (`books.md`, `courses.md`, `blogs.md`, `meetups.md`, `events.md`) follow a simpler maintenance process than `README.md`:

**Maintenance Characteristics:**
- No automated tooling for supplementary files
- 100% manual curation through community contributions
- Less strict taxonomy requirements
- Simpler organizational structure

**Quality Standards:**
- **Books:** Must be freely available online
- **Courses:** Should be active and accessible (free or paid)
- **Blogs:** Should be actively maintained (not deprecated)
- **Meetups:** Should have active event listings
- **Events:** Should link to legitimate conference platforms

Sources: [README.md:11-22]()

### Supplementary File Structure

| File | Organization Principle | Maintenance Notes |
|------|------------------------|-------------------|
| `books.md` | By subject topic (ML, DL, NLP, Math, Stats) | Verify free access |
| `courses.md` | By platform and subject | Check course availability |
| `blogs.md` | By content type (blogs, podcasts, newsletters, Q&A) | Verify active status |
| `meetups.md` | By geographic location (city-based) | Check group activity |
| `events.md` | By event platform | Verify platform existence |

Sources: [README.md:11-22]()

## Maintenance Best Practices

### For Contributors

**Before Submitting a PR:**

1. ✅ Verify the resource is active and maintained
2. ✅ Check commit history (should have activity within 2-3 years)
3. ✅ Confirm the URL is valid and accessible
4. ✅ Identify correct language and ML domain classification
5. ✅ Write a clear, factual description
6. ✅ Follow markdown formatting standards
7. ✅ Search for duplicates before adding

**Common Rejection Reasons:**

- Inactive repository (no commits in 2-3 years)
- Broken or invalid URLs
- Incorrect taxonomy placement
- Poor or missing descriptions
- Duplicate entries
- Non-ML-related resources
- Commercial products without sufficient technical merit

### For the Maintainer

**Review Checklist:**

- [ ] Verify repository activity (last commit date)
- [ ] Check if owner declared project unmaintained
- [ ] Test URL accessibility
- [ ] Validate taxonomy placement (language + ML domain)
- [ ] Review description quality and accuracy
- [ ] Check for duplicate entries
- [ ] Ensure proper markdown formatting
- [ ] Verify resource is genuinely ML-related

**Deprecation Maintenance:**

Periodically audit existing entries:
1. Review entries without `[Deprecated]` tag
2. Check GitHub repositories for last commit dates
3. Mark entries inactive for 2-3 years as `**[Deprecated]**`
4. Update or remove entries with broken links

Sources: [README.md:5-9]()

## Technical Infrastructure

### Repository Structure

The maintenance-related files are organized as follows:

```
awesome-machine-learning/
├── README.md                 # Main curated list (1043.59 importance)
├── books.md                  # Free ML books catalog (142.42 importance)
├── courses.md                # Online courses catalog (66.62 importance)
├── blogs.md                  # Blogs/podcasts/newsletters (48.67 importance)
├── meetups.md                # Local events (8.32 importance)
├── events.md                 # Professional events (2.33 importance)
├── ml-curriculum.md          # Learning path (3.45 importance)
├── LICENSE                   # CC BY 4.0 license (2.30 importance)
└── scripts/
    ├── pull_R_packages.py    # R package scraper (4.28 importance)
    └── requirements.txt      # Python dependencies (2.17 importance)
```

**Importance Score Interpretation:**
- Scores reflect edit frequency and centrality to repository function
- README.md dominance (1043.59) indicates it's the primary maintenance focus
- Low script importance (4.28) confirms minimal automation

Sources: [README.md:1-22](), [scripts/pull_R_packages.py:1-31](), [scripts/requirements.txt:1-16]()

### No CI/CD or Automated Testing

The repository currently has no continuous integration or automated testing infrastructure:

- **No GitHub Actions workflows**
- **No automated link checking**
- **No automated deprecation detection**
- **No automated formatting validation**
- **No scheduled script execution**

All quality control is performed manually by the maintainer during PR review.

### License

The repository content is licensed under Creative Commons Attribution 4.0 (CC BY 4.0), allowing free use, sharing, and adaptation with attribution.

Sources: [README.md:1-22]()

## Future Automation Opportunities

While not currently implemented, potential automation improvements could include:

**Potential Enhancements:**
1. **Automated Link Checking:** GitHub Action to validate URLs periodically
2. **Deprecation Detection:** Script to check GitHub repositories for commit activity
3. **Multi-Language Package Scrapers:** Extend automation beyond R to Python (PyPI), JavaScript (npm), Java (Maven Central)
4. **PR Formatting Validation:** Automated checks for markdown format compliance
5. **Duplicate Detection:** Script to identify duplicate entries across files
6. **Contribution Stats:** Automated contributor recognition and statistics

**Current State:** All of these remain manual processes performed by the maintainer.

Sources: [README.md:1-22](), [scripts/pull_R_packages.py:1-31]()

---


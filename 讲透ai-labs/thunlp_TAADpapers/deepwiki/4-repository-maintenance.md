<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/TAADpapers · page 4 Repository Maintenance · fetched 2026-11-19 -->

# Repository Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [count_paper_number.py](count_paper_number.py)

</details>



This document covers the tools, processes, and automated systems used to maintain the TAADpapers research paper collection. It focuses on the technical infrastructure that ensures the integrity, consistency, and accuracy of the curated paper listings.

For information about the research domain organization and classification framework, see [Research Domain Organization](#2) and [Classification Framework](#3). For details about the paper counting utility specifically, see [Paper Counting Utility](#4.1).

## Maintenance Architecture Overview

The TAADpapers repository employs a lightweight maintenance architecture centered around the `README.md` file as the primary data store and the `count_paper_number.py` script as the main validation tool.

### Repository Maintenance System Architecture

```mermaid
graph TB
    subgraph "Maintenance System"
        README["README.md<br/>Primary Data Store"]
        COUNTER["count_paper_number.py<br/>Validation Script"]
        MAINTAINER["Repository Maintainer"]
        BADGES["GitHub Badges<br/>Status Indicators"]
    end
    
    subgraph "External Systems"
        GITHUB["GitHub Repository"]
        ARXIV["arXiv Papers"]
        CODEREPOS["Code Repositories"]
    end
    
    MAINTAINER -->|"Updates"| README
    MAINTAINER -->|"Executes"| COUNTER
    COUNTER -->|"Reads line-by-line"| README
    COUNTER -->|"Validates structure"| README
    COUNTER -->|"Reports counts"| MAINTAINER
    README -.->|"Links to"| ARXIV
    README -.->|"References"| CODEREPOS
    README -->|"Updates badge count"| BADGES
    BADGES -->|"Displays on"| GITHUB
```

The system relies on structured markdown formatting in `README.md` where each paper entry follows a specific pattern that can be programmatically parsed and validated.

Sources: [README.md:1-235](), [count_paper_number.py:1-19]()

## Paper Counting and Validation System

The core maintenance tool is the `count_paper_number.py` script, which performs automated validation of the paper collection structure and provides statistical reporting.

### Counting Logic and File Processing

```mermaid
flowchart TD
    START["Script Execution Start"]
    OPEN["Open README.md with UTF-8 encoding"]
    INIT["Initialize counters:<br/>count=0, sec_count=0<br/>sec_title=None"]
    
    READLINE["Read next line from buf"]
    CHECKEOF{"End of file?"}
    
    CHECKHEADER{"Line starts with '#'?"}
    CHECKTITLE{"sec_title is None?"}
    SETTITLE["Set sec_title = line.strip()"]
    PRINTSEC["Print section stats:<br/>sec_title, sec_count, total count"]
    RESETSEC["Reset sec_count = 0<br/>Update sec_title"]
    
    CHECKPAPER{"Line starts with '1. **'?"}
    INCREMENT["count += 1<br/>sec_count += 1"]
    
    CONTINUE["Continue to next line"]
    END["Script End"]
    
    START --> OPEN
    OPEN --> INIT
    INIT --> READLINE
    READLINE --> CHECKEOF
    CHECKEOF -->|"No"| CHECKHEADER
    CHECKEOF -->|"Yes"| END
    
    CHECKHEADER -->|"Yes"| CHECKTITLE
    CHECKHEADER -->|"No"| CHECKPAPER
    
    CHECKTITLE -->|"Yes"| SETTITLE
    CHECKTITLE -->|"No"| PRINTSEC
    SETTITLE --> CONTINUE
    PRINTSEC --> RESETSEC
    RESETSEC --> CONTINUE
    
    CHECKPAPER -->|"Yes"| INCREMENT
    CHECKPAPER -->|"No"| CONTINUE
    INCREMENT --> CONTINUE
    CONTINUE --> READLINE
```

The script implements a simple finite state machine that tracks section boundaries and paper entries by parsing specific markdown patterns.

Sources: [count_paper_number.py:1-19]()

### Pattern Recognition System

The counting system recognizes two critical patterns in the README.md structure:

| Pattern | Purpose | Code Reference |
|---------|---------|----------------|
| `line.startswith("#")` | Section header detection | [count_paper_number.py:9]() |
| `line.startswith("1. **")` | Paper entry identification | [count_paper_number.py:17]() |

The script maintains state across section boundaries, providing both per-section and cumulative counts. When a new section header is encountered, it reports the previous section's statistics before resetting the section counter.

Sources: [count_paper_number.py:9-19]()

## Maintenance Workflow Process

The repository maintenance follows a structured workflow that ensures consistency and accuracy of the paper collection.

### Standard Maintenance Operations

```mermaid
sequenceDiagram
    participant M as "Maintainer"
    participant R as "README.md"
    participant C as "count_paper_number.py"
    participant G as "GitHub Badges"
    participant V as "External Validators"
    
    Note over M,V: "Routine Maintenance Cycle"
    
    M->>R: "Add new paper entries"
    M->>R: "Update section content"
    M->>C: "python count_paper_number.py"
    
    C->>R: "f_in = open('README.md', 'r', encoding='utf-8')"
    C->>C: "Parse line by line with buf = f_in.readlines()"
    C->>C: "Track section boundaries and counts"
    C->>M: "Print section statistics"
    
    M->>R: "Verify reported counts"
    M->>G: "Update badge count if changed"
    M->>V: "Validate external links"
    V-->>M: "Report link status"
    M->>R: "Commit validated changes"
    
    Note over M: "Total paper count: 155 (as of current badge)"
```

The workflow integrates automated counting with manual validation to maintain data integrity while allowing for efficient updates to the collection.

Sources: [README.md:4](), [count_paper_number.py:1-19]()

### Section-Based Organization Tracking

The maintenance system tracks papers across the following major sections, each identified by markdown headers:

- **Toolkits** (`## 0. Toolkits`) - Implementation frameworks and libraries
- **Survey Papers** (`## 1. Survey Papers`) - Literature reviews and field overviews  
- **Attack Papers** (`## 2. Attack Papers`) - Subdivided by perturbation levels
- **Defense Papers** (`## 3. Defense Papers`) - Countermeasure research
- **Certified Robustness** (`## 4. Certified Robustness`) - Mathematical guarantees
- **Benchmark and Evaluation** (`## 5. Benchmark and Evaluation`) - Assessment methodologies

Each section's paper count is tracked independently, allowing maintainers to monitor the balance and growth of different research areas within the collection.

Sources: [README.md:15-26](), [count_paper_number.py:9-16]()

## File Structure and Validation Requirements

The repository's maintenance system depends on strict adherence to markdown formatting conventions that enable automated processing.

### Required Formatting Patterns

The `count_paper_number.py` script expects the following structural elements:

1. **Section Headers**: Lines beginning with `#` characters mark section boundaries
2. **Paper Entries**: Lines starting with `1. **` indicate individual paper listings
3. **UTF-8 Encoding**: The README.md file must maintain UTF-8 encoding for international character support

### Validation Output Format

When executed, the counting script produces output in the following format:
```
<section_title>
sec paper number <section_count>
total paper number <cumulative_count>
```

This output allows maintainers to quickly verify section-by-section paper distributions and catch potential formatting inconsistencies that might affect the automated counting.

Sources: [count_paper_number.py:13-14](), [count_paper_number.py:1-2]()

### Badge Integration

The repository maintains a live paper count badge (`![](https://img.shields.io/badge/PaperNumber-155-brightgreen)`) that should be updated when the total count changes. The counting script provides the authoritative count for badge updates, ensuring consistency between the displayed count and actual paper entries.

Sources: [README.md:4]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo zziz/pwc · page 4 Contributing to PWC · fetched 2026-11-19 -->

# Contributing to PWC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This document outlines the process and guidelines for contributing to the Papers With Code (PWC) repository. PWC is a curated collection of machine learning papers with their associated code implementations, organized primarily by year and ranked by GitHub stars.

## Contribution Overview

The PWC repository accepts several types of contributions to maintain and expand its collection of machine learning papers with code implementations.

```mermaid
flowchart TD
    subgraph "Contribution Types"
        INSPECT["Repository Inspection"]
        SUBMIT["Paper Submission"]
        ISSUES["Address Open Issues"]
        ENGINE["PWC Engine Development"]
    end
    
    CONTRIBUTOR(["Contributor"]) --> INSPECT & SUBMIT & ISSUES & ENGINE
    
    INSPECT --> VERIFY["Verify correctness of\npaper-code connections"]
    VERIFY --> ISSUE["Open issue if incorrect"]
    VERIFY --> FIX["Fix and submit PR"]
    
    SUBMIT --> CSV_UPDATE["Update pwc.csv"]
    SUBMIT --> README_UPDATE["Update README.md"]
    SUBMIT --> EMAIL["Email submission"]
    
    ISSUES --> SELECT["Select issue to fix"]
    SELECT --> SOLVE["Implement solution"]
    SOLVE --> PR["Submit Pull Request"]
    
    ENGINE --> WAIT["Wait for source code release"]
    WAIT --> CONTRIBUTE["Contribute to PWC Engine"]
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class VERIFY,FIX,CSV_UPDATE,README_UPDATE,EMAIL,SELECT,SOLVE,PR,WAIT,CONTRIBUTE process;
```

Sources: [CONTRIBUTING.md:1-16]()

## Contribution Methods

### 1. Repository Inspection

One of the ways to contribute is by inspecting the existing repositories linked to papers to verify their correctness.

Process:
1. Review papers and their associated code repositories in the README.md file
2. Verify that the repository is correctly linked to the paper
3. Check that GitHub star counts are accurate
4. If you find an issue:
   - Open an issue in the PWC repository
   - Or fix it directly and make a pull request

Sources: [CONTRIBUTING.md:3-5]()

### 2. Paper Submission

The primary contribution to PWC is submitting new machine learning papers along with their code implementations.

```mermaid
flowchart LR
    subgraph "Paper Submission Process"
        FIND["Find paper with code"]
        VERIFY["Verify repository validity"]
        STARS["Check GitHub stars"]
        FORMAT["Format submission data"]
        UPDATE_CSV["Update pwc.csv"]
        UPDATE_README["Update README.md"]
        EMAIL["Email submission"]
    end
    
    FIND --> VERIFY --> STARS --> FORMAT
    FORMAT --> UPDATE_CSV
    FORMAT --> UPDATE_README
    FORMAT --> EMAIL
    
    classDef step fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class FIND,VERIFY,STARS,FORMAT,UPDATE_CSV,UPDATE_README,EMAIL step;
```

A paper submission must include:
- Paper title
- Link to the paper
- Conference name (e.g., NIPS, CVPR, ICCV, ICML, ECCV)
- Publication year
- Repository link (GitHub)
- Repository star count

The submission can be made through one of these methods:
- Adding the paper information to `src/pwc.csv`
- Adding it to the appropriate section in `README.md`
- Emailing the submission to the maintainer at fvzaur@gmail.com

Sources: [CONTRIBUTING.md:7-10]()

### 3. Addressing Open Issues

PWC maintains a list of open issues that contributors can help resolve.

Process:
1. Browse the open issues in the PWC repository
2. Select an issue that you can address
3. Work on implementing a solution
4. Submit a pull request with your fix

Sources: [CONTRIBUTING.md:12]()

### 4. Contributing to PWC Engine

The PWC Engine is the underlying system for curating Papers with Code.

- The source code for the PWC Engine will be released gradually
- Contributors can help improve and extend the engine's functionality
- Watch for announcements about code releases

Sources: [CONTRIBUTING.md:13-14]()

## Data Structure

When submitting papers to PWC, it's important to understand the data structure used to organize them.

```mermaid
graph TD
    subgraph "PWC Data Organization"
        CSV["src/pwc.csv\nData Source"]
        README["README.md\nDisplay"]
        
        subgraph "CSV Fields"
            TITLE["Paper Title"]
            LINK["Paper Link"]
            CONF["Conference"]
            YEAR["Publication Year"]
            REPO["Repository Link"]
            STARS["GitHub Stars"]
            UPDATE["Last Update"]
        end
        
        subgraph "README Structure"
            YEAR_SECTIONS["Year Sections\n(2018, 2017, etc.)"]
            PAPER_ENTRIES["Paper Entries\nwith links and stars"]
            TABLES["Formatted Tables"]
        end
    end
    
    CSV --> README
    TITLE & LINK & CONF & YEAR & REPO & STARS & UPDATE --> CSV
    CSV --> YEAR_SECTIONS --> TABLES
    PAPER_ENTRIES --> TABLES
```

Sources: [README.md:1-500](), [CONTRIBUTING.md:7-10]()

## CSV Data Format

The `src/pwc.csv` file is the primary data source for the PWC repository. When submitting a new paper, you need to add a row to this file with the following format:

| Field | Description | Example |
|-------|-------------|---------|
| Paper Title | The full title of the paper | "Video-to-Video Synthesis" |
| Paper Link | URL to the paper (arXiv or conference) | https://arxiv.org/abs/1808.06601 |
| Conference | Academic conference where published | NIPS |
| Year | Publication year | 2018 |
| Repository Link | GitHub repository URL | https://github.com/NVIDIA/vid2vid |
| Stars | GitHub star count | 5578 |
| Last Update | When the entry was last updated | 2023-01-01 |

Sources: [README.md:13-20]()

## README Structure

The README.md file displays the papers in a structured format, organized by year. When adding a paper to the README, follow this format:

```
| [Paper Title](Paper Link) | Conference | [code](Repository Link) | Stars |
```

Example:
```
| [Video-to-Video Synthesis](https://arxiv.org/abs/1808.06601) | NIPS | [code](https://github.com/NVIDIA/vid2vid) | 5578 |
```

Papers are organized in tables under year headings (## 2018, ## 2017, etc.) and typically sorted by GitHub stars in descending order.

Sources: [README.md:13-20]()

## Submission Verification Process

Before submitting a paper, verify the following to ensure quality:

```mermaid
flowchart TD
    subgraph "Submission Verification Process"
        PAPER["Check Paper Validity"]
        REPO["Verify Repository"]
        STARS["Confirm Star Count"]
        CONNECTION["Verify Paper-Code Connection"]
        FORMAT["Format According to Guidelines"]
        SUBMIT["Submit Contribution"]
    end
    
    PAPER --> REPO --> STARS --> CONNECTION --> FORMAT --> SUBMIT
    
    PAPER_CHECK["Paper published in\nreputable conference"]
    CODE_CHECK["Repository contains\nlegitimate implementation"]
    STARS_CHECK["Current GitHub star count"]
    CONNECTION_CHECK["Code actually implements\npaper methods"]
    
    PAPER -.-> PAPER_CHECK
    REPO -.-> CODE_CHECK
    STARS -.-> STARS_CHECK
    CONNECTION -.-> CONNECTION_CHECK
    
    classDef check fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class PAPER_CHECK,CODE_CHECK,STARS_CHECK,CONNECTION_CHECK check;
```

Sources: [CONTRIBUTING.md:3-10](), [README.md:9-11]()

## Best Practices for Contributors

1. **Repository Verification**
   - Ensure the repository is the official implementation or a high-quality reproduction
   - Verify that the code is functional and well-documented
   - Check that the repository is actively maintained

2. **Paper Information**
   - Use the official paper title exactly as published
   - Link to the official paper publication (conference site or arXiv)
   - Include the correct conference name and year

3. **GitHub Stars**
   - Report the current star count accurately
   - Be aware that star counts will be updated periodically

4. **Communication**
   - For significant changes, open an issue first to discuss
   - Include clear descriptions in pull requests
   - Follow up on review comments

5. **PWC Format Consistency**
   - Maintain the existing formatting in README.md
   - Follow the CSV format exactly for data additions
   - Test your changes before submitting

Sources: [README.md:6-12](), [CONTRIBUTING.md:16]()

## Additional Resources

- For comments and suggestions for improving this repository, use the [dedicated issue thread](https://github.com/zziz/pwc/issues/1)
- Watch the repository for updates on the PWC Engine release
- See the [Repository Structure](#1.1) page for more details on how the codebase is organized

Sources: [CONTRIBUTING.md:16]()

---


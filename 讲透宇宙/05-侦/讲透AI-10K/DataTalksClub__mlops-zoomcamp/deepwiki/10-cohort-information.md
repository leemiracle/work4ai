<!-- source: DeepWiki mcp.deepwiki.com · repo DataTalksClub/mlops-zoomcamp · page 10 Cohort Information · fetched 2026-11-19 -->

# Cohort Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cohorts/2022/05-monitoring/README.md](cohorts/2022/05-monitoring/README.md)
- [cohorts/2023/05-monitoring/homework.md](cohorts/2023/05-monitoring/homework.md)
- [cohorts/2023/07-project/README.md](cohorts/2023/07-project/README.md)
- [cohorts/2023/README.md](cohorts/2023/README.md)
- [cohorts/2024/01-intro/homework.ipynb](cohorts/2024/01-intro/homework.ipynb)
- [cohorts/2024/README.md](cohorts/2024/README.md)
- [cohorts/2024/project.md](cohorts/2024/project.md)

</details>



This page provides detailed information about the MLOps Zoomcamp cohorts, their structure, and associated resources. It explains how course cohorts are organized, what resources are available for each cohort, and how to navigate cohort-specific materials. For more specific information about the course syllabus and modules, see [Course Structure and Syllabus](#1.1).

## What is a Cohort?

In the MLOps Zoomcamp, a cohort represents a specific run of the course during a particular time period (typically a year). Each cohort follows the same curriculum but has its own schedule, deadlines, and community of participants. The repository maintains separate resources for each cohort while sharing the core educational content.

```mermaid
flowchart TD
    subgraph "MLOps Zoomcamp Repository"
        A["Core Course Content"] --> B["Module Materials"]
        A --> C["Code Examples"]
        A --> D["Reference Implementations"]
        
        E["Cohort Resources"] --> F["2022 Cohort"]
        E --> G["2023 Cohort"]
        E --> H["2024 Cohort"]
        
        F & G & H --> I["Homework Deadlines"]
        F & G & H --> J["Project Submissions"]
        F & G & H --> K["Peer Reviews"]
        F & G & H --> L["Cohort-specific FAQs"]
    end
```

Sources: [cohorts/2023/README.md](cohorts/2023/README.md), [cohorts/2024/README.md](cohorts/2024/README.md)

## Cohort Structure and Organization

Each cohort follows a consistent organizational pattern while maintaining its specific timeline and resources. The cohort-specific directories contain README files, homework assignments, solutions, and project information.

### Common Cohort Elements

All cohorts typically include:

1. A main README file with links to all module materials
2. Pre-course Q&A sessions and introduction videos
3. Technical FAQ documentation
4. Module-specific homework assignments
5. Final project requirements and submission processes
6. Peer review systems

```mermaid
graph TD
    subgraph "Typical Cohort Structure"
        A["Cohort README.md"] --> B["Pre-Course Materials"]
        A --> C["Module Links"]
        A --> D["Technical Resources"]
        
        C --> E["Module 1: Introduction"]
        C --> F["Module 2: Experiment Tracking"]
        C --> G["Module 3: Orchestration"]
        C --> H["Module 4: Deployment"]
        C --> I["Module 5: Monitoring"]
        C --> J["Module 6: Best Practices"]
        C --> K["Final Project"]
        
        E & F & G & H & I & J --> L["Homework Assignment"]
        E & F & G & H & I & J --> M["Solution Files"]
        
        K --> N["Project Requirements"]
        K --> O["Submission Process"]
        K --> P["Peer Review System"]
    end
```

Sources: [cohorts/2023/README.md](cohorts/2023/README.md), [cohorts/2024/README.md](cohorts/2024/README.md)

## Current Cohorts

### 2023 Cohort

The 2023 cohort includes:

- Pre-Course Live Q&A
- Technical FAQ documentation
- Course playlist with 2023 live videos and homeworks
- Leaderboard for tracking participant progress
- Deadline calendar
- Module-specific homework and solutions
- Project submissions with two cohorts (different deadlines)

Key links for 2023 cohort:
- Technical FAQ: https://docs.google.com/document/d/12TlBfhIiKtyBv8RnsoJR6F72bkPDGEvPOItJIxaEzE0/edit
- Course Playlist: https://www.youtube.com/playlist?list=PL3MmuxUbc_hKqamJqQ7Ew8HxptJYnXqQM
- Leaderboard: https://docs.google.com/spreadsheets/d/e/2PACX-1vTHTc2eDorvcprX3SRd_ZejSnOjd7SUBlmr7ttYs9NsbS3G9szB9wMlMfCOLVL5XWCB0p8oaDOfffaZ/pubhtml
- Deadline calendar: https://docs.google.com/spreadsheets/d/e/2PACX-1vRNTwA0Of1lyprYpn2YxU-l0gvNeq-up7g7ITB42nPf2gT9Qd3PTzqTmkjAZjk1s__r7D99CsJfcZEO/pubhtml?gid=0&single=true

The 2023 project had two cohorts with separate deadlines:
- Project Cohort #1: July 31, 2023
- Project Cohort #2: August 21, 2023

Table: 2023 Cohort Project Timeline

| Project Cohort | Submission Deadline | Peer Review Deadline |
|----------------|---------------------|----------------------|
| Cohort #1      | July 31, 2023       | August 10, 2023      |
| Cohort #2      | August 21, 2023     | August 29, 2023      |

Sources: [cohorts/2023/README.md](cohorts/2023/README.md), [cohorts/2023/07-project/README.md](cohorts/2023/07-project/README.md)

### 2024 Cohort

The 2024 cohort includes:

- Pre-Course Live Q&A
- Course Launch video and slides
- Technical FAQ documentation
- Course management platform
- Module-specific homework and solutions
- Project submissions with two attempts

Key links for 2024 cohort:
- Pre-Course Live Q&A: https://www.youtube.com/watch?v=YmllO3ld5LE
- Course Launch video: https://www.youtube.com/watch?v=2jM7t-NTZxs
- Technical FAQ: https://docs.google.com/document/d/12TlBfhIiKtyBv8RnsoJR6F72bkPDGEvPOItJIxaEzE0/edit
- Course management platform: https://courses.datatalks.club/mlops-zoomcamp-2024/

The 2024 project has two submission attempts, managed through the course platform.

Sources: [cohorts/2024/README.md](cohorts/2024/README.md), [cohorts/2024/project.md](cohorts/2024/project.md)

## Project Submission and Review Process

The final project is a key component of each cohort, allowing participants to apply all the knowledge gained throughout the course to build an end-to-end ML system.

```mermaid
sequenceDiagram
    participant Student
    participant Platform as "Course Platform"
    participant Peers as "Peer Reviewers"
    participant Organizers as "Course Organizers"
    
    Student->>Platform: Submit project with hash ID
    Note over Student,Platform: Hash ID is generated from student email
    Platform->>Organizers: Project submissions collected
    Organizers->>Peers: Assign projects for peer review
    Peers->>Platform: Submit reviews using evaluation form
    Platform->>Student: Provide feedback
    Organizers->>Student: Issue certificate upon completion
```

### Project Requirements

The project requires participants to:
1. Apply concepts learned in the course to build an end-to-end ML project
2. Evaluate 3 peers' projects (required to complete the course)
3. Use a hash ID generated from their email for project identification

### Submission Process

The submission process typically includes:
1. Submitting the project via a specified form or platform
2. Receiving peer review assignments
3. Conducting peer reviews by the specified deadline
4. Receiving feedback on their own project

Sources: [cohorts/2023/07-project/README.md](cohorts/2023/07-project/README.md), [cohorts/2024/project.md](cohorts/2024/project.md)

## Module Implementation Across Cohorts

While the core curriculum remains consistent across cohorts, there may be variations in implementation details or tooling between different years. The diagram below shows how module implementations map to specific files and directories in the repository.

```mermaid
graph LR
    subgraph "Cohort Implementation"
        CM["Module Structure"] --> M1["01-intro"]
        CM --> M2["02-experiment-tracking"]
        CM --> M3["03-orchestration"]
        CM --> M4["04-deployment"]
        CM --> M5["05-monitoring"]
        CM --> M6["06-best-practices"]
        CM --> MP["07-project"]
        
        M1 --> HW1["homework.md"]
        M1 --> SOL1["homework.ipynb"]
        
        M2 --> HW2["homework.md"]
        M2 --> SOL2["solution/"]
        
        M5 --> HW5["homework.md"]
        M5 --> M5C["evidently_metrics_calculation.py"]
        M5 --> M5P["prefect_example.py"]
        
        MP --> PD["README.md/project.md"]
        MP --> PR["Peer Review Process"]
    end
```

Sources: [cohorts/2023/README.md](cohorts/2023/README.md), [cohorts/2024/README.md](cohorts/2024/README.md), [cohorts/2023/05-monitoring/homework.md](cohorts/2023/05-monitoring/homework.md)

## Cohort Resources and Support

Each cohort has access to various support resources:

1. **Technical FAQ**: A shared document addressing common technical issues and questions
2. **Community Support**: Typically through Slack channels or forums (specific details provided to participants)
3. **Course Videos**: Recorded sessions for each module
4. **Homework Solutions**: Reference implementations for homework assignments
5. **Deadline Calendars**: Detailed timelines for homework submissions and project deadlines

### Sample Homework Structure

The homework assignments follow a consistent pattern across cohorts, as shown in this example from the monitoring module:

Table: Monitoring Module Homework Structure

| Section | Description |
|---------|-------------|
| Prepare the dataset | Download and process required data |
| Metric | Add quality metrics for monitoring |
| Prefect flow | Update prefect tasks with proper configuration |
| Monitoring | Run monitoring for a new batch of data |
| Dashboard | Add panels with new metrics |

Sources: [cohorts/2023/05-monitoring/homework.md](cohorts/2023/05-monitoring/homework.md), [cohorts/2022/05-monitoring/README.md](cohorts/2022/05-monitoring/README.md)

## Certificate Process

Upon successful completion of the course requirements (including homework assignments, the final project, and peer reviews), participants receive a certificate. The process typically involves:

1. Completing required homework assignments
2. Submitting a final project that meets the evaluation criteria
3. Performing peer reviews of other participants' projects
4. Ensuring the certificate name is properly recorded in the course platform

Sources: [cohorts/2024/project.md:23-24](cohorts/2024/project.md)

---


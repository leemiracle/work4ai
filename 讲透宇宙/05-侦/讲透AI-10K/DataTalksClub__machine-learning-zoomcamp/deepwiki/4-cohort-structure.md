<!-- source: DeepWiki mcp.deepwiki.com · repo DataTalksClub/machine-learning-zoomcamp · page 4 Cohort Structure · fetched 2026-11-19 -->

# Cohort Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [04-evaluation/homework.md](04-evaluation/homework.md)
- [06-trees/homework.md](06-trees/homework.md)
- [cohorts/2023/04-evaluation/homework.md](cohorts/2023/04-evaluation/homework.md)
- [cohorts/2023/06-trees/homework.md](cohorts/2023/06-trees/homework.md)
- [cohorts/2023/08-deep-learning/homework.ipynb](cohorts/2023/08-deep-learning/homework.ipynb)
- [cohorts/2023/README.md](cohorts/2023/README.md)
- [cohorts/2023/leaderboard.md](cohorts/2023/leaderboard.md)
- [cohorts/2023/projects.md](cohorts/2023/projects.md)
- [cohorts/2024/01-intro/homework_1.ipynb](cohorts/2024/01-intro/homework_1.ipynb)
- [cohorts/2024/03-classification/homework_3.ipynb](cohorts/2024/03-classification/homework_3.ipynb)
- [cohorts/2024/08-deep-learning/homework_8.ipynb](cohorts/2024/08-deep-learning/homework_8.ipynb)
- [cohorts/2024/10-kubernetes/homework/components.yaml](cohorts/2024/10-kubernetes/homework/components.yaml)
- [cohorts/2024/10-kubernetes/homework/deployment.yaml](cohorts/2024/10-kubernetes/homework/deployment.yaml)
- [cohorts/2024/10-kubernetes/homework/hpa.yaml](cohorts/2024/10-kubernetes/homework/hpa.yaml)
- [cohorts/2024/10-kubernetes/homework/service.yaml](cohorts/2024/10-kubernetes/homework/service.yaml)
- [cohorts/2024/10-kubernetes/homework/test.py](cohorts/2024/10-kubernetes/homework/test.py)
- [cohorts/2024/README.md](cohorts/2024/README.md)

</details>



This page explains the organization, management, and operational flow of cohorts in the Machine Learning Zoomcamp. Cohorts represent the annual instances of the course, with participants progressing through the curriculum together according to a shared timeline. This document details how cohorts are structured, what resources are available to participants, and how the learning activities are organized.

For information about the actual course content and syllabus, see [Course Structure and Syllabus](#1.1).

## Cohort Overview

Machine Learning Zoomcamp uses a cohort-based learning model, where participants join a specific year's cohort and progress through the course material together. Each cohort follows a set schedule with defined deadlines, creating a structured learning environment and building community among participants.

```mermaid
graph TD
    subgraph "Cohort Components"
        A["Yearly Cohort"]
        B["Course Calendar"]
        C["Deadline Schedule"]
        D["Management Platform"]
        E["Support Resources"]
        F["Leaderboard System"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    
    subgraph "Learning Activities"
        G["Weekly Homework"]
        H["Midterm Project"]
        I["Capstone Projects"]
        J["Optional Article"]
        K["Competition"]
    end
    
    A --> G
    A --> H
    A --> I
    A --> J
    A --> K
```

Sources: 
- [cohorts/2024/README.md:1-10]()
- [cohorts/2023/README.md:1-11]()

## Cohort Resources

Each cohort is equipped with a comprehensive set of resources to support participants throughout the course.

### Calendar and Deadlines

- **Course Calendar**: Synchronized Google Calendar with all live sessions, deadlines, and important dates
- **Deadline Calendar**: Spreadsheet tracking all assignment due dates

### Management and Community Resources

- **Course Management Platform**: Central hub for course materials, submissions, and tracking
- **FAQ Document**: Common questions and answers specific to the current cohort
- **Course Playlist**: YouTube collection of live sessions, recorded lessons, and solution walkthroughs
- **Leaderboard**: Recognition system for participants showing exceptional performance

```mermaid
flowchart TD
    subgraph "Cohort Infrastructure"
        A["Course Management Platform"]
        B["Google Calendar<br>for Sessions"]
        C["Deadline Spreadsheet"]
        D["FAQ Document"]
        E["YouTube Playlist"]
        F["Leaderboard System"]
    end

    subgraph "Participant Journey"
        P["Participant"]
        M1["Access<br>Materials"]
        M2["Attend<br>Sessions"]
        M3["Complete<br>Assignments"]
        M4["Submit<br>Work"]
        M5["Receive<br>Feedback"]
    end

    P --> M1
    P --> M2
    P --> M3
    P --> M4
    M4 --> M5
    
    A --> |"Hosts"| M1
    A --> |"Manages"| M4
    A --> |"Provides"| M5
    B --> |"Schedules"| M2
    C --> |"Informs"| M3
    E --> |"Supports"| M1
    D --> |"Assists"| P
    F --> |"Motivates"| P
```

Sources:
- [cohorts/2024/README.md:3-9]()
- [cohorts/2023/README.md:3-11]()

## Learning Activities and Submissions

Each cohort follows a structured progression of learning activities, with defined submission and evaluation processes.

### Weekly Homework

Homework assignments are provided for each module of the course, with specific requirements and evaluation criteria.

- **Distribution**: Published in the cohort's GitHub repository
- **Submission**: Via Google Forms
- **Evaluation**: Automatic scoring based on submitted answers
- **Solutions**: Published after the deadline

### Projects

Projects form a critical component of the cohort experience, with two main project milestones.

#### Midterm Project

- **Timing**: After Module 6 (Decision Trees and Ensemble Learning)
- **Requirements**: Apply learned concepts to a complete machine learning solution
- **Submission**: Via dedicated Google Form including GitHub repository link
- **Evaluation**: Peer-reviewed by other cohort participants

#### Capstone Projects

- **Capstone 1**: After Module 10 (Kubernetes and TensorFlow Serving)
- **Capstone 2**: At the end of the course
- **Evaluation**: Using published criteria and peer review

### Optional Article

Participants can write and publish an article about a course-related topic, which is evaluated and may be featured.

### Competition

A Kaggle competition is organized for each cohort, allowing participants to apply their skills in a competitive environment.

```mermaid
sequenceDiagram
    participant P as "Participant"
    participant G as "GitHub Repository"
    participant F as "Submission Form"
    participant E as "Evaluation System"
    participant PR as "Peer Reviewers"
    participant L as "Leaderboard"
    
    Note over P,L: Weekly Homework Flow
    P ->> G: Access homework assignment
    P ->> P: Complete homework
    P ->> F: Submit answers via form
    F ->> E: Automated evaluation
    E ->> P: Feedback/score
    E ->> L: Update leaderboard
    
    Note over P,L: Project Flow
    P ->> G: Access project requirements
    P ->> P: Develop project
    P ->> F: Submit project (GitHub link)
    F ->> PR: Assign for peer review
    PR ->> E: Submit evaluations
    E ->> P: Consolidated feedback
    E ->> L: Update leaderboard
```

Sources:
- [cohorts/2023/projects.md:11-36]()
- [cohorts/2024/README.md:11-95]()
- [cohorts/2023/README.md:13-117]()

## Evaluation and Peer Review System

The cohort model incorporates a robust evaluation system, particularly for projects which undergo peer review.

### Homework Evaluation

- **Format**: Multiple-choice or short-answer questions
- **Scoring**: Automated based on correct responses
- **Feedback**: Solution notebooks or explanations

### Project Peer Review

- **Assignment**: Each project is reviewed by multiple peers
- **Criteria**: Published evaluation rubric
- **Submission**: Via dedicated evaluation form
- **Feedback**: Consolidated and shared with the participant

### Leaderboard

The leaderboard system recognizes participant achievement across various aspects of the course:

- **Homework completion** and scores
- **Project quality** and implementation
- **Participation** in optional activities
- **"Learning in Public"** contributions

```mermaid
graph TD
    subgraph "Evaluation Systems"
        A["Homework<br>Evaluation"] --> |"Automatic<br>Scoring"| D["Individual<br>Score"]
        B["Project<br>Peer Review"] --> |"Manual<br>Review"| E["Review<br>Assignment"]
        E --> F["Review<br>Form"]
        F --> G["Aggregated<br>Feedback"]
        C["Competition<br>Scoring"] --> |"Kaggle<br>Metrics"| H["Competition<br>Ranking"]
    end
    
    subgraph "Recognition"
        I["Participant<br>Progress"]
        J["Leaderboard<br>System"]
        K["Public<br>Recognition"]
    end
    
    D --> I
    G --> I
    H --> I
    I --> J
    J --> K
```

Sources:
- [cohorts/2023/projects.md:5-8]()
- [cohorts/2023/leaderboard.md:1-4]()

## Cohort Timeline and Flow

The cohort follows a specific timeline, with modules, assignments, and projects scheduled throughout the course duration.

```mermaid
gantt
    title "Typical Cohort Timeline"
    dateFormat  YYYY-MM-DD
    section Modules
    Module 1 (Introduction)            :a1, 2023-09-01, 7d
    Module 2 (Regression)              :a2, after a1, 7d
    Module 3 (Classification)          :a3, after a2, 7d
    Module 4 (Evaluation)              :a4, after a3, 7d
    Module 5 (Deployment)              :a5, after a4, 7d
    Module 6 (Trees & Ensemble)        :a6, after a5, 7d
    Midterm Project                    :a7, after a6, 14d
    Module 8 (Deep Learning)           :a8, after a7, 7d
    Module 9 (Serverless)              :a9, after a8, 7d
    Module 10 (Kubernetes)             :a10, after a9, 7d
    Module 11 (KServe - Optional)      :a11, after a10, 7d
    Capstone Project 1                 :a12, after a11, 14d
    Capstone Project 2                 :a13, after a12, 14d
    
    section Homework & Evaluation
    Homework 1                         :h1, 2023-09-05, 5d
    Homework 2                         :h2, 2023-09-12, 5d
    Homework 3                         :h3, 2023-09-19, 5d
    Homework 4                         :h4, 2023-09-26, 5d
    Homework 5                         :h5, 2023-10-03, 5d
    Homework 6                         :h6, 2023-10-10, 5d
    Midterm Evaluation                 :h7, 2023-10-26, 7d
    Homework 8                         :h8, 2023-11-07, 5d
    Homework 9                         :h9, 2023-11-14, 5d
    Homework 10                        :h10, 2023-11-21, 5d
    Capstone 1 Evaluation              :h11, 2023-12-19, 7d
    Capstone 2 Evaluation              :h12, 2024-01-23, 7d
```

Sources:
- [cohorts/2023/projects.md:11-36]()
- [cohorts/2024/README.md:11-95]()

## Submission Process

The cohort structure includes a standardized submission process for all assignments and projects.

### Homework Submission

1. Complete the homework assignment following instructions
2. Submit answers through the designated Google Form
3. Compare with published solutions after the deadline

### Project Submission

1. Develop project according to requirements
2. Push code to a GitHub repository
3. Submit the project link and details via the designated form
4. Review projects assigned for peer evaluation
5. Submit evaluations for peer projects
6. Receive consolidated feedback

```mermaid
flowchart TD
    subgraph "Homework Process"
        H1["Access<br>Assignment"]
        H2["Complete<br>Homework"]
        H3["Submit via<br>Google Form"]
        H4["Automatic<br>Evaluation"]
        H5["Review<br>Solution"]
    end
    
    H1 --> H2 --> H3 --> H4 --> H5
    
    subgraph "Project Process"
        P1["Access<br>Requirements"]
        P2["Develop<br>Project"]
        P3["GitHub<br>Repository"]
        P4["Submit<br>Project Form"]
        P5["Receive Peer<br>Projects to Review"]
        P6["Submit<br>Evaluations"]
        P7["Receive<br>Feedback"]
    end
    
    P1 --> P2 --> P3 --> P4 --> P5 --> P6
    P4 --> P7
```

Sources:
- [cohorts/2023/projects.md:11-16]()
- [cohorts/2023/projects.md:20-26]()
- [cohorts/2023/projects.md:30-36]()

## Leaderboard and Recognition

The cohort model includes a leaderboard system to recognize participants' achievements and foster healthy competition.

### Leaderboard Components

- **Private Leaderboard**: Comprehensive tracking of all participants
- **Public Leaderboard**: Showcases top performers
- **Categories**: Homework scores, project quality, participation, etc.

### Learning in Public

Participants are encouraged to document their learning journey publicly, which is recognized on the leaderboard:

- **GitHub repositories** with notes and code
- **Blog posts** about course topics
- **Social media** sharing of progress and insights

```mermaid
graph TD
    subgraph "Leaderboard Structure"
        A["Full<br>Leaderboard"] --> B["Private<br>Tracking"]
        A --> C["Public<br>Top-100"]
    end
    
    subgraph "Recognition Categories"
        D["Homework<br>Completion"]
        E["Project<br>Implementation"]
        F["Peer Review<br>Quality"]
        G["Learning in<br>Public"]
        H["Competition<br>Performance"]
    end
    
    D --> A
    E --> A
    F --> A
    G --> A
    H --> A
    
    C --> I["Social<br>Recognition"]
    C --> J["Portfolio<br>Enhancement"]
```

Sources:
- [cohorts/2023/leaderboard.md:1-618]()
- [cohorts/2023/README.md:9-11]()

## Cohort Administrative Structure

Each cohort is managed through a systematic administrative structure to ensure smooth operation.

### Key Administrative Components

- **Course Calendar**: Central scheduling tool
- **Deadline Tracking**: Ensures timely progression
- **Submission Forms**: Standardized data collection
- **Evaluation Assignments**: Systematic peer review process
- **Feedback Distribution**: Structured communication of results

```mermaid
graph TB
    subgraph "Cohort Administration"
        A["Course<br>Organizers"]
        B["Course<br>Materials"]
        C["Submission<br>System"]
        D["Evaluation<br>Framework"]
        E["Feedback<br>Mechanism"]
    end
    
    A --> |"Create"| B
    A --> |"Manage"| C
    A --> |"Define"| D
    A --> |"Facilitate"| E
    
    subgraph "Participant Experience"
        F["Access<br>Resources"]
        G["Submit<br>Work"]
        H["Evaluate<br>Peers"]
        I["Receive<br>Feedback"]
        J["Track<br>Progress"]
    end
    
    B --> F
    C --> G
    D --> H
    E --> I
    C --> J
    D --> J
    E --> J
```

Sources:
- [cohorts/2024/README.md:5-7]()
- [cohorts/2023/README.md:5-7]()
- [cohorts/2023/projects.md:5-8]()

## Cohort-to-Cohort Evolution

The Machine Learning Zoomcamp evolves from one cohort to the next, with improvements based on feedback and technological changes.

### Cohort Progression

- **Content Updates**: Reflecting evolving ML landscape
- **Process Improvements**: Streamlined based on previous experience
- **Resource Enhancements**: Additional materials and tools
- **Community Growth**: Expanding network of alumni and mentors

```mermaid
graph LR
    subgraph "Cohort Evolution"
        A["2021<br>Cohort"] --> |"Feedback<br>& Iteration"| B["2022<br>Cohort"]
        B --> |"Feedback<br>& Iteration"| C["2023<br>Cohort"]
        C --> |"Feedback<br>& Iteration"| D["2024<br>Cohort"]
    end
    
    subgraph "Continuous Improvement Areas"
        E["Course<br>Content"]
        F["Learning<br>Resources"]
        G["Submission<br>Process"]
        H["Evaluation<br>Methods"]
        I["Community<br>Engagement"]
    end
    
    B --> E
    B --> F
    B --> G
    B --> H
    B --> I
    
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
    
    D --> E
    D --> F
    D --> G
    D --> H
    D --> I
```

Sources:
- [cohorts/2024/README.md:1-10]()
- [cohorts/2023/README.md:1-11]()

## Summary

The cohort structure of Machine Learning Zoomcamp provides a comprehensive framework for organized learning. Through a combination of structured learning activities, peer interaction, and systematic evaluation, participants gain both technical skills and practical experience in applying machine learning concepts. The cohort model fosters community, accountability, and collaboration, enhancing the overall learning experience.

---


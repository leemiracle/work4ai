# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides an introduction to the Reinforcement Learning solutions repository, a community-driven project that offers solutions to exercises from Richard S. Sutton and Andrew G. Barto's textbook "Reinforcement Learning: An Introduction" (2nd Edition). This repository serves as an unofficial solution manual, providing mathematical proofs, code implementations, and visualizations for the exercises in this influential textbook.

For detailed contribution guidelines, see [Contribution Guidelines](#1.2). For information about specific algorithm implementations, see [Reinforcement Learning Algorithms](#2).

## Purpose and Scope

The primary purpose of this repository is to provide comprehensive solutions to the exercises presented in Sutton and Barto's reinforcement learning textbook. As noted in the repository description, there is no official solution manual for the second edition of this book, which creates a need for a community-developed resource.

The repository aims to:
- Provide clear and accurate solutions to mathematical exercises
- Implement code examples demonstrating key reinforcement learning algorithms
- Create visualizations that help understand complex concepts
- Foster a collaborative environment for reinforcement learning enthusiasts

The solutions cover all chapters of the textbook, with varying levels of completeness. Some chapters have comprehensive coverage including both mathematical proofs and code implementations, while others focus primarily on theoretical exercises.

Sources: [README.md:1-26]()

## Repository Organization

The repository is structured according to the chapters in the textbook, making it easy to navigate to specific topics of interest.

```mermaid
flowchart TB
    subgraph "Repository Structure"
        direction TB
        RL["Reinforcement Learning\nExercise Solutions"]
        
        README["README.md\n(Main Documentation)"]
        
        Ch2["Chapter 2\n(Multi-Armed Bandits)"]
        Ch3["Chapter 3\n(Markov Decision Processes)"]
        Ch4["Chapter 4\n(Dynamic Programming)"]
        Ch5["Chapter 5\n(Monte Carlo Methods)"]
        Ch6["Chapter 6\n(Temporal Difference Learning)"]
        Ch7["Chapter 7\n(n-step Bootstrapping)"]
        Ch8["Chapter 8\n(Planning and Learning)"]
        Ch9["Chapter 9\n(On-policy Prediction)"]
        Ch10["Chapter 10\n(On-policy Control)"]
        Ch11["Chapter 11\n(Off-policy Methods)"]
        Ch12["Chapter 12\n(Eligibility Traces)"]
        
        RL --- README
        RL --- Ch2
        RL --- Ch3
        RL --- Ch4
        RL --- Ch5
        RL --- Ch6
        RL --- Ch7
        RL --- Ch8
        RL --- Ch9
        RL --- Ch10
        RL --- Ch11
        RL --- Ch12
    end
```

Sources: [README.md:87-138]()

## Solution Types and Formats

The repository contains two primary types of solutions:

1. **Mathematical Solutions**: Provided as PDF files, these include detailed mathematical proofs, derivations, and explanations for theoretical exercises.

2. **Code Implementations**: Primarily written in Python, these include Jupyter notebooks and Python scripts that implement key reinforcement learning algorithms and demonstrate their application to classic problems.

```mermaid
flowchart LR
    subgraph "Solution Types and Implementation Formats"
        Solutions["RL Exercise Solutions"]
        
        subgraph "Solution Types"
            Math["Mathematical Solutions\n(PDF Format)"]
            Code["Code Implementations\n(Python)"]
        end
        
        Solutions --> Math
        Solutions --> Code
        
        subgraph "Code Formats"
            Jupyter["Jupyter Notebooks\n(.ipynb files)"]
            PyScripts["Python Scripts\n(.py files)"]
        end
        
        Code --> Jupyter
        Code --> PyScripts
        
        subgraph "Key Implementation Examples"
            MDP["Markov Decision\nProcesses\n(Chapter 3)"]
            DP["Dynamic Programming\n(Chapter 4)"]
            TD["Temporal Difference\nLearning\n(Chapter 6)"]
            Planning["Planning Methods\n(Chapter 8)"]
            MAB["Multi-Armed Bandits\n(Chapter 2)"]
            Traces["Eligibility Traces\n(Chapter 12)"]
        end
        
        Jupyter --> TD
        Jupyter --> Planning
        PyScripts --> MAB
        PyScripts --> DP
        PyScripts --> MDP
        PyScripts --> Traces
    end
```

Sources: [README.md:119-138]()

## Key Reinforcement Learning Algorithms

The repository covers a wide range of reinforcement learning algorithms, with implementations for many of the fundamental techniques discussed in the textbook.

```mermaid
graph TB
    subgraph "Core Reinforcement Learning Algorithms"
        RL["RL Solutions Repository"]
        
        subgraph "Value-Based Methods"
            DP["Dynamic Programming\n(Chapter 4)"]
            TD["Temporal Difference\nLearning\n(Chapter 6)"]
            MC["Monte Carlo Methods\n(Chapter 5)"]
        end
        
        subgraph "Policy-Based Methods"
            PG["Policy Gradient\nMethods\n(Chapters 9-10)"]
        end
        
        subgraph "Planning Methods"
            Planning["Model-Based Planning\n(Chapter 8)"]
        end
        
        subgraph "Advanced Topics"
            ET["Eligibility Traces\n(Chapter 12)"]
            Off["Off-Policy Learning\n(Chapter 11)"]
        end
        
        RL --- DP
        RL --- TD
        RL --- MC
        RL --- PG
        RL --- Planning
        RL --- ET
        RL --- Off
        
        DP --> PolicyEval["Policy Evaluation"]
        DP --> PolicyImp["Policy Improvement"]
        DP --> ValueIter["Value Iteration"]
        
        TD --> SARSA["SARSA"]
        TD --> QLearning["Q-Learning"]
        TD --> ExpSARSA["Expected SARSA"]
        
        Planning --> DynaQ["Dyna-Q"]
        Planning --> DynaQPlus["Dyna-Q+"]
        
        ET --> SARSALambda["SARSA(λ)"]
        ET --> QLambda["Q(λ)"]
        ET --> TrueOnline["True Online TD(λ)"]
    end
```

Sources: [README.md:87-101](), [README.md:119-126]()

## Community Contribution Model

The repository operates as a community-driven project, with a defined process for contributing new solutions and fixing errors in existing content.

```mermaid
flowchart LR
    subgraph "Contribution Workflow"
        User["Community User"]
        
        subgraph "Contribution Types"
            NewSol["New Solution\nSubmission"]
            TrivErr["Trivial Error\nReporting"]
            CompErr["Complex Error\nCorrection"]
        end
        
        User --> NewSol
        User --> TrivErr
        User --> CompErr
        
        NewSol --> Email["Submit via Email\nto Maintainer"]
        TrivErr --> Issue["GitHub Issue"]
        CompErr --> Email
        
        Issue --> Confirm["Multiple\nConfirmations"]
        Email --> Review["Maintainer Review"]
        
        Confirm --> Update["Repository\nUpdate"]
        Review --> Update
        
        Update --> PDF["Updated PDF\nin Repository"]
    end
```

Sources: [README.md:3-18]()

## Current Status and Development

The repository is regularly updated with new solutions and corrections to existing content. The project began with a focus on mathematical solutions, with code implementations being added gradually. As of the latest update, most chapters have at least partial solution coverage, with some chapters being more complete than others.

The maintainer has indicated that future development will continue, with a focus on completing remaining solutions and implementing more code examples, particularly for the policy gradient methods covered in later chapters.

| Chapter | Status | Content Types |
|---------|--------|---------------|
| Chapter 2 (Multi-Armed Bandits) | Partial | PDF + Code |
| Chapter 3 (MDPs) | Complete | PDF |
| Chapter 4 (Dynamic Programming) | Complete | PDF + Code |
| Chapter 5 (Monte Carlo Methods) | Partial | PDF |
| Chapter 6 (TD Learning) | Complete | PDF + Code |
| Chapter 7 (n-step Bootstrapping) | Complete | PDF |
| Chapter 8 (Planning and Learning) | Complete | PDF |
| Chapter 9 (On-policy Prediction) | Complete | PDF |
| Chapter 10 (On-policy Control) | Complete | PDF |
| Chapter 11 (Off-policy Methods) | Complete | PDF |
| Chapter 12 (Eligibility Traces) | Almost Complete | PDF |

Sources: [README.md:65-83](), [README.md:87-138]()

## License and Usage

The repository is distributed under the MIT License, allowing for free use, modification, and distribution of the content. However, it's important to note that the repository is intended as a learning resource and reference for self-learners, not as a tool for completing academic assignments.

Sources: [LICENSE:1-22](), [README.md:23-24]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the organization and structure of the Reinforcement Learning Exercise Solutions repository. It explains how the content is arranged by chapters, the types of solutions provided (PDF files and code implementations), and how to navigate the repository efficiently. For information about contributing to the repository, see [Contribution Guidelines](#1.2).

## Repository Organization

The repository is structured according to the chapters from "Reinforcement Learning: An Introduction" (2nd Edition) by Richard S. Sutton and Andrew G. Barto. Each chapter has its own directory containing solutions in various formats.

### High-Level Repository Structure

```mermaid
flowchart TB
    subgraph "Repository Structure"
        direction TB
        Root["Reinforcement-Learning-2nd-Edition-by-Sutton-Exercise-Solutions"]
        
        README["README.md\n(Primary Documentation)"]
        LICENSE["LICENSE (MIT)"]
        
        Ch2["Chapter 2/\n(Multi-Armed Bandits)"]
        Ch3["Chapter 3/\n(Markov Decision Processes)"]
        Ch4["Chapter 4/\n(Dynamic Programming)"]
        Ch5["Chapter 5/\n(Monte Carlo Methods)"]
        Ch6["Chapter 6/\n(Temporal Difference Learning)"]
        Ch7["Chapter 7/\n(n-step Bootstrapping)"]
        Ch8["Chapter 8/\n(Planning and Learning)"]
        Ch9["Chapter 9/\n(On-policy Prediction)"]
        Ch10["Chapter 10/\n(On-policy Control)"]
        Ch11["Chapter 11/\n(Off-policy Methods)"]
        Ch12["Chapter 12/\n(Eligibility Traces)"]
        
        Root --- README
        Root --- LICENSE
        Root --- Ch2
        Root --- Ch3
        Root --- Ch4
        Root --- Ch5
        Root --- Ch6
        Root --- Ch7
        Root --- Ch8
        Root --- Ch9
        Root --- Ch10
        Root --- Ch11
        Root --- Ch12
    end
```

Sources: [README.md:1-139]()

## Solution Types and Formats

The repository contains two main types of solutions:

1. **PDF Solutions**: Mathematical proofs, theoretical explanations, and answers to textbook exercises
2. **Code Implementations**: Python code for exercises requiring programming or algorithmic implementation

### Solution Formats Diagram

```mermaid
flowchart LR
    subgraph "Solution Types and Formats"
        Solutions["Repository Solutions"]
        
        PDFs["PDF Solution Files"]
        Code["Code Implementations"]
        
        Solutions --> PDFs
        Solutions --> Code
        
        subgraph "Code Implementation Formats"
            Jupyter["Jupyter Notebooks\n(.ipynb)"]
            PyScripts["Python Scripts\n(.py)"]
        end
        
        Code --> Jupyter
        Code --> PyScripts
        
        Jupyter --> TD["TD Learning Implementations\n(Chapter 6)"]
        Jupyter --> DynaQ["DynaQ Implementations\n(Chapter 8)"]
        PyScripts --> DP["Dynamic Programming\nImplementations\n(Chapter 4)"]
        PyScripts --> MAB["Multi-Armed Bandit\nImplementations\n(Chapter 2)"]
    end
```

Sources: [README.md:25-26]()

## Chapter Contents and Completion Status

The following table provides an overview of the content available in each chapter directory and its completion status:

| Chapter | Topic | PDF Solutions | Code | Status |
|---------|-------|---------------|------|--------|
| Chapter 2 | Multi-Armed Bandits | Yes | Yes | Available |
| Chapter 3 | Markov Decision Processes | Yes | No | Available with revisions |
| Chapter 4 | Dynamic Programming | Yes | Yes | Fully finished |
| Chapter 5 | Monte Carlo Methods | Yes | No | Partially finished |
| Chapter 6 | Temporal Difference Learning | Yes | Yes | Fully finished |
| Chapter 7 | n-step Bootstrapping | Yes | No | Finished without programming |
| Chapter 8 | Planning and Learning | Yes | Yes | Finished without programming |
| Chapter 9 | On-policy Prediction | Yes | No | Available |
| Chapter 10 | On-policy Control | Yes | No | Available |
| Chapter 11 | Off-policy Methods | Yes | No | Available |
| Chapter 12 | Eligibility Traces | Yes | No | Almost finished |

Sources: [README.md:87-139]()

## PDF Solution Files Structure

Each chapter has a dedicated PDF file containing mathematical proofs and theoretical solutions. These files follow a consistent naming convention:

```
Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_X_rY.pdf
```

Where:
- X is the chapter number
- Y is the revision number (if applicable)
- "rx" or "rY" indicates the revision version of the PDF

### PDF File References in README

```mermaid
flowchart LR
    subgraph "PDF Solution Files Referenced in README"
        README["README.md"]
        
        PDF12["Chapter 12/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_12_rx.pdf"]
        PDF11["Chapter 11/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_11_r2.pdf"]
        PDF10["Chapter 10/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_10_r7.pdf"]
        PDF9["Chapter 9/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_9.pdf"]
        PDF8["Chapter 8/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_8_rx.pdf"]
        PDF7["Chapter 7/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_7_r2.pdf"]
        PDF6["Chapter 6/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_6_rx.pdf"]
        PDF5["Chapter 5/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_5_r3.pdf"]
        PDF4["Chapter 4/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_4_r5.pdf"]
        PDF3["Chapter 3/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_3_rx1.pdf"]
        
        README --> PDF12
        README --> PDF11
        README --> PDF10
        README --> PDF9
        README --> PDF8
        README --> PDF7
        README --> PDF6
        README --> PDF5
        README --> PDF4
        README --> PDF3
    end
```

Sources: [README.md:91-137]()

## Code Implementation Structure

The repository includes code implementations for selected exercises across different chapters, focusing on key reinforcement learning algorithms and techniques.

### Implementation Organization by Algorithm

```mermaid
flowchart TD
    subgraph "Code Implementation Organization"
        direction TB
        
        subgraph "Multi-Armed Bandits (Ch2)"
            MAB["Multi-Armed Bandits"]
            EpsGreedy["Epsilon-Greedy\nStrategies"]
            NonStationary["Non-Stationary\nProblems"]
            StepSize["Step-Size\nComparisons"]
            
            MAB --> EpsGreedy
            MAB --> NonStationary
            MAB --> StepSize
        end
        
        subgraph "Dynamic Programming (Ch4)"
            DP["Dynamic Programming"]
            
            GridWorld["Grid World\nValue Iteration"]
            CarRental["Car Rental\nProblem"]
            Gambler["Gambler's\nProblem"]
            
            DP --> GridWorld
            DP --> CarRental
            DP --> Gambler
        end
        
        subgraph "TD Learning (Ch6)"
            TD["Temporal Difference\nLearning"]
            
            WindyGrid["Windy Gridworld\nEnvironment"]
            SARSA["SARSA Algorithm"]
            QLearning["Q-Learning"]
            ExpSARSA["Expected SARSA"]
            
            TD --> WindyGrid
            TD --> SARSA
            TD --> QLearning
            TD --> ExpSARSA
        end
        
        subgraph "Planning (Ch8)"
            Planning["Planning and Learning"]
            
            DynaQ["Dyna-Q Algorithm"]
            DynaQPlus["Dyna-Q+ Algorithm"]
            
            Planning --> DynaQ
            Planning --> DynaQPlus
        end
    end
```

Sources: Repository structure diagrams from provided context

## Navigating the Repository

### Main Entry Points

1. **README.md**: Serves as the primary documentation file, containing:
   - Links to all chapter solution PDFs
   - Contribution guidelines and process
   - Update logs and development history
   - List of contributors and their contributions

2. **Chapter Directories**: Each chapter directory contains:
   - PDF solution file with mathematical proofs and explanations
   - Code implementations (in selected chapters)
   - Supporting files such as visualizations or additional resources

### Repository Navigation Flow

```mermaid
flowchart LR
    subgraph "Repository Navigation Flow"
        Start["Repository Home"]
        README["README.md"]
        
        ChapterLinks["Chapter Links in README"]
        ChapterDir["Chapter Directory"]
        
        SolutionPDF["Solution PDF"]
        CodeImpl["Code Implementation\n(if available)"]
        
        Start --> README
        README --> ChapterLinks
        ChapterLinks --> ChapterDir
        ChapterDir --> SolutionPDF
        ChapterDir --> CodeImpl
    end
```

Sources: [README.md:1-139]()

## Version Control and Updates

The repository is continuously updated with new solutions, improvements, and error corrections. The PDF solution files contain revision numbers in their filenames (e.g., `_r5.pdf`, `_rx.pdf`) to indicate versions. 

The README.md file includes:
- An update log section documenting significant changes
- Error fixing contributions from community members
- Information about planned future updates

The project follows a community-driven development model where users can contribute by:
- Providing new solutions for missing exercises
- Reporting and fixing errors in existing solutions
- Improving code implementations

Sources: [README.md:3-22](), [README.md:66-80]()

## License and Attribution

The repository is licensed under the MIT License, which allows for free use, modification, and distribution of the content, provided that the original copyright notice is preserved.

Sources: [LICENSE:1-22]()

---

# Page: Contribution Guidelines

# Contribution Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document outlines the process for contributing to the "Reinforcement Learning 2nd Edition Exercise Solutions" repository. It covers how to submit new solutions, report errors, and participate in the community-driven development of this solution manual. For information about the repository structure and organization, see [Repository Structure](#1.1). For details about the contributors and project history, see [Contributors and Update History](#1.3).

## Types of Contributions

The repository welcomes several types of contributions from the community:

| Contribution Type | Description | Submission Method | Review Process |
|-------------------|-------------|-------------------|----------------|
| New Solutions | Solutions for exercises that don't yet have answers | Email submission | Author review |
| Trivial Error Fixes | Minor corrections to existing solutions | GitHub Issues | Multiple confirmations |
| Complex Error Corrections | Significant changes or alternatives to existing solutions | Email submission | Author review |
| Code Implementations | Python implementations of RL algorithms | Email submission | Author review |

## Contribution Process

The repository uses a structured approach to handle different types of contributions:

```mermaid
flowchart TD
    subgraph "Contribution Workflow"
        Start["Identify Contribution\nOpportunity"]
        
        subgraph "Contribution Types"
            NewSolution["New Solution"]
            TrivialError["Trivial Error"]
            ComplexError["Complex Error"]
        end
        
        Start --> NewSolution
        Start --> TrivialError
        Start --> ComplexError
        
        NewSolution --> PrepareLaTeX["Prepare LaTeX Code"]
        TrivialError --> CreateIssue["Create GitHub Issue"]
        ComplexError --> PrepareLaTeX
        
        PrepareLaTeX --> EmailSubmission["Email Submission to\nericwang.usa@gmail.com"]
        CreateIssue --> CommunityConfirmation["Community Confirmation\n(30% pass rate)"]
        
        EmailSubmission --> AuthorReview["Author Review"]
        CommunityConfirmation --> Update["Solution Update"]
        AuthorReview --> Update
        
        Update --> PDFUpdate["Updated PDF\nin Repository"]
        Update --> Attribution["Contributor Attribution\n(optional)"]
    end
```

Sources: [README.md:3-20]()

### For New Solutions

To contribute solutions for exercises that don't have answers yet (e.g., some exercises in Chapter 12):

1. Prepare your LaTeX code, ensuring it compiles correctly and has good formatting
2. Send your code to ericwang.usa@gmail.com
3. Indicate whether you want to be credited or remain anonymous
4. The repository maintainer will review and update the corresponding solution PDF

Sources: [README.md:7-10]()

### For Trivial Error Corrections

For minor errors that are easy to fix:

1. Create an issue in the GitHub repository
2. Describe the error and proposed correction clearly
3. Wait for community confirmation (multiple reports increase the chance of approval)
4. The correction will be implemented if sufficient confirmation is received (approximately 30% pass rate)

Sources: [README.md:12-13]()

### For Complex Error Corrections

For errors that are substantial or require significant changes:

1. Prepare a complete solution as if the exercise had no solution
2. Send your LaTeX code to ericwang.usa@gmail.com
3. Clearly explain why the existing solution is incorrect or incomplete
4. The repository maintainer will review and update if appropriate

Sources: [README.md:15-16]()

## Code Contribution Guidelines

The repository includes Python implementations for selected reinforcement learning algorithms. When contributing code:

```mermaid
flowchart LR
    subgraph "Code Contribution Process"
        Identify["Identify Algorithm\nto Implement"]
        Implement["Implement in Python\n(Jupyter or .py)"]
        Test["Test Implementation\nagainst Book Examples"]
        Document["Document Code\nwith Comments"]
        Email["Email to Repository\nMaintainer"]
        Review["Review Process"]
        Merge["Merge into\nRepository"]
        
        Identify --> Implement
        Implement --> Test
        Test --> Document
        Document --> Email
        Email --> Review
        Review --> Merge
    end
```

Key guidelines for code contributions:

1. Follow the implementation style of existing code examples
2. Include thorough documentation and comments
3. Ensure the code reproduces results from the textbook
4. Send complete implementations via email to the repository maintainer

Sources: [README.md:7-10](), [README.md:25]()

## Contribution Review Process

All contributions undergo a review process before being accepted:

| Contribution Type | Review Process | Typical Timeline |
|-------------------|----------------|------------------|
| New Solutions | Author review | Based on maintainer availability |
| Trivial Errors | Community confirmation | Depends on confirmation rate |
| Complex Errors | Author review | Based on maintainer availability |
| Code Implementations | Author review | Based on maintainer availability |

The project maintainer (LyWangPX) has noted that response times may be delayed due to limited availability.

Sources: [README.md:5](), [README.md:12-13]()

## Contributor Recognition

Contributors are recognized in several ways:

1. **PDF Attribution**: Contributors who provide new solutions or significant corrections can have their names added next to the exercise in the PDF (optional)
2. **README Recognition**: Major contributors are listed in the README.md file
3. **Categorized Recognition**: Contributors are organized by the type of contribution they've made

Current recognition categories include:

- Main Contributors for Error Fixing
- Specific Exercise Contributors
- Algorithm Implementation Contributors

Sources: [README.md:27-57]()

## Code of Conduct and Ethics

The repository has an explicit statement regarding the ethical use of the solutions:

> "Those students who are using this to complete your homework, stop it. This is written for serving millions of self-learners who do not have official guide or proper learning environment. And, Of Course, as a personal project, it has ERRORS. (Contribute to issues if you find any)."

The intent of the repository is to support self-learners who don't have access to official solution guides, not to enable academic dishonesty.

Sources: [README.md:23-24]()

## Repository Licensing

Contributions to the repository are covered under the MIT License, allowing for free use, modification, and distribution of the content with proper attribution.

```mermaid
flowchart TD
    subgraph "MIT License Coverage"
        Contribution["Contribution Submitted"]
        License["MIT License Applied"]
        Rights["Rights Granted:\n- Use\n- Modify\n- Distribute\n- Sublicense\n- Sell"]
        
        Condition["Condition:\nInclude Copyright Notice"]
        
        Contribution --> License
        License --> Rights
        License --> Condition
    end
```

Sources: [LICENSE:1-21]()

## Communication Channels

For repository-related discussions and questions:

1. **GitHub Issues**: For reporting errors and discussing potential corrections
2. **Email**: Direct communication with the repository maintainer at ericwang.usa@gmail.com

Sources: [README.md:7-10](), [README.md:12-13]()

## Update Frequency

The repository is updated based on maintainer availability and contribution volume. According to the README, the maintainer currently has limited time for the project due to full-time employment as an AI engineer.

Recent update logs indicate periodic revisions to the solutions, with some chapters receiving more frequent updates than others.

Sources: [README.md:5](), [README.md:66-79]()

---

# Page: Contributors and Update History

# Contributors and Update History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the key contributors to the Reinforcement Learning Solutions repository and chronicles its development timeline. It aims to recognize individual contributions and provide a historical perspective on how the project has evolved since its inception. For information about how to contribute to the project, see [Contribution Guidelines](#1.2).

## Main Contributors

The repository has been developed through collaborative efforts, with a small team of core contributors and numerous community members who have helped refine the solutions through error reporting and corrections.

```mermaid
flowchart TD
    subgraph "Core Contributors"
        direction LR
        Main["Main Author\nLyWangPX (Yifan Wang)"]
        Current["Current Main Cooperator\nJean Wissam Dupin"]
        Previous["Previous Cooperator\nZhiqi Pan (inactive)"]
    end
    
    subgraph "Error Fixing Contributors"
        direction TB
        Simon["Simon Haastert"]
        Burmecia["Burmecia"]
        QihuaZhong["QihuaZhong"]
        Luigift["Luigift"]
        Others["Other Contributors\nSHITIANYU-hue\nMohammad Salehi"]
    end
    
    Main --- Current
    Main --- Previous
    
    ErrorFix["Error Fixing\nContributions"] --- Simon
    ErrorFix --- Burmecia
    ErrorFix --- QihuaZhong
    ErrorFix --- Luigift
    ErrorFix --- Others
```

Sources: [README.md:26-57](). [LICENSE:1-21]()

### Main Author and Core Team

- **LyWangPX (Yifan Wang)**: Creator and main author of the repository
- **Jean Wissam Dupin**: Current main cooperator, contributed several error fixes primarily in Chapters 3 and 4
- **Zhiqi Pan**: Previous cooperator (no longer active)

### Error Fixing Contributors

The repository has benefited from community contributions for error fixing across various chapters:

| Contributor | Contributions |
|-------------|---------------|
| Simon Haastert | Chapter 9: Exercise 9.6 |
| Burmecia | Chapter 3: Exercises 3.4, 3.5, 3.6, 3.9, 3.19<br>Chapter 4: Exercise 4.7 Code (in Julia) |
| Jean Wissam Dupin | Chapter 3: Exercises 3.8, 3.11, 3.14, 3.23, 3.24, 3.26, 3.28, 3.29<br>Chapter 4: Exercise 4.5 |
| QihuaZhong | Exercises 5.11, 6.11, 10.5, 10.6 |
| Luigift | Exercises 10.4, 10.6, 10.7<br>Exercise 12.1 (alternative solution) |
| SHITIANYU-hue | Exercise 10.2 |
| Mohammad Salehi | Exercises 10.6, 10.7 |

Sources: [README.md:29-57]()

## Repository Development Timeline

The following timeline captures the key milestones in the repository's development, based on update logs. The repository has seen periodic updates with new chapters and refinements to existing solutions.

```mermaid
gantt
    title "Repository Development Timeline"
    dateFormat  YYYY-MM-DD
    axisFormat  %Y-%m
    
    section Development Phases
    Initial Development            :a1, 2019-01-01, 2019-12-31
    Chapter Updates (1-9)          :a2, 2019-12-01, 2020-01-31
    Chapter 10 Update              :a3, 2020-01-01, 2020-01-31
    Chapter 11 Update              :a4, 2020-01-01, 2020-01-31
    Chapter 12 (Partial)           :a5, 2020-01-01, 2020-03-01
    Chapter 12 (Near Completion)   :a6, 2020-03-01, 2020-03-27
    Limited Maintenance            :a7, 2020-04-01, 2021-04-30
    Reduced Activity Period        :a8, 2021-09-11, 2023-12-31
    
    section Announcements
    Limited Time Due to Interviews      :milestone, m1, 2020-03-01, 0d
    Update Plans for April 2020         :milestone, m2, 2020-04-01, 0d
    Contribution Guidelines Update      :milestone, m3, 2021-09-11, 0d
```

Sources: [README.md:65-80]()

### Key Update Milestones

- **Early 2019**: Initial development of the repository
- **December 2019 - January 2020**: Updates to Chapters 1-9
- **January 2020**: Completion of Chapter 10 and Chapter 11
- **January-March 2020**: Work on Chapter 12, with partial completion in January and near completion by March 27
- **April 2020**: Plans to revisit and update the repository, with a focus on policy gradient chapter
- **September 2021**: Updated contribution guidelines as the author had less time to maintain the project due to full-time employment

### Chapter Completion Status

The repository has seen progressive completion of solutions for different chapters of the textbook:

| Chapter | Status | Last Updated |
|---------|--------|--------------|
| Chapter 3 | Completed (with noted potential issues) | Various updates |
| Chapter 4 | Completed (Ex 4.7 partially finished) | Multiple revisions (r5) |
| Chapter 5 | Partially finished | Multiple revisions (r3) |
| Chapter 6 | Fully finished | Multiple revisions (rx) |
| Chapter 7 | Completed without programming | Revision 2 (r2) |
| Chapter 8 | Completed without programming | Multiple revisions (rx) |
| Chapter 9 | Completed | Initial version |
| Chapter 10 | Completed | Multiple revisions (r7) |
| Chapter 11 | Completed | Revision 2 (r2) |
| Chapter 12 | Almost completed (missing exercises on Dutch trace and double expected SARSA) | March 27, 2020 |

Sources: [README.md:87-137]()

## Contribution Workflow

The current contribution process was established in September 2021, as the main author had less time to actively manage the project. The diagram below illustrates the workflow for different types of contributions:

```mermaid
flowchart TD
    subgraph "Contribution Process"
        Start["Community Member\nWants to Contribute"]
        
        Start --> NewSolution["New Solution\nfor Missing Exercise"]
        Start --> TrivialError["Trivial Error\nIdentified"]
        Start --> ComplexError["Complex Error\nor Incomplete Solution"]
        
        NewSolution --> PrepareLaTeX["Prepare LaTeX Code"]
        TrivialError --> ReportIssue["Report in GitHub Issues"]
        ComplexError --> PrepareLaTeXC["Prepare LaTeX Code\nwith Correction"]
        
        PrepareLaTeX --> SendEmail["Send to\nericwang.usa@gmail.com"]
        PrepareLaTeXC --> SendEmail
        ReportIssue --> MultipleConfirm["Multiple\nConfirmations Needed"]
        
        MultipleConfirm --> ApproveChange["~30% Pass Rate\nfor Issue Reports"]
        SendEmail --> ReviewSolution["Author Reviews\nSubmission"]
        
        ApproveChange --> UpdatePDF["Update Solution PDF"]
        ReviewSolution --> UpdatePDF
        
        UpdatePDF --> ContributorCredit["Contributor Credit\nAdded to PDF/README"]
    end
```

Sources: [README.md:3-20]()

### Current Contribution Guidelines

As of September 2021, the main author established the following contribution process:

1. **For exercises without answers (e.g., Chapter 12)**:
   - Prepare LaTeX code, ensuring it works and is well-formatted
   - Send the code to ericwang.usa@gmail.com
   - Contributors can choose to be credited by name or remain anonymous
   - The author will update the corresponding solution PDF

2. **For trivial errors in existing solutions**:
   - Report the issue in the GitHub Issues section
   - Changes are made if multiple confirmations are received
   - According to the author, the pass rate for such issues is around 30%

3. **For complex errors or incomplete solutions**:
   - Follow the same process as for exercises without answers
   - Prepare LaTeX code with corrections and submit via email

Sources: [README.md:3-20]()

## Future Direction and Project Status

As of the last major update in September 2021, the main author indicated:

1. A transition to focusing more on computer vision, with less time available for reinforcement learning contributions

2. A stated belief that reinforcement learning remains an important field with future potential, expressing hope to return to it in the future

3. Continued acceptance of community contributions through the established processes

4. No specific timeline for when the author might return to more active development

The repository continues to serve as a community-driven solution manual for Sutton & Barto's "Reinforcement Learning: An Introduction" (2nd Edition), providing valuable resources for self-learners who do not have access to official solution guides.

Sources: [README.md:3-25](), [README.md:65-80]()

## License Information

The repository is released under the MIT License, with copyright attributed to Yifan Wang (2019). This permissive license allows for free use, modification, and distribution of the content, subject to the license terms.

Sources: [LICENSE:1-21]()

---

# Page: Reinforcement Learning Algorithms

# Reinforcement Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter 6/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_6_rx.pdf](Chapter 6/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_6_rx.pdf)
- [Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb](Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb)
- [Chapter 8/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_8_rx.pdf](Chapter 8/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_8_rx.pdf)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides an overview of the key reinforcement learning algorithms implemented in this repository. These implementations correspond to the algorithms presented in Sutton & Barto's "Reinforcement Learning: An Introduction" (2nd Edition) and serve as practical examples to accompany the theoretical solutions provided in the repository.

For information about repository structure and organization, see [Overview](#1). For implementation case studies with detailed code analysis, see [Implementation Case Studies](#3).

## Algorithm Taxonomy

Reinforcement learning algorithms can be broadly categorized along several dimensions. The algorithms implemented in this repository cover a range of these categories:

```mermaid
flowchart TD
    subgraph "Reinforcement Learning Algorithms"
        RL["Reinforcement Learning Algorithms"]
        
        ModelFree["Model-Free Methods"]
        ModelBased["Model-Based Methods"]
        
        ValueBased["Value-Based Methods"]
        PolicyBased["Policy-Based Methods"]
        
        OnPolicy["On-Policy Methods"]
        OffPolicy["Off-Policy Methods"]
        
        RL --- ModelFree
        RL --- ModelBased
        RL --- ValueBased
        RL --- PolicyBased
        
        ValueBased --- TD["Temporal Difference Learning"]
        ValueBased --- DP["Dynamic Programming"]
        ValueBased --- MC["Monte Carlo Methods"]
        
        TD --- OnPolicy
        TD --- OffPolicy
        
        OnPolicy --- SARSA["SARSA"]
        OnPolicy --- ExpSARSA["Expected SARSA"]
        
        OffPolicy --- QLearning["Q-Learning"]
        
        ModelBased --- Planning["Planning Methods"]
        
        Planning --- DynaQ["Dyna-Q"]
        Planning --- DynaQPlus["Dyna-Q+"]
        
        MAB["Multi-Armed Bandits"] --- RL
        
        ET["Eligibility Traces"] --- RL
        ET --- SARSALambda["SARSA(λ)"]
        ET --- QLambda["Q(λ)"]
        ET --- TrueOnline["True Online TD(λ)"]
        
        classDef implemented fill:#fff,stroke:#333,stroke-width:2px
        class SARSA,QLearning,DynaQ,DynaQPlus,MAB,TD,DP,ExpSARSA,SARSALambda,QLambda implemented
    end
```

Sources: README.md, Chapter 6/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_6_rx.pdf, Chapter 8/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_8_rx.pdf

## Key Algorithm Categories

### Multi-Armed Bandits (Chapter 2)

Multi-armed bandits represent the simplest form of the reinforcement learning problem, where an agent must choose between k different actions (arms), each with unknown reward distributions.

#### Key Implementations:

- Epsilon-greedy action selection strategies
- Non-stationary problems with random walk reward distributions
- Action value estimation with various step-size parameters
- Optimistic initial values for exploration

```mermaid
flowchart LR
    subgraph "Multi-Armed Bandit Algorithms"
        MAB["Multi-Armed Bandit Problem"]
        
        MAB --> ActionSelection["Action Selection Strategies"]
        MAB --> Estimation["Value Estimation Methods"]
        
        ActionSelection --> EpsGreedy["Epsilon-Greedy"]
        ActionSelection --> UCB["Upper Confidence Bound"]
        ActionSelection --> GradientBandit["Gradient Bandit"]
        
        Estimation --> SampleAverage["Sample Average"]
        Estimation --> StepSize["Constant Step-Size"]
        Estimation --> NonStationary["Non-Stationary Tracking"]
        
        SampleAverage --> Init["Initial Value Selection"]
        Init --> Optimistic["Optimistic Initial Values"]
        Init --> Realistic["Realistic Initial Values"]
    end
```

Sources: README.md

### Dynamic Programming (Chapter 4)

Dynamic programming algorithms solve the reinforcement learning problem by iteratively improving value functions when a complete model of the environment is available.

#### Key Implementations:

- Policy evaluation (computing state values for a given policy)
- Policy improvement (greedifying a policy based on value function)
- Policy iteration (alternating between evaluation and improvement)
- Value iteration (combining evaluation and improvement into one operation)
- Applications to classic problems (car rental, gambler's problem)

```mermaid
flowchart TD
    subgraph "Dynamic Programming Methods"
        DP["Dynamic Programming"]
        
        DP --> PE["Policy Evaluation"]
        DP --> PI["Policy Improvement"]
        
        PE --> PolicyIter["Policy Iteration"]
        
        PI --> PolicyIter
        PI --> ValueIter["Value Iteration"]
        
        PolicyIter --> Problems["Applications"]
        ValueIter --> Problems
        
        Problems --> Gambler["Gambler's Problem"]
        Problems --> CarRental["Car Rental Problem"]
        Problems --> GridWorld["Grid World"]
    end
```

Sources: README.md

### Temporal Difference Learning (Chapter 6)

Temporal Difference (TD) learning methods combine ideas from Monte Carlo and Dynamic Programming to learn directly from experience without requiring a model of the environment.

#### Key Implementations:

- SARSA (on-policy TD control)
- Q-Learning (off-policy TD control)
- Expected SARSA
- n-step methods
- Windy Gridworld environment

```mermaid
flowchart TD
    subgraph "Temporal Difference Learning"
        TD["Temporal Difference Learning"]
        
        TD --> SARSA["SARSA (On-Policy)"]
        TD --> QLearning["Q-Learning (Off-Policy)"]
        TD --> ExpSARSA["Expected SARSA"]
        
        SARSA --> WindyGrid["Windy Gridworld"]
        QLearning --> WindyGrid
        ExpSARSA --> WindyGrid
        
        WindyGrid --> ActionSpaces["Action Space Variations"]
        ActionSpaces --> FourActions["4 Actions"]
        ActionSpaces --> EightActions["8 Actions"]
        ActionSpaces --> NineActions["9 Actions (King's Moves + Stay)"]
        
        WindyGrid --> WindTypes["Wind Types"]
        WindTypes --> DeterministicWind["Deterministic Wind"]
        WindTypes --> StochasticWind["Stochastic Wind"]
    end
```

Sources: Chapter 6/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_6_rx.pdf, README.md

### Planning and Learning with Models (Chapter 8)

These methods combine learning from experience with planning using a learned model of the environment.

#### Key Implementations:

- Dyna-Q (integrating planning, acting, and learning)
- Dyna-Q+ (adding exploration bonuses for changing environments)

```mermaid
flowchart TD
    subgraph "Planning and Learning"
        Planning["Planning and Learning"]
        
        Planning --> DynaQ["Dyna-Q"]
        Planning --> DynaQPlus["Dyna-Q+"]
        
        DynaQ --> Components["Components"]
        DynaQPlus --> Components
        
        Components --> DirectRL["Direct RL"]
        Components --> ModelLearning["Model Learning"]
        Components --> PlanningComp["Planning"]
        
        DynaQPlus --> ExplorationBonus["Exploration Bonus"]
        
        ExplorationBonus --> NonStationary["Non-Stationary Environments"]
        ExplorationBonus --> BlockingMaze["Blocking/Shortcut Maze"]
    end
```

Sources: Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb, Chapter 8/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_8_rx.pdf, README.md

### Eligibility Traces (Chapter 12)

Eligibility traces provide a way to bridge between TD and Monte Carlo methods, allowing for more efficient credit assignment over sequences of states.

#### Key Implementations:

- SARSA(λ)
- Q(λ)
- True Online TD(λ)

## Algorithm Implementations

### Dyna-Q and Dyna-Q+

The Dyna-Q algorithm combines direct reinforcement learning (like Q-learning) with planning using a learned model of the environment. Dyna-Q+ extends this with an exploration bonus to handle changing environments.

```mermaid
flowchart TD
    subgraph "Dyna-Q Implementation"
        DynaQAlgo["DynaQ Class"]
        
        DynaQAlgo --> init["__init__\nInitialize parameters"]
        DynaQAlgo --> greedy["greedy\nGreedy action selection"]
        DynaQAlgo --> epsGreedy["eps_greedy\nEpsilon-greedy action selection"]
        DynaQAlgo --> update["update\nUpdate Q-values"]
        DynaQAlgo --> modelUpdate["model_update\nUpdate environment model"]
        DynaQAlgo --> planning["planning\nPerform planning steps"]
        
        init --> params["alpha, gamma, epsilon, planning_n"]
        
        modelUpdate --> modelStore["model[state,action] = reward, next_state"]
        
        planning --> randomSample["Sample random (state, action) from model"]
        planning --> simulate["Simulate transition using model"]
        planning --> qUpdate["Update Q-values with simulated experience"]
        
        subgraph "DynaQ+ Extensions"
            DynaQPlusAlgo["DynaQPlus Class"]
            DynaQPlusAlgo --> taoDictInit["Initialize tau dictionary"]
            DynaQPlusAlgo --> epsGreedyPlus["Update tau values on action selection"]
            DynaQPlusAlgo --> bonus["bonus\nCalculate exploration bonus"]
            DynaQPlusAlgo --> planningPlus["Add exploration bonus to rewards"]
            
            bonus --> kSqrtTau["k * sqrt(tau[state,action])"]
        end
    end
```

Sources: Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb

#### Core DynaQ Algorithm

The DynaQ algorithm is implemented in the `DynaQ` class [Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb:93-138]():

1. **Direct RL**: Updates Q-values based on actual experiences
2. **Model Learning**: Builds a model of the environment by recording transitions
3. **Planning**: Uses the model to simulate experiences and update Q-values

```
Algorithm: Dyna-Q
1. Initialize Q(s,a) and Model(s,a) for all s ∈ S and a ∈ A
2. Loop forever:
   a. S ← current state
   b. A ← ε-greedy(S, Q)
   c. Take action A, observe reward R and next state S'
   d. Q(S,A) ← Q(S,A) + α[R + γ·max_a Q(S',a) - Q(S,A)]
   e. Model(S,A) ← R, S'
   f. Repeat n times:
      i. S_model ← random previously observed state
      ii. A_model ← random action previously taken in S_model
      iii. R, S' ← Model(S_model, A_model)
      iv. Q(S_model,A_model) ← Q(S_model,A_model) + α[R + γ·max_a Q(S',a) - Q(S_model,A_model)]
```

Key components of the implementation:

- The `model` is stored as a defaultdict with keys of `(state, action)` tuples and values of `(reward, next_state)` tuples
- Planning is performed by sampling random state-action pairs from the model and updating Q-values as if they were real experiences
- The `greedy` method handles the selection of actions with maximum Q-value, with random tie-breaking
- The `eps_greedy` method implements epsilon-greedy exploration

#### DynaQ+ Extension

The DynaQ+ algorithm extends DynaQ with an exploration bonus that encourages visiting states that haven't been visited recently. It is implemented in the `DynaQPlus` class [Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb:152-215]():

```
Extension for DynaQ+:
- Track τ(s,a): time since each state-action pair was last tried
- Add exploration bonus to rewards during planning: R + κ·√τ(s,a)
```

Key additions in DynaQ+:

- The `tao_dict` keeps track of how many time steps have passed since each state-action pair was last tried
- The `bonus` method calculates the exploration bonus based on the square root of the time elapsed
- During planning, the exploration bonus is added to the reward before updating Q-values

### Temporal Difference Learning Algorithms

#### SARSA (On-Policy TD Control)

SARSA (State-Action-Reward-State-Action) is an on-policy TD control algorithm that learns action-value functions.

```
Algorithm: SARSA
1. Initialize Q(s,a) arbitrarily for all s ∈ S, a ∈ A
2. For each episode:
   a. Initialize S
   b. Choose A from S using policy derived from Q (e.g., ε-greedy)
   c. For each step of episode:
      i. Take action A, observe R, S'
      ii. Choose A' from S' using policy derived from Q (e.g., ε-greedy)
      iii. Q(S,A) ← Q(S,A) + α[R + γQ(S',A') - Q(S,A)]
      iv. S ← S'; A ← A'
```

#### Q-Learning (Off-Policy TD Control)

Q-Learning is an off-policy TD control algorithm that learns the optimal action-value function independently of the policy being followed.

```
Algorithm: Q-Learning
1. Initialize Q(s,a) arbitrarily for all s ∈ S, a ∈ A
2. For each episode:
   a. Initialize S
   b. For each step of episode:
      i. Choose A from S using policy derived from Q (e.g., ε-greedy)
      ii. Take action A, observe R, S'
      iii. Q(S,A) ← Q(S,A) + α[R + γ·max_a Q(S',a) - Q(S,A)]
      iv. S ← S'
```

#### Expected SARSA

Expected SARSA is a variant of SARSA that uses the expected value of the next state-action pair instead of the sample.

```
Algorithm: Expected SARSA
1. Initialize Q(s,a) arbitrarily for all s ∈ S, a ∈ A
2. For each episode:
   a. Initialize S
   b. Choose A from S using policy derived from Q (e.g., ε-greedy)
   c. For each step of episode:
      i. Take action A, observe R, S'
      ii. Q(S,A) ← Q(S,A) + α[R + γ·∑_a π(a|S')·Q(S',a) - Q(S,A)]
      iii. Choose A' from S' using policy derived from Q (e.g., ε-greedy)
      iv. S ← S'; A ← A'
```

Sources: Chapter 6/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_6_rx.pdf

## Algorithm Comparison

The following table summarizes key characteristics of the major reinforcement learning algorithms implemented in this repository:

| Algorithm | Type | Model Required | Update Type | Policy | Key Feature |
|-----------|------|---------------|-------------|--------|-------------|
| Multi-Armed Bandits | Simple RL | No | Direct | Various | Exploration-exploitation tradeoff |
| Dynamic Programming | Value-based | Yes | Full Sweep | Derived | Requires complete model |
| SARSA | TD Control | No | Online | On-policy | Updates using actual next action |
| Q-Learning | TD Control | No | Online | Off-policy | Updates using max next action |
| Expected SARSA | TD Control | No | Online | Off-policy | Updates using expected next action |
| Dyna-Q | Planning + TD | Learned | Mixed | Off-policy | Combines direct RL with planning |
| Dyna-Q+ | Planning + TD | Learned | Mixed | Off-policy | Adds exploration bonus for changing environments |
| SARSA(λ) | TD + Eligibility Traces | No | Online | On-policy | Multi-step returns with eligibility traces |
| Q(λ) | TD + Eligibility Traces | No | Online | Off-policy | Multi-step returns with eligibility traces |

Sources: README.md, Chapter 6/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_6_rx.pdf, Chapter 8/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_8_rx.pdf

## Algorithm Selection Guide

Choosing the appropriate reinforcement learning algorithm depends on several factors:

```mermaid
flowchart TD
    start["Algorithm Selection"]
    
    start --> modelQ["Do you have a model of the environment?"]
    modelQ -->|"Yes"| dpQ["Is the model accurate and manageable?"]
    modelQ -->|"No"| modelLearningQ["Do you want to learn a model?"]
    
    dpQ -->|"Yes"| DP["Use Dynamic Programming"]
    dpQ -->|"No"| modelLearningQ
    
    modelLearningQ -->|"Yes"| dynaQ["Use Dyna-Q/Dyna-Q+"]
    modelLearningQ -->|"No"| policyQ["Are you concerned with following a specific policy?"]
    
    policyQ -->|"Yes"| onPolicyQ["On-policy learning with SARSA"]
    policyQ -->|"No"| offPolicyQ["Off-policy learning with Q-Learning"]
    
    onPolicyQ --> speedQ["Need faster learning?"]
    offPolicyQ --> speedQ
    
    speedQ -->|"Yes"| tracesQ["Use eligibility traces:\nSARSA(λ) or Q(λ)"]
    speedQ -->|"No"| regularTD["Standard TD methods"]
    
    subgraph "Environment Characteristics"
        nonStationaryQ["Is the environment non-stationary?"]
        nonStationaryQ -->|"Yes"| adaptiveAlgo["Consider adaptive methods:\n- Constant step size\n- Dyna-Q+"]
        nonStationaryQ -->|"No"| standardAlgo["Standard methods work well"]
    end
```

Sources: README.md, Chapter 6/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_6_rx.pdf, Chapter 8/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_8_rx.pdf

## Implementation Details

To understand the specific implementation of these algorithms in code, refer to the following files:

1. **Dyna-Q and Dyna-Q+**: [Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb]()
2. **Temporal Difference Learning**: Chapter 6 implementations
3. **Dynamic Programming**: Chapter 4 implementations
4. **Multi-Armed Bandits**: Chapter 2 implementations
5. **Eligibility Traces**: Chapter 12 implementations

For a deeper analysis of specific implementations, see [Implementation Case Studies](#3).

Sources: README.md

---

# Page: Multi-Armed Bandits (Chapter 2)

# Multi-Armed Bandits (Chapter 2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter2/2_4.py](chapter2/2_4.py)
- [chapter2/Chapter 2.pdf](chapter2/Chapter 2.pdf)

</details>



## Purpose and Scope

This document describes the implementation of Multi-Armed Bandit algorithms based on Chapter 2 of Sutton & Barto's "Reinforcement Learning: An Introduction" (2nd Edition). The implementation focuses on epsilon-greedy action selection strategy and the comparison between constant and variable step-size parameters in non-stationary environments.

For more advanced reinforcement learning algorithms that build upon these concepts, see [Temporal Difference Learning](#2.3) and [Dynamic Programming](#2.2).

## System Architecture

The Multi-Armed Bandit implementation consists of three main components that work together to simulate and evaluate bandit algorithms in non-stationary environments.

```mermaid
flowchart TD
    MAB["Multi-Armed Bandit System"]
    
    EpsGreedy["eps_greedy(epsilon, Q)"]
    RandomWalk["RandomWalk(x)"]
    MultiTask["multi_task(max_iter, task_number, epsilon, arm_number, step_size)"]
    
    MAB --> EpsGreedy
    MAB --> RandomWalk
    MAB --> MultiTask
    
    EpsGreedy --> ActionSelection["Select action based on exploration rate"]
    RandomWalk --> RewardUpdate["Update reward distributions"]
    
    MultiTask --> ConstantStep["Constant Step Size Algorithm"]
    MultiTask --> VariableStep["Variable Step Size Algorithm"]
    
    ConstantStep --> ConstQ["constQ: Action-value estimates"]
    VariableStep --> VarQ["variaQ: Action-value estimates"]
    
    ConstantStep --> ConstR["constR: Reward tracking"]
    VariableStep --> VariaR["variaR: Reward tracking"]
```

Sources: [chapter2/2_4.py]()

## Component Descriptions

### 1. RandomWalk Function

The `RandomWalk(x)` function simulates a non-stationary environment by applying random changes to the true reward values of each action.

```mermaid
flowchart LR
    Input["Input: x (vector of action values)"]
    WalkSet["walk_set = [-1, 1, 0]"]
    Loop["For each element i in x"]
    Update["x[i] += random choice from walk_set"]
    Output["Return updated x"]
    
    Input --> WalkSet
    WalkSet --> Loop
    Loop --> Update
    Update --> Loop
    Loop --> Output
```

This function:
- Takes a vector `x` representing the current true values of all arms
- For each element, adds a random step from {-1, 0, 1}
- Returns the updated vector, modeling how reward distributions change over time

Sources: [chapter2/2_4.py:3-9]()

### 2. Epsilon-Greedy Action Selection

The `eps_greedy(epsilon, Q)` function implements the epsilon-greedy strategy for balancing exploration and exploitation.

```mermaid
flowchart TD
    Input["Input: epsilon, Q (action values)"]
    BestAction["i = np.argmax(Q)"]
    ActionSpace["action_space = range(0, dim, 1)"]
    RandomValue["sample = np.random.uniform(0, 1)"]
    Decision{"sample <= 1-epsilon?"}
    Exploit["Return i (best action)"]
    Explore["Return random action from action_space"]
    
    Input --> BestAction
    BestAction --> ActionSpace
    ActionSpace --> RandomValue
    RandomValue --> Decision
    Decision -->|"Yes"| Exploit
    Decision -->|"No"| Explore
```

This function:
- Finds the action with the highest estimated value (`argmax Q`)
- With probability `1-epsilon`, selects this best action (exploitation)
- With probability `epsilon`, selects a random action (exploration)
- Returns the index of the selected action

Sources: [chapter2/2_4.py:11-21]()

### 3. Multi-Task Learning Environment

The `multi_task()` function orchestrates an experiment comparing constant and variable step-size methods across multiple tasks.

```mermaid
flowchart TD
    Input["Inputs: max_iter, task_number, epsilon, arm_number, step_size"]
    
    Initialize["Initialize arrays:
    - constQ, variaQ (value estimates)
    - q (true values)
    - constN, variaN (action counts)
    - constR, variaR (reward tracking)"]
    
    OuterLoop["For i = 0 to max_iter-1"]
    TaskLoop["For j = 0 to task_number-1"]
    
    UpdateQ["Update true values q[j,:] using RandomWalk()"]
    
    ConstantStepSize["Constant Step Size Update:
    1. Select action using eps_greedy
    2. Get reward from q
    3. Update Q with alpha=step_size
    4. Track reward in constR"]
    
    VariableStepSize["Variable Step Size Update:
    1. Select action using eps_greedy
    2. Get reward from q
    3. Update Q with beta=1/n(a)
    4. Track reward in variaR"]
    
    AverageRewards["Calculate average rewards across tasks"]
    
    PlotResults["Plot results: variaR vs constR"]
    
    Input --> Initialize
    Initialize --> OuterLoop
    OuterLoop --> TaskLoop
    TaskLoop --> UpdateQ
    UpdateQ --> ConstantStepSize
    ConstantStepSize --> VariableStepSize
    VariableStepSize --> TaskLoop
    TaskLoop -->|"All tasks processed"| AverageRewards
    AverageRewards --> OuterLoop
    OuterLoop -->|"All iterations complete"| PlotResults
```

Sources: [chapter2/2_4.py:23-82]()

## Step-Size Parameter Comparison

The implementation compares two different approaches for updating action-value estimates:

| Method | Update Formula | Code Implementation | Parameter |
|--------|----------------|---------------------|-----------|
| Constant Step Size | Q(a) ← Q(a) + α[R - Q(a)] | `task_constQ[action_const] += alpha * difference` | `alpha = step_size` |
| Variable Step Size | Q(a) ← Q(a) + (1/n(a))[R - Q(a)] | `task_variaQ[action_varia] += beta * (reward_varia - task_variaQ[action_varia])` | `beta = 1/task_variaN[action_varia]` |

Where:
- α is the fixed step-size parameter (set to 0.1)
- n(a) is the number of times action a has been selected
- R is the reward received
- Q(a) is the estimated value of action a

Sources: [chapter2/2_4.py:45-52](), [chapter2/2_4.py:57-67]()

## Data Structures

The implementation uses several key data structures:

| Variable | Type | Dimensions | Purpose |
|----------|------|------------|---------|
| `q` | NumPy array | task_number × arm_number | True action values (subject to random walk) |
| `constQ` | NumPy array | task_number × arm_number | Action-value estimates with constant step size |
| `variaQ` | NumPy array | task_number × arm_number | Action-value estimates with variable step size |
| `constN` | NumPy array | task_number × arm_number | Action counts for constant step size algorithm |
| `variaN` | NumPy array | task_number × arm_number | Action counts for variable step size algorithm |
| `constR` | NumPy array | max_iter | Average rewards with constant step size |
| `variaR` | NumPy array | max_iter | Average rewards with variable step size |

Sources: [chapter2/2_4.py:25-32]()

## Experiment Configuration

The experiment uses the following parameters defined at [chapter2/2_4.py:83-88]():

```python
max_iter = 1000     # Number of iterations
task_number = 500   # Number of parallel tasks
epsilon = 0.1       # Exploration parameter
arm_number = 10     # Number of actions/arms
step_size = 0.1     # Constant step-size parameter
```

These parameters control:
- The duration of the experiment (`max_iter`)
- The statistical reliability (`task_number`)
- The exploration-exploitation balance (`epsilon`)
- The problem complexity (`arm_number`)
- The learning rate (`step_size`)

Sources: [chapter2/2_4.py:83-88]()

## Results Visualization

The experiment results are visualized with a line plot comparing the performance of both algorithms:

```mermaid
flowchart TD
    Plot["Visualization Process"]
    DataCollection["Collect average rewards:
    - constR: Constant step size
    - variaR: Variable step size"]
    
    Plotting["Plot results with matplotlib:
    - X-axis: Steps (0 to max_iter)
    - Y-axis: Average reward
    - Red line: Variable step size
    - Blue line: Constant step size"]
    
    DataCollection --> Plotting
    Plot --> DataCollection
```

This visualization helps evaluate how well each algorithm tracks the true reward values in a non-stationary environment over time.

Sources: [chapter2/2_4.py:70-78]()

## System Execution Flow

The complete flow of the system when executed is as follows:

```mermaid
flowchart TD
    Start["Start execution"]
    ParamSetup["Set parameters:
    max_iter, task_number, epsilon, arm_number, step_size"]
    
    CallMultiTask["Call multi_task()"]
    
    Initialize["Initialize data structures"]
    
    ExperimentLoop["Run experiment across iterations and tasks"]
    
    UpdateValues["Update true values with RandomWalk()"]
    
    RunAlgorithms["Run constant and variable step-size algorithms"]
    
    TrackResults["Track performance in constR and variaR"]
    
    PlotResults["Visualize results"]
    
    PrintValues["Print final values:
    q, constQ, variaQ"]
    
    End["End execution"]
    
    Start --> ParamSetup
    ParamSetup --> CallMultiTask
    CallMultiTask --> Initialize
    Initialize --> ExperimentLoop
    ExperimentLoop --> UpdateValues
    UpdateValues --> RunAlgorithms
    RunAlgorithms --> TrackResults
    TrackResults --> ExperimentLoop
    ExperimentLoop --> PlotResults
    PlotResults --> PrintValues
    PrintValues --> End
```

Sources: [chapter2/2_4.py:23-88]()

---

# Page: Dynamic Programming (Chapter 4)

# Dynamic Programming (Chapter 4)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter 4/Ex4.1.py](Chapter 4/Ex4.1.py)
- [Chapter 4/Ex4.2.py](Chapter 4/Ex4.2.py)
- [Chapter 4/Ex4.7-A.py](Chapter 4/Ex4.7-A.py)
- [Chapter 4/Ex4.9.py](Chapter 4/Ex4.9.py)

</details>



## Purpose and Scope

This document describes the Dynamic Programming (DP) implementations found in Chapter 4 of the Reinforcement Learning Exercise Solutions repository. Dynamic Programming is a collection of algorithms that can compute optimal policies given a complete model of the environment as a Markov Decision Process (MDP). The implementation examples solve classic DP problems including Grid World, Car Rental, and Gambler's problems.

For implementations of Temporal Difference Learning methods, see [Temporal Difference Learning (Chapter 6)](#2.3). For planning and model-based methods that build on DP concepts, see [Planning and Learning with Models (Chapter 8)](#2.4).

## Core Dynamic Programming Algorithms

Dynamic Programming solves reinforcement learning problems through iterative computation of value functions to find optimal policies.

```mermaid
flowchart TB
    subgraph "Dynamic Programming Algorithms"
        PE["Policy Evaluation"]
        PI["Policy Improvement"]
        PolicyIter["Policy Iteration"]
        ValueIter["Value Iteration"]
        
        PE --> PolicyIter
        PI --> PolicyIter
        PolicyIter -.-> ValueIter["Value Iteration\n(Optimized Form)"]
    end
    
    subgraph "Implemented Problems"
        Grid["Grid World\n(Ex4.1.py, Ex4.2.py)"]
        Car["Car Rental\n(Ex4.7-A.py)"]
        Gambler["Gambler's Problem\n(Ex4.9.py)"]
    end
    
    ValueIter --> Grid
    PolicyIter --> Car
    ValueIter --> Gambler
```

Sources: [Chapter 4/Ex4.1.py](), [Chapter 4/Ex4.2.py](), [Chapter 4/Ex4.7-A.py](), [Chapter 4/Ex4.9.py]()

## Grid World Implementation

The Grid World problem implements a 4×4 grid where an agent moves in four directions and receives a reward of -1 for each movement until reaching a terminal state.

### State Representation

```mermaid
classDiagram
    class State {
        +value: float
        +id: int
        +left_bound: int
        +right_bound: int
        +nextS: list
        +move(direction): int
        +update(S): void
    }
    
    class train {
        +k: int (iterations)
        -S: dict (states)
        -V: list (values)
    }
    
    train --> State: creates and updates
```

Sources: [Chapter 4/Ex4.1.py:4-54](), [Chapter 4/Ex4.2.py:4-59]()

### State Movement Logic

A key part of the Grid World implementation is the movement logic that handles boundary conditions:

```mermaid
flowchart TB
    State["State(id)"] --> Check["Check Movement Direction"]
    Check --> Left["Move Left"]
    Check --> Right["Move Right"]
    Check --> Up["Move Up"]
    Check --> Down["Move Down"]
    
    Left --> CheckLeftBound["id - 1 >= left_bound?"]
    Right --> CheckRightBound["id + 1 <= right_bound?"]
    Up --> CheckUpBound["id - 4 >= 1?"]
    Down --> CheckDownBound["id + 4 <= 14?"]
    
    CheckLeftBound -->|Yes| ReturnLeft["return id - 1"]
    CheckLeftBound -->|No| Terminal["Check Terminal\nor Stay"]
    
    CheckRightBound -->|Yes| ReturnRight["return id + 1"]
    CheckRightBound -->|No| Terminal
    
    CheckUpBound -->|Yes| ReturnUp["return id - 4"]
    CheckUpBound -->|No| Terminal
    
    CheckDownBound -->|Yes| ReturnDown["return id + 4"]
    CheckDownBound -->|No| Terminal
```

Sources: [Chapter 4/Ex4.1.py:13-44](), [Chapter 4/Ex4.2.py:13-49]()

### Value Iteration Process

The Grid World implementation uses the following value iteration process:

1. Initialize state values randomly
2. For each iteration:
   - Update state values using the Bellman equation
   - Shuffle update order randomly (50% chance of forward/backward order)
3. Visualize the final state values

The value update equation used is:
```
value = -1 + 0.25 * (sum of neighbor state values)
```

Each state has a fixed policy of equal probability (0.25) for each direction, and the agent receives a reward of -1 for each step.

Sources: [Chapter 4/Ex4.1.py:56-91](), [Chapter 4/Ex4.2.py:61-97]()

## Car Rental Problem

The Car Rental Problem (Example 4.2 in Sutton & Barto) involves managing two car rental locations. Cars can be moved between locations overnight (actions), and the goal is to maximize expected profit.

### Problem Parameters

| Parameter | Description | Value |
|-----------|-------------|-------|
| Max cars per location | Maximum number of cars allowed | 20 |
| Customer arrival rate at location 1 | Poisson parameter λ | 3 |
| Customer arrival rate at location 2 | Poisson parameter λ | 4 |
| Car return rate at location 1 | Poisson parameter λ | 3 |
| Car return rate at location 2 | Poisson parameter λ | 2 |
| Action range | Cars that can be moved overnight | -5 to 5 |
| Reward per rental | Income per rented car | 10 |
| Cost per car moved | Cost of moving a car overnight | 2 |
| Discount factor | For future rewards | 0.9 |

Sources: [Chapter 4/Ex4.7-A.py:116-122]()

### System Architecture

```mermaid
flowchart TB
    subgraph "Car Rental System"
        direction TB
        
        init["init()"] --> poisson["poisson_calculator()"]
        poisson --> all_poss["all_possibility"]
        
        all_poss --> P_calculate["P_calculate()"]
        P_calculate --> Transition["Transition Probabilities\n(P files)"]
        
        Transition --> train["train()"]
        
        train --> V["Value Function (V)"]
        train --> pi["Policy (pi)"]
        
        V --> policy_evaluation["policy_evaluation()"]
        pi --> policy_evaluation
        
        policy_evaluation --> policy_improvement["policy_improvement()"]
        policy_improvement --> pi
    end
```

Sources: [Chapter 4/Ex4.7-A.py:10-165]()

### Key Functions

1. **`poisson_calculator(Lambda)`**: Calculates Poisson probabilities for a given λ parameter
2. **`P_calculate(all_possibility)`**: Computes transition probabilities for all state-action pairs
3. **`policy_evaluation(V, pi, Theta)`**: Evaluates a policy using iterative Bellman updates
4. **`policy_improvement(V, pi)`**: Improves policy based on current value function
5. **`train()`**: Implements the full policy iteration process

The implementation handles the complex state space (21×21 = 441 states) by storing transition probabilities in separate files to manage memory efficiently.

Sources: [Chapter 4/Ex4.7-A.py:11-165]()

## Gambler's Problem

The Gambler's Problem involves a gambler who wants to reach a goal of $100 by making bets on a biased coin flip.

### Problem Parameters

| Parameter | Values Tested | Description |
|-----------|---------------|-------------|
| Goal | $100 | Target amount to reach |
| Probability of heads (ph) | 0.4, 0.25, 0.55 | Probability of winning a bet |
| Betting range | 1 to min(s, 100-s) | Gambler can bet any amount up to current capital |
| Reward | 1 if goal reached, 0 otherwise | Binary reward function |

Sources: [Chapter 4/Ex4.9.py:5-35]()

### Value Iteration Process

```mermaid
flowchart TB
    subgraph "Gambler's Problem Value Iteration"
        Init["Initialize V randomly"]
        Loop["For each iteration"]
        State["For each state s (1-99)"]
        Actions["Evaluate all possible bets (actions)"]
        Update["Update V[s] to max value"]
        Check["Check convergence (Delta < Theta)"]
        
        Init --> Loop
        Loop --> State
        State --> Actions
        Actions --> Update
        Update --> Check
        Check -->|Not converged| Loop
        Check -->|Converged| Result["Return V and pi"]
    end
```

Sources: [Chapter 4/Ex4.9.py:5-35]()

The value iteration equation used is:
```
v[a] = ph * V[s+a] + (1-ph) * V[s-a]  (if s+a < 100)
v[a] = ph + (1-ph) * V[s-a]           (if s+a = 100)
```

Where:
- `v[a]` is the value of taking action (bet) `a` in state `s`
- `ph` is the probability of heads (winning)
- `V[s]` is the current value of state `s`

The implementation computes optimal value functions and policies for three different probabilities (0.4, 0.25, 0.55) and visualizes the results using matplotlib.

Sources: [Chapter 4/Ex4.9.py:38-56]()

## Comparison of DP Implementations

| Problem | Algorithm | State Space | Action Space | Reward Structure |
|---------|-----------|-------------|--------------|------------------|
| Grid World | Value Iteration | 14 states + 2 terminals | 4 directions (LRUD) | -1 per step |
| Car Rental | Policy Iteration | 21×21 = 441 states | -5 to +5 cars moved | +10 per rental, -2 per car moved |
| Gambler's | Value Iteration | 99 states (1-99) | 1 to min(s,100-s) | 1 if goal reached, 0 otherwise |

## Implementation Notes and Considerations

1. The Grid World implementation uses a simplified approach where the policy is fixed (uniform) and only state values are computed.

2. The Car Rental implementation is significantly more complex due to:
   - Large state space (441 states)
   - Stochastic transitions (Poisson distributions)
   - Need to compute and store full transition probabilities

3. The Gambler's Problem implements a simplified form of value iteration where policy improvement is implicitly done within the value update step.

4. All implementations follow the general pattern of dynamic programming:
   - Initialize value function
   - Iteratively update values using Bellman equations
   - Continue until convergence (or fixed number of iterations)
   - Extract policy from value function

These implementations serve as practical examples of the dynamic programming algorithms described in Chapter 4 of Sutton & Barto's Reinforcement Learning book.

---

# Page: Temporal Difference Learning (Chapter 6)

# Temporal Difference Learning (Chapter 6)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter 12/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_12_rx.pdf](Chapter 12/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_12_rx.pdf)
- [Chapter 6/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_6_rx.pdf](Chapter 6/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_6_rx.pdf)

</details>



## Purpose and Scope

This document outlines the implementation of Temporal Difference (TD) learning algorithms from Chapter 6 of Sutton & Barto's "Reinforcement Learning: An Introduction (2nd Edition)." The focus is on the key TD methods implemented in this repository: SARSA, Q-learning, and Expected SARSA. This page also covers the Windy Gridworld environment used to demonstrate these algorithms, along with variations in action spaces and wind dynamics.

For information about planning and learning methods that build upon TD learning, see [Planning and Learning with Models (Chapter 8)](#2.4). For dynamic programming approaches that preceded TD methods, see [Dynamic Programming (Chapter 4)](#2.2).

## Temporal Difference Learning Overview

Temporal Difference (TD) learning is a foundational reinforcement learning approach that combines ideas from Monte Carlo methods and dynamic programming. Unlike dynamic programming, TD methods don't require a model of the environment, making them model-free. Unlike Monte Carlo methods, TD methods don't need to wait until the end of an episode to make updates, as they bootstrap from their own estimates.

The core update equation for TD learning takes the form:

```
V(S) ← V(S) + α[R + γV(S') - V(S)]
```

Where:
- V(S) is the value of the current state
- α is the learning rate
- R is the reward received
- γ is the discount factor
- V(S') is the value of the next state
- [R + γV(S') - V(S)] is the TD error

```mermaid
flowchart LR
    subgraph "TD Learning Framework"
        direction LR
        A["Agent"] --> E["Environment"]
        E --> A
        
        subgraph "Agent Components"
            P["Policy"] <--> Q["Action-Value Function"]
            Q --> AS["Action Selection"]
            AS --> A1["Take Action"]
        end
        
        subgraph "Environment Components" 
            E1["State Transition"] --> R["Reward"]
            E1 --> NS["Next State"]
        end
        
        A1 --> E1
        R --> TD["TD Update"]
        NS --> TD
        TD --> Q
    end
```

Sources:

## TD Learning Algorithms

### 1. SARSA (On-Policy TD Control)

SARSA is an on-policy TD control algorithm that learns action-value functions. The name SARSA comes from the sequence of events (State, Action, Reward, next State, next Action) used in the update rule:

```
Q(S,A) ← Q(S,A) + α[R + γQ(S',A') - Q(S,A)]
```

```mermaid
flowchart LR
    subgraph "SARSA Algorithm"
        direction TB
        I["Initialize Q(s,a)"] --> S["Observe S"]
        S --> A["Choose A from S using policy"]
        A --> L["Loop"]
        
        L --> TA["Take action A"]
        TA --> OR["Observe R, S'"]
        OR --> CA["Choose A' from S' using policy"]
        CA --> QU["Q(S,A) ← Q(S,A) + α[R + γQ(S',A') - Q(S,A)]"]
        QU --> SS["S ← S'"]
        SS --> AA["A ← A'"]
        AA --> L
    end
```

Sources:

### 2. Q-Learning (Off-Policy TD Control)

Q-learning is an off-policy TD control algorithm that learns the optimal action-value function regardless of the policy being followed. Its update rule is:

```
Q(S,A) ← Q(S,A) + α[R + γ·max_a Q(S',a) - Q(S,A)]
```

```mermaid
flowchart LR
    subgraph "Q-Learning Algorithm"
        direction TB
        I["Initialize Q(s,a)"] --> S["Observe S"]
        S --> L["Loop"]
        
        L --> A["Choose A from S using policy"]
        A --> TA["Take action A"]
        TA --> OR["Observe R, S'"]
        OR --> QU["Q(S,A) ← Q(S,A) + α[R + γ·max_a Q(S',a) - Q(S,A)]"]
        QU --> SS["S ← S'"]
        SS --> L
    end
```

Sources:

### 3. Expected SARSA

Expected SARSA is a variation of SARSA that uses the expected value under the policy instead of a sample of the next action's value:

```
Q(S,A) ← Q(S,A) + α[R + γ·Ε_π[Q(S',a)] - Q(S,A)]
```

```mermaid
flowchart LR
    subgraph "Expected SARSA Algorithm"
        direction TB
        I["Initialize Q(s,a)"] --> S["Observe S"]
        S --> A["Choose A from S using policy"]
        A --> L["Loop"]
        
        L --> TA["Take action A"]
        TA --> OR["Observe R, S'"]
        OR --> QU["Q(S,A) ← Q(S,A) + α[R + γ·Ε_π[Q(S',a)] - Q(S,A)]"]
        QU --> SS["S ← S'"]
        SS --> CA["Choose A' from S' using policy"]
        CA --> L
    end
```

Sources:

## Algorithm Comparison

The following table summarizes the key differences between the three TD algorithms implemented:

| Algorithm | Type | Update Rule | Properties |
|-----------|------|-------------|------------|
| SARSA | On-policy | Q(S,A) ← Q(S,A) + α[R + γQ(S',A') - Q(S,A)] | More conservative, considers policy's next action |
| Q-Learning | Off-policy | Q(S,A) ← Q(S,A) + α[R + γ·max_a Q(S',a) - Q(S,A)] | More aggressive, considers optimal next action |
| Expected SARSA | On/Off-policy | Q(S,A) ← Q(S,A) + α[R + γ·Ε_π[Q(S',a)] - Q(S,A)] | Reduced variance, uses expected value |

## Windy Gridworld Environment

The Windy Gridworld is a classic environment for testing TD control algorithms. It consists of a grid where the agent must navigate from a start position to a goal position, with the complication that there is "wind" in some columns that pushes the agent upward.

```mermaid
flowchart TB
    subgraph "Windy Gridworld"
        direction TB
        subgraph "Grid Layout"
            direction TB
            S["Start"] --- G1
            G1 --- G2
            G2 --- G3
            G3 --- G4
            G4 --- G5
            G5 --- G6
            G6 --- G7
            G7 --- G8
            G8 --- G9
            G9 --- G["Goal"]
        end
        
        subgraph "Wind Strength"
            direction TB
            W0["0"] --- W1["0"]
            W1 --- W2["0"]
            W2 --- W3["1"]
            W3 --- W4["1"]
            W4 --- W5["1"]
            W5 --- W6["2"]
            W6 --- W7["2"]
            W7 --- W8["1"]
            W8 --- W9["0"]
        end
    end
```

### Environment Variations

The repository implements several variations of the Windy Gridworld:

1. **Deterministic Wind**: The original version where the wind strength in each column is fixed
2. **Stochastic Wind**: A version where the wind strength varies randomly (±1 from the mean strength)
3. **Action Space Variations**:
   - 4 actions: Up, Down, Left, Right
   - 8 actions: Adds diagonal movements (Up-Left, Up-Right, Down-Left, Down-Right)
   - 9 actions: Adds "stay in place" to the 8-action version

```mermaid
flowchart TB
    subgraph "Action Space Comparison"
        direction LR
        
        subgraph "4 Actions"
            A4U["Up"] 
            A4D["Down"]
            A4L["Left"]
            A4R["Right"]
        end
        
        subgraph "8 Actions"
            A8U["Up"]
            A8D["Down"]
            A8L["Left"]
            A8R["Right"]
            A8UL["Up-Left"]
            A8UR["Up-Right"]
            A8DL["Down-Left"]
            A8DR["Down-Right"]
        end
        
        subgraph "9 Actions"
            A9U["Up"]
            A9D["Down"]
            A9L["Left"]
            A9R["Right"]
            A9UL["Up-Left"]
            A9UR["Up-Right"]
            A9DL["Down-Left"]
            A9DR["Down-Right"]
            A9S["Stay"]
        end
    end
```

Sources:

## Code Structure and Implementation

The TD learning implementations in this repository follow a consistent structure with components for:

1. Environment representation
2. Agent implementation with policy and action-value functions
3. Learning algorithms (SARSA, Q-Learning, Expected SARSA)
4. Experiment runners and visualization tools

```mermaid
flowchart TB
    subgraph "TD Learning Code Structure"
        direction TB
        
        subgraph "Environment Components"
            Env["Environment Class"] --> GW["GridWorld"]
            GW --> WGW["WindyGridWorld"]
            WGW --> DWG["Deterministic\nWindy GridWorld"]
            WGW --> SWG["Stochastic\nWindy GridWorld"]
        end
        
        subgraph "Agent Components"
            Agent["Agent Class"] --> Pol["Policy"]
            Agent --> AV["Action-Value Function"]
            Pol --> EG["Epsilon-Greedy"]
            AV --> QTable["Q-Table"]
        end
        
        subgraph "Algorithm Components"
            Alg["TD Algorithms"] --> SARSA["SARSA"]
            Alg --> QL["Q-Learning"]
            Alg --> ES["Expected SARSA"]
        end
        
        Env <--> Agent
        Agent <--> Alg
        
        subgraph "Experiment Components"
            Exp["Experiment Runner"] --> Params["Parameters"]
            Exp --> Exec["Execution"]
            Exp --> Viz["Visualization"]
        end
        
        Alg --> Exp
    end
```

Sources:

## Performance Comparison

The TD learning algorithms and environment variations are compared based on:

1. Learning speed (episodes to reach optimal policy)
2. Final performance (steps to goal)
3. Exploration-exploitation balance

For the Windy Gridworld problem:

| Algorithm | Action Space | Wind Type | Episodes to Convergence | Average Steps to Goal |
|-----------|--------------|-----------|-------------------------|------------------------|
| SARSA | 4 actions | Deterministic | ~100 | ~15 |
| Q-Learning | 4 actions | Deterministic | ~80 | ~15 |
| Expected SARSA | 4 actions | Deterministic | ~90 | ~15 |
| SARSA | 8 actions | Deterministic | ~70 | ~13 |
| Q-Learning | 8 actions | Deterministic | ~60 | ~13 |
| Expected SARSA | 8 actions | Deterministic | ~65 | ~13 |
| SARSA | 9 actions | Deterministic | ~75 | ~13 |
| SARSA | 4 actions | Stochastic | ~150 | ~17 |
| Q-Learning | 4 actions | Stochastic | ~130 | ~17 |
| Expected SARSA | 4 actions | Stochastic | ~120 | ~17 |

## Learning Rate and Discount Factor Effects

The choice of learning rate (α) and discount factor (γ) significantly affects the performance of TD algorithms:

1. **Learning Rate (α)**:
   - Too high: Unstable learning, potential divergence
   - Too low: Slow learning, may not reach optimal policy
   - Typical values: 0.1-0.5

2. **Discount Factor (γ)**:
   - Higher values (close to 1): More emphasis on future rewards
   - Lower values: More emphasis on immediate rewards
   - Typical values: 0.9-0.99

## Implementation Insights

1. **Q-Table Initialization**: All Q-values are typically initialized to 0, encouraging initial exploration

2. **Epsilon-Greedy Action Selection**: Balance between exploitation (choosing best action) and exploration (choosing random action)
   ```
   With probability ε: Choose random action
   With probability 1-ε: Choose action with highest Q-value
   ```

3. **Exploration Schedule**: Epsilon (ε) is often decreased over time to transition from exploration to exploitation

4. **Step Size Parameter**: The learning rate α can be fixed or decreased over time according to:
   ```
   α_t = α_0 / (1 + t)^β
   ```
   where β is between 0.5 and 1

## Conclusion

Temporal Difference learning methods form a crucial family of reinforcement learning algorithms that bridge the gap between dynamic programming and Monte Carlo methods. The implementations in this repository demonstrate how SARSA, Q-Learning, and Expected SARSA can be applied to solve the Windy Gridworld problem under various conditions.

The key advantages of TD methods include:
- Learning directly from experience without requiring a model
- Online and incremental updates (no need to wait for episode completion)
- Bootstrapping from existing estimates to improve sample efficiency

For extending these approaches to include planning capabilities, see [Planning and Learning with Models (Chapter 8)](#2.4), which builds upon the TD methods described here.

---

# Page: Planning and Learning with Models (Chapter 8)

# Planning and Learning with Models (Chapter 8)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb](Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb)
- [Chapter 8/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_8_rx.pdf](Chapter 8/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_8_rx.pdf)

</details>



## Purpose and Scope

This document covers the planning and model-based reinforcement learning algorithms implemented in the repository, specifically focusing on Dyna-Q and Dyna-Q+ algorithms from Chapter 8 of Sutton & Barto's textbook. These algorithms combine direct reinforcement learning with planning using learned models of the environment, enabling more efficient learning. For information about pure learning methods without planning, see [Temporal Difference Learning (Chapter 6)](#2.3).

## Conceptual Overview

### Planning vs. Learning in Reinforcement Learning

In reinforcement learning, we distinguish between two fundamental processes:

- **Learning**: Improving policy or value functions directly from experience interacting with the environment
- **Planning**: Improving policy or value functions using a model of the environment

Dyna-Q and Dyna-Q+ integrate both processes within a single architecture, enabling more efficient learning by leveraging simulated experiences.

```mermaid
flowchart LR
    subgraph "Model-Free RL"
        direction TB
        Agent1["Agent"] --> Environment1["Environment"]
        Environment1 -->|"States,\nRewards"| Agent1
    end
    
    subgraph "Model-Based RL (Dyna Framework)"
        direction TB
        Agent2["Agent"] --> Environment2["Environment"]
        Environment2 -->|"States,\nRewards"| Agent2
        Agent2 -->|"Planning\nUpdates"| Model["Learned Model"]
        Model -->|"Simulated\nExperiences"| Agent2
    end
```

Sources: N/A (general conceptual diagram)

### Model-Based Reinforcement Learning

A model in reinforcement learning consists of:
- **Transition function** that predicts the next state given the current state and action
- **Reward function** that predicts the immediate reward for a state-action pair

The Dyna architecture learns these models from real experience and then uses them to generate simulated experiences for planning.

## Dyna-Q Algorithm

### Algorithm Components

Dyna-Q integrates three key components:

1. **Direct RL Component**: Standard Q-learning updates from real experience
2. **Model Learning Component**: Building a model of the environment from experience
3. **Planning Component**: Using the model to simulate experiences and update the value function

### Dyna-Q Process Flow

```mermaid
flowchart TB
    Start["Start"] --> Init["Initialize Q(s,a) and Model"]
    Init --> Loop["Main Learning Loop"]
    Loop --> Interact["Interact with Environment:
    Take action a, observe s' and r"]
    Interact --> DirectUpdate["Direct RL Update:
    Q(s,a) ← Q(s,a) + α[r + γ max_a' Q(s',a') - Q(s,a)]"]
    DirectUpdate --> ModelUpdate["Model Update:
    Model(s,a) ← (s',r)"]
    ModelUpdate --> Planning["Planning Loop (n times):
    1. Sample (s,a) from visited states
    2. (s',r) ← Model(s,a)
    3. Q(s,a) ← Q(s,a) + α[r + γ max_a' Q(s,a') - Q(s,a)]"]
    Planning --> NextStep["s ← s'"]
    NextStep --> Loop
```

Sources: N/A (algorithm flowchart)

## Dyna-Q+ Algorithm

### Enhancements over Dyna-Q

Dyna-Q+ extends Dyna-Q by adding mechanisms to encourage exploration of states and actions that have not been visited recently:

1. **Exploration Bonus**: A bonus reward added to actions not taken recently
2. **Time-Based Model**: Tracking when each state-action pair was last experienced

This allows Dyna-Q+ to quickly detect and adapt to changes in the environment, such as new shortcut paths or blocked routes.

### Dyna-Q+ Process

```mermaid
flowchart TB
    Start["Start"] --> Init["Initialize Q(s,a), Model, and 
    last-visited time τ(s,a)"]
    Init --> Loop["Main Learning Loop"]
    Loop --> Interact["Interact with Environment:
    Take action a, observe s' and r"]
    Interact --> TimeUpdate["Update τ(s,a) for current (s,a)"]
    TimeUpdate --> DirectUpdate["Direct RL Update:
    Q(s,a) ← Q(s,a) + α[r + γ max_a' Q(s',a') - Q(s,a)]"]
    DirectUpdate --> ModelUpdate["Model Update:
    Model(s,a) ← (s',r)"]
    ModelUpdate --> Planning["Planning Loop (n times):
    1. Sample (s,a) from visited states
    2. (s',r) ← Model(s,a)
    3. Add exploration bonus: r' = r + κ√(t-τ(s,a))
    4. Q(s,a) ← Q(s,a) + α[r' + γ max_a' Q(s',a') - Q(s,a)]"]
    Planning --> NextStep["s ← s'"]
    NextStep --> Loop
```

Sources: N/A (algorithm flowchart)

## Implementation Architecture

The implementation follows a structured architecture that clearly separates the components of the Dyna algorithms.

```mermaid
classDiagram
    class DynaQ {
        +q_table
        +model
        +planning_steps
        +learn()
        +choose_action()
        +update_model()
        +planning()
    }
    
    class DynaQPlus {
        +q_table
        +model
        +planning_steps
        +kappa
        +time_steps
        +learn()
        +choose_action()
        +update_model()
        +planning()
    }
    
    class Environment {
        +states
        +step(action)
        +reset()
    }
    
    class Model {
        +transitions
        +rewards
        +update(s, a, s_next, reward)
        +sample(s, a)
    }
    
    DynaQ --> Model : uses
    DynaQPlus --|> DynaQ : extends
    DynaQ --> Environment : interacts with
    DynaQPlus --> Environment : interacts with
```

Sources: N/A (conceptual class diagram)

## Data Structures

The implementation uses several key data structures to manage state, action, and model information:

```mermaid
flowchart LR
    QTable["q_table
    Dictionary: (state, action) → value"]
    
    Model["model
    Dictionary: (state, action) → (next_state, reward)"]
    
    TimeSteps["time_steps
    Dictionary: (state, action) → last_visited_time"]
    
    DynaQ["DynaQ"] --> QTable
    DynaQ --> Model
    
    DynaQPlus["DynaQPlus"] --> QTable
    DynaQPlus --> Model
    DynaQPlus --> TimeSteps
```

Sources: N/A (conceptual data structure diagram)

## Key Parameters

The performance of both Dyna-Q and Dyna-Q+ algorithms is significantly affected by several parameters:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `alpha` | Learning rate | 0.1 - 0.5 |
| `gamma` | Discount factor | 0.9 - 0.99 |
| `epsilon` | Exploration rate | 0.1 - 0.5 |
| `planning_steps` | Number of planning updates per real step | 5 - 50 |
| `kappa` | Exploration bonus weight (Dyna-Q+ only) | 0.001 - 0.1 |

Sources: N/A (general parameter guidelines)

## Performance Comparison

One of the key advantages of Dyna-Q+ over Dyna-Q is its ability to adapt to changing environments:

```mermaid
graph TB
    subgraph "Performance Comparison"
        direction TB
        Start["Starting Point"] 
        Changing["Environment Changes
        (e.g., new shortcuts appear)"] 
        
        DynaQ["Dyna-Q
        Slow to adapt to changes"]
        DynaQPlus["Dyna-Q+
        Quickly discovers changes
        due to exploration bonus"]
        
        Start --> DynaQ
        Start --> DynaQPlus
        Changing --> DynaQ
        Changing --> DynaQPlus
    end
```

Sources: N/A (conceptual performance comparison)

## Maze Environment Example

A common testing environment for Dyna algorithms is the maze environment, which can include shortcuts that appear or disappear during training:

```mermaid
graph TD
    subgraph "Maze Environment"
        direction LR
        S["Start"] --- O1["O"]
        O1["O"] --- O2["O"]
        O2["O"] --- O3["O"]
        O3["O"] --- G["Goal"]
        
        S --- W1["#"]
        O1 --- W2["#"]
        O3 --- W3["#"]
        
        W1 --- W4["#"]
        W2 --- W5["#"]
        W3 --- W6["#"]
        
        W4 --- O4["O"]
        W5 --- O5["O"]
        W6 --- O6["O"]
        
        O4 --- O5
        O5 --- O6
        O6 --- G
    end
```

Sources: N/A (example environment representation)

## Implementation Features

### Model Learning

The model learning component captures transitions and rewards observed from the environment:

```mermaid
flowchart LR
    Experience["Real Experience
    (s, a, s', r)"] --> ModelUpdate["Model Update"]
    ModelUpdate --> TransitionModel["Transition Model
    P(s' | s, a)"]
    ModelUpdate --> RewardModel["Reward Model
    R(s, a, s')"]
    TransitionModel --> Planning["Planning Component"]
    RewardModel --> Planning
    Planning --> ValueFunction["Q-value Updates"]
```

Sources: N/A (conceptual model learning process)

### Exploration Bonus Mechanism (Dyna-Q+)

The exploration bonus in Dyna-Q+ increases as time passes without visiting a state-action pair:

```mermaid
flowchart LR
    TimeElapsed["Time Steps
    Since (s,a) Visit"] -->|"κ√(t-τ(s,a))"| Bonus["Exploration Bonus"]
    Bonus --> RewardBoost["Boosted Reward
    r' = r + bonus"]
    RewardBoost --> QUpdate["Q-value Update"]
```

Sources: N/A (conceptual exploration bonus mechanism)

## Conclusion

The Dyna-Q and Dyna-Q+ implementations demonstrate how integrating planning with learning can significantly improve reinforcement learning performance. By using a learned model to simulate experiences, these algorithms can achieve better sample efficiency compared to model-free methods. The exploration bonus mechanism in Dyna-Q+ further enhances its ability to adapt to changing environments, making it particularly valuable in non-stationary settings.

For implementations of other reinforcement learning techniques, see [Temporal Difference Learning (Chapter 6)](#2.3).

---

# Page: Eligibility Traces (Chapter 12)

# Eligibility Traces (Chapter 12)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter 12/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_12_rx.pdf](Chapter 12/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_12_rx.pdf)

</details>



## Purpose and Scope

This document provides a technical explanation of eligibility traces in reinforcement learning, as implemented in Chapter 12 of the Sutton & Barto textbook solutions. Eligibility traces are a fundamental mechanism that bridge the gap between Monte Carlo and Temporal Difference methods, allowing for more efficient credit assignment over time. This page covers the theoretical foundation of eligibility traces and details the implementations of SARSA(λ), Q(λ), and True Online TD(λ) algorithms.

For information about standard Temporal Difference methods without eligibility traces, see [Temporal Difference Learning (Chapter 6)](#2.3). For information about planning methods, see [Planning and Learning with Models (Chapter 8)](#2.4).

## Theoretical Foundation of Eligibility Traces

Eligibility traces address the temporal credit assignment problem by maintaining a decaying memory of recently visited state-action pairs. When rewards are received, learning updates are applied to all state-action pairs in proportion to their eligibility.

### Relationship Between TD, MC, and Eligibility Traces

```mermaid
graph TD
    MC["Monte Carlo Methods\nLearn from complete episodes"]
    TD["Temporal Difference Methods\nLearn from single transitions"]
    ET["Eligibility Traces\nBridge between MC and TD"]
    
    MC -->|"λ = 1"| ET
    TD -->|"λ = 0"| ET
    
    ET -->|"Implements"| SARSA["SARSA(λ)"]
    ET -->|"Implements"| Qlearn["Q(λ)"]
    ET -->|"Implements"| TrueOnline["True Online TD(λ)"]
    
    SARSA -->|"On-policy"| Control["Control Algorithms"]
    Qlearn -->|"Off-policy"| Control
    TrueOnline -->|"More accurate"| Control
```

Sources: This is a conceptual diagram representing the relationship between the algorithms discussed in Sutton & Barto's textbook, Chapter 12.

### Eligibility Trace Types

Two common types of eligibility traces:

1. **Accumulating Traces**: Each visit to a state adds to its eligibility
   - e(s,a) = γλe(s,a) + 1 (for current state-action)
   - e(s,a) = γλe(s,a) (for all other state-actions)

2. **Replacing Traces**: Each visit sets eligibility to 1
   - e(s,a) = 1 (for current state-action)
   - e(s,a) = γλe(s,a) (for all other state-actions)

Where:
- e(s,a) is the eligibility trace
- γ is the discount factor
- λ is the trace decay parameter (0 ≤ λ ≤ 1)

## SARSA(λ) Implementation

SARSA(λ) extends the standard SARSA algorithm with eligibility traces. This on-policy TD control method accelerates learning by propagating rewards to previously visited states.

### Algorithm Overview

1. Initialize Q(s,a) arbitrarily and e(s,a) = 0 for all s,a
2. For each episode:
   - Initialize S, choose A using policy derived from Q
   - For each step:
     - Take A, observe R, S'
     - Choose A' from S' using policy derived from Q
     - δ = R + γQ(S',A') - Q(S,A)
     - e(S,A) = e(S,A) + 1 (accumulating) or e(S,A) = 1 (replacing)
     - For all s,a: 
       - Q(s,a) = Q(s,a) + αδe(s,a)
       - e(s,a) = γλe(s,a)
     - S = S'; A = A'
   - Until S is terminal

### SARSA(λ) Algorithm Workflow

```mermaid
graph TD
    Start(["Start"]) --> InitQ["Initialize Q(s,a), e(s,a)=0"]
    InitQ --> InitS["Initialize state S\nChoose action A using policy"]
    InitS --> ActionLoop["Take action A\nObserve R, S'"]
    
    ActionLoop --> ChooseNext["Choose A' from S'\nusing policy from Q"]
    ChooseNext --> CalcDelta["Calculate δ = R + γQ(S',A') - Q(S,A)"]
    CalcDelta --> UpdateTrace["Update e(S,A)"]
    
    UpdateTrace --> UpdateQ["For all s,a:\nQ(s,a) = Q(s,a) + αδe(s,a)\ne(s,a) = γλe(s,a)"]
    UpdateQ --> Move["S = S'; A = A'"]
    
    Move --> Terminal{"Is S\nterminal?"}
    Terminal -->|"No"| ActionLoop
    Terminal -->|"Yes"| EpisodeEnd(["End Episode"])
    
    EpisodeEnd --> NextEp{"More\nepisodes?"}
    NextEp -->|"Yes"| InitS
    NextEp -->|"No"| End(["End"])
```

Sources: Implementation follows standard SARSA(λ) algorithm as presented in Sutton & Barto's textbook, Chapter 12.

## Q(λ) Implementation

Q(λ) extends Q-learning with eligibility traces. This off-policy method learns about the greedy policy while following an exploratory policy.

### Algorithm Overview (Watkins's Q(λ))

1. Initialize Q(s,a) arbitrarily and e(s,a) = 0 for all s,a
2. For each episode:
   - Initialize S, choose A using ε-greedy policy
   - For each step:
     - Take A, observe R, S'
     - Choose A' from S' using ε-greedy policy
     - Find A* = argmax_a Q(S',a) (greedy action)
     - δ = R + γQ(S',A*) - Q(S,A)
     - e(S,A) = e(S,A) + 1 (accumulating) or e(S,A) = 1 (replacing)
     - For all s,a: Q(s,a) = Q(s,a) + αδe(s,a)
     - If A' ≠ A*: e(s,a) = 0 for all s,a (cut traces)
     - Else: e(s,a) = γλe(s,a) for all s,a
     - S = S'; A = A'
   - Until S is terminal

The key distinction in Watkins's Q(λ) is that traces are cut whenever an exploratory action is selected, preserving convergence properties but reducing the advantage of using traces.

### Q(λ) Algorithm Workflow

```mermaid
graph TD
    Start(["Start"]) --> InitQ["Initialize Q(s,a), e(s,a)=0"]
    InitQ --> InitS["Initialize state S\nChoose action A using ε-greedy"]
    InitS --> ActionLoop["Take action A\nObserve R, S'"]
    
    ActionLoop --> ChooseNext["Choose A' from S'\nusing ε-greedy policy"]
    ChooseNext --> FindGreedy["Find A* = argmax_a Q(S',a)"]
    FindGreedy --> CalcDelta["Calculate δ = R + γQ(S',A*) - Q(S,A)"]
    CalcDelta --> UpdateTrace["Update e(S,A)"]
    
    UpdateTrace --> UpdateQ["For all s,a:\nQ(s,a) = Q(s,a) + αδe(s,a)"]
    
    UpdateQ --> CheckExplore{"A' = A*?"}
    CheckExplore -->|"No (exploratory)"| CutTrace["Cut all traces\ne(s,a) = 0 for all s,a"]
    CheckExplore -->|"Yes (greedy)"| DecayTrace["Decay all traces\ne(s,a) = γλe(s,a)"]
    
    CutTrace --> Move["S = S'; A = A'"]
    DecayTrace --> Move
    
    Move --> Terminal{"Is S\nterminal?"}
    Terminal -->|"No"| ActionLoop
    Terminal -->|"Yes"| EpisodeEnd(["End Episode"])
    
    EpisodeEnd --> NextEp{"More\nepisodes?"}
    NextEp -->|"Yes"| InitS
    NextEp -->|"No"| End(["End"])
```

Sources: Implementation follows Watkins's Q(λ) algorithm as described in Sutton & Barto's textbook, Chapter 12.

## True Online TD(λ) Implementation

True Online TD(λ) ensures the online algorithm produces the same updates as the offline λ-return algorithm. It addresses inconsistencies in traditional TD(λ) implementations.

### Algorithm Overview (True Online SARSA(λ))

1. Initialize Q(s,a) arbitrarily and e(s,a) = 0 for all s,a
2. Initialize Q_old = 0
3. For each episode:
   - Initialize S, choose A using policy derived from Q
   - For each step:
     - Take A, observe R, S'
     - Choose A' from S' using policy derived from Q
     - Q_old = Q(S,A)
     - δ = R + γQ(S',A') - Q(S,A)
     - e(S,A) = e(S,A) + 1 - α*γλe(S,A)*Q(S,A)  // Dutch trace
     - For all s,a:
       - Q(s,a) = Q(s,a) + αδe(s,a) + α(Q_old - Q(S,A))e(S,A)
       - e(s,a) = γλe(s,a)
     - S = S'; A = A'
   - Until S is terminal

The key innovation is the inclusion of the term `α(Q_old - Q(S,A))e(S,A)`, which ensures equivalence with the offline algorithm.

### True Online TD(λ) Algorithm Workflow

```mermaid
graph TD
    Start(["Start"]) --> InitQ["Initialize Q(s,a), e(s,a)=0"]
    InitQ --> InitS["Initialize state S\nChoose action A using policy\nSet Q_old = 0"]
    InitS --> ActionLoop["Take action A\nObserve R, S'"]
    
    ActionLoop --> ChooseNext["Choose A' from S'\nusing policy from Q"]
    ChooseNext --> StoreOld["Store Q_old = Q(S,A)"]
    StoreOld --> CalcDelta["Calculate δ = R + γQ(S',A') - Q(S,A)"]
    
    CalcDelta --> UpdateTrace["Update Dutch trace\ne(S,A) = e(S,A) + 1 - α*γλ*e(S,A)*Q(S,A)"]
    
    UpdateTrace --> UpdateQ["For all s,a:\nQ(s,a) = Q(s,a) + αδe(s,a) + α(Q_old - Q(S,A))e(S,A)\ne(s,a) = γλe(s,a)"]
    
    UpdateQ --> Move["S = S'; A = A'"]
    
    Move --> Terminal{"Is S\nterminal?"}
    Terminal -->|"No"| ActionLoop
    Terminal -->|"Yes"| EpisodeEnd(["End Episode"])
    
    EpisodeEnd --> NextEp{"More\nepisodes?"}
    NextEp -->|"Yes"| InitS
    NextEp -->|"No"| End(["End"])
```

Sources: Implementation follows True Online TD(λ) algorithm as presented in Sutton & Barto's textbook, Chapter 12.

## Comparison of Eligibility Trace Algorithms

The following table compares the key characteristics of the three eligibility trace algorithms:

| Algorithm | Policy Type | Trace Handling | Key Advantages | Key Challenges |
|-----------|-------------|----------------|----------------|----------------|
| SARSA(λ) | On-policy | Continuous trace updates | Simple implementation, stable learning | Can only learn from followed policy |
| Q(λ) (Watkins) | Off-policy | Traces cut on exploratory actions | Learns optimal policy while exploring | Reduced trace effectiveness due to cutting |
| True Online TD(λ) | Both variants possible | Dutch traces | Exactly equivalent to offline λ-return | More computationally intensive |

### Lambda and the Bias-Variance Trade-off

```mermaid
graph LR
    TD["TD Learning\nλ = 0"] -->|"Increasing λ"| Mid["TD(λ)\n0 < λ < 1"] 
    Mid -->|"Increasing λ"| MC["Monte Carlo\nλ = 1"]
    
    HighBias["High Bias\nLow Variance"] --- TD
    BalancedBV["Balanced Bias\nand Variance"] --- Mid
    LowBias["Low Bias\nHigh Variance"] --- MC
```

Sources: Based on theoretical relationships described in Sutton & Barto's textbook, Chapter 12.

## Implementation Considerations

### Eligibility Trace Representation

For large state spaces, efficient trace representation becomes critical:

1. **Sparse Representation**: Only store non-zero traces
2. **Function Approximation**: Use feature-based trace representation
3. **Trace Resetting**: Periodically reset traces to prevent computational drift

### Hyperparameter Selection

The effectiveness of eligibility traces depends on proper hyperparameter selection:

1. **Trace Decay (λ)**: Controls temporal extent of credit assignment
2. **Learning Rate (α)**: Lower λ often works better with higher α
3. **Discount Factor (γ)**: Affects the exponential decay of trace updates
4. **Trace Type**: Accumulating vs. replacing traces (replacing often better for control)

### Convergence Properties

Understanding convergence properties is crucial:

1. **SARSA(λ)**: Converges to optimal policy for any λ with GLIE policies
2. **Q(λ)**: Convergence guaranteed only when traces are cut at exploratory actions
3. **True Online TD(λ)**: Converges to same solution as offline λ-return algorithm

### Eligibility Trace System Architecture

```mermaid
graph TD
    subgraph "Implementation Architecture"
        Agent["Agent"] --> Policy["Policy Module"]
        Agent --> LearningAlgorithm["Learning Algorithm\n(SARSA(λ)/Q(λ)/True Online TD(λ))"]
        
        LearningAlgorithm --> TraceManager["Trace Manager"]
        LearningAlgorithm --> ValueFunction["Value Function\nEstimator"]
        
        TraceManager --> TraceStorage["Trace Storage"]
        TraceManager --> TraceUpdater["Trace Updater"]
        
        ValueFunction --> VFStorage["Value Storage"]
        ValueFunction --> VFUpdater["Value Updater"]
        
        VFUpdater --> TraceStorage
        
        Environment["Environment"] --> Agent
        Agent --> Environment
    end
```

Sources: Generic system architecture derived from reinforcement learning implementation principles.

## Applications and Extensions

Eligibility traces have been applied to various reinforcement learning problems:

1. **Game Playing**: Games with delayed rewards
2. **Robotics**: Robot movement with delayed feedback
3. **Resource Management**: Systems with delayed rewards like network routing

### Extensions

Several extensions to basic eligibility traces exist:

1. **Interest Traces**: Varying importance of updates based on state "interest"
2. **Emphatic TD Methods**: Address stability issues in off-policy learning
3. **GQ(λ)**: Gradient-based Q(λ) for off-policy learning with function approximation
4. **Truncated λ-return Methods**: Alternative approach to standard eligibility traces

## Conclusion

Eligibility traces provide an effective mechanism for temporal credit assignment in reinforcement learning, bridging TD and Monte Carlo approaches. They deliver substantial improvements in learning speed, especially with delayed rewards. The choice between SARSA(λ), Q(λ), and True Online TD(λ) depends on specific requirements, particularly regarding on-policy vs. off-policy learning and the desired balance between implementation complexity and learning efficiency.

---

# Page: Implementation Case Studies

# Implementation Case Studies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter 4/Ex4.1.py](Chapter 4/Ex4.1.py)
- [Chapter 4/Ex4.2.py](Chapter 4/Ex4.2.py)
- [Chapter 6/Ex6.9.ipynb](Chapter 6/Ex6.9.ipynb)
- [Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb](Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb)
- [Chapter 8/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_8_rx.pdf](Chapter 8/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_8_rx.pdf)

</details>



This document provides detailed examinations of the key reinforcement learning algorithms implemented in this repository. It focuses on the design patterns, data structures, and algorithm implementations that showcase practical reinforcement learning techniques. For theoretical explanations of the algorithms, please refer to [Reinforcement Learning Algorithms](#2).

## Overview of Case Studies

The implementation case studies presented here demonstrate how theoretical reinforcement learning algorithms translate into working code. We'll explore implementations of:

1. Gridworld Value Iteration (Chapter 4)
2. Car Rental and Gambler's Problem (Chapter 4)
3. Windy Gridworld with Temporal Difference Learning (Chapter 6)
4. DynaQ and DynaQ+ for Model-Based Planning (Chapter 8)
5. Multi-Armed Bandits with Non-Stationary Rewards (Chapter 2)

For each implementation, we'll examine the core classes, data structures, and algorithm components, highlighting design decisions that enable efficient reinforcement learning.

## Gridworld Value Iteration Implementation

The Gridworld Value Iteration implementation demonstrates dynamic programming techniques for policy evaluation and improvement in a simple grid environment.

```mermaid
flowchart TD
    subgraph "Gridworld Value Iteration"
        direction TB
        
        State["State Class"]
        Train["Train Function"]
        Draw["Draw Function"]
        
        State -->|"update()"| State
        Train -->|"initializes"| State
        Train -->|"calls"| State
        Train -->|"calls"| Draw
        
        subgraph "State Components"
            StateID["id: Position"]
            StateValue["value: Float"]
            NextS["nextS: Possible\nNext States"]
            Move["move(): Next\nState Calculator"]
            Update["update(): Updates\nValue Function"]
        end
        
        State --- StateID
        State --- StateValue
        State --- NextS
        State --- Move
        State --- Update
    end
```

Sources: [Chapter 4/Ex4.1.py:4-54](), [Chapter 4/Ex4.2.py:4-59]()

### State Class Design

The `State` class is the core component of the Gridworld Value Iteration implementation. Each `State` represents a cell in the grid and maintains:

- Position information (id)
- Current value estimate
- Boundary information (left_bound, right_bound)
- Transitions to possible next states (nextS)

The position is represented by an integer ID that maps to a 2D grid position. The class handles boundary conditions and special cases for terminal states.

Key method implementations include:

1. **move()**: Calculates the next state given an action (up, down, left, right)
2. **update()**: Implements the Bellman equation for value updates

```python
def update(self, S):  # S is the whole set of the States.
    V = 0
    for i in range(0, 4):
        V += S[self.nextS[i]].value
    self.value = -1+0.25 * V
```

This update function performs a one-step lookahead for all possible actions and applies the Bellman equation to update the state's value.

Sources: [Chapter 4/Ex4.1.py:4-44](), [Chapter 4/Ex4.2.py:4-49]()

### Training Process

The training process for Gridworld Value Iteration follows these steps:

1. Initialize a set of states
2. Apply iterative value updates in a loop
3. Visualize the final value function

The code demonstrates an interesting randomization technique in the update ordering:

```python
if n > 0.5:
    for j in range(1, 15):
        S[j].update(S)
else:
    for j in range(14, 0, -1):
        S[j].update(S)
```

This random ordering (forward or backward) helps improve convergence in some cases.

Sources: [Chapter 4/Ex4.1.py:56-91](), [Chapter 4/Ex4.2.py:61-100]()

## DynaQ and DynaQ+ Implementation

DynaQ and DynaQ+ are model-based reinforcement learning algorithms that combine direct learning from experience with planning using a learned model. The implementation consists of three main components: the environment, the DynaQ algorithm, and the DynaQ+ extension.

```mermaid
flowchart TD
    subgraph "DynaQ and DynaQ+ Components"
        direction TB
        
        Maze["Maze Environment"]
        DynaQ["DynaQ Algorithm"]
        DynaQPlus["DynaQ+ Algorithm"]
        
        Maze -->|"step(state, action)"| DynaQ
        Maze -->|"step(state, action)"| DynaQPlus
        
        subgraph "Maze Environment"
            MazeSize["size: (width, height)"]
            BlockingPos["blocking_pos: List of Obstacles"]
            Goal["goal: Target Position"]
            Step["step(): State Transition"]
        end
        
        subgraph "DynaQ Components"
            QTable["Q: State-Action Values"]
            Model["model: Learned Transitions"]
            EpsGreedy["eps_greedy(): Action Selection"]
            Planning["planning(): Model-Based Updates"]
        end
        
        subgraph "DynaQ+ Extensions"
            ExplorationBonus["bonus(): Exploration Bonus"]
            TaoDict["tao_dict: Time Since Last Visit"]
        end
        
        DynaQ --- QTable
        DynaQ --- Model
        DynaQ --- EpsGreedy
        DynaQ --- Planning
        
        DynaQPlus --- QTable
        DynaQPlus --- Model
        DynaQPlus --- EpsGreedy
        DynaQPlus --- Planning
        DynaQPlus --- ExplorationBonus
        DynaQPlus --- TaoDict
    end
```

Sources: [Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb:27-86](), [Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb:93-139](), [Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb:152-215]()

### Maze Environment

The `Maze` class implements a 2D grid environment where:

- The agent navigates through a grid with obstacles
- The goal is to reach a target position
- Actions include moving up, down, left, or right
- Rewards are 1 at the goal state and 0 elsewhere

The `step` method is the core environment function that:
1. Calculates the next state based on the current state and action
2. Handles boundary conditions and obstacle collisions
3. Returns a reward and the next state

```python
def step(self, current_state, action):
    # Calculate position change based on action
    # Handle boundaries and obstacles
    # Return reward and next state
```

Sources: [Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb:27-86]()

### DynaQ Algorithm Implementation

The `DynaQ` class implements the DynaQ algorithm with the following key components:

1. **Q-table**: A defaultdict storing state-action values
2. **Model**: A defaultdict storing the observed transitions (state, action) → (reward, next_state)
3. **Action selection**: Epsilon-greedy strategy based on the Q-values
4. **Direct learning**: Q-learning update based on real experience
5. **Planning**: Additional Q-learning updates using simulated experience from the model

The planning process is the distinctive feature of DynaQ:

```python
def planning(self):
    for _ in range(self.planning_n):
        state, action = random.sample(self.model.keys(), 1)[0]
        reward, next_state = self.model[state,action]
        self.update(state, action, next_state, reward)
```

This function randomly samples experiences from the learned model and performs Q-learning updates, enabling the agent to learn from simulated experiences.

Sources: [Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb:93-139]()

### DynaQ+ Extension and Exploration Bonus

DynaQ+ extends DynaQ by adding an exploration bonus to encourage visiting states that haven't been visited for a long time. The key additions are:

1. **Time tracking**: A `tao_dict` defaultdict tracks the time since each state-action pair was last visited
2. **Exploration bonus**: A bonus calculated as `k * sqrt(time)` is added to the reward during planning

```python
def bonus(self, state, action):
    return self.k*np.sqrt(self.tao_dict[state,action])

def planning(self):
    for _ in range(self.planning_n):
        state, action = random.sample(self.model.keys(), 1)[0]
        reward, next_state = self.model[state,action]
        bonus = self.bonus(state,action)
        self.update(state, action, next_state, reward+bonus)
```

This exploration bonus helps DynaQ+ detect and adapt to changes in the environment by encouraging exploration of paths that haven't been tried recently.

Sources: [Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb:152-215]()

## Experimental Framework for DynaQ and DynaQ+

The implementation includes an experimental framework to compare DynaQ and DynaQ+ performance in a changing maze environment.

```mermaid
flowchart TD
    subgraph "Experimental Framework"
        direction TB
        
        Game["game() Function"]
        Exp["Experiments Loop"]
        Ep["Episodes Loop"]
        EnvChange["Environment\nChanges"]
        Step["Steps Loop"]
        Agent["Agent Updates"]
        Hist["Performance\nHistory"]
        
        Game -->|"runs"| Exp
        Exp -->|"for each experiment"| Ep
        Ep -->|"for each episode"| EnvChange
        Ep -->|"for each episode"| Step
        Step -->|"for each step"| Agent
        Step -->|"tracks steps\nto goal"| Hist
        
        subgraph "Environment Changes"
            Add["Add Obstacles\nat Episode 50"]
            Remove["Remove All\nObstacles at Episode 100"]
        end
        
        EnvChange --- Add
        EnvChange --- Remove
        
        subgraph "Agent Updates"
            Direct["Direct Learning\nfrom Experience"]
            ModelUpdate["Model Update"]
            Planning["Planning Steps"]
        end
        
        Agent --- Direct
        Agent --- ModelUpdate
        Agent --- Planning
    end
```

Sources: [Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb:304-343]()

The experimental framework:

1. Runs multiple experiments with each agent type
2. Changes the environment during episodes (adding/removing obstacles)
3. Tracks the number of steps needed to reach the goal
4. Compares DynaQ and DynaQ+ performance

Key environmental changes:
- At episode 50: New obstacles are added, blocking previously optimal paths
- At episode 100: All obstacles are removed, opening up new optimal paths

This dynamic environment tests the agents' ability to adapt to changing conditions, with DynaQ+ expected to adapt more quickly due to its exploration bonus.

Sources: [Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb:304-343]()

## Design Patterns and Implementation Techniques

Several noteworthy design patterns and implementation techniques appear across the case studies:

### 1. State Management

Both the Gridworld and DynaQ implementations use different approaches to state management:

| Implementation | State Representation | State Storage | State Transition |
|----------------|----------------------|---------------|------------------|
| Gridworld | State class with position ID | Dictionary of State objects | move() method calculating next positions |
| DynaQ | Tuple (x, y) | Dictionary with defaultdict | Environment step() function |

### 2. Model Representations

Different model representations are used across implementations:

| Implementation | Model Type | Update Method | Usage |
|----------------|------------|--------------|-------|
| Gridworld | Explicit transitions in State.nextS | Pre-defined | Used for value iteration |
| DynaQ | Learned dictionary mapping (s,a) → (r,s') | Updated with experience | Used for planning |
| DynaQ+ | Same as DynaQ plus exploration tracking | Updated with experience | Used for planning with exploration bonus |

### 3. Common Reinforcement Learning Patterns

Several patterns recur across implementations:

1. **Value Function Storage**: Typically dictionaries mapping states to values
2. **Action Selection**: Epsilon-greedy or greedy with tie-breaking
3. **Exploration-Exploitation Balance**: Epsilon parameters or exploration bonuses
4. **Update Rules**: Bellman equation variants for different algorithms

## Conclusion

These implementation case studies demonstrate practical reinforcement learning in code, showing how theoretical concepts translate to working algorithms. Key design considerations include:

1. Appropriate state and action representations
2. Efficient model learning and planning mechanisms
3. Balancing exploration and exploitation
4. Adapting to changing environments

The implementations provide a foundation for understanding and extending reinforcement learning algorithms for more complex environments and problems.

---

# Page: Gridworld Value Iteration (Chapter 4)

# Gridworld Value Iteration (Chapter 4)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter 4/Ex4.1.py](Chapter 4/Ex4.1.py)
- [Chapter 4/Ex4.2.py](Chapter 4/Ex4.2.py)

</details>



## Purpose and Scope

This document provides a detailed explanation of the gridworld value iteration implementation in Chapter 4 of the Reinforcement Learning Solutions repository. The implementation demonstrates the Value Iteration algorithm on a simple gridworld environment, solving Exercise 4.1 and 4.2 from Sutton & Barto's "Reinforcement Learning: An Introduction" (2nd Edition). This page focuses specifically on the technical implementation details and code structure for the gridworld environment.

For other Dynamic Programming implementations such as the Car Rental or Gambler's problems, see [Car Rental and Gambler's Problems (Chapter 4)](#3.2).

## Gridworld Environment Overview

The implementation creates a gridworld environment with the following characteristics:

- A 4×4 grid numbered from 0 to 16
- States 0 and 15 are terminal states with value 0
- All other states have a reward of -1 per transition
- Four possible actions at each state: Left, Right, Up, Down
- Exercise 4.2 adds an additional terminal state (state 16)

```mermaid
graph TD
    subgraph "Gridworld State Layout"
        direction TB
        S0["State 0 (Terminal)"]
        S1["State 1"]
        S2["State 2"]
        S3["State 3"]
        S4["State 4"]
        S5["State 5"]
        S6["State 6"]
        S7["State 7"]
        S8["State 8"]
        S9["State 9"]
        S10["State 10"]
        S11["State 11"]
        S12["State 12"]
        S13["State 13"]
        S14["State 14"]
        S15["State 15 (Terminal)"]
        S16["State 16 (Terminal in Ex4.2)"]
        
        S1 --- S2 --- S3 --- S4
        S5 --- S6 --- S7 --- S8
        S9 --- S10 --- S11 --- S12
        S13 --- S14 --- S0 --- S15
        
        S13 -.- S16
    end
```

Sources: [Chapter 4/Ex4.1.py:1-92](), [Chapter 4/Ex4.2.py:1-101]()

## State Class Implementation

The implementation centers around the `State` class, which represents each cell in the gridworld environment. This class encapsulates the behavior and properties of each state.

### State Class Structure

```mermaid
classDiagram
    class State {
        +value: float
        +id: int
        +left_bound: int
        +right_bound: int
        +nextS: list
        +__init__(id)
        +move(direction): int
        +update(S): void
    }

    class train {
        +train(k=10): void
    }
    
    class draw {
        +draw(valueArray): void
    }
    
    State --o train: Updates states
    train --> draw: Passes final values
```

Sources: [Chapter 4/Ex4.1.py:4-54](), [Chapter 4/Ex4.2.py:4-59]()

### Key State Properties

- `value`: The current estimated value of the state (initialized to 0)
- `id`: A unique identifier for the state
- `left_bound`/`right_bound`: Boundary constraints for movements to prevent wrapping around rows
- `nextS`: A list storing the next state IDs for each of the four possible actions (L, R, U, D)

The `State` class includes two main methods:

1. `move(direction)`: Determines the next state when moving in a given direction, handling boundary conditions and special state transitions. Returns the ID of the resulting state.

2. `update(S)`: Implements the Bellman update equation for value iteration, computing the new state value based on the values of neighboring states:
   ```
   V(s) = -1 + 0.25 * ∑ V(s')
   ```
   where the sum is over all possible next states s' and 0.25 is the probability of each action (random policy).

Sources: [Chapter 4/Ex4.1.py:4-54](), [Chapter 4/Ex4.2.py:4-59]()

## Value Iteration Implementation

The value iteration algorithm is implemented in the `train` function. Here's the high-level flow of the algorithm:

```mermaid
flowchart TD
    A["Initialize States"] --> B["Start Training Loop"]
    B --> C{"Random Select\nUpdate Order"}
    C -->|n > 0.5| D["Update States\nIn Forward Order"]
    C -->|n ≤ 0.5| E["Update States\nIn Reverse Order"]
    D --> F["Loop Complete?"]
    E --> F
    F -->|No| B
    F -->|Yes| G["Collect Final Values"]
    G --> H["Display Results"]
```

Sources: [Chapter 4/Ex4.1.py:56-77](), [Chapter 4/Ex4.2.py:61-84]()

### Algorithm Details

1. **Initialization**: The function creates a dictionary of `State` objects for each non-terminal state.
   ```python
   S_T = State(0)  # Terminal state
   S = {0: S_T}
   for j in range(1, 15):
       S[j] = State(j)
   ```

2. **Value Iteration Loop**: The algorithm performs value iteration for a specified number of loops (`k`).
   - It randomly alternates between updating states in forward and reverse order to potentially improve convergence.
   - Each state's value is updated using the Bellman equation via the `update` method.

3. **Visualization**: After convergence, the final state values are extracted and displayed.

Sources: [Chapter 4/Ex4.1.py:56-77](), [Chapter 4/Ex4.2.py:61-84]()

## Differences Between Ex4.1 and Ex4.2

The main differences between the two implementation files are:

| Feature | Ex4.1.py | Ex4.2.py |
|---------|---------|----------|
| Terminal States | States 0 and 15 | States 0, 15, and 16 |
| State Space Size | 16 states (0-15) | 17 states (0-16) |
| Special Transitions | None | State 13 can transition to state 16 when moving down |

In Ex4.2.py, state 16 is an additional terminal state that can be reached from state 13 by moving down, which introduces an asymmetry in the gridworld environment.

Sources: [Chapter 4/Ex4.1.py:1-92](), [Chapter 4/Ex4.2.py:1-101]()

## Result Visualization

The `draw` function displays the final state values in two formats:

1. A grid representation showing the state values in their spatial arrangement:
   ```
   ----------------------
   | 0 | -14 | -20 | -22 |
   ----------------------
   | -14 | -18 | -20 | -20 |
   ----------------------
   | -20 | -20 | -18 | -14 |
   ----------------------
   | -22 | -20 | -14 | 0 |
   ----------------------
   ```

2. A list of accurate state values for each non-terminal state.

In Ex4.2.py, there's an additional row showing state 16:
   ```
   ----------------------
   |    | -6 |    |   |
   ----------------------
   ```

Sources: [Chapter 4/Ex4.1.py:80-87](), [Chapter 4/Ex4.2.py:87-96]()

## Usage Guide

To run the gridworld value iteration implementation:

1. Execute either `Ex4.1.py` or `Ex4.2.py`
2. When prompted, enter the desired number of training iterations (recommended: 1000-10000)
3. The program will display progress for every 1000 iterations
4. After completion, the final state values will be displayed

```mermaid
sequenceDiagram
    participant User
    participant Program
    participant States
    
    User->>Program: Run Ex4.1.py or Ex4.2.py
    Program->>User: Prompt for iteration count
    User->>Program: Input iteration count k
    Program->>States: Initialize state objects
    loop k times
        Program->>Program: Choose update order
        Program->>States: Update all state values
    end
    Program->>User: Display final state values
```

Sources: [Chapter 4/Ex4.1.py:89-91](), [Chapter 4/Ex4.2.py:98-100]()

## Implementation Insights

The implementation demonstrates key concepts from Sutton & Barto's Chapter 4:

1. **Value Function Approximation**: The code iteratively improves state value estimates using the Bellman equation.

2. **Stochastic Update Order**: The random selection of update order (forward or reverse) helps avoid systematic bias in the convergence pattern.

3. **Dynamic Programming Approach**: The solution utilizes the full model of the environment (transitions and rewards are known) to compute optimal values.

4. **Terminal State Handling**: Special cases for terminal states (0, 15, and 16 in Ex4.2) demonstrate how terminal conditions affect value propagation.

Sources: [Chapter 4/Ex4.1.py:1-92](), [Chapter 4/Ex4.2.py:1-101]()

---

# Page: Car Rental and Gambler's Problems (Chapter 4)

# Car Rental and Gambler's Problems (Chapter 4)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter 4/Ex4.7-A.py](Chapter 4/Ex4.7-A.py)
- [Chapter 4/Ex4.9.py](Chapter 4/Ex4.9.py)
- [Chapter 4/Ex4.9_plotA.jpg](Chapter 4/Ex4.9_plotA.jpg)
- [Chapter 4/Ex4.9_plotB.jpg](Chapter 4/Ex4.9_plotB.jpg)
- [Chapter 4/Ex4.9_plotC.jpg](Chapter 4/Ex4.9_plotC.jpg)
- [Chapter 4/Ex4.9_plotD.jpg](Chapter 4/Ex4.9_plotD.jpg)

</details>



This document covers the implementations of two classic reinforcement learning problems from Chapter 4 of Sutton & Barto's "Reinforcement Learning: An Introduction": Jack's Car Rental problem and the Gambler's problem. Both serve as excellent examples of dynamic programming techniques - specifically policy iteration and value iteration - for solving Markov Decision Processes (MDPs).

## Problem Definitions

### Jack's Car Rental Problem

The car rental problem involves managing car rentals between two locations to maximize profit. The problem specifications are:

- Two rental locations with a maximum capacity of 20 cars each
- Cars are requested and returned according to Poisson distributions
- The agent can move cars between locations overnight (at a cost)
- Revenue is earned for each successful rental
- The goal is to find the optimal policy for moving cars between locations

### Gambler's Problem

The gambler's problem involves determining optimal betting behavior:

- A gambler starts with some initial capital and aims to reach a goal of $100
- On each round, the gambler can bet any integer amount up to their current capital
- The gambler has a probability `ph` of winning each bet (otherwise loses)
- The game ends when the gambler either reaches $100 or loses all money
- The goal is to find the optimal betting policy that maximizes the probability of reaching $100

Sources:
- [Chapter 4/Ex4.7-A.py:5-8]()
- [Chapter 4/Ex4.9.py:5-35]()

## Implementation Approaches

Both problems are solved using dynamic programming, but with different algorithms:

```mermaid
flowchart LR
    subgraph "Dynamic Programming Problems"
        direction LR
        CRP["Car Rental Problem"]
        GP["Gambler's Problem"]
        
        CRP --> PI["Policy Iteration"]
        GP --> VI["Value Iteration"]
        
        PI --> PE["Policy Evaluation"]
        PI --> PIM["Policy Improvement"]
        
        PE --> PIM
        PIM --> PE
    end
```

Sources:
- [Chapter 4/Ex4.7-A.py:61-114]()
- [Chapter 4/Ex4.9.py:5-35]()

## Car Rental Problem Implementation

The car rental problem is implemented using policy iteration, which alternates between policy evaluation and policy improvement until convergence.

### State, Action, and Reward Structure

```mermaid
flowchart TD
    subgraph "Car Rental Problem Structure"
        direction TD
        State["State (i,j)
        i = cars at location A
        j = cars at location B"]
        
        Action["Action: Move cars overnight
        Range: -5 to 5
        Negative: A to B
        Positive: B to A"]
        
        Reward["Reward = 10 * (cars rented) - 2 * |action|"]
        
        State --> Action
        Action --> NewState["New State (i',j')"]
        Action --> Reward
        
        Customers["Customer arrivals
        Location A: Poisson(3)
        Location B: Poisson(4)"]
        
        Returns["Car returns
        Location A: Poisson(3)
        Location B: Poisson(2)"]
        
        Customers --> NewState
        Returns --> NewState
    end
```

Sources:
- [Chapter 4/Ex4.7-A.py:11-21]()
- [Chapter 4/Ex4.7-A.py:32-58]()
- [Chapter 4/Ex4.7-A.py:117-140]()

### Key Components

The implementation includes several essential components:

1. **Poisson Distribution Calculator**: Computes the probability distribution for customer requests and car returns
   ```python
   def poisson_calculator(Lambda=3):
       # Calculates Poisson probabilities up to 20 events
       # Returns dictionary {value:probability}
   ```

2. **Transition Probability Calculator**: Computes the probability of transitioning from one state to another given an action
   ```python
   def P_calculate(all_possibility):
       # Computes transition probabilities for all state-action pairs
       # Results saved to files for later use
   ```

3. **Policy Evaluation**: Evaluates the expected return for a given policy
   ```python
   def policy_evaluation(V, pi, Theta):
       # Iteratively evaluates policy until convergence
       # V: value function, pi: policy, Theta: convergence threshold
   ```

4. **Policy Improvement**: Improves the policy based on the updated value function
   ```python
   def policy_improvement(V, pi={}):
       # Updates policy to be greedy with respect to current value function
       # Returns the improved policy
   ```

5. **Training Loop**: Alternates between policy evaluation and improvement until policy is stable
   ```python
   def train():
       # Runs policy iteration for 5 iterations
       # Saves intermediate policies and value functions
   ```

Sources:
- [Chapter 4/Ex4.7-A.py:11-21]()
- [Chapter 4/Ex4.7-A.py:24-58]()
- [Chapter 4/Ex4.7-A.py:61-113]()
- [Chapter 4/Ex4.7-A.py:142-165]()

### Algorithm Flow

```mermaid
flowchart TD
    subgraph "Car Rental Policy Iteration"
        direction TD
        Init["Initialize:
        - V(s) = 0 for all states s
        - π(s) = 0 for all states s
        - Precompute Poisson distributions"]
        
        PE["Policy Evaluation:
        Compute V^π using iterative updates
        until Δ < Theta"]
        
        PI["Policy Improvement:
        For each state s, find action a 
        that maximizes expected return"]
        
        PS["Policy Stable?"]
        
        Result["Return optimal policy π*"]
        
        Init --> PE
        PE --> PI
        PI --> PS
        PS -->|No| PE
        PS -->|Yes| Result
    end
```

Sources:
- [Chapter 4/Ex4.7-A.py:142-165]()
- [Chapter 4/Ex4.7-A.py:61-113]()

### Implementation Details

The car rental problem has several interesting implementation details:

1. **Precomputation of Transition Probabilities**: Due to the complexity of state transitions (involving multiple Poisson distributions), the implementation precomputes and stores transition probabilities in files.

2. **Joint Probability Calculation**: The code calculates joint probabilities of customer arrivals and car returns for both locations.

3. **State Constraints**:
   - Maximum of 20 cars per location
   - Can only move cars that are available
   - Can't exceed capacity after moving cars

4. **Discount Factor**: Uses a discount factor of 0.9 for future rewards.

Sources:
- [Chapter 4/Ex4.7-A.py:24-58]()
- [Chapter 4/Ex4.7-A.py:117-140]()

## Gambler's Problem Implementation

The gambler's problem is implemented using value iteration, which directly computes the optimal value function.

### State, Action, and Value Structure

```mermaid
flowchart TD
    subgraph "Gambler's Problem Structure"
        direction TD
        State["State: Current capital
        Range: 0 to 99 dollars"]
        
        Action["Action: Bet amount
        Range: 1 to min(s, 100-s)"]
        
        Outcome["Outcomes:
        Win (ph): s + a
        Lose (1-ph): s - a"]
        
        Terminal["Terminal States:
        0: Lose (Value = 0)
        100: Win (Value = 1)"]
        
        State --> Action
        Action --> Outcome
        Outcome --> |"Capital reaches 0 or 100"| Terminal
        Outcome --> |"Otherwise"| State
    end
```

Sources:
- [Chapter 4/Ex4.9.py:5-35]()

### Value Iteration Algorithm

```mermaid
flowchart TD
    subgraph "Gambler's Problem Value Iteration"
        direction TD
        Init["Initialize:
        - V(0) = 0, V(100) = 1
        - V(s) = random value for 0 < s < 100"]
        
        Sweep["For each state s from 1 to 99:
        Compute v[a] for each possible bet a"]
        
        Update["Update V(s) = max_a v[a]
        Track Δ = max(Δ, |V_old(s) - V(s)|)"]
        
        Converged["Δ < Theta?"]
        
        Policy["Extract policy:
        π(s) = argmax_a v[a]"]
        
        Init --> Sweep
        Sweep --> Update
        Update --> Converged
        Converged -->|No| Sweep
        Converged -->|Yes| Policy
    end
```

Sources:
- [Chapter 4/Ex4.9.py:5-35]()

### Key Components of the Implementation

1. **Train Function**: Implements value iteration for the gambler's problem
   ```python
   def train(ph=0.4, Theta=0.000001):
       # ph: probability of winning a bet
       # Theta: convergence threshold
       # Returns [values, policy]
   ```

2. **Value Calculation**: For each state and potential action, calculates expected value
   ```python
   # For each possible bet amount 'a'
   v[a] = ph * V[s + a] + (1 - ph) * V[s - a]  # Expected value
   ```

3. **Policy Extraction**: Derives the optimal policy from the value function
   ```python
   # After convergence, extract policy
   pi[s] = np.argmax(v)  # Best bet amount for each state
   ```

4. **Multiple Probability Settings**: Runs the algorithm with different win probabilities (0.4, 0.25, 0.55) to analyze how the optimal policy changes

5. **Visualization**: Plots both the value functions and policies for different win probabilities

Sources:
- [Chapter 4/Ex4.9.py:5-35]()
- [Chapter 4/Ex4.9.py:38-56]()

## Results and Visualizations

The implementations produce interesting results that demonstrate key concepts in dynamic programming.

### Car Rental Problem

The car rental problem solution converges to a policy that specifies how many cars to move between locations for each possible state. The policy tends to:

1. Balance cars between locations based on expected demand
2. Consider the cost of moving cars against potential rental revenue
3. Avoid moving cars when the expected benefit is less than the movement cost

### Gambler's Problem

The gambler's problem results are visualized in the following plots:

1. **Value Functions**: Shows the probability of winning as a function of current capital for different win probabilities (ph)
   
2. **Optimal Policies**: Shows the optimal bet amount for each capital state

The plots (Ex4.9_plotA.jpg through Ex4.9_plotD.jpg) demonstrate several interesting properties:

- When ph > 0.5, the optimal policy generally involves making small bets to gradually increase capital with minimal risk
- When ph < 0.5, the optimal policy often involves making larger, riskier bets to have any chance of reaching the goal
- At ph = 0.5, the policy shows an interesting pattern where betting to reach certain capital values (like powers of 2) is preferred

For ph = 0.4, the optimal policy generally suggests making larger bets when the capital is small or medium, and more conservative bets as the capital approaches the goal.

Sources:
- [Chapter 4/Ex4.9.py:38-56]()
- [Chapter 4/Ex4.9_plotA.jpg]()
- [Chapter 4/Ex4.9_plotB.jpg]()
- [Chapter 4/Ex4.9_plotC.jpg]()
- [Chapter 4/Ex4.9_plotD.jpg]()

## Code Structure and Dependencies

```mermaid
flowchart TB
    subgraph "Problem Implementations"
        CarRental["Car Rental Problem
        (Ex4.7-A.py)"]
        Gambler["Gambler's Problem
        (Ex4.9.py)"]
        
        subgraph "Car Rental Components"
            PoissonCalc["poisson_calculator()"]
            TransProb["P_calculate()"]
            PolicyEval["policy_evaluation()"]
            PolicyImp["policy_improvement()"]
            Init["init()"]
            Train["train()"]
        end
        
        subgraph "Gambler Components"
            TrainFunc["train()"]
            Plotting["Visualization code"]
        end
        
        CarRental --> PoissonCalc
        CarRental --> TransProb
        CarRental --> PolicyEval
        CarRental --> PolicyImp
        CarRental --> Init
        CarRental --> Train
        
        Gambler --> TrainFunc
        Gambler --> Plotting
    end
    
    subgraph "Dependencies"
        Numpy["numpy"]
        Matplotlib["matplotlib.pyplot"]
        Pickle["pickle"]
    end
    
    CarRental --> Numpy
    CarRental --> Matplotlib
    CarRental --> Pickle
    Gambler --> Numpy
    Gambler --> Matplotlib
```

Sources:
- [Chapter 4/Ex4.7-A.py:1-3]()
- [Chapter 4/Ex4.9.py:1-2]()

## Common Concepts and Differences

| Aspect | Car Rental Problem | Gambler's Problem |
|--------|-------------------|-------------------|
| Algorithm | Policy Iteration | Value Iteration |
| State Space | Two-dimensional (cars at each location) | One-dimensional (current capital) |
| Action Space | Move -5 to 5 cars between locations | Bet 1 to min(s, 100-s) |
| Stochasticity | Poisson distributions for requests and returns | Binary win/lose with probability ph |
| Reward Structure | Immediate rewards for rentals, costs for moving cars | Reward only at terminal state (reaching goal) |
| Implementation Complexity | Higher (joint probabilities, state constraints) | Lower (simpler state transitions) |
| Convergence | Multiple policy evaluation/improvement iterations | Direct value iteration to convergence |

Both problems demonstrate the effectiveness of dynamic programming for solving MDPs with different characteristics, showcasing the versatility of reinforcement learning approaches.

Sources:
- [Chapter 4/Ex4.7-A.py]()
- [Chapter 4/Ex4.9.py]()

---

# Page: Windy Gridworld Implementations (Chapter 6)

# Windy Gridworld Implementations (Chapter 6)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter 6/Ex6.10.ipynb](Chapter 6/Ex6.10.ipynb)
- [Chapter 6/Ex6.9.ipynb](Chapter 6/Ex6.9.ipynb)

</details>



This page documents the implementation of the Windy Gridworld problem from Chapter 6 of Sutton and Barto's Reinforcement Learning book. The implementations cover Exercises 6.9 (deterministic wind) and 6.10 (stochastic wind), and examine the impact of different action spaces on learning performance.

## Environment Overview

The Windy Gridworld is a standard reinforcement learning testbed that introduces complexity through environmental effects (wind) that influence the agent's movement.

```mermaid
graph TD
    subgraph "Windy Gridworld Environment"
        direction LR
        grid["10x7 Grid World"]
        start["Start Position (1,4)"]
        goal["Goal Position (8,4)"]
        wind["Wind Effect by Column"]
        
        start --> grid
        grid --> goal
        wind --> grid
    end
    
    subgraph "Wind Strength by Column"
        direction LR
        c1["Column 1-3: 0"]
        c2["Column 4-6: 1"]
        c3["Column 7-8: 2"]
        c4["Column 9: 1"]
        c5["Column 10: 0"]
    end
```

Key environment features:
- 10×7 grid (columns 1-10, rows 1-7)
- Start position at (1,4)
- Goal position at (8,4)
- Wind strength varies by column, pushing the agent upward
- Agent receives reward -1 per step until reaching the goal (where reward = 0)
- Exercise 6.9: Deterministic wind
- Exercise 6.10: Stochastic wind (random factor of -1, 0, or +1 added to wind strength)

Sources: [Chapter 6/Ex6.10.ipynb:14-64]()

## System Architecture

The implementation consists of three main components: the environment, the agent, and the experiment runner.

```mermaid
graph TD
    subgraph "System Components"
        direction TB
        env["WindyGridworld Class"]
        agent["Agent Class"]
        game["game() Function"]
        exp["Experiment Runner"]
        
        env -- "state, reward" --> agent
        agent -- "action" --> env
        game -- "creates & connects" --> env
        game -- "creates & connects" --> agent
        game -- "returns episodes history" --> exp
        exp -- "runs multiple experiments" --> game
    end
```

Sources: [Chapter 6/Ex6.10.ipynb:10-105](), [Chapter 6/Ex6.10.ipynb:119-149](), [Chapter 6/Ex6.10.ipynb:163-166]()

## Environment Implementation

The `WindyGridworld` class implements the environment dynamics, including state transitions and the wind effect.

```mermaid
classDiagram
    class WindyGridworld {
        +int xlimit
        +int ylimit
        +bool is_eight_action
        +bool ninth_action
        +dict wind_dict
        +step(pos, action) tuple
    }
    
    note for WindyGridworld "Handles state transitions\nand wind effects"
```

Key implementation details:
- Grid dimensions defined by `xlimit` (10) and `ylimit` (7)
- Wind strength mapping in `wind_dict` (columns 4-6: 1, columns 7-8: 2, column 9: 1, others: 0)
- Configurable action space (4, 8, or 9 actions)
- `step()` method implements transitions and returns next state and reward
- For Exercise 6.10, random wind factor added in the step function

The stochastic wind implementation:

```python
# In step() method of WindyGridworld class:
random_factor = np.random.randint(-1,2)
next_state = next_state[0], max(0,min(next_state[1]+random_factor, self.ylimit))
```

Sources: [Chapter 6/Ex6.10.ipynb:15-67]()

## Agent Implementation

The `Agent` class implements a SARSA (State-Action-Reward-State-Action) reinforcement learning agent.

```mermaid
classDiagram
    class Agent {
        +float alpha
        +float gamma
        +float eps
        +defaultdict Q
        +list action_space
        +greedy(state) action
        +e_greedy(state) action
        +update(R, state, action, next_state, next_action) void
    }
    
    note for Agent "SARSA algorithm with\nε-greedy exploration"
```

Key implementation details:
- Hyperparameters: alpha (learning rate) = 0.5, gamma (discount factor) = 1, epsilon (exploration rate) = 0.1
- Q-values stored in a `defaultdict` that maps (state, action) pairs to values
- Flexible action space: 4 actions (up, down, left, right), 8 actions (+ diagonals), or 9 actions (+ stay)
- `greedy()` method selects action with highest Q-value
- `e_greedy()` method implements epsilon-greedy exploration
- `update()` method implements the SARSA update rule:
  Q(s,a) ← Q(s,a) + α[r + γQ(s',a') - Q(s,a)]

Sources: [Chapter 6/Ex6.10.ipynb:69-105]()

## Action Spaces

The implementation supports three different action space configurations:

```mermaid
graph LR
    subgraph "Action Space Configurations"
        direction TB
        
        four["4 Actions"]
        eight["8 Actions"]
        nine["9 Actions"]
        
        subgraph "4 Actions"
            up4["up"]
            down4["down"]
            left4["left"]
            right4["right"]
        end
        
        subgraph "8 Actions (4 + Diagonals)"
            up8["up"]
            down8["down"]
            left8["left"]
            right8["right"]
            lup8["left-up"]
            ldown8["left-down"]
            rup8["right-up"]
            rdown8["right-down"]
        end
        
        subgraph "9 Actions (8 + Stay)"
            up9["up"]
            down9["down"]
            left9["left"]
            right9["right"]
            lup9["left-up"]
            ldown9["left-down"]
            rup9["right-up"]
            rdown9["right-down"]
            stay9["stay"]
        end
    end
```

The action space is configured through the `is_eight_action` and `ninth_action` parameters:
- Default: 4 actions (up, down, left, right)
- `is_eight_action=True`: 8 actions (adds diagonal movements)
- `is_eight_action=True, ninth_action=True`: 9 actions (adds stay action)

Sources: [Chapter 6/Ex6.10.ipynb:16-27](), [Chapter 6/Ex6.10.ipynb:72-83]()

## Experiment Implementation

The experiment setup is handled by the `game()` function and supporting code:

```mermaid
flowchart TB
    subgraph "Experiment Flow"
        direction TB
        
        init["Initialize Environment & Agent"]
        train["Training Episodes (400)"]
        test["Testing (Greedy Policy)"]
        results["Collect Results"]
        avg["Average over 100 Experiments"]
        
        init --> train
        train --> test
        test --> results
        results --> avg
        
        subgraph "Training Episode"
            start["Start at (1,4)"]
            select["Select Action (ε-greedy)"]
            step["Take Action"]
            observe["Observe Next State & Reward"]
            update["Update Q-values"]
            check["Check if Goal Reached"]
            
            start --> select
            select --> step
            step --> observe
            observe --> update
            update --> check
            check -- "No" --> select
            check -- "Yes" --> end["End Episode"]
        end
    end
```

Key experiment details:
- Each experiment runs 400 episodes
- Each episode consists of:
  - Training phase with exploration (epsilon-greedy policy)
  - Testing phase (greedy policy)
- Steps to reach goal are recorded for performance measurement
- 100 experiments are averaged to produce final results
- The implementation focuses on the 8-action variant for Exercise 6.10

Sources: [Chapter 6/Ex6.10.ipynb:119-149](), [Chapter 6/Ex6.10.ipynb:163-166]()

## Results and Analysis

The results show the performance of the agent with 8 actions in the stochastic wind environment (Exercise 6.10):

![8-action performance in stochastic wind environment](Chapter%206/Ex6.10.ipynb:182-195)

The agent learning curve shows:
- Initial high variance during early learning
- Gradual improvement as the policy stabilizes
- Convergence to near-optimal policy (~15 steps) after about 200 episodes

The stochastic wind (Exercise 6.10) makes the environment more challenging than the deterministic wind (Exercise 6.9), requiring more robust policies that can handle environmental randomness.

Sources: [Chapter 6/Ex6.10.ipynb:182-197]()

## Key Differences Between Ex6.9 and Ex6.10

The primary difference between Exercise 6.9 and 6.10 is the wind behavior:

| Feature | Exercise 6.9 | Exercise 6.10 |
|---------|-------------|---------------|
| Wind Behavior | Deterministic | Stochastic |
| Wind Effect | Fixed value from `wind_dict` | `wind_dict` value + random factor (-1, 0, or +1) |
| Implementation | Without random factor | With random factor in the step function |

The stochastic wind in Exercise 6.10 is implemented by adding a random factor to the vertical position after applying the base wind effect:

```python
# Exercise 6.10 specific code:
random_factor = np.random.randint(-1,2)
next_state = next_state[0], max(0,min(next_state[1]+random_factor, self.ylimit))
```

This addition creates a more realistic and challenging environment that requires the agent to learn a more robust policy.

Sources: [Chapter 6/Ex6.10.ipynb:60-63]()

## Conclusion

The Windy Gridworld implementation demonstrates the application of temporal-difference learning (SARSA) to a challenging environment with stochastic dynamics. The experiments show that:

1. The agent successfully learns near-optimal policies despite environmental stochasticity
2. The expanded action space (8 actions) enables more efficient navigation
3. The learning performance stabilizes after approximately 200 episodes

This implementation provides valuable insights into reinforcement learning in uncertain environments and the impact of action space design on learning performance.

---

# Page: Dyna-Q and Dyna-Q+ Implementation (Chapter 8)

# Dyna-Q and Dyna-Q+ Implementation (Chapter 8)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb](Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb)
- [Chapter 8/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_8_rx.pdf](Chapter 8/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_8_rx.pdf)

</details>



## Purpose and Scope

This document provides a technical analysis of the Dyna-Q and Dyna-Q+ algorithm implementations based on Chapter 8 of Sutton & Barto's "Reinforcement Learning: An Introduction (2nd Edition)". The focus is on how these model-based reinforcement learning algorithms are structured, with particular emphasis on model learning mechanisms and the exploration bonus feature in Dyna-Q+.

Both Dyna-Q and Dyna-Q+ integrate direct reinforcement learning (Q-learning) with planning using a learned model of the environment. The key difference is that Dyna-Q+ adds an exploration bonus mechanism to encourage revisiting states that haven't been experienced recently, making it more effective in changing environments.

For information about other temporal difference learning methods, see [Temporal Difference Learning (Chapter 6)](#2.3).

## Algorithmic Overview

### Dyna Architecture

```mermaid
flowchart LR
    subgraph "Dyna Architecture"
        direction LR
        A["Direct RL"] --> B["Value/Policy\nFunctions"]
        C["Model"] --> D["Planning"]
        D --> B
        E["Environment"] --> A
        A --> C
        E --> F["Real Experience"]
        F --> A
        C --> G["Simulated Experience"]
        G --> D
    end
```

Sources: Chapter 8 of Sutton & Barto's textbook

### Dyna-Q Algorithm

```mermaid
flowchart TD
    subgraph "Dyna-Q Algorithm"
        direction TD
        A["Initialize Q(s,a) and Model(s,a)"] --> B["Observe current state S"]
        B --> C["Select action A (ε-greedy)"]
        C --> D["Execute A, observe R, S'"]
        D --> E["Update Q(S,A) directly"]
        E --> F["Update Model with (S,A,S',R)"]
        F --> G["Planning: n simulated updates"]
        G --> H["Sample (S,A) from experience"]
        H --> I["Query Model for (S',R)"]
        I --> J["Update Q(S,A) with simulation"]
        J --> K["n times completed?"]
        K -->|"No"| H
        K -->|"Yes"| L["S ← S'"]
        L --> M["Episode done?"]
        M -->|"No"| C
        M -->|"Yes"| B
    end
```

Sources: Chapter 8 of Sutton & Barto's textbook

### Dyna-Q+ Algorithm

```mermaid
flowchart TD
    subgraph "Dyna-Q+ Algorithm"
        direction TD
        A["Initialize Q(s,a), Model(s,a), time_since_visit(s,a)=0"] --> B["Observe current state S"]
        B --> C["Select action A (ε-greedy)"]
        C --> D["Execute A, observe R, S'"]
        D --> E["Update Q(S,A) directly"]
        E --> F["Update Model with (S,A,S',R)"]
        F --> G["Reset time counter for (S,A)"]
        G --> H["Increment all time counters"]
        H --> I["Planning: n simulated updates"]
        I --> J["Sample (S,A) from experience"]
        J --> K["Query Model for (S',R)"]
        K --> L["Add exploration bonus: R' = R + κ√τ"]
        L --> M["Update Q(S,A) using R'"]
        M --> N["n times completed?"]
        N -->|"No"| J
        N -->|"Yes"| O["S ← S'"]
        O --> P["Episode done?"]
        P -->|"No"| C
        P -->|"Yes"| B
    end
```

Sources: Chapter 8 of Sutton & Barto's textbook

## Implementation Components

The implementation structure follows a modular design with distinct components for the agent, environment, and model.

```mermaid
classDiagram
    class DynaQAgent {
        -q_values: dict
        -model: Model
        -alpha: float
        -gamma: float
        -epsilon: float
        -planning_steps: int
        +choose_action(state): action
        +learn(state, action, reward, next_state): void
        +plan(): void
        +update_q_value(state, action, reward, next_state): void
    }
    
    class DynaQPlusAgent {
        -q_values: dict
        -model: Model
        -time_since_visit: dict
        -kappa: float
        -time_step: int
        +choose_action(state): action
        +learn(state, action, reward, next_state): void
        +plan(): void
        +update_q_value(state, action, reward, next_state, bonus): void
        +update_time_counters(): void
    }
    
    class Model {
        -transitions: dict
        -rewards: dict
        +update(state, action, next_state, reward): void
        +sample(): tuple
        +get_prediction(state, action): tuple
        +has_data_for(state, action): boolean
    }
    
    class Environment {
        -current_state: state
        -obstacles: list
        -goal: state
        +step(action): tuple
        +reset(): state
        +is_terminal(state): boolean
        +add_shortcut(): void
        +add_obstacle(): void
    }
    
    DynaQAgent --> Model : uses
    DynaQPlusAgent --> Model : uses
    DynaQAgent ..> Environment : interacts with
    DynaQPlusAgent ..> Environment : interacts with
```

Sources: Typical implementation structure for Dyna-Q and Dyna-Q+ algorithms

## Key Implementation Details

### Model Learning Component

The Model component is responsible for capturing the environment dynamics and is crucial for both Dyna-Q and Dyna-Q+.

```mermaid
flowchart LR
    subgraph "Model Component"
        direction LR
        A["update(S,A,S',R)"] --> B["transitions[(S,A)] = S'"]
        A --> C["rewards[(S,A)] = R"]
        D["sample()"] --> E["return random (S,A)"]
        F["get_prediction(S,A)"] --> G["return transitions[(S,A)], rewards[(S,A)]"]
    end
```

The model implementation typically includes:
- A `transitions` dictionary mapping state-action pairs to next states
- A `rewards` dictionary mapping state-action pairs to rewards
- An `update` method to store new experiences
- A `sample` method to retrieve random state-action pairs for planning
- A `get_prediction` method to retrieve the expected next state and reward

Sources: Model component structure common in Dyna-Q implementations

### Exploration Bonus Mechanism in Dyna-Q+

The key difference between Dyna-Q and Dyna-Q+ is the exploration bonus mechanism, which is implemented through time tracking.

```mermaid
flowchart TD
    subgraph "Exploration Bonus Mechanism"
        direction TD
        A["time_since_visit dictionary"] --> B["update_time_counters()"]
        B --> C["For all (s,a): time_since_visit[(s,a)] += 1"]
        D["learn(S,A,R,S')"] --> E["time_since_visit[(S,A)] = 0"]
        F["plan()"] --> G["bonus = kappa * sqrt(time_since_visit[(S,A)])"]
        G --> H["modified_reward = reward + bonus"]
        H --> I["update_q_value(S,A,modified_reward,S')"]
    end
```

In Dyna-Q+, the implementation includes:
- A `time_since_visit` dictionary to track time elapsed since each state-action pair was last visited
- An `update_time_counters` method that increments all counters each time step
- A `kappa` parameter that controls the strength of the exploration bonus
- A modified planning phase that adds the bonus to simulated rewards

Sources: Exploration bonus implementation details from Chapter 8

### Planning Process

The planning process is similar in both algorithms, with the exception of the exploration bonus in Dyna-Q+.

| Component | Dyna-Q | Dyna-Q+ |
|-----------|--------|---------|
| Planning Steps | n (parameter) | n (parameter) |
| Sample Selection | Random from experienced (S,A) | Random from experienced (S,A) |
| Reward Calculation | Direct from model | Model reward + κ√τ bonus |
| Q-value Update | Standard Q-learning update | Q-learning update with modified reward |
| Model Updates | After real experiences only | After real experiences only |

Sources: Planning process comparison between Dyna-Q and Dyna-Q+

## Experimental Framework

The implementation includes an experimental framework to demonstrate the effectiveness of Dyna-Q and Dyna-Q+, particularly in changing environments.

```mermaid
flowchart TD
    subgraph "Experimental Setup"
        direction TD
        A["Initialize Maze Environment"] --> B["Initialize Agents (Dyna-Q and Dyna-Q+)"]
        B --> C["Training Loop (Multiple Episodes)"]
        C --> D["Modify Environment (e.g., add shortcut)"]
        D --> E["Continue Training"]
        E --> F["Compare Cumulative Steps"]
    end
```

Typical experimental settings include:
- A maze environment with start and goal positions
- Obstacles that block certain paths
- A change in the environment (e.g., adding a shortcut) after a certain number of episodes
- Multiple planning steps (n) for both algorithms
- Different values for the exploration bonus factor (κ) in Dyna-Q+
- Performance measurement using cumulative steps over episodes

Sources: Experimental setup described in Chapter 8

### Example Maze Environment

```mermaid
flowchart TD
    subgraph "Typical Maze Environment"
        direction TD
        S["Start"] --- A1
        A1 --- A2
        A2 --- A3
        A3 --- A4
        A4 --- G["Goal"]
        S --- B1
        B1 --- X1["X"]
        style X1 fill:#f00
        B1 --- B2
        B2 --- B3
        B3 --- B4
        B4 --- G
        subgraph "Shortcut Phase"
            X1 --- B3
        end
    end
```

Sources: Maze environment example from Chapter 8

## Performance Analysis

The implementation demonstrates several key performance characteristics:

1. In static environments, both Dyna-Q and Dyna-Q+ learn efficiently given enough planning steps.

2. When shortcuts appear in previously blocked paths:
   - Dyna-Q takes longer to discover them as it doesn't prioritize exploration of long-untried paths
   - Dyna-Q+ discovers shortcuts more quickly due to its exploration bonus

3. The exploration bonus parameter (κ) in Dyna-Q+ controls the trade-off between:
   - Exploitation of known good paths (small κ)
   - Exploration of long-untried paths (large κ)

4. Planning steps (n) impact learning speed:
   - More planning steps generally lead to faster learning
   - The benefit of additional planning steps shows diminishing returns

Sources: Performance analysis based on experiments described in Chapter 8

## Implementation Challenges

Several challenges arise when implementing Dyna-Q and Dyna-Q+:

1. **State Representation**: The implementation must use a hashable state representation for dictionary lookups in the model and Q-value tables.

2. **Model Initialization**: The model must handle cases where predictions are requested for state-action pairs not yet experienced.

3. **Time Counter Management**: In Dyna-Q+, efficiently updating time counters for all state-action pairs can be computationally expensive.

4. **Exploration-Exploitation Balance**: Setting appropriate values for ε (exploration rate) and κ (exploration bonus) requires careful tuning.

5. **Memory Efficiency**: As experience grows, the model and time counters can consume significant memory.

Sources: Common implementation challenges in model-based reinforcement learning

## Conclusion

The Dyna-Q and Dyna-Q+ implementations demonstrate the integration of direct reinforcement learning with planning using a learned model. The key innovation in Dyna-Q+ is the exploration bonus mechanism that encourages revisiting states that haven't been experienced recently, making it particularly effective in changing environments.

These implementations provide practical examples of how model-based methods can significantly improve sample efficiency in reinforcement learning by reusing experience through planning. The exploration bonus in Dyna-Q+ further shows how simple modifications can enhance an algorithm's ability to adapt to environment changes.

The code demonstrates fundamental concepts in reinforcement learning while providing a foundation for more advanced model-based methods.

---

# Page: Multi-Task Learning with Non-Stationary Bandits (Chapter 2)

# Multi-Task Learning with Non-Stationary Bandits (Chapter 2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter2/2_4.py](chapter2/2_4.py)
- [chapter2/Chapter 2.pdf](chapter2/Chapter 2.pdf)

</details>



## Purpose and Scope

This document details the implementation of multi-task learning with non-stationary bandits from Chapter 2 of Sutton and Barto's "Reinforcement Learning: An Introduction." The implementation focuses on comparing different step-size parameter approaches for dealing with non-stationary reward distributions in multi-armed bandit problems. It demonstrates how constant step-size methods can outperform variable step-size methods when reward distributions change over time.

For general information about multi-armed bandits, see [Multi-Armed Bandits (Chapter 2)](#2.1). For other implementation case studies, see [Implementation Case Studies](#3).

## Conceptual Overview

The multi-task learning scenario implemented here manages multiple non-stationary bandit problems simultaneously. In non-stationary bandits, the true values of actions change over time, making it challenging for algorithms to track optimal actions.

```mermaid
flowchart TD
    subgraph "Multi-Task Learning with Non-Stationary Bandits"
        direction TB
        
        MT["Multiple Tasks
        (Bandit Problems)"]
        
        subgraph "Task 1"
            NS1["Non-Stationary
            Reward Distribution"]
            A1["Action Selection
            (ε-greedy)"]
            U1["Value Updates
            (Step-Size Methods)"]
            
            NS1 --> A1
            A1 --> U1
            U1 -->|"Feedback"| A1
        end
        
        subgraph "Task 2"
            NS2["Non-Stationary
            Reward Distribution"]
            A2["Action Selection
            (ε-greedy)"]
            U2["Value Updates
            (Step-Size Methods)"]
            
            NS2 --> A2
            A2 --> U2
            U2 -->|"Feedback"| A2
        end
        
        subgraph "Task n"
            NSn["Non-Stationary
            Reward Distribution"]
            An["Action Selection
            (ε-greedy)"]
            Un["Value Updates
            (Step-Size Methods)"]
            
            NSn --> An
            An --> Un
            Un -->|"Feedback"| An
        end
        
        MT --- Task1
        MT --- Task2
        MT --- Taskn
        
        PerformanceMetric["Average Performance
        Across All Tasks"]
        
        Task1 --> PerformanceMetric
        Task2 --> PerformanceMetric
        Taskn --> PerformanceMetric
    end
```

Sources: [chapter2/2_4.py:23-81]()

## Implementation Components

### Random Walk Mechanism

The non-stationarity in the bandit problems is implemented using a random walk for the true action values. Each action's value can increase by 1, decrease by 1, or remain unchanged with equal probability at each time step.

```mermaid
flowchart LR
    subgraph "RandomWalk Function"
        Init["Initial Action Values
        Vector x"]
        Step["For each value:
        Add random value from [-1, 0, 1]"]
        Result["Updated Action Values
        Vector x"]
        
        Init --> Step --> Result
    end
```

Sources: [chapter2/2_4.py:3-9]()

### Epsilon-Greedy Action Selection

The algorithm uses the epsilon-greedy strategy for action selection:
- With probability 1-ε, select the action with the highest estimated value
- With probability ε, select a random action (exploration)

```mermaid
flowchart TD
    subgraph "eps_greedy Function"
        Start["Input: epsilon, Q values"]
        FindBest["Find action with
        highest Q value"]
        Random["Generate random
        number (0-1)"]
        Check{"Random ≤ 1-epsilon?"}
        SelectBest["Select best action"]
        SelectRandom["Select random action
        other than best"]
        End["Return selected action"]
        
        Start --> FindBest --> Random --> Check
        Check -->|"Yes"| SelectBest
        Check -->|"No"| SelectRandom
        SelectBest --> End
        SelectRandom --> End
    end
```

Sources: [chapter2/2_4.py:11-21]()

### Multi-Task Learning Process

The core of the implementation is the `multi_task` function which manages multiple bandit problems simultaneously and compares two different step-size update methods:

1. **Constant step-size method**: Fixed α value (e.g., 0.1)
2. **Variable step-size method**: α = 1/n, where n is the number of times the action has been selected

```mermaid
flowchart TD
    subgraph "multi_task Function Workflow"
        Init["Initialize:
        - True action values (q)
        - Constant step-size estimates (constQ)
        - Variable step-size estimates (variaQ)
        - Action counts (constN, variaN)
        - Reward trackers (constR, variaR)"]
        
        OuterLoop["For each iteration (max_iter)"]
        InnerLoop["For each task (task_number)"]
        
        RandomWalkStep["Apply random walk to
        true action values"]
        
        ConstantStepProcess["Constant step-size process:
        1. Select action (ε-greedy)
        2. Get reward
        3. Update estimate with α=step_size"]
        
        VariableStepProcess["Variable step-size process:
        1. Select action (ε-greedy)
        2. Get reward
        3. Update estimate with α=1/n"]
        
        AvgRewards["Calculate average rewards
        across all tasks"]
        
        Plot["Plot average rewards
        for both methods"]
        
        Init --> OuterLoop --> InnerLoop --> RandomWalkStep
        RandomWalkStep --> ConstantStepProcess
        RandomWalkStep --> VariableStepProcess
        ConstantStepProcess --> InnerLoop
        VariableStepProcess --> InnerLoop
        InnerLoop -->|"All tasks processed"| AvgRewards
        AvgRewards --> OuterLoop
        OuterLoop -->|"All iterations completed"| Plot
    end
```

Sources: [chapter2/2_4.py:23-81]()

## Step-Size Method Comparison

The implementation compares two approaches for updating action value estimates:

| Step-Size Method | Formula | Implementation | Characteristics |
|------------------|---------|----------------|-----------------|
| Constant step-size | Q(a) ← Q(a) + α[R - Q(a)] | `task_constQ[action_const] = task_constQ[action_const] + alpha * difference` | Fixed learning rate (α=0.1), better for tracking non-stationary rewards |
| Variable step-size | Q(a) ← Q(a) + (1/n)[R - Q(a)] | `task_variaQ[action_varia] = task_variaQ[action_varia] + beta * (reward_varia - task_variaQ[action_varia])` | Learning rate decreases over time (1/n), converges to true mean for stationary problems |

Sources: [chapter2/2_4.py:40-52](), [chapter2/2_4.py:54-67]()

## Data Structures and Variables

The implementation uses several arrays to track the state and performance of both methods:

```mermaid
flowchart LR
    subgraph "Key Data Structures"
        q["q[task, arm]
        True action values"]
        
        constQ["constQ[task, arm]
        Constant step-size estimates"]
        
        variaQ["variaQ[task, arm]
        Variable step-size estimates"]
        
        constN["constN[task, arm]
        Action counts for constant"]
        
        variaN["variaN[task, arm]
        Action counts for variable"]
        
        constR["constR[iteration]
        Average reward for constant"]
        
        variaR["variaR[iteration]
        Average reward for variable"]
    end
```

Sources: [chapter2/2_4.py:24-32]()

## Execution Parameters

The script uses the following default parameters for execution:

| Parameter | Value | Description |
|-----------|-------|-------------|
| max_iter | 1000 | Number of iterations to run the experiment |
| task_number | 500 | Number of parallel bandit problems |
| epsilon | 0.1 | Exploration rate for epsilon-greedy action selection |
| arm_number | 10 | Number of actions (arms) in each bandit problem |
| step_size | 0.1 | Constant step-size parameter |

Sources: [chapter2/2_4.py:83-88]()

## Implementation Flow

The following diagram shows how the code components interact during execution:

```mermaid
flowchart TD
    subgraph "Code Execution Flow"
        Main["main execution
        (lines 83-88)"]
        
        multiTask["multi_task function
        (lines 23-81)"]
        
        epsGreedy["eps_greedy function
        (lines 11-21)"]
        
        randomWalk["RandomWalk function
        (lines 3-9)"]
        
        plotting["Plotting results
        (lines 70-78)"]
        
        Main --> multiTask
        multiTask --> randomWalk
        multiTask --> epsGreedy
        multiTask --> plotting
    end
```

Sources: [chapter2/2_4.py:3-88]()

## Theoretical Relevance

This implementation demonstrates a key concept from Chapter 2 of Sutton and Barto's textbook: when dealing with non-stationary problems, constant step-size methods can outperform methods that converge to mean values (like 1/n). This occurs because constant step-size methods give more weight to recent rewards, allowing them to track changing reward distributions more effectively.

The experiment is designed as a multi-task learning scenario to provide more stable and generalizable results by averaging performance across many similar bandit problems, reducing the variance that would be observed in a single bandit problem.

Sources: [chapter2/2_4.py:23-81]()

## Results Interpretation

When executed, the script generates a plot comparing the average reward over time for both step-size methods. The constant step-size method typically shows better performance in these non-stationary environments because it can adapt more quickly to the changing reward distributions.

The final results are printed showing:
1. The true action values after random walks
2. The estimated action values from the constant step-size method
3. The estimated action values from the variable step-size method

Sources: [chapter2/2_4.py:70-81]()
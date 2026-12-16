<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/Data-Science-For-Beginners · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE/translation_checklist.md](.github/PULL_REQUEST_TEMPLATE/translation_checklist.md)
- [1-Introduction/README.md](1-Introduction/README.md)
- [1-Introduction/images/data.jpg](1-Introduction/images/data.jpg)
- [1-Introduction/translations/README.zh-cn.md](1-Introduction/translations/README.zh-cn.md)
- [4-Data-Science-Lifecycle/translations/README.ru.md](4-Data-Science-Lifecycle/translations/README.ru.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SUPPORT.md](SUPPORT.md)
- [docs/_sidebar.md](docs/_sidebar.md)
- [docsifytopdf.js](docsifytopdf.js)
- [ds-for-beginners.gif](ds-for-beginners.gif)
- [ds-for-beginners.png](ds-for-beginners.png)
- [for-teachers.md](for-teachers.md)
- [images/favicon.png](images/favicon.png)
- [index.html](index.html)
- [package-lock.json](package-lock.json)
- [quiz-app/README.md](quiz-app/README.md)
- [translations/README.ru.md](translations/README.ru.md)
- [translations/README.zh-cn.md](translations/README.zh-cn.md)

</details>



This document provides a comprehensive overview of the Data Science for Beginners curriculum, explaining its structure, components, and how various parts of the system work together. This curriculum is designed to introduce beginners to fundamental data science concepts through a project-based approach with built-in assessment mechanisms.

For information about contributing to the curriculum, see [Contributing](#5). For teacher-specific guidance, see [For Teachers](#1.2).

## Purpose and Scope

Data Science for Beginners is a 10-week, 20-lesson curriculum developed by Microsoft's Azure Cloud Advocates to provide a comprehensive introduction to data science concepts and practices. The curriculum follows a project-based pedagogy with frequent quizzes to enhance learning retention. 

The curriculum covers:
- Fundamental principles of data science
- Ethical considerations in data science practice
- Data preparation and manipulation techniques
- Data visualization methods and best practices
- Data analysis approaches
- Cloud-based data science tools and methods
- Real-world applications and case studies

Sources: [README.md:17-19](), [README.md:64-68]()

## Curriculum Architecture

This diagram illustrates the high-level organization of the curriculum's content and supporting infrastructure:

```mermaid
graph TD
    A["DataScienceForBeginners_Repository"] --> B["CurriculumContent"]
    A --> C["SupportingInfrastructure"]
    A --> D["UserInterface"]
    
    B --> B1["Module_1_Introduction"]
    B --> B2["Module_2_WorkingWithData"]
    B --> B3["Module_3_DataVisualization"]
    B --> B4["Module_4_DSLifecycle"]
    B --> B5["Module_5_CloudDS"]
    B --> B6["Module_6_DSInWild"]
    
    C --> C1["DocsifySystem"]
    C --> C2["ContainerConfigs"]
    C --> C3["PDFGeneration"]
    C --> C4["TranslationSystem"]
    
    D --> D1["QuizApp"]
    D1 --> D11["VueJSApplication"]
    D1 --> D12["TranslationAssets"]
    D1 --> D13["AzureDeployment"]
    
    B1 --> L1["Lessons01_to_04"]
    B2 --> L2["Lessons05_to_08"]
    B3 --> L3["Lessons09_to_13"]
    B4 --> L4["Lessons14_to_16"]
    B5 --> L5["Lessons17_to_19"]
    B6 --> L6["Lesson20"]
```

The repository is organized into three main components:
1. **Curriculum Content**: Six modules containing 20 lessons
2. **Supporting Infrastructure**: Tools for offline access, containerization, and translations
3. **User Interface**: Quiz application for assessment

Sources: [README.md:86-115](), [docs/_sidebar.md:1-26](), [package-lock.json:1-40]()

## Detailed Module Structure

This diagram provides a detailed view of the curriculum's modules and lessons, showing the educational progression:

```mermaid
graph TD
    A["DataScienceCurriculum"] --> B["Module1_Introduction"]
    A --> C["Module2_WorkingWithData"]
    A --> D["Module3_DataVisualization"]
    A --> E["Module4_DSLifecycle"]
    A --> F["Module5_CloudDataScience"]
    A --> G["Module6_DSInWild"]
    
    B --> B1["Lesson01_DefiningDS"]
    B --> B2["Lesson02_Ethics"]
    B --> B3["Lesson03_DefiningData"]
    B --> B4["Lesson04_StatsAndProbability"]
    
    C --> C1["Lesson05_RelationalDBs"]
    C --> C2["Lesson06_NonRelationalData"]
    C --> C3["Lesson07_PythonForDS"]
    C --> C4["Lesson08_DataPreparation"]
    
    D --> D1["Lesson09_VisualizingQuantities"]
    D --> D2["Lesson10_VisualizingDistributions"]
    D --> D3["Lesson11_VisualizingProportions"]
    D --> D4["Lesson12_VisualizingRelationships"]
    D --> D5["Lesson13_MeaningfulVisualizations"]
    
    E --> E1["Lesson14_LifecycleIntro"]
    E --> E2["Lesson15_Analysis"]
    E --> E3["Lesson16_Communication"]
    
    F --> F1["Lesson17_CloudIntro"]
    F --> F2["Lesson18_LowCodeML"]
    F --> F3["Lesson19_AzureML"]
    
    G --> G1["Lesson20_RealWorldExamples"]
```

The curriculum follows a logical progression from foundational concepts to advanced applications:

1. **Introduction to Data Science**: Establishes core concepts, ethics, and statistical foundations
2. **Working With Data**: Covers data storage, retrieval, and manipulation
3. **Data Visualization**: Explores various visualization techniques for different data types
4. **Data Science Lifecycle**: Examines the end-to-end process of data science projects
5. **Cloud Data Science**: Introduces cloud-based tools and techniques
6. **Data Science in the Wild**: Presents real-world applications and case studies

Sources: [README.md:86-115](), [1-Introduction/README.md:1-18]()

## Learning Components Structure

This diagram illustrates the learning architecture and how the various educational components interact:

```mermaid
graph TD
    A["LearningSystem"] --> B["ContentComponents"]
    A --> C["PracticalComponents"]
    A --> D["AssessmentComponents"]
    
    B --> B1["README_md_Files"]
    B --> B2["SketchNotes_Images"]
    B --> B3["SupplementalVideos"]
    
    C --> C1["JupyterNotebooks"]
    C --> C2["SolutionsFolders"]
    C --> C3["AssignmentInstructions"]
    
    D --> D1["PreLessonQuiz"]
    D --> D2["PostLessonQuiz"]
    D --> D3["KnowledgeChecks"]
    
    D1 & D2 --> E["QuizApp_Application"]
    E --> E1["assets_translations_index.js"]
    E --> E2["App_vue"]
    E --> E3["index_js_QuizLogic"]
```

Each lesson integrates multiple components designed to enhance learning:

| Component | Purpose | Location |
|-----------|---------|----------|
| README.md | Main lesson content and instructions | Each lesson folder |
| Sketchnotes | Visual learning aids | /sketchnotes folder |
| Pre-lesson Quiz | Setting learning intentions | Quiz App |
| Knowledge Checks | Reinforcing concepts during lesson | Within lesson README |
| Post-lesson Quiz | Ensuring retention | Quiz App |
| Assignments | Practical application of concepts | Each lesson folder |
| Solution Code | Reference implementations | /solutions folders |

Sources: [README.md:71-84](), [quiz-app/README.md:1-16]()

## Technical Infrastructure

The curriculum leverages several technical components that work together to deliver a comprehensive learning experience:

```mermaid
graph TD
    A["TechnicalInfrastructure"] --> B["ContentDelivery"]
    A --> C["InteractiveComponents"]
    A --> D["DeploymentOptions"]
    
    B --> B1["GitHubRepository_Structure"]
    B --> B2["DocsifyServer_index.html"]
    B --> B3["PDFGeneration_docsifytopdf.js"]
    
    C --> C1["QuizApp_Vue"]
    C --> C2["JupyterNotebooks_Python"]
    
    D --> D1["GitHubCodespaces_devcontainer"]
    D --> D2["VSCodeRemoteContainers"]
    D --> D3["AzureStaticWebApps"]
    
    C1 --> QA1["App_vue"]
    C1 --> QA2["assets_translations"]
    C1 --> QA3["index_js"]
```

1. **Content Delivery Systems**:
   - GitHub Repository: Primary hosting and version control
   - Docsify: Offline-friendly documentation server
   - PDF Generation: Complete curriculum in portable format

2. **Interactive Components**:
   - Quiz Application: Vue.js-based assessment system
   - Jupyter Notebooks: Interactive coding environments

3. **Deployment Options**:
   - GitHub Codespaces: Cloud-based development environment
   - VS Code Remote Containers: Local containerized development
   - Azure Static Web Apps: Quiz application deployment

Sources: [README.md:117-144](), [quiz-app/README.md:18-92](), [index.html:1-28](), [docsifytopdf.js:1-10]()

## Data Science Lifecycle Integration

The curriculum is structured around the data science lifecycle, with different modules addressing specific stages:

```mermaid
flowchart TD
    A["DataScienceLifecycle_Module4"] --> B["DataCapturing"]
    B --> C["DataProcessing"]
    C --> D["DataAnalysis_Lesson15"]
    D --> E["Communication_Lesson16"]
    E --> F["Maintenance"]
    F -.-> B
    
    subgraph "TechnologyMapping"
        T1["Pandas_Python_Lesson07"] --- B & C
        T2["Matplotlib_Seaborn_Lesson09to13"] --- D
        T3["CommunicationTechniques_Lesson16"] --- E
        T4["AzureML_Lesson19"] --- B & C & D
    end
    
    subgraph "CurriculumMapping"
        M2["Module2_WorkingWithData"] --- B & C
        M3["Module3_DataVisualization"] --- D & E
        M4["Module4_DSLifecycle"] --- A
        M5["Module5_CloudDataScience"] --- B & C & D
    end
```

The data science lifecycle serves as an organizing principle throughout the curriculum:

- **Module 2 (Working With Data)**: Focuses on data acquisition and processing
- **Module 3 (Data Visualization)**: Emphasizes analysis and communication through visualization
- **Module 4 (Data Science Lifecycle)**: Explicitly covers the full lifecycle
- **Module 5 (Cloud Data Science)**: Demonstrates how cloud technologies support the lifecycle

Sources: [README.md:86-115](), [4-Data-Science-Lifecycle/translations/README.ru.md:1-17]()

## Core Technologies

The curriculum utilizes various technologies to teach data science concepts:

```mermaid
graph LR
    A["CoreTechnologies"] --> B["PythonEcosystem_Lesson07"]
    A --> C["VisualizationTools_Module3"]
    A --> D["CloudTechnologies_Module5"]
    A --> E["WebTechnologies_QuizApp"]
    
    B --> B1["Pandas_DataManipulation"]
    B --> B2["NumPy_NumericalOperations"]
    B --> B3["SciPy_ScientificComputing"]
    
    C --> C1["Matplotlib_Lesson09to13"]
    C --> C2["Seaborn_StatisticalViz"]
    C --> C3["D3js_NetworkViz"]
    
    D --> D1["AzureMLStudio_Lesson19"]
    D --> D2["AzureAutoML_Lesson18"]
    
    E --> E1["VueJS_AppVue"]
    E --> E2["Docsify_indexHTML"]
```

| Technology Category | Tools | Purpose |
|--------------------|-------|---------|
| Python Ecosystem | Pandas, NumPy, SciPy | Data manipulation, numerical operations, scientific computing |
| Visualization | Matplotlib, Seaborn, D3.js | Basic visualization, statistical viz, interactive network viz |
| Cloud | Azure ML Studio, AutoML | Cloud-based ML, automated ML |
| Web | Vue.js, Docsify | Quiz application, documentation |

Sources: [README.md:86-115](), [quiz-app/README.md:1-16]()

## Internationalization and Accessibility

The curriculum includes comprehensive support for multiple languages and accessibility:

```mermaid
graph TD
    A["InternationalizationSystem"] --> B["TranslationFiles"]
    A --> C["QuizLocalization"]
    A --> D["AccessibilityFeatures"]
    
    B --> B1["README_TranslationFolders"]
    B --> B2["TRANSLATIONS_md"]
    
    C --> C1["assets_translations_Folders"]
    C --> C2["QuizLocalizationQueryParams"]
    
    D --> D1["SketchnotesWithAltText"]
    D --> D2["OfflineAccessDocumentation"]
    D --> D3["PDFVersion"]
```

Translations are managed through dedicated folders and files:
- Main content translations in `/translations` folders
- Quiz translations in `/quiz-app/assets/translations`
- Translation guidelines in `TRANSLATIONS.md`

Sources: [README.md:145-149](), [translations/README.zh-cn.md:1-10](), [translations/README.ru.md:1-15]()

## Getting Started

For new users, the curriculum offers several entry points:

1. **Students**:
   - Fork the repository
   - Start with pre-lecture quizzes
   - Follow the lesson content
   - Complete assignments
   - Join a study group for collaborative learning

2. **Teachers**:
   - Use GitHub Classroom integration
   - Follow the provided teaching guidance
   - Leverage the quizzes for assessment
   - Encourage project-based learning

3. **Offline Access**:
   - Use Docsify to run documentation locally
   - Access the PDF version for offline reference
   - Run Jupyter notebooks in VS Code

Sources: [README.md:49-53](), [for-teachers.md:1-20](), [README.md:139-144]()

## Additional Resources

The curriculum is part of a larger ecosystem of educational resources from Microsoft:

- Generative AI for Beginners
- AI for Beginners
- Machine Learning for Beginners
- Web Development for Beginners
- IoT for Beginners

These related curricula follow similar patterns and can be used as complementary learning resources.

Sources: [README.md:153-166]()

---


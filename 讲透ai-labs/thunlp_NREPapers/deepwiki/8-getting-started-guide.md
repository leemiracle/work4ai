<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/NREPapers · page 8 Getting Started Guide · fetched 2026-11-19 -->

# Getting Started Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [nrepapers.bib](nrepapers.bib)

</details>



This document provides practical guidance for researchers on how to navigate the NREPapers repository, select appropriate methods and datasets for Neural Relation Extraction (NRE) research, and connect to implementation resources. The guide focuses on the repository's role as a research compendium and navigation tool rather than a traditional codebase.

For detailed information about specific methodological categories, see [Traditional Methods](#2), [Neural Methods](#3), [Distant Supervision](#4), and [Specialized Applications](#5). For dataset characteristics and technical details, see [Datasets and Resources](#6). For research timeline and paper analysis, see [Academic Literature and Research Evolution](#7).

## Repository Structure and Organization

The NREPapers repository consists of two primary components that serve different research needs:

### Primary Research Navigation Interface

The main research interface is structured hierarchically in [README.md:1-215]() according to methodological evolution and complexity:

```mermaid
graph TD
    README["README.md<br/>Primary Interface"] --> Reviews["Reviews Section<br/>Lines 8-12"]
    README --> Datasets["Datasets Section<br/>Lines 14-34"]
    README --> Papers["Papers Section<br/>Lines 36-215"]
    
    Papers --> PatternBased["Pattern-Based Methods<br/>Lines 38-46"]
    Papers --> Statistical["Statistical Methods<br/>Lines 48-80"]
    Papers --> Neural["Neural Methods<br/>Lines 81-137"]
    Papers --> DistantSupervision["Distant Supervision<br/>Lines 138-175"]
    Papers --> FewShot["Few-Shot Learning<br/>Lines 176-182"]
    Papers --> DocumentLevel["Document-Level RE<br/>Lines 184-196"]
    Papers --> OpenIE["Open Information Extraction<br/>Lines 198-206"]
    Papers --> RelationDiscovery["Relation Discovery<br/>Lines 208-214"]
    
    Statistical --> FeatureBased["Feature-Based<br/>Lines 50-55"]
    Statistical --> KernelBased["Kernel-Based<br/>Lines 57-64"]
    Statistical --> GraphicalModels["Graphical Models<br/>Lines 66-70"]
    Statistical --> EmbeddingModels["Embedding Models<br/>Lines 72-79"]
    
    Neural --> RecursiveNN["Recursive Neural Networks<br/>Lines 83-86"]
    Neural --> CNN["Convolutional Neural Networks<br/>Lines 88-93"]
    Neural --> RNN["Recurrent Neural Networks<br/>Lines 95-100"]
    Neural --> GNN["Graph Neural Networks<br/>Lines 102-106"]
    Neural --> Attention["Attention<br/>Lines 108-112"]
    Neural --> Embeddings["Word & Position Embedding<br/>Lines 114-118"]
    Neural --> DependencyPath["Shortest Dependency Path<br/>Lines 120-123"]
    Neural --> UniversalSchema["Universal Schema<br/>Lines 125-129"]
    Neural --> Transformer["Transformer and BERT<br/>Lines 131-136"]
```

Sources: [README.md:1-215]()

### Academic Bibliography Database

The bibliography provides chronological research evolution and citation metadata:

```mermaid
graph LR
    BibFile["nrepapers.bib<br/>Academic Bibliography"] --> EarlyWork["2007-2010<br/>Foundation Era<br/>Lines 1-34"]
    BibFile --> Integration["2011-2013<br/>Integration Period<br/>Lines 114-176"]
    BibFile --> NeuralRevolution["2014-2016<br/>Neural Revolution<br/>Lines 45-220"]
    BibFile --> AdvancedMethods["2017-2018<br/>Advanced Techniques<br/>Lines 77-272"]
    
    EarlyWork --> DistantSupervisionStart["mintz2009distant<br/>Lines 9-16"]
    EarlyWork --> MultiInstance["riedel2010modeling<br/>Lines 18-25"]
    
    Integration --> WordEmbeddings["mikolov2013distributed<br/>Lines 123-129"]
    Integration --> CNNIntroduction["liu2013convolution<br/>Lines 139-146"]
    
    NeuralRevolution --> ZengCNN["zeng2014relation<br/>Lines 45-51"]
    NeuralRevolution --> AttentionMechanism["lin2016neural<br/>Lines 68-75"]
    
    AdvancedMethods --> AdversarialTraining["wu2017adversarial<br/>Lines 77-83"]
    AdvancedMethods --> ReinforcementLearning["feng2018reinforcement<br/>Lines 100-105"]
```

Sources: [nrepapers.bib:1-272]()

## Research Navigation Workflows

### Method Selection Workflow

The repository supports systematic method selection based on research requirements:

| Research Scenario | Starting Point | Key Sections | Implementation Path |
|-------------------|----------------|---------------|-------------------|
| **Traditional Approaches** | [README.md:38-80]() | Pattern-Based, Statistical | Literature review only |
| **Modern Neural Methods** | [README.md:81-137]() | CNN/RNN/GNN, Attention | OpenNRE framework |
| **Limited Labeled Data** | [README.md:138-175]() | Distant Supervision | NYT dataset + OpenNRE |
| **Few Examples Available** | [README.md:176-182]() | Few-Shot Learning | FewRel dataset |
| **Cross-Sentence Relations** | [README.md:184-196]() | Document-Level | DocRED dataset |
| **Open Domain Extraction** | [README.md:198-214]() | Open IE, Relation Discovery | Custom implementation |

### Dataset Selection Process

```mermaid
graph TD
    DatasetNeeds["Identify Dataset Requirements"] --> SentenceLevel["Sentence-Level Relations?"]
    
    SentenceLevel -->|Yes| SupervisedData["Supervised Training?"]
    SentenceLevel -->|No| DocumentLevel["Document-Level Datasets<br/>DocRED"]
    
    SupervisedData -->|Yes| TraditionalDatasets["ACE 2005<br/>SemEval-2010<br/>TACRED"]
    SupervisedData -->|No| DistantSupervision["Distant Supervision<br/>NYT Dataset"]
    
    DatasetNeeds --> FewShotScenario["Few-Shot Learning?"]
    FewShotScenario -->|Yes| FewRelDataset["FewRel Dataset<br/>1.0 and 2.0"]
    
    DatasetNeeds --> AccessMethod["Access via OpenNRE<br/>JSON Format<br/>Lines 16"]
```

Sources: [README.md:14-34]()

## Implementation Pathway

### Connection to OpenNRE Framework

The repository serves as a bridge between research literature and practical implementation:

```mermaid
graph TD
    ResearchPaper["Select Paper from README"] --> MethodCategory["Identify Method Category"]
    MethodCategory --> ImplementationCheck["Check OpenNRE Support"]
    
    ImplementationCheck -->|Supported| OpenNREDownload["Download from OpenNRE<br/>github.com/thunlp/OpenNRE"]
    ImplementationCheck -->|Not Supported| CustomImplementation["Custom Implementation<br/>Using Paper Details"]
    
    OpenNREDownload --> DatasetAccess["Access Datasets<br/>JSON Format"]
    OpenNREDownload --> PretrainedModels["Use Pretrained Models"]
    OpenNREDownload --> TrainingFramework["Easy Training Framework"]
    
    DatasetAccess --> ExperimentSetup["Set Up Experiments"]
    PretrainedModels --> ExperimentSetup
    TrainingFramework --> ExperimentSetup
```

Sources: [README.md:6](), [README.md:16]()

### Research Implementation Steps

1. **Literature Review Phase**
   - Start with [README.md:8-12]() review papers for background
   - Navigate to relevant method category in [README.md:36-215]()
   - Cross-reference with [nrepapers.bib:1-272]() for detailed citations

2. **Method Selection Phase**
   - Compare approaches within chosen category
   - Consider dataset requirements and availability
   - Evaluate implementation complexity

3. **Implementation Phase**
   - Access OpenNRE framework for supported methods
   - Download datasets in JSON format from OpenNRE
   - Set up training and evaluation pipeline

4. **Citation Phase**
   - Use appropriate BibTeX entries from [nrepapers.bib:1-272]()
   - Reference original papers for methodology details

## Common Research Scenarios

### Scenario 1: Starting NRE Research

```mermaid
flowchart TD
    NewResearcher["New to NRE Research"] --> ReadReviews["Read Survey Papers<br/>README Lines 8-12"]
    ReadReviews --> UnderstandEvolution["Study Method Evolution<br/>Pattern → Statistical → Neural"]
    UnderstandEvolution --> ChooseEntry["Choose Entry Point"]
    
    ChooseEntry --> ModernApproach["Modern Neural Methods<br/>README Lines 81-137"]
    ChooseEntry --> FoundationalStudy["Traditional Methods<br/>README Lines 38-80"]
    
    ModernApproach --> CNNStart["Start with CNN Methods<br/>Zeng et al. 2014"]
    ModernApproach --> AttentionStart["Start with Attention<br/>Lin et al. 2016"]
    
    CNNStart --> OpenNREImplementation["Implement via OpenNRE"]
    AttentionStart --> OpenNREImplementation
```

### Scenario 2: Addressing Data Scarcity

```mermaid
flowchart TD
    DataScarcity["Limited Labeled Data"] --> DistantSupervisionSection["Distant Supervision<br/>README Lines 138-175"]
    DataScarcity --> FewShotSection["Few-Shot Learning<br/>README Lines 176-182"]
    
    DistantSupervisionSection --> NoiseHandling["Noise Handling Methods<br/>Attention/RL/Adversarial"]
    DistantSupervisionSection --> NYTDataset["NYT Dataset<br/>README Line 26"]
    
    FewShotSection --> FewRelDataset["FewRel Dataset<br/>README Line 30"]
    FewShotSection --> PrototypicalNetworks["Prototypical Networks<br/>Gao et al. 2019"]
```

### Scenario 3: Advanced Applications

For specialized applications beyond basic relation extraction:

| Application Type | Repository Section | Key Papers | Dataset |
|------------------|-------------------|------------|---------|
| **Document-Level** | [README.md:184-196]() | Yao et al. 2019 (DocRED) | DocRED |
| **Open IE** | [README.md:198-206]() | Banko et al. 2007, Fader et al. 2011 | Custom |
| **Relation Discovery** | [README.md:208-214]() | Yao et al. 2011, Wu et al. 2019 | Unsupervised |
| **Cross-Lingual** | [README.md:162-164]() | Verga et al. 2016, Wang et al. 2018 | Multilingual |

Sources: [README.md:184-214]()

## Citation and Bibliography Usage

### BibTeX Integration Workflow

The bibliography file provides ready-to-use citations for academic writing:

```mermaid
graph LR
    PaperSelection["Select Paper from README"] --> FindBibEntry["Locate in nrepapers.bib"]
    FindBibEntry --> CopyBibTeX["Copy BibTeX Entry"]
    CopyBibTeX --> AcademicPaper["Include in Academic Writing"]
    
    FindBibEntry --> CheckCitation["Verify Citation Details"]
    CheckCitation --> CrossReference["Cross-Reference with README"]
```

### Key Citation Categories

- **Foundational Papers**: [nrepapers.bib:9-34]() - Early distant supervision and multi-instance learning
- **Neural Revolution**: [nrepapers.bib:45-75]() - CNN and attention mechanisms  
- **Advanced Techniques**: [nrepapers.bib:77-112]() - Adversarial training and reinforcement learning
- **Recent Developments**: [nrepapers.bib:245-272]() - Few-shot learning and document-level extraction

Sources: [nrepapers.bib:1-272]()

This guide provides the foundation for navigating the NREPapers repository effectively. The systematic organization enables researchers to quickly locate relevant papers, understand methodological progressions, access implementation resources, and properly cite academic work in the Neural Relation Extraction field.
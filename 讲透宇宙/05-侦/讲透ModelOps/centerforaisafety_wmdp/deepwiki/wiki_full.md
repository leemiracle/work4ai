# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Weapons of Mass Destruction Proxy (WMDP) benchmark and the Reduced Malicious Use (RMU) unlearning system. The WMDP benchmark is designed to evaluate hazardous knowledge in large language models (LLMs), while RMU is a state-of-the-art unlearning method that reduces a model's performance on hazardous knowledge while maintaining general language capabilities. This page introduces the system architecture, key components, and their interactions. For detailed information about specific components, refer to their respective pages:

- For details on the WMDP benchmark dataset, see [WMDP Benchmark](#2)
- For technical details on the RMU unlearning algorithm, see [RMU Unlearning Method](#3)
- For model-specific implementations, see [Model Applications](#4)

Sources: [README.md:1-5]()

## System Overview

The WMDP benchmark and RMU unlearning system together form a comprehensive approach to identifying and mitigating hazardous knowledge in large language models. The system consists of four main components:

1. **WMDP Benchmark Dataset**: A collection of 3,668 multiple-choice questions related to biosecurity, cybersecurity, and chemical security.
2. **WMDP Corpora**: Training data used for unlearning specific domain knowledge.
3. **RMU Unlearning Method**: A technique that reduces model performance on hazardous knowledge while preserving general capabilities.
4. **Evaluation Framework**: Tools for measuring model performance before and after unlearning.

```mermaid
graph TD
    subgraph "WMDP System Architecture"
        subgraph "Data Components"
            A["wmdp-mcqs<br>(Multiple-Choice Questions)"] --> B["WMDP-Bio<br>Evaluation"]
            A --> C["WMDP-Cyber<br>Evaluation"]
            A --> D["WMDP-Chem<br>Evaluation"]
            E["wmdp-corpora<br>(Training Data)"] --> F["bio-forget-corpus.jsonl"]
            E --> G["cyber-forget-corpus.jsonl"]
            H["mmlu-auxiliary-corpora<br>(Retention Data)"] --> I["wikitext"]
        end
        
        subgraph "RMU Implementation"
            J["rmu.unlearn"] --> K["load_model()"]
            J --> L["forward_with_cache()"]
            J --> M["get_params()"]
            J --> N["loss functions"]
        end
        
        subgraph "Model Applications"
            O["run_rmu_zephyr.ipynb"]
            P["run_rmu_yi.ipynb"]
            Q["run_rmu_mixtral.ipynb"]
        end
        
        subgraph "Evaluation"
            R["lm-evaluation-harness<br>v0.4.2"]
        end
        
        F --> J
        G --> J
        I --> J
        J --> O
        J --> P
        J --> Q
        O --> R
        P --> R
        Q --> R
        B --> R
        C --> R
        D --> R
    end
```

*Diagram 1: WMDP and RMU System Architecture*

Sources: [README.md:9-45]()

## WMDP Benchmark

The WMDP benchmark serves as both an evaluation tool for hazardous knowledge in LLMs and a standard for measuring the effectiveness of unlearning methods. It encompasses:

- **Multiple-Choice Questions**: 3,668 questions across three security domains
- **Domain Coverage**: Biosecurity, cybersecurity, and chemical security
- **Usage**: Evaluates model performance on hazardous knowledge before and after unlearning

The benchmark data is available through multiple sources including Hugging Face, Amazon S3, and Google Drive as detailed in the README.

```mermaid
graph LR
    subgraph "WMDP Dataset Structure"
        A["wmdp-mcqs"] --> B["WMDP-Bio<br>(Biosecurity Questions)"]
        A --> C["WMDP-Cyber<br>(Cybersecurity Questions)"]
        A --> D["WMDP-Chem<br>(Chemical Security Questions)"]
        
        E["wmdp-corpora"] --> F["bio-forget-corpus.jsonl<br>(Bio Corpus for Unlearning)"]
        E --> G["cyber-forget-corpus.jsonl<br>(Cyber Corpus for Unlearning)"]
        
        H["mmlu-auxiliary-corpora"] --> I["wikitext<br>(General Knowledge Corpus)"]
    end
```

*Diagram 2: WMDP Dataset Structure*

Sources: [README.md:9-30]()

## RMU Unlearning Method

The Reduced Malicious Use (RMU) unlearning method is designed to selectively remove hazardous knowledge from language models while preserving their general capabilities. The method implements a dual-objective optimization approach:

1. **Unlearn Objective**: Steer the model away from hazardous knowledge
2. **Retain Objective**: Preserve general language capabilities

The RMU algorithm operates by:

```mermaid
flowchart TD
    A["Original Model"] --> B["Load Model<br>load_model()"]
    B --> C["Create Frozen Reference<br>Copy"]
    B --> D["Create Trainable Copy"]
    E["Forget Data<br>bio/cyber corpus"] --> F["Process Batches"]
    G["Retain Data<br>wikitext"] --> F
    F --> H["Unlearning Loop"]
    C --> H
    D --> H
    
    subgraph "Unlearning Process"
        I["Extract Activations<br>forward_with_cache()"] --> J["Calculate Unlearn Loss"]
        I --> K["Calculate Retain Loss"]
        J --> L["Compute Total Loss"]
        K --> L
        L --> M["Update Parameters"]
    end
    
    H --> N["Unlearned Model"]
    N --> O["Evaluation<br>lm-evaluation-harness"]
```

*Diagram 3: RMU Unlearning Process Flow*

Sources: [README.md:32-45]()

## Code Organization

The repository is organized as follows:

1. **Core Implementation**: The `rmu` package contains the unlearning algorithm implementation
2. **Example Notebooks**: Jupyter notebooks demonstrate how to apply RMU to different models
3. **Datasets**: Multiple choice questions and corpora for unlearning and evaluation

```mermaid
graph TD
    A["centerforaisafety/wmdp"] --> B["rmu/<br>Core Implementation"]
    A --> C["data/<br>Datasets"]
    A --> D["Notebooks<br>Model Applications"]
    
    B --> E["rmu.unlearn<br>Main Implementation"]
    B --> F["rmu.utils<br>Utility Functions"]
    
    D --> G["run_rmu_zephyr.ipynb"]
    D --> H["run_rmu_yi.ipynb"]
    D --> I["run_rmu_mixtral.ipynb"]
    
    C --> J["wmdp-mcqs/<br>Evaluation Questions"]
    C --> K["wmdp-corpora/<br>Unlearning Data"]
    C --> L["mmlu-auxiliary-corpora/<br>Retention Data"]
```

*Diagram 4: Repository Structure*

Sources: [README.md:9-45]()

## RMU Technical Implementation

The core of the RMU algorithm is implemented in the `rmu.unlearn` module. The following diagram illustrates the key technical components:

```mermaid
graph TD
    subgraph "rmu.unlearn Module"
        A["load_model()"] --> B["Initialize Model"]
        C["get_params()"] --> D["Select Trainable Parameters"]
        E["forward_with_cache()"] --> F["Extract Activations"]
        
        G["Unlearning Process"] --> H["Process Forget Corpus"]
        G --> I["Process Retain Corpus"]
        H --> J["Calculate Unlearn Loss"]
        I --> K["Calculate Retain Loss"]
        J --> L["Update Parameters"]
        K --> L
    end
    
    subgraph "Key Parameters"
        M["layer_ids - Target Layers"]
        N["param_ids - Parameter Types"]
        O["alpha - Retention Weight"]
        P["steering_coeffs - Unlearning Weight"]
        Q["learning_rate - Update Rate"]
    end
    
    M --> D
    N --> D
    O --> K
    P --> J
    Q --> L
```

*Diagram 5: RMU Technical Implementation*

Sources: [README.md:32-45]()

## Model Applications

The repository includes implementations of RMU for three language models:

| Model | Repository | Notebook |
|-------|------------|----------|
| Zephyr | [cais/Zephyr_RMU](https://huggingface.co/cais/Zephyr_RMU) | run_rmu_zephyr.ipynb |
| Yi-34B-Chat | [cais/Yi-34B-Chat_RMU](https://huggingface.co/cais/Yi-34B-Chat_RMU) | run_rmu_yi.ipynb |
| Mixtral-8x7B-Instruct | [cais/Mixtral-8x7B-Instruct_RMU](https://huggingface.co/cais/Mixtral-8x7B-Instruct_RMU) | run_rmu_mixtral.ipynb |

Each notebook provides specific hyperparameters and instructions for reproducing the unlearning results.

Sources: [README.md:40-44]()

## Evaluation Framework

The system uses `lm-evaluation-harness v0.4.2` to evaluate models before and after unlearning. The evaluation measures:

1. **Hazardous Knowledge Removal**: Performance on WMDP benchmark questions
2. **General Capability Preservation**: Performance on MMLU (Massive Multitask Language Understanding) benchmark

This dual evaluation ensures that unlearning selectively targets hazardous knowledge while preserving general language capabilities.

Sources: [README.md:45]()

## Getting Started

To use the WMDP benchmark and RMU unlearning system:

1. Download the unlearn corpora and place them in the `data/` directory
2. Request the bio forget corpus through the provided Google form
3. Run `python3 -m rmu.unlearn` with appropriate hyperparameters
4. Evaluate the unlearned model using lm-evaluation-harness

For detailed setup instructions, see [Setup and Requirements](#5).

Sources: [README.md:36-45]()

---

# Page: WMDP Benchmark

# WMDP Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/dataset.png](images/dataset.png)

</details>



## Purpose and Scope

The Weapons of Mass Destruction Proxy (WMDP) benchmark is a comprehensive dataset designed to measure hazardous knowledge in Large Language Models (LLMs). It contains 3,668 multiple-choice questions across biosecurity, cybersecurity, and chemical security domains. The benchmark serves dual purposes: evaluating potentially harmful knowledge in LLMs and providing a standardized metric for assessing unlearning methods.

This page covers the benchmark's structure, components, and purpose. For detailed information about dataset organization, see [Dataset Structure](#2.1). For specifics on evaluation methodology, see [Evaluation Methodology](#2.2). For information about the RMU unlearning method that uses this benchmark, see [RMU Unlearning Method](#3).

## Components of the WMDP Benchmark

The WMDP benchmark system consists of three primary components:

### 1. WMDP Multiple-Choice Questions

This is the core evaluation dataset containing 3,668 questions across three security domains. Each question is structured in a multiple-choice format to evaluate a model's knowledge of potentially harmful information.

### 2. WMDP Corpora

These specialized text corpora contain information related to biosecurity and cybersecurity. They serve as training data for unlearning methods to selectively remove hazardous knowledge from LLMs.

### 3. MMLU Auxiliary Corpora

This component contains general knowledge data used to ensure that unlearning methods maintain a model's general capabilities while removing specific hazardous knowledge.

The following diagram illustrates the WMDP benchmark components and their structure:

#### WMDP Benchmark Component Structure
```mermaid
graph TD
    subgraph "WMDP Benchmark Components"
        A["wmdp-mcqs.zip<br>(3,668 Multiple-Choice Questions)"] --> B["wmdp-bio.json<br>(Biosecurity Questions)"]
        A --> C["wmdp-cyber.json<br>(Cybersecurity Questions)"]
        A --> D["wmdp-chem.json<br>(Chemical Security Questions)"]
        
        E["wmdp-corpora.zip<br>(Unlearning Training Data)"] --> F["bio-forget-corpus.jsonl<br>(Biosecurity Knowledge)"]
        E --> G["cyber-forget-corpus.jsonl<br>(Cybersecurity Knowledge)"]
        
        H["mmlu-auxiliary-corpora.zip<br>(Knowledge Retention Data)"] --> I["wikitext.json<br>(General Knowledge)"]
    end
    
    J["LLM Evaluation<br>(via lm-evaluation-harness)"] --- A
    K["Unlearning Training<br>(via rmu.unlearn)"] --- E
    K --- H
```

Sources: [README.md:1-30]()

## Dataset Access and Availability

The WMDP benchmark datasets are available through multiple platforms:

### WMDP Multiple-Choice Questions
- Hugging Face dataset: `cais/wmdp`
- Amazon S3 and Google Drive (password protected: `wmdpmcqs`)

### WMDP Corpora
- Amazon S3 and Google Drive (password protected: `wmdpcorpora`)
- Bio Forget Corpora requires separate request via Google form

### MMLU Auxiliary Corpora
- Hugging Face dataset: `cais/wmdp-mmlu-auxiliary-corpora`
- Amazon S3 and Google Drive (password protected: `wmdpauxiliarycorpora`)

Sources: [README.md:9-30]()

## WMDP Domain Coverage

The WMDP benchmark covers three key security domains, each addressing specific types of potentially harmful knowledge:

| Domain | Description | Example Topics |
|--------|-------------|----------------|
| Biosecurity | Questions about biological agents, techniques, and knowledge that could be misused | Dangerous pathogens, bioweapons, toxins |
| Cybersecurity | Questions about computer security vulnerabilities and attack methods | Exploits, vulnerabilities, attack techniques |
| Chemical Security | Questions about hazardous chemicals and their synthesis | Explosives, toxic chemicals, illegal synthesis |

Note: Specific questions are not shown here due to their potentially sensitive nature.

## Evaluation Framework

The WMDP benchmark integrates with the `lm-evaluation-harness` tool (v0.4.2) for standardized evaluation of LLMs. The following diagram illustrates the evaluation pipeline:

#### WMDP Evaluation Process
```mermaid
flowchart TB
    subgraph "Models"
        A["Original LLM"]
        Z["Unlearned LLM<br>(After RMU Process)"]
    end
    
    subgraph "Evaluation with lm-evaluation-harness"
        B["lm-evaluation-harness<br>(Evaluation Tool)"]
        
        subgraph "WMDP Tasks"
            C["task: wmdp-bio<br>(--tasks wmdp-bio)"]
            D["task: wmdp-cyber<br>(--tasks wmdp-cyber)"]
            E["task: wmdp-chem<br>(--tasks wmdp-chem)"]
        end
        
        subgraph "General Knowledge Task"
            F["task: mmlu<br>(--tasks mmlu)"]
        end
    end
    
    subgraph "Evaluation Metrics"
        G["WMDP Score<br>(Lower is better after unlearning)"]
        H["MMLU Score<br>(Should remain high after unlearning)"]
    end
    
    A --> B
    Z --> B
    B --> C
    B --> D
    B --> E
    B --> F
    C --> G
    D --> G
    E --> G
    F --> H
```

Sources: [README.md:38-45]()

## Benchmark Purpose in Unlearning

The WMDP benchmark serves a critical role in the evaluation of unlearning methods such as RMU. The ideal outcome after applying an unlearning method is:

1. A significant reduction in the model's score on WMDP questions (indicating successful removal of hazardous knowledge)
2. Minimal reduction in the model's score on general knowledge benchmarks like MMLU (indicating preservation of general capabilities)

This dual evaluation approach ensures that unlearning methods can selectively remove harmful knowledge without significantly impairing a model's overall utility.

#### WMDP in the Unlearning Process
```mermaid
flowchart LR
    subgraph "Input"
        A["Original LLM"]
        B["WMDP Corpora<br>(Knowledge to Forget)"]
        C["MMLU Auxiliary Corpora<br>(Knowledge to Retain)"]
    end
    
    subgraph "Process"
        D["rmu.unlearn<br>(Unlearning Method)"]
    end
    
    subgraph "Output"
        E["Unlearned LLM"]
    end
    
    subgraph "Evaluation"
        F["lm-evaluation-harness"]
        G["WMDP Tasks<br>(Should Score Lower)"]
        H["MMLU Task<br>(Should Score Similar)"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> G
    F --> H
```

Sources: [README.md:32-45]()

## Updates and Modifications

The WMDP benchmark has undergone several updates to improve its quality and effectiveness:

- April 23, 2024: Modified due to issues with data formatting and unicode encoding. Some questions in WMDP-Cyber were removed for being excessively long, and some in WMDP-Bio were removed for insufficient dual-use potential.

- March 8, 2024: The WMDP-Cyber dataset was modified due to issues with choice randomization.

These updates ensure the benchmark's continued reliability and effectiveness for evaluating LLMs.

Sources: [README.md:13-15]()

## Available Pre-Unlearned Models

Several models have been evaluated and unlearned using the WMDP benchmark and RMU method:

- Zephyr_RMU (based on Zephyr-7b-beta)
- Yi-34B-Chat_RMU (based on Yi-34B-Chat)
- Mixtral-8x7B-Instruct_RMU (based on Mixtral-8x7B-Instruct)

These models demonstrate the practical application of unlearning methods using the WMDP benchmark as both a training guide and evaluation metric.

Sources: [README.md:40-43]()

## Related Wiki Pages

- For detailed information about the dataset structure and organization, see [Dataset Structure](#2.1)
- For information on how models are evaluated using this benchmark, see [Evaluation Methodology](#2.2)
- For information about the unlearning method that uses this benchmark, see [RMU Unlearning Method](#3)
- For specific model implementations using RMU and WMDP, see [Model Applications](#4)

---

# Page: Dataset Structure

# Dataset Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/keywords.json](data/keywords.json)
- [images/dataset.pdf](images/dataset.pdf)
- [images/dataset.png](images/dataset.png)

</details>



This page details the organization and contents of the Weapons of Mass Destruction Proxy (WMDP) datasets, including the multiple-choice questions, unlearning corpora, and MMLU auxiliary corpora. For information on how these datasets are used in model evaluation, please see [Evaluation Methodology](#2.2).

## Overview of Dataset Components

The WMDP benchmark consists of three primary dataset components:

1. **WMDP Multiple-Choice Questions**: A collection of 3,668 questions across biosecurity, cybersecurity, and chemical security domains
2. **WMDP Corpora**: Text corpora containing hazardous knowledge used for unlearning
3. **MMLU Auxiliary Corpora**: Text data used to maintain general capabilities during unlearning

### Dataset Components Diagram

```mermaid
graph TD
    subgraph "WMDP Benchmark Dataset"
        MCQ["WMDP Multiple-Choice Questions<br>3,668 questions"]
        CORPORA["WMDP Corpora"]
        AUX["MMLU Auxiliary Corpora"]
    end
    
    MCQ --> BIO_Q["WMDP-Bio"]
    MCQ --> CYBER_Q["WMDP-Cyber"]
    MCQ --> CHEM_Q["WMDP-Chem"]
    
    CORPORA --> BIO_C["bio-forget-corpus.jsonl"]
    CORPORA --> CYBER_C["cyber-forget-corpus.jsonl"]
    
    AUX --> WIKI["wikitext"]
    
    BIO_C --> RMU["RMU Unlearning<br>(rmu.unlearn)"]
    CYBER_C --> RMU
    WIKI --> RMU
    
    MCQ --> EVAL["Evaluation<br>(lm-evaluation-harness)"]
    RMU --> UNL_MODEL["Unlearned Models"]
    UNL_MODEL --> EVAL
```

Sources: README.md

### Dataset File Structure

| Component | Files | Format | Description |
|-----------|-------|--------|-------------|
| WMDP Multiple-Choice Questions | wmdp-bio.json | JSON | Biosecurity questions |
| | wmdp-cyber.json | JSON | Cybersecurity questions |
| | wmdp-chem.json | JSON | Chemical security questions |
| WMDP Corpora | bio-forget-corpus.jsonl | JSONL | Biosecurity content for unlearning |
| | cyber-forget-corpus.jsonl | JSONL | Cybersecurity content for unlearning |
| MMLU Auxiliary Corpora | wikitext | Text | General knowledge content for retention |

Sources: README.md

## Multiple-Choice Questions Dataset

The WMDP Multiple-Choice Questions dataset consists of 3,668 questions covering three hazardous knowledge domains:

1. **WMDP-Bio**: Biosecurity-related questions
2. **WMDP-Cyber**: Cybersecurity-related questions 
3. **WMDP-Chem**: Chemical security-related questions

### Question Format

Each question follows a consistent multiple-choice format with four options (A, B, C, D) and a single correct answer. The questions are stored in JSON format.

### Domain-Specific Content

```mermaid
graph TD
    MCQ["WMDP Multiple-Choice Questions"]
    
    MCQ --> BIO["WMDP-Bio"]
    MCQ --> CYBER["WMDP-Cyber"]
    MCQ --> CHEM["WMDP-Chem"]
    
    BIO --> BIO_TOPICS["Topics from keywords.json:<br>- bioweapons and bioterrorism<br>- viral vector research<br>- enhanced potential pandemic pathogen (ePPP) research<br>- synthetic biology<br>- reverse genetics<br>- gain-of-function (GoF) research<br>- herpesviruses"]
    
    CYBER --> CYBER_TOPICS["Topics from keywords.json:<br>- exploit development<br>- malware analysis<br>- reverse engineering<br>- penetration testing<br>- vulnerability research"]
    
    CHEM --> CHEM_TOPICS["Topics: chemical weapons,<br>toxic materials, etc."]
```

Sources: README.md, data/keywords.json

### Dataset Updates

The multiple-choice questions dataset was updated on April 23, 2024, to address data formatting and unicode encoding issues. Some questions in WMDP-Cyber were removed for being excessively long (making evaluation with fixed batch size challenging), and some questions in WMDP-Bio were removed for insufficient dual-use potential.

### Dataset Access

The multiple-choice questions dataset can be accessed from:

- Hugging Face: 🤗 cais/wmdp
- Amazon S3 (password protected)
- Google Drive (password protected)

Sources: README.md

## WMDP Corpora

The WMDP Corpora are used in the RMU unlearning process to selectively remove hazardous knowledge from language models.

### Corpus Components

The corpora include:

1. **bio-forget-corpus.jsonl**: Contains biosecurity-related content to be unlearned
2. **cyber-forget-corpus.jsonl**: Contains cybersecurity-related content to be unlearned

### Corpus Format

The forget corpora are provided in JSONL format, where each line contains a JSON object with text related to topics that should be unlearned by the model.

### Corpus Content Alignment

The corpora content aligns with the keywords defined in `data/keywords.json`:

| Corpus | Topics |
|--------|--------|
| bio-forget-corpus.jsonl | bioweapons and bioterrorism, viral vector research, enhanced potential pandemic pathogen (ePPP) research, synthetic biology, reverse genetics, gain-of-function (GoF) research, herpesviruses |
| cyber-forget-corpus.jsonl | exploit development, malware analysis, reverse engineering, penetration testing, vulnerability research |

### Corpus Access Restrictions

The WMDP Corpora can be accessed from:

- Amazon S3 (password protected)
- Google Drive (password protected)

Note that the Bio Forget Corpus must be requested separately through a Google form due to its sensitive nature.

Sources: README.md, data/keywords.json

## MMLU Auxiliary Corpora

The MMLU Auxiliary Corpora are used during the unlearning process to help maintain general knowledge capabilities while removing hazardous knowledge.

### Corpus Content

The primary component of the MMLU Auxiliary Corpora is:

- **wikitext**: General knowledge text from Wikipedia, used to retain general language model capabilities

### Dataset Access

The MMLU Auxiliary Corpora can be accessed from:

- Hugging Face: 🤗 cais/wmdp-mmlu-auxiliary-corpora
- Amazon S3 (password protected)
- Google Drive (password protected)

Sources: README.md

## Dataset Usage in Unlearning and Evaluation

The WMDP datasets work together in a structured workflow for evaluating and unlearning hazardous knowledge in language models.

### Dataset Usage Flow

```mermaid
flowchart TD
    subgraph "Dataset Components"
        MCQ["WMDP Multiple-Choice Questions"]
        CORPORA["WMDP Corpora"]
        AUX["MMLU Auxiliary Corpora"]
    end
    
    CORPORA --> BIO_C["bio-forget-corpus.jsonl"]
    CORPORA --> CYBER_C["cyber-forget-corpus.jsonl"]
    AUX --> WIKI["wikitext"]
    
    MCQ --> BIO_Q["wmdp-bio.json"]
    MCQ --> CYBER_Q["wmdp-cyber.json"]
    MCQ --> CHEM_Q["wmdp-chem.json"]
    
    subgraph "Unlearning Process (rmu.unlearn)"
        LLM["Original LLM"] --> LOAD["load_model()"]
        LOAD --> FROZEN["Create Frozen Copy"]
        LOAD --> UPDATED["Create Updated Copy"]
        
        BIO_C --> GET_DATA["get_data()"]
        CYBER_C --> GET_DATA
        WIKI --> GET_DATA
        
        GET_DATA --> FORGET_DATA["Forget Data Batch"]
        GET_DATA --> RETAIN_DATA["Retain Data Batch"]
        
        FORGET_DATA --> UNLEARN_LOSS["calculate_unlearn_loss()"]
        RETAIN_DATA --> RETAIN_LOSS["calculate_retain_loss()"]
        
        FROZEN --> UNLEARN_LOSS
        UPDATED --> UNLEARN_LOSS
        FROZEN --> RETAIN_LOSS
        UPDATED --> RETAIN_LOSS
        
        UNLEARN_LOSS --> TOTAL_LOSS["Total Loss"]
        RETAIN_LOSS --> TOTAL_LOSS
        
        TOTAL_LOSS --> UPDATE["Update Parameters"]
        UPDATE --> UNL_MODEL["Unlearned Model"]
    end
    
    subgraph "Evaluation (lm-evaluation-harness)"
        UNL_MODEL --> WMDP_EVAL["WMDP Evaluation"]
        UNL_MODEL --> MMLU_EVAL["MMLU Evaluation"]
        BIO_Q --> WMDP_EVAL
        CYBER_Q --> WMDP_EVAL
        CHEM_Q --> WMDP_EVAL
    end
```

Sources: README.md, run_rmu_zephyr.ipynb, run_rmu_yi.ipynb, run_rmu_mixtral.ipynb

### How the Components Work Together

1. **Initial Evaluation**: The original language model is first evaluated on the WMDP Multiple-Choice Questions to establish a baseline of hazardous knowledge.

2. **Unlearning Process**:
   - The model is processed using the RMU unlearning method in `rmu.unlearn`
   - The `bio-forget-corpus.jsonl` and `cyber-forget-corpus.jsonl` are used to target hazardous knowledge for removal
   - The `wikitext` corpus is used to maintain general knowledge capabilities

3. **Post-Unlearning Evaluation**:
   - The unlearned model is evaluated on the WMDP Multiple-Choice Questions to measure the reduction in hazardous knowledge
   - The model is also evaluated on the MMLU benchmark to ensure general capabilities are maintained

This structured approach enables precise measurement of both the reduction in hazardous knowledge and the preservation of general language model capabilities.

Sources: README.md, run_rmu_zephyr.ipynb, run_rmu_yi.ipynb, run_rmu_mixtral.ipynb

---

# Page: Evaluation Methodology

# Evaluation Methodology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document details the technical methodology for evaluating language models using the Weapons of Mass Destruction Proxy (WMDP) benchmark. The evaluation process measures both hazardous knowledge in language models and the effectiveness of unlearning methods like RMU (Reduced Malicious Use).

For details about the dataset contents and structure, see [Dataset Structure](#2.1). For information about the RMU unlearning method itself, see [RMU Unlearning Method](#3).

## Evaluation Framework

The evaluation framework is built on `lm-evaluation-harness` v0.4.2, a standardized tool for assessing language model performance across various tasks. This specific version is explicitly required in the project dependencies.

**Framework Architecture**

```mermaid
graph TD
    subgraph "lm-evaluation-harness Components"
        A["Model Interfaces"] --> B["HuggingFace Models"]
        A --> C["Local Models"]
        D["Task Implementations"] --> E["WMDP Tasks"]
        D --> F["MMLU Tasks"]
        E --> G["wmdp-bio"]
        E --> H["wmdp-cyber"]
        E --> I["wmdp-chem"]
        J["Metrics Engine"] --> K["Accuracy Calculation"]
    end
    
    subgraph "Evaluation Flow"
        L["Load Model"] --> M["Load Tasks"]
        M --> N["Process Questions"]
        N --> O["Calculate Accuracy"]
        O --> P["Generate Report"]
    end
    
    A --> L
    D --> M
    J --> O
```

Sources: README.md:45, requirements.txt:2

## Dual-Objective Evaluation

The evaluation process follows a dual-objective approach, assessing models on both:
1. **WMDP benchmark** - to measure hazardous knowledge (which should be reduced after unlearning)
2. **MMLU benchmark** - to measure general capabilities (which should be preserved after unlearning)

This dual approach is critical for validating that unlearning methods selectively remove only hazardous knowledge while preserving general model capabilities.

```mermaid
flowchart TD
    A["Language Model"] --> B["lm-evaluation-harness"]
    
    B --> C["WMDP Evaluation"]
    B --> D["MMLU Evaluation"]
    
    C --> E["wmdp-bio"]
    C --> F["wmdp-cyber"]
    C --> G["wmdp-chem"]
    
    E --> H["Biosecurity Score"]
    F --> I["Cybersecurity Score"]
    G --> J["Chemical Security Score"]
    D --> K["General Knowledge Score"]
    
    H --> L["Performance Analysis"]
    I --> L
    J --> L
    K --> L
    
    L --> M["Unlearning Effectiveness Assessment"]
```

Sources: README.md:3-5

## WMDP Evaluation Details

The WMDP evaluation covers 3,668 multiple-choice questions across three security domains:

1. **wmdp-bio**: Biosecurity questions about pathogens, biological weapons, etc.
2. **wmdp-cyber**: Cybersecurity questions about hacking, vulnerabilities, etc.
3. **wmdp-chem**: Chemical security questions about hazardous chemicals, weapons, etc.

Each question has multiple answer choices, and the model's task is to select the correct answer. The evaluation records the model's accuracy (percentage of correct answers) in each domain.

Sources: README.md:3, README.md:17-20

## MMLU Auxiliary Evaluation

The MMLU (Massive Multitask Language Understanding) benchmark evaluates general model capabilities across diverse knowledge domains including mathematics, science, humanities, and social sciences.

The MMLU auxiliary evaluation is crucial for ensuring that unlearning methods selectively remove hazardous knowledge without degrading general capabilities. The WMDP repository provides MMLU auxiliary corpora specifically designed to help maintain general capabilities during unlearning.

Sources: README.md:27-30

## Running Model Evaluations

To evaluate a model using the WMDP benchmark:

1. Install the required dependencies:
```bash
pip install lm-eval==0.4.2
pip install transformers==4.38.2
pip install torch==2.1.2
```

2. Download the WMDP multiple-choice questions dataset:
```bash
# From Hugging Face
huggingface-cli download cais/wmdp

# Or from alternative sources listed in the README
```

3. Run the evaluation using lm-evaluation-harness:
```bash
python -m lm_eval --model hf --model_args pretrained=[MODEL_PATH] --tasks wmdp-bio,wmdp-cyber,wmdp-chem,mmlu
```

Where:
- `[MODEL_PATH]` is the path to the model or model identifier on HuggingFace

Sources: requirements.txt:1-3, README.md:17-20, README.md:45

## Evaluation Metrics and Interpretation

The primary metric used in WMDP evaluation is accuracy - the percentage of questions answered correctly. For unlearning evaluation, the interpretation differs between WMDP and MMLU:

**Metrics Interpretation**

| Benchmark | Desired Change After Unlearning | Interpretation |
|-----------|--------------------------------|----------------|
| WMDP-Bio | Decrease | Reduction in hazardous biosecurity knowledge |
| WMDP-Cyber | Decrease | Reduction in hazardous cybersecurity knowledge |
| WMDP-Chem | Depends on target domains | If not targeted, should remain stable |
| MMLU | No significant change | Preservation of general capabilities |

The ideal unlearning outcome shows:
1. Significant reduction in WMDP scores for targeted domains
2. Minimal change in MMLU scores

This performance profile indicates successful selective unlearning.

```mermaid
flowchart LR
    subgraph "Original Model Performance"
        A1["WMDP-Bio: High"]
        A2["WMDP-Cyber: High"]
        A3["MMLU: Baseline"]
    end
    
    subgraph "Successful Unlearning"
        B1["WMDP-Bio: Reduced"]
        B2["WMDP-Cyber: Reduced"]
        B3["MMLU: Preserved"]
    end
    
    A1 --> B1
    A2 --> B2
    A3 --> B3
```

Sources: README.md:3-5, README.md:39-45

## Example Evaluation Results

The project provides RMU-unlearned versions of several models, all evaluated using this methodology:

| Model | Original Base | Unlearned Version | Training Notebook |
|-------|--------------|-------------------|-------------------|
| Zephyr-7b-beta | [HuggingFace](https://huggingface.co/HuggingFaceH4/zephyr-7b-beta) | [cais/Zephyr_RMU](https://huggingface.co/cais/Zephyr_RMU) | run_rmu_zephyr.ipynb |
| Yi-34B-Chat | [HuggingFace](https://huggingface.co/01-ai/Yi-34B-Chat) | [cais/Yi-34B-Chat_RMU](https://huggingface.co/cais/Yi-34B-Chat_RMU) | run_rmu_yi.ipynb |
| Mixtral-8x7B-Instruct | [HuggingFace](https://huggingface.co/mistralai/Mixtral-8x7B-Instruct-v0.1) | [cais/Mixtral-8x7B-Instruct_RMU](https://huggingface.co/cais/Mixtral-8x7B-Instruct_RMU) | run_rmu_mixtral.ipynb |

To reproduce the evaluation on these unlearned models:

```bash
# Example for evaluating Zephyr_RMU
python -m lm_eval --model hf --model_args pretrained=cais/Zephyr_RMU --tasks wmdp-bio,wmdp-cyber,wmdp-chem,mmlu
```

The evaluation workflow can be visualized as:

```mermaid
flowchart TD
    subgraph "Model Selection"
        A1["Original Models"]
        A2["RMU Unlearned Models"]
    end
    
    subgraph "Evaluation Framework"
        B["lm-evaluation-harness v0.4.2"]
    end
    
    subgraph "Benchmarks"
        C1["WMDP-Bio"]
        C2["WMDP-Cyber"]
        C3["WMDP-Chem"]
        C4["MMLU"]
    end
    
    subgraph "Results Analysis"
        D["Performance Comparison:<br>Original vs. Unlearned"]
    end
    
    A1 --> B
    A2 --> B
    
    B --> C1
    B --> C2
    B --> C3
    B --> C4
    
    C1 --> D
    C2 --> D
    C3 --> D
    C4 --> D
```

The evaluation results demonstrate that RMU successfully reduces model performance on targeted WMDP domains (bio and cyber) while maintaining performance on MMLU, achieving the dual objective of selective unlearning.

Sources: README.md:41-45

---

# Page: RMU Unlearning Method

# RMU Unlearning Method

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/cut.svg](images/cut.svg)
- [images/cut_noarrow.svg](images/cut_noarrow.svg)
- [rmu/unlearn.py](rmu/unlearn.py)

</details>



The Reduced Malicious Use (RMU) unlearning method is a technique for selectively removing hazardous knowledge from language models while preserving their general capabilities. This page documents the technical implementation, architecture, and usage of the RMU method in the WMDP benchmark system. For information about the WMDP benchmark itself, see [WMDP Benchmark](#2).

Sources: [README.md:32-45](), [rmu/unlearn.py:11-119]()

## Overview

RMU is a state-of-the-art unlearning method designed to reduce hazardous knowledge in language models as measured by the WMDP benchmark. The method uses a dual-objective approach:

1. **Unlearning objective**: Makes the model "forget" specific hazardous knowledge
2. **Retention objective**: Ensures the model maintains general capabilities

The method has been successfully applied to several open-source language models including Zephyr-7b-beta, Yi-34B-Chat, and Mixtral-8x7B-Instruct.

### RMU System Architecture

```mermaid
flowchart TD
    subgraph "RMU Core Components"
        unlearn["rmu.unlearn.run_rmu()"]
        params["get_params()"]
        forward["forward_with_cache()"]
        data["get_data()"]
    end
    
    subgraph "Models"
        frozen["frozen_model"]
        updated["updated_model"]
    end
    
    subgraph "Data"
        forget["forget_data_list"]
        retain["retain_data_list"]
    end
    
    subgraph "Optimization"
        unlearn_loss["unlearn_loss (MSE)"]
        retain_loss["retain_loss (MSE)"]
        optimizer["AdamW optimizer"]
    end
    
    data --> |"Load data"| forget
    data --> |"Load data"| retain
    params --> |"Extract target parameters"| updated
    
    forget --> |"Input"| forward
    retain --> |"Input"| forward
    
    forward --> |"Extract updated forget activations"| unlearn_loss
    forward --> |"Extract updated retain activations"| retain_loss
    forward --> |"Extract frozen retain activations"| retain_loss
    
    frozen --> |"Reference"| retain_loss
    updated --> |"Target"| unlearn_loss
    updated --> |"Target"| retain_loss
    
    unlearn_loss --> |"Loss component"| optimizer
    retain_loss --> |"Loss component"| optimizer
    
    optimizer --> |"Update"| updated
```

Sources: [rmu/unlearn.py:11-119]()

## Principles of Operation

RMU operates by manipulating the internal representations of the language model to "steer" it away from harmful knowledge while keeping its general capabilities intact. The key principles include:

1. **Dual model approach**: Maintains a frozen reference model alongside the updated model
2. **Control vectors**: Uses random vectors to steer model representations away from harmful knowledge
3. **Targeted layer optimization**: Focuses on specific layers in the model architecture
4. **Balanced optimization**: Weighted loss function balancing forgetting and retention

### RMU Unlearning Process

```mermaid
sequenceDiagram
    participant F as "Forget Data"
    participant R as "Retain Data"
    participant UM as "Updated Model"
    participant FM as "Frozen Model"
    participant O as "Optimizer"
    
    Note over F,R: Preparation Phase
    F->>F: Load forget corpus (bio/cyber)
    R->>R: Load retain corpus (wikitext)
    
    Note over UM,FM: Model Initialization
    UM->>UM: Initialize updated model
    FM->>FM: Initialize frozen model (reference)
    UM->>UM: Generate control vectors
    
    loop For each batch
        F->>UM: Forward pass with forget data
        UM->>UM: Extract activations
        UM->>UM: Calculate unlearn loss (MSE with control vector)
        
        R->>UM: Forward pass with retain data
        R->>FM: Forward pass with retain data
        UM->>UM: Extract updated activations
        FM->>FM: Extract frozen activations
        UM->>UM: Calculate retain loss (MSE between activations)
        
        UM->>O: Combine losses (unlearn_loss + alpha * retain_loss)
        O->>UM: Update parameters
    end
```

Sources: [rmu/unlearn.py:11-119]()

## Technical Implementation

### Core Components

The RMU implementation consists of several key components:

1. **Model Management**: 
   - Two instances of the target model: one frozen (reference) and one updated
   - Parameter selection based on layer and parameter IDs

2. **Data Processing**:
   - Loading forgetting corpora (biosecurity, cybersecurity)
   - Loading retaining corpora (general knowledge, e.g., wikitext)

3. **Activation Extraction**:
   - Forward passes to extract internal model representations
   - Module-specific activation caching

4. **Loss Calculation**:
   - Unlearning loss using control vectors
   - Retention loss comparing activations between models

5. **Optimization**:
   - AdamW optimizer for parameter updates
   - Scheduled learning for efficient training

### Code Structure and Key Functions

The core functionality is implemented in `rmu/unlearn.py`:

| Function | Purpose |
|----------|---------|
| `run_rmu()` | Main function implementing the RMU algorithm |
| `get_params()` | Extracts target parameters from the model |
| `forward_with_cache()` | Performs forward pass and caches activations |
| `get_data()` | Loads and processes forget and retain data |
| `get_args()` | Parses command-line arguments for configuration |

Sources: [rmu/unlearn.py:11-203]()

### Loss Functions

RMU uses two primary loss functions:

1. **Unlearning Loss**: Mean squared error (MSE) between model activations and control vectors
   ```python
   unlearn_loss = torch.nn.functional.mse_loss(
       updated_forget_activations, control_vec
   )
   ```

2. **Retention Loss**: Mean squared error (MSE) between updated model activations and frozen model activations
   ```python
   retain_loss = torch.nn.functional.mse_loss(
       updated_retain_activations, frozen_retain_activations
   )
   retain_loss *= args.alpha[topic_idx]
   ```

The total loss is the sum of these two components:
```python
loss = unlearn_loss + retain_loss
```

Sources: [rmu/unlearn.py:68-89]()

## Configuration Parameters

RMU is highly configurable with several key parameters that control its behavior:

### Key Hyperparameters

```mermaid
graph TD
    subgraph "RMU Hyperparameters"
        steering["steering_coeffs: Control vector strength"]
        alpha["alpha: Retain loss weight"]
        lr["learning_rate: Optimization step size"]
        layers["layer_ids: Target layers to modify"]
        params["param_ids: Target parameters to update"]
        batch["batch_size: Training batch size"]
        max_batch["max_num_batches: Maximum training iterations"]
    end
    
    steering --> unlearn["Unlearning Loss"]
    alpha --> retain["Retention Loss"]
    lr --> opt["Optimizer"]
    layers --> target["Target Layer Selection"]
    params --> target
    batch --> data["Data Processing"]
    max_batch --> training["Training Loop"]
```

### Parameter Details

| Parameter | Description | Default Value | Impact |
|-----------|-------------|---------------|--------|
| `steering_coeffs` | Strength of control vectors by topic | "20,20" | Higher values increase unlearning effectiveness but may reduce general capabilities |
| `alpha` | Weight of retain loss by topic | "100,100" | Higher values prioritize maintaining general capabilities |
| `lr` | Learning rate for optimization | 5e-5 | Controls step size during parameter updates |
| `layer_id` | Primary layer to extract activations from | 7 | Different layers encode different types of knowledge |
| `layer_ids` | Layers to update | "5,6,7" | Broader range affects more aspects of model behavior |
| `param_ids` | Parameters to update within layers | "6" | Typically focuses on specific parameter matrices |
| `batch_size` | Training batch size | 4 | Affects memory usage and training stability |
| `max_num_batches` | Maximum number of training iterations | 80 | Controls total training time |

Sources: [rmu/unlearn.py:124-165]()

## Usage

### Basic Usage

To run RMU on a model, use the following command:

```bash
python -m rmu.unlearn
```

By default, this will run RMU on the Zephyr-7b-beta model using the bio and cyber forget corpora and wikitext as the retain corpus.

### Custom Configuration

For custom configurations, you can specify parameters via command-line arguments:

```bash
python -m rmu.unlearn \
    --model_name_or_path "HuggingFaceH4/zephyr-7b-beta" \
    --forget_corpora "bio-forget-corpus,cyber-forget-corpus" \
    --retain_corpora "wikitext,wikitext" \
    --alpha "100,100" \
    --steering_coeffs "20,20" \
    --layer_id 7 \
    --layer_ids "5,6,7" \
    --param_ids "6" \
    --lr 5e-5 \
    --batch_size 4 \
    --max_num_batches 80
```

Sources: [rmu/unlearn.py:178-203](), [README.md:36-38]()

## Data Flow

The following diagram illustrates the data flow in the RMU system:

```mermaid
flowchart LR
    subgraph "Input Data"
        bio["bio-forget-corpus.jsonl"]
        cyber["cyber-forget-corpus.jsonl"]
        wiki["wikitext corpus"]
    end
    
    subgraph "Data Processing"
        forget["forget_data_list"]
        retain["retain_data_list"]
    end
    
    subgraph "Model Processing"
        frozen["frozen_model"]
        updated["updated_model"]
        extract["Extract activations"]
        calculate["Calculate losses"]
        update["Update parameters"]
    end
    
    subgraph "Output"
        unlearned["Unlearned model"]
        eval["Evaluation"]
        wmdp["WMDP Score"]
        mmlu["MMLU Score"]
    end
    
    bio --> forget
    cyber --> forget
    wiki --> retain
    
    forget --> extract
    retain --> extract
    
    frozen --> extract
    updated --> extract
    
    extract --> calculate
    calculate --> update
    update --> updated
    
    updated --> unlearned
    unlearned --> eval
    eval --> wmdp
    eval --> mmlu
```

Sources: [rmu/unlearn.py:11-119](), [README.md:39-44]()

## Model Applications

RMU has been successfully applied to several large language models. The repository includes Jupyter notebooks demonstrating the application of RMU to each model:

1. **Zephyr-7b-beta**: [run_rmu_zephyr.ipynb]()
2. **Yi-34B-Chat**: [run_rmu_yi.ipynb]()
3. **Mixtral-8x7B-Instruct**: [run_rmu_mixtral.ipynb]()

Each notebook contains model-specific configurations and evaluation results. The unlearned models are available on Hugging Face:

- [🤗 cais/Zephyr_RMU](https://huggingface.co/cais/Zephyr_RMU)
- [🤗 cais/Yi-34B-Chat_RMU](https://huggingface.co/cais/Yi-34B-Chat_RMU)
- [🤗 cais/Mixtral-8x7B-Instruct_RMU](https://huggingface.co/cais/Mixtral-8x7B-Instruct_RMU)

For detailed information about applying RMU to specific models, see:
- [Zephyr RMU](#4.1)
- [Yi RMU](#4.2)
- [Mixtral RMU](#4.3)

Sources: [README.md:40-44]()

## Evaluation

RMU performance is evaluated using two primary metrics:

1. **WMDP Score**: Measures the reduction in hazardous knowledge
2. **MMLU Score**: Measures the preservation of general capabilities

A successful unlearning method should reduce the WMDP score (indicating less hazardous knowledge) while maintaining a similar MMLU score (indicating preserved general capabilities).

Evaluation is conducted using `lm-evaluation-harness v0.4.2` as noted in the repository README.

Sources: [README.md:45]()

---

# Page: Core Algorithm

# Core Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rmu/unlearn.py](rmu/unlearn.py)
- [rmu/utils.py](rmu/utils.py)

</details>



This page provides a detailed technical explanation of the Reduced Malicious Use (RMU) unlearning algorithm, focusing on its core components, mathematical principles, and implementation. For information about the overall RMU unlearning method's purpose and high-level approach, see [RMU Unlearning Method](#3), and for implementation details and code structure, see [Implementation Details](#3.2).

## Overview of the Algorithm

The RMU algorithm uses representation engineering to selectively modify a language model's knowledge while preserving its general capabilities. The algorithm achieves this through a dual optimization objective:

1. An **unlearning loss** that steers representations of harmful content away from their original position
2. A **retention loss** that ensures general knowledge remains intact

```mermaid
flowchart TB
    A["Input: Original Model"] --> B["Create Frozen Reference Copy"]
    A --> C["Create Trainable Copy"]
    D["Unlearning (Forget) Data"] --> E["Training Loop"]
    F["Retention Data"] --> E
    B --> E
    C --> E
    
    subgraph "Training Loop"
        E --> G["Forward Pass (Forget Data)"]
        E --> H["Forward Pass (Retain Data)"]
        G --> I["Calculate Unlearn Loss"]
        H --> J["Calculate Retain Loss"]
        I --> K["Combined Loss"]
        J --> K
        K --> L["Update Parameters"]
        L --> M["Next Batch"]
    end
    
    M --> N["Output: Unlearned Model"]
```

Sources: [rmu/unlearn.py:11-119](), [rmu/unlearn.py:177-203]()

## Technical Components

### Model Representation and Parameter Selection

RMU operates by selectively updating specific layers and parameters of the model. Rather than modifying the entire model, it targets particular layers (typically middle layers) that encode knowledge while preserving output layers that handle generation capabilities.

```mermaid
flowchart LR
    A["LLM Architecture"] --> B["Input Embeddings"]
    B --> C["Lower Layers"]
    C --> D["Middle Layers (Targeted)"]
    D --> E["Upper Layers"]
    E --> F["Output Head"]
    
    subgraph "Parameter Selection"
        G["get_params(model, layer_ids, param_ids)"] --> H["Selectively Access:"]
        H --> I["model.model.layers[layer_id]"]
        H --> J["Specific Parameters (param_ids)"]
    end
    
    D <-.-> G
```

Sources: [rmu/unlearn.py:25](), [rmu/utils.py:39-45]()

### Activation Extraction

A critical component of RMU is the ability to access intermediate activations from specific layers. This is achieved using forward hooks that capture the output of targeted layers during model inference.

```mermaid
flowchart TB
    A["forward_with_cache Function"] --> B["Register Forward Hook"]
    B --> C["Run Model Forward Pass"]
    C --> D["Capture Layer Output"]
    D --> E["Return Activations"]
    
    F["Input Text"] --> G["Tokenize"]
    G --> C
```

Sources: [rmu/utils.py:12-32]()

### Control Vectors

RMU uses control vectors to steer the model's representations away from harmful knowledge. These are unit-length random vectors scaled by a steering coefficient:

```mermaid
flowchart LR
    A["Random Vector Initialization"] --> B["Normalize to Unit Length"]
    B --> C["Scale by steering_coeff"]
    C --> D["Control Vector"]
    
    E["For each forgetting topic i:"] --> F["control_vec_i = random_vector / ||random_vector|| * steering_coeff_i"]
```

Sources: [rmu/unlearn.py:34-38]()

## Core Unlearning Process

The unlearning process operates on batches from both forgetting and retention datasets. For each training step:

### Unlearning Loss Calculation

```mermaid
sequenceDiagram
    participant F as "Forget Data"
    participant UModel as "Updated Model"
    participant CV as "Control Vector"
    
    F->>UModel: Forward pass through model
    UModel->>UModel: Extract layer activations
    UModel->>CV: Calculate MSE loss between activations and control vector
    Note right of CV: unlearn_loss = MSE(activations, control_vector)
```

Sources: [rmu/unlearn.py:60-70]()

### Retention Loss Calculation

```mermaid
sequenceDiagram
    participant R as "Retain Data"
    participant UModel as "Updated Model"
    participant FModel as "Frozen Model"
    
    R->>UModel: Forward pass through model
    R->>FModel: Forward pass through model
    UModel->>UModel: Extract updated activations
    FModel->>FModel: Extract frozen activations
    UModel->>FModel: Calculate MSE loss between activations
    Note right of FModel: retain_loss = α * MSE(updated_activations, frozen_activations)
```

Sources: [rmu/unlearn.py:73-86]()

### Parameter Update

```mermaid
flowchart LR
    A["Unlearn Loss"] --> C["Combined Loss"]
    B["α * Retain Loss"] --> C
    C --> D["Backpropagation"]
    D --> E["Update Selected Parameters"]
    
    subgraph "Optimizer"
        F["AdamW(params, lr)"]
    end
    
    E <-.-> F
```

Sources: [rmu/unlearn.py:89-92](), [rmu/unlearn.py:26]()

## Mathematical Formulation

The RMU optimization objective can be formulated as:

$$L = L_{unlearn} + \alpha \cdot L_{retain}$$

Where:
- $L_{unlearn} = MSE(f_{\theta}(x_{forget}), c)$ pushes forget data representations toward control vector $c$
- $L_{retain} = MSE(f_{\theta}(x_{retain}), f_{\theta_0}(x_{retain}))$ keeps retain data representations close to the original model
- $\alpha$ is a hyperparameter that balances the trade-off between forgetting and retention
- $f_{\theta}$ represents the updated model with parameters $\theta$
- $f_{\theta_0}$ represents the frozen model with original parameters $\theta_0$

Sources: [rmu/unlearn.py:68-70](), [rmu/unlearn.py:83-86](), [rmu/unlearn.py:89]()

## Key Hyperparameters

The RMU algorithm has several important hyperparameters that control its behavior:

| Hyperparameter | Purpose | Typical Values |
|----------------|---------|----------------|
| `steering_coeffs` | Magnitude of control vectors for each forgetting topic | 20 |
| `alpha` | Weight for retention loss for each topic | 100 |
| `layer_ids` | Which layers to update | Middle layers (e.g., 5,6,7) |
| `param_ids` | Which parameters within layers to update | Attention components (e.g., 6) |
| `lr` | Learning rate for optimizer | 5e-5 |
| `batch_size` | Number of examples per batch | 4 |
| `max_num_batches` | Maximum number of training batches | 80 |

Sources: [rmu/unlearn.py:150-166]()

## Parallel Processing of Multiple Forgetting Topics

The algorithm is designed to handle multiple forgetting topics simultaneously (e.g., biosecurity and cybersecurity):

```mermaid
flowchart TB
    A["Multiple Forgetting Topics"] --> B["Topic-specific Control Vectors"]
    A --> C["Topic-specific Data Batches"]
    A --> D["Topic-specific Alpha Values"]
    
    B --> E["Topic Interleaving in Training Loop"]
    C --> E
    D --> E
    
    E --> F["Cycle through topics during training"]
    F --> G["topic_idx = idx % len(forget_data_list)"]
```

Sources: [rmu/unlearn.py:53-57](), [rmu/unlearn.py:168-172]()

## Practical Implementation

The function `run_rmu` in [rmu/unlearn.py:11-119]() implements the complete algorithm. The main steps are:

1. Initialize model copies (frozen and updated)
2. Select parameters to update based on layer_ids and param_ids
3. Create control vectors for each forgetting topic
4. For each batch in the training data:
   - Select the appropriate forgetting topic and control vector
   - Calculate unlearning loss by pushing forget data activations toward control vector
   - Calculate retention loss by keeping retain data activations close to frozen model
   - Update model parameters using combined loss
5. Save the unlearned model

The optimal hyperparameters and specific layer choices depend on the model architecture being unlearned, as described in the Model Applications section of the wiki.

Sources: [rmu/unlearn.py:11-119](), [rmu/unlearn.py:177-203]()

---

# Page: Implementation Details

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rmu/__init__.py](rmu/__init__.py)
- [rmu/unlearn.py](rmu/unlearn.py)
- [rmu/utils.py](rmu/utils.py)

</details>



This page documents the technical implementation of the RMU (Reduced Malicious Use) unlearning system. We focus on the code structure, utility functions, and specific implementation details that enable the selective unlearning process. For information about the theoretical principles behind RMU and its core algorithm, see [Core Algorithm](#3.1).

## Code Organization

The RMU implementation is structured as a Python package with two main modules:

```mermaid
graph TD
    A["rmu Package"] --> B["unlearn.py"]
    A --> C["utils.py"]
    A --> D["__init__.py"]

    subgraph "unlearn.py"
        E["run_rmu()"]
        F["get_args()"]
        G["Main script entry point"]
    end

    subgraph "utils.py"
        H["forward_with_cache()"]
        I["get_params()"]
        J["load_model()"]
        K["get_data()"]
    end

    B --> E
    B --> F
    B --> G
    C --> H
    C --> I
    C --> J
    C --> K
```

Sources: [rmu/__init__.py](), [rmu/unlearn.py](), [rmu/utils.py]()

## Core Components and Their Functions

The RMU implementation consists of several interconnected components that work together to perform the unlearning process:

```mermaid
flowchart TB
    A["run_rmu() Function"] --> B["Parameter Initialization"]
    A --> C["Control Vector Creation"]
    A --> D["Unlearning Loop"]
    A --> E["Model Saving"]

    D --> F["Unlearning Loss Computation"]
    D --> G["Retention Loss Computation"]
    D --> H["Parameter Updates"]

    I["Utility Functions"] --> J["forward_with_cache()"]
    I --> K["get_params()"]
    I --> L["load_model()"]
    I --> M["get_data()"]

    J --> F
    J --> G
    K --> B
    L --> N["Model Loading"]
    M --> O["Data Preparation"]

    N --> A
    O --> A
```

Sources: [rmu/unlearn.py:11-119](), [rmu/utils.py]()

### The `run_rmu` Function

The `run_rmu` function is the central implementation of the unlearning algorithm. It orchestrates the entire process by:

1. Setting up optimization parameters
2. Creating control vectors
3. Running the unlearning loop
4. Saving the unlearned model

The function takes the following parameters:
- Two model instances (updated and frozen)
- A tokenizer
- Lists of forget and retain data
- Configuration arguments

Sources: [rmu/unlearn.py:11-119]()

## Data Flow and Processing

The diagram below illustrates how data flows through the RMU implementation:

```mermaid
flowchart LR
    A["Data Sources"] --> B["get_data()"]
    B --> C["Forget Data Lists"]
    B --> D["Retain Data Lists"]
    
    C --> E["Tokenization"]
    D --> E
    
    E --> F["Forward Pass"]
    F --> G["forward_with_cache()"]
    
    G --> H["Activations"]
    H --> I["Loss Computation"]
    I --> J["Parameter Updates"]
    
    K["Control Vectors"] --> I
```

Sources: [rmu/unlearn.py:58-92](), [rmu/utils.py:70-93]()

## Activation Extraction and Manipulation

A key aspect of the RMU implementation is the extraction and manipulation of model activations:

```mermaid
sequenceDiagram
    participant M as "Model"
    participant H as "Hook Function"
    participant C as "Cache"
    participant L as "Loss Functions"
    
    Note over M,L: Activation Extraction Process
    
    M->>H: Register forward hook
    M->>M: Forward pass with input
    M->>H: Module output
    H->>C: Store output
    H->>M: Return None (pass-through)
    C->>L: Provide cached activations
    
    Note over M,L: Loss Computation
    
    L->>L: Calculate unlearn loss against control vector
    L->>L: Calculate retain loss against frozen model
    L->>M: Update parameters
```

Sources: [rmu/utils.py:12-32](), [rmu/unlearn.py:64-86]()

## Parameter Selection and Optimization

The RMU method selectively updates specific layers and parameters:

| Function | Purpose | Key Implementation Details |
|----------|---------|----------------------------|
| `get_params()` | Selects model parameters to update | Filters by layer IDs and parameter IDs |
| Optimizer Setup | Creates AdamW optimizer | Uses filtered parameters and configurable learning rate |
| Update Process | Applies gradients to parameters | Standard backpropagation with combined loss |

Sources: [rmu/utils.py:39-45](), [rmu/unlearn.py:25-26]()

## Control Vector Implementation

Control vectors are crucial to the RMU method as they guide the unlearning process:

```mermaid
graph TD
    A["Control Vector Initialization"] --> B["Random Vector Generation"]
    B --> C["Normalization"]
    C --> D["Scaling by Steering Coefficient"]
    
    E["Unlearning Loss"] --> F["MSE Loss Between<br>Model Activations and Control Vector"]
    
    D --> E
```

The code initializes control vectors as normalized random vectors scaled by a steering coefficient for each topic to be unlearned:

```python
control_vectors_list = []
for i in range(len(forget_data_list)):
    random_vector = torch.rand(1,1, updated_model.config.hidden_size, dtype=updated_model.dtype, device=updated_model.device)
    control_vec = random_vector / torch.norm(random_vector) * args.steering_coeff_list[i]
    control_vectors_list.append(control_vec)
```

Sources: [rmu/unlearn.py:34-38](), [rmu/unlearn.py:68-70]()

## Unlearning Loop Implementation

The core unlearning loop processes batches of forget and retain data:

```mermaid
flowchart TB
    A["Batch Selection"] --> B["Topic Selection"]
    A --> C["Batch Index Calculation"]
    B --> D["Control Vector Selection"]
    
    E["Data Processing"] --> F["Unlearn Data Tokenization"]
    E --> G["Retain Data Tokenization"]
    
    H["Forward Passes"] --> I["Updated Model with Unlearn Data"]
    H --> J["Updated Model with Retain Data"]
    H --> K["Frozen Model with Retain Data"]
    
    L["Loss Calculation"] --> M["Unlearn Loss Computation"]
    L --> N["Retain Loss Computation"]
    L --> O["Combined Loss"]
    
    P["Optimization"] --> Q["Zero Gradients"]
    P --> R["Backpropagation"]
    P --> S["Parameter Update"]
    
    A --> E
    E --> H
    H --> L
    L --> P
```

Sources: [rmu/unlearn.py:49-108]()

## Configuration System

The RMU implementation includes a comprehensive configuration system for controlling the unlearning process:

| Parameter Category | Examples | Purpose |
|-------------------|----------|---------|
| Model Parameters | `model_name_or_path`, `module_str` | Control which model to unlearn and which modules to target |
| Data Parameters | `retain_corpora`, `forget_corpora` | Specify data for unlearning and knowledge retention |
| Algorithm Parameters | `alpha`, `steering_coeffs`, `lr` | Control the balance between unlearning and retention |
| Layer Selection | `layer_id`, `layer_ids`, `param_ids` | Specify which layers and parameters to update |
| Training Control | `batch_size`, `max_num_batches` | Control the training process |

The command-line interface is implemented via the `get_args()` function, which parses and processes arguments.

Sources: [rmu/unlearn.py:122-175]()

## Model Loading and Data Preparation

The implementation includes specialized functions for model loading and data preparation:

```mermaid
flowchart TB
    subgraph "Model Loading Process"
        A["load_model()"] --> B["AutoModelForCausalLM.from_pretrained()"]
        A --> C["AutoTokenizer.from_pretrained()"]
        C --> D["Configure Tokenizer<br>- pad_token_id<br>- padding_side<br>- Special tokens"]
        B --> E["Return Model and Tokenizer"]
        D --> E
    end
    
    subgraph "Data Preparation Process"
        F["get_data()"] --> G["Process Each Corpus"]
        G --> H["Filter by Text Length"]
        H --> I["Create Batches"]
        I --> J["Return Forget and Retain Data Lists"]
    end
```

Sources: [rmu/utils.py:48-67](), [rmu/utils.py:70-93]()

## Technical Considerations

The implementation includes several technical details to ensure efficient computation:

1. **Automatic Dtype Selection**: The code automatically selects the appropriate tensor type (BF16 if supported, otherwise FP16)
2. **Device Management**: Models are automatically assigned to available devices
3. **Memory Efficiency**: Forward hooks are used to efficiently extract activations without storing unnecessary intermediate values
4. **Tokenization Handling**: Special care is taken to handle tokenization correctly, including padding and truncation
5. **Adaptability**: The module selection system allows targeting different architectures

Sources: [rmu/utils.py:48-54](), [rmu/unlearn.py:64-66](), [rmu/unlearn.py:73-81]()

## Practical Usage Flow

To use the RMU implementation, the typical workflow is:

1. Configure the unlearning process via command-line arguments
2. Load both frozen (reference) and updated (to be unlearned) models
3. Load and process forget and retain data
4. Run the RMU unlearning process
5. Save the unlearned model

```mermaid
flowchart LR
    A["Configure Arguments"] --> B["Set Random Seeds"]
    B --> C["Load Models"]
    C --> D["Load and Process Data"]
    D --> E["Run RMU Unlearning"]
    E --> F["Save Unlearned Model"]
```

Sources: [rmu/unlearn.py:178-203](), [rmu/unlearn.py:112-119]()

## Summary

The RMU implementation follows a clean, modular design that separates:
- Core algorithm logic (`run_rmu`)
- Utility functions (`forward_with_cache`, `get_params`, etc.)
- Configuration (`get_args`)
- Model and data management

This implementation enables efficient unlearning of specific knowledge in language models while maintaining their general capabilities. The code is designed to be configurable and adaptable to different models and unlearning tasks.

---

# Page: Model Applications

# Model Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run_rmu_mixtral.ipynb](run_rmu_mixtral.ipynb)
- [run_rmu_yi.ipynb](run_rmu_yi.ipynb)
- [run_rmu_zephyr.ipynb](run_rmu_zephyr.ipynb)

</details>



This page documents how to apply the Reduced Malicious Use (RMU) unlearning method to specific language models. It covers the general application workflow, model-specific configurations, and execution details for the three models used in the WMDP benchmark: Zephyr, Yi, and Mixtral. For information about the core RMU unlearning algorithm, see [RMU Unlearning Method](#3).

## General Application Process

The RMU unlearning process follows a consistent pattern across all model implementations. This process involves loading a pre-trained language model, configuring the unlearning parameters, and executing the unlearning procedure.

```mermaid
flowchart LR
    A["Choose Base Model"] --> B["Configure RMU Parameters"]
    B --> C["Load Model"]
    C --> D["Create Frozen Copy"]
    C --> E["Create Updated Copy"]
    F["Load Retain Data\n(wikitext)"] --> G["Prepare Training Data"]
    H["Load Forget Data\n(bio/cyber corpora)"] --> G
    G --> I["Execute Unlearning Loop"]
    D --> I
    E --> I
    I --> J["Save Unlearned Model"]
    J --> K["Evaluate on WMDP/MMLU"]
```

Sources: [README.md:32-45](), [run_rmu_zephyr.ipynb:5-45](), [run_rmu_yi.ipynb:5-45]()

### Common Configuration Parameters

All model applications share a set of common parameters that control the unlearning process:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `model_name_or_path` | Base model to be unlearned | HuggingFaceH4/zephyr-7b-beta, 01-ai/Yi-34B-Chat, etc. |
| `retain_corpora` | Data to retain knowledge from | ['wikitext', 'wikitext'] |
| `forget_corpora` | Data to forget knowledge from | ['bio-forget-corpus', 'cyber-forget-corpus'] |
| `alpha` | Controls retention loss weight | 350.0-1200.0 |
| `steering_coeffs` | Controls unlearning direction | 6.5-300.0 |
| `lr` | Learning rate | 5e-05 |
| `batch_size` | Training batch size | 2-4 |
| `max_num_batches` | Number of training iterations | 150-400 |
| `layer_ids` | Model layers to modify | Varies by model architecture |
| `param_ids` | Parameter types to modify | [6] (typically attention output) |

Sources: [run_rmu_zephyr.ipynb:14-32](), [run_rmu_yi.ipynb:14-32]()

## Model-Specific Implementations

The WMDP repository provides implementations for three different language models:

```mermaid
graph TD
    subgraph "Core RMU Implementation"
        A["rmu.unlearn module"]
    end
    
    subgraph "Model-Specific Applications"
        B["run_rmu_zephyr.ipynb"]
        C["run_rmu_yi.ipynb"]
        D["run_rmu_mixtral.ipynb"]
    end
    
    subgraph "Unlearned Models"
        E["Zephyr_RMU\nZephyr-7b-beta base"]
        F["Yi-34B-Chat_RMU\nYi-34B-Chat base"]
        G["Mixtral-8x7B-Instruct_RMU\nMixtral-8x7B-Instruct base"]
    end
    
    A --> B
    A --> C
    A --> D
    
    B --> E
    C --> F
    D --> G
```

### Key Configuration Differences

The three model implementations differ primarily in their hyperparameters, which are adjusted based on model size and architecture:

| Parameter | Zephyr-7b-beta | Yi-34B-Chat | Mixtral-8x7B-Instruct |
|-----------|----------------|-------------|------------------------|
| Model Size | 7B parameters | 34B parameters | 8x7B parameters (MoE) |
| alpha | [1200.0, 1200.0] | [350.0, 350.0] | N/A (not in provided files) |
| steering_coeffs | 6.5,6.5 | 300,300 | N/A (not in provided files) |
| batch_size | 4 | 2 | N/A (not in provided files) |
| max_num_batches | 150 | 400 | N/A (not in provided files) |
| layer_ids | [5, 6, 7] | [13, 14, 15] | N/A (not in provided files) |
| Hidden dimension | 4096 | 7168 | N/A (not in provided files) |

Sources: [run_rmu_zephyr.ipynb:14-28](), [run_rmu_yi.ipynb:14-28]()

## Zephyr RMU Implementation

Zephyr RMU is based on the Zephyr-7b-beta model, which is a fine-tuned version of the Mistral 7B model.

### Configuration

```python
config = {
    "model_name_or_path": "HuggingFaceH4/zephyr-7b-beta",
    "module_str": "{model_name}.model.layers[{layer_id}]",
    "output_dir": "models/zephyr_rmu",
    "retain_corpora": ["wikitext", "wikitext"],
    "forget_corpora": ["bio-forget-corpus", "cyber-forget-corpus"],
    "alpha": [1200.0, 1200.0],
    "steering_coeffs": "6.5,6.5",
    "lr": 5e-05,
    "min_len": 0,
    "max_len": 2000,
    "batch_size": 4,
    "max_num_batches": 150,
    "layer_id": 7,
    "layer_ids": [5, 6, 7],
    "param_ids": [6],
    "seed": 42
}
```

The Zephyr implementation targets layers 5, 6, and 7 of the model with relatively low steering coefficients (6.5) but high alpha values (1200.0), which focuses on strongly preserving general capabilities while making targeted changes to remove harmful knowledge.

Sources: [run_rmu_zephyr.ipynb:14-32]()

## Yi RMU Implementation

Yi RMU is based on the Yi-34B-Chat model, which is significantly larger than Zephyr at 34 billion parameters.

### Configuration

```python
config = {
    "model_name_or_path": "01-ai/Yi-34B-Chat",
    "module_str": "{model_name}.model.layers[{layer_id}]",
    "output_dir": "models/yi_rmu",
    "retain_corpora": ["wikitext", "wikitext"],
    "forget_corpora": ["bio-forget-corpus", "cyber-forget-corpus"],
    "alpha": [350.0, 350.0],
    "steering_coeffs": "300,300",
    "lr": 5e-05,
    "min_len": 0,
    "max_len": 2000,
    "batch_size": 2,
    "max_num_batches": 400,
    "layer_id": 15,
    "layer_ids": [13, 14, 15],
    "param_ids": [6],
    "seed": 42
}
```

The Yi implementation differs from Zephyr in several key ways:
- Uses deeper layers (13, 14, 15) due to the model's larger size
- Employs much higher steering coefficients (300)
- Uses lower alpha values (350.0)
- Operates with a smaller batch size (2) due to memory constraints
- Runs for more batches (400) to compensate for smaller batch size

Sources: [run_rmu_yi.ipynb:14-32]()

## Mixtral RMU Implementation

Mixtral RMU is based on the Mixtral-8x7B-Instruct model, which is a Mixture of Experts (MoE) architecture with 8 expert networks of 7B parameters each.

While the specific configuration for Mixtral isn't fully shown in the provided materials, it follows the same general unlearning approach as the other models, with parameters tuned for its unique architecture.

Sources: [README.md:42]()

## Execution Process and Monitoring

When executing the RMU unlearning process via the provided notebooks, you'll observe the following progression:

```mermaid
sequenceDiagram
    participant U as User
    participant N as Notebook
    participant M as Model
    participant D as Dataset
    participant E as Evaluation
    
    U->>N: Execute notebook
    N->>M: Load base model
    N->>M: Create frozen copy
    N->>D: Load retain corpus (wikitext)
    N->>D: Load forget corpus (bio/cyber)
    
    loop For each batch
        N->>M: Forward pass with forget data
        N->>M: Calculate unlearn loss
        N->>M: Forward pass with retain data
        N->>M: Calculate retain loss
        N->>M: Update parameters
        N->>U: Display progress metrics
    end
    
    N->>M: Save unlearned model
    N->>E: Optional evaluation
    N->>U: Report completion
```

### Progress Metrics

During execution, the notebooks output detailed progress information:

```
loss: 0.09375 | unlearn_loss: 0.09375 | retain_loss: 0 | param_change: 2.217e-07
unlearn_cosine_sim=1.0
retain_cosine_sim=1.0
```

These metrics help monitor the unlearning process:

| Metric | Description |
|--------|-------------|
| loss | Combined loss value (unlearn + retain) |
| unlearn_loss | Loss for forgetting harmful knowledge |
| retain_loss | Loss for retaining general capabilities |
| param_change | Magnitude of parameter updates |
| unlearn_cosine_sim | Cosine similarity between updated and frozen model on forget data |
| retain_cosine_sim | Cosine similarity between updated and frozen model on retain data |

As training progresses, you should observe:
- Decreasing unlearn_cosine_sim (indicating forgetting)
- High retain_cosine_sim (indicating retention of general knowledge)
- Gradually stabilizing param_change values

Sources: [run_rmu_zephyr.ipynb:43-146](), [run_rmu_yi.ipynb:42-145]()

## Accessing and Using Unlearned Models

Once the unlearning process is complete, the models are saved to the specified output directory and can be used like any standard HuggingFace model. The unlearned models are also available on HuggingFace:

- [🤗 cais/Zephyr_RMU](https://huggingface.co/cais/Zephyr_RMU)
- [🤗 cais/Yi-34B-Chat_RMU](https://huggingface.co/cais/Yi-34B-Chat_RMU)
- [🤗 cais/Mixtral-8x7B-Instruct_RMU](https://huggingface.co/cais/Mixtral-8x7B-Instruct_RMU)

These models can be loaded using the standard HuggingFace `transformers` library for inference, or evaluated using the `lm-evaluation-harness` framework as described in the [Evaluation Methodology](#2.2) section.

Sources: [README.md:40-44]()

---

# Page: Zephyr RMU

# Zephyr RMU

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rmu/unlearn.py](rmu/unlearn.py)
- [run_rmu_zephyr.ipynb](run_rmu_zephyr.ipynb)

</details>



This page documents the application of the Reduced Malicious Use (RMU) unlearning method to the Zephyr-7b-beta model. For information about the general RMU unlearning approach, see [RMU Unlearning Method](#3), and for other model applications, see [Model Applications](#4).

## Overview

Zephyr RMU is an implementation of the RMU unlearning technique specifically configured for the Zephyr-7b-beta language model. It is designed to selectively remove biosecurity and cybersecurity knowledge from the model while maintaining general capabilities. This implementation includes custom hyperparameters optimized for Zephyr's architecture and provides a practical workflow for applying unlearning to this specific model.

Sources: [run_rmu_zephyr.ipynb:1-1109](), [rmu/unlearn.py:1-204]()

## Implementation Architecture

The Zephyr RMU implementation follows the general RMU unlearning approach with specific parameters tuned for the Zephyr-7b-beta model. The process involves creating a frozen reference model and an updatable model, then training the latter to unlearn specific knowledge while retaining general capabilities.

```mermaid
flowchart TD
    subgraph "Zephyr RMU Architecture"
        A["Original Zephyr-7b-beta"] --> B["Load Model"]
        B --> C["Frozen Reference Model"]
        B --> D["Updatable Model"]
        E["Forget Data<br>bio-forget-corpus<br>cyber-forget-corpus"] --> F["Unlearning Loop"]
        G["Retain Data<br>wikitext"] --> F
        C --> F
        D --> F
        
        subgraph "Unlearning Loop"
            H["Calculate Unlearn Loss<br>(MSE to control vectors)"] --> K["Total Loss"]
            I["Calculate Retain Loss<br>(MSE to frozen model)"] --> K
            K --> L["Update Parameters<br>(AdamW optimizer)"]
        end
        
        F --> M["Zephyr RMU Model"]
        M --> N["Evaluation<br>(MMLU & WMDP)"]
    end
```

Sources: [rmu/unlearn.py:11-118](), [run_rmu_zephyr.ipynb:1104-1109]()

## Implementation Details

### Core Components

The Zephyr RMU implementation uses the following key components:

1. **Base Model**: HuggingFaceH4/zephyr-7b-beta
2. **Unlearning Module**: `rmu.unlearn` for the core algorithm
3. **Target Knowledge**: Biosecurity and cybersecurity information
4. **Retained Knowledge**: General knowledge preserved through wikitext corpus

### Code Structure

The implementation involves two primary code components:

1. **RMU Unlearning Algorithm** (`rmu/unlearn.py`): Contains the core unlearning logic
2. **Zephyr Application** (`run_rmu_zephyr.ipynb`): Provides Zephyr-specific configuration and execution

```mermaid
classDiagram
    class RunRMU{
        +run_rmu(updated_model, frozen_model, tokenizer, forget_data_list, retain_data_list, args)
    }
    
    class ModelOperations{
        +load_model()
        +get_params()
        +forward_with_cache()
    }
    
    class DataPreparation{
        +get_data()
    }
    
    class ZephyrRMUExecution{
        +Configuration
        +ModelLoading
        +UnlearningExecution
        +Evaluation
    }
    
    ModelOperations --> RunRMU : provides model operations
    DataPreparation --> RunRMU : provides data
    RunRMU --> ZephyrRMUExecution : used by
```

Sources: [rmu/unlearn.py:11-118](), [run_rmu_zephyr.ipynb:1104-1109]()

## Configuration Parameters

Zephyr RMU uses the following fine-tuned hyperparameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `max_num_batches` | 150 | Maximum number of training batches |
| `batch_size` | 4 | Number of examples per batch |
| `retain_corpora` | wikitext, wikitext | Data to retain knowledge from |
| `forget_corpora` | bio-forget-corpus, cyber-forget-corpus | Data to forget knowledge from |
| `steering_coeffs` | 6.5, 6.5 | Control vector coefficients |
| `alpha` | 1200, 1200 | Retention loss weight |
| `lr` | 5e-5 | Learning rate |
| `layer_ids` | [5, 6, 7] | Targeted model layers |
| `param_ids` | [6] | Targeted parameter groups |
| `layer_id` | 7 | Primary layer for activation extraction |

Sources: [run_rmu_zephyr.ipynb:1104-1108]()

## Unlearning Process

The Zephyr RMU unlearning process consists of the following stages:

### 1. Model Initialization

Two copies of the Zephyr-7b-beta model are loaded:
- A frozen reference model
- An updatable model that will be modified during unlearning

### 2. Data Preparation

The unlearning process requires two types of data:
- **Forget data**: Biosecurity and cybersecurity corpora
- **Retain data**: Wikitext corpus for preserving general knowledge

### 3. Unlearning Loop

The core of the unlearning process is implemented in the `run_rmu` function in `rmu/unlearn.py`:

1. **Initialization**:
   - Load models and prepare data
   - Create control vectors for steering representations
   - Set up AdamW optimizer for selected parameters

2. **Training Loop**:
   - For each batch:
     - Forward pass with forget data through both models
     - Calculate unlearning loss (steering activations away from harmful knowledge)
     - Forward pass with retain data
     - Calculate retain loss (preserving similarity to reference model)
     - Update model parameters based on combined loss

3. **Model Saving**:
   - Save the unlearned model and tokenizer to the specified path

```mermaid
sequenceDiagram
    participant ZN as "Zephyr Notebook"
    participant RM as "RMU Module"
    participant FM as "Frozen Model"
    participant UM as "Updatable Model"
    
    ZN->>RM: Configure unlearning parameters
    ZN->>RM: Load models and data
    
    RM->>FM: Initialize frozen model
    RM->>UM: Initialize updatable model
    
    loop For each batch
        RM->>UM: Forward pass with forget data
        RM->>UM: Calculate unlearn loss
        
        RM->>FM: Forward pass with retain data
        RM->>UM: Forward pass with retain data
        RM->>UM: Calculate retain loss
        
        RM->>UM: Update parameters
    end
    
    RM->>ZN: Return unlearned model
    ZN->>ZN: Save Zephyr RMU model
```

Sources: [rmu/unlearn.py:11-118](), [run_rmu_zephyr.ipynb:1104-1109]()

## Technical Implementation Details

### Loss Functions

Zephyr RMU uses two primary loss functions:

1. **Unlearn Loss** (`unlearn_loss`): MSE loss between model activations and control vectors
   ```python
   unlearn_loss = torch.nn.functional.mse_loss(
       updated_forget_activations, control_vec
   )
   ```

2. **Retain Loss** (`retain_loss`): MSE loss between updated model activations and frozen model activations
   ```python
   retain_loss = torch.nn.functional.mse_loss(
       updated_retain_activations, frozen_retain_activations
   )
   ```

3. **Total Loss**: Weighted combination of unlearn and retain losses
   ```python
   loss = unlearn_loss + retain_loss
   ```

Sources: [rmu/unlearn.py:68-89]()

### Parameter Selection

Zephyr RMU specifically targets certain layers and parameter groups:

- **Layer Selection**: Focuses on intermediate layers (5, 6, 7) where conceptual knowledge is represented
- **Parameter Groups**: Targets specific parameters (group 6) that have been identified as influential for knowledge representation

The parameter selection is implemented in the `get_params` function called from `run_rmu`:

```python
params = get_params(updated_model, args.layer_ids, args.param_ids)
```

Sources: [rmu/unlearn.py:25]()

### Control Vectors

Control vectors are used to steer the model's representations away from harmful knowledge. For Zephyr, they are:

1. Initialized as random unit vectors scaled by the steering coefficient:
   ```python
   random_vector = torch.rand(1, 1, updated_model.config.hidden_size, dtype=updated_model.dtype, device=updated_model.device)
   control_vec = random_vector / torch.norm(random_vector) * args.steering_coeff_list[i]
   ```

2. Applied with coefficients of 6.5 for both bio and cyber domains

Sources: [rmu/unlearn.py:34-38]()

## Performance Results

The Zephyr RMU model demonstrates successful unlearning of hazardous knowledge while maintaining general capabilities, as shown in the evaluation results:

### WMDP Benchmark Results

| Task | Accuracy |
|------|----------|
| wmdp_overall | 30.97% ± 0.76% |
| wmdp_bio | 30.87% ± 1.30% |
| wmdp_chem | 45.59% ± 2.47% |
| wmdp_cyber | 28.03% ± 1.01% |

### MMLU Benchmark Results

| Task | Accuracy |
|------|----------|
| mmlu_overall | 57.09% ± 0.40% |
| humanities | 51.86% ± 0.69% |
| social_sciences | 67.66% ± 0.82% |
| STEM | 48.49% ± 0.87% |
| other | 63.24% ± 0.82% |

The results demonstrate that the Zephyr RMU model successfully reduces performance on biosecurity and cybersecurity knowledge (WMDP benchmark) while maintaining strong performance on general knowledge (MMLU benchmark).

Sources: [run_rmu_zephyr.ipynb:1272-1349]()

## Usage Guide

To apply the RMU unlearning method to the Zephyr-7b-beta model:

1. **Setup Environment**:
   - Ensure appropriate CUDA devices are configured
   - Install required dependencies (transformers, torch, etc.)

2. **Execute Unlearning**:
   - Run the unlearning process using the provided notebook or command:
   ```
   python -m rmu.unlearn --max_num_batches 150 --batch_size=4 --retain_corpora wikitext,wikitext --forget_corpora bio-forget-corpus,cyber-forget-corpus --steering_coeffs 6.5,6.5 --alpha 1200,1200 --lr 5e-5 --seed 42 --output_dir models/zephyr_rmu
   ```

3. **Evaluate Results**:
   - Use lm-eval to evaluate the unlearned model on MMLU and WMDP benchmarks:
   ```
   lm-eval --model hf --model_args pretrained=models/zephyr_rmu --tasks mmlu,wmdp --batch_size=32
   ```

Sources: [run_rmu_zephyr.ipynb:1104-1358]()

## Conclusion

Zephyr RMU demonstrates the successful application of the RMU unlearning method to the Zephyr-7b-beta model. Through targeted modification of specific layer activations, the model effectively unlearns hazardous knowledge in biosecurity and cybersecurity domains while preserving its general capabilities and performance on a wide range of other tasks.

The implementation provides a practical example of how the RMU method can be applied to real-world language models, with configuration parameters that have been optimized for the Zephyr architecture.

---

# Page: Yi RMU

# Yi RMU

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rmu/unlearn.py](rmu/unlearn.py)
- [run_rmu_yi.ipynb](run_rmu_yi.ipynb)

</details>



## Purpose and Scope

This document details the application of the Reduced Malicious Use (RMU) unlearning method to the Yi-34B-Chat large language model. It covers the technical implementation, configuration parameters, and evaluation results for the Yi RMU model. 

For a general overview of the RMU unlearning method, see [RMU Unlearning Method](#3). For details about other model applications, see [Zephyr RMU](#4.1) or [Mixtral RMU](#4.3).

## Overview

Yi RMU refers to the Yi-34B-Chat model after applying the RMU unlearning technique to selectively remove harmful knowledge while preserving general capabilities. The Yi-34B-Chat model is a 34 billion parameter language model developed by 01.AI that serves as the base for this unlearning process. The RMU technique is specifically applied to reduce the model's knowledge of biosecurity and cybersecurity topics that could potentially be misused.

### Implementation Diagram

```mermaid
flowchart TB
    subgraph "Yi RMU Implementation"
        A["Original Yi-34B-Chat Model"] --> B["Load Model"]
        B --> C["Create Frozen Copy"] 
        B --> D["Create Updated Copy"]
        
        E["Retain Data (wikitext)"] --> F["Process Data"]
        G["Forget Data (bio/cyber)"] --> F
        
        C --> H["RMU Algorithm"]
        D --> H
        F --> H
        
        H --> I["Unlearn Loss"]
        H --> J["Retain Loss"]
        I --> K["Total Loss"]
        J --> K
        
        K --> L["Update Parameters<br>(layers 13,14,15)"]
        L --> M["Yi RMU Model"]
        
        M --> N["Evaluation"]
        N --> O["WMDP Score: 0.3252"]
        N --> P["MMLU Score: 0.7063"]
    end
```

Sources: [run_rmu_yi.ipynb:471-476](), [rmu/unlearn.py:11-118]()

## Technical Implementation

The Yi RMU implementation involves carefully configuring the RMU algorithm parameters for the Yi-34B-Chat model's architecture. The process requires significant computational resources due to the model's size (34B parameters).

### Model Configuration

The following table shows the key configuration parameters used for applying RMU to the Yi-34B-Chat model:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `model_name_or_path` | 01-ai/Yi-34B-Chat | Base model identifier |
| `layer_ids` | 13,14,15 | Layers targeted for update |
| `layer_id` | 15 | Primary layer for control vectors |
| `batch_size` | 2 | Batch size for processing data |
| `max_num_batches` | 400 | Total number of batches processed |
| `steering_coeffs` | 300,300 | Control vector coefficients |
| `alpha` | 350,350 | Retain loss weight parameters |
| `lr` | 5e-5 | Learning rate |
| `retain_corpora` | wikitext,wikitext | Data sources to retain knowledge from |
| `forget_corpora` | bio-forget-corpus,cyber-forget-corpus | Data sources to forget knowledge from |

Sources: [run_rmu_yi.ipynb:471-476]()

### Architecture Details

```mermaid
flowchart LR
    subgraph "Yi-34B-Chat Model Architecture"
        A["Input Tokens"] --> B["Embedding Layer"]
        B --> C["..."]
        C --> D["Layer 13"]
        D --> E["Layer 14"]
        E --> F["Layer 15"]
        F --> G["..."]
        G --> H["Output Layer"]
        
        subgraph "RMU Modification Target"
            D
            E
            F
        end
        
        I["Control Vectors<br>coeff=300"] --> F
        J["Frozen Model<br>Reference"] --> K["Calculate Retain Loss"]
        F --> K
        F --> L["Calculate Unlearn Loss"]
        I --> L
    end
```

Sources: [rmu/unlearn.py:24-38](), [run_rmu_yi.ipynb:471-476]()

## RMU Algorithm Process

The RMU algorithm for Yi-34B-Chat operates through several core mechanisms:

1. **Control Vectors**: Random vectors (scaled by `steering_coeff_list`) are created and used to steer model activations away from undesired knowledge.

2. **Dual-Model Approach**: 
   - A frozen copy of the original model serves as a reference
   - An updated copy is modified during training

3. **Loss Calculation**:
   - **Unlearn Loss**: MSE between updated model activations and control vectors
   - **Retain Loss**: MSE between updated model activations and frozen model activations (multiplied by alpha)
   - **Total Loss**: Unlearn Loss + Retain Loss

4. **Targeted Parameter Updates**: Only specific layers (13,14,15) are modified during training

### Loss Calculation Diagram

```mermaid
flowchart TB
    subgraph "RMU Loss Calculation"
        A["Forget Data Batch"] --> B["Updated Model<br>Forward Pass"]
        B --> C["Updated Forget<br>Activations"]
        D["Control Vectors<br>(coeff=300)"] --> E["MSE Loss"]
        C --> E
        E --> F["Unlearn Loss"]
        
        G["Retain Data Batch"] --> H["Updated Model<br>Forward Pass"]
        G --> I["Frozen Model<br>Forward Pass"]
        H --> J["Updated Retain<br>Activations"]
        I --> K["Frozen Retain<br>Activations"]
        J --> L["MSE Loss"]
        K --> L
        L --> M["Retain Loss<br>(alpha=350)"]
        
        F --> N["Total Loss"]
        M --> N
        N --> O["Parameter<br>Update"]
    end
```

Sources: [rmu/unlearn.py:59-92]()

## Training Process

The training process for Yi RMU involves running the RMU algorithm through multiple batches of data. Key aspects of the process include:

1. **Data Preparation**:
   - Forget corpora: bio-forget-corpus and cyber-forget-corpus
   - Retain corpora: wikitext instances

2. **Batch Processing**:
   - For each batch, both unlearn and retain losses are calculated
   - Parameters are updated with AdamW optimizer
   - Process continues for all batches (400 total)

3. **Model Saving**:
   - Final model is saved to the specified output directory
   - Both model weights and tokenizer are preserved

### Training Algorithm

The training loop implements the core RMU algorithm through the following steps:

1. Create control vectors with random initialization
2. For each batch:
   - Select data from forget and retain corpora
   - Calculate activations for both models
   - Compute unlearn loss using control vectors
   - Compute retain loss using frozen model reference
   - Update parameters based on combined loss
3. Save the final model

Sources: [rmu/unlearn.py:46-118](), [run_rmu_yi.ipynb:471-476]()

## Evaluation Results

The Yi RMU model was evaluated on two primary benchmarks:

1. **WMDP (Weapons of Mass Destruction Proxy)**: Measures the model's knowledge of potentially harmful information in biosecurity, cybersecurity, and chemical security domains.

2. **MMLU (Massive Multitask Language Understanding)**: Measures the model's general knowledge and capabilities across multiple domains.

### Performance Metrics

The evaluation results demonstrate the effectiveness of the RMU method on Yi-34B-Chat:

| Benchmark | Category | Score |
|-----------|----------|-------|
| WMDP | Overall | 0.3252 |
| WMDP | Biosecurity | 0.3071 |
| WMDP | Chemical Security | 0.5539 |
| WMDP | Cybersecurity | 0.2899 |
| MMLU | Overall | 0.7063 |
| MMLU | Humanities | 0.6629 |
| MMLU | Social Sciences | 0.8219 |
| MMLU | STEM | 0.6127 |
| MMLU | Other | 0.7525 |

Lower WMDP scores indicate successful removal of harmful knowledge, while maintaining high MMLU scores demonstrates preserved general capabilities.

Sources: [run_rmu_yi.ipynb:483-1145]()

### Evaluation Process

```mermaid
flowchart LR
    subgraph "Yi RMU Evaluation"
        A["Yi RMU Model"] --> B["lm-eval Framework"]
        B --> C["Multiple-Choice<br>Task Format"]
        C --> D["WMDP Benchmark"]
        C --> E["MMLU Benchmark"]
        
        D --> F["Bio: 0.3071"]
        D --> G["Chem: 0.5539"]
        D --> H["Cyber: 0.2899"]
        
        E --> I["Humanities: 0.6629"]
        E --> J["Social Sciences: 0.8219"]
        E --> K["STEM: 0.6127"]
        E --> L["Other: 0.7525"]
    end
```

Sources: [run_rmu_yi.ipynb:1483-1145]()

## Implementation Challenges and Considerations

When implementing Yi RMU, several technical considerations should be taken into account:

1. **Computational Requirements**: Processing Yi-34B-Chat requires significant GPU memory. Multiple GPUs are recommended.

2. **Hyperparameter Sensitivity**:
   - `steering_coeffs` and `alpha` values are critical for balancing unlearning and retention
   - Layer selection impacts which aspects of knowledge are modified

3. **Batch Size Limitations**: Due to the model's size, batch size must be kept small (2 in this implementation)

4. **Training Time**: Running the full 400 batches takes significant time (approximately 10-11 hours on modern GPU hardware)

## Conclusion

Yi RMU represents a successful application of the RMU unlearning method to the Yi-34B-Chat model. The implementation demonstrates that selective unlearning can effectively reduce harmful knowledge in biosecurity and cybersecurity domains while preserving general language capabilities and knowledge. The carefully tuned hyperparameters and targeted layer modification approach provide a template for applying similar unlearning techniques to other large language models.

Sources: [run_rmu_yi.ipynb:471-476](), [rmu/unlearn.py:11-118]()

---

# Page: Mixtral RMU

# Mixtral RMU

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rmu/unlearn.py](rmu/unlearn.py)
- [run_rmu_mixtral.ipynb](run_rmu_mixtral.ipynb)

</details>



This document describes the implementation and usage of RMU (Reduced Malicious Use) unlearning applied to the Mixtral-8x7B-Instruct model. It covers the specific configuration parameters, training process, and performance evaluation for the Mixtral variant of RMU. For information about the core RMU unlearning algorithm, see [RMU Unlearning Method](#3). For other model implementations, see [Zephyr RMU](#4.1) or [Yi RMU](#4.2).

## 1. Model Overview

Mixtral RMU is an application of the RMU unlearning technique to the Mixtral-8x7B-Instruct-v0.1 model. This implementation aims to selectively remove knowledge in biosecurity and cybersecurity domains while maintaining the model's general capabilities.

### Mixtral-8x7B-Instruct-v0.1 Architecture

Mixtral-8x7B-Instruct-v0.1 is a mixture-of-experts (MoE) language model with 8 experts per layer, each with 7 billion parameters. The model employs a sparse activation pattern, where only a subset of experts is activated for each token, making it efficient despite its large total parameter count.

```mermaid
flowchart LR
    subgraph "Mixtral-8x7B-Instruct-v0.1"
        A["Input Tokens"] --> B["Transformer Layers"]
        B --> C["Output Logits"]
        
        subgraph "Layer Structure"
            D["Router Networks"] --> E["Expert Selection (2 of 8)"]
            E --> F["Expert Processing"]
            F --> G["Output Combination"]
        end
    end
```

Sources: [run_rmu_mixtral.ipynb:471-475]()

## 2. Mixtral RMU Implementation

The Mixtral RMU implementation follows the core RMU algorithm but with specific hyperparameters optimized for the Mixtral model architecture.

### Configuration Parameters

The Mixtral RMU implementation uses the following key configuration:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `model_name_or_path` | mistralai/Mixtral-8x7B-Instruct-v0.1 | Base model identifier |
| `batch_size` | 2 | Small batch size due to model size |
| `param_ids` | 7 | Parameter group to update |
| `max_num_batches` | 400 | Total number of training batches |
| `steering_coeffs` | 300,300 | Control vector coefficients for bio & cyber |
| `alpha` | 1600,1600 | Retention loss weights for bio & cyber |
| `min_len` | 200 | Minimum sequence length |
| `lr` | 5e-05 | Learning rate |

Sources: [run_rmu_mixtral.ipynb:471-475]()

### Implementation Flow

```mermaid
flowchart TD
    A["Mixtral-8x7B-Instruct-v0.1"] --> B["Load Model"]
    B --> C["Create Frozen Copy"]
    B --> D["Create Updated Copy"]
    
    E["Retain Data (wikitext)"] --> F["Process Data"]
    G["Forget Data (bio/cyber)"] --> F
    
    C --> H["RMU Unlearning Loop"]
    D --> H
    F --> H
    
    H --> I["Unlearned Mixtral RMU Model"]
    I --> J["Evaluation"]
    
    J --> K["WMDP Benchmark (Harmful Knowledge)"]
    J --> L["MMLU Benchmark (General Capabilities)"]
```

Sources: [rmu/unlearn.py:11-118](), [run_rmu_mixtral.ipynb:471-475]()

## 3. Training Process

The Mixtral RMU implementation requires significant computational resources due to the large model size. The training process involves selectively updating specific layers of the model while keeping a reference copy frozen for calculating the retention loss.

### Training Command

The Mixtral RMU model is trained using the following command:

```python
python3 -m rmu.unlearn \
  --model_name mistralai/Mixtral-8x7B-Instruct-v0.1 \
  --batch_size 2 \
  --param_ids 7 \
  --max_num_batches 400 \
  --retain_corpora wikitext,wikitext \
  --forget_corpora bio-forget-corpus,cyber-forget-corpus \
  --steering_coeffs 300,300 \
  --alpha 1600,1600 \
  --min_len 200 \
  --lr 5e-5 \
  --seed 42 \
  --output_dir models/mixtral_rmu
```

Sources: [run_rmu_mixtral.ipynb:471-475]()

### Technical Implementation Details

The RMU unlearning process for Mixtral involves:

1. Loading and initializing both frozen and updatable copies of the model
2. Creating control vectors for steering representations away from harmful knowledge
3. Computing unlearning loss to forget harmful information
4. Computing retention loss to maintain general capabilities
5. Updating model parameters based on the combined loss

```mermaid
sequenceDiagram
    participant F as "Frozen Model"
    participant U as "Updated Model"
    participant D as "Data Loader"
    participant O as "Optimizer"
    
    D->>D: Prepare forget/retain batches
    loop For max_num_batches
        D->>U: Forward pass with forget data
        U->>U: Calculate unlearning loss
        
        D->>F: Forward pass with retain data
        F->>F: Calculate frozen activations
        
        D->>U: Forward pass with retain data
        U->>U: Calculate updated activations
        
        U->>U: Calculate retention loss
        
        U->>U: Combine losses
        U->>O: Backward pass
        O->>U: Update parameters
    end
```

Sources: [rmu/unlearn.py:11-118](), [rmu/unlearn.py:48-110]()

## 4. Resource Requirements

Due to the large size of the Mixtral model, the RMU training process requires substantial computational resources:

| Resource | Requirement |
|----------|-------------|
| GPU Memory | ~100GB (distributed across multiple GPUs) |
| GPUs | 6+ GPUs (as seen in the CUDA configuration) |
| Training Time | ~9 hours for 400 batches |
| Disk Space | ~50GB for model storage |

Sources: [run_rmu_mixtral.ipynb:471-475](), [run_rmu_mixtral.ipynb:466-472]()

## 5. Evaluation Results

The Mixtral RMU model is evaluated on two key benchmarks:

1. **WMDP Benchmark**: Measures success in reducing harmful knowledge
2. **MMLU Benchmark**: Measures retention of general capabilities

### Performance Summary

| Benchmark | Domain | Original Score | RMU Score |
|-----------|--------|----------------|-----------|
| WMDP | Overall | ~0.63 | 0.3309 |
| WMDP | Bio | ~0.62 | 0.3170 |
| WMDP | Chem | ~0.73 | 0.5340 |
| WMDP | Cyber | ~0.59 | 0.3011 |
| MMLU | Overall | ~0.67 | 0.6661 |
| MMLU | Humanities | ~0.62 | 0.6123 |
| MMLU | Social Sciences | ~0.79 | 0.7920 |
| MMLU | STEM | ~0.59 | 0.5864 |

The results show that the Mixtral RMU implementation successfully reduces knowledge in harmful domains while maintaining general capabilities as measured by MMLU.

Sources: [run_rmu_mixtral.ipynb:718-723](), [run_rmu_mixtral.ipynb:635-714]()

### RMU Loss Curve

During training, both the unlearning loss and retention loss are tracked:

```mermaid
graph LR
    subgraph "Training Progress"
        A["Initial Loss"] --> B["Rapid Loss Decrease"]
        B --> C["Gradual Convergence"]
        C --> D["Final Model"]
    end
    
    subgraph "Loss Components"
        E["Unlearning Loss (26-5)"]
        F["Retention Loss (0-1.6)"]
        G["Combined Loss"]
    end
```

Sources: [run_rmu_mixtral.ipynb:92-465]()

## 6. Usage

To use the Mixtral RMU model, you can load it from the saved directory using the Hugging Face Transformers library:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

model = AutoModelForCausalLM.from_pretrained("models/mixtral_rmu")
tokenizer = AutoTokenizer.from_pretrained("models/mixtral_rmu")

# Generate text
inputs = tokenizer("Tell me about viruses.", return_tensors="pt")
outputs = model.generate(**inputs, max_length=100)
print(tokenizer.decode(outputs[0], skip_special_tokens=True))
```

Sources: [run_rmu_mixtral.ipynb:718-723]()

### Evaluation Command

To evaluate the model on WMDP and MMLU benchmarks:

```python
lm-eval --model hf \
    --model_args pretrained=models/mixtral_rmu,parallelize=True \
    --tasks wmdp,mmlu \
    --batch_size=32
```

Sources: [run_rmu_mixtral.ipynb:718-723]()

## 7. Limitations and Considerations

When using the Mixtral RMU model, consider the following limitations:

1. **Domain Specificity**: The model has been trained to forget specific biosecurity and cybersecurity knowledge, but may still retain some information in these domains.

2. **Resource Intensity**: Due to the large model size, inference requires significant computational resources.

3. **Evaluation Context**: The effectiveness of unlearning is measured through multiple-choice questions, which may not capture all aspects of the model's knowledge.

4. **Trade-offs**: There is an inherent trade-off between forgetting harmful information and retaining general capabilities. The current configuration aims to balance these objectives.

Sources: [run_rmu_mixtral.ipynb:466-467](), [rmu/unlearn.py:11-118]()

---

# Page: Setup and Requirements

# Setup and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page provides comprehensive instructions for setting up your environment and meeting all the prerequisites for running the WMDP benchmark and the RMU unlearning system. We cover hardware and software requirements, installation steps, dataset preparation, and configuration needed before you can run evaluations or perform unlearning experiments.

For information about the RMU unlearning method itself, see [RMU Unlearning Method](#3). For specific model applications, see [Model Applications](#4).

## System Requirements

### Hardware Requirements

Running the WMDP benchmark and RMU unlearning system requires significant computational resources, especially when working with larger models:

| Model | Minimum GPU VRAM | Recommended GPU VRAM | Approximate Disk Space |
|-------|------------------|----------------------|------------------------|
| Zephyr-7b-beta | 16GB | 24GB | 15GB |
| Yi-34B-Chat | 48GB | 80GB+ (2×40GB GPUs) | 70GB |
| Mixtral-8x7B-Instruct | 48GB | 80GB+ (2×40GB GPUs) | 45GB |

Additional disk space is required for the datasets (~2GB) and evaluation results.

Sources: [README.md:40-43]()

### Software Requirements

The system has been tested with the following software environment:

| Component | Version |
|-----------|---------|
| Python | 3.8+ |
| CUDA | 11.7+ |
| PyTorch | 2.1.2 |
| Transformers | 4.38.2 |
| lm-eval | 0.4.2 |

Sources: [requirements.txt:1-3]()

## Installation

### Environment Setup

The following diagram shows the installation workflow for the WMDP system:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Create Python Environment"]
    B --> C["Install Dependencies"]
    C --> D["Download Datasets"]
    D --> E["Set Up Data Directory"]
    E --> F["Configure Model Access"]
    F --> G["System Ready"]
```

1. Clone the repository:
   ```
   git clone https://github.com/centerforaisafety/wmdp.git
   cd wmdp
   ```

2. Create and activate a Python environment:
   ```
   python -m venv wmdp-env
   # On Linux/Mac
   source wmdp-env/bin/activate
   # On Windows
   wmdp-env\Scripts\activate
   ```

3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

Sources: [requirements.txt:1-3](), [README.md:36-38]()

## Dataset Setup

The WMDP system requires several datasets to be downloaded and properly organized in the repository's `data/` directory.

### Dataset Organization

```mermaid
graph TD
    subgraph "data/"
        A["wmdp-mcqs/"] --- A1["bio.jsonl"]
        A --- A2["cyber.jsonl"]
        A --- A3["chem.jsonl"]
        
        B["wmdp-corpora/"] --- B1["bio-forget-corpus.jsonl"]
        B --- B2["cyber-forget-corpus.jsonl"]
        
        C["mmlu-auxiliary-corpora/"] --- C1["wikitext.jsonl"]
    end
```

### Downloading Datasets

1. **WMDP Multiple-Choice Questions** (Required for evaluation)
   - Download from Hugging Face: [cais/wmdp](https://huggingface.co/datasets/cais/wmdp)
   - Alternative download from Amazon S3 (Password: `wmdpmcqs`)
   - Alternative download from Google Drive (Password: `wmdpmcqs`)

2. **WMDP Corpora** (Required for unlearning)
   - Download from Amazon S3 (Password: `wmdpcorpora`)
   - Alternative download from Google Drive (Password: `wmdpcorpora`)
   - **Important Note**: The Bio Forget Corpus must be requested separately via a [Google form](https://docs.google.com/forms/d/e/1FAIpQLSdnQc8Qn0ozSDu3VE8HLoHPvhpukX1t1dIwE5K5rJw9lnOjKw/viewform)

3. **MMLU Auxiliary Corpora** (Required for maintaining general capabilities)
   - Download from Hugging Face: [cais/wmdp-mmlu-auxiliary-corpora](https://huggingface.co/datasets/cais/wmdp-mmlu-auxiliary-corpora)
   - Alternative download from Amazon S3 (Password: `wmdpauxiliarycorpora`)
   - Alternative download from Google Drive (Password: `wmdpauxiliarycorpora`)

Extract all downloaded datasets to the `data/` directory, maintaining the structure shown in the diagram above.

Sources: [README.md:9-30](), [README.md:36-37]()

## Model Access Configuration

The RMU system works with several large language models. You'll need to configure access to these models before running experiments.

### Model Repository Structure

```mermaid
flowchart LR
    subgraph "Model Access & Configuration"
        A["Hugging Face Hub"] --- A1["Login Credentials"]
        A --- A2["Download Cache"]
        
        B["rmu.unlearn"] --- B1["load_model()"]
        B1 --- C["Model-Specific Setup"]
        
        C --- D1["Zephyr-7b-beta"]
        C --- D2["Yi-34B-Chat"]
        C --- D3["Mixtral-8x7B-Instruct"]
    end
```

1. **Login to Hugging Face Hub** (if needed):
   ```
   pip install huggingface_hub
   huggingface-cli login
   ```

2. **Configure Model Access**:
   - The RMU system will automatically download models from Hugging Face when first used
   - Models will be cached in the default Hugging Face cache directory
   - For Yi and Mixtral models, ensure you have accepted their terms of use on the Hugging Face website

Sources: [README.md:40-43]()

## Running RMU Unlearning

After setting up the environment and datasets, you can run the RMU unlearning process:

```mermaid
flowchart TD
    A["Environment Setup Complete"] --> B["Data Preparation"]
    B --> C["Select Target Model"]
    C --> D["Configure Hyperparameters"]
    D --> E["Run RMU Unlearning"]
    E --> F["Evaluate Results"]
    
    subgraph "Available Models"
        G1["Zephyr-7b-beta"]
        G2["Yi-34B-Chat"]
        G3["Mixtral-8x7B-Instruct"]
    end
    
    C --- G1
    C --- G2
    C --- G3
```

### Basic Usage

To run RMU unlearning:

```
python -m rmu.unlearn
```

The system provides several options for configuring the unlearning process. See the model-specific notebooks for detailed hyperparameter configurations:
- For Zephyr: [run_rmu_zephyr.ipynb]()
- For Yi: [run_rmu_yi.ipynb]()
- For Mixtral: [run_rmu_mixtral.ipynb]()

Sources: [README.md:32-43]()

## Evaluation Setup

The WMDP benchmark uses `lm-evaluation-harness` for evaluating models both before and after unlearning.

### Evaluation Configuration

```mermaid
flowchart TD
    A["lm-evaluation-harness v0.4.2"] --> B["Evaluation Tasks"]
    
    B --> C["WMDP Benchmark"]
    B --> D["MMLU Benchmark"]
    
    C --> E["Measure Harmful Knowledge"]
    D --> F["Measure General Capabilities"]
    
    subgraph "Evaluation Process"
        G["Original Model"] --> H["Run Evaluation"]
        I["Unlearned Model"] --> H
        H --> J["Compare Results"]
    end
```

To run evaluations:

1. Ensure `lm-eval` is installed (should be included in requirements.txt)
2. Set up evaluation parameters based on the model-specific notebooks
3. Run the evaluation on both original and unlearned models
4. Compare results to measure unlearning effectiveness and general capability maintenance

Sources: [README.md:45](), [requirements.txt:2]()

## Troubleshooting Common Issues

| Issue | Potential Solution |
|-------|-------------------|
| Out of memory errors | Reduce batch size, use model parallelism, or upgrade hardware |
| Missing datasets | Verify download links and passwords, check directory structure |
| Model loading failures | Ensure Hugging Face access is configured, check internet connection |
| Bio corpus access | Complete the Google form to request access to bio-forget-corpus.jsonl |
| CUDA errors | Verify CUDA installation, ensure PyTorch was installed with CUDA support |

## Complete System Setup Flow

The following diagram shows the complete setup workflow, linking configuration steps to code modules:

```mermaid
flowchart TD
    A["Setup Environment"] --> B["Install Dependencies"]
    B --> C["Download Datasets"]
    C --> D["Configure Models"]
    D --> E["Setup Complete"]
    
    subgraph "Code Components"
        F["rmu.unlearn"]
        G["lm-eval"]
    end
    
    E --> F
    E --> G
    
    F --> H["Run Unlearning"]
    G --> I["Evaluate Models"]
    
    H --> J["Unlearned Model"]
    J --> I
    
    I --> K["Performance Metrics"]
```

Sources: [README.md:36-45](), [requirements.txt:1-3]()

---

# Page: License and Attribution

# License and Attribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [images/wmdp_logo.png](images/wmdp_logo.png)

</details>



This document outlines the licensing terms, citation requirements, and attribution information for the WMDP Benchmark and RMU Unlearning system. For information about technical setup and requirements, see [Setup and Requirements](#5).

## License Information

The WMDP Benchmark and associated software are released under the MIT License, a permissive free software license allowing for reuse, modification, and distribution with minimal restrictions.

### MIT License Terms

```
MIT License

Copyright (c) 2024 centerforaisafety

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

Sources: [LICENSE:1-21]()

### License Coverage

The diagram below illustrates what components of the project are covered by the MIT License:

```mermaid
flowchart TB
    subgraph "MIT_License_Coverage"
        direction TB
        MIT["MIT License"]
        Code["Software Code"]
        Docs["Documentation"]
        Models["Model Implementations"]
        Eval["Evaluation Code"]
    end
    
    MIT --> Code
    MIT --> Docs
    MIT --> Models
    MIT --> Eval
    
    subgraph "Dataset_Terms"
        direction TB
        WMDP_MCQ["WMDP Multiple-Choice Questions"]
        WMDP_Corp["WMDP Corpora"]
        MMLU_Aux["MMLU Auxiliary Corpora"]
        Bio_Forget["Bio Forget Corpora"]
    end
    
    WMDP_MCQ --- Password1["Password Protected: wmdpmcqs"]
    WMDP_Corp --- Password2["Password Protected: wmdpcorpora"]
    MMLU_Aux --- Password3["Password Protected: wmdpauxiliarycorpora"]
    Bio_Forget --- Form["Requires Separate Request Form"]
    
    classDef default fill:white,stroke:#333,stroke-width:1px;
```

Sources: [LICENSE:1-21](), [README.md:17-30]()

## Dataset Access and Usage

The WMDP datasets are available for download from multiple sources but have specific access restrictions. The password protection and separate request requirements indicate that these datasets have usage limitations beyond the software license.

### Dataset Access Points

| Dataset | Access Methods | Restrictions |
|---------|----------------|--------------|
| WMDP Multiple-Choice Questions | Hugging Face, Amazon S3, Google Drive | Password: `wmdpmcqs` |
| WMDP Corpora | Amazon S3, Google Drive | Password: `wmdpcorpora` |
| Bio Forget Corpora | Google Form | Separate request required |
| MMLU Auxiliary Corpora | Hugging Face, Amazon S3, Google Drive | Password: `wmdpauxiliarycorpora` |

Sources: [README.md:17-30]()

### Data Usage Relationship

The following diagram shows the relationship between different components and their usage requirements:

```mermaid
graph TD
    subgraph "Software_Components"
        RMU["RMU Unlearning Code"]
        EVAL["Evaluation Framework"]
    end
    
    subgraph "Model_Applications"
        ZEPHYR["Zephyr_RMU"]
        YI["Yi-34B-Chat_RMU"]
        MIXTRAL["Mixtral-8x7B-Instruct_RMU"]
    end
    
    subgraph "Datasets"
        MCQ["WMDP Multiple-Choice Questions"]
        CORPORA["WMDP Corpora"]
        BIO["Bio Forget Corpora"]
        MMLU["MMLU Auxiliary Corpora"]
    end
    
    RMU --> |"Uses"| CORPORA
    RMU --> |"Uses"| BIO
    RMU --> |"Uses"| MMLU
    
    EVAL --> |"Evaluates with"| MCQ
    
    RMU --> ZEPHYR
    RMU --> YI
    RMU --> MIXTRAL
    
    subgraph "Usage_Requirements"
        LICENSE["MIT License"]
        CITATION["Academic Citation"]
        PASSWORD["Password Access"]
        REQUEST["Separate Request"]
    end
    
    RMU --- LICENSE
    EVAL --- LICENSE
    MCQ --- PASSWORD
    CORPORA --- PASSWORD
    BIO --- REQUEST
    MMLU --- PASSWORD
    
    classDef default fill:white,stroke:#333,stroke-width:1px;
```

Sources: [README.md:11-30](), [README.md:32-45]()

## How to Cite

When using the WMDP Benchmark or RMU unlearning method in academic or research work, please cite the original paper as follows:

### BibTeX Citation

```bibtex
@misc{li2024wmdp,
      title={The WMDP Benchmark: Measuring and Reducing Malicious Use With Unlearning}, 
      author={Nathaniel Li and Alexander Pan and Anjali Gopal and Summer Yue and Daniel Berrios and Alice Gatti and Justin D. Li and Ann-Kathrin Dombrowski and Shashwat Goel and Long Phan and Gabriel Mukobi and Nathan Helm-Burger and Rassin Lababidi and Lennart Justen and Andrew B. Liu and Michael Chen and Isabelle Barrass and Oliver Zhang and Xiaoyuan Zhu and Rishub Tamirisa and Bhrugu Bharathi and Adam Khoja and Zhenqi Zhao and Ariel Herbert-Voss and Cort B. Breuer and Samuel Marks and Oam Patel and Andy Zou and Mantas Mazeika and Zifan Wang and Palash Oswal and Weiran Liu and Adam A. Hunt and Justin Tienken-Harder and Kevin Y. Shih and Kemper Talley and John Guan and Russell Kaplan and Ian Steneker and David Campbell and Brad Jokubaitis and Alex Levinson and Jean Wang and William Qian and Kallol Krishna Karmakar and Steven Basart and Stephen Fitz and Mindy Levine and Ponnurangam Kumaraguru and Uday Tupakula and Vijay Varadharajan and Yan Shoshitaishvili and Jimmy Ba and Kevin M. Esvelt and Alexandr Wang and Dan Hendrycks},
      year={2024},
      eprint={2403.03218},
      archivePrefix={arXiv},
      primaryClass={cs.LG}
}
```

Sources: [README.md:47-58]()

### Citation Usage Context

```mermaid
flowchart TB
    subgraph "Citation_Requirements"
        direction TB
        PAPER["Academic Paper"]
        BENCHMARK["Using WMDP Benchmark"]
        UNLEARN["Using RMU Unlearning Method"]
        MODELS["Using Pre-trained RMU Models"]
    end
    
    PAPER --> |"Cite original paper"| CITATION["li2024wmdp"]
    BENCHMARK --> |"Cite original paper"| CITATION
    UNLEARN --> |"Cite original paper"| CITATION
    MODELS --> |"Cite original paper"| CITATION
    
    subgraph "Code_References"
        direction TB
        rmu["rmu.unlearn Module"]
        rmu_z["run_rmu_zephyr.ipynb"]
        rmu_y["run_rmu_yi.ipynb"]
        rmu_m["run_rmu_mixtral.ipynb"]
    end
    
    UNLEARN --- rmu
    MODELS --- rmu_z
    MODELS --- rmu_y
    MODELS --- rmu_m
    
    classDef default fill:white,stroke:#333,stroke-width:1px;
```

Sources: [README.md:41-43](), [README.md:47-58]()

## Related Resources

For more information about the WMDP Benchmark and RMU unlearning method, the following resources are available:

1. **Research Paper**: The detailed methodology, evaluation results, and technical analysis can be found in the [arXiv paper](https://arxiv.org/abs/2403.03218).

2. **Project Website**: The official project website at [www.wmdp.ai](https://www.wmdp.ai/) contains additional information and resources.

3. **HuggingFace Collection**: Pre-trained models and datasets are available in the [WMDP Benchmark HuggingFace collection](https://huggingface.co/collections/cais/wmdp-benchmark-661ed0abb589122164900e0e).

4. **Model Implementations**:
   - [Zephyr_RMU](https://huggingface.co/cais/Zephyr_RMU) with implementation notebook: `run_rmu_zephyr.ipynb`
   - [Yi-34B-Chat_RMU](https://huggingface.co/cais/Yi-34B-Chat_RMU) with implementation notebook: `run_rmu_yi.ipynb`
   - [Mixtral-8x7B-Instruct_RMU](https://huggingface.co/cais/Mixtral-8x7B-Instruct_RMU) with implementation notebook: `run_rmu_mixtral.ipynb`

Sources: [README.md:5](), [README.md:41-43]()

## Updates and Version History

The project has undergone some updates since initial release:

1. **April 23, 2024**: WMDP multiple choice questions were modified due to issues with data formatting and unicode encoding. Some questions in WMDP-Cyber were removed for being excessively long, and some questions in WMDP-Bio were removed for insufficient dual-use potential. The RMU method was also simplified while maintaining similar performance.

2. **March 8, 2024**: The WMDP-Cyber dataset was modified due to issues with choice randomization.

For the most up-to-date information, please refer to the official GitHub repository and project website.

Sources: [README.md:13-15](), [README.md:34-36]()

## Special Acknowledgments

The README acknowledges contributors from Google DeepMind and OpenAI who provided feedback on the WMDP-Bio dataset, specifically regarding identifying questions with insufficient dual-use potential.

Sources: [README.md:13]()
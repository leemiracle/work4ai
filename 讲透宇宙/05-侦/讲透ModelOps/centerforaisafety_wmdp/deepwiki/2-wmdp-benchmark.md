<!-- source: DeepWiki mcp.deepwiki.com · repo centerforaisafety/wmdp · page 2 WMDP Benchmark · fetched 2026-11-28 -->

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


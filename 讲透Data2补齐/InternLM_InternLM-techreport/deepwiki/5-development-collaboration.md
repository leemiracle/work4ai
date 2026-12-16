<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/InternLM-techreport · page 5 Development Collaboration · fetched 2026-11-22 -->

# Development Collaboration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details the collaborative development effort behind InternLM, outlining the organizations and institutions involved, their roles, and the structure of the collaboration. It focuses specifically on the partnerships that enabled the creation of the 104B parameter multilingual language model. For information about the model architecture, see [Model Architecture](#2), and for details on the training methodology, see [Training Methodology](#3).

## Collaborative Structure

InternLM was developed through a structured collaboration between industry and academic institutions, with specific roles and contributions from each partner.

```mermaid
graph TD
    subgraph "Primary Contributors"
        ShAI["Shanghai AI Lab"]
        ST["SenseTime"]
    end
    
    subgraph "Academic Collaborators"
        CUHK["Chinese University of Hong Kong"]
        FU["Fudan University"]
        SJTU["Shanghai Jiaotong University"]
    end
    
    ShAI --- |"Equal contribution"| InternLM["InternLM 104B"]
    ST --- |"Equal contribution"| InternLM
    CUHK --> |"Research collaboration"| InternLM
    FU --> |"Research collaboration"| InternLM
    SJTU --> |"Research collaboration"| InternLM
```

**Diagram: InternLM Collaboration Structure**

Sources: [README.md:3-3]()

## Primary Contributors

InternLM was jointly developed by two primary contributors with equal contribution:

| Organization | Contribution Type | Role |
|--------------|-------------------|------|
| Shanghai AI Lab | Primary Development | Co-led design, implementation, and training of the 104B parameter model |
| SenseTime | Primary Development | Co-led design, implementation, and training of the 104B parameter model |

The equal contribution designation in the official documentation highlights the balanced partnership between these two organizations in bringing InternLM to fruition.

Sources: [README.md:3-3]()

## Academic Collaborators

In addition to the primary contributors, three academic institutions collaborated on the development of InternLM:

| Institution | Collaboration Area |
|-------------|-------------------|
| Chinese University of Hong Kong | Research collaboration and evaluation |
| Fudan University | Research collaboration and evaluation |
| Shanghai Jiaotong University | Research collaboration and evaluation |

These academic partners likely provided theoretical insights, helped with evaluation methodologies, and contributed domain expertise to enhance specific capabilities of the model.

Sources: [README.md:3-3]()

## Technical Collaboration Elements

The collaborative effort focused on several key technical areas where the combined expertise of all partners was leveraged:

```mermaid
flowchart TD
    DevCollab["Development Collaboration"]
    
    DevCollab --> ModelArch["Model Architecture Design<br>104B Parameters"]
    DevCollab --> TrainSys["Training System Development<br>Uniscale-LLM"]
    DevCollab --> DataCollab["Data Collection & Processing<br>1.6T Tokens"]
    DevCollab --> EvalFrame["Evaluation Framework<br>Comprehensive Benchmarks"]
    
    subgraph "Technical Development Aspects"
        ModelArch
        TrainSys
        DataCollab
        EvalFrame
    end
    
    ModelArch --> Capability["State-of-the-art Performance"]
    TrainSys --> Capability
    DataCollab --> Capability
    EvalFrame --> Verification["Performance Verification"]
    
    Verification --> Benchmarks["Benchmark Results<br>MMLU, AGIEval, C-Eval, GAOKAO"]
```

**Diagram: Technical Collaboration Elements**

Sources: [README.md:13-13](), [README.md:17-24]()

### Uniscale-LLM Training System

A significant achievement of the collaboration was the development of the Uniscale-LLM training system, which enabled efficient training of the large language model. This system was essential for managing the massive computational requirements of training a 104B parameter model on 1.6T tokens.

Sources: [README.md:13-13]()

### Multi-phase Progressive Training Process

The collaboration implemented a multi-phase progressive training process, which involved:

1. Pre-training on large corpora (1.6T tokens)
2. Fine-tuning to align with human preferences

This process required coordination between all partners to ensure effective data selection, processing, and training methodology design.

Sources: [README.md:13-13]()

## Collaborative Evaluation

The collaborative team developed a comprehensive evaluation framework to assess InternLM's capabilities across multiple domains and benchmarks.

```mermaid
graph TD
    ColEval["Collaborative Evaluation Effort"]
    
    ColEval --> CompBench["Comprehensive Benchmarks"]
    ColEval --> SpecCap["Specific Capability Assessment"]
    
    CompBench --> MMLU["MMLU<br>Multi-task Language Understanding"]
    CompBench --> AGIEval["AGIEval<br>Human-oriented Exams"]
    CompBench --> CEval["C-Eval<br>Chinese Evaluation Suite"]
    CompBench --> Gaokao["GAOKAO-Bench<br>Chinese College Entrance Exams"]
    
    SpecCap --> Knowledge["Knowledge QA<br>TriviaQA, NaturalQuestions"]
    SpecCap --> Reading["Reading Comprehension<br>RACE"]
    SpecCap --> ChineseUnd["Chinese Understanding<br>CLUE, FewCLUE"]
    SpecCap --> Mathematics["Mathematics<br>GSM8k, MATH"]
    SpecCap --> CodingSkills["Coding<br>HumanEval, MBP"]
```

**Diagram: Collaborative Evaluation Framework**

Sources: [README.md:46-81]()

This collaborative evaluation approach leveraged the expertise of all partners to design and implement a diverse set of benchmarks that could holistically assess the model's capabilities, particularly in areas like Chinese language understanding, where the academic institutions brought specialized knowledge.

## Publication and Attribution

The collaborative nature of InternLM's development is recognized in the project's citation format, which attributes the work to the "InternLM Team" rather than individual organizations, highlighting the joint nature of the development effort.

```
@misc{2023internlm,
    title={InternLM: A Multilingual Language Model with Progressively Enhanced Capabilities},
    author={InternLM Team},
    howpublished = {\url{https://github.com/InternLM/InternLM-techreport}},
    year={2023}
}
```

Sources: [README.md:87-93]()

## Summary

The development of InternLM represents a successful collaboration between industry leaders (Shanghai AI Lab and SenseTime) and academic institutions (CUHK, Fudan University, and Shanghai Jiaotong University). This collaborative approach combined industrial-scale resources with academic expertise to create a state-of-the-art multilingual language model with 104B parameters.

The collaboration spanned multiple technical aspects, including model architecture design, development of the Uniscale-LLM training system, implementation of a multi-phase progressive training process, and creation of a comprehensive evaluation framework.

Sources: [README.md:3-3](), [README.md:13-13]()

---


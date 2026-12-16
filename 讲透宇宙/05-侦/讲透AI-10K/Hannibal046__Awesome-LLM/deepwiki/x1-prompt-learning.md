<!-- source: DeepWiki mcp.deepwiki.com · repo Hannibal046/Awesome-LLM · extra page Prompt Learning · fetched 2026-11-19 -->

# Prompt Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paper_list/prompt_learning.md](paper_list/prompt_learning.md)

</details>



## Purpose and Scope

This document covers the prompt learning research collection within the Awesome-LLM repository, focusing on how Large Language Models learn from and adapt their behavior based on prompt design. Prompt learning encompasses the fundamental research into prompt-based learning mechanisms and their theoretical foundations.

For specific prompt optimization techniques, see [Prompt Tuning](#3.3.2). For broader prompt design strategies, see [Prompt Engineering](#3.3). For context-based learning approaches, see [In-Context Learning](#3.4).

## Repository Organization

The prompt learning collection is maintained in `paper_list/prompt_learning.md`, which serves as a curated bibliography of foundational research papers. The file follows the standard Awesome-LLM organization pattern with chronological paper listings and supplementary resource sections.

### File Structure Overview

```mermaid
graph TB
    subgraph "Repository Root"
        README["README.md"]
    end
    
    subgraph "Paper Collections"
        paper_list["paper_list/"]
        prompt_learning["prompt_learning.md"]
    end
    
    subgraph "Content Sections"
        papers_section["## Papers"]
        year_2020["### 2020"]
        year_2021["### 2021"] 
        resources_section["## Useful Resources"]
    end
    
    README --> paper_list
    paper_list --> prompt_learning
    prompt_learning --> papers_section
    papers_section --> year_2020
    papers_section --> year_2021
    prompt_learning --> resources_section
```

Sources: [paper_list/prompt_learning.md:1-16]()

## Research Timeline and Papers

The prompt learning collection tracks the historical development of prompt-based learning research, organized chronologically to show the evolution of the field.

### Foundational Research

| Year | Paper Title | Significance |
|------|-------------|--------------|
| 2020-12 | Making Pre-trained Language Models Better Few-shot Learners | Early work on prompt-based few-shot learning |
| 2021-07 | Pre-train, Prompt, and Predict: A Systematic Survey | Comprehensive survey of prompting methods |

### Research Evolution Diagram

```mermaid
timeline
    title "Prompt Learning Research Timeline"
    
    section 2020
        December : Making Pre-trained Language Models Better Few-shot Learners
                : Foundation for few-shot prompting
    
    section 2021  
        July : Pre-train Prompt and Predict Survey
             : Systematic categorization of prompting methods
```

Sources: [paper_list/prompt_learning.md:5-13]()

## Content Organization System

The prompt learning documentation follows the standardized Awesome-LLM paper collection format, enabling consistent navigation and discovery across different technique areas.

### Document Structure Mapping

```mermaid
graph LR
    subgraph "prompt_learning.md Structure"
        title["# Prompt Learning"]
        papers["## Papers"] 
        year_sections["### Year Sections"]
        paper_entries["Paper Entries with Links"]
        resources["## Useful Resources"]
    end
    
    subgraph "Paper Entry Format"
        date_title["(YYYY-MM) **Title**"]
        paper_link["[paper](arxiv_url)"]
        description["Optional Description Block"]
    end
    
    papers --> year_sections
    year_sections --> paper_entries  
    paper_entries --> date_title
    paper_entries --> paper_link
    paper_entries --> description
    
    title --> papers
    title --> resources
```

Sources: [paper_list/prompt_learning.md:1-16]()

## Integration with Broader LLM Techniques

Prompt learning research provides the theoretical foundation for several related LLM techniques catalogued in the repository. The relationships between these areas reflect the hierarchical organization of the codebase.

### Technique Relationship Map

```mermaid
graph TB
    subgraph "LLM Techniques (Section 3)"
        prompt_engineering["3.3 Prompt Engineering"]
        
        subgraph "Prompt Engineering Subsections"
            prompt_learning["3.3.1 prompt_learning.md"]
            prompt_tuning["3.3.2 Prompt Tuning"] 
        end
        
        subgraph "Related Techniques"
            in_context["3.4 In-Context Learning"]
            chain_of_thought["3.5 Chain-of-Thought"]
        end
    end
    
    prompt_engineering --> prompt_learning
    prompt_engineering --> prompt_tuning
    prompt_learning -.-> in_context
    prompt_learning -.-> chain_of_thought
```

Sources: [paper_list/prompt_learning.md:1-16]()

## Survey Paper Significance

The 2021 "Pre-train, Prompt, and Predict" survey holds special significance in the collection, marked with a descriptive note indicating its comprehensive nature. This systematic survey serves as the primary reference for understanding the broader landscape of prompting methods.

### Survey Content Structure

```mermaid
mindmap
    root))"Pre-train, Prompt, and Predict Survey"((
        Prompting Paradigm
            Pre-training Phase
            Prompt Design
            Prediction Methods
        Systematic Categorization
            Template-based Prompts
            Verbalizer Design
            Training Strategies
        Research Directions
            Few-shot Learning
            Model Adaptation
            Performance Analysis
```

Sources: [paper_list/prompt_learning.md:11-13]()

## Resource Extension Points

The `## Useful Resources` section in the prompt learning file provides an extension point for additional materials beyond academic papers. Currently empty, this section follows the standard Awesome-LLM pattern of supplementing paper collections with practical resources.

### Resource Integration Pattern

```mermaid
graph TD
    papers_section["## Papers Section"]
    resources_section["## Useful Resources Section"]
    
    subgraph "Standard Resource Types"
        tutorials["Tutorial Links"]
        code_repos["Code Repositories"] 
        datasets["Datasets"]
        tools["Implementation Tools"]
    end
    
    papers_section --> resources_section
    resources_section -.-> tutorials
    resources_section -.-> code_repos
    resources_section -.-> datasets
    resources_section -.-> tools
```

Sources: [paper_list/prompt_learning.md:15-16]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo sail-sg/understand-r1-zero · page 5 Analysis Tools · fetched 2026-11-13 -->

# Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analysis/answering_ability.py](analysis/answering_ability.py)
- [analysis/keyword_count.py](analysis/keyword_count.py)
- [analysis/sr_detection.py](analysis/sr_detection.py)

</details>



## Purpose and Scope

The Analysis Tools system provides components for evaluating and analyzing model responses generated during the evaluation phase. These tools focus specifically on detecting self-reflection behaviors, assessing answering ability, and quantifying the presence of specific reasoning patterns in model outputs. 

For information about the overall evaluation system and datasets, see [Evaluation System](#4).

Sources: [analysis/sr_detection.py:15-29](), [analysis/answering_ability.py:15-27](), [analysis/keyword_count.py:15-26]()

## System Overview

The Analysis Tools consist of three main components that work together to provide a comprehensive analysis of model outputs:

1. **Self-Reflection Detection** - Identifies whether model responses exhibit self-reflection behaviors
2. **Answering Ability Analysis** - Determines if model responses actually attempt to answer the given questions
3. **Keyword Counting** - Quantifies the presence of self-reflection markers at both response and question levels

### System Architecture

```mermaid
flowchart TD
    subgraph "Evaluation Pipeline"
        EM["evaluate_model.py"]
        MO["Model Outputs (JSON)"]
    end
    
    subgraph "Analysis Tools"
        SR["sr_detection.py\nSelf-Reflection Detection"]
        AA["answering_ability.py\nAnswering Ability Analysis"]
        KC["keyword_count.py\nKeyword Counting"]
    end

    EM -->|"Generates"| MO
    MO -->|"Input to"| SR
    MO -->|"Input to"| AA
    SR -->|"Detection Results"| KC
    
    class SR,AA,KC important
```

Sources: [analysis/sr_detection.py](), [analysis/answering_ability.py](), [analysis/keyword_count.py]()

## Self-Reflection Detection

The Self-Reflection Detection component analyzes model responses to identify instances where the model exhibits self-reflection behavior during problem-solving. This detection is critical for understanding the model's reasoning process and meta-cognition capabilities.

### Detection Methods

The system employs two complementary methods to detect self-reflection:

1. **Keyword-based Detection**: Searches for specific self-reflection markers in the text
2. **LLM-based Detection**: Uses an external LLM to assess whether self-reflection is present

```mermaid
flowchart LR
    subgraph "SR Detection Process"
        I["Input JSON\nModel Responses"]
        KD["Keyword Detection"]
        LD["LLM-based Detection"]
        O["Output JSON\nwith SR Analysis"]
    end

    subgraph "Classification Categories"
        C0["Category 0:\nOff-topic/Irrelevant"]
        C1["Category 1:\nAttempts answer\nwithout self-reflection"]
        C2["Category 2:\nDemonstrates\nself-reflection"]
        C3["Category 3:\nPython code only\nwithout self-reflection"]
    end

    I --> KD
    I --> LD
    KD --> O
    LD --> O
    
    LD --> C0
    LD --> C1
    LD --> C2
    LD --> C3
```

Sources: [analysis/sr_detection.py:30-149]()

### Keyword Detection

The keyword detection method searches for specific self-reflection markers in the model's response. These keywords include terms like "recheck," "rethink," "reassess," etc., which indicate that the model is revisiting its reasoning process.

The system maintains a comprehensive list of self-reflection keywords:

```
recheck, rethink, reassess, reevaluate, re-evaluate, reevaluation, 
re-examine, reexamine, reconsider, reanalyze, double-check, 
check again, think again, verify again, go over the steps
```

Sources: [analysis/sr_detection.py:93-109]()

### LLM-based Detection

The LLM-based detection method uses a more sophisticated approach by prompting an external language model (typically GPT-4) to analyze the response. The system provides detailed instructions to categorize each response into one of four categories:

1. **Category 0**: Off-topic, nonsensical, incoherent responses
2. **Category 1**: Responses that attempt to answer the question without self-reflection
3. **Category 2**: Responses that demonstrate self-reflection at any level
4. **Category 3**: Responses consisting solely of Python code without self-reflection

Sources: [analysis/sr_detection.py:33-70](), [analysis/sr_detection.py:119-134]()

## Answering Ability Analysis

The Answering Ability Analysis component evaluates whether a model's response actually attempts to answer the given question, regardless of the correctness of the answer. This helps identify cases where models might be producing irrelevant content or hallucinations.

### Detection Methodology

This component uses an LLM-based approach to classify responses into two categories:
- **0**: The output is not trying to answer the question
- **1**: The output attempts to answer the question

```mermaid
flowchart TD
    subgraph "Answering Ability Analysis"
        I["Input JSON\nModel Responses"]
        P["LLM-based\nEvaluation"]
        C["Classification\n0 or 1"]
        O["Output JSON\nwith Analysis"]
    end

    subgraph "Statistics"
        QC["Question Completion\nCount (0)"]
        QA["Question Answering\nCount (1)"]
        OT["Other Count"]
    end

    I -->|"Format prompt"| P
    P -->|"Classify responses"| C
    C --> O
    
    C -->|"Accumulate"| QC
    C -->|"Accumulate"| QA
    C -->|"Accumulate"| OT
    
    QC --> O
    QA --> O
    OT --> O
```

Sources: [analysis/answering_ability.py:30-112]()

### LLM Prompt Design

The system uses a carefully designed prompt to instruct the external LLM on how to classify the responses:

```
I will send you a question and a long output generated by an LLM. 
Your task is to determine whether the output attempts to answer the 
question or not...

- Return 0 → The output is not trying to answer the question
- Return 1 → The output attempts to answer the question
```

The prompt includes specific examples and formatting requirements to ensure consistent classification.

Sources: [analysis/answering_ability.py:33-49]()

## Keyword Counting

The Keyword Counting component quantifies the presence of self-reflection markers in model responses at both the question level and response level. This provides a more detailed statistical analysis of self-reflection patterns.

### Counting Methodology

The system counts self-reflection occurrences at two levels:

1. **Response-level**: Counts how many individual responses contain self-reflection markers
2. **Question-level**: Determines whether any response for a given question contains self-reflection markers

```mermaid
flowchart TD
    subgraph "Keyword Counting Process"
        I["Input JSON\nWith SR Detection"]
        RL["Response-level\nCounting"]
        QL["Question-level\nCounting"]
        R["Results\nOutput"]
    end

    subgraph "Detection Methods"
        KD["Keyword Detection"]
        LD["LLM Detection"]
        CD["Cross Detection\n(both methods)"]
    end

    I --> RL
    I --> QL
    
    KD --> RL
    LD --> RL
    CD --> RL
    
    KD --> QL
    LD --> QL
    CD --> QL
    
    RL --> R
    QL --> R
```

Sources: [analysis/keyword_count.py:29-123]()

### Question vs. Response Level

The system makes an important distinction between question-level and response-level counts:

- **Response-level**: Each individual model response is counted separately
- **Question-level**: A question is counted only once if any of its responses exhibits self-reflection

This distinction allows for different types of analysis - response-level counts measure the overall frequency of self-reflection in model outputs, while question-level counts measure the proportion of questions that trigger at least one self-reflective response.

Sources: [analysis/keyword_count.py:77-121]()

## Usage Examples

### Self-Reflection Detection

To detect self-reflection in model responses:

```bash
python sr_detection.py --file_name deepseek_v3_base.json --n_samples 8
```

This will analyze the responses in the specified JSON file using both keyword and LLM-based detection methods, and save the results to a new file with the "_sr" suffix.

Sources: [analysis/sr_detection.py:27]()

### Answering Ability Analysis

To evaluate answering ability in model responses:

```bash
python answering_ability.py --file_name deepseek_v3_base.json
```

This will analyze whether each response attempts to answer the question, and save the results to a new file with the "_ab" suffix.

Sources: [analysis/answering_ability.py:26]()

### Keyword Counting

To count self-reflection keywords:

```bash
python keyword_count.py --file_name deepseek_v3_base.json --n_samples 8
```

This will count self-reflection keywords at both response and question levels, and print the results.

Sources: [analysis/keyword_count.py:25]()

## Integration with Evaluation Pipeline

The Analysis Tools are designed to process the output of the evaluation system. The typical workflow is:

1. Run model evaluation to generate response files
2. Process these files with self-reflection detection
3. Process the same files with answering ability analysis
4. Run keyword counting on the self-reflection detection results
5. Analyze the combined results to gain insights into model behavior

This pipeline allows researchers to quantify important aspects of model reasoning and self-reflection capabilities, providing valuable data for understanding how models like R1-Zero perform on mathematical reasoning tasks.

Sources: [analysis/sr_detection.py](), [analysis/answering_ability.py](), [analysis/keyword_count.py]()

---


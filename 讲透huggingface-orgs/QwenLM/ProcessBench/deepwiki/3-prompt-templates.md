<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/ProcessBench · page 3 Prompt Templates · fetched 2026-11-18 -->

# Prompt Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/templates/critique_template.txt](code/templates/critique_template.txt)
- [code/templates/judge_template.txt](code/templates/judge_template.txt)
- [code/templates/reformat_template.txt](code/templates/reformat_template.txt)

</details>



The prompt template system provides standardized text templates for structuring evaluation tasks in ProcessBench. These templates define the input format and instructions for different types of mathematical reasoning evaluation, including error identification, answer validation, and solution formatting. The templates are used by both the general LLM evaluation system and specialized evaluation workflows.

For information about how these templates are used in evaluation workflows, see [General LLM Evaluation](#2.1) and [Process Reward Model Evaluation](#2.2).

## Template System Architecture

ProcessBench uses a file-based template system where each template serves a specific evaluation purpose. The templates are stored as plain text files with placeholder variables that get populated during evaluation.

**Template System Overview**

```mermaid
graph TB
    subgraph "Template Files"
        CRITIQUE["critique_template.txt<br/>Error Identification"]
        JUDGE["judge_template.txt<br/>Answer Validation"] 
        REFORMAT["reformat_template.txt<br/>Solution Formatting"]
    end
    
    subgraph "Template Variables"
        PROBLEM["{problem}<br/>Math problem text"]
        TAGGED_RESPONSE["{tagged_response}<br/>Solution with paragraph tags"]
        SOLUTION["{solution}<br/>Reference solution"]
        RESPONSE["{response}<br/>AI-generated response"]
    end
    
    subgraph "Evaluation Integration"
        GENERAL_EVAL["run_eval.py<br/>General LLM Evaluation"]
        PRM_EVAL["run_eval_prm_rlhflow.py<br/>PRM Evaluation"]
    end
    
    CRITIQUE --> PROBLEM
    CRITIQUE --> TAGGED_RESPONSE
    
    JUDGE --> PROBLEM
    JUDGE --> SOLUTION
    JUDGE --> RESPONSE
    
    REFORMAT --> PROBLEM
    REFORMAT --> RESPONSE
    
    CRITIQUE --> GENERAL_EVAL
    JUDGE --> GENERAL_EVAL
    REFORMAT --> GENERAL_EVAL
    
    CRITIQUE -.-> PRM_EVAL
    JUDGE -.-> PRM_EVAL
```

Sources: [code/templates/critique_template.txt:1-13](), [code/templates/judge_template.txt:1-23](), [code/templates/reformat_template.txt:1-31]()

## Template Variable System

The templates use a consistent variable substitution system where placeholder variables in curly braces are replaced with actual content during evaluation.

| Variable | Usage | Description |
|----------|-------|-------------|
| `{problem}` | All templates | The mathematical problem statement |
| `{tagged_response}` | critique_template.txt | Solution text with paragraph tags and indices |
| `{solution}` | judge_template.txt | Ground truth reference solution |
| `{response}` | judge_template.txt, reformat_template.txt | AI-generated solution text |

**Template Variable Flow**

```mermaid
flowchart LR
    subgraph "Input Data"
        DATASET["ProcessBench Dataset<br/>Mathematical Problems"]
        AI_OUTPUT["Model Responses<br/>Generated Solutions"]
        REFERENCE["Reference Solutions<br/>Ground Truth"]
    end
    
    subgraph "Variable Population"
        PROBLEM_VAR["{problem}"]
        RESPONSE_VAR["{response}"]
        SOLUTION_VAR["{solution}"]
        TAGGED_VAR["{tagged_response}"]
    end
    
    subgraph "Template Processing"
        TEMPLATE_ENGINE["Template Substitution<br/>Variable Replacement"]
    end
    
    DATASET --> PROBLEM_VAR
    AI_OUTPUT --> RESPONSE_VAR
    REFERENCE --> SOLUTION_VAR
    AI_OUTPUT --> TAGGED_VAR
    
    PROBLEM_VAR --> TEMPLATE_ENGINE
    RESPONSE_VAR --> TEMPLATE_ENGINE
    SOLUTION_VAR --> TEMPLATE_ENGINE
    TAGGED_VAR --> TEMPLATE_ENGINE
```

Sources: [code/templates/critique_template.txt:5-9](), [code/templates/judge_template.txt:7-15](), [code/templates/reformat_template.txt:25-31]()

## Critique Template

The critique template is designed for error identification in mathematical solutions. It instructs the model to review solutions paragraph by paragraph and identify the location of the earliest error.

### Structure and Format

The critique template [code/templates/critique_template.txt:1-13]() follows this structure:

1. **Problem Presentation**: Displays the mathematical problem using `{problem}` variable
2. **Solution Analysis**: Shows the solution with paragraph tags using `{tagged_response}` variable  
3. **Task Instructions**: Requests paragraph-by-paragraph review and error identification
4. **Output Format**: Requires the error location index in `\boxed{}` format

### Key Features

- **Paragraph Indexing**: Solutions are expected to be pre-tagged with paragraph indices starting from 0
- **Error Location**: Returns the index of the paragraph containing the earliest error
- **No Error Handling**: Returns -1 when no errors are found
- **Structured Output**: Uses `\boxed{}` format for answer extraction

Sources: [code/templates/critique_template.txt:1-13]()

## Judge Template  

The judge template performs binary comparison between AI-generated solutions and reference solutions, focusing solely on final answer correctness.

### Evaluation Criteria

The judge template [code/templates/judge_template.txt:1-23]() evaluates based on:

1. **Final Answer Match**: Only the final numerical/symbolic answer matters
2. **Process Independence**: Different reasoning steps are acceptable if the final answer is correct
3. **Binary Output**: Simple "Yes" or "No" response format
4. **Reference Comparison**: Uses ground truth solutions for validation

### Template Sections

- **Problem Context**: Presents the mathematical problem using `{problem}`
- **Reference Solution**: Shows the ground truth using `{solution}` 
- **AI Solution**: Displays the generated response using `{response}`
- **Evaluation Instructions**: Clear criteria for answer comparison
- **Response Format**: Constrains output to "Yes" or "No"

Sources: [code/templates/judge_template.txt:1-23]()

## Reformat Template

The reformat template improves the readability of mathematical solutions by adding proper paragraph structure without altering content.

### Formatting Rules

The reformat template [code/templates/reformat_template.txt:1-31]() implements these guidelines:

1. **Paragraph Breaks**: Insert `\n\n` for logical reasoning step separation
2. **Content Preservation**: No content modification except for itemized lists
3. **Mathematical Formulas**: Keep formulas within paragraphs, not as separate blocks
4. **List Conversion**: Transform itemized lists to written format ("First/Second/Third")
5. **Logical Structure**: Each paragraph represents a distinct reasoning step

### Processing Workflow

The reformat template processes solutions through:

- **Case Analysis**: Separate paragraphs for different cases in the solution
- **Formula Integration**: Mathematical expressions remain embedded in text
- **Step Identification**: Each logical advancement becomes a paragraph
- **Length Control**: Avoid overly long paragraphs that combine multiple steps

Sources: [code/templates/reformat_template.txt:1-31]()

## Integration with Evaluation Systems

The template system integrates with ProcessBench evaluation workflows through standardized interfaces and variable substitution.

**Template Integration Architecture**

```mermaid
graph TB
    subgraph "Evaluation Workflows"
        RUN_EVAL["run_eval.py<br/>apply_chat_template()<br/>prepare_input_boxed()"]
        RUN_PRM["run_eval_prm_rlhflow.py<br/>Step-by-step processing"]
    end
    
    subgraph "Template Loading"
        FILE_SYSTEM["File System<br/>Template file loading"]
        VAR_SUB["Variable Substitution<br/>Format string replacement"]
    end
    
    subgraph "Model Interface"
        VLLM_SERVER["vLLM Server<br/>localhost:8000<br/>Model inference"]
        CHAT_TEMPLATE["apply_chat_template()<br/>Format for specific models"]
    end
    
    subgraph "Output Processing"
        ANSWER_EXTRACT["Answer Extraction<br/>\\boxed{} pattern matching"]
        RESULT_FORMAT["Result Formatting<br/>JSONL output structure"]
    end
    
    RUN_EVAL --> FILE_SYSTEM
    RUN_PRM --> FILE_SYSTEM
    
    FILE_SYSTEM --> VAR_SUB
    VAR_SUB --> CHAT_TEMPLATE
    CHAT_TEMPLATE --> VLLM_SERVER
    
    VLLM_SERVER --> ANSWER_EXTRACT
    ANSWER_EXTRACT --> RESULT_FORMAT
```

Sources: [code/templates/critique_template.txt:1-13](), [code/templates/judge_template.txt:1-23](), [code/templates/reformat_template.txt:1-31]()

## Template Usage Patterns

The templates support different evaluation strategies depending on the specific workflow requirements:

| Template | Primary Use Case | Output Format | Integration Point |
|----------|------------------|---------------|-------------------|
| critique_template.txt | Error identification in reasoning steps | `\boxed{index}` or `\boxed{-1}` | General LLM evaluation |
| judge_template.txt | Final answer validation against reference | "Yes" or "No" | Both evaluation systems |
| reformat_template.txt | Solution readability improvement | Reformatted text with `\n\n` | Preprocessing workflow |

The template system provides the foundation for consistent evaluation across different models and reasoning tasks, ensuring standardized prompting and reliable result interpretation.

Sources: [code/templates/critique_template.txt:11-13](), [code/templates/judge_template.txt:19-23](), [code/templates/reformat_template.txt:19-31]()

---


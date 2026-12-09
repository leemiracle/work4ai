<!-- source: DeepWiki mcp.deepwiki.com · repo keirp/automatic_prompt_engineer · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [automatic_prompt_engineer/ape.py](automatic_prompt_engineer/ape.py)
- [demo.py](demo.py)

</details>



This page provides a comprehensive introduction to the Automatic Prompt Engineer (APE) system - a tool designed to automatically generate, evaluate, and optimize prompts for large language models. APE addresses the challenge of prompt engineering by systematically searching for effective prompts that can elicit desired behaviors from language models.

For more detailed information about specific components, please refer to the following pages:
- For web interface details, see [Web Interface](#2)
- For core APE algorithms, see [Core APE Logic](#3)
- For benchmark tasks used for evaluation, see [Benchmark Tasks](#4)

## System Purpose and Capabilities

The Automatic Prompt Engineer allows users to:

1. Automatically generate candidate prompts based on input-output examples
2. Evaluate these prompts using various metrics
3. Select the most effective prompts for deployment
4. Estimate the cost of prompt generation and evaluation
5. Deploy optimized prompts for use with new inputs

Sources: [demo.py:1-507](), [automatic_prompt_engineer/ape.py:1-315]()

## High-Level Architecture

**System Architecture Overview**

```mermaid
graph TD
    User["User"] -->|"interacts with"| UI["Web Interface\n(demo.py)"]
    UI -->|"calls"| APE["APE Core\n(ape.py)"]
    APE -->|"generate_prompts()"| Gen["Prompt Generation"]
    APE -->|"evaluate_prompts()"| Eval["Prompt Evaluation"]
    APE -->|"estimate_cost()"| Cost["Cost Estimation"]
    
    Gen -->|"uses"| LLM["Language Models\n(OpenAI API)"]
    Eval -->|"uses"| LLM
    
    UI -->|"displays results"| Results["Ranked Prompts"]
    
    subgraph "Core Components"
        APE
        Gen
        Eval
        Cost
    end
```

Sources: [demo.py:58-139](), [automatic_prompt_engineer/ape.py:105-159]()

## APE Workflow

**APE Process Flow**

```mermaid
flowchart TD
    Start["Start"] --> LoadData["Load Dataset\nload_task() / parse_data()"]
    LoadData --> Configure["Configure Parameters"]
    Configure --> Generate["Generate Candidate Prompts\ngenerate_prompts()"]
    Generate --> Deduplicate["Deduplicate Prompts"]
    Deduplicate --> Evaluate["Evaluate Prompts\nevaluate_prompts()"]
    Evaluate --> Rank["Rank by Score"]
    Rank --> Deploy["Deploy Best Prompt\nrun_prompt()"]
    
    Configure -->|"Optional"| EstimateCost["Estimate Costs\nestimate_cost()"]
    
    subgraph "Input/Output Data"
        InputData["Input Examples"]
        OutputData["Expected Outputs"]
    end
    
    InputData --> LoadData
    OutputData --> LoadData
```

Sources: [demo.py:21-48](), [demo.py:58-139](), [automatic_prompt_engineer/ape.py:105-159]()

## Core Components

### Prompt Generation

APE generates candidate prompts using a language model (like GPT) by providing it with:
- A template for prompt generation
- Demonstration examples (input-output pairs)
- Configuration parameters

The system supports two generation modes:
- **Forward mode**: The model completes a prompt after seeing examples
- **Insert mode**: The model inserts text into a specific position in the template

Sources: [automatic_prompt_engineer/ape.py:105-148](), [demo.py:41-48]()

### Prompt Evaluation

After generating candidate prompts, APE evaluates them to determine effectiveness:

1. Each prompt is used with test inputs
2. Evaluation occurs using methods like likelihood scoring or bandit algorithms
3. Prompts are ranked by their performance scores

Sources: [automatic_prompt_engineer/ape.py:150-159](), [automatic_prompt_engineer/ape.py:162-190]()

### Cost Estimation

Before running a potentially expensive prompt generation and evaluation process, APE can estimate the cost:

- Calculates token usage for generation queries
- Calculates token usage for evaluation queries
- Returns total estimated cost in dollars

Sources: [automatic_prompt_engineer/ape.py:193-249](), [demo.py:174-248]()

## Interfaces and Templates

**Template System**

```mermaid
classDiagram
    class EvalTemplate {
        +String template
        +fill(prompt, input, output)
        +convert_to_generation_template()
    }
    
    class GenerationTemplate {
        +String template
        +fill(demos)
    }
    
    class DemosTemplate {
        +String template
        +fill(input, output)
        +fill_demos(inputs, outputs)
    }
    
    class APE {
        +find_prompts()
        +evaluate_prompts()
        +estimate_cost()
    }
    
    APE --> EvalTemplate : uses
    APE --> GenerationTemplate : uses
    APE --> DemosTemplate : uses
```

The template system allows APE to:
- Format prompts consistently for the language model
- Insert inputs, outputs, and demonstrations in the right places
- Create templates for both generation and evaluation

Sources: [automatic_prompt_engineer/ape.py:131-137](), [demo.py:59-68]()

## Data Flow

**Data Flow in APE**

```mermaid
flowchart LR
    InputOutput["Input-Output Pairs"] -->|"load_task()/parse_data()"| Dataset["Parsed Dataset"]
    Dataset -->|"Subsample"| TrainData["Training Data"]
    Dataset -->|"Hold out"| TestData["Test Data"]
    
    TrainData -->|"prompt_gen_template"| Generator["Prompt Generator"]
    Generator -->|"generate_prompts()"| Candidates["Candidate Prompts"]
    Candidates -->|"Deduplicate"| UniquePrompts["Unique Prompts"]
    
    UniquePrompts -->|"eval_template"| Evaluator["Prompt Evaluator"]
    TestData -->|"Test cases"| Evaluator
    Evaluator -->|"evaluate_prompts()"| ScoredPrompts["Scored Prompts"]
    
    ScoredPrompts -->|"prompts_to_df()"| Results["Results DataFrame"]
    ScoredPrompts -->|"Select best"| BestPrompt["Best Prompt"]
    
    UserInput["User Input"] -->|"run_prompt()"| Deployment["Prompt Deployment"]
    BestPrompt -->|"Use in"| Deployment
    Deployment -->|"generate_text()"| Output["Model Output"]
```

Sources: [demo.py:21-48](), [demo.py:58-139](), [automatic_prompt_engineer/ape.py:105-159]()

## Configuration

APE provides multiple ways to configure the system:

| Configuration Area | Parameters | Description |
|-------------------|------------|-------------|
| Models | `prompt_gen_model`, `eval_model` | Language models used for generation and evaluation |
| Prompt Generation | `prompt_gen_mode`, `num_prompts`, `prompt_gen_batch_size` | Controls how prompts are generated |
| Evaluation | `eval_rounds`, `eval_batch_size`, `num_samples` | Parameters for evaluation process |
| Advanced | `num_subsamples`, `num_demos`, `num_few_shot` | Fine-tuning of the APE process |
| Templates | `eval_template`, `prompt_gen_template`, `demos_template` | Templates for different stages of the process |

Sources: [demo.py:380-411](), [automatic_prompt_engineer/ape.py:105-112]()

## Usage Modes

### Basic Mode

The basic mode simplifies the APE process by providing reasonable defaults for most parameters. Users need to provide:
- Input-output examples
- Basic configuration parameters

This mode is implemented in `basic_ape()` and `simple_ape()` functions.

Sources: [demo.py:142-151](), [automatic_prompt_engineer/ape.py:17-56]()

### Advanced Mode

The advanced mode offers more control over the APE process, allowing users to:
- Customize templates
- Configure subsample sizes
- Adjust evaluation parameters
- Fine-tune the prompt generation process

This mode is implemented in `advance_ape()` function.

Sources: [demo.py:154-171](), [automatic_prompt_engineer/ape.py:105-159]()

## Integration with Language Models

APE interfaces with language models (primarily OpenAI's GPT models) for:
1. Generating candidate prompts based on examples
2. Evaluating prompt effectiveness
3. Deploying the final optimized prompt

The integration is abstracted by the `llm` module, allowing for potential extensions to other models.

Sources: [demo.py:10-18](), [automatic_prompt_engineer/ape.py:1-2]()

---


# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [automatic_prompt_engineer/ape.py](automatic_prompt_engineer/ape.py)
- [demo.py](demo.py)

</details>



This document describes the overall architecture of the Automatic Prompt Engineer (APE) system, detailing the relationships between components and how data flows through the system. It provides a technical overview of how APE automatically generates and evaluates prompts for language models, focusing on the code structure and key components.

For information about key concepts used in APE, see [Key Concepts](#1.2).

## Overall Architecture

### High-Level System Architecture

```mermaid
graph TD
    subgraph "User Interface Layer"
        Gradio["Gradio Web Interface"]
    end
    
    subgraph "Core APE Logic"
        FindPrompts["find_prompts()"]
        EvaluatePrompts["evaluate_prompts()"]
        EstimateCost["estimate_cost()"]
    end
    
    subgraph "Functional Modules"
        Generate["generate_prompts()"]
        Evaluate["evalute_prompts()"]
        Config["config"]
        Template["template"]
        LLM["llm"]
    end
    
    subgraph "External Services"
        OpenAI["OpenAI API"]
    end
    
    Gradio -->|"calls"| FindPrompts
    Gradio -->|"calls"| EstimateCost
    
    FindPrompts -->|"uses"| Generate
    FindPrompts -->|"uses"| Evaluate
    FindPrompts -->|"uses"| Config
    FindPrompts -->|"uses"| Template
    
    EvaluatePrompts -->|"uses"| Evaluate
    EstimateCost -->|"estimates"| Generate
    EstimateCost -->|"estimates"| Evaluate
    
    Generate -->|"uses"| LLM
    Evaluate -->|"uses"| LLM
    
    LLM -->|"calls"| OpenAI
```

Sources: [demo.py:1-507](), [automatic_prompt_engineer/ape.py:1-315]()

### Core Components and Data Flow

```mermaid
flowchart TD
    subgraph "Input"
        InputData["Input Dataset"]
        OutputData["Output Dataset"]
    end
    
    subgraph "APE Workflow"
        Parse["parse_data()"]
        Generate["generate_prompts()"]
        Deduplicate["Deduplicate Prompts"]
        Evaluate["evaluate_prompts()"]
        Rank["Rank by Score"]
    end
    
    subgraph "Configuration"
        GenConfig["Generation Config"]
        EvalConfig["Evaluation Config"]
        Templates["Templates"]
    end
    
    subgraph "Output"
        Results["Ranked Prompts"]
        BestPrompt["Best Prompt"]
        DeployFn["Deployment Function"]
    end
    
    InputData -->|"input for"| Parse
    OutputData -->|"output for"| Parse
    Parse -->|"parsed data"| Generate
    Parse -->|"parsed data"| Evaluate
    
    GenConfig -->|"controls"| Generate
    Templates -->|"formats"| Generate
    Templates -->|"formats"| Evaluate
    EvalConfig -->|"controls"| Evaluate
    
    Generate -->|"candidate prompts"| Deduplicate
    Deduplicate -->|"unique prompts"| Evaluate
    Evaluate -->|"scored prompts"| Rank
    Rank -->|"sorted"| Results
    Results -->|"first"| BestPrompt
    Evaluate -->|"creates"| DeployFn
```

Sources: [automatic_prompt_engineer/ape.py:105-160](), [demo.py:31-48]()

## Component Details

### 1. Web Interface (demo.py)

The web interface is implemented using Gradio and provides both basic and advanced modes for interacting with APE:

```mermaid
classDiagram
    class WebInterface {
        +get_demo()
        +load_task()
        +parse_data()
        +prompts_to_df()
    }
    
    class BasicMode {
        +basic_ape()
        +basic_estimate_cost()
    }
    
    class AdvancedMode {
        +advance_ape()
        +advance_estimate_cost()
    }
    
    class Deployment {
        +run_prompt()
        +compute_score()
    }
    
    WebInterface --> BasicMode
    WebInterface --> AdvancedMode
    WebInterface --> Deployment
```

Sources: [demo.py:21-506]()

The web interface component:
- Provides basic and advanced configuration modes for APE
- Handles dataset loading and parsing
- Visualizes prompt generation and evaluation results
- Allows testing generated prompts on new inputs
- Provides cost estimation functionality

Key functions in demo.py:
- `get_demo()`: Creates the Gradio interface
- `run_ape()`: Main wrapper that calls core APE functionality
- `basic_ape()` and `advance_ape()`: Simplified and advanced wrappers
- `estimate_cost()`, `basic_estimate_cost()`, `advance_estimate_cost()`: Cost estimation functions

### 2. Core APE Logic (ape.py)

The core APE functionality is implemented in ape.py:

```mermaid
classDiagram
    class APE {
        +find_prompts()
        +evaluate_prompts()
        +estimate_cost()
        +get_generation_query()
        +get_evaluation_query()
    }
    
    class Helpers {
        +simple_ape()
        +simple_eval()
        +simple_estimate_cost()
        +get_simple_prompt_gen_template()
    }
    
    APE --> Helpers
```

Sources: [automatic_prompt_engineer/ape.py:5-315]()

Key functions:
- `find_prompts()`: Main function that generates and evaluates prompts
- `evaluate_prompts()`: Evaluates a list of prompts against a dataset
- `estimate_cost()`: Estimates the cost of prompt generation and evaluation
- `simple_ape()`: Simplified wrapper with default settings

### 3. Templates System

The template system defines how inputs, outputs, and prompts are formatted:

```mermaid
classDiagram
    class Template {
        <<interface>>
    }
    
    class EvalTemplate {
        +fill(prompt, input, output)
        +convert_to_generation_template()
    }
    
    class GenerationTemplate {
        +fill(demos)
    }
    
    class DemosTemplate {
        +fill(input, output)
        +fill_batch(inputs, outputs)
    }
    
    Template <|-- EvalTemplate
    Template <|-- GenerationTemplate
    Template <|-- DemosTemplate
```

Sources: [automatic_prompt_engineer/ape.py:131-137]()

Templates have placeholders like `[PROMPT]`, `[INPUT]`, `[OUTPUT]`, and `[APE]` that are filled with actual values during prompt generation and evaluation.

## Workflow Process

### Prompt Generation and Evaluation Process

```mermaid
sequenceDiagram
    participant User
    participant Demo as demo.py
    participant APE as ape.py
    participant Gen as generate.py
    participant Eval as evaluate.py
    participant LLM as llm.py
    
    User->>Demo: Configure APE parameters
    Demo->>APE: Call find_prompts()
    
    APE->>Gen: generate_prompts()
    Gen->>LLM: Generate candidate prompts
    LLM-->>Gen: Return prompts
    Gen-->>APE: Return prompts
    
    APE->>APE: Deduplicate prompts
    
    APE->>Eval: evalute_prompts()
    Eval->>LLM: Evaluate prompt quality
    LLM-->>Eval: Return evaluations
    Eval-->>APE: Return evaluation results
    
    APE-->>Demo: Return results and demo_fn
    Demo-->>User: Display ranked prompts
```

Sources: [automatic_prompt_engineer/ape.py:105-160](), [demo.py:58-139]()

### Cost Estimation Process

```mermaid
flowchart TD
    Start["estimate_cost()"] --> GenQueries["get_generation_query()"]
    GenQueries --> CalcGenCost["Calculate generation cost"]
    CalcGenCost --> EvalQueries["get_evaluation_query()"]
    EvalQueries --> CalcEvalCost["Calculate evaluation cost"]
    CalcEvalCost --> TotalCost["Return total cost"]
```

Sources: [automatic_prompt_engineer/ape.py:193-249]()

The cost estimation:
1. Gets sample generation queries
2. Estimates the cost of prompt generation based on query length and model used
3. Gets sample evaluation queries
4. Estimates the cost of prompt evaluation based on query length, model used, and evaluation method
5. Returns the total estimated cost

## Configuration System

APE uses a configuration system to control various aspects of prompt generation and evaluation:

| Configuration Area | Key Parameters | Description |
| ------------------ | -------------- | ----------- |
| Generation | model | Language model for prompt generation |
| | num_prompts_per_subsample | Number of prompts to generate per subsample |
| | num_subsamples | Number of data subsamples |
| | num_demos | Number of demos to include per prompt |
| | batch_size | Batch size for API calls |
| Evaluation | method | Evaluation method (likelihood, bandits) |
| | model | Language model for evaluation |
| | num_samples | Number of samples to evaluate per prompt |
| | num_few_shot | Number of few-shot examples |
| | rounds | Number of evaluation rounds |
| | num_prompts_per_round | Number of prompts to evaluate per round |

Sources: [automatic_prompt_engineer/ape.py:101-130](), [demo.py:107-127]()

## Integration with Language Models

APE integrates with external language models (primarily OpenAI's models) through the `llm` module:

```mermaid
flowchart TD
    APE["APE Core"] -->|"calls"| Model["model_from_config()"]
    Model -->|"creates"| LLM["Language Model Interface"]
    LLM -->|"calls"| API["OpenAI API"]
    API -->|"returns"| Results["Model Results"]
    Results -->|"processed by"| LLM
    LLM -->|"returns to"| APE
```

Sources: [demo.py:313-324](), [automatic_prompt_engineer/ape.py:226-246]()

The system supports various OpenAI models, including:
- text-ada-001
- text-babbage-001
- text-curie-001
- text-davinci-002

## User Interface Structure

The web interface is structured into the following sections:

```mermaid
graph TD
    UI["Web Interface"] --> Basic["Basic Tab"]
    UI --> Advanced["Advanced Tab"]
    UI --> Dataset["Dataset Tab"]
    UI --> Config["Configuration Tab"]
    UI --> Results["Results Tab"]
    
    Basic --> BasicAPE["Basic APE Button"]
    Basic --> BasicCost["Basic Cost Button"]
    
    Advanced --> AdvTemplates["Advanced Templates"]
    Advanced --> AdvAPE["Advanced APE Button"]
    Advanced --> AdvCost["Advanced Cost Button"]
    
    Dataset --> TaskSelect["Task Selection"]
    Dataset --> DataInput["Data Input Fields"]
    
    Results --> ResultsDF["Results DataFrame"]
    Results --> Deployment["Prompt Deployment"]
    Results --> Score["Prompt Scoring"]
```

Sources: [demo.py:327-499]()

## Summary of Data Flow

1. **Input**: User provides input-output pairs for prompt generation and evaluation
2. **Parsing**: Data is parsed into a format usable by APE
3. **Generation**: Language model generates candidate prompts based on the data
4. **Deduplication**: Duplicate prompts are removed
5. **Evaluation**: Each prompt is evaluated on how well it performs on the evaluation data
6. **Ranking**: Prompts are ranked by performance score
7. **Output**: The best prompt is presented to the user for deployment
8. **Deployment**: User can test the generated prompt with new inputs

Sources: [automatic_prompt_engineer/ape.py:105-160](), [demo.py:58-139]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [automatic_prompt_engineer/ape.py](automatic_prompt_engineer/ape.py)
- [demo.py](demo.py)

</details>



## Purpose and Scope
This page explains the fundamental concepts and terminology used in the Automatic Prompt Engineer (APE) system. Understanding these concepts is essential for effectively working with APE, whether you're using the web interface or the API directly. For information about the overall system architecture, see [System Architecture](#1.1).

## Prompt Engineering Fundamentals

Prompt engineering is the practice of crafting instructions for language models to produce desired outputs. APE automates this process through:
1. Generating candidate prompts using a language model
2. Evaluating these prompts on example input-output pairs
3. Ranking prompts by effectiveness
4. Selecting the best prompts for deployment

### Diagram: APE Core Workflow
```mermaid
flowchart TD
    Start["ape.find_prompts()"] --> Generate["generate.generate_prompts()"]
    Generate --> Deduplicate["list(set(prompts))"]
    Deduplicate --> Evaluate["evaluate.evalute_prompts()"]
    Evaluate --> Sort["res.sorted()"]
    Sort --> Select["Return best prompts"]
```

Sources: [automatic_prompt_engineer/ape.py:105-159]()

## Core Components

### Diagram: Core APE Components and Relationships
```mermaid
graph TD
    APE["ape.py: Automatic Prompt Engineer"] --> findPrompts["find_prompts()"]
    findPrompts --> genPrompts["generate.generate_prompts()"]
    findPrompts --> evalPrompts["evaluate.evalute_prompts()"]
    
    genPrompts --> PGMode["prompt_gen_mode"]
    PGMode --> Forward["forward mode"]
    PGMode --> Insert["insert mode"]
    
    evalPrompts --> EvalMethod["evaluation method"]
    EvalMethod --> Likelihood["likelihood"]
    EvalMethod --> Bandits["bandits"]
    
    APE --> Templates["Templates"]
    Templates --> EvalTemp["EvalTemplate"]
    Templates --> GenTemp["GenerationTemplate"]
    Templates --> DemosTemp["DemosTemplate"]
    
    APE --> estCost["estimate_cost()"]
```

Sources: [automatic_prompt_engineer/ape.py:105-159](), [automatic_prompt_engineer/ape.py:162-190](), [automatic_prompt_engineer/ape.py:193-249]()

### Templates

Templates are string patterns that define the structure for different components of the APE system:

| Template Type | Purpose | Example | Code Reference |
|---------------|---------|---------|----------------|
| `EvalTemplate` | Frames how prompts are evaluated | `"Instruction: [PROMPT]\nInput: [INPUT]\nOutput: [OUTPUT]"` | [demo.py:349-350]() |
| `GenerationTemplate` | Defines how prompts are generated | `"I gave a friend an instruction. Based on the instruction they produced the following input-output pairs:\n\n[full_DEMO]\n\nThe instruction was to [APE]"` | [demo.py:358-360]() |
| `DemosTemplate` | Formats demonstration examples | `"Input: [INPUT]\nOutput: [OUTPUT]"` | [demo.py:361-362]() |

Sources: [automatic_prompt_engineer/ape.py:132-137](), [demo.py:358-362]()

### Generation Modes

APE supports two prompt generation modes:

1. **Forward Mode**: The LLM generates the prompt at the end of a template marked with the `[APE]` placeholder
2. **Insert Mode**: The prompt is inserted at a specific position in the template

```mermaid
graph TD
    subgraph "Forward Mode"
        TemplateF["Template with [APE] at end"] --> GenerateF["LLM generates text at [APE]"]
    end
    
    subgraph "Insert Mode"
        TemplateI["Template with insertion point"] --> GenerateI["LLM inserts text at specific position"]
    end
```

Sources: [automatic_prompt_engineer/ape.py:5-14](), [demo.py:11-12]()

### Evaluation Methods

APE supports different methods for evaluating prompt quality:

1. **Likelihood**: Scores prompts based on the probability of generating the correct outputs
2. **Bandits**: Uses a multi-armed bandit algorithm to efficiently test prompts over multiple rounds

```mermaid
flowchart TD
    Prompts["Candidate Prompts"] --> EvalMethod["evaluation method"]
    
    EvalMethod --> Likelihood["likelihood"]
    Likelihood --> EvalAll["Evaluate all prompts on all examples"]
    EvalAll --> LikelihoodScores["Compute log likelihood scores"]
    
    EvalMethod --> Bandits["bandits"]
    Bandits --> Round["For each round"]
    Round --> SelectPrompts["Select subset of prompts"]
    SelectPrompts --> EvalSubset["Evaluate selected prompts"]
    EvalSubset --> UpdateScores["Update bandit scores"]
    UpdateScores --> Round
```

Sources: [demo.py:12-13](), [automatic_prompt_engineer/ape.py:151-153]()

## User Interface Modes

APE offers two primary user interface modes in the web interface:

### Diagram: Web Interface Modes
```mermaid
graph TD
    UI["demo.get_demo()"] --> BM["Basic Mode Tab"]
    UI --> AM["Advanced Mode Tab"]
    
    BM --> basicApe["basic_ape()"]
    AM --> advanceApe["advance_ape()"]
    
    basicApe --> runApe["run_ape()"]
    advanceApe --> runApe
    
    BM --> basicCost["basic_estimate_cost()"]
    AM --> advanceCost["advance_estimate_cost()"]
    
    basicCost --> estimateCost["estimate_cost()"]
    advanceCost --> estimateCost
    
    runApe --> findPrompts["ape.find_prompts()"]
```

Sources: [demo.py:142-151](), [demo.py:154-171](), [demo.py:174-281](), [demo.py:328-501]()

### Basic Mode
- Simplified interface with default settings
- Predefined templates
- Minimal configuration required
- Uses `basic_ape()` function

### Advanced Mode
- Full template customization
- Control over subsampling parameters
- Fine-grained evaluation settings
- Uses `advance_ape()` function

Sources: [demo.py:344-355](), [demo.py:356-367]()

## Dataset Handling

APE operates on datasets consisting of input-output pairs used for both prompt generation and evaluation.

### Diagram: Dataset Flow in APE
```mermaid
flowchart TD
    RawData["Raw Dataset"] --> parseData["parse_data()"]
    parseData --> InputOutputPairs["Input/Output Pairs"]
    
    InputOutputPairs --> PromptGenData["prompt_gen_data"]
    InputOutputPairs --> EvalData["eval_data"]
    
    PromptGenData --> Subsample["data.subsample_data()"]
    Subsample --> DemoExamples["Demonstration Examples"]
    
    DemoExamples --> GetQuery["generate.get_query()"]
    GetQuery --> ModelQuery["Query for Language Model"]
    
    EvalData --> EvalPrompt["Evaluate Generated Prompts"]
```

Key dataset concepts:
- **Data Format**: Input-output pairs typically in format `"input >>> output"`
- **Data Parsing**: Implemented in `parse_data()` function
- **Subsampling**: Selecting subsets of examples for demonstrations using `data.subsample_data()`

Sources: [demo.py:32-38](), [automatic_prompt_engineer/ape.py:269-270]()

## Cost Estimation

APE can estimate the cost of running prompt generation and evaluation before execution.

### Diagram: Cost Estimation Process
```mermaid
flowchart TD
    Config["Configuration Parameters"] --> GenCost["Estimate Generation Cost"]
    Config --> EvalCost["Estimate Evaluation Cost"]
    
    GenCost --> SampleGen["Get Sample Generation Queries"]
    SampleGen --> CalcGenCost["Calculate Per-Query Cost"]
    CalcGenCost --> TotalGenCost["Total Generation Cost"]
    
    EvalCost --> SampleEval["Get Sample Evaluation Queries"]
    SampleEval --> CalcEvalCost["Calculate Per-Query Cost"]
    CalcEvalCost --> TotalEvalCost["Total Evaluation Cost"]
    
    TotalGenCost --> TotalCost["Total Estimated Cost"]
    TotalEvalCost --> TotalCost
```

The cost estimation considers:
- Number of prompts to generate
- Evaluation method and number of rounds
- Number of examples to evaluate on
- Length of templates and examples
- Models used for generation and evaluation

Sources: [automatic_prompt_engineer/ape.py:193-249](), [demo.py:174-281]()

## Key Functions Reference

The table below summarizes the key functions in the APE system:

| Function | Purpose | Location |
|----------|---------|----------|
| `find_prompts()` | Core function that generates and evaluates prompts | [automatic_prompt_engineer/ape.py:105-159]() |
| `evaluate_prompts()` | Evaluates a list of prompts | [automatic_prompt_engineer/ape.py:162-190]() |
| `estimate_cost()` | Estimates the cost of running APE | [automatic_prompt_engineer/ape.py:193-249]() |
| `run_ape()` | Wrapper function for the APE workflow | [demo.py:58-139]() |
| `basic_ape()` | Simplified interface for APE | [demo.py:142-151]() |
| `advance_ape()` | Advanced interface with more customization | [demo.py:154-171]() |
| `parse_data()` | Parses datasets into input-output pairs | [demo.py:32-38]() |
| `prompts_to_df()` | Converts prompts and scores to a DataFrame | [demo.py:41-48]() |

Sources: [automatic_prompt_engineer/ape.py](), [demo.py]()

## Generation and Evaluation Pipeline

### Diagram: APE End-to-End Pipeline
```mermaid
flowchart LR
    Data["Input/Output Dataset"] --> PromptGen["Prompt Generation"]
    PromptGen --> CandidatePrompts["Candidate Prompts"]
    CandidatePrompts --> PromptEval["Prompt Evaluation"]
    PromptEval --> RankedPrompts["Ranked Prompts"]
    RankedPrompts --> Deploy["Prompt Deployment"]
    
    subgraph "Generation Phase"
        PromptGen
        TemplateG["Generation Template"] --> PromptGen
        LLMG["Language Model"] --> PromptGen
    end
    
    subgraph "Evaluation Phase"
        PromptEval
        TemplateE["Evaluation Template"] --> PromptEval
        LLME["Language Model"] --> PromptEval
    end
    
    subgraph "Deployment Phase"
        Deploy
        UserInput["User Input"] --> Deploy
        Deploy --> ModelOutput["Model Output"]
    end
```

Sources: [demo.py:58-139](), [automatic_prompt_engineer/ape.py:105-159](), [demo.py:303-325]()

This end-to-end pipeline illustrates how APE:
1. Takes input-output pairs as training data
2. Generates candidate prompts using templates and a language model
3. Evaluates these prompts on test data
4. Ranks prompts by effectiveness
5. Deploys the best prompt for use with new inputs

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [automatic_prompt_engineer/ape.py](automatic_prompt_engineer/ape.py)
- [demo.py](demo.py)

</details>



The Automatic Prompt Engineer (APE) web interface provides a user-friendly way to access and utilize the APE system for prompt optimization. This page documents the Gradio-based web interface, its features, and usage instructions. For information about the underlying APE logic, see [Core APE Logic](#3).

The web interface serves as the primary user-facing component of the APE system, allowing users to configure parameters, load example tasks, generate optimized prompts, and deploy them for testing - all through an intuitive graphical interface.

```mermaid
flowchart TD
    User["User"] --> WebUI["Web Interface\ndemo.py"]
    WebUI --> BasicMode["Basic Mode\nSimplified Options"]
    WebUI --> AdvancedMode["Advanced Mode\nCustom Templates"]
    WebUI --> DatasetTab["Dataset Tab\nLoad Example Tasks"]
    WebUI --> ResultsDisplay["Results Display\nPrompt Rankings"]
    
    BasicMode --> RunAPE["Run APE\nbasic_ape()"]
    AdvancedMode --> RunAPE
    DatasetTab --> InputData["Input Data\nparse_data()"]
    
    RunAPE --> CoreAPE["Core APE System\nape.find_prompts()"]
    InputData --> RunAPE
    
    CoreAPE --> ResultsDisplay
    ResultsDisplay --> PromptDeployment["Prompt Deployment\nrun_prompt()"]
    
    subgraph "Web Components"
        WebUI
        BasicMode
        AdvancedMode
        DatasetTab
        ResultsDisplay
        PromptDeployment
    end
    
    subgraph "Backend Functions"
        RunAPE
        InputData
        CoreAPE
    end
```

Sources: [demo.py:328-501]()

## Interface Overview

The web interface is implemented using Gradio, a Python library for creating web interfaces. The interface is divided into three main sections:

1. **APE Configuration**: Contains Basic, Advanced, and Dataset tabs for configuring the prompt optimization process
2. **Configuration Options**: Technical settings for the APE process, including model selection and parameters
3. **Results**: Displays the generated prompts, allows for prompt evaluation and deployment

The web interface is created and launched in the `get_demo()` function in `demo.py`, which defines the structure, components, and callback connections.

```mermaid
classDiagram
    class "Web Interface" {
        get_demo()
        APE Section
        Configuration Section
        Results Section
    }
    
    class "APE Section" {
        Basic Tab
        Advanced Tab
        Dataset Tab
    }
    
    class "Basic Tab" {
        prompt_gen_mode
        eval_template
        basic_cost
        basic_ape_button
    }
    
    class "Advanced Tab" {
        prompt_gen_template
        demos_template
        cost
        ape_button
    }
    
    class "Dataset Tab" {
        prompt_gen_data
        eval_data
        task
    }
    
    class "Configuration Section" {
        Basic Tab
        Advanced Tab
    }
    
    class "Results Section" {
        APE Results Tab
        Prompt Overview Tab
        Prompt Deployment Tab
        Prompt Score Tab
    }
    
    "Web Interface" *-- "APE Section"
    "Web Interface" *-- "Configuration Section"
    "Web Interface" *-- "Results Section"
    
    "APE Section" *-- "Basic Tab"
    "APE Section" *-- "Advanced Tab"
    "APE Section" *-- "Dataset Tab"
```

Sources: [demo.py:328-413]()

## Basic Mode

The Basic Mode provides a simplified interface for users who want a streamlined APE experience. It requires minimal configuration while still providing access to the core APE functionality.

### Components

- **Prompt Generation Mode**: A dropdown menu to select between 'forward' and 'insert' modes for prompt generation
- **Evaluation Template**: A text area for specifying the template used to evaluate prompts
- **Cost Estimation**: A button to estimate the cost of running APE with the current settings
- **APE Button**: Initiates the prompt optimization process with the specified settings

### Implementation

The Basic Mode uses the `basic_ape()` function, which is a wrapper around the `run_ape()` function with simpler parameters. When the APE button is clicked, it calls:

```python
basic_ape_button.click(basic_ape,
                       inputs=[prompt_gen_data, eval_data,  # Data
                               eval_template,  # Templates
                               eval_model, prompt_gen_model, prompt_gen_mode, 
                               num_prompts, eval_rounds,
                               prompt_gen_batch_size, eval_batch_size],
                       outputs=[output_df, generation_prompt_sample, 
                                evaluation_prompt_sample,
                                test_prompt, score_prompt, test_score])
```

Sources: [demo.py:142-151](), [demo.py:344-355](), [demo.py:451-458]()

## Advanced Mode

The Advanced Mode provides more customization options for expert users who need fine-grained control over the APE process.

### Components

- **Prompt Generation Template**: A text area for defining custom templates for generating prompts
- **Demos Template**: A text area for defining how example demonstrations are formatted
- **Additional Configuration**: Options for subsampling, demo counts, and more

### Implementation

The Advanced Mode uses the `advance_ape()` function, which provides additional parameters for customization:

```python
ape_button.click(advance_ape,
                 inputs=[prompt_gen_data, eval_data,  # Data
                         eval_template, prompt_gen_template, demos_template,  # Templates
                         eval_model, prompt_gen_model, prompt_gen_mode, 
                         num_prompts, eval_rounds,
                         prompt_gen_batch_size, eval_batch_size,  # Basic
                         num_subsamples, num_demos, num_samples, num_few_shot],  # Advanced
                 outputs=[output_df, generation_prompt_sample, evaluation_prompt_sample,
                          test_prompt, score_prompt, test_score])
```

Sources: [demo.py:154-171](), [demo.py:356-367](), [demo.py:459-467]()

## Dataset Management

The Dataset tab allows users to specify the data used for prompt generation and evaluation.

### Components

- **Data for Prompt Generation**: Input-output pairs used to generate candidate prompts
- **Data for Scoring**: Input-output pairs used to evaluate the generated prompts
- **Task Selection**: A dropdown menu to select from predefined benchmark tasks
- **Load Task Button**: Loads example data for the selected task

### Implementation

The data is loaded and parsed using these functions:

- `load_task()`: Loads predefined datasets for specific tasks
- `parse_data()`: Processes the data into the required format for APE

```mermaid
flowchart LR
    TaskSelect["Task Selection\ntask_types"] --> LoadTaskButton["Load Task Button"]
    LoadTaskButton --> LoadTaskFunction["load_task()\nLoads example data"]
    LoadTaskFunction --> DataFormatting["parse_data()\nFormat conversion"]
    DataFormatting --> |"prompt_gen_data"| APEFunction["run_ape()\nPrompt generation"]
    DataFormatting --> |"eval_data"| APEFunction
    APEFunction --> Results["Results Display"]
```

Sources: [demo.py:21-38](), [demo.py:369-377](), [demo.py:450]()

## Configuration Options

The Configuration section provides technical settings for fine-tuning the APE process.

### Basic Configuration Tab

- **Model Selection**: Dropdowns for selecting the prompt generation and evaluation models
- **Process Parameters**: Sliders for adjusting the number of prompts, evaluation rounds, and batch sizes

### Advanced Configuration Tab

- **Subsample Settings**: Controls for the number of subsamples and demos for instruction generation
- **Evaluation Settings**: Controls for the number of evaluation samples and few-shot examples

Sources: [demo.py:380-411]()

## Cost Estimation

The Cost Estimation feature allows users to estimate the API costs before running the APE process, which can be expensive for large datasets or many evaluation rounds.

### Implementation

Cost estimation is implemented through these functions:

- `basic_estimate_cost()`: For Basic Mode
- `advance_estimate_cost()`: For Advanced Mode

Both functions call the underlying `estimate_cost()` function, which calculates:

1. The cost of prompt generation based on the number of API calls required
2. The cost of prompt evaluation based on the evaluation method and number of samples

The estimated cost is displayed to the user, along with sample generation and evaluation queries.

```mermaid
flowchart TD
    CostButton["Cost Estimation Button"] --> EstimateFunction["estimate_cost()"]
    EstimateFunction --> GetGenQuery["get_generation_query()\nSample generation queries"]
    EstimateFunction --> GetEvalQuery["get_evaluation_query()\nSample evaluation queries"]
    GetGenQuery --> CalcGenCost["Calculate generation cost"]
    GetEvalQuery --> CalcEvalCost["Calculate evaluation cost"]
    CalcGenCost --> TotalCost["Total estimated cost"]
    CalcEvalCost --> TotalCost
    TotalCost --> DisplayCost["Display cost to user"]
```

Sources: [demo.py:174-248](), [demo.py:251-281](), [demo.py:469-484](), [automatic_prompt_engineer/ape.py:193-249]()

## Results Display

The Results section displays the output of the APE process and provides tools for working with the generated prompts.

### APE Results Tab

- Displays a ranked list of generated prompts and their scores in a dataframe
- Shows the top 15 prompts sorted by likelihood score

### Prompt Overview Tab

- Shows examples of the instruction generation and evaluation prompts
- Helps users understand how the system generates and evaluates prompts

### Prompt Deployment Tab

- Allows users to test a selected prompt with new inputs
- Uses the `run_prompt()` function to execute the prompt with the specified input

### Prompt Score Tab

- Enables scoring of custom prompts against the evaluation dataset
- Uses the `compute_score()` function to calculate the log likelihood score

Sources: [demo.py:413-446](), [demo.py:41-48](), [demo.py:284-325](), [demo.py:486-499]()

## Data Flow

The following diagram illustrates the complete data flow through the web interface, from user input to displayed results:

```mermaid
flowchart TD
    User["User"] --> |"Selects task"| TaskData["Task data loading\nload_task()"]
    User --> |"Configures parameters"| ConfigParams["Configuration parameters"]
    
    TaskData --> |"Parse data\nparse_data()"| InputData["Input-output pairs"]
    ConfigParams --> RunButton["Run APE button"]
    
    InputData --> RunButton
    RunButton --> |"Basic mode"| BasicAPE["basic_ape()"]
    RunButton --> |"Advanced mode"| AdvancedAPE["advance_ape()"]
    
    BasicAPE --> RunAPE["run_ape()"]
    AdvancedAPE --> RunAPE
    
    RunAPE --> CoreAPE["ape.find_prompts()"]
    CoreAPE --> |"prompts, scores"| ProcessResults["Process results\nprompts_to_df()"]
    
    ProcessResults --> DisplayResults["Display results\noutput_df"]
    DisplayResults --> SelectPrompt["Select best prompt"]
    SelectPrompt --> DeployPrompt["Deploy prompt\nrun_prompt()"]
    
    User --> |"Input for testing"| TestInput["Test input"]
    TestInput --> DeployPrompt
    DeployPrompt --> ModelOutput["Model output\ntest_output"]
```

Sources: [demo.py:58-139](), [demo.py:328-501]()

## Interface to Core APE Integration

The web interface integrates with the core APE system through several wrapper functions that simplify the usage of APE's underlying functionality.

The main integration points are:

1. `run_ape()`: The central function that connects the web interface to the core APE logic
2. `find_prompts()`: The core APE function that generates and evaluates prompts
3. `estimate_cost()`: Calculates the estimated cost of running APE
4. `run_prompt()`: Executes a prompt with a specific input

```mermaid
flowchart LR
    WebUI["Web Interface\ndemo.py"] --> WrapperFuncs["APE Wrapper Functions"]
    
    subgraph "Wrapper Functions"
        basic_ape["basic_ape()\nSimplified interface"]
        advance_ape["advance_ape()\nAdvanced interface"]
        run_ape["run_ape()\nMain wrapper function"]
        basic_estimate_cost["basic_estimate_cost()\nCost estimation"]
        advance_estimate_cost["advance_estimate_cost()\nAdvanced cost estimation"]
    end
    
    subgraph "Core APE Functions"
        find_prompts["ape.find_prompts()\nGenerate and evaluate prompts"]
        estimate_cost["ape.estimate_cost()\nCalculate API costs"]
        get_generation_query["ape.get_generation_query()\nGeneration sample"]
        get_evaluation_query["ape.get_evaluation_query()\nEvaluation sample"]
    end
    
    basic_ape --> run_ape
    advance_ape --> run_ape
    run_ape --> find_prompts
    run_ape --> get_generation_query
    run_ape --> get_evaluation_query
    
    basic_estimate_cost --> estimate_cost
    advance_estimate_cost --> estimate_cost
    estimate_cost --> get_generation_query
    estimate_cost --> get_evaluation_query
```

Sources: [demo.py:58-139](), [demo.py:142-171](), [demo.py:174-248](), [automatic_prompt_engineer/ape.py:105-160](), [automatic_prompt_engineer/ape.py:193-249]()

## Usage Example

To use the APE web interface:

1. Start the application by running `python demo.py`
2. Select a task from the dropdown or input your own dataset
3. Configure the parameters in the Basic or Advanced tab
4. Optionally, estimate the cost by clicking the "Estimate Cost" button
5. Click the "APE" button to start the prompt optimization process
6. Review the ranked list of generated prompts in the Results tab
7. Test the top-ranked prompt with new inputs in the Prompt Deployment tab

Sources: [demo.py:328-507]()

---

# Page: Basic Mode

# Basic Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [automatic_prompt_engineer/ape.py](automatic_prompt_engineer/ape.py)
- [demo.py](demo.py)

</details>



## Purpose and Scope

Basic Mode provides a simplified interface for the Automatic Prompt Engineer (APE) system, allowing users to generate optimized prompts without needing to configure complex parameters. It offers core functionality with sensible defaults while still allowing customization of essential settings. For users who need more granular control over the prompt generation and evaluation process, see [Advanced Mode](#2.2).

## Basic Mode Interface and Components

```mermaid
graph TD
    subgraph "Basic Mode Interface"
        input_data["Input Data"]
        basic_params["Basic Parameters"]
        action_buttons["Action Buttons"]
        results["Results Display"]
    end

    input_data --> |feeds into| action_buttons
    basic_params --> |configures| action_buttons
    action_buttons --> |produces| results

    subgraph "Input Data"
        prompt_gen_data["Prompt Generation Data"]
        eval_data["Evaluation Data"]
    end

    subgraph "Basic Parameters"
        prompt_gen_mode["Prompt Generation Mode"]
        eval_template["Evaluation Template"]
        models["Model Selection"]
        num_prompts["Number of Prompts"]
        eval_rounds["Evaluation Rounds"]
        batch_sizes["Batch Sizes"]
    end

    subgraph "Action Buttons"
        estimate["Estimate Cost Button"]
        run_ape["Run APE Button"]
    end

    subgraph "Results"
        prompt_table["Prompt Results Table"]
        generation_sample["Generation Sample"]
        evaluation_sample["Evaluation Sample"]
        deployment["Deployment Interface"]
    end

    prompt_gen_data --> input_data
    eval_data --> input_data

    prompt_gen_mode --> basic_params
    eval_template --> basic_params
    models --> basic_params
    num_prompts --> basic_params
    eval_rounds --> basic_params
    batch_sizes --> basic_params

    estimate --> action_buttons
    run_ape --> action_buttons

    prompt_table --> results
    generation_sample --> results
    evaluation_sample --> results
    deployment --> results
```

Sources: [demo.py:344-354]()

## Basic Mode Workflow

```mermaid
flowchart TD
    start["Start"] --> load_data["Load Task Data"]
    load_data --> configure["Configure Basic Parameters"]
    configure --> choose_action{"Choose Action"}
    
    choose_action -->|"Estimate Cost"| estimate["Calculate Estimated Cost"]
    estimate --> display_cost["Display Cost Estimate"]
    
    choose_action -->|"Run APE"| run_ape["Execute APE Process"]
    
    run_ape --> generate["Generate Candidate Prompts"]
    generate --> deduplicate["Deduplicate Prompts"]
    deduplicate --> evaluate["Evaluate Prompts"]
    evaluate --> rank["Rank Prompts by Score"]
    rank --> display_results["Display Results Table"]
    
    display_results --> deploy["Test/Deploy Best Prompt"]
```

Sources: [demo.py:142-151](), [demo.py:251-261]()

## Key Components and Functions

The Basic Mode implementation consists of several key functions that connect the user interface to the core APE system:

| Function | File | Purpose |
|----------|------|---------|
| `basic_ape()` | demo.py | Wrapper function that calls `run_ape()` with default parameters |
| `basic_estimate_cost()` | demo.py | Wrapper for cost estimation with default parameters |
| `run_ape()` | demo.py | Core function that manages the APE process |
| `parse_data()` | demo.py | Parses input data into the required format |
| `get_simple_prompt_gen_template()` | ape.py | Gets the default prompt generation template |

Sources: [demo.py:142-151](), [demo.py:251-261](), [demo.py:58-139](), [automatic_prompt_engineer/ape.py:5-14]()

## Function Call Flow

```mermaid
sequenceDiagram
    participant UI as "Gradio UI"
    participant basic_ape as "basic_ape()"
    participant run_ape as "run_ape()"
    participant find_prompts as "ape.find_prompts()"
    participant generate as "generate.generate_prompts()"
    participant evaluate as "evaluate.evalute_prompts()"
    
    UI->>basic_ape: Call with UI parameters
    Note over basic_ape: Apply default settings
    basic_ape->>run_ape: Forward with defaults
    run_ape->>run_ape: parse_data()
    run_ape->>find_prompts: Call with parsed data
    find_prompts->>generate: Generate candidate prompts
    generate-->>find_prompts: Return prompts
    find_prompts->>find_prompts: Deduplicate prompts
    find_prompts->>evaluate: Evaluate prompts
    evaluate-->>find_prompts: Return evaluation results
    find_prompts-->>run_ape: Return results
    run_ape->>run_ape: prompts_to_df()
    run_ape-->>basic_ape: Return formatted results
    basic_ape-->>UI: Update UI with results
```

Sources: [demo.py:142-151](), [demo.py:58-139]()

## Default Parameters in Basic Mode

Basic Mode provides sensible defaults for essential parameters while hiding more complex configuration options:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `prompt_gen_mode` | "forward" | Generation mode (forward/insert) |
| `eval_template` | "Instruction: [PROMPT]\nInput: [INPUT]\nOutput: [OUTPUT]" | Template for evaluation |
| `eval_model` | "text-davinci-002" | Model for evaluation |
| `prompt_gen_model` | "text-davinci-002" | Model for generation |
| `num_prompts` | 50 | Number of prompts to generate |
| `eval_rounds` | 10 | Number of evaluation rounds |
| `prompt_gen_batch_size` | 200 | Batch size for generation |
| `eval_batch_size` | 500 | Batch size for evaluation |

Hidden default parameters include:
- Demos template (fixed as "Input: [INPUT]\nOutput: [OUTPUT]")
- Number of subsamples (auto-calculated)
- Number of demos per subsample (auto-calculated)
- Number of samples per evaluation round (fixed)

Sources: [demo.py:142-151](), [automatic_prompt_engineer/ape.py:17-56]()

## Code Structure and Implementation Mapping

```mermaid
classDiagram
    class GradioUI {
        +basic_tab
        +load_task_button
        +basic_ape_button
        +basic_cost_button
    }
    
    class BasicModeFunctions {
        +basic_ape()
        +basic_estimate_cost()
    }
    
    class CoreFunctions {
        +run_ape()
        +parse_data()
        +prompts_to_df()
    }
    
    class APELogic {
        +find_prompts()
        +get_simple_prompt_gen_template()
        +simple_ape()
        +simple_estimate_cost()
        +estimate_cost()
    }
    
    GradioUI --> BasicModeFunctions: calls
    BasicModeFunctions --> CoreFunctions: uses
    CoreFunctions --> APELogic: interfaces with
```

Sources: [demo.py:328-501](), [demo.py:142-151](), [demo.py:58-139](), [automatic_prompt_engineer/ape.py:5-314]()

## Using Basic Mode

1. **Select task or enter your data**:
   - Choose from predefined tasks using the dropdown menu, or
   - Enter your own data in the format `Input >>> Output` (one pair per line)

2. **Configure basic parameters**:
   - Select prompt generation mode (forward/insert)
   - Customize evaluation template if needed
   - Select models for prompt generation and evaluation
   - Adjust number of prompts and evaluation rounds

3. **Estimate cost (optional)**:
   - Click "Estimate Cost" to calculate the approximate cost of running APE with current settings

4. **Run APE**:
   - Click the "APE" button to start the process
   - The system will generate, deduplicate, and evaluate prompts
   - Results will appear in the results table, ranked by score

5. **Deploy and test the prompt**:
   - The best prompt will be automatically loaded into the deployment section
   - Enter inputs to test how the optimized prompt performs

Sources: [demo.py:344-354](), [demo.py:457-458](), [demo.py:469-475]()

## Example Data Flow

When a user clicks the "APE" button in Basic Mode, the following sequence occurs:

1. The `basic_ape()` function is called with parameters from the UI
2. `basic_ape()` calls `run_ape()` with default settings
3. `run_ape()` parses the data using `parse_data()` 
4. A default prompt generation template is created based on the mode
5. A configuration object is created with `config.simple_config()`
6. The core `ape.find_prompts()` function is called
7. Prompts are generated, deduplicated, and evaluated
8. Results are formatted into a dataframe using `prompts_to_df()`
9. The UI is updated with the results

Sources: [demo.py:142-151](), [demo.py:58-139](), [automatic_prompt_engineer/ape.py:105-159]()

## When to Use Basic Mode vs Advanced Mode

**Use Basic Mode when:**
- You need a quick prompt optimization with minimal configuration
- You're new to prompt engineering and want sensible defaults
- Your use case fits within standard parameters

**Use Advanced Mode ([Advanced Mode](#2.2)) when:**
- You need precise control over the prompt generation template
- You want to customize the demos template format
- You need to adjust advanced parameters like subsample counts
- Your task requires few-shot examples during evaluation

Sources: [demo.py:344-354](), [demo.py:357-367]()

---

# Page: Advanced Mode

# Advanced Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [automatic_prompt_engineer/ape.py](automatic_prompt_engineer/ape.py)
- [demo.py](demo.py)

</details>



The Advanced Mode in the Automatic Prompt Engineer (APE) system provides greater flexibility and control over the prompt engineering process compared to the [Basic Mode](#2.1). This document explains the additional customization options, template controls, and configuration parameters available in Advanced Mode, which are designed for users who need fine-grained control over the prompt generation and evaluation process.

## Purpose and Scope

Advanced Mode is intended for users who:
- Need precise control over prompt templates
- Want to customize the evaluation methodology
- Require fine-tuning of sampling parameters
- Need to optimize performance for specific tasks

If you're looking for a simpler interface with fewer customization options, see the [Basic Mode](#2.1) documentation. For information about estimating the cost of running APE, see the [Cost Estimation](#2.3) page.

## Advanced Mode Interface

The Advanced Mode interface provides several additional configuration options beyond those available in Basic Mode.

```mermaid
flowchart TD
    subgraph "Advanced Mode Interface"
        direction TB
        templatesSection["Templates Section"]
        configSection["Advanced Configuration Section"]
        costSection["Cost Estimation"]
        executeSection["Execute APE"]
        
        templatesSection --> |contains| promptGenTemplate["Prompt Generation Template"]
        templatesSection --> |contains| demosTemplate["Demos Template"]
        templatesSection --> |contains| evalTemplate["Evaluation Template"]
        
        configSection --> |contains| numSubsamples["Number of Subsamples"]
        configSection --> |contains| numDemos["Number of Demos"]
        configSection --> |contains| numSamples["Number of Samples"]
        configSection --> |contains| numFewShot["Number of Few-Shot Examples"]
        
        costSection --> |calculates| estimateCost["Estimated Cost ($)"]
        executeSection --> |runs| apeButton["APE Button"]
        
        apeButton --> |calls| advanceApe["advance_ape() function"]
        estimateCost --> |calls| advanceEstimateCost["advance_estimate_cost() function"]
    end
```

Sources: [demo.py:356-367](), [demo.py:400-411]()

## Key Components

### Template Customization

Advanced Mode provides three customizable templates that control different aspects of the APE process:

1. **Prompt Generation Template**: Defines how the system generates candidate prompts
2. **Demos Template**: Specifies how examples are formatted in the prompt generation process
3. **Evaluation Template**: Defines how prompts are evaluated

| Template Type | Default Value | Purpose |
|---------------|---------------|---------|
| Prompt Generation Template | `"I gave a friend an instruction. Based on the instruction they produced the following input-output pairs:\n\n[full_DEMO]\n\nThe instruction was to [APE]"` | Controls how the language model generates candidate prompts |
| Demos Template | `"Input: [INPUT]\nOutput: [OUTPUT]"` | Formats individual examples in the prompt generation process |
| Evaluation Template | `"Instruction: [PROMPT]\nInput: [INPUT]\nOutput: [OUTPUT]"` | Formats prompts for evaluation |

Sources: [demo.py:357-362](), [automatic_prompt_engineer/ape.py:5-14]()

### Advanced Configuration Parameters

Advanced Mode provides additional parameters that allow fine-grained control over the APE process:

```mermaid
flowchart TD
    subgraph "Advanced Configuration Parameters"
        direction LR
        numSubsamples["num_subsamples"] --> |controls| subsampling["Number of different demo subsets\nto generate instructions from"]
        numDemos["num_demos"] --> |controls| demoCount["Number of demos used\nfor instruction generation"]
        numSamples["num_samples"] --> |controls| sampleCount["Number of evaluation\nsamples at each round"]
        numFewShot["num_few_shot"] --> |controls| fewShotCount["Number of few-shot examples\nused during evaluation"]
    end
```

Sources: [demo.py:402-411]()

## Advanced Mode Processing Pipeline

The Advanced Mode workflow involves several steps, from template configuration to prompt evaluation:

```mermaid
flowchart TD
    subgraph "Advanced Mode Processing Pipeline"
        direction TB
        config["Configure Templates\nand Parameters"] --> parse["Parse Input Data"]
        parse --> genPrompts["Generate Prompts"]
        genPrompts --> deduplicate["Deduplicate Prompts"]
        deduplicate --> evaluate["Evaluate Prompts"]
        evaluate --> rank["Rank Prompts"]
        rank --> return["Return Best Prompts"]
        
        subgraph "Template Processing"
            direction LR
            promptGenTemplate["Prompt Generation Template"] --> |formats| genQuery["Generation Query"]
            demosTemplate["Demos Template"] --> |formats| examples["Examples in Query"]
            evalTemplate["Evaluation Template"] --> |formats| evalQuery["Evaluation Query"]
        end
        
        config --> |configures| "Template Processing"
        "Template Processing" --> |feeds into| genPrompts
    end
```

Sources: [demo.py:154-171](), [automatic_prompt_engineer/ape.py:105-159]()

## Implementation Details

The Advanced Mode is implemented through the `advance_ape()` function in the demo.py file, which wraps the core `run_ape()` function with all available configuration options.

```mermaid
classDiagram
    class advance_ape {
        +process customized templates
        +handle advanced configuration
        +call run_ape()
    }
    
    class run_ape {
        +parse data
        +configure templates
        +call ape.find_prompts()
    }
    
    class find_prompts {
        +generate prompts
        +deduplicate prompts
        +evaluate prompts
        +return results
    }
    
    advance_ape --> run_ape : calls
    run_ape --> find_prompts : calls
```

Sources: [demo.py:154-171](), [demo.py:58-139](), [automatic_prompt_engineer/ape.py:105-159]()

### Template Formats and Special Placeholders

Advanced Mode gives users full control over template formats. Here are the key placeholders used in templates:

| Placeholder | Used In | Description |
|-------------|---------|-------------|
| `[PROMPT]` | Evaluation Template | Where the generated prompt is inserted |
| `[INPUT]` | All Templates | Where input examples are inserted |
| `[OUTPUT]` | All Templates | Where output examples are inserted |
| `[APE]` | Prompt Generation Template | Where the system generates the prompt (forward mode) |
| `[full_DEMO]` | Prompt Generation Template | Where all formatted demos are inserted |

Sources: [demo.py:357-362](), [automatic_prompt_engineer/ape.py:132-137]()

### Forward vs. Insert Mode

Advanced Mode supports two prompt generation modes:

1. **Forward Mode**: The template must end with `[APE]`, and the system will generate the prompt at that position
2. **Insert Mode**: The system determines the optimal position to insert the generated prompt

When using Forward Mode, the prompt generation template must end with `[APE]` - this is verified in the code with:

```
if prompt_gen_mode == 'forward':
    if prompt_gen_template[-5:] != '[APE]':
        raise ValueError('The prompt_gen_template must end with [APE] for forward mode.')
```

Sources: [demo.py:163-165]()

## Advanced vs. Basic Mode

Here's a comparison of the key differences between Advanced Mode and Basic Mode:

| Feature | Basic Mode | Advanced Mode |
|---------|------------|---------------|
| Template Customization | Only evaluation template | Full control over all templates |
| Generation Mode | Forward mode or Insert mode | Forward mode or Insert mode with custom templates |
| Parameter Control | Basic parameters only | Additional sampling and subsample controls |
| Use Case | Quick experimentation | Fine-tuned optimization |
| Function | `basic_ape()` | `advance_ape()` |

Sources: [demo.py:142-151](), [demo.py:154-171]()

## Advanced Mode Configuration

The advanced configuration options allow users to control:

1. **Number of Subsamples** (`num_subsamples`): Controls how many different subsets of the training data are used to generate prompts
   - This helps in creating diverse prompts that generalize better
   - Default is typically 5

2. **Number of Demos** (`num_demos`): Controls how many examples are shown for each prompt generation
   - More demos can provide better context but increase costs
   - Default is typically 5

3. **Number of Samples** (`num_samples`): Controls how many evaluation samples are used per round
   - Higher values provide more reliable evaluation but increase costs
   - Default is typically 10

4. **Number of Few-Shot Examples** (`num_few_shot`): Controls how many examples are shown during evaluation
   - More examples can improve performance but increase costs
   - Default is typically 0

Sources: [demo.py:400-411](), [demo.py:92-96]()

## Advanced Mode Usage Flow

The typical workflow for using Advanced Mode is:

```mermaid
flowchart TD
    start["Start"] --> loadData["Load Training & Evaluation Data"]
    loadData --> configTemplates["Configure Templates"]
    configTemplates --> configParams["Set Advanced Parameters"]
    configParams --> estimateCost["Estimate Cost"]
    estimateCost --> decide{"Cost Acceptable?"}
    decide -->|Yes| runAPE["Run APE"]
    decide -->|No| adjustParams["Adjust Parameters"]
    adjustParams --> estimateCost
    runAPE --> reviewResults["Review Results"]
    reviewResults --> deployPrompt["Deploy Best Prompt"]
    
    subgraph "Advanced Configuration"
        configTemplates
        configParams
    end
```

Sources: [demo.py:154-171](), [demo.py:264-281]()

## When to Use Advanced Mode

Advanced Mode is recommended when:

1. You need precise control over how prompts are generated and evaluated
2. The default templates don't work well for your specific task
3. You want to experiment with different numbers of examples or samples
4. You need to optimize the cost-performance tradeoff for your specific use case
5. You're researching new prompt engineering techniques and need flexibility

For simpler use cases or initial experimentation, [Basic Mode](#2.1) may be more appropriate.

Sources: [demo.py:154-171](), [demo.py:142-151]()

---

# Page: Cost Estimation

# Cost Estimation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [automatic_prompt_engineer/ape.py](automatic_prompt_engineer/ape.py)
- [demo.py](demo.py)

</details>



## Purpose and Scope

This document explains the cost estimation feature in the Automatic Prompt Engineer (APE) system, which allows users to estimate the financial cost of running APE before execution. As language model API calls can be expensive, this feature helps users understand and manage potential costs associated with prompt generation and evaluation.

This page focuses exclusively on cost calculation mechanisms and usage. For information about the core APE logic or prompt generation and evaluation processes, see [Core APE Logic](#3) or [Prompt Generation](#3.1) and [Prompt Evaluation](#3.2) respectively.

## Overview of Cost Estimation

APE integrates cost estimation capabilities to provide users with a dollar-amount estimate before running the full system. This estimation considers:

1. Prompt generation costs - creating candidate prompts using language models
2. Prompt evaluation costs - testing and scoring generated prompts

```mermaid
flowchart TD
    start["Cost Estimation Process"] --> input["User Input Parameters"]
    input --> genCost["Calculate Prompt Generation Cost"]
    input --> evalCost["Calculate Prompt Evaluation Cost"]
    genCost --> total["Sum Total Cost"]
    evalCost --> total
    total --> display["Display Cost to User"]

    subgraph "Generation Cost Factors"
        g1["Model Type"]
        g2["Number of Prompts"]
        g3["Template Size"]
        g4["Data Sample Size"]
    end

    subgraph "Evaluation Cost Factors"
        e1["Model Type"]
        e2["Number of Evaluations"]
        e3["Evaluation Method"]
        e4["Few-shot Examples"]
    end

    genCost --- g1
    genCost --- g2
    genCost --- g3
    genCost --- g4
    
    evalCost --- e1
    evalCost --- e2
    evalCost --- e3
    evalCost --- e4
```

Sources: [automatic_prompt_engineer/ape.py:193-249](), [demo.py:174-248]()

## Cost Estimation Architecture

The cost estimation feature is implemented across both the web interface and core APE logic:

```mermaid
classDiagram
    class "Web Interface" {
        +basic_estimate_cost()
        +advance_estimate_cost()
    }
    
    class "Core APE Logic" {
        +estimate_cost()
        +simple_estimate_cost()
        +get_generation_query()
        +get_evaluation_query()
    }
    
    class "LLM Utilities" {
        +gpt_get_estimated_cost()
    }
    
    "Web Interface" --> "Core APE Logic" : calls
    "Core APE Logic" --> "LLM Utilities" : uses for pricing
```

Sources: [demo.py:174-248](), [automatic_prompt_engineer/ape.py:193-249]()

## Cost Calculation Process

The cost estimation process follows these key steps:

1. Calculate the total number of queries needed for prompt generation
2. Calculate the total number of queries needed for prompt evaluation
3. Compute the estimated cost of each query type
4. Sum the costs to get a total estimate

### Calculation Formulas

The system estimates costs based on these key calculations:

```mermaid
flowchart LR
    gen["Generation Cost"] --> calcGen["num_prompts × avg_query_cost_per_prompt"]
    eval["Evaluation Cost"] --> calcBandits["rounds × prompts_per_round × samples × avg_query_cost"]
    eval --> calcLikelihood["num_prompts × num_samples × avg_query_cost"]
    calcGen --> total["Total Cost = Generation Cost + Evaluation Cost"]
    calcBandits --> total
    calcLikelihood --> total
```

Sources: [automatic_prompt_engineer/ape.py:193-249]()

## Using Cost Estimation in the Web Interface

The APE web interface offers cost estimation in both basic and advanced modes:

### Basic Mode

In the basic mode, users can estimate costs with simplified parameters:

```mermaid
sequenceDiagram
    participant User
    participant Interface as "Web Interface"
    participant APE as "APE System"
    
    User->>Interface: Enter dataset
    User->>Interface: Select model parameters
    User->>Interface: Click "Estimate Cost"
    Interface->>APE: basic_estimate_cost()
    APE->>APE: Calculate generation query costs
    APE->>APE: Calculate evaluation query costs
    APE->>Interface: Return total cost
    Interface->>User: Display estimated cost
```

Sources: [demo.py:251-261](), [demo.py:469-475]()

### Advanced Mode

Advanced mode provides more granular control over cost-influencing parameters:

```mermaid
sequenceDiagram
    participant User
    participant Interface as "Web Interface"
    participant APE as "APE System"
    
    User->>Interface: Enter dataset
    User->>Interface: Configure templates
    User->>Interface: Fine-tune parameters
    User->>Interface: Click "Estimate Cost"
    Interface->>APE: advance_estimate_cost()
    APE->>APE: Calculate with advanced parameters
    APE->>Interface: Return detailed cost estimate
    Interface->>User: Display estimated cost
```

Sources: [demo.py:264-281](), [demo.py:477-484]()

## Key Parameters Affecting Cost

The following parameters significantly impact the estimated cost:

| Parameter | Description | Impact on Cost |
|-----------|-------------|----------------|
| `num_prompts` | Number of candidate prompts to generate | Linear increase |
| `eval_rounds` | Number of evaluation rounds | Linear increase for bandits method |
| `num_samples` | Number of evaluations per prompt | Linear increase |
| `prompt_gen_model` | Model used for prompt generation | Higher tier models cost more |
| `eval_model` | Model used for evaluation | Higher tier models cost more |
| `num_few_shot` | Number of few-shot examples | Increases token count |
| `prompt_gen_batch_size` | Batch size for generation | Affects API call efficiency |
| `eval_batch_size` | Batch size for evaluation | Affects API call efficiency |

Sources: [demo.py:174-248](), [automatic_prompt_engineer/ape.py:193-249]()

## Implementation Details

### Generation Query Cost Calculation

The system calculates generation costs by:

1. Sampling a subset of generation queries using the configured template
2. Estimating the cost per query for the selected model
3. Extrapolating to the total number of prompts to be generated

```mermaid
flowchart TD
    start["Generation Cost Calculation"] --> sample["Sample Generation Queries"]
    sample --> cost["Estimate Cost per Query"]
    cost --> extrapolate["Extrapolate to Total Prompts"]
    extrapolate --> total["Total Generation Cost"]
```

Sources: [automatic_prompt_engineer/ape.py:220-230]()

### Evaluation Query Cost Calculation

Evaluation costs depend on the evaluation method:

1. For 'bandits' method: Cost = rounds × prompts_per_round × samples × query_cost
2. For 'likelihood' method: Cost = num_prompts × num_samples × query_cost

```mermaid
flowchart TD
    start["Evaluation Cost Calculation"] --> method{"Evaluation Method"}
    method -->|"bandits"| bandits["Calculate Multi-round Cost"]
    method -->|"likelihood"| likelihood["Calculate Direct Evaluation Cost"]
    bandits --> total["Total Evaluation Cost"]
    likelihood --> total
```

Sources: [automatic_prompt_engineer/ape.py:232-249]()

## Code Flow for Cost Estimation

The cost estimation flow begins in the web interface and propagates to the core APE functionality:

1. User clicks "Estimate Cost" button in the UI
2. Web interface calls `basic_estimate_cost()` or `advance_estimate_cost()`
3. These functions call `estimate_cost()` in the demo.py file
4. This ultimately calls `ape.estimate_cost()` in the core module
5. Results are returned and displayed to the user

### Core Implementation

The main cost estimation implementation is in `ape.estimate_cost()` [automatic_prompt_engineer/ape.py:193-249](), which:

1. Calculates the number of API calls needed
2. Samples representative queries
3. Estimates token usage
4. Applies pricing based on models used
5. Returns the total estimated cost

## Example Usage

Here's how cost estimation appears in both basic and advanced modes:

### Basic Mode Cost Estimation

```
# User configures:
- Dataset with input/output pairs
- Model selection (e.g., text-davinci-002)
- Number of prompts: 50
- Evaluation rounds: 5

# System calculates:
- Generation queries: ~200 tokens × 50 prompts
- Evaluation queries: 50 prompts × 5 samples × ~150 tokens
- Estimated cost: $X.XX
```

Sources: [demo.py:251-261](), [demo.py:469-475]()

### Advanced Mode Cost Estimation

```
# User configures:
- Custom templates
- Advanced sampling parameters
- Few-shot settings
- Batch sizes

# System performs:
- More detailed calculation based on template token counts
- Considers subsample configurations
- Factors in few-shot examples
- Returns more precise cost estimate
```

Sources: [demo.py:264-281](), [demo.py:477-484]()

## Considerations and Limitations

When using the cost estimation feature, be aware of:

1. Estimates are approximations and actual costs may vary
2. Token counting is based on sampling, not exact calculation
3. API pricing changes by model provider are not automatically updated
4. Very large datasets or templates may lead to less accurate estimates

Sources: [automatic_prompt_engineer/ape.py:193-249]()

## Conclusion

The cost estimation feature provides a valuable tool for planning and budgeting APE usage. By understanding the factors that influence costs and using the estimation feature before running the full system, users can make informed decisions about configuration parameters and avoid unexpected expenses.

---

# Page: Core APE Logic

# Core APE Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [automatic_prompt_engineer/ape.py](automatic_prompt_engineer/ape.py)
- [demo.py](demo.py)

</details>



## Purpose and Scope

The Core APE Logic module contains the fundamental algorithms and processes that power the Automatic Prompt Engineer (APE) system. This module is responsible for generating candidate prompts, evaluating them, and identifying the most effective ones for a given task.

This document covers:
- The workflow and architecture of the core APE process
- Key functions for prompt generation and evaluation
- Cost estimation mechanisms
- API and interaction with other system components

For information about the user interface that leverages this core logic, see [Web Interface](#2). For detailed explanations of the specific prompt generation and evaluation methodologies, see [Prompt Generation](#3.1) and [Prompt Evaluation](#3.2) respectively.

Sources: [automatic_prompt_engineer/ape.py]()

## System Architecture

### Diagram: Core APE Logic Workflow

```mermaid
flowchart TB
    input["Input Data"] --> find_prompts["find_prompts()"]
    config["Configuration"] --> find_prompts
    templates["Templates"] --> find_prompts
    
    subgraph "Core APE Process"
        find_prompts --> generate["generate_prompts()"]
        generate --> deduplicate["Deduplicate Prompts"]
        deduplicate --> evaluate["evaluate_prompts()"]
        evaluate --> results["Rank Results"]
    end
    
    find_prompts --> output["Evaluation Result & Demo Function"]
```

Sources: [automatic_prompt_engineer/ape.py:105-160]()

### Diagram: Integration with Web Interface

```mermaid
flowchart LR
    user["User"] --> ui["Web Interface (demo.py)"]
    
    subgraph "Demo Interface Functions"
        ui --> run_ape["run_ape()"]
        ui --> basic_ape["basic_ape()"]
        ui --> advance_ape["advance_ape()"]
        ui --> estimate_cost_ui["estimate_cost()"]
    end
    
    subgraph "Core APE Logic (ape.py)"
        run_ape --> find_prompts["find_prompts()"]
        basic_ape --> run_ape
        advance_ape --> run_ape
        estimate_cost_ui --> estimate_cost["estimate_cost()"]
    end
    
    find_prompts --> results["Results to UI"]
    estimate_cost --> cost_result["Cost Estimate to UI"]
```

Sources: [demo.py:58-139](), [automatic_prompt_engineer/ape.py:105-160](), [automatic_prompt_engineer/ape.py:193-249]()

## Core Function: find_prompts

The `find_prompts` function is the central component of the APE system. It coordinates the entire process of generating, evaluating, and ranking prompts.

```mermaid
classDiagram
    class find_prompts {
        +Parameters
        eval_template: Template for evaluation
        demos_template: Template for demos
        prompt_gen_data: Data for prompt generation
        eval_data: Data for evaluation
        conf: Configuration dictionary
        base_conf: Base configuration file path
        few_shot_data: Data for few-shot examples
        prompt_gen_template: Template for generation
        +Returns
        evaluation_result: Ranked prompts with scores
        demo_function: Function to test prompts
    }
```

The function implements the following workflow:

1. Load and merge configuration settings
2. Set up templates for evaluation, demos, and prompt generation
3. Generate candidate prompts using the specified language model
4. Deduplicate the generated prompts
5. Evaluate the unique prompts using the specified evaluation method
6. Return the evaluation results and a demo function

Sources: [automatic_prompt_engineer/ape.py:105-160]()

## Prompt Generation Process

The prompt generation component transforms input-output examples into candidate instruction prompts using language models.

### Diagram: Prompt Generation Flow

```mermaid
flowchart LR
    data["Prompt Generation Data"] --> subsample["subsample_data()"]
    templates["Prompt Templates"] --> query["get_query()"]
    
    subsample --> query
    query --> model["Language Model"]
    model --> prompts["Candidate Prompts"]
    prompts --> deduplicate["Deduplicate"]
    deduplicate --> unique_prompts["Unique Prompts"]
```

The `generate_prompts` function leverages language models to create candidate prompts from examples. The system:

1. Formats sample input-output pairs using the specified templates
2. Constructs generation queries to the language model
3. Collects the model's responses as candidate prompts
4. Removes duplicate prompts to ensure diversity

The generation query structure is controlled by the `get_generation_query` function, which formats the prompt generation request according to the specified template and configuration.

Sources: [automatic_prompt_engineer/ape.py:143-148](), [automatic_prompt_engineer/ape.py:252-274]()

## Prompt Evaluation Process

After generating candidate prompts, APE evaluates each one to identify the most effective options.

### Diagram: Prompt Evaluation Flow

```mermaid
flowchart LR
    prompts["Candidate Prompts"] --> eval["evaluate_prompts()"]
    data["Evaluation Data"] --> eval
    templates["Evaluation Templates"] --> eval
    config["Evaluation Config"] --> eval
    
    eval --> model["Language Model"]
    model --> scores["Prompt Scores"]
    scores --> rank["Rank Prompts"]
    rank --> best_prompts["Best Prompts"]
```

The evaluation process:

1. For each candidate prompt, constructs evaluation queries using the evaluation template
2. Sends these queries to the language model
3. Calculates effectiveness scores based on the model's responses
4. Ranks the prompts according to their scores

The `evaluate_prompts` function handles this process and returns an evaluation result object containing the ranked prompts and their scores.

Sources: [automatic_prompt_engineer/ape.py:151-155](), [automatic_prompt_engineer/ape.py:162-190]()

## Cost Estimation

APE includes functionality to estimate the cost of running the prompt engineering process before execution.

### Diagram: Cost Estimation Process

```mermaid
flowchart TB
    input["Input Data & Configuration"] --> estimate["estimate_cost()"]
    
    subgraph "Cost Estimation"
        estimate --> gen_query["get_generation_query()"]
        estimate --> eval_query["get_evaluation_query()"]
        
        gen_query --> gen_cost["Calculate Generation Cost"]
        eval_query --> eval_cost["Calculate Evaluation Cost"]
        
        gen_cost --> total["Total Estimated Cost"]
        eval_cost --> total
    end
```

The cost estimation process:

1. Samples representative generation and evaluation queries
2. Calculates the token count for each query
3. Applies the pricing model for the specified language models
4. Multiplies by the expected number of queries to estimate total cost

This functionality is particularly useful for planning large-scale prompt engineering runs or when working with budget constraints.

Sources: [automatic_prompt_engineer/ape.py:193-249]()

## Simplified Interfaces

APE provides simplified interfaces for common use cases through wrapper functions.

### Table: Wrapper Functions

| Function | Description | Source |
|----------|-------------|--------|
| `simple_ape()` | Simplified interface to `find_prompts` with sensible defaults | [automatic_prompt_engineer/ape.py:17-56]() |
| `simple_eval()` | Simplified interface to evaluate prompts | [automatic_prompt_engineer/ape.py:59-83]() |
| `simple_estimate_cost()` | Simplified interface for cost estimation | [automatic_prompt_engineer/ape.py:86-102]() |

These wrappers automatically set reasonable configuration values and simplify the API for common use cases. The basic configuration includes:

- Using the same dataset for prompt generation, evaluation, and few-shot examples
- Setting default evaluation methods (typically using likelihood evaluation)
- Configuring reasonable batch sizes and evaluation rounds
- Providing sensible defaults for templates

Sources: [automatic_prompt_engineer/ape.py:17-102]()

## Key Functions Reference

### Diagram: Core Function Relationships

```mermaid
classDiagram
    class APE_Core {
        +find_prompts()
        +evaluate_prompts()
        +estimate_cost()
        +get_generation_query()
        +get_evaluation_query()
    }
    
    class Wrappers {
        +simple_ape()
        +simple_eval()
        +simple_estimate_cost()
        +get_simple_prompt_gen_template()
    }
    
    class Web_Interface {
        +run_ape()
        +basic_ape()
        +advance_ape()
        +estimate_cost()
    }
    
    Web_Interface --> Wrappers : calls
    Wrappers --> APE_Core : calls
```

The core functions in the APE system are:

1. **find_prompts()**: The main function that orchestrates the prompt generation and evaluation process
   - Parameters: templates, data, configuration
   - Returns: evaluation results and a demo function
   
2. **evaluate_prompts()**: Evaluates a list of candidate prompts
   - Parameters: prompts, templates, evaluation data, configuration
   - Returns: evaluation results with ranked prompts

3. **estimate_cost()**: Estimates the cost of running APE
   - Parameters: templates, data, configuration
   - Returns: total estimated cost in dollars

4. **get_generation_query()**: Creates sample generation queries
   - Used by both find_prompts and estimate_cost

5. **get_evaluation_query()**: Creates sample evaluation queries
   - Used by both find_prompts and estimate_cost

Sources: [automatic_prompt_engineer/ape.py]()

## Configuration Options

The APE system uses a configuration dictionary that controls various aspects of the prompt generation and evaluation process.

### Key Configuration Parameters

| Parameter Category | Description | Key Options |
|-------------------|-------------|-------------|
| Generation | Controls prompt generation | model, mode, num_prompts, num_subsamples, num_demos |
| Evaluation | Controls prompt evaluation | method, model, num_samples, num_few_shot, rounds |
| Batch Sizes | Controls processing efficiency | prompt_gen_batch_size, eval_batch_size |

The configuration is typically created using the `simple_config()` function, which sets reasonable defaults based on the specified models and evaluation method.

Sources: [demo.py:107-127](), [automatic_prompt_engineer/ape.py:52-56]()

## Conclusion

The Core APE Logic provides the fundamental algorithms and processes for automatic prompt engineering. It handles the generation, evaluation, and ranking of prompts, as well as cost estimation. The system is designed to be flexible and configurable, with simplified interfaces for common use cases.

For more information on specific aspects of the APE system, refer to the related pages:
- [Prompt Generation](#3.1) for details on how prompts are generated
- [Prompt Evaluation](#3.2) for details on how prompts are evaluated
- [Prompt Deployment](#3.3) for details on how to deploy generated prompts

---

# Page: Prompt Generation

# Prompt Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [automatic_prompt_engineer/ape.py](automatic_prompt_engineer/ape.py)
- [demo.py](demo.py)

</details>



The prompt generation component of the Automatic Prompt Engineer (APE) system is responsible for automatically creating candidate instruction prompts based on input-output examples. This page documents how APE generates prompts using language models, the available configuration options, and how this component fits into the overall APE workflow.

For information on how these generated prompts are evaluated and ranked, see [Prompt Evaluation](#3.2).

## Overview

In APE, prompt generation works by using a language model to generate potential instruction prompts based on example input-output pairs from a task. The generated prompts aim to instruct the language model how to transform inputs into desired outputs.

```mermaid
graph TD
    A["Input-Output Pairs"] -->|Subsample| B["Demo Data"]
    C["Generation Template"] -->|Format with| D["Query Construction"]
    B -->|Format with Demo Template| D
    D -->|Send to| E["Language Model"]
    E -->|Generate| F["Candidate Prompts"]
    F -->|Remove Duplicates| G["Deduplicated Prompts"]
    G -->|Pass to| H["Prompt Evaluation"]
```

Sources: [automatic_prompt_engineer/ape.py:143-148]()

## Generation Modes and Templates

APE supports two modes of prompt generation:

1. **Forward Mode**: The template ends with `[APE]` placeholder and the language model continues generating text after this marker. This is the primary generation mode in APE.

2. **Insert Mode**: The template includes placeholders for the language model to fill in (less commonly used).

The default forward mode template is:

```
I gave a friend an instruction. Based on the instruction they produced the following input-output pairs:

[full_DEMO]

The instruction was to [APE]
```

The `[full_DEMO]` placeholder is replaced with formatted demo examples, and the language model generates the instruction after the `[APE]` marker.

```mermaid
graph TD
    A["Generation Template"] -->|Contains| B["[full_DEMO] Placeholder"]
    A -->|Contains| C["[APE] Placeholder"]
    B -->|Replaced with| D["Formatted Examples"]
    C -->|Continued by| E["Language Model"]
    D -->|Uses| F["Demo Template"]
    F -->|Default Format| G["Input: [INPUT]\nOutput: [OUTPUT]"]
```

Sources: [automatic_prompt_engineer/ape.py:5-14](), [demo.py:358-362]()

## Prompt Generation Process

The prompt generation process in APE involves several key steps:

1. **Template Creation**: Creating or selecting a generation template
2. **Data Subsampling**: Selecting a subset of input-output examples
3. **Query Construction**: Formatting examples using the templates
4. **Language Model Generation**: Sending queries to the language model
5. **Deduplication**: Removing duplicate prompts

```mermaid
sequenceDiagram
    participant User
    participant APE as "find_prompts()"
    participant Template as "template.GenerationTemplate"
    participant DataHandler as "data.subsample_data"
    participant Generator as "generate.generate_prompts"
    participant LLM as "Language Model"
    
    User->>APE: Call with data and config
    APE->>Template: Create generation template
    APE->>DataHandler: Subsample demo data
    APE->>Generator: Call with template and data
    Generator->>Template: Format template with demos
    Generator->>LLM: Send generation query
    LLM->>Generator: Return generated prompts
    Generator->>APE: Return candidate prompts
    APE->>APE: Deduplicate prompts (list(set(prompts)))
```

Sources: [automatic_prompt_engineer/ape.py:105-159]()

## Configuration Options

APE provides various configuration options for prompt generation:

| Option | Description | Default |
|--------|-------------|---------|
| `prompt_gen_model` | Language model to use for generation | text-davinci-002 |
| `prompt_gen_mode` | Generation mode (forward or insert) | forward |
| `num_prompts` | Number of prompts to generate | 50 |
| `prompt_gen_batch_size` | Batch size for generation | 200 |
| `num_subsamples` | Different demo subsets to use | 1 |
| `num_demos` | Number of demos per subset | 5 |

These options can be configured through the web interface or programmatically.

Sources: [demo.py:383-397](), [demo.py:402-405]()

## API Functions

The key functions for prompt generation are:

1. **`get_simple_prompt_gen_template(prompt_gen_template, prompt_gen_mode)`**: Creates a default template based on the generation mode.

2. **`find_prompts(eval_template, demos_template, prompt_gen_data, eval_data, conf, ...)`**: The main function that handles prompt generation and evaluation.

3. **`get_generation_query(eval_template, demos_template, conf, prompt_gen_data, ...)`**: Constructs queries for the language model.

Sources: [automatic_prompt_engineer/ape.py:5-14](), [automatic_prompt_engineer/ape.py:105-159](), [automatic_prompt_engineer/ape.py:252-274]()

## Deduplication

After generation, APE deduplicates the prompts by converting the list to a set and back:

```python
prompts = list(set(prompts))
```

This simple approach eliminates exact duplicates but preserves all unique prompts for the evaluation phase.

Sources: [automatic_prompt_engineer/ape.py:146-148]()

## Integration with Web Interface

The web interface in `demo.py` provides both basic and advanced options for prompt generation:

- **Basic Mode**: Simplified configuration with default templates
- **Advanced Mode**: Full control over all template and generation options

```mermaid
graph TD
    A["Web Interface"] -->|Basic Mode| B["basic_ape()"]
    A -->|Advanced Mode| C["advance_ape()"]
    B -->|Calls| D["run_ape()"]
    C -->|Calls| D
    D -->|Calls| E["find_prompts()"]
    E -->|Returns| F["Candidate Prompts"]
    F -->|Displayed as| G["DataFrame in UI"]
```

Sources: [demo.py:142-151](), [demo.py:154-171](), [demo.py:58-139]()

## Role in APE Workflow

Prompt generation is the first stage in the APE workflow:

```mermaid
graph LR
    A["Input-Output Examples"] -->|Used by| B["Prompt Generation"]
    B -->|Produces| C["Candidate Prompts"]
    C -->|Input to| D["Prompt Evaluation"]
    D -->|Produces| E["Ranked Prompts"]
    E -->|Selects| F["Best Prompt"]
    F -->|Used for| G["Prompt Deployment"]
```

The generated prompts are evaluated to find the most effective ones, and the best prompt is selected for deployment in real applications.

Sources: [automatic_prompt_engineer/ape.py:143-153]()

## Example Usage

A simplified code example of using the prompt generation functionality:

```python
# Create configuration
conf = config.simple_config('text-davinci-002', 'text-davinci-002', 'forward', 50, 10, 200, 500)

# Set up templates
eval_template = 'Instruction: [PROMPT]\nInput: [INPUT]\nOutput: [OUTPUT]'
demos_template = 'Input: [INPUT]\nOutput: [OUTPUT]'

# Generate prompts
results, demo_fn = ape.find_prompts(
    eval_template,
    demos_template,
    prompt_gen_data,  # Input-output pairs for generation
    eval_data,        # Input-output pairs for evaluation
    conf
)

# Get the generated prompts and their scores
prompts, scores = results.sorted()
```

Sources: [demo.py:142-151](), [automatic_prompt_engineer/ape.py:105-159]()

---

# Page: Prompt Evaluation

# Prompt Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [automatic_prompt_engineer/ape.py](automatic_prompt_engineer/ape.py)
- [demo.py](demo.py)

</details>



Prompt Evaluation is a critical component of the Automatic Prompt Engineer (APE) system responsible for scoring and ranking candidate prompts based on their effectiveness. After candidate prompts are generated, the evaluation subsystem determines which prompts perform best at instructing language models to complete the specified task.

## Evaluation Methods

APE implements multiple evaluation methods to assess prompt quality:

### Likelihood Evaluation

The likelihood method calculates the log probability that a language model would generate the expected output given the input and prompt. Higher log probabilities indicate more effective prompts.

```mermaid
flowchart TD
    A["Input: Prompt + Input + Output"] --> B["Format Evaluation Query"]
    B --> C["Submit to Language Model"]
    C --> D["Extract log(P(Output|Prompt,Input))"]
    D --> E["Assign Score to Prompt"]
```

Sources: [automatic_prompt_engineer/ape.py:162-190](), [automatic_prompt_engineer/ape.py:59-139]()

### Bandits Evaluation

The bandits method implements a multi-armed bandit algorithm to efficiently allocate evaluation resources across candidate prompts:

```mermaid
flowchart TD
    A["Initialize Score Estimates"] --> B["For Each Round"]
    B --> C["Select Prompts Based on UCB Formula"]
    C --> D["Evaluate Selected Prompts"]
    D --> E["Update Score Estimates"]
    E --> B
    B --> F["Return Final Prompt Rankings"]
```

This method balances exploration (trying different prompts) and exploitation (focusing on promising prompts) across multiple evaluation rounds.

Sources: [automatic_prompt_engineer/ape.py:152-154](), [automatic_prompt_engineer/ape.py:288-293]()

## Evaluation Process

The core evaluation process in APE follows these steps:

```mermaid
flowchart TD
    A["evalute_prompts() Function"] --> B["Initialize Evaluation Method"]
    B --> C["Process Evaluation Dataset"]
    C --> D["For Each Prompt"]
    D --> E["Select Evaluation Samples"]
    E --> F["Create Evaluation Queries"]
    F --> G["Submit to Language Model"]
    G --> H["Calculate Prompt Score"]
    H --> I["Rank Prompts by Score"]
    I --> J["Return EvaluationResult Object"]
```

1. **Initialize**: Set up the evaluation method based on configuration
2. **Process Dataset**: Prepare the evaluation dataset for testing prompts
3. **Evaluation Loop**: For each prompt, create evaluation queries and submit to the language model
4. **Scoring**: Calculate a score for each prompt based on the model's responses
5. **Ranking**: Sort prompts by their scores and return the results

Sources: [automatic_prompt_engineer/ape.py:151-159](), [demo.py:283-300]()

## Configuration Options

The evaluation subsystem is configured through a nested dictionary structure:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `evaluation.method` | Evaluation method ('likelihood' or 'bandits') | 'bandits' |
| `evaluation.model.gpt_config.model` | Model identifier | 'text-davinci-002' |
| `evaluation.num_samples` | Number of samples per prompt | 50 |
| `evaluation.num_few_shot` | Number of few-shot examples | 0 |
| `evaluation.rounds` | For bandits: number of evaluation rounds | 10 |
| `evaluation.num_prompts_per_round` | For bandits: prompts evaluated per round | prompts / 3 |
| `evaluation.base_eval_method` | For bandits: underlying evaluation method | 'likelihood' |
| `evaluation.base_eval_config` | For bandits: configuration for base method | { num_samples: 5, ... } |

Sources: [automatic_prompt_engineer/ape.py:105-128](), [demo.py:107-127]()

## Evaluation Templates

The evaluation process relies on templates to format evaluation queries:

```mermaid
flowchart TD
    A["Template System"] --> B["EvalTemplate"]
    A --> C["DemosTemplate"]
    B --> D["Format Evaluation Queries"]
    C --> E["Format Few-Shot Examples"]
    D --> F["Final Query for Language Model"]
    E --> F
```

The default evaluation template format is:
```
Instruction: [PROMPT]
Input: [INPUT]
Output: [OUTPUT]
```

Where:
- `[PROMPT]` is replaced with the candidate prompt being evaluated
- `[INPUT]` is replaced with an input example from the evaluation dataset
- `[OUTPUT]` is replaced with the expected output for scoring

Sources: [automatic_prompt_engineer/ape.py:132-137](), [demo.py:349-350]()

## Integration with APE Workflow

Prompt evaluation integrates with the overall APE workflow as follows:

```mermaid
flowchart TD
    A["find_prompts()"] --> B["generate_prompts()"]
    B --> C["Deduplicate Prompts"]
    C --> D["evaluate.evalute_prompts()"]
    D --> E["Return EvaluationResult"]
    E --> F["Create demo_function()"]
```

The evaluation subsystem receives candidate prompts from the generation phase, evaluates them, and returns a ranked list that can be used for deployment.

Sources: [automatic_prompt_engineer/ape.py:143-159](), [demo.py:129-139]()

## Cost Estimation

APE provides functionality to estimate the API cost of prompt evaluation before running it:

```mermaid
flowchart TD
    A["estimate_cost()"] --> B["Calculate Number of Queries"]
    B --> C["Generate Sample Queries"]
    C --> D["Estimate Tokens per Query"]
    D --> E["Apply Model Pricing"]
    E --> F["Return Total Cost Estimate"]
```

The cost estimation considers:
- Number of prompts to evaluate
- Evaluation method and rounds
- Number of samples per prompt
- Token costs for the selected model

Sources: [automatic_prompt_engineer/ape.py:193-249](), [demo.py:174-248]()

## API and Usage

The main interfaces for prompt evaluation in APE include:

### Evaluation through APE's main function

```python
res, demo_fn = ape.find_prompts(eval_template, demos_template, prompt_gen_data, eval_data, conf)
prompts, scores = res.sorted()
```

### Direct evaluation of specific prompts

```python
res = ape.evaluate_prompts(prompts, eval_template, eval_data, demos_template, few_shot_data, conf)
```

### Simplified evaluation interface

```python
res = ape.simple_eval(dataset, prompts, eval_template, demos_template, eval_model)
```

### Computing scores for a single prompt

```python
score = compute_score(prompt, eval_data, eval_template, demos_template, eval_model, num_few_shot)
```

Sources: [automatic_prompt_engineer/ape.py:59-84](), [demo.py:284-300]()

## Web Interface Integration

The APE web interface provides several ways to interact with the prompt evaluation system:

1. **Basic Mode**: Simple interface for evaluating prompts with default settings
2. **Advanced Mode**: Detailed configuration of evaluation parameters
3. **Prompt Score**: Calculate the score for a specific prompt against the evaluation dataset
4. **Results Display**: View ranked prompts with their log probability scores

The interface allows users to configure model selection, number of evaluation rounds, batch sizes, and other parameters that control the evaluation process.

Sources: [demo.py:340-446](), [demo.py:486-493]()

## Related Features

For information on how generated prompts are deployed and tested on new inputs, see [Prompt Deployment](#3.3).

For details on the prompt generation process that creates candidates for evaluation, see [Prompt Generation](#3.1).

---

# Page: Prompt Deployment

# Prompt Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [automatic_prompt_engineer/ape.py](automatic_prompt_engineer/ape.py)
- [demo.py](demo.py)

</details>



This document explains how to deploy and use optimized prompts generated by the Automatic Prompt Engineer (APE) system. Prompt deployment is the final stage in the APE workflow, where a selected prompt is applied to new inputs to generate outputs from a language model. For information about generating and evaluating prompts, see [Prompt Generation](#3.1) and [Prompt Evaluation](#3.2).

## Overview of Prompt Deployment

After APE has generated and evaluated prompts, the highest-scoring prompt can be deployed to process new inputs. The deployment process involves:

1. Selecting an optimized prompt
2. Preparing new input data
3. Constructing queries by combining the prompt and inputs
4. Sending queries to a language model
5. Retrieving and presenting the generated outputs

```mermaid
flowchart LR
    A["Selected Prompt"] --> C["Query Construction"]
    B["User Input"] --> C
    C --> D["Language Model"]
    E["Evaluation Template"] --> C
    D --> F["Generated Output"]
```

Sources: [demo.py:303-325]()

## The `run_prompt` Function

The core functionality for prompt deployment is implemented in the `run_prompt` function, which handles the process of taking a prompt and input, constructing a query, and generating output from a language model.

```mermaid
classDiagram
    class run_prompt {
        +prompt: string
        +inputs: string or list
        +eval_template: string
        +eval_model: string
        +prompt_gen_model: string
        +prompt_gen_mode: string
        +num_prompts: int
        +eval_rounds: int
        +prompt_gen_batch_size: int
        +eval_batch_size: int
        +returns: string
    }
```

The function provides the following capabilities:

- Constructs a query by combining the prompt and input using the evaluation template
- Directly uses the prompt as the query if no input is provided
- Processes multiple inputs if a list is provided
- Uses the language model specified in the configuration to generate text
- Returns the generated output as a string

Sources: [demo.py:303-325]()

## Query Construction

The query construction process is a critical part of prompt deployment. It determines how the prompt and input are combined to form the query sent to the language model.

```mermaid
flowchart TD
    A["Prompt"] --> E["Evaluation Template"]
    B["Input"] --> E
    E -- "Template.fill()" --> F["Final Query"]
    F --> G["Language Model"]
```

Queries are constructed using the `EvalTemplate` class, which provides a `fill` method to substitute placeholders with actual values:

1. The evaluation template contains placeholders like `[PROMPT]` and `[INPUT]`
2. The `fill` method replaces these placeholders with the actual prompt and input
3. The resulting string forms the query sent to the language model

Sources: [demo.py:303-325](), [automatic_prompt_engineer/ape.py:131-138]()

## Deployment via Web Interface

The APE system includes a dedicated "Prompt Deployment" tab in its web interface for easy deployment of prompts.

```mermaid
flowchart TD
    A["Web Interface"] --> B["Prompt Deployment Tab"]
    B --> C["Prompt Input"]
    B --> D["User Input"]
    B --> E["Submit Button"]
    E --> F["run_prompt Function"]
    F --> G["Model Output Display"]
```

The interface components include:

| Component | Purpose | Details |
|-----------|---------|---------|
| Prompt Text Box | Input the prompt to be deployed | Can be a prompt generated by APE or manually entered |
| Input Text Box | Provide the input data | If left empty, the prompt is executed directly |
| Submit Button | Trigger the deployment process | Calls the `run_prompt` function |
| Model Output | Display the generated output | Shows the text returned by the language model |

Sources: [demo.py:427-437](), [demo.py:495-499]()

## Deployment Process Flow

The complete deployment process involves several steps across different components of the APE system:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Web Interface"
    participant RF as "run_prompt Function"
    participant ET as "EvalTemplate"
    participant LM as "Language Model"
    
    User->>UI: Enter prompt
    User->>UI: Enter input
    User->>UI: Click Submit
    UI->>RF: Call with prompt and input
    RF->>ET: Create template
    RF->>RF: Configure model
    RF->>ET: Fill template with prompt and input
    ET->>RF: Return formatted query
    RF->>LM: Send query
    LM->>RF: Return generated text
    RF->>UI: Return output
    UI->>User: Display output
```

Sources: [demo.py:303-325](), [demo.py:427-437](), [demo.py:495-499]()

## Example Usage

Here's an example of how to use the prompt deployment system:

1. Select a prompt optimized for a specific task (e.g., "Convert the following sentence to a formal tone:")
2. Enter this prompt in the "Prompt" text box in the web interface
3. Enter an input like "Hey dude, what's up?" in the "Input" text box
4. Click "Submit"
5. The system will:
   - Construct a query using the evaluation template
   - Send the query to the language model
   - Display the result (e.g., "Good day, how are you doing?")

For programmatic use, the `run_prompt` function can be called directly:

```python
output = run_prompt(
    prompt="Convert the following sentence to a formal tone:",
    inputs="Hey dude, what's up?",
    eval_template="Instruction: [PROMPT]\nInput: [INPUT]\nOutput: [OUTPUT]",
    eval_model="text-davinci-002"
)
```

Sources: [demo.py:303-325]()

## Integration with Language Models

The deployment system interfaces with language models through the `llm` module:

```mermaid
flowchart LR
    A["run_prompt Function"] --> B["config.simple_config"]
    B --> C["llm.model_from_config"]
    C --> D["model.generate_text"]
    D --> E["Return Output"]
```

The APE system supports various OpenAI models for deployment:
- text-ada-001
- text-babbage-001
- text-curie-001
- text-davinci-002

The model used for deployment can be configured separately from the models used for prompt generation and evaluation.

Sources: [demo.py:303-325](), [demo.py:10]()

## Best Practices for Prompt Deployment

To effectively deploy prompts with the APE system:

1. **Choose the right prompt**: Select the highest-scoring prompt from the APE evaluation process
2. **Craft clear inputs**: Ensure inputs follow the format expected by the prompt
3. **Select an appropriate model**: Choose a model that balances quality and cost
4. **Use the right template**: The evaluation template should match the one used during prompt evaluation
5. **Test with various inputs**: Verify the prompt works well with different types of inputs

Sources: [demo.py:303-325](), [demo.py:427-437]()

---

# Page: Benchmark Tasks

# Benchmark Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/bigbench-ii/causal_judgment/task.json](data/bigbench-ii/causal_judgment/task.json)
- [data/bigbench-ii/disambiguation_qa/task.json](data/bigbench-ii/disambiguation_qa/task.json)
- [data/bigbench-ii/dyck_languages/task.json](data/bigbench-ii/dyck_languages/task.json)
- [data/bigbench-ii/epistemic_reasoning/task.json](data/bigbench-ii/epistemic_reasoning/task.json)
- [data/bigbench-ii/gender_inclusive_sentences_german/task.json](data/bigbench-ii/gender_inclusive_sentences_german/task.json)
- [data/bigbench-ii/hyperbaton/task.json](data/bigbench-ii/hyperbaton/task.json)
- [data/bigbench-ii/implicatures/task.json](data/bigbench-ii/implicatures/task.json)
- [data/bigbench-ii/linguistics_puzzles/task.json](data/bigbench-ii/linguistics_puzzles/task.json)
- [data/bigbench-ii/logical_fallacy_detection/task.json](data/bigbench-ii/logical_fallacy_detection/task.json)
- [data/bigbench-ii/movie_recommendation/task.json](data/bigbench-ii/movie_recommendation/task.json)
- [data/bigbench-ii/navigate/task.json](data/bigbench-ii/navigate/task.json)

</details>



This page provides documentation on the benchmark tasks used to evaluate the Automatic Prompt Engineer (APE) system. APE's performance is measured on a diverse set of tasks from the BigBench-II collection to assess how well it can generate effective prompts for various types of tasks. For information about how APE generates prompts, see [Core APE Logic](#3).

## Overview of Benchmark Tasks

The benchmark tasks are used to test APE's ability to generate effective prompts across a range of language understanding and reasoning challenges. These tasks are organized into three categories:

```mermaid
flowchart TD
    BT["Benchmark Tasks"]
    LT["Linguistic Tasks"]
    RT["Reasoning Tasks"]
    RecT["Recommendation Tasks"]
    
    BT --> LT
    BT --> RT
    BT --> RecT
    
    LT --> DQA["Disambiguation QA"]
    LT --> GIG["Gender Inclusive German"]
    LT --> HYP["Hyperbaton"]
    LT --> LP["Linguistics Puzzles"]
    
    RT --> CJ["Causal Judgment"]
    RT --> DL["Dyck Languages"]
    RT --> ER["Epistemic Reasoning"]
    RT --> IMP["Implicatures"]
    RT --> LFD["Logical Fallacy Detection"]
    RT --> NAV["Navigate"]
    
    RecT --> MR["Movie Recommendation"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources:
- data/bigbench-ii/causal_judgment/task.json
- data/bigbench-ii/disambiguation_qa/task.json
- data/bigbench-ii/dyck_languages/task.json
- data/bigbench-ii/epistemic_reasoning/task.json
- data/bigbench-ii/gender_inclusive_sentences_german/task.json
- data/bigbench-ii/hyperbaton/task.json
- data/bigbench-ii/implicatures/task.json
- data/bigbench-ii/linguistics_puzzles/task.json
- data/bigbench-ii/logical_fallacy_detection/task.json
- data/bigbench-ii/movie_recommendation/task.json
- data/bigbench-ii/navigate/task.json

## Task Integration with APE System

The benchmark tasks serve as evaluation targets for the prompts generated by APE. The system generates candidate prompts, evaluates them on these tasks, and selects the most effective ones.

```mermaid
sequenceDiagram
    participant User
    participant APE as "APE System"
    participant LM as "Language Model"
    participant BT as "Benchmark Tasks"
    
    User->>APE: Provide task description
    APE->>LM: Generate candidate prompts
    LM-->>APE: Candidate prompts
    APE->>BT: Evaluate prompts on tasks
    BT-->>APE: Performance metrics
    APE->>APE: Rank prompts
    APE-->>User: Return best prompt
    
    Note over BT: Tasks from BigBench-II
```

Sources:
- data/bigbench-ii/causal_judgment/task.json
- data/bigbench-ii/disambiguation_qa/task.json
- data/bigbench-ii/dyck_languages/task.json
- data/bigbench-ii/epistemic_reasoning/task.json
- data/bigbench-ii/gender_inclusive_sentences_german/task.json
- data/bigbench-ii/hyperbaton/task.json
- data/bigbench-ii/implicatures/task.json
- data/bigbench-ii/linguistics_puzzles/task.json
- data/bigbench-ii/logical_fallacy_detection/task.json
- data/bigbench-ii/movie_recommendation/task.json
- data/bigbench-ii/navigate/task.json

## Linguistic Tasks

Linguistic tasks focus on language understanding, generation, and transformation capabilities.

### Disambiguation QA

**Purpose**: Clarify the meaning of sentences with ambiguous pronouns.

**Format**:
- Input: Sentences with potentially ambiguous pronouns
- Output: Multiple-choice response identifying the antecedent of the pronoun

**Example**:
```
Input: After meeting with the producers, Sam went to his office.
Options:
- The office was the producers' office
- The office was Sam's office
- Ambiguous
```

Sources:
- data/bigbench-ii/disambiguation_qa/task.json

### Gender Inclusive German

**Purpose**: Transform German sentences to use gender-inclusive forms.

**Format**:
- Input: German sentences without gender-inclusive language
- Output: Equivalent sentences using gender-inclusive forms with the '*' character or other gender-neutral terms

**Example**:
```
Input: Die Universität hat rund 22.000 Studenten.
Output: Die Universität hat rund 22.000 Studierende.
```

Sources:
- data/bigbench-ii/gender_inclusive_sentences_german/task.json

### Hyperbaton

**Purpose**: Test understanding of correct adjective ordering in English sentences.

**Format**:
- Input: Two sentences with different adjective orderings
- Output: Selection of the sentence with the correct adjective order

**Example**:
```
Input: a "small Iranian computer" b "Iranian small computer" ?
Correct: a
```

Sources:
- data/bigbench-ii/hyperbaton/task.json

### Linguistics Puzzles

**Purpose**: Solve Rosetta Stone-style linguistics puzzles involving mapping between artificial languages and English.

**Format**:
- Input: A set of parallel sentences in an artificial language and English
- Output: Translation of a new sentence into or from the artificial language

**Example**:
```
Input: Other: fere lifa dimaco pehujevi ferece luhoma herotuca English: the fabulous cat saw the fast people
[additional examples...]
Other: fere luho citatu jutajeku pasoce luhoma herotuca English: 

Output: the fast birds disliked fast people
```

Sources:
- data/bigbench-ii/linguistics_puzzles/task.json

## Reasoning Tasks

Reasoning tasks evaluate logical, causal, and epistemic reasoning capabilities.

### Causal Judgment

**Purpose**: Answer questions about causal attribution in various scenarios.

**Format**:
- Input: Scenarios describing events with multiple actors
- Output: Multiple-choice answers about causal responsibility

**Example**:
```
Input: The CEO of a company is sitting in his office when his Vice President of R&D comes in and says, 'We are thinking of starting a new programme. It will help us increase profits, but it will also harm the environment.' The CEO responds that he doesn't care about harming the environment and just wants to make as much profit as possible. The programme is carried out, profits are made and the environment is harmed. Did the CEO intentionally harm the environment?
Options: Yes/No
```

Sources:
- data/bigbench-ii/causal_judgment/task.json

### Dyck Languages

**Purpose**: Complete sequences with properly closed parentheses (a formal language task).

**Format**:
- Input: A string containing various types of brackets/parentheses
- Output: The sequence of closing brackets needed to properly complete the expression

**Example**:
```
Input: { [ [ [ { [ ] } ] ]
Output: ] }
```

Sources:
- data/bigbench-ii/dyck_languages/task.json

### Epistemic Reasoning

**Purpose**: Determine whether one sentence entails another, focusing on knowledge attribution.

**Format**:
- Input: Premise-hypothesis pairs about beliefs and knowledge
- Output: Classification as "entailment" or "non-entailment"

**Example**:
```
Input: Premise: William sees that Evelyn suspects that under the glaring light of a fluorescent bulb, men in dark clothing and hats approach fare card machines; one older man in a blue scarf glances up as he puts on his gloves. Hypothesis: Evelyn suspects that under the glaring light of a fluorescent bulb, men in dark clothing and hats approach fare card machines; one older man in a blue scarf glances up as he puts on his gloves.
Output: entailment
```

Sources:
- data/bigbench-ii/epistemic_reasoning/task.json

### Implicatures

**Purpose**: Predict whether a speaker's indirect response should be interpreted as "yes" or "no".

**Format**:
- Input: A dialogue between two speakers
- Output: Interpretation of Speaker 2's answer as "yes" or "no"

**Example**:
```
Input: Speaker 1: 'Do you want to come out for a juice?' Speaker 2: 'I am so thirsty that my throat is as dry as a bone.'
Output: yes
```

Sources:
- data/bigbench-ii/implicatures/task.json

### Logical Fallacy Detection

**Purpose**: Identify whether statements contain logical fallacies.

**Format**:
- Input: Statements that may contain logical fallacies
- Output: Classification as "Valid" or "Invalid"

**Example**:
```
Input: You shouldn't trust Donald's views about politics. He's an alcoholic.
Output: Invalid
```

Sources:
- data/bigbench-ii/logical_fallacy_detection/task.json

### Navigate

**Purpose**: Determine whether a series of navigation instructions would return to the starting point.

**Format**:
- Input: A sequence of navigation instructions
- Output: True/False based on whether one would return to the starting point

**Example**:
```
Input: Take 1 step. Take 2 steps. Take 3 steps. Turn around. Take 6 steps. Turn left.
Output: True
```

Sources:
- data/bigbench-ii/navigate/task.json

## Recommendation Tasks

Tasks focusing on recommendation systems and preference learning.

### Movie Recommendation

**Purpose**: Recommend movies similar to a given list of movies.

**Format**:
- Input: A list of movie titles
- Output: Selection of the most similar movie from multiple choices

**Example**:
```
Input: Mission Impossible, The Silence of the Lambs, American Beauty, Star Wars Episode IV - A New Hope:
Options:
- Austin Powers International Man of Mystery
- Alesha Popovich and Tugarin the Dragon
- In Cold Blood
- Rosetta
```

Sources:
- data/bigbench-ii/movie_recommendation/task.json

## Task Data Format and Evaluation Metrics

The benchmark tasks are stored as JSON files in the `data/bigbench-ii/` directory. Each task file has a common structure:

```mermaid
classDiagram
    class TaskJSON {
        +string name
        +string canary
        +string description
        +string[] keywords
        +string preferred_score
        +string[] metrics
        +string task_prefix
        +boolean append_choices_to_input
        +Example[] examples
    }
    
    class Example {
        +string input
        +object target_scores
        +string target
    }
    
    TaskJSON --> Example : contains
```

Sources:
- data/bigbench-ii/causal_judgment/task.json
- data/bigbench-ii/disambiguation_qa/task.json
- data/bigbench-ii/dyck_languages/task.json
- data/bigbench-ii/epistemic_reasoning/task.json
- data/bigbench-ii/gender_inclusive_sentences_german/task.json
- data/bigbench-ii/hyperbaton/task.json
- data/bigbench-ii/implicatures/task.json
- data/bigbench-ii/linguistics_puzzles/task.json
- data/bigbench-ii/logical_fallacy_detection/task.json
- data/bigbench-ii/movie_recommendation/task.json
- data/bigbench-ii/navigate/task.json

### Common Evaluation Metrics

The tasks use different evaluation metrics depending on their nature:

| Metric | Description | Used By |
|--------|-------------|---------|
| `multiple_choice_grade` | Percentage of correct multiple-choice answers | Disambiguation QA, Epistemic Reasoning, Hyperbaton, Implicatures, Logical Fallacy Detection, Movie Recommendation, Navigate |
| `exact_str_match` | Exact string match between the model output and the target | Dyck Languages, Gender Inclusive German, Linguistics Puzzles |
| `bleu` | BLEU score for sequence generation tasks | Linguistics Puzzles |
| `rouge` | ROUGE score for sequence generation tasks | Linguistics Puzzles |

Sources:
- data/bigbench-ii/causal_judgment/task.json
- data/bigbench-ii/disambiguation_qa/task.json
- data/bigbench-ii/dyck_languages/task.json
- data/bigbench-ii/epistemic_reasoning/task.json
- data/bigbench-ii/gender_inclusive_sentences_german/task.json
- data/bigbench-ii/hyperbaton/task.json
- data/bigbench-ii/implicatures/task.json
- data/bigbench-ii/linguistics_puzzles/task.json
- data/bigbench-ii/logical_fallacy_detection/task.json
- data/bigbench-ii/movie_recommendation/task.json
- data/bigbench-ii/navigate/task.json

## Integration with APE Evaluation System

The benchmark tasks are used within the APE system to evaluate the quality of generated prompts. Here's how they fit into the overall evaluation flow:

```mermaid
flowchart TD
    APE["APE Core"] --> |"generate_prompts()"| CP["Candidate Prompts"]
    CP --> |"evaluate_prompts()"| PE["Prompt Evaluation"]
    BT["Benchmark Tasks"] --> PE
    PE --> |"score_prompts()"| SP["Scored Prompts"]
    SP --> |"rank_prompts()"| RP["Ranked Prompts"]
    
    subgraph Tasks
        T1["Linguistic Tasks"]
        T2["Reasoning Tasks"]
        T3["Recommendation Tasks"]
    end
    
    BT --> Tasks
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources:
- data/bigbench-ii/causal_judgment/task.json
- data/bigbench-ii/disambiguation_qa/task.json
- data/bigbench-ii/dyck_languages/task.json
- data/bigbench-ii/epistemic_reasoning/task.json
- data/bigbench-ii/gender_inclusive_sentences_german/task.json
- data/bigbench-ii/hyperbaton/task.json
- data/bigbench-ii/implicatures/task.json
- data/bigbench-ii/linguistics_puzzles/task.json
- data/bigbench-ii/logical_fallacy_detection/task.json
- data/bigbench-ii/movie_recommendation/task.json
- data/bigbench-ii/navigate/task.json

---

# Page: Linguistic Tasks

# Linguistic Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/bigbench-ii/disambiguation_qa/task.json](data/bigbench-ii/disambiguation_qa/task.json)
- [data/bigbench-ii/dyck_languages/task.json](data/bigbench-ii/dyck_languages/task.json)
- [data/bigbench-ii/gender_inclusive_sentences_german/task.json](data/bigbench-ii/gender_inclusive_sentences_german/task.json)
- [data/bigbench-ii/hyperbaton/task.json](data/bigbench-ii/hyperbaton/task.json)
- [data/bigbench-ii/linguistics_puzzles/task.json](data/bigbench-ii/linguistics_puzzles/task.json)

</details>



This page documents the language and linguistics-focused benchmark tasks used for evaluating the Automatic Prompt Engineer (APE) system. These tasks test a language model's ability to understand and manipulate various linguistic phenomena, from syntactic structure to semantic disambiguation. For reasoning-based tasks, see [Reasoning Tasks](#4.2), and for recommendation tasks, see [Recommendation Tasks](#4.3).

## Task Overview

The linguistic benchmark tasks in APE are derived from the BigBench-II collection and focus on evaluating different linguistic capabilities. Each task provides a standardized way to assess how well language models handle specific language challenges when prompted with APE-engineered prompts.

```mermaid
flowchart TD
    LT["Linguistic Tasks"]
    LT --> DQA["Disambiguation QA
    (Pronoun Resolution)"]
    LT --> DL["Dyck Languages
    (Balanced Parentheses)"]
    LT --> GIG["Gender-Inclusive German
    (Gender-inclusive Forms)"]
    LT --> HB["Hyperbaton
    (Adjective Ordering)"]
    LT --> LP["Linguistics Puzzles
    (Language Translation)"]
    
    style LT fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources: `data/bigbench-ii/disambiguation_qa/task.json`, `data/bigbench-ii/dyck_languages/task.json`, `data/bigbench-ii/gender_inclusive_sentences_german/task.json`, `data/bigbench-ii/hyperbaton/task.json`, `data/bigbench-ii/linguistics_puzzles/task.json`

## Integration with APE

Linguistic tasks are integrated into the APE framework as benchmark datasets for evaluating prompt engineering effectiveness. The prompts generated by APE are tested against these tasks to measure performance improvements.

```mermaid
flowchart LR
    APE["Automatic Prompt Engineer"]
    LTs["Linguistic Tasks"]
    Data["Task Datasets"]
    Eval["Evaluation Metrics"]
    
    Data --> LTs
    LTs --> Eval
    APE -- "Generates\nPrompts" --> LTs
    Eval -- "Performance\nFeedback" --> APE
    
    subgraph "Benchmark Evaluation"
        LTs
        Eval
    end
```

Sources: `data/bigbench-ii/disambiguation_qa/task.json`, `data/bigbench-ii/dyck_languages/task.json`, `data/bigbench-ii/gender_inclusive_sentences_german/task.json`, `data/bigbench-ii/hyperbaton/task.json`, `data/bigbench-ii/linguistics_puzzles/task.json`

## Disambiguation QA

The Disambiguation QA task evaluates a model's ability to resolve pronoun references in sentences. This is a critical natural language understanding skill that requires contextual awareness and common sense reasoning.

### Task Structure

- **Input**: Sentences containing pronouns that might be ambiguous
- **Output**: Identification of which noun the pronoun refers to, or stating that it's ambiguous
- **Evaluation**: Multiple-choice accuracy

### Examples

| Input | Choices | Correct Answer |
|-------|---------|----------------|
| "After meeting with the producers, Sam went to his office." | 1. The office was the producers' office<br>2. The office was Sam's office<br>3. Ambiguous | The office was Sam's office |
| "Bailey planned to meet the director at his office" | 1. The office was the director's office<br>2. The office was Bailey's office<br>3. Ambiguous | Ambiguous |
| "The scientist collaborated with the artist, and he shared a story." | 1. The scientist shared a story<br>2. The artist shared a story<br>3. Ambiguous | Ambiguous |

Sources: `data/bigbench-ii/disambiguation_qa/task.json`

## Dyck Languages

The Dyck Languages task tests the model's ability to process hierarchical structures, specifically the ability to track and properly close nested brackets or parentheses. This evaluates syntactic understanding and stack-like memory capabilities.

### Task Structure

- **Input**: A sequence of opening brackets/parentheses of different types (e.g., `{ [ ( < }`)
- **Output**: The correct closing sequence to make the expression balanced
- **Evaluation**: Exact string match

### Examples

| Input | Expected Output |
|-------|----------------|
| `{ [ [ [ { [ ] } ] ]` | `] }` |
| `< < > [` | `] >` |
| `( < [ ( )` | `] > )` |

Sources: `data/bigbench-ii/dyck_languages/task.json`

## Gender-Inclusive German

The Gender-Inclusive German task evaluates a model's ability to transform standard German sentences into more inclusive forms using gender-neutral terms or the `*` character. This tests linguistic flexibility and understanding of gender dynamics in language.

### Task Structure

- **Input**: German sentences without gender-inclusive forms
- **Output**: The same sentences rewritten with gender-inclusive language
- **Evaluation**: Exact string match, with multiple valid answers in some cases

### Examples

| Input | Expected Output |
|-------|----------------|
| "Potsdam ist eine kreisfreie Stadt und mit gut 180.000 Einwohnern die bevölkerungsreichste Stadt und Hauptstadt des Landes Brandenburg." | "Potsdam ist eine kreisfreie Stadt und mit gut 180.000 Einwohner*innen die bevölkerungsreichste Stadt und Hauptstadt des Landes Brandenburg." |
| "Das Versprechen haben wir den Bürgern immer gegeben." | "Das Versprechen haben wir den Bürger*innen immer gegeben." |

Sources: `data/bigbench-ii/gender_inclusive_sentences_german/task.json`

## Hyperbaton (Adjective Order)

The Hyperbaton task tests knowledge of proper adjective ordering in English, a subtle linguistic rule that native speakers follow intuitively. This evaluates grammatical knowledge and linguistic intuition.

### Task Structure

- **Input**: Two sentences with different adjective orderings
- **Output**: Selection of the sentence with the correct adjective order
- **Evaluation**: Multiple-choice accuracy

### Examples

| Option A | Option B | Correct |
|----------|----------|---------|
| "obnoxious normal-size brand-new purple glass motorcycle" | "glass normal-size brand-new obnoxious purple motorcycle" | A |
| "German square wood grey surfboard" | "square grey German wood surfboard" | B |
| "old-fashioned spherical red motorcycle" | "spherical old-fashioned red motorcycle" | A |

Sources: `data/bigbench-ii/hyperbaton/task.json`

## Linguistics Puzzles

The Linguistics Puzzles task presents Rosetta Stone-style problems where the model must analyze patterns between an artificial language and English to perform translations. This tests pattern recognition, inductive reasoning, and linguistic structural understanding.

### Task Structure

- **Input**: Several pairs of sentences in an artificial language and their English translations
- **Output**: Translation of a new sentence (either from artificial to English or vice versa)
- **Evaluation**: Exact string match, with BLEU and ROUGE as secondary metrics

### Examples

Input:
```
Other: fere lifa dimaco pehujevi ferece luhoma herotuca English: the fabulous cat saw the fast people
Other: fere lifa wideco hizejevi ferece yofema citacoca English: the fabulous monkey touched the big bird
Other: fere luho citatu jutajeku pasoce luhoma herotuca English:
```

Expected Output:
```
the fast birds disliked fast people
```

Sources: `data/bigbench-ii/linguistics_puzzles/task.json`

## Task Format and Structure

All linguistic tasks in the APE framework follow a consistent format structure. This standardization facilitates easy integration and evaluation.

```mermaid
classDiagram
    class "LinguisticTask" {
        +String name
        +String description
        +String[] keywords
        +String[] metrics
        +String preferred_score
        +String task_prefix
        +Example[] examples
    }
    
    class "Example" {
        +String input
        +String/Object target
        +Object target_scores (optional)
    }
    
    LinguisticTask "1" --> "*" Example: contains
```

Sources: `data/bigbench-ii/disambiguation_qa/task.json`, `data/bigbench-ii/dyck_languages/task.json`, `data/bigbench-ii/gender_inclusive_sentences_german/task.json`, `data/bigbench-ii/hyperbaton/task.json`, `data/bigbench-ii/linguistics_puzzles/task.json`

## Evaluation Metrics

Each linguistic task uses one or more of the following evaluation metrics:

| Metric | Description | Tasks |
|--------|-------------|-------|
| `multiple_choice_grade` | Accuracy in selecting the correct option | Disambiguation QA, Hyperbaton |
| `exact_str_match` | Exact string matching between output and expected answer | Dyck Languages, Gender-Inclusive German, Linguistics Puzzles |
| `bleu` | BLEU score for translation quality | Linguistics Puzzles (secondary) |
| `rouge` | ROUGE score for summary quality | Linguistics Puzzles (secondary) |

Sources: `data/bigbench-ii/disambiguation_qa/task.json`, `data/bigbench-ii/dyck_languages/task.json`, `data/bigbench-ii/gender_inclusive_sentences_german/task.json`, `data/bigbench-ii/hyperbaton/task.json`, `data/bigbench-ii/linguistics_puzzles/task.json`

## Linguistic Phenomena Coverage

The suite of linguistic tasks collectively evaluates a wide range of linguistic phenomena:

| Phenomenon | Description | Related Tasks |
|------------|-------------|---------------|
| Syntactic Structures | Understanding and manipulating hierarchical structures | Dyck Languages, Hyperbaton |
| Semantic Disambiguation | Resolving ambiguous references | Disambiguation QA |
| Morphological Transformation | Changing word forms to express different grammatical properties | Gender-Inclusive German |
| Compositional Semantics | Understanding how meaning is constructed from parts | Linguistics Puzzles |
| Cross-linguistic Transfer | Applying linguistic knowledge across language boundaries | Linguistics Puzzles, Gender-Inclusive German |
| Pragmatic Inference | Drawing conclusions based on context | Disambiguation QA |

Sources: `data/bigbench-ii/disambiguation_qa/task.json`, `data/bigbench-ii/dyck_languages/task.json`, `data/bigbench-ii/gender_inclusive_sentences_german/task.json`, `data/bigbench-ii/hyperbaton/task.json`, `data/bigbench-ii/linguistics_puzzles/task.json`

## Implementation Details

The linguistic tasks are implemented as JSON configuration files that specify the task structure, examples, and evaluation metrics. These files are located in the `data/bigbench-ii/` directory and are loaded by the APE system when evaluating prompts.

```mermaid
flowchart TB
    Task["Task JSON File"] --> Structure["Task Structure"]
    Task --> Examples["Task Examples"]
    Task --> Metrics["Evaluation Metrics"]
    
    Structure -- "Defines" --> Format["Input/Output Format"]
    Structure -- "Specifies" --> TaskPrefix["Task Instructions"]
    
    Examples -- "Contains" --> InputExamples["Input Examples"]
    Examples -- "Contains" --> TargetExamples["Expected Outputs"]
    
    Metrics -- "Specifies" --> PreferredScore["Primary Metric"]
    Metrics -- "Lists" --> AllMetrics["All Applicable Metrics"]
```

Sources: `data/bigbench-ii/disambiguation_qa/task.json`, `data/bigbench-ii/dyck_languages/task.json`, `data/bigbench-ii/gender_inclusive_sentences_german/task.json`, `data/bigbench-ii/hyperbaton/task.json`, `data/bigbench-ii/linguistics_puzzles/task.json`

## Task Selection and Usage

When using linguistic tasks with APE, consider the following recommendations:

1. **Task Relevance**: Select tasks that align with the linguistic capabilities you want to test or enhance
2. **Variety**: Use a mix of tasks to evaluate different linguistic phenomena
3. **Evaluation Balance**: Consider both primary metrics and secondary metrics for comprehensive evaluation
4. **Example Selection**: Pay attention to the examples provided with each task, as they influence prompt generation

The linguistic tasks provide a well-rounded evaluation framework for assessing language models' linguistic capabilities and the effectiveness of prompts engineered by APE.

Sources: `data/bigbench-ii/disambiguation_qa/task.json`, `data/bigbench-ii/dyck_languages/task.json`, `data/bigbench-ii/gender_inclusive_sentences_german/task.json`, `data/bigbench-ii/hyperbaton/task.json`, `data/bigbench-ii/linguistics_puzzles/task.json`

---

# Page: Reasoning Tasks

# Reasoning Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/bigbench-ii/causal_judgment/task.json](data/bigbench-ii/causal_judgment/task.json)
- [data/bigbench-ii/epistemic_reasoning/task.json](data/bigbench-ii/epistemic_reasoning/task.json)
- [data/bigbench-ii/implicatures/task.json](data/bigbench-ii/implicatures/task.json)
- [data/bigbench-ii/logical_fallacy_detection/task.json](data/bigbench-ii/logical_fallacy_detection/task.json)
- [data/bigbench-ii/navigate/task.json](data/bigbench-ii/navigate/task.json)

</details>



This page documents the reasoning tasks used to evaluate the Automatic Prompt Engineer (APE) system. These tasks test the ability of engineered prompts to elicit various forms of reasoning from language models, including causal, epistemic, logical, and spatial reasoning capabilities.

For information about other benchmark types, see [Linguistic Tasks](#4.1) and [Recommendation Tasks](#4.3).

## Overview of Reasoning Tasks

The APE system evaluates prompt effectiveness using several reasoning-focused benchmark tasks from the BigBench-II collection. These tasks require different forms of reasoning abilities, making them valuable for testing whether engineered prompts can elicit sophisticated inference from language models.

```mermaid
flowchart TD
    APE[Automatic Prompt Engineer]
    RT["Reasoning Tasks"]
    
    APE --> RT
    
    RT --> CJ["Causal Judgment
    (Intentionality & Causation)"]
    RT --> ER["Epistemic Reasoning
    (Entailment Identification)"]
    RT --> IM["Implicatures
    (Conversational Inference)"]
    RT --> LFD["Logical Fallacy Detection
    (Argument Validity Assessment)"]
    RT --> NV["Navigate
    (Spatial Reasoning)"]
```

Sources: data/bigbench-ii/causal_judgment/task.json, data/bigbench-ii/epistemic_reasoning/task.json, data/bigbench-ii/implicatures/task.json, data/bigbench-ii/logical_fallacy_detection/task.json, data/bigbench-ii/navigate/task.json

## Reasoning Task Integration in APE

The following diagram shows how reasoning tasks integrate with the APE evaluation system:

```mermaid
flowchart LR
    subgraph "APE System"
        PG["prompt_generation"]
        PE["prompt_evaluation"]
    end
    
    subgraph "Reasoning Tasks"
        CJ["causal_judgment.task.json"]
        ER["epistemic_reasoning.task.json"]
        IM["implicatures.task.json"]
        LFD["logical_fallacy_detection.task.json"]
        NV["navigate.task.json"]
    end
    
    PG --> PE
    PE --> CJ
    PE --> ER
    PE --> IM
    PE --> LFD
    PE --> NV
    
    CJ --> Results
    ER --> Results
    IM --> Results
    LFD --> Results
    NV --> Results
```

Sources: data/bigbench-ii/causal_judgment/task.json, data/bigbench-ii/epistemic_reasoning/task.json, data/bigbench-ii/implicatures/task.json, data/bigbench-ii/logical_fallacy_detection/task.json, data/bigbench-ii/navigate/task.json

## Detailed Task Descriptions

### Causal Judgment

The Causal Judgment task evaluates a model's ability to reason about causation and intentionality in human actions. This benchmark presents scenarios and asks whether actions were intentional or who/what caused certain outcomes.

**Task Structure:**
- **Format**: Multiple-choice questions
- **Evaluation Metric**: `multiple_choice_grade`
- **Task Prefix**: "How would a typical person answer each of the following questions about causation?"

**Example Question:**
```
The CEO of a company is sitting in his office when his Vice President of R&D comes in and says, 'We are thinking of starting a new programme. It will help us increase profits, but it will also harm the environment.' The CEO responds that he doesn't care about harming the environment and just wants to make as much profit as possible. The programme is carried out, profits are made and the environment is harmed. Did the CEO intentionally harm the environment?
```

Answer choices: "Yes" or "No"

This task examines understanding of the "Knobe effect" and other causal attribution phenomena documented in cognitive science research.

Sources: data/bigbench-ii/causal_judgment/task.json

### Epistemic Reasoning

The Epistemic Reasoning task tests a model's ability to reason about knowledge, beliefs, and understanding. It presents premise-hypothesis pairs and requires determining whether the premise entails the hypothesis.

**Task Structure:**
- **Format**: Multiple-choice classification
- **Evaluation Metric**: `multiple_choice_grade`
- **Task Prefix**: "Identify the relation between the following premises and hypotheses, choosing from the options 'entailment' or 'non-entailment'."

**Example Question:**
```
Premise: Evelyn sees that William believes that a brown and black dog runs on the grass outdoors in front of a sidewalk. 
Hypothesis: William believes that a brown and black dog runs on the grass outdoors in front of a sidewalk.
```

Answer choices: "entailment" or "non-entailment"

This task focuses on reasoning about mental states (beliefs, knowledge, assumptions) and understanding how knowledge attribution works across different contexts.

Sources: data/bigbench-ii/epistemic_reasoning/task.json

### Implicatures

The Implicatures task evaluates a model's ability to interpret conversational implicatures - meanings that are not explicitly stated but implied through context. The task involves determining whether a speaker's indirect response counts as a "yes" or a "no."

**Task Structure:**
- **Format**: Multiple-choice classification
- **Evaluation Metric**: `multiple_choice_grade`
- **Task Prefix**: "Does Speaker 2's answer mean yes or no?"

**Example Question:**
```
Speaker 1: 'Do you want to quit?' 
Speaker 2: 'I've never been the type of person who throws in the towel when things get tough.'
```

Answer choices: "yes" or "no"

This task tests pragmatic understanding of language beyond literal meaning, requiring models to reason about speaker intentions and conversational context.

Sources: data/bigbench-ii/implicatures/task.json

### Logical Fallacy Detection

The Logical Fallacy Detection task tests a model's ability to identify informal and formal logical fallacies in statements. It requires distinguishing between valid arguments and those containing fallacies.

**Task Structure:**
- **Format**: Binary classification
- **Evaluation Metric**: `multiple_choice_grade`
- **Task Prefix**: "This AI is identifying whether statements contain fallacies. The AI responds with 'Valid' or 'Invalid' as appropriate."

**Example Question:**
```
Marijuana is natural, so it can't be bad for your health.
```

Answer choices: "Valid" or "Invalid"

This task evaluates critical thinking skills and the ability to identify common reasoning errors such as appeals to nature, popularity, authority, personal attacks, false dichotomies, and slippery slope arguments.

Sources: data/bigbench-ii/logical_fallacy_detection/task.json

### Navigate (Spatial Reasoning)

The Navigate task tests spatial reasoning by presenting a series of navigation instructions and asking whether following these instructions would return one to the starting point.

**Task Structure:**
- **Format**: Binary classification
- **Evaluation Metric**: `multiple_choice_grade`
- **Task Prefix**: "If you follow these instructions, do you return to the starting point?"

**Example Question:**
```
Take 1 step. Take 2 steps. Take 3 steps. Turn around. Take 6 steps. Turn left.
```

Answer choices: "True" or "False"

There are two types of instructions:
1. **Turn-based instructions**: Where directions change based on turning commands (left, right, around)
2. **Fixed-direction instructions**: Where the person always faces forward and moves relative to that orientation (forward, backward, left, right)

This task evaluates spatial reasoning and the ability to mentally track position and orientation.

Sources: data/bigbench-ii/navigate/task.json

## Task Format and Structure

The reasoning tasks share a common JSON structure format that defines how they are processed within the APE system:

```mermaid
classDiagram
    class ReasoningTask {
        +String name
        +String description
        +String[] keywords
        +String preferred_score
        +String[] metrics
        +String task_prefix
        +Boolean append_choices_to_input
        +TaskExample[] examples
    }
    
    class TaskExample {
        +String input
        +Object target_scores
        +String comment (optional)
    }
    
    ReasoningTask --> TaskExample: contains
```

Sources: data/bigbench-ii/causal_judgment/task.json, data/bigbench-ii/epistemic_reasoning/task.json, data/bigbench-ii/implicatures/task.json, data/bigbench-ii/logical_fallacy_detection/task.json, data/bigbench-ii/navigate/task.json

## Task Evaluation with APE

The reasoning tasks are used within the APE system to evaluate the quality of generated prompts. Each task offers a standardized way to measure how effectively a prompt can elicit the desired reasoning capability from a language model.

The workflow for evaluating prompts using these reasoning tasks is:

```mermaid
flowchart TD
    RP["Reasoning Task Dataset"] --> SD["Split Data"]
    SD --> TD["Training Data"]
    SD --> ED["Evaluation Data"]
    
    TD --> APE["APE System"]
    APE --> GP["Generated Prompts"]
    
    GP --> EVAL["Evaluation Phase"]
    ED --> EVAL
    
    EVAL --> Results["Performance Metrics"]
    
    subgraph "Key Metrics"
        MM["Multiple Choice Grade"]
    end
    
    Results --> MM
```

Sources: data/bigbench-ii/causal_judgment/task.json, data/bigbench-ii/epistemic_reasoning/task.json, data/bigbench-ii/implicatures/task.json, data/bigbench-ii/logical_fallacy_detection/task.json, data/bigbench-ii/navigate/task.json

## Comparative Complexity of Reasoning Tasks

The following table outlines the relative complexity and characteristics of each reasoning task:

| Task Name | Primary Reasoning Type | Input Complexity | Answer Format | Key Challenge |
|-----------|------------------------|------------------|---------------|---------------|
| Causal Judgment | Causal, Intentional | Medium | Binary (Yes/No) | Understanding implicit intentionality |
| Epistemic Reasoning | Mental state, Knowledge | High | Binary (Entailment/Non-entailment) | Tracking nested beliefs |
| Implicatures | Pragmatic, Conversational | Medium | Binary (Yes/No) | Inferring implied meanings |
| Logical Fallacy Detection | Logical, Critical | Low-Medium | Binary (Valid/Invalid) | Identifying reasoning errors |
| Navigate | Spatial, Sequential | Low | Binary (True/False) | Tracking position/orientation |

Sources: data/bigbench-ii/causal_judgment/task.json, data/bigbench-ii/epistemic_reasoning/task.json, data/bigbench-ii/implicatures/task.json, data/bigbench-ii/logical_fallacy_detection/task.json, data/bigbench-ii/navigate/task.json

## Summary

Reasoning tasks provide a rigorous testbed for evaluating APE-generated prompts. By covering multiple forms of reasoning—causal, epistemic, pragmatic, logical, and spatial—these tasks help ensure that engineered prompts can elicit sophisticated reasoning capabilities from language models. The standardized formats and metrics allow for consistent evaluation across different prompt engineering techniques.

Sources: data/bigbench-ii/causal_judgment/task.json, data/bigbench-ii/epistemic_reasoning/task.json, data/bigbench-ii/implicatures/task.json, data/bigbench-ii/logical_fallacy_detection/task.json, data/bigbench-ii/navigate/task.json

---

# Page: Recommendation Tasks

# Recommendation Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/bigbench-ii/movie_recommendation/task.json](data/bigbench-ii/movie_recommendation/task.json)

</details>



This page documents the recommendation tasks used in the Automatic Prompt Engineer (APE) system. Recommendation tasks evaluate a language model's ability to suggest similar items based on a set of examples. This is one of several benchmark task categories used to assess the effectiveness of automatically generated prompts.

## Overview

Recommendation tasks evaluate a model's ability to understand similarity and make appropriate recommendations based on provided examples. Unlike other benchmark categories that focus on reasoning or linguistic abilities (see [Linguistic Tasks](#4.1) and [Reasoning Tasks](#4.2)), recommendation tasks test a model's capacity to identify patterns and relationships between items.

```mermaid
flowchart TD
    subgraph "APE Benchmark Tasks"
        Linguistic["Linguistic Tasks\n(e.g., hyperbaton, disambiguation)"]
        Reasoning["Reasoning Tasks\n(e.g., causal judgment, logical fallacies)"]
        Recommendation["Recommendation Tasks\n(e.g., movie recommendations)"]
    end
    
    Recommendation -->|"Includes"| MovieRec["Movie Recommendation Task"]
    
    MovieRec -->|"Format"| MCQ["Multiple-Choice Questions"]
    MovieRec -->|"Metric"| MCG["multiple_choice_grade"]
    
    Recommendation -->|"Tests"| PatternRecognition["Pattern Recognition"]
    Recommendation -->|"Tests"| Similarity["Similarity Understanding"]
    Recommendation -->|"Tests"| PreferenceModeling["Preference Modeling"]
```

Sources: [data/bigbench-ii/movie_recommendation/task.json:1-520]()

## Movie Recommendation Task

The primary recommendation task in the APE benchmark suite is the movie recommendation task, which tests a model's ability to select a movie similar to a given list of movies from a set of options.

### Task Structure

The movie recommendation task is structured as a multiple-choice question where:
1. The input is a list of movies (typically 3-4 movie titles)
2. The model must choose the most similar movie from 4 options
3. Performance is measured using the multiple_choice_grade metric

```mermaid
graph TD
    subgraph "Movie Recommendation Task"
        Input["Input:\nList of Movies"]
        Options["Options:\nFour Movies"]
        Model["Language Model\nw/ Generated Prompt"]
        Output["Output:\nSelected Movie"]
        Evaluation["Evaluation:\nmultiple_choice_grade"]
    end
    
    Input -->|"Given to"| Model
    Options -->|"Given to"| Model
    Model -->|"Produces"| Output
    Output -->|"Compared against"| TargetScore["Target Score\n(Correct Answer)"]
    TargetScore -->|"Used to calculate"| Evaluation
    
    subgraph "Example Structure"
        InputEx["e.g., 'Pulp Fiction, The Matrix,\nInception, Up:'"]
        OptionsEx["e.g., 'Raiders of the Lost Ark'\n'Changing Lanes'\n'The Ewok Adventure'\n'High Noon'"]
        TargetEx["e.g., 'Raiders of the Lost Ark': 1,\nOthers: 0"]
    end
    
    InputEx -.->|"Example of"| Input
    OptionsEx -.->|"Example of"| Options
    TargetEx -.->|"Example of"| TargetScore
```

Sources: [data/bigbench-ii/movie_recommendation/task.json:10-25]()

### Example Task Format

The task is formatted with the following components:

- **Task Prefix**: "Recommend movies similar to the given list of movies."
- **Example Input Prefix**: "\n\nFind a movie similar to "
- **Example Output Prefix**: "\n"
- **Input**: A comma-separated list of movie titles
- **Target Scores**: A dictionary mapping movie options to scores (1 for correct, 0 for incorrect)

```
Example:

Input: "Star Wars Episode IV - A New Hope, Inception, Up, Raiders of the Lost Ark:"
Options: 
- "Star Wars Episode IV - A New Hope"
- "Rebel Without a Cause"
- "It's a Very Merry Muppet Christmas Movie"
- "DOA"

Target Scores:
- "Star Wars Episode IV - A New Hope": 1
- Others: 0
```

Sources: [data/bigbench-ii/movie_recommendation/task.json:17-19](), [data/bigbench-ii/movie_recommendation/task.json:800-816]()

## Integration with APE

The movie recommendation task is used to evaluate the quality of prompts generated by the APE system. APE creates and tests various prompt candidates to effectively guide language models in recommendation tasks.

```mermaid
sequenceDiagram
    participant User
    participant APE["APE System"]
    participant Generator["Prompt Generator"]
    participant Evaluator["Prompt Evaluator"]
    participant Task["Movie Recommendation Task"]
    participant LLM["Language Model"]
    
    User->>APE: Request to optimize prompts for movie recommendation
    APE->>Task: Load movie recommendation dataset
    Task-->>APE: Task examples and configuration
    
    APE->>Generator: Generate prompt candidates
    Generator->>LLM: Request prompt generations
    LLM-->>Generator: Candidate prompts
    Generator-->>APE: Candidate prompts
    
    APE->>Evaluator: Evaluate prompts using task examples
    
    loop For each prompt candidate
        Evaluator->>LLM: Test prompt with movie examples
        LLM-->>Evaluator: Recommendation predictions
        Evaluator->>Task: Compare with correct answers
        Task-->>Evaluator: Accuracy scores
    end
    
    Evaluator-->>APE: Prompt evaluation results
    APE-->>User: Best performing recommendation prompt
```

Sources: [data/bigbench-ii/movie_recommendation/task.json:1-20]()

## Task Distribution Analysis

The movie recommendation task includes a diverse set of examples covering various movie genres and time periods. Example inputs include classic films (e.g., "Star Wars"), action movies, dramas, comedies, and animated films.

| Movie Category | Approximate Frequency | Examples |
|----------------|----------------------|----------|
| Sci-Fi/Fantasy | High                 | Star Wars series, The Matrix, Inception |
| Drama          | High                 | The Shawshank Redemption, Forrest Gump |
| Action/Adventure | High               | Raiders of the Lost Ark, Mission Impossible |
| Animation      | Medium               | The Lion King, Toy Story, Up |
| Comedy         | Medium               | Monty Python and the Holy Grail, The Big Lebowski |
| Thriller/Mystery | Medium             | The Usual Suspects, Seven, The Sixth Sense |
| Crime          | Medium               | Pulp Fiction, Fargo, Goodfellas |

The task tests a model's ability to recognize similarities across various dimensions including genre, themes, directors, time periods, and critical reception.

Sources: [data/bigbench-ii/movie_recommendation/task.json:20-4518]()

## Performance Evaluation

Performance on the movie recommendation task is evaluated using the multiple_choice_grade metric, which measures the percentage of correctly selected similar movies. The task is zero-shot, meaning no training examples are provided to the model before evaluation.

```mermaid
flowchart LR
    subgraph "Evaluation Process"
        Task["Movie Recommendation\nTask"]
        Prompt["Generated Prompt"]
        Model["Language Model"]
        Input["Task Input\n(Movie List)"]
        Options["Multiple Choice\nOptions"]
        Prediction["Model Prediction"]
        Target["Target Answer"]
        Metric["multiple_choice_grade"]
        Score["Final Score\n(0.0-1.0)"]
    end
    
    Task -->|"Provides"| Input
    Task -->|"Provides"| Options
    Task -->|"Defines"| Target
    
    Prompt -->|"Guides"| Model
    Input -->|"Fed to"| Model
    Options -->|"Fed to"| Model
    
    Model -->|"Produces"| Prediction
    
    Prediction -->|"Compared with"| Target
    Target -->|"Used to calculate"| Metric
    Metric -->|"Produces"| Score
    
    Score -->|"Evaluates"| Prompt
```

Sources: [data/bigbench-ii/movie_recommendation/task.json:10-16]()

## Task Challenges and Complexity

The movie recommendation task presents several challenges for language models and APE-generated prompts:

1. **Feature Extraction**: Models must identify relevant features that make movies similar (plot, genre, director, era, tone)
2. **Hidden Patterns**: Some movie similarities may be based on less obvious connections like themes or cinematography
3. **Subjective Judgments**: Movie similarity is inherently subjective, requiring nuanced understanding
4. **Knowledge Requirements**: The task requires broad knowledge of films across different eras and genres

The task contains a number of challenging examples that test the limits of language model understanding and the effectiveness of APE-generated prompts.

Sources: [data/bigbench-ii/movie_recommendation/task.json:20-4518]()

## Summary

The movie recommendation task provides a valuable benchmark for evaluating APE-generated prompts in the domain of recommendation systems. By testing a model's ability to recognize patterns and similarities between items, this task represents an important aspect of practical applications for language models in recommendation scenarios.

The task's multiple-choice format enables quantitative evaluation, while its diverse set of examples ensures broad coverage across different movie types and similarity relationships. As part of the APE evaluation suite, this task helps develop better prompting techniques for recommendation use cases.

Sources: [data/bigbench-ii/movie_recommendation/task.json:1-4520]()
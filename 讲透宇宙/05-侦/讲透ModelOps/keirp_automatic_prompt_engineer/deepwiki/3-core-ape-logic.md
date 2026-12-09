<!-- source: DeepWiki mcp.deepwiki.com · repo keirp/automatic_prompt_engineer · page 3 Core APE Logic · fetched 2026-11-28 -->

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


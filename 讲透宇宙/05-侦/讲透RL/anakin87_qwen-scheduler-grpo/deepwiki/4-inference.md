<!-- source: DeepWiki mcp.deepwiki.com · repo anakin87/qwen-scheduler-grpo · page 4 Inference · fetched 2026-12-07 -->

# Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluation/unsloth_inference.py](evaluation/unsloth_inference.py)
- [evaluation/vllm_inference.py](evaluation/vllm_inference.py)

</details>



This document explains how to perform inference with the Qwen Scheduler GRPO model. Inference refers to the process of generating optimized event schedules using a trained model. The repository provides two different inference implementations: one using the Unsloth library and another using the vLLM library. For information about evaluating the generated schedules, see [Evaluation](#5).

## Overview of Inference Process

The inference process in Qwen Scheduler GRPO involves loading a trained model and using it to generate event schedules based on input prompts containing event details and priorities. The inference process maintains the same input/output structure as training but focuses only on generation without any optimization steps.

```mermaid
flowchart LR
    A["Input Events & Priorities"] --> B["Prompt Formatting"]
    B --> C["Model Inference"]
    C --> D["Generated Schedule"]
    D --> E["Schedule File Output"]

    subgraph "Inference Methods"
        F["Unsloth Inference"]
        G["vLLM Inference"]
    end

    C --- F
    C --- G
```

Sources: [evaluation/unsloth_inference.py](), [evaluation/vllm_inference.py]()

## Input Format

The input to the inference process consists of a list of events with their time slots and optional priority designations. The input is formatted using a consistent prompt structure combining system and user prompts.

### System Prompt

The system prompt provides general instructions and format requirements:

```
You are a precise event scheduler.
1. First, reason through the problem inside  tags. Here you can create drafts, compare alternatives, and check for mistakes.
2. When confident, output the final schedule inside <schedule> and </schedule> tags. Your schedule must strictly follow the rules provided by the user.
```

### User Prompt

The user prompt contains the specific task, rules, and format requirements:

```
Task: create an optimized schedule based on the given events.

Rules:
- The schedule MUST be in strict chronological order. Do NOT place priority events earlier unless their actual start time is earlier.
- Event start and end times are ABSOLUTE. NEVER change, shorten, adjust, or split them.
- Priority events (weight = 2) carry more weight than normal events (weight = 1), but they MUST still respect chronological order.
- Maximize the sum of weighted event durations.
- No overlaps allowed. In conflicts, include the event with the higher weighted time.
- Some events may be excluded if needed to meet these rules.


You must use this format:  


<schedule>
<event>
<name>...</name>
<start>...</start>
<end>...</end>
</event>
...
</schedule>

---

[Event list and priorities go here]
```

Sources: [evaluation/unsloth_inference.py:31-60](), [evaluation/vllm_inference.py:27-56]()

## Output Format

The expected output from the model follows a specific XML-like format:

```xml

<schedule>
<event>
<name>Event Name</name>
<start>HH:MM</start>
<end>HH:MM</end>
</event>
<event>
<name>Another Event</name>
<start>HH:MM</start>
<end>HH:MM</end>
</event>
...
</schedule>
```

Sources: [README.md:54-68]()

## Inference Components

The inference system consists of several key components working together to generate optimized schedules:

```mermaid
graph TD
    A["Trained Model"] --> B["Inference Engine"]
    C["Test Dataset"] --> D["Prompt Formatter"]
    D --> B
    B --> E["Schedule Generator"]
    E --> F["File Writer"]

    subgraph "Inference Options"
        G["Unsloth Inference Engine"]
        H["vLLM Inference Engine"]
    end

    B --- G
    B --- H
```

Sources: [evaluation/unsloth_inference.py](), [evaluation/vllm_inference.py]()

## Unsloth Inference

The Unsloth inference implementation uses the Unsloth library to load and run the fine-tuned Qwen Scheduler model.

### Setup and Usage

The Unsloth inference script loads the model from Hugging Face Hub, prepares the test dataset, applies the prompt template, performs inference, and saves the results to individual text files.

```mermaid
sequenceDiagram
    participant User
    participant Script as "unsloth_inference.py"
    participant Model as "FastLanguageModel"
    participant Dataset as "Events-Scheduling Dataset"
    participant FileSystem as "Results Directory"
    
    User->>Script: Run script
    Script->>Model: Load model and tokenizer
    Script->>Dataset: Load test split
    Script->>Dataset: Apply chat template
    
    loop For each example
        Script->>Model: Generate completion
        Model-->>Script: Return generated text
        Script->>FileSystem: Save result to file
    end
```

### Key Components

1. **Model Loading**: Uses `FastLanguageModel.from_pretrained()` to load the model with specific parameters.
2. **Inference Optimization**: Enables native 2x faster inference with `FastLanguageModel.for_inference()`.
3. **Dataset Processing**: Loads the test dataset and applies the prompt template.
4. **Generation**: For each example, generates text completion and saves to a file.

### Limitations

There's a known issue with Unsloth where the trained adapter cannot be easily saved for use with other libraries like Transformers or vLLM, as noted in the comment referencing GitHub issue #2009.

Sources: [evaluation/unsloth_inference.py:1-94]()

## vLLM Inference

The vLLM inference implementation provides an alternative approach using the vLLM library, which is particularly useful for generating results with the original base models.

### Setup and Usage

The vLLM inference script loads the model using vLLM's LLM class, prepares the dataset with the appropriate prompt formatting, performs batch inference on all examples, and saves the results.

```mermaid
sequenceDiagram
    participant User
    participant Script as "vllm_inference.py"
    participant Model as "vLLM Model"
    participant Dataset as "Events-Scheduling Dataset"
    participant FileSystem as "Results Directory"
    
    User->>Script: Run script
    Script->>Model: Initialize LLM
    Script->>Dataset: Load test split
    Script->>Dataset: Format prompts
    
    Script->>Model: Batch chat inference
    Model-->>Script: Return all outputs
    
    loop For each output
        Script->>FileSystem: Save result to file
    end
```

### Key Components

1. **Model Loading**: Uses `LLM()` to initialize the model with specific parameters.
2. **Dataset Processing**: Loads the test dataset and formats the prompts.
3. **Batch Inference**: Processes all examples in a single call to `llm.chat()`.
4. **Result Storage**: Saves each generated text to a separate file.

### Usage Notes

The vLLM implementation was primarily used for generating inference results with:
- Original base model (Qwen2.5-Coder-7B-Instruct)
- Larger model variant (Qwen2.5-Coder-14B-Instruct)

It was not used for the Unsloth-trained model due to compatibility issues.

Sources: [evaluation/vllm_inference.py:1-83]()

## Running Inference

To run inference with the Qwen Scheduler model:

1. **Using Unsloth**:
   ```bash
   python evaluation/unsloth_inference.py
   ```
   This will use the fine-tuned `anakin87/qwen-scheduler-7b-grpo` model.

2. **Using vLLM**:
   ```bash
   python evaluation/vllm_inference.py
   ```
   This will use the base `Qwen/Qwen2.5-Coder-7B-Instruct` model by default, but the MODEL_NAME variable can be changed as needed.

The inference results are saved to the `results/[model-name]` directory, with each example output in a separate numbered text file.

Sources: [evaluation/unsloth_inference.py:73-94](), [evaluation/vllm_inference.py:72-82]()

## Inference Output Example

Here's an example of what the inference output looks like, based on the README:

```xml

<schedule>
<event>
<name>Event B</name>
<start>01:15</start>
<end>02:30</end>
</event>
<event>
<name>Event C</name>
<start>15:43</start>
<end>17:43</end>
</event>
</schedule>
```

Sources: [README.md:54-68]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/GLM · page 6 Generation System · fetched 2026-11-19 -->

# Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generate_samples.py](generate_samples.py)
- [generation_utils.py](generation_utils.py)
- [scripts/generate_block.sh](scripts/generate_block.sh)

</details>



## Overview

The Generation System is a core component of the GLM framework that manages text generation based on trained language models. It provides mechanisms for generating coherent and contextually relevant text using various decoding strategies such as beam search and sampling techniques. This system handles prompt processing, token generation, and conversion of generated token IDs back into readable text.

This document covers the text generation capabilities of GLM. For information about fine-tuning models, see [Fine-tuning System](#5).

Sources: [generate_samples.py:16-17]()

## System Architecture

```mermaid
graph TD
    subgraph "User Interface"
        Input["User Input Context"]
        Output["Generated Text"]
    end

    subgraph "Generation Pipeline"
        ReadContext["read_context()"] --> TokenizeContext["Tokenization"]
        TokenizeContext --> GenerateSequence["sample_sequence()"]
        GenerateSequence --> DecodeTokens["Tokenizer.DecodeIds()"]
    end

    subgraph "Generation Methods"
        BeamSearch["BeamSearchScorer"]
        Sampling["top_k_logits()"]
    end

    Input --> ReadContext
    GenerateSequence --> BeamSearch
    GenerateSequence --> Sampling
    DecodeTokens --> Output

    subgraph "Configuration"
        TempConfig["Temperature"]
        TopKConfig["Top-K Value"]
        TopPConfig["Top-P Value"]
        LengthConfig["Output Length"]
        BeamConfig["Number of Beams"]
    end

    TempConfig --> GenerateSequence
    TopKConfig --> Sampling
    TopPConfig --> Sampling
    LengthConfig --> GenerateSequence
    BeamConfig --> BeamSearch
```

Sources: [generate_samples.py:62-85](), [generate_samples.py:87-182](), [generate_samples.py:239-287]()

## Core Components

The Generation System consists of several key components that work together to produce text:

### 1. Context Reader

The `read_context` function handles the input processing:
- Accepts user input text
- Prepares it for the model by adding special tokens (e.g., masks)
- Tokenizes the input using the appropriate tokenizer
- Distributes the context across multiple processes when using model parallelism

Sources: [generate_samples.py:185-236]()

### 2. Generation Engine

The `sample_sequence` function is the core generation engine:
- Takes tokenized context as input
- Performs token generation using either beam search or sampling
- Handles both standard language modeling and block language modeling approaches
- Manages model outputs and generation flow until completion or maximum length

Sources: [generate_samples.py:87-182]()

### 3. Beam Search Implementation

Beam search is implemented through several classes:
- `BeamSearchScorer`: Coordinates the beam search process
- `BeamHypotheses`: Tracks hypotheses and their scores
- Utilities for processing beams, finalizing results, and applying length penalties

```mermaid
classDiagram
    class BeamSearchScorer {
        +batch_size: int
        +max_length: int
        +num_beams: int
        +device: torch.device
        +length_penalty: float
        +do_early_stopping: bool
        +num_beam_hyps_to_keep: int
        +process()
        +finalize()
        +is_done: bool
    }
    
    class BeamHypotheses {
        +max_length: int
        +length_penalty: float
        +early_stopping: bool
        +num_beams: int
        +beams: list
        +worst_score: float
        +add()
        +is_done(): bool
    }
    
    BeamSearchScorer --> BeamHypotheses : "creates and manages"
    
    class LogitsProcessor {
        <<abstract>>
        +__call__()
    }
    
    class MinLengthLogitsProcessor {
        +min_length: int
        +eos_token_id: int
        +__call__()
    }
    
    class NoRepeatNGramLogitsProcessor {
        +ngram_size: int
        +__call__()
        -_calc_banned_ngram_tokens()
    }
    
    LogitsProcessor <|-- MinLengthLogitsProcessor
    LogitsProcessor <|-- NoRepeatNGramLogitsProcessor
```

Sources: [generation_utils.py:142-341](), [generation_utils.py:344-376]()

### 4. Sampling Utilities

The system provides utilities for controlling the randomness in generation:
- `top_k_logits`: Implements top-k and top-p (nucleus) sampling
- Temperature-based sampling for controlling output diversity

Sources: [generation_utils.py:84-109]()

## Generation Workflow

The generation process follows this sequence:

1. **Setup Phase**:
   - Load a pre-trained model checkpoint
   - Initialize tokenizer and configuration
   - Prepare for distributed operation if needed

2. **Input Processing**:
   - Read user input context
   - Tokenize and prepare inputs for the model
   - Set up attention masks and position IDs

3. **Generation Loop**:
   - For each generation step:
     - Run model forward pass
     - Apply sampling or beam search to select next tokens
     - Add new tokens to the sequence
     - Update masks and position IDs
     - Check for end conditions (end tokens or max length)

4. **Output Processing**:
   - Decode token IDs back to text
   - Display or save the generated output

```mermaid
flowchart TD
    Start["Start Generation"] --> LoadModel["Load Model"]
    LoadModel --> ReadPrompt["Read Prompt"]
    ReadPrompt --> TokenizePrompt["Tokenize Prompt"]
    TokenizePrompt --> InitGeneration["Initialize Generation"]
    
    InitGeneration --> GenerationLoop["Generation Loop"]
    
    subgraph "Generation Loop"
        ModelForward["Model Forward Pass"]
        SelectNextToken["Select Next Token"]
        AddToken["Add Token to Sequence"]
        CheckEnd["Check End Condition"]
        
        ModelForward --> SelectNextToken
        SelectNextToken --> AddToken
        AddToken --> CheckEnd
        CheckEnd -->|"Not Done"| ModelForward
    end
    
    GenerationLoop -->|"Generation Complete"| DecodeOutput["Decode Output"]
    DecodeOutput --> DisplayResult["Display Result"]
    DisplayResult --> End["End Generation"]
```

Sources: [generate_samples.py:87-182](), [generate_samples.py:239-287]()

## Text Generation Methods

The system supports two main approaches for generating text:

### Beam Search

Beam search maintains multiple hypotheses (beams) during generation and selects the most probable complete sequence:

1. At each step, the model generates scores for all possible next tokens for each beam
2. The top-k token/beam combinations are kept, where k is the beam width
3. The process continues until all beams reach an end token or max length
4. Final sequences are ranked by their scores adjusted by length penalty

Configuration parameters:
- `num_beams`: Number of beams to use (higher values explore more possibilities)
- `length_penalty`: Controls preference for shorter vs. longer outputs
- `do_early_stopping`: Whether to stop once num_beams hypotheses are finished

Sources: [generation_utils.py:142-341](), [generate_samples.py:98-107]()

### Sampling Methods

When not using beam search, the system employs sampling techniques:

1. **Temperature Sampling**:
   - Controls the randomness of predictions
   - Lower temperature makes outputs more deterministic
   - Higher temperature gives more varied but potentially less coherent results

2. **Top-k Sampling**:
   - Restricts sampling to the k most likely next tokens
   - Prevents selection of highly improbable tokens

3. **Top-p (Nucleus) Sampling**:
   - Restricts sampling to the smallest set of tokens whose cumulative probability exceeds p
   - More dynamic than top-k, adapting to the confidence of the distribution

The code for sampling is implemented in the `top_k_logits` function:

```python
# Applies top-k and/or top-p filtering to logits
def top_k_logits(logits, top_k=0, top_p=0.0, filter_value=-float('Inf')):
    # Apply top-k filtering if top_k > 0
    if top_k > 0:
        indices_to_remove = logits < torch.topk(logits, top_k)[0][..., -1, None]
        logits[indices_to_remove] = filter_value
    
    # Apply top-p filtering if top_p > 0.0
    if top_p > 0.0:
        # Implementation of nucleus sampling
        # ...
```

Sources: [generation_utils.py:84-109](), [generate_samples.py:162-170]()

## Configuration Options

The Generation System provides several configuration options to control generation behavior:

| Parameter | Description | Default | Impact |
|-----------|-------------|---------|--------|
| `temperature` | Controls randomness of outputs | 0.9 | Higher values increase diversity |
| `top_k` | Limits vocabulary for sampling | 40 | 0 means no filtering |
| `top_p` | Nucleus sampling threshold | 0.0 | 0 means no nucleus sampling |
| `num_beams` | Number of beams for beam search | 1 | 1 means greedy decoding |
| `out_seq_length` | Maximum generation length | 512 | Longer allows more content |
| `length_penalty` | Penalizes/rewards sequence length | 1.0 | >1 favors longer sequences |
| `block_lm` | Uses block language modeling | - | Affects masking approach |

These parameters can be configured via command line arguments when running the generation script:

Sources: [scripts/generate_block.sh:10-14](), [generate_samples.py:298-317]()

## Usage Example

To generate text with GLM, use the provided shell script:

```bash
# Example usage of generate_block.sh
./scripts/generate_block.sh MODEL_CONFIG_FILE
```

Where `MODEL_CONFIG_FILE` contains model-specific arguments:

```bash
# Example model configuration
MODEL_ARGS="--block-lm \
            --task-mask \
            --load-pretrained PATH_TO_CHECKPOINT \
            --num-beams 5 \
            --no-load-optim"
```

The generation interface is interactive, prompting the user for input text and then generating a continuation or completion based on the provided context.

Sources: [scripts/generate_block.sh:1-31](), [generate_samples.py:185-236]()

## Integration with Other Systems

The Generation System connects to other parts of the GLM framework:

```mermaid
graph TD
    subgraph "GLM Framework"
        ModelDef["Model Definition"] --> GenSystem["Generation System"]
        TrainSystem["Training System"] --> Checkpoint["Model Checkpoint"]
        Checkpoint --> GenSystem
        
        GenSystem --> TokenizerComponent["Tokenizer Component"]
        GenSystem --> ModelComponent["Model Component"]
        
        TokenizerComponent --> DecodeOutput["Output Text"]
    end
    
    subgraph "External Interfaces"
        User["User Input"] --> GenSystem
        DecodeOutput --> FinalOutput["Generated Content"]
    end
```

The Generation System primarily interacts with:

1. **Model Checkpoints**: Loads parameters from trained models
2. **Tokenizer Component**: Handles conversion between text and tokens
3. **Model Component**: Performs the actual neural network operations

Sources: [generate_samples.py:36-58](), [generate_samples.py:239-287]()

---


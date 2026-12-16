<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenPrompt · page 5 Automatic Prompt Generation · fetched 2026-11-19 -->

# Automatic Prompt Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/lmbff.yaml](experiments/lmbff.yaml)
- [openprompt/lm_bff_trainer.py](openprompt/lm_bff_trainer.py)
- [openprompt/prompts/prompt_generator.py](openprompt/prompts/prompt_generator.py)
- [tutorial/3.1_LMBFF.py](tutorial/3.1_LMBFF.py)

</details>



This document covers the automatic prompt generation systems in OpenPrompt. These systems automate the creation of templates and verbalizers, two essential components in prompt-based learning. Automatic generation helps reduce the manual effort in prompt engineering and can discover more effective prompts through algorithmic exploration.

For information about manually defined templates, see [Template Types](#3). For manually defined verbalizers, see [Verbalizer Types](#4).

## Overview

OpenPrompt implements automatic prompt generation based on the approach described in the LM-BFF paper ("Making Pre-trained Language Models Better Few-shot Learners"). The system consists of two main components:

1. **Template Generators**: Generate the text structure for prompts
2. **Verbalizer Generators**: Generate mappings from class labels to appropriate words

These components work either independently or together through the LM-BFF implementation to create optimized prompts for specific tasks.

```mermaid
flowchart TB
    subgraph "Automatic Prompt Generation"
        TG["TemplateGenerator"] --> T5TG["T5TemplateGenerator"]
        VG["VerbalizerGenerator"] --> RVG["RobertaVerbalizerGenerator"]
        
        LMBFFRunner["LMBFFClassificationRunner"] --> |uses| T5TG
        LMBFFRunner --> |uses| RVG
    end
    
    subgraph "Inputs"
        Dataset["Dataset"] --> |feed to| LMBFFRunner
        InitialTemplate["Initial Template"] --> |seed for| T5TG
        InitialVerbalizer["Initial Verbalizer"] --> |seed for| RVG
    end
    
    subgraph "Outputs"
        T5TG --> |generates| FinalTemplate["Optimized Template"]
        RVG --> |generates| FinalVerbalizer["Optimized Verbalizer"]
        LMBFFRunner --> |produces| OptimizedPrompt["Complete Optimized Prompt"]
    end
```

Sources: [openprompt/prompts/prompt_generator.py:51-248](), [openprompt/prompts/prompt_generator.py:331-412](), [openprompt/lm_bff_trainer.py:39-170]()

## Template Generation

Template generation automatically creates text structures for prompt templates. OpenPrompt implements this using a generative language model (T5) to suggest candidate template structures.

### Template Generator Architecture

The `TemplateGenerator` class provides the foundational framework for template generation. It uses a beam search algorithm to generate multiple candidate templates which are then evaluated to find the most effective one.

```mermaid
flowchart LR
    subgraph "Template Generation Process"
        direction TB
        InitTemplate["Initial Template"] --> TG["TemplateGenerator"]
        Dataset["Few-shot Dataset"] --> TG
        TG --> |beam search| CandidateTemplates["Candidate Templates"]
        CandidateTemplates --> |validation| BestTemplate["Best Template"]
    end

    subgraph "Internal Components"
        direction TB
        GenModel["Generation Model\n(e.g., T5)"] --> |powers| TG
        BeamSearch["Beam Search\nLogic"] --> |implements| TG
        TemplateConversion["Template\nConversion"] --> |formats| CandidateTemplates
    end
```

Sources: [openprompt/prompts/prompt_generator.py:51-170](), [openprompt/prompts/prompt_generator.py:269-289]()

### T5 Template Generator

The `T5TemplateGenerator` class implements template generation using T5 models. This approach uses T5's text generation capabilities to create template candidates, with special handling for the T5 tokenizer and model architecture.

Key implementation details:
- Uses beam search with configurable width (default: 100)
- Generates templates with placeholders for input text and mask tokens
- Evaluates candidates on a validation set to select the best template

Sources: [openprompt/prompts/prompt_generator.py:291-328](), [tutorial/3.1_LMBFF.py:118-173]()

### Template Generation Process

The template generation process follows these steps:

1. Start with an initial template structure containing placeholders
2. Register data examples to the generator
3. Generate candidate templates through beam search
4. Convert templates to the proper format for downstream use
5. Evaluate each candidate on validation data
6. Select the best-performing template

```mermaid
sequenceDiagram
    participant User
    participant TG as TemplateGenerator
    participant T5 as T5Model
    participant Eval as Evaluator
    
    User->>TG: Initialize with T5 model
    User->>TG: Register data examples
    TG->>T5: Generate template candidates
    T5-->>TG: Return generated templates
    TG->>TG: Convert templates to proper format
    loop Each Candidate Template
        TG->>Eval: Evaluate template on validation data
        Eval-->>TG: Return performance metrics
    end
    TG->>User: Return best template
```

Sources: [openprompt/prompts/prompt_generator.py:162-247](), [tutorial/3.1_LMBFF.py:142-173]()

## Verbalizer Generation

Verbalizer generation automatically creates mappings from class labels to words in the model's vocabulary. This is implemented using a masked language model to predict suitable words for each class.

### Verbalizer Generator Architecture

The `VerbalizerGenerator` provides the framework for generating and selecting appropriate label words for classification tasks.

```mermaid
flowchart TB
    subgraph "Verbalizer Generation Process"
        MLM["Masked Language Model"] --> |powers| VG["VerbalizerGenerator"]
        Dataset["Dataset"] --> |feed to| VG
        Template["Template"] --> |combined with| Dataset
        VG --> |generates| CandidateLabelWords["Candidate Label Words"]
        CandidateLabelWords --> |evaluation| BestVerbalizer["Best Verbalizer"]
    end
```

Sources: [openprompt/prompts/prompt_generator.py:331-402](), [tutorial/3.1_LMBFF.py:176-224]()

### RoBERTa Verbalizer Generator

The `RobertaVerbalizerGenerator` implements verbalizer generation using RoBERTa models. Key features include:

- Generates top label words for each class based on model predictions
- Post-processes words to ensure they are valid label words (e.g., removing RoBERTa-specific prefixes)
- Groups words into candidate verbalizers and evaluates them

Sources: [openprompt/prompts/prompt_generator.py:470-486](), [tutorial/3.1_LMBFF.py:183-193]()

### Verbalizer Generation Process

The verbalizer generation process follows these steps:

1. Initialize generator with a masked language model
2. Register data examples with the generator
3. Generate candidate label words for each class
4. Group words into candidate verbalizers
5. Evaluate each candidate on validation data
6. Select the best-performing verbalizer

```mermaid
flowchart TD
    subgraph "Verbalizer Generator Workflow"
        Dataset["Dataset\nwith Template"] --> |feed to| RegisterBuffer["Register Buffer"]
        RegisterBuffer --> |calculates| ModelProbs["Model Predictions\nfor Each Position"]
        ModelProbs --> |select top words| CandidateWords["Candidate Label Words\nper Class"]
        CandidateWords --> |group into| CandidateVerbalizers["Candidate Verbalizers"]
        CandidateVerbalizers --> |evaluate on| Validation["Validation Data"]
        Validation --> |select best| FinalVerbalizer["Final Verbalizer"]
    end
```

Sources: [openprompt/prompts/prompt_generator.py:403-468](), [tutorial/3.1_LMBFF.py:194-224]()

## LM-BFF Implementation

OpenPrompt provides an implementation of LM-BFF (Language Model for Better Few-shot Finetuning), which combines automatic template generation and verbalizer generation into a complete pipeline.

### LM-BFF Architecture

The `LMBFFClassificationRunner` class orchestrates the entire process, from data preparation to final model training with the optimized prompt.

```mermaid
flowchart TB
    subgraph "LM-BFF Pipeline"
        Dataset["Few-shot Dataset"] --> |input to| LMBFFRunner["LMBFFClassificationRunner"]
        
        subgraph "Template Generation Phase"
            LMBFFRunner --> |if auto_t enabled| AutoT["Automatic Template\nGeneration"]
            T5Model["T5 Model"] --> |powers| AutoT
            AutoT --> |generates| TemplateSet["Template Candidates"]
            TemplateSet --> |evaluate| BestTemplate["Best Template"]
        end
        
        subgraph "Verbalizer Generation Phase"
            LMBFFRunner --> |if auto_v enabled| AutoV["Automatic Verbalizer\nGeneration"]
            PLM["Pre-trained LM"] --> |powers| AutoV
            BestTemplate --> |used by| AutoV
            AutoV --> |generates| VerbalizerSet["Verbalizer Candidates"]
            VerbalizerSet --> |evaluate| BestVerbalizer["Best Verbalizer"]
        end
        
        BestTemplate --> |combined with| FinalPrompt["Final Optimized\nPrompt"]
        BestVerbalizer --> |combined with| FinalPrompt
        
        FinalPrompt --> |train| FinalModel["Final Model"]
    end
```

Sources: [openprompt/lm_bff_trainer.py:39-148](), [openprompt/lm_bff_trainer.py:149-170]()

### LM-BFF Workflow

The LM-BFF workflow can be configured to perform template generation, verbalizer generation, or both:

1. **Template Generation** (when `auto_t=True`):
   - Uses an initial verbalizer to generate and evaluate template candidates
   - Selects the best template based on validation performance

2. **Verbalizer Generation** (when `auto_v=True`):
   - Uses a template (manually defined or auto-generated) to generate verbalizer candidates
   - Evaluates candidates and selects the best verbalizer

3. **Final Training**:
   - Trains the final model using the optimized template and verbalizer
   - Evaluates on test data

Sources: [openprompt/lm_bff_trainer.py:86-148](), [tutorial/3.1_LMBFF.py:230-250]()

## Usage Examples

### Configuration

LM-BFF can be configured using YAML configuration files. A typical configuration includes:

```yaml
# Template generator configuration
template_generator:
  plm:
    model_name: t5
    model_path: t5-large
  max_length: 20
  target_number: 2
  beam_width: 100

# Verbalizer generator configuration
verbalizer_generator:
  candidate_num: 100
  label_word_num_per_class: 100

# LM-BFF configuration
classification:
  auto_t: True  # Enable template generation
  auto_v: True  # Enable verbalizer generation
```

Sources: [experiments/lmbff.yaml:21-43]()

### Code Example

Here's how to use LM-BFF in OpenPrompt:

1. **Define initial template and verbalizer**:
   - For template generation, you need an initial verbalizer
   - For verbalizer generation, you need a template

2. **Initialize the LM-BFF runner**:
   - Provide datasets, initial template/verbalizer, and configuration

3. **Run the LM-BFF process**:
   - The runner will handle generation, evaluation, and selection

Sources: [tutorial/3.1_LMBFF.py:35-40](), [tutorial/3.1_LMBFF.py:46-52](), [tutorial/3.1_LMBFF.py:118-250]()

## Performance Considerations

The automatic prompt generation process can be computationally intensive:

- Template generation requires running a T5 model multiple times for beam search
- Verbalizer generation needs to evaluate multiple candidate verbalizers
- The combined LM-BFF pipeline evaluates numerous template-verbalizer combinations

For better performance:
- Adjust the beam width and candidate numbers based on available resources
- Use smaller models for development and larger models for final runs
- Consider releasing memory after generation using the `release_memory()` method

Sources: [openprompt/prompts/prompt_generator.py:266-268](), [openprompt/prompts/prompt_generator.py:454-456](), [tutorial/3.1_LMBFF.py:139-140](), [tutorial/3.1_LMBFF.py:193]()

## Integration with OpenPrompt

The automatic prompt generation system integrates with the broader OpenPrompt framework:

```mermaid
flowchart TB
    subgraph "OpenPrompt Framework"
        PromptModel["PromptModel"] --> |may use| Template["Template"]
        PromptModel --> |may use| Verbalizer["Verbalizer"]
        
        subgraph "Automatic Generation"
            TemplateGenerator["TemplateGenerator"] --> |generates| Template
            VerbalizerGenerator["VerbalizerGenerator"] --> |generates| Verbalizer
            LMBFFRunner["LMBFFClassificationRunner"] --> |coordinates| TemplateGenerator
            LMBFFRunner --> |coordinates| VerbalizerGenerator
        end
        
        Template --> |used in| PromptDataLoader["PromptDataLoader"]
        Verbalizer --> |used in| PromptForClassification["PromptForClassification"]
        
        PromptDataLoader --> |provides data for| Training["Training Process"]
        PromptForClassification --> |used in| Training
    end
```

Sources: [openprompt/lm_bff_trainer.py:164-170](), [tutorial/3.1_LMBFF.py:230-250]()

---


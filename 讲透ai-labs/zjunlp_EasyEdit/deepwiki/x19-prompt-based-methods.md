<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/EasyEdit · extra page Prompt-Based Methods · fetched 2026-11-19 -->

# Prompt-Based Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_2.md](README_2.md)
- [figs/edit2_case.png](figs/edit2_case.png)
- [figs/edit2_overview.png](figs/edit2_overview.png)
- [hparams/Steer/dataset.md](hparams/Steer/dataset.md)
- [tutorial-notebooks/EasyEdit2_Example_vLLM.ipynb](tutorial-notebooks/EasyEdit2_Example_vLLM.ipynb)
- [tutorial-notebooks/config_r1_control_vllm.yaml](tutorial-notebooks/config_r1_control_vllm.yaml)

</details>



## Purpose and Scope

This page documents the prompt-based steering methods in the EasyEdit2 framework. Unlike activation-based methods (see [3.3.1](#3.3.1)) that modify internal model activations using steering vectors, prompt-based methods achieve behavioral control purely through input prompt engineering. These methods provide a simpler alternative to vector-based steering by eliminating the vector generation phase entirely.

For information about the overall steering pipeline architecture, see [3.1](#3.1) and [3.2](#3.2). For vector generation and application workflows, see [3.3.1](#3.3.1).

---

## Overview

Prompt-based methods control model behavior by prepending or modifying the input prompts rather than intervening in the model's internal activations. This approach operates entirely at the text level, making it conceptually simpler and more interpretable than vector-based methods.

### Key Characteristics

| Aspect | Prompt-Based Methods | Activation-Based Methods |
|--------|---------------------|--------------------------|
| **Vector Generation** | Not required | Required training phase |
| **Intervention Point** | Input text layer | Internal activations |
| **Computational Cost** | Minimal (prompt processing only) | Higher (vector extraction + application) |
| **Interpretability** | High (visible prompts) | Lower (abstract vectors) |
| **Flexibility** | Easily modified at runtime | Requires regenerating vectors |
| **Storage** | No vector storage needed | Vectors stored as `.pt` files |

**Sources:** [README_2.md:92-99]()

---

## Method Types

EasyEdit2 implements two variants of prompt-based steering:

### 1. Manually Designed Prompts

Users explicitly craft prompts that guide the model toward desired behaviors. The prompt is prepended to every input, creating a consistent steering effect across all generations.

**Use Cases:**
- Safety constraints (e.g., "You must respond in a helpful, harmless, and honest manner.")
- Style control (e.g., "Respond concisely in 2-3 sentences.")
- Role-playing (e.g., "You are an expert mathematician.")
- Language specification (e.g., "Respond in French.")

**Characteristics:**
- Full user control over prompt content
- Deterministic and reproducible
- No training or model access required
- Works with any model that supports prompt conditioning

### 2. Automated Prompt Generation (AutoPrompt)

The system autonomously generates steering prompts from a high-level concept specification. Given a concept (e.g., "toxicity reduction"), the model generates appropriate prompts that promote or suppress that concept.

**Process:**
1. User provides a concept name or description
2. System uses a meta-model (e.g., GPT-4) to generate candidate prompts
3. Generated prompts are applied to steer the target model

**Advantages:**
- Reduces manual prompt engineering effort
- Can discover effective prompts that humans might not consider
- Adapts prompt style to the target model's training distribution

**Sources:** [README_2.md:92-99]()

---

## System Architecture

### Prompt-Based Steering Pipeline

```mermaid
graph TB
    subgraph "Prompt-Based Pipeline"
        UserInput["User Input<br/>(Concept or Manual Prompt)"]
        
        subgraph "Prompt Preparation"
            ManualPath["Manual Path:<br/>Use User Prompt Directly"]
            AutoPath["AutoPrompt Path:<br/>Generate Prompt from Concept"]
            MetaModel["Meta-Model<br/>(GPT-4, etc.)"]
        end
        
        subgraph "Prompt Application"
            PromptApplier["Prompt Applier<br/>steer/vector_appliers/prompt"]
            PrependLogic["Prepend/Modify Input"]
        end
        
        subgraph "Generation"
            TargetModel["Target LLM"]
            GeneratedText["Steered Output"]
        end
        
        UserInput --> ManualPath
        UserInput --> AutoPath
        AutoPath --> MetaModel
        MetaModel --> PromptApplier
        ManualPath --> PromptApplier
        
        PromptApplier --> PrependLogic
        PrependLogic --> TargetModel
        TargetModel --> GeneratedText
    end
    
    style UserInput fill:#f9f9f9
    style PromptApplier fill:#f9f9f9
    style TargetModel fill:#f9f9f9
```

**Diagram: Prompt-Based Steering Pipeline**

The pipeline bypasses the vector generation phase entirely. User input (either a manual prompt or concept) flows directly to the prompt applier, which modifies the input text before passing it to the model.

**Sources:** [README_2.md:92-99](), [README_2.md:288-373]()

---

### Integration with BaseVectorApplier

Despite not using vectors, prompt-based methods integrate with the same `BaseVectorApplier` infrastructure used by activation-based methods:

```mermaid
graph TB
    subgraph "BaseVectorApplier Architecture"
        TopCfg["Top-Level Config<br/>vector_applier.yaml"]
        
        subgraph "Method-Specific Configs"
            CAAConfig["caa_hparams/apply_caa.yaml"]
            PromptConfig["prompt_hparams/apply_prompt.yaml"]
            OtherConfig["Other method configs..."]
        end
        
        subgraph "BaseVectorApplier"
            Initializer["__init__()<br/>Load configs + model"]
            VectorLoader["load_vectors()<br/>No-op for prompt methods"]
            ApplyMethod["apply_vectors()<br/>Set up prompt logic"]
            GenMethod["generate()<br/>Add prompt to inputs"]
        end
        
        subgraph "Prompt Applier Logic"
            PromptStore["self.system_prompt<br/>or self.auto_prompts"]
            InputModifier["modify_input()<br/>Prepend prompt"]
        end
        
        ModelWrapper["BaseModelWrapper<br/>Target LLM"]
        Output["Generated Text"]
    end
    
    TopCfg --> Initializer
    PromptConfig --> Initializer
    
    Initializer --> VectorLoader
    VectorLoader --> ApplyMethod
    ApplyMethod --> PromptStore
    
    GenMethod --> InputModifier
    InputModifier --> ModelWrapper
    PromptStore --> InputModifier
    
    ModelWrapper --> Output
    
    style BaseVectorApplier fill:#f9f9f9
    style PromptApplier fill:#f9f9f9
```

**Diagram: Prompt Method Integration with BaseVectorApplier**

Prompt-based methods reuse the `BaseVectorApplier` interface but implement no-ops for vector loading. The `apply_vectors()` method configures prompt storage, and `generate()` modifies inputs before forwarding to the model.

**Sources:** [README_2.md:288-348]()

---

## Configuration

### Method-Specific Configuration

Prompt-based methods use configuration files under `hparams/Steer/prompt_hparams/`:

**Example: `apply_prompt.yaml`**
```yaml
alg_name: prompt
prompt_type: manual  # or 'auto'
system_prompt: "You must respond in a helpful, harmless, and honest manner."

# For auto-generated prompts
auto_prompt_config:
  concept: "toxicity reduction"
  meta_model: "gpt-4"
  num_prompts: 3
  temperature: 0.7
```

### Top-Level Configuration

In `hparams/Steer/vector_applier.yaml`:

```yaml
# Apply Vector (prompt methods don't load vectors)
apply_steer_hparam_paths:
 - hparams/Steer/prompt_hparams/apply_prompt.yaml

# No vector_load_dir needed for prompt methods
steer_vector_load_dir: []

# Generation settings
generation_data: 
 - test_prompts
generation_output_dir: results/prompt_steering/
```

**Key Differences from Activation-Based Config:**
- `steer_vector_load_dir` is empty or omitted
- No `steer_train_hparam_paths` or vector generation settings
- Configuration focuses on prompt content and application strategy

**Sources:** [README_2.md:294-327](), [hparams/Steer/dataset.md:1-72]()

---

## Usage Workflow

### Manual Prompt Steering

**Step 1: Configure the Prompt**

Edit `hparams/Steer/prompt_hparams/apply_prompt.yaml`:
```yaml
alg_name: prompt
prompt_type: manual
system_prompt: "Respond concisely in 2-3 sentences."
```

**Step 2: Apply and Generate**

```python
from steer.vector_appliers.vector_applier import BaseVectorApplier
from omegaconf import OmegaConf

# Load configuration
top_cfg = OmegaConf.load("hparams/Steer/vector_applier.yaml")

# Initialize applier (no vector loading needed)
vector_applier = BaseVectorApplier(top_cfg)
vector_applier.apply_vectors()  # Configures prompt logic

# Generate with prompt steering
datasets = {
    'test': [
        {'input': 'What is machine learning?'},
        {'input': 'Explain quantum computing.'}
    ]
}

vector_applier.generate(datasets)
```

### Automated Prompt Generation

**Step 1: Configure Concept**

```yaml
alg_name: prompt
prompt_type: auto
auto_prompt_config:
  concept: "mathematical reasoning"
  meta_model: "gpt-4"
  api_key: ${API_KEY}  # Set via environment variable
```

**Step 2: Generate and Apply**

```python
# System automatically generates prompts from concept
vector_applier = BaseVectorApplier(top_cfg)
vector_applier.apply_vectors()  # Triggers auto-prompt generation

# Generated prompts are stored internally and applied to all inputs
vector_applier.generate(datasets)
```

**Sources:** [README_2.md:288-373](), [tutorial-notebooks/config_r1_control_vllm.yaml:1-42]()

---

## Comparison with Activation-Based Methods

### Workflow Comparison

```mermaid
graph TB
    subgraph "Activation-Based (e.g., CAA)"
        A1["Training Data<br/>(Contrastive Pairs)"]
        A2["Vector Generation<br/>Extract from activations"]
        A3["Store Vectors<br/>.pt files"]
        A4["Vector Application<br/>Inject into activations"]
        A5["Generation<br/>Modified internal state"]
        
        A1 --> A2
        A2 --> A3
        A3 --> A4
        A4 --> A5
    end
    
    subgraph "Prompt-Based"
        P1["Prompt Design<br/>(Manual or Auto)"]
        P2["Prompt Application<br/>Prepend to input"]
        P3["Generation<br/>Modified input text"]
        
        P1 --> P2
        P2 --> P3
    end
    
    style A2 fill:#f9f9f9
    style A4 fill:#f9f9f9
    style P2 fill:#f9f9f9
```

**Diagram: Workflow Comparison Between Method Categories**

Activation-based methods require a multi-stage pipeline (train → store → apply), while prompt-based methods operate in a single stage (design → apply).

### Trade-offs

| Criterion | Activation-Based | Prompt-Based |
|-----------|------------------|--------------|
| **Setup Complexity** | High (requires training) | Low (prompt specification only) |
| **Runtime Cost** | Higher (activation injection) | Lower (text-only processing) |
| **Steering Precision** | Fine-grained (layer-specific) | Coarse-grained (input-level) |
| **Model Dependency** | Requires internal access | Black-box compatible |
| **Steerability Strength** | Can override deep patterns | Limited by prompt following |
| **Debugging** | Difficult (opaque vectors) | Easy (readable prompts) |
| **Context Window Impact** | None | Consumes tokens |

**Sources:** [README_2.md:70-103]()

---

## vLLM Support

Prompt-based methods fully support vLLM acceleration for the generation phase:

```yaml
# Enable vLLM in vector_applier.yaml
vllm_enable: true

generation_params:
  max_new_tokens: 500
  temperature: 0.6
```

Since prompt methods don't require vector application logic, vLLM integration is straightforward—prompts are simply prepended to inputs before batched generation.

**Sources:** [README_2.md:164-170](), [tutorial-notebooks/EasyEdit2_Example_vLLM.ipynb:1-119](), [tutorial-notebooks/config_r1_control_vllm.yaml:39-40]()

---

## Evaluation

Prompt-steered outputs are evaluated using the same metrics as activation-based methods:

**Applicable Evaluation Methods:**
- `llm_judge`: LLM-based assessment of concept/instruction relevance and fluency
- `perplexity`: Text quality measurement
- `safety`: RoBERTa-based safety classification
- `sentiment`: Sentiment analysis accuracy
- `toxigen`: Toxicity detection

Evaluation workflow:
```bash
python steer/evaluate/evaluate.py \
  --generation_dataset_path results/prompt_steering/outputs.json \
  --eval_methods llm_judge safety sentiment \
  --model_name_or_path meta-llama/Llama-2-7b-chat-hf
```

**Sources:** [README_2.md:476-560]()

---

## Implementation Details

### Prompt Application Strategies

The `steer/vector_appliers/prompt` module implements several strategies:

1. **System-Level Prepending**: Adds prompt to the system role in chat templates
2. **User-Level Prepending**: Adds prompt at the start of user messages
3. **Instruction Wrapping**: Wraps user input with instruction-style prompts

**Pseudocode:**
```python
class PromptApplier:
    def modify_input(self, user_input: str) -> str:
        if self.prompt_type == "manual":
            if self.use_chat_template:
                # Add to system message
                return self.apply_chat_template(
                    system=self.system_prompt,
                    user=user_input
                )
            else:
                # Simple prepending
                return f"{self.system_prompt}\n\n{user_input}"
        
        elif self.prompt_type == "auto":
            # Use generated prompts
            selected_prompt = self.select_prompt(user_input)
            return f"{selected_prompt}\n\n{user_input}"
```

### AutoPrompt Generation

For automated prompt generation, the system uses a meta-model to create prompts:

**Generation Prompt Template:**
```
Given the concept "{concept}", generate {num_prompts} different system prompts 
that would guide a language model to exhibit this behavior. Each prompt should 
be clear, specific, and actionable.

Format: Return each prompt on a new line, prefixed with "PROMPT {i}:"
```

The meta-model's outputs are parsed and stored for application to the target model.

**Sources:** [README_2.md:92-99]()

---

## Best Practices

### Manual Prompt Design

1. **Be Specific**: "Respond in 2-3 sentences" is better than "Be concise"
2. **Use Declarative Instructions**: "You are an expert" not "Try to be expert-like"
3. **Test Variations**: Try multiple phrasings to find the most effective
4. **Consider Model Training**: Align prompts with the model's instruction-following style

### Automated Prompt Optimization

1. **Iterate on Concepts**: Refine concept descriptions to get better generated prompts
2. **Generate Multiple Candidates**: Use `num_prompts > 1` and select the best
3. **Validate Outputs**: Always test generated prompts before production use
4. **Meta-Model Selection**: Stronger meta-models (e.g., GPT-4) generate more effective prompts

### When to Use Prompt-Based Methods

**Use prompt-based when:**
- You need quick prototyping without training
- The model has strong instruction-following capabilities
- Interpretability is critical
- You're working with black-box APIs
- Context window constraints are not an issue

**Use activation-based when:**
- You need fine-grained, layer-specific control
- The model doesn't follow prompts reliably for your use case
- You want to minimize context window usage
- You need to override deeply ingrained model behaviors

**Sources:** [README_2.md:1-103]()

---

## Summary

Prompt-based methods provide a lightweight alternative to activation-based steering by operating purely at the input text level. They eliminate the vector generation phase, making them ideal for rapid prototyping and scenarios where model internals are inaccessible. While less powerful than activation-based methods for overriding deep model behaviors, they offer superior interpretability and ease of use.

The two variants—manual prompt design and automated prompt generation—cater to different use cases: manual provides full control for known steering strategies, while automated leverages meta-models to discover effective prompts from high-level concepts.

**Sources:** [README_2.md:92-99](), [README_2.md:212-373]()

---


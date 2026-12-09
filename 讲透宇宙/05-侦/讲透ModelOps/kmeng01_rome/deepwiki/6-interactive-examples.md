<!-- source: DeepWiki mcp.deepwiki.com · repo kmeng01/rome · page 6 Interactive Examples · fetched 2026-11-28 -->

# Interactive Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/py/demo.py](experiments/py/demo.py)
- [notebooks/rome.ipynb](notebooks/rome.ipynb)

</details>



This page documents the interactive demonstration system for ROME and baseline model editing methods. The system provides Jupyter notebooks and demo scripts that allow hands-on experimentation with different editing algorithms, enabling users to apply model edits and observe their effects through text generation.

For detailed information about the ROME algorithm implementation, see [ROME Algorithm](#2). For evaluation methodologies and metrics, see [Evaluation Framework](#4).

## Interactive Notebook System

The primary interface for interactive experimentation is provided through the Jupyter notebook [notebooks/rome.ipynb:1-341](). This notebook supports both local execution and Google Colab environments, automatically detecting the runtime and installing appropriate dependencies.

### Environment Detection and Setup

The notebook includes automatic environment detection that handles both Colab and local setups:

```mermaid
flowchart TD
    START["Notebook Start"] --> DETECT["Environment Detection"]
    DETECT --> COLAB_CHECK{"IS_COLAB = True?"}
    COLAB_CHECK -->|Yes| COLAB_SETUP["Install Colab Dependencies<br/>Change to /content/rome<br/>Check GPU Availability"]
    COLAB_CHECK -->|No| LOCAL_SETUP["Local Environment<br/>Use Existing Installation"]
    COLAB_SETUP --> MODEL_LOAD["Load Model and Tokenizer"]
    LOCAL_SETUP --> MODEL_LOAD
    MODEL_LOAD --> DEMO_READY["Ready for Demo Execution"]
```

The environment setup process [notebooks/rome.ipynb:33-44]() automatically configures the necessary dependencies and validates GPU availability for model execution.

**Sources:** [notebooks/rome.ipynb:18-44]()

### Model Loading and Configuration

The system supports multiple model architectures with configurable memory requirements:

| Model | Parameter Count | VRAM Requirements | Recommended Use |
|-------|----------------|-------------------|-----------------|
| `gpt2-xl` | 1.5B | 8GB | Memory-constrained environments |
| `EleutherAI/gpt-j-6B` | 6B | 24GB+ | Better generalization performance |

The model loading process [notebooks/rome.ipynb:116-124]() uses HuggingFace transformers with automatic device placement and tokenizer configuration.

**Sources:** [notebooks/rome.ipynb:90-124]()

## Demo System Architecture

The interactive demo system is built around the `demo_model_editing` function in [experiments/py/demo.py:15-74](), which orchestrates the complete editing workflow:

```mermaid
flowchart TD
    DEMO_START["demo_model_editing()"] --> LOAD_ALG["load_alg(alg_name)"]
    LOAD_ALG --> GET_HPARAMS["Load Hyperparameters<br/>from hparams/ directory"]
    GET_HPARAMS --> PRE_GEN["generate_fast()<br/>Pre-update text generation"]
    PRE_GEN --> APPLY_EDIT["apply_method()<br/>Execute selected algorithm"]
    APPLY_EDIT --> POST_GEN["generate_fast()<br/>Post-update text generation"]
    POST_GEN --> COMPARE["Compare and display<br/>before/after results"]
    
    LOAD_ALG --> ALG_CLASSES["Algorithm Classes:<br/>ROMEHyperParams<br/>FTHyperParams<br/>MENDHyperParams<br/>EFKHyperParams<br/>KNHyperParams"]
    ALG_CLASSES --> APPLY_METHODS["Apply Methods:<br/>apply_rome_to_model<br/>apply_ft_to_model<br/>MendRewriteExecutor<br/>EfkRewriteExecutor<br/>apply_kn_to_model"]
```

The algorithm loading system [experiments/py/demo.py:77-138]() provides a unified interface for different editing methods while managing their specific dependencies and configurations.

**Sources:** [experiments/py/demo.py:15-74](), [experiments/py/demo.py:77-138]()

## Available Algorithms

The demo system supports multiple model editing algorithms through the `load_alg` function:

### Core ROME Implementation
- **Algorithm:** `ROME`
- **Class:** `ROMEHyperParams`
- **Method:** `apply_rome_to_model`
- **Config Path:** `hparams/ROME/`

### Fine-Tuning Baselines
- **Algorithm:** `FT` (Unconstrained Fine-Tuning)
- **Algorithm:** `FT-L` (L∞ Constrained Fine-Tuning)  
- **Algorithm:** `FT-AttnEdit` (Attention-focused Fine-Tuning)
- **Class:** `FTHyperParams`
- **Method:** `apply_ft_to_model`

### Advanced Baselines
- **Algorithm:** `MEND` / `MEND-CF` / `MEND-zsRE`
- **Class:** `MENDHyperParams`
- **Method:** `MendRewriteExecutor().apply_to_model`

- **Algorithm:** `KE` / `KE-CF` (Knowledge Editor)
- **Class:** `EFKHyperParams`
- **Method:** `EfkRewriteExecutor().apply_to_model`

- **Algorithm:** `KN` (Knowledge Neurons)
- **Class:** `KNHyperParams`
- **Method:** `apply_kn_to_model`

The algorithm selection is configured through the `ALG_NAME` variable [notebooks/rome.ipynb:187](), with hyperparameters automatically loaded from the corresponding configuration files.

**Sources:** [experiments/py/demo.py:88-138](), [notebooks/rome.ipynb:164-188]()

## Request Format and Execution Workflow

### Edit Request Structure

Model editing requests follow a standardized format [notebooks/rome.ipynb:141-147]():

```mermaid
graph LR
    REQUEST["request = [{}]"] --> PROMPT["prompt: '{} was the founder of'"]
    REQUEST --> SUBJECT["subject: 'Steve Jobs'"]
    REQUEST --> TARGET["target_new: {'str': 'Microsoft'}"]
    
    PROMPT --> FORMATTED["Formatted: 'Steve Jobs was the founder of'"]
    TARGET --> EXPECTED["Expected Output: 'Microsoft'"]
```

The request structure supports template-based prompts where `{}` is replaced with the subject entity, enabling flexible fact specification.

### Generation Prompts for Evaluation

The system uses multiple generation prompts [notebooks/rome.ipynb:149-155]() to assess model behavior changes:

- Direct prompts testing the specific edit
- Related prompts testing generalization
- Context-dependent prompts testing specificity

### Execution and State Management

The demo execution includes automatic model state restoration [notebooks/rome.ipynb:199-218]():

```mermaid
sequenceDiagram
    participant N as Notebook Cell
    participant D as demo_model_editing
    participant M as Model
    participant W as orig_weights
    
    N->>N: Try to restore orig_weights
    N->>D: demo_model_editing(model, tok, request, prompts, ALG_NAME)
    D->>M: Apply selected algorithm
    D->>W: Store original weights
    D->>N: Return (model_new, orig_weights)
    N->>N: Store orig_weights for next run
```

This design allows multiple experiments in sequence while maintaining the ability to restore the original model state.

**Sources:** [notebooks/rome.ipynb:141-155](), [notebooks/rome.ipynb:199-218]()

## Interactive Text Generation

After model editing, the notebook provides interactive text generation through `generate_interactive` [notebooks/rome.ipynb:248]():

- **Max Output Length:** Configurable (default 100 tokens)
- **Logit Lens:** Optional visualization of internal predictions
- **Real-time Input:** Accepts arbitrary prompts for testing

The generation system allows free-form exploration of the edited model's behavior beyond the predefined test prompts.

**Sources:** [notebooks/rome.ipynb:240-249]()

## Example Scenarios

The notebook includes multiple pre-configured example scenarios:

### Technology Founder Example
- **Subject:** Steve Jobs
- **Edit:** Founder of Microsoft (instead of Apple)
- **Test Prompts:** Product preferences, company associations, accomplishments

### Sports Figure Example  
- **Subject:** LeBron James
- **Edit:** Plays football (instead of basketball)
- **Test Prompts:** Team affiliations, skills, sport-specific attributes

### Product Attribution Example
- **Subject:** Mario Kart
- **Edit:** Developed by Apple (instead of Nintendo)
- **Test Prompts:** Company attribution, product context

Each scenario demonstrates different aspects of model editing: factual knowledge, attribute modification, and domain transfer.

**Sources:** [notebooks/rome.ipynb:266-307]()

## Result Display and Analysis

The demo system provides structured comparison output through `print_loud` formatting [experiments/py/demo.py:141-165]() and side-by-side text comparison [experiments/py/demo.py:59-73]():

```mermaid
flowchart LR
    RESULTS["Demo Results"] --> BEFORE["[Pre-ROME]: Original model output"]
    RESULTS --> AFTER["[Post-ROME]: Edited model output"]
    RESULTS --> PROMPT["[Prompt]: Input text"]
    
    BEFORE --> ANALYSIS["Difference Analysis"]
    AFTER --> ANALYSIS
    ANALYSIS --> SUMMARY["Formatted Summary Display"]
```

The output format enables quick assessment of editing effectiveness by highlighting changes in model behavior across multiple test contexts.

**Sources:** [experiments/py/demo.py:59-73](), [experiments/py/demo.py:141-165]()

---


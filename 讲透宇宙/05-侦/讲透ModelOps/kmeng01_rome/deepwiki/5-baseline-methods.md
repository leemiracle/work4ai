<!-- source: DeepWiki mcp.deepwiki.com · repo kmeng01/rome · page 5 Baseline Methods · fetched 2026-11-28 -->

# Baseline Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [baselines/ft/ft_main.py](baselines/ft/ft_main.py)
- [baselines/mend/efk_main.py](baselines/mend/efk_main.py)
- [baselines/mend/mend_main.py](baselines/mend/mend_main.py)

</details>



This page documents the baseline model editing methods implemented in the ROME repository for comparison with the core ROME algorithm. These methods provide alternative approaches to knowledge editing and serve as benchmarks for evaluating ROME's performance.

For information about the core ROME algorithm, see [ROME Algorithm](#2). For evaluation frameworks that compare these methods, see [Evaluation Framework](#4).

## Overview

The baseline methods implement different approaches to model editing, each with distinct theoretical foundations and practical trade-offs. All baseline methods follow a common interface pattern that enables systematic comparison within the evaluation framework.

### Baseline Methods Architecture

```mermaid
graph TB
    subgraph "Baseline Methods Interface"
        FT_MAIN[apply_ft_to_model]
        MEND_EXEC[MendRewriteExecutor]
        EFK_EXEC[EfkRewriteExecutor]
        KN_EXEC["KnowledgeNeuronsExecutor"]
    end
    
    subgraph "Fine-Tuning Implementation"
        FT_EXECUTE[execute_ft]
        FT_OPTIMIZER["Adam Optimizer"]
        FT_WEIGHTS["Target Weights"]
        FT_LOSS["Cross-Entropy Loss"]
        
        FT_MAIN --> FT_EXECUTE
        FT_EXECUTE --> FT_OPTIMIZER
        FT_EXECUTE --> FT_WEIGHTS
        FT_EXECUTE --> FT_LOSS
    end
    
    subgraph "MEND Implementation"
        MEND_INIT[init_model]
        MEND_ALG["MEND Algorithm"]
        MEND_WEIGHTS["Pre-trained Weights"]
        MEND_FACTORS["U/V Factors"]
        
        MEND_EXEC --> MEND_INIT
        MEND_INIT --> MEND_ALG
        MEND_INIT --> MEND_WEIGHTS
        MEND_ALG --> MEND_FACTORS
    end
    
    subgraph "EFK Implementation"
        EFK_INIT[init_model]
        EFK_ALG["EFK Algorithm"]
        EFK_WEIGHTS["Pre-trained Weights"]
        EFK_EDIT["Direct Model Edit"]
        
        EFK_EXEC --> EFK_INIT
        EFK_INIT --> EFK_ALG
        EFK_INIT --> EFK_WEIGHTS
        EFK_ALG --> EFK_EDIT
    end
    
    subgraph "Common Resources"
        REMOTE_WEIGHTS["Remote Weight Downloads"]
        HYDRA_CONFIG["Hydra Configuration"]
        TOKENIZER_SETUP["Tokenizer Setup"]
        
        MEND_WEIGHTS --> REMOTE_WEIGHTS
        EFK_WEIGHTS --> REMOTE_WEIGHTS
        MEND_INIT --> HYDRA_CONFIG
        EFK_INIT --> HYDRA_CONFIG
        MEND_INIT --> TOKENIZER_SETUP
        EFK_INIT --> TOKENIZER_SETUP
    end
```

Sources: [baselines/ft/ft_main.py:12-44](), [baselines/mend/mend_main.py:15-173](), [baselines/mend/efk_main.py:15-129]()

## Fine-Tuning Baseline

The fine-tuning baseline implements traditional gradient-based optimization to modify model weights directly. This approach serves as a straightforward comparison point for more sophisticated editing methods.

### Fine-Tuning Implementation

```mermaid
graph LR
    subgraph "Input Processing"
        REQUESTS["List[Dict] requests"]
        TEXTS["Formatted prompts"]
        TARGETS["Target strings"]
        
        REQUESTS --> TEXTS
        REQUESTS --> TARGETS
    end
    
    subgraph "Weight Selection"
        HPARAMS_LAYERS["hparams.layers"]
        REWRITE_MODULE["hparams.rewrite_module_tmp"]
        TARGET_WEIGHTS["Selected weights"]
        WEIGHTS_COPY["Original weights backup"]
        
        HPARAMS_LAYERS --> TARGET_WEIGHTS
        REWRITE_MODULE --> TARGET_WEIGHTS
        TARGET_WEIGHTS --> WEIGHTS_COPY
    end
    
    subgraph "Optimization Loop"
        ADAM_OPT["Adam optimizer"]
        BATCH_PROC["Batch processing"]
        LOG_SOFTMAX["Log softmax loss"]
        GRADIENT_STEP["Gradient update"]
        NORM_CONSTRAINT["Optional norm constraint"]
        
        ADAM_OPT --> BATCH_PROC
        BATCH_PROC --> LOG_SOFTMAX
        LOG_SOFTMAX --> GRADIENT_STEP
        GRADIENT_STEP --> NORM_CONSTRAINT
        NORM_CONSTRAINT --> BATCH_PROC
    end
    
    subgraph "Output"
        DELTAS["Weight deltas"]
        WEIGHT_RESTORE["Weight restoration"]
        
        GRADIENT_STEP --> DELTAS
        WEIGHTS_COPY --> WEIGHT_RESTORE
    end
    
    TEXTS --> BATCH_PROC
    TARGETS --> LOG_SOFTMAX
    TARGET_WEIGHTS --> ADAM_OPT
```

The fine-tuning implementation uses the `execute_ft()` function which performs iterative optimization:

| Component | Function | Purpose |
|-----------|----------|---------|
| Weight Selection | [baselines/ft/ft_main.py:71-79]() | Identifies target parameters using layer specifications |
| Optimization | [baselines/ft/ft_main.py:86-90]() | Adam optimizer with learning rate and weight decay |
| Loss Computation | [baselines/ft/ft_main.py:114-120]() | Cross-entropy loss on target tokens |
| Constraint Application | [baselines/ft/ft_main.py:128-134]() | Optional norm constraints on weight changes |

Sources: [baselines/ft/ft_main.py:47-151]()

## MEND (Model Editor Networks with Gradient Decomposition)

MEND uses a learned meta-network to predict optimal weight updates for knowledge editing. The `MendRewriteExecutor` class manages the MEND model lifecycle and applies edits through learned rank-1 updates.

### MEND Execution Flow

```mermaid
graph TD
    subgraph "Initialization Phase"
        INIT_CHECK["is_init flag check"]
        MODEL_DOWNLOAD["Download pre-trained weights"]
        HYDRA_CONFIG["Hydra configuration setup"]
        MEND_LOAD["Load MEND algorithm"]
        
        INIT_CHECK --> MODEL_DOWNLOAD
        MODEL_DOWNLOAD --> HYDRA_CONFIG
        HYDRA_CONFIG --> MEND_LOAD
    end
    
    subgraph "Request Processing"
        INPUT_PREP["Prepare input/output pairs"]
        TOKENIZATION["Tokenize sentences and targets"]
        LABEL_PREP["Prepare training labels"]
        
        INPUT_PREP --> TOKENIZATION
        TOKENIZATION --> LABEL_PREP
    end
    
    subgraph "MEND Algorithm"
        EDIT_INNER["edit_inner dict preparation"]
        COND_DICT["Condition dict preparation"]
        ALG_EDIT["self.alg.edit() call"]
        FACTORS_EXTRACT["Extract u/v factors"]
        
        LABEL_PREP --> EDIT_INNER
        TOKENIZATION --> COND_DICT
        EDIT_INNER --> ALG_EDIT
        COND_DICT --> ALG_EDIT
        ALG_EDIT --> FACTORS_EXTRACT
    end
    
    subgraph "Weight Update"
        TORCH_FACTORS["Convert to torch tensors"]
        RANK_ONE_UPDATE["Compute rank-1 updates"]
        LEARNING_RATES["Apply edit learning rates"]
        PARAM_UPDATE["Update model parameters"]
        
        FACTORS_EXTRACT --> TORCH_FACTORS
        TORCH_FACTORS --> RANK_ONE_UPDATE
        RANK_ONE_UPDATE --> LEARNING_RATES
        LEARNING_RATES --> PARAM_UPDATE
    end
```

The MEND method requires specific model configurations and handles different model architectures (GPT-2 vs GPT-J) with different rank-1 update orientations:

```python
# GPT-2 style update
delta = torch_factors[uname].t() @ torch_factors[vname]

# GPT-J style update  
delta = torch_factors[vname].t() @ torch_factors[uname]
```

Sources: [baselines/mend/mend_main.py:21-74](), [baselines/mend/mend_main.py:80-173]()

## Knowledge Editor (EFK)

The EFK (Editing Factual Knowledge) method uses a trained editor network to perform direct model edits. The `EfkRewriteExecutor` class provides a similar interface to MEND but with different underlying mechanics.

### EFK Processing Pipeline

```mermaid
graph LR
    subgraph "Model Setup"
        EFK_INIT["init_model()"]
        WEIGHT_DOWNLOAD["Download EFK weights"]
        CONFIG_SETUP["Hydra config setup"]
        EFK_LOAD["Load EFK algorithm"]
        
        EFK_INIT --> WEIGHT_DOWNLOAD
        WEIGHT_DOWNLOAD --> CONFIG_SETUP
        CONFIG_SETUP --> EFK_LOAD
    end
    
    subgraph "Request Processing"
        REQ_LOOP["Process each request"]
        TARGET_PREP["Prepare target string"]
        SENTENCE_FORM["Format full sentence"]
        TOKEN_PREP["Tokenize and prepare tensors"]
        
        REQ_LOOP --> TARGET_PREP
        TARGET_PREP --> SENTENCE_FORM
        SENTENCE_FORM --> TOKEN_PREP
    end
    
    subgraph "EFK Editing"
        EDIT_DICT["edit_inner dict"]
        COND_DICT["cond dict"]
        ALG_EDIT["alg.edit() call"]
        MODEL_UPDATE["Direct model update"]
        
        TOKEN_PREP --> EDIT_DICT
        TOKEN_PREP --> COND_DICT
        EDIT_DICT --> ALG_EDIT
        COND_DICT --> ALG_EDIT
        ALG_EDIT --> MODEL_UPDATE
    end
```

Key differences in EFK implementation:
- Processes requests sequentially rather than in batches
- Performs direct model editing without explicit factor computation
- Reinitializes model for each request to ensure clean state

Sources: [baselines/mend/efk_main.py:21-64](), [baselines/mend/efk_main.py:70-129]()

## Common Interface Patterns

All baseline methods implement a consistent interface that enables seamless integration with the evaluation framework:

### Shared Interface Structure

```mermaid
graph TB
    subgraph "Interface Contract"
        APPLY_METHOD["apply_to_model()"]
        MODEL_PARAM["model: AutoModelForCausalLM"]
        TOK_PARAM["tok: AutoTokenizer"]
        REQUESTS_PARAM["requests: List[Dict]"]
        HPARAMS_PARAM["hparams: HyperParams"]
        
        APPLY_METHOD --> MODEL_PARAM
        APPLY_METHOD --> TOK_PARAM
        APPLY_METHOD --> REQUESTS_PARAM
        APPLY_METHOD --> HPARAMS_PARAM
    end
    
    subgraph "Common Parameters"
        COPY_FLAG["copy: bool = False"]
        RETURN_WEIGHTS["return_orig_weights: bool = False"]
        KWARGS["**kwargs"]
        
        APPLY_METHOD --> COPY_FLAG
        APPLY_METHOD --> RETURN_WEIGHTS
        APPLY_METHOD --> KWARGS
    end
    
    subgraph "Return Values"
        EDITED_MODEL["Edited model"]
        WEIGHT_DICT["weights_copy: Dict"]
        RETURN_TUPLE["Tuple[Model, Dict]"]
        
        EDITED_MODEL --> RETURN_TUPLE
        WEIGHT_DICT --> RETURN_TUPLE
    end
```

| Method | Class/Function | Key Features |
|--------|----------------|--------------|
| Fine-Tuning | `apply_ft_to_model()` | Direct optimization, configurable constraints |
| MEND | `MendRewriteExecutor.apply_to_model()` | Learned meta-updates, rank-1 factors |
| EFK | `EfkRewriteExecutor.apply_to_model()` | Direct editing, sequential processing |

Sources: [baselines/ft/ft_main.py:12-44](), [baselines/mend/mend_main.py:80-173](), [baselines/mend/efk_main.py:70-129]()

## Remote Model Management

MEND and EFK both utilize pre-trained models downloaded from remote storage, managed through a consistent pattern:

```python
# Pattern used by both MEND and EFK
remote_url = f"{REMOTE_ROOT_URL}/data/weights/{model_filename}"
torch.hub.download_url_to_file(remote_url, f"{model_dir}/{model_filename}")
```

The download mechanism ensures models are cached locally and only downloaded when missing, enabling efficient repeated experiments.

Sources: [baselines/mend/mend_main.py:36-38](), [baselines/mend/efk_main.py:32-35]()

---


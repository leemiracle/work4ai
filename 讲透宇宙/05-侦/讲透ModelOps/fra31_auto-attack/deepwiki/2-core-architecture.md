<!-- source: DeepWiki mcp.deepwiki.com · repo fra31/auto-attack · page 2 Core Architecture · fetched 2026-11-28 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoattack/autoattack.py](autoattack/autoattack.py)

</details>



This document explains the central architecture of AutoAttack, focusing on the `AutoAttack` class and how it orchestrates the entire adversarial robustness evaluation process. It covers the framework adaptation patterns, attack coordination mechanisms, and integration with supporting systems like state management and defense validation.

For detailed information about individual attack algorithms, see [Attack Algorithms](#3). For framework-specific integration details, see [Framework Integration](#4). For defense validation mechanisms, see [Defense Validation System](#5).

## AutoAttack Class Overview

The `AutoAttack` class serves as the central orchestrator for all adversarial robustness evaluations. It abstracts away the complexity of managing multiple attack algorithms, framework differences, and evaluation state while providing a unified interface for users.

```mermaid
graph TD
    subgraph "AutoAttack Class Core"
        AA[AutoAttack]
        INIT["__init__()"]
        EVAL["run_standard_evaluation()"]
        LOGITS["get_logits()"]
        VERSION["set_version()"]
    end
    
    subgraph "Attack Instances"
        APGD["self.apgd<br/>APGDAttack"]
        APGD_T["self.apgd_targeted<br/>APGDAttack_targeted"]
        FAB["self.fab<br/>FABAttack_PT/TF"]
        SQUARE["self.square<br/>SquareAttack"]
    end
    
    subgraph "Supporting Systems"
        STATE["EvaluationState<br/>state.py"]
        CHECKS["checks module<br/>Defense validation"]
        LOGGER["Logger<br/>other_utils.py"]
    end
    
    AA --> INIT
    AA --> EVAL
    AA --> LOGITS
    AA --> VERSION
    
    INIT --> APGD
    INIT --> APGD_T
    INIT --> FAB
    INIT --> SQUARE
    
    EVAL --> STATE
    EVAL --> CHECKS
    EVAL --> LOGGER
    
    EVAL --> APGD
    EVAL --> APGD_T
    EVAL --> FAB
    EVAL --> SQUARE
```

**Sources:** [autoattack/autoattack.py:12-71]()

## Framework Adaptation Architecture

The `AutoAttack` class implements a framework adaptation pattern that allows it to work seamlessly with both PyTorch and TensorFlow models. The adaptation is controlled by the `is_tf_model` parameter and affects both attack instantiation and model interaction.

```mermaid
graph LR
    subgraph "Model Input"
        PT_MODEL["PyTorch Model<br/>torch.nn.Module"]
        TF_MODEL["TensorFlow Model<br/>ModelAdapter"]
    end
    
    subgraph "AutoAttack Initialization"
        INIT_CHECK{"is_tf_model?"}
        PT_PATH["PyTorch Path"]
        TF_PATH["TensorFlow Path"]
    end
    
    subgraph "Attack Instantiation"
        PT_ATTACKS["PyTorch Attacks<br/>fab_pt.FABAttack_PT<br/>direct model access"]
        TF_ATTACKS["TensorFlow Attacks<br/>fab_tf.FABAttack_TF<br/>model.predict()"]
    end
    
    subgraph "Model Interface"
        GET_LOGITS["get_logits()<br/>Unified interface"]
    end
    
    PT_MODEL --> INIT_CHECK
    TF_MODEL --> INIT_CHECK
    
    INIT_CHECK -->|False| PT_PATH
    INIT_CHECK -->|True| TF_PATH
    
    PT_PATH --> PT_ATTACKS
    TF_PATH --> TF_ATTACKS
    
    PT_ATTACKS --> GET_LOGITS
    TF_ATTACKS --> GET_LOGITS
```

The framework adaptation involves several key differences:

| Aspect | PyTorch Implementation | TensorFlow Implementation |
|--------|----------------------|---------------------------|
| Model Interface | Direct call: `self.model(x)` | Adapter call: `self.model.predict(x)` |
| FAB Attack | `fab_pt.FABAttack_PT` | `fab_tf.FABAttack_TF` |
| Square Attack | `SquareAttack(self.model, ...)` | `SquareAttack(self.model.predict, ...)` |
| APGD Configuration | `is_tf_model=False` | `is_tf_model=True` |

**Sources:** [autoattack/autoattack.py:31-67](), [autoattack/autoattack.py:72-76]()

## Attack Coordination System

The `AutoAttack` class coordinates multiple attack algorithms through a version-based configuration system and sequential execution pipeline. Each version defines a specific set of attacks with predetermined parameters.

```mermaid
graph TD
    subgraph "Version Configuration"
        STANDARD["version='standard'<br/>['apgd-ce', 'apgd-t', 'fab-t', 'square']"]
        PLUS["version='plus'<br/>['apgd-ce', 'apgd-dlr', 'fab', 'square', 'apgd-t', 'fab-t']"]
        RAND["version='rand'<br/>['apgd-ce', 'apgd-dlr']<br/>EoT enabled"]
        CUSTOM["version='custom'<br/>User-defined attacks_to_run"]
    end
    
    subgraph "Attack Execution Pipeline"
        ROBUST_FLAGS["robust_flags tensor<br/>Track remaining samples"]
        SEQ_EXEC["Sequential Attack Execution"]
        BATCH_PROC["Batch Processing<br/>Only robust samples"]
    end
    
    subgraph "Attack Methods"
        APGD_CE["apgd-ce<br/>Cross-entropy loss"]
        APGD_DLR["apgd-dlr<br/>DLR loss"]
        APGD_T["apgd-t<br/>Targeted attack"]
        FAB_UNTARGETED["fab<br/>Untargeted boundary"]
        FAB_T["fab-t<br/>Targeted boundary"]
        SQUARE_ATK["square<br/>Query-based"]
    end
    
    STANDARD --> SEQ_EXEC
    PLUS --> SEQ_EXEC
    RAND --> SEQ_EXEC
    CUSTOM --> SEQ_EXEC
    
    SEQ_EXEC --> ROBUST_FLAGS
    ROBUST_FLAGS --> BATCH_PROC
    
    BATCH_PROC --> APGD_CE
    BATCH_PROC --> APGD_DLR
    BATCH_PROC --> APGD_T
    BATCH_PROC --> FAB_UNTARGETED
    BATCH_PROC --> FAB_T
    BATCH_PROC --> SQUARE_ATK
```

**Sources:** [autoattack/autoattack.py:302-338](), [autoattack/autoattack.py:155-240]()

## State Management Integration

The `AutoAttack` class integrates with the `EvaluationState` system to enable resumable evaluations and persistent tracking of attack progress. This allows long-running evaluations to be interrupted and resumed without losing progress.

```mermaid
graph TD
    subgraph "State Initialization"
        CHECK_PATH{"state_path exists?"}
        RESTORE["EvaluationState.from_disk()"]
        CREATE["EvaluationState(attacks_to_run)"]
    end
    
    subgraph "State Management"
        VALIDATE["Validate attack compatibility"]
        ROBUST_FLAGS["robust_flags tensor"]
        CLEAN_ACC["clean_accuracy tracking"]
        RUN_ATTACKS["run_attacks set"]
    end
    
    subgraph "State Persistence"
        TO_DISK["state.to_disk()"]
        AUTO_SAVE["Automatic saves after each attack"]
        FORCE_SAVE["state.to_disk(force=True)"]
    end
    
    CHECK_PATH -->|Yes| RESTORE
    CHECK_PATH -->|No| CREATE
    
    RESTORE --> VALIDATE
    CREATE --> VALIDATE
    
    VALIDATE --> ROBUST_FLAGS
    VALIDATE --> CLEAN_ACC
    VALIDATE --> RUN_ATTACKS
    
    ROBUST_FLAGS --> TO_DISK
    CLEAN_ACC --> TO_DISK
    RUN_ATTACKS --> AUTO_SAVE
    
    AUTO_SAVE --> FORCE_SAVE
```

**Sources:** [autoattack/autoattack.py:87-101](), [autoattack/autoattack.py:235-244]()

## Evaluation Pipeline Flow

The main evaluation pipeline in `run_standard_evaluation()` implements a comprehensive robustness assessment workflow that includes defense validation, sequential attack execution, and result tracking.

```mermaid
flowchart TD
    START["run_standard_evaluation()"]
    
    subgraph "Pre-execution Phase"
        STATE_MGMT["State Management<br/>Load or create EvaluationState"]
        DEFENSE_CHECKS["Defense Validation<br/>check_randomized()<br/>check_range_output()<br/>check_dynamic()"]
        CLEAN_ACC["Clean Accuracy<br/>Calculate initial accuracy"]
    end
    
    subgraph "Attack Execution Phase"
        ATTACK_LOOP["Attack Loop<br/>For each attack in attacks_to_run"]
        ROBUST_CHECK{"Any robust<br/>samples left?"}
        BATCH_ATTACK["Batch Attack Execution<br/>Only on robust samples"]
        UPDATE_FLAGS["Update robust_flags<br/>Mark successful attacks"]
    end
    
    subgraph "Post-execution Phase"
        FINAL_CHECKS["Final Validation<br/>check_square_sr()"]
        PERTURBATION_CHECK["Perturbation Validation<br/>Verify norm constraints"]
        RESULTS["Return adversarial examples"]
    end
    
    START --> STATE_MGMT
    STATE_MGMT --> DEFENSE_CHECKS
    DEFENSE_CHECKS --> CLEAN_ACC
    CLEAN_ACC --> ATTACK_LOOP
    
    ATTACK_LOOP --> ROBUST_CHECK
    ROBUST_CHECK -->|Yes| BATCH_ATTACK
    ROBUST_CHECK -->|No| FINAL_CHECKS
    BATCH_ATTACK --> UPDATE_FLAGS
    UPDATE_FLAGS --> ATTACK_LOOP
    
    FINAL_CHECKS --> PERTURBATION_CHECK
    PERTURBATION_CHECK --> RESULTS
```

The evaluation pipeline processes attacks sequentially, with each attack only targeting samples that remain robust after previous attacks. This design ensures efficiency while maintaining comprehensive coverage.

**Sources:** [autoattack/autoattack.py:81-260](), [autoattack/autoattack.py:183-243]()

## Attack Parameter Configuration

The `AutoAttack` class manages different parameter configurations for each attack based on the selected version and norm constraint. This configuration system ensures optimal performance for different evaluation scenarios.

| Attack | Standard Version | Plus Version | Rand Version |
|--------|-----------------|--------------|--------------|
| `apgd-ce` | 1 restart | 5 restarts | 1 restart, 20 EoT |
| `apgd-dlr` | Not included | 5 restarts | 1 restart, 20 EoT |
| `apgd-t` | 1 restart, 9 targets | 1 restart, 9 targets | Not included |
| `fab` | Not included | 5 restarts | Not included |
| `fab-t` | 1 restart, 9 targets | 5 restarts, 9 targets | Not included |
| `square` | 5000 queries | 5000 queries | Not included |

**Sources:** [autoattack/autoattack.py:306-337]()

---


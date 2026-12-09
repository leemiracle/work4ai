<!-- source: DeepWiki mcp.deepwiki.com · repo fra31/auto-attack · page 3 Attack Algorithms · fetched 2026-11-28 -->

# Attack Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoattack/autopgd_base.py](autoattack/autopgd_base.py)
- [autoattack/fab_base.py](autoattack/fab_base.py)
- [autoattack/square.py](autoattack/square.py)

</details>



This document provides a comprehensive overview of the adversarial attack algorithms implemented in AutoAttack. These algorithms form the core components that generate adversarial examples to evaluate model robustness. 

The three main attack algorithms are APGD (Auto Projected Gradient Descent), FAB (Fast Adaptive Boundary), and Square Attack. Each implements different optimization strategies and supports multiple Lp-norm constraints. For information about how these attacks are orchestrated together, see [Attack Orchestration](#2.2). For framework-specific implementations, see [Framework Integration](#4).

## Algorithm Overview

AutoAttack implements three distinct adversarial attack strategies, each targeting different aspects of model vulnerability and using different optimization approaches.

```mermaid
graph TD
    subgraph "Attack Algorithm Types"
        GB["Gradient-Based Attacks<br/>White-box optimization"]
        QB["Query-Based Attacks<br/>Black-box optimization"]
        BB["Boundary-Based Attacks<br/>Geometric optimization"]
    end
    
    subgraph "APGD Implementation"
        APGD_BASE["APGDAttack<br/>autopgd_base.py"]
        APGD_TARGET["APGDAttack_targeted<br/>autopgd_base.py"]
        APGD_CE["Cross-entropy loss"]
        APGD_DLR["DLR loss"]
    end
    
    subgraph "FAB Implementation"
        FAB_BASE["FABAttack<br/>fab_base.py"]
        FAB_PROJ["Boundary projections<br/>fab_projections.py"]
    end
    
    subgraph "Square Implementation"
        SQUARE_BASE["SquareAttack<br/>square.py"]
        SQUARE_MARGIN["Margin loss"]
        SQUARE_CE["Cross-entropy loss"]
    end
    
    GB --> APGD_BASE
    GB --> APGD_TARGET
    BB --> FAB_BASE
    QB --> SQUARE_BASE
    
    APGD_BASE --> APGD_CE
    APGD_BASE --> APGD_DLR
    APGD_TARGET --> APGD_DLR
    
    FAB_BASE --> FAB_PROJ
    
    SQUARE_BASE --> SQUARE_MARGIN
    SQUARE_BASE --> SQUARE_CE
```

Sources: [autoattack/autopgd_base.py:89-148](), [autoattack/fab_base.py:23-66](), [autoattack/square.py:20-66]()

## Norm Support and Loss Functions

All three algorithms support multiple Lp-norm constraints and various loss functions, providing comprehensive coverage of different threat models.

| Algorithm | L∞ | L2 | L1 | Cross-Entropy | DLR | Margin | Targeted |
|-----------|----|----|----|--------------|----|--------|----------|
| APGD      | ✓  | ✓  | ✓  | ✓           | ✓  | ✗      | ✓        |
| FAB       | ✓  | ✓  | ✓  | ✗           | ✗  | ✗      | ✓        |
| Square    | ✓  | ✓  | ✓  | ✓           | ✗  | ✓      | ✓        |

Sources: [autoattack/autopgd_base.py:149](), [autoattack/fab_base.py:54](), [autoattack/square.py:89-91]()

## APGD (Auto Projected Gradient Descent)

APGD is a gradient-based attack that uses projected gradient descent with adaptive step size scheduling and momentum. It represents the most sophisticated gradient-based component of AutoAttack.

### Core Implementation Structure

```mermaid
graph TD
    subgraph "APGDAttack Class Structure"
        INIT["__init__()<br/>Configuration setup"]
        PERTURB["perturb()<br/>Main attack interface"]
        SINGLE_RUN["attack_single_run()<br/>Core optimization loop"]
        HYPERPARAM["init_hyperparam()<br/>Parameter initialization"]
    end
    
    subgraph "Loss Functions"
        CE_LOSS["Cross-entropy loss<br/>Standard classification"]
        DLR_LOSS["dlr_loss()<br/>Difference of Logits Ratio"]
        TARGETED_LOSS["dlr_loss_targeted()<br/>Targeted variant"]
    end
    
    subgraph "Projection Operations"
        LINF_PROJ["L∞ projection<br/>Element-wise clipping"]
        L2_PROJ["L2 projection<br/>Sphere projection"]
        L1_PROJ["L1_projection()<br/>Complex optimization"]
    end
    
    subgraph "Adaptive Mechanisms"
        STEP_SIZE["Step size adaptation<br/>Oscillation detection"]
        CHECKPOINT["Checkpoint system<br/>Progress tracking"]
        RESTART["Multiple restarts<br/>Random initialization"]
    end
    
    INIT --> PERTURB
    PERTURB --> SINGLE_RUN
    SINGLE_RUN --> HYPERPARAM
    
    SINGLE_RUN --> CE_LOSS
    SINGLE_RUN --> DLR_LOSS
    SINGLE_RUN --> TARGETED_LOSS
    
    SINGLE_RUN --> LINF_PROJ
    SINGLE_RUN --> L2_PROJ
    SINGLE_RUN --> L1_PROJ
    
    SINGLE_RUN --> STEP_SIZE
    SINGLE_RUN --> CHECKPOINT
    SINGLE_RUN --> RESTART
```

Sources: [autoattack/autopgd_base.py:89-148](), [autoattack/autopgd_base.py:201-443](), [autoattack/autopgd_base.py:445-540]()

### Optimization Loop Details

The APGD optimization process involves sophisticated gradient computation, step size adaptation, and projection operations:

```mermaid
flowchart TD
    START["Initialize x_adv<br/>Random or custom start"]
    GRAD_COMP["Gradient Computation<br/>EoT averaging"]
    STEP["Gradient Step<br/>Momentum integration"]
    PROJ["Norm Projection<br/>L∞/L2/L1 constraints"]
    EVAL["Model Evaluation<br/>Loss and accuracy"]
    CHECK["Checkpoint Check<br/>Oscillation detection"]
    ADAPT["Step Size Adaptation<br/>Reduce if oscillating"]
    
    START --> GRAD_COMP
    GRAD_COMP --> STEP
    STEP --> PROJ
    PROJ --> EVAL
    EVAL --> CHECK
    CHECK -->|"Oscillation detected"| ADAPT
    CHECK -->|"Continue"| GRAD_COMP
    ADAPT --> GRAD_COMP
    
    EVAL -->|"Attack successful"| END["Return adversarial example"]
    CHECK -->|"Max iterations"| END
```

Sources: [autoattack/autopgd_base.py:264-443](), [autoattack/autopgd_base.py:166-171](), [autoattack/autopgd_base.py:405-438]()

### Targeted Attack Variant

The `APGDAttack_targeted` class extends the base APGD implementation to support targeted attacks using the DLR loss function:

- **Class**: `APGDAttack_targeted` [autoattack/autopgd_base.py:566-687]()
- **Target Selection**: Sorts model outputs and selects the k-th largest class [autoattack/autopgd_base.py:668]()
- **Loss Function**: Uses `dlr_loss_targeted()` for optimization [autoattack/autopgd_base.py:595-600]()
- **Multiple Targets**: Iterates through different target classes to maximize success rate [autoattack/autopgd_base.py:655-686]()

Sources: [autoattack/autopgd_base.py:566-687]()

## FAB (Fast Adaptive Boundary)

FAB is a boundary-based attack that finds adversarial examples by moving towards the decision boundary using geometric optimization principles.

### Core Algorithm Structure

```mermaid
graph TD
    subgraph "FABAttack Implementation"
        FAB_INIT["__init__()<br/>Parameter configuration"]
        FAB_PERTURB["perturb()<br/>Main attack loop"]
        FAB_SINGLE["attack_single_run()<br/>Single optimization run"]
    end
    
    subgraph "Virtual Methods"
        PREDICT["_predict_fn()<br/>Abstract model interface"]
        GET_LABEL["_get_predicted_label()<br/>Abstract labeling"]
        GRAD_BATCH["get_diff_logits_grads_batch()<br/>Abstract gradient computation"]
        GRAD_TARGET["get_diff_logits_grads_batch_targeted()<br/>Abstract targeted gradients"]
    end
    
    subgraph "Geometric Operations"
        PROJ_LINF["projection_linf()<br/>L∞ ball projection"]
        PROJ_L2["projection_l2()<br/>L2 ball projection"]
        PROJ_L1["projection_l1()<br/>L1 ball projection"]
    end
    
    subgraph "Boundary Search"
        DISTANCE["Distance computation<br/>df / ||dg||"]
        DIRECTION["Direction finding<br/>Hyperplane optimization"]
        STEP["Boundary step<br/>Alpha interpolation"]
    end
    
    FAB_INIT --> FAB_PERTURB
    FAB_PERTURB --> FAB_SINGLE
    FAB_SINGLE --> PREDICT
    FAB_SINGLE --> GET_LABEL
    FAB_SINGLE --> GRAD_BATCH
    FAB_SINGLE --> GRAD_TARGET
    
    FAB_SINGLE --> PROJ_LINF
    FAB_SINGLE --> PROJ_L2
    FAB_SINGLE --> PROJ_L1
    
    FAB_SINGLE --> DISTANCE
    FAB_SINGLE --> DIRECTION
    FAB_SINGLE --> STEP
```

Sources: [autoattack/fab_base.py:23-82](), [autoattack/fab_base.py:83-263](), [autoattack/fab_base.py:265-329]()

### Boundary Optimization Process

FAB uses a sophisticated geometric approach to find minimal perturbations by moving along the decision boundary:

```mermaid
flowchart TD
    INIT_POINT["Initialize on boundary<br/>Random start or clean image"]
    COMPUTE_GRAD["Compute gradients<br/>get_diff_logits_grads_batch()"]
    FIND_DIRECTION["Find optimal direction<br/>Distance = df / ||dg||"]
    PROJECT["Project to feasible set<br/>Hyperplane intersection"]
    INTERPOLATE["Alpha interpolation<br/>Balance boundary/feasibility"]
    CHECK_ADV["Check adversarial<br/>_get_predicted_label()"]
    UPDATE["Update best solution<br/>Track minimum distance"]
    
    INIT_POINT --> COMPUTE_GRAD
    COMPUTE_GRAD --> FIND_DIRECTION
    FIND_DIRECTION --> PROJECT
    PROJECT --> INTERPOLATE
    INTERPOLATE --> CHECK_ADV
    CHECK_ADV -->|"Adversarial found"| UPDATE
    CHECK_ADV -->|"Not adversarial"| COMPUTE_GRAD
    UPDATE --> COMPUTE_GRAD
    
    UPDATE -->|"Max iterations"| FINAL["Return best adversarial"]
    CHECK_ADV -->|"All examples fooled"| FINAL
```

Sources: [autoattack/fab_base.py:164-251](), [autoattack/fab_base.py:184-226]()

## Square Attack

Square Attack is a query-efficient black-box attack that uses random square perturbations to find adversarial examples without requiring gradient information.

### Algorithm Implementation

```mermaid
graph TD
    subgraph "SquareAttack Class"
        SQ_INIT["__init__()<br/>Attack configuration"]
        SQ_PERTURB["perturb()<br/>Main attack interface"]
        SQ_SINGLE["attack_single_run()<br/>Query optimization"]
        SQ_HYPERPARAM["init_hyperparam()<br/>Parameter setup"]
    end
    
    subgraph "Query Operations"
        MARGIN_LOSS["margin_and_loss()<br/>Objective evaluation"]
        RANDOM_TARGET["random_target_classes()<br/>Target selection"]
        P_SELECTION["p_selection()<br/>Adaptive square size"]
    end
    
    subgraph "Perturbation Generation"
        RANDOM_CHOICE["random_choice()<br/>±1 random values"]
        RANDOM_INT["random_int()<br/>Position sampling"]
        ETA["eta()<br/>Structured patterns"]
        ETA_RECT["eta_rectangles()<br/>Rectangle patterns"]
    end
    
    subgraph "Norm Projections"
        NORMALIZE["normalize()<br/>Direction normalization"]
        LP_NORM["lp_norm()<br/>Norm computation"]
        L1_PROJECTION["L1_projection()<br/>L1 ball projection"]
    end
    
    SQ_INIT --> SQ_PERTURB
    SQ_PERTURB --> SQ_SINGLE
    SQ_SINGLE --> SQ_HYPERPARAM
    
    SQ_SINGLE --> MARGIN_LOSS
    SQ_SINGLE --> RANDOM_TARGET
    SQ_SINGLE --> P_SELECTION
    
    SQ_SINGLE --> RANDOM_CHOICE
    SQ_SINGLE --> RANDOM_INT
    SQ_SINGLE --> ETA
    SQ_SINGLE --> ETA_RECT
    
    SQ_SINGLE --> NORMALIZE
    SQ_SINGLE --> LP_NORM
    SQ_SINGLE --> L1_PROJECTION
```

Sources: [autoattack/square.py:20-66](), [autoattack/square.py:68-98](), [autoattack/square.py:221-547](), [autoattack/square.py:549-617]()

### Query-Based Optimization

Square Attack optimizes adversarial examples through iterative query-based perturbations with adaptive square sizes:

```mermaid
flowchart TD
    INIT_DELTA["Initialize perturbation<br/>Random or structured"]
    SELECT_SIZE["Select square size<br/>p_selection() schedule"]
    CHOOSE_POS["Choose square position<br/>random_int() sampling"]
    GENERATE_PERT["Generate perturbation<br/>±1 values in square"]
    APPLY_PROJ["Apply norm projection<br/>L∞/L2/L1 constraints"]
    QUERY_MODEL["Query model<br/>margin_and_loss()"]
    COMPARE["Compare with best<br/>Loss improvement check"]
    UPDATE["Update best solution<br/>Track minimum loss"]
    
    INIT_DELTA --> SELECT_SIZE
    SELECT_SIZE --> CHOOSE_POS
    CHOOSE_POS --> GENERATE_PERT
    GENERATE_PERT --> APPLY_PROJ
    APPLY_PROJ --> QUERY_MODEL
    QUERY_MODEL --> COMPARE
    COMPARE -->|"Improvement found"| UPDATE
    COMPARE -->|"No improvement"| SELECT_SIZE
    UPDATE --> SELECT_SIZE
    
    COMPARE -->|"Max queries reached"| RETURN["Return best adversarial"]
    QUERY_MODEL -->|"Attack successful"| RETURN
```

Sources: [autoattack/square.py:243-303](), [autoattack/square.py:328-420](), [autoattack/square.py:447-545]()

### Adaptive Square Scheduling

The attack uses an adaptive schedule to reduce square size as the attack progresses, balancing exploration and exploitation:

| Iteration Range | Square Size | Purpose |
|----------------|-------------|---------|
| 0-10 | `p_init` | Initial exploration |
| 11-50 | `p_init/2` | Coarse refinement |
| 51-200 | `p_init/4` | Medium refinement |
| 201-500 | `p_init/8` | Fine refinement |
| 501+ | `p_init/16+` | Precise optimization |

Sources: [autoattack/square.py:192-219]()

## Algorithm Integration Points

Each attack algorithm provides a consistent interface through the `perturb()` method while implementing algorithm-specific optimization strategies:

```mermaid
classDiagram
    class AttackInterface {
        +perturb(x, y) : tensor
        +attack_single_run(x, y) : tensor
        +init_hyperparam(x) : void
    }
    
    class APGDAttack {
        +model : function
        +norm : string
        +eps : float
        +loss : string
        +n_iter : int
        +n_restarts : int
        +perturb(x, y, best_loss, x_init) : tensor
        +attack_single_run(x, y, x_init) : tuple
        +dlr_loss(x, y) : tensor
        +normalize(x) : tensor
    }
    
    class FABAttack {
        +norm : string
        +eps : float
        +n_iter : int
        +n_restarts : int
        +targeted : bool
        +perturb(x, y) : tensor
        +attack_single_run(x, y, use_rand_start, is_targeted) : tensor
        +_predict_fn(x) : tensor
        +get_diff_logits_grads_batch(x, y) : tuple
    }
    
    class SquareAttack {
        +predict : function
        +norm : string
        +eps : float
        +n_queries : int
        +targeted : bool
        +perturb(x, y) : tensor
        +attack_single_run(x, y) : tuple
        +margin_and_loss(x, y) : tuple
        +p_selection(it) : float
    }
    
    AttackInterface <|-- APGDAttack
    AttackInterface <|-- FABAttack
    AttackInterface <|-- SquareAttack
```

Sources: [autoattack/autopgd_base.py:105-147](), [autoattack/fab_base.py:37-66](), [autoattack/square.py:36-66]()

---


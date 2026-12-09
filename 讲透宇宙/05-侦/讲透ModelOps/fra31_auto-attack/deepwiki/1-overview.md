<!-- source: DeepWiki mcp.deepwiki.com · repo fra31/auto-attack · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/add-defense.md](.github/ISSUE_TEMPLATE/add-defense.md)
- [README.md](README.md)
- [autoattack/autoattack.py](autoattack/autoattack.py)

</details>



This document provides a comprehensive overview of AutoAttack, a robust evaluation framework for adversarial machine learning defenses. AutoAttack implements an ensemble of diverse, parameter-free attacks to reliably assess the adversarial robustness of image classifiers across multiple threat models and machine learning frameworks.

For step-by-step installation instructions, see [Installation and Setup](#1.1). For immediate usage examples, see [Quick Start Guide](#1.2). For detailed documentation of individual attack algorithms, see [Attack Algorithms](#3).

## Purpose and Capabilities

AutoAttack addresses the critical challenge of reliably evaluating adversarial robustness by providing a standardized, comprehensive evaluation methodology. The framework eliminates the need for hyperparameter tuning by using fixed, well-tested configurations for all attacks, ensuring reproducible and comparable results across different models and research efforts.

**Core Evaluation Features:**
- Ensemble of four complementary attack algorithms
- Support for L∞, L2, and L1 threat models  
- Automatic defense validation and problematic defense detection
- Cross-framework compatibility (PyTorch, TensorFlow 1.x/2.x)
- State persistence for resuming long-running evaluations
- Comprehensive logging and result tracking

Sources: [README.md:1-16](), [autoattack/autoattack.py:12-27]()

## System Architecture

The AutoAttack system follows a modular architecture with the `AutoAttack` class serving as the central orchestrator that coordinates between attack implementations, framework adapters, validation checks, and state management.

### Core System Components

```mermaid
graph TB
    subgraph "Core Orchestration"
        AA["AutoAttack<br/>(autoattack.py:12)"]
        LOGGER["Logger<br/>(other_utils)"]
        STATE["EvaluationState<br/>(state.py)"]
    end
    
    subgraph "Attack Implementations"
        APGD["APGDAttack<br/>(autopgd_base.py)"]
        APGDT["APGDAttack_targeted<br/>(autopgd_base.py)"]
        FAB["FABAttack_PT/TF<br/>(fab_pt.py, fab_tf.py)"]
        SQUARE["SquareAttack<br/>(square.py)"]
    end
    
    subgraph "Framework Adapters"
        PYTORCH["Direct PyTorch<br/>Integration"]
        TF1["utils_tf.ModelAdapter<br/>(TensorFlow 1.x)"]
        TF2["utils_tf2.ModelAdapter<br/>(TensorFlow 2.x)"]
    end
    
    subgraph "Validation System"
        CHECKS["checks module<br/>(checks.py)"]
        RANDOMIZED["check_randomized()"]
        DYNAMIC["check_dynamic()"]
        RANGE["check_range_output()"]
    end
    
    AA --> APGD
    AA --> APGDT  
    AA --> FAB
    AA --> SQUARE
    AA --> STATE
    AA --> LOGGER
    AA --> CHECKS
    
    CHECKS --> RANDOMIZED
    CHECKS --> DYNAMIC
    CHECKS --> RANGE
    
    AA -.-> PYTORCH
    AA -.-> TF1
    AA -.-> TF2
```

The `AutoAttack` class initializes different attack implementations based on whether the target model is a PyTorch model ([autoattack.py:31-48]()) or TensorFlow model ([autoattack.py:50-67]()). The framework automatically selects appropriate attack variants and adapters based on the target framework.

Sources: [autoattack/autoattack.py:12-70](), [README.md:152-221]()

### Attack Ensemble Architecture

```mermaid
graph TD
    subgraph "Attack Selection by Version"
        STANDARD["version='standard'<br/>attacks_to_run"]
        PLUS["version='plus'<br/>attacks_to_run"] 
        RAND["version='rand'<br/>attacks_to_run"]
        CUSTOM["version='custom'<br/>attacks_to_run"]
    end
    
    subgraph "White-box Gradient Attacks"
        APGD_CE["'apgd-ce'<br/>self.apgd.loss='ce'"]
        APGD_DLR["'apgd-dlr'<br/>self.apgd.loss='dlr'"]
        APGD_T["'apgd-t'<br/>self.apgd_targeted"]
        FAB_UNTARG["'fab'<br/>self.fab.targeted=False"]
        FAB_T["'fab-t'<br/>self.fab.targeted=True"]
    end
    
    subgraph "Black-box Query Attack"
        SQUARE_ATK["'square'<br/>self.square"]
    end
    
    subgraph "Execution Methods"
        RUN_STANDARD["run_standard_evaluation()<br/>(autoattack.py:81)"]
        RUN_INDIVIDUAL["run_standard_evaluation_individual()<br/>(autoattack.py:276)"]
    end
    
    STANDARD --> APGD_CE
    STANDARD --> APGD_T
    STANDARD --> FAB_T
    STANDARD --> SQUARE_ATK
    
    PLUS --> APGD_CE
    PLUS --> APGD_DLR
    PLUS --> FAB_UNTARG
    PLUS --> APGD_T
    PLUS --> FAB_T
    PLUS --> SQUARE_ATK
    
    RAND --> APGD_CE
    RAND --> APGD_DLR
    
    CUSTOM --> APGD_CE
    CUSTOM --> APGD_DLR
    CUSTOM --> APGD_T
    CUSTOM --> FAB_UNTARG
    CUSTOM --> FAB_T
    CUSTOM --> SQUARE_ATK
    
    RUN_STANDARD --> APGD_CE
    RUN_STANDARD --> APGD_DLR
    RUN_INDIVIDUAL --> APGD_CE
    RUN_INDIVIDUAL --> APGD_DLR
```

The attack selection logic is implemented in the `set_version()` method ([autoattack.py:302-338]()), which configures the `attacks_to_run` list and individual attack parameters based on the specified version. The actual attack execution occurs in the main evaluation loop ([autoattack.py:183-219]()).

Sources: [autoattack/autoattack.py:302-338](), [autoattack/autoattack.py:183-219](), [README.md:9-15]()

## Framework Integration

AutoAttack provides seamless integration across major machine learning frameworks through a unified interface that abstracts framework-specific implementation details.

| Framework | Integration Method | Key Components | Data Format |
|-----------|-------------------|----------------|-------------|
| PyTorch | Direct integration | Native model support | NCHW format |
| TensorFlow 1.x | `utils_tf.ModelAdapter` | Session management | NHWC format |
| TensorFlow 2.x | `utils_tf2.ModelAdapter` | GradientTape support | NHWC format |

The framework detection and adapter initialization occurs in the `AutoAttack.__init__()` method ([autoattack.py:31-67]()), where different attack implementations are loaded based on the `is_tf_model` parameter. For detailed framework-specific integration patterns, see [Framework Integration](#4).

Sources: [autoattack/autoattack.py:31-67](), [README.md:160-221]()

## Defense Validation System

AutoAttack includes comprehensive validation checks to detect problematic defense mechanisms that may invalidate robustness evaluations. These checks are automatically executed during the evaluation process.

**Validation Components:**
- **Randomized Defense Detection**: `checks.check_randomized()` identifies stochastic defenses requiring Expectation over Transformation (EoT)
- **Dynamic Defense Detection**: `checks.check_dynamic()` detects adaptive defenses that modify behavior based on input characteristics  
- **Output Range Validation**: `checks.check_range_output()` ensures models output logits rather than probabilities
- **Gradient Availability**: `checks.check_zero_gradients()` verifies gradient computation for white-box attacks

The validation system runs automatically during `run_standard_evaluation()` ([autoattack.py:111-119]()) and provides recommendations for appropriate evaluation strategies. For comprehensive documentation of validation checks, see [Defense Validation System](#5).

Sources: [autoattack/autoattack.py:111-119](), [README.md:17-19]()

## State Management and Resumption

AutoAttack implements sophisticated state management through the `EvaluationState` class, enabling resumption of interrupted evaluations without losing progress. This capability is essential for long-running evaluations on large datasets or expensive compute resources.

**State Management Features:**
- Persistent tracking of completed attacks via `state.run_attacks`
- Robust accuracy flags preservation in `state.robust_flags` 
- JSON serialization for cross-session compatibility
- Automatic state validation on resumption

State management is integrated into the main evaluation loop ([autoattack.py:87-102]()) and automatically handles partial completion scenarios. For detailed state management documentation, see [State Management](#6).

Sources: [autoattack/autoattack.py:87-102](), [autoattack/state.py:9]()

## Usage Patterns and Examples

AutoAttack supports multiple usage patterns depending on evaluation requirements:

**Standard Evaluation**: Sequential attack execution with early stopping
```python
adversary = AutoAttack(model, norm='Linf', eps=8/255, version='standard')
x_adv = adversary.run_standard_evaluation(x_test, y_test, bs=250)
```

**Individual Attack Analysis**: Separate execution of each attack on full dataset  
```python
attack_results = adversary.run_standard_evaluation_individual(x_test, y_test, bs=250)
```

**Custom Attack Configuration**: Fine-grained control over attack selection and parameters
```python
adversary = AutoAttack(model, norm='Linf', eps=8/255, version='custom')
adversary.attacks_to_run = ['apgd-ce', 'fab']
adversary.apgd.n_restarts = 2
```

For complete examples with different frameworks and datasets, see [Examples and Tutorials](#7). For advanced usage patterns and custom attack development, see [Advanced Topics](#8).

Sources: [README.md:160-188](), [README.md:247-253](), [autoattack/autoattack.py:276-300]()

---


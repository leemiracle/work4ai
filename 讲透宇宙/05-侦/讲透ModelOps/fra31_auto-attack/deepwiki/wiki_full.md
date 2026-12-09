# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/add-defense.md](.github/ISSUE_TEMPLATE/add-defense.md)
- [README.md](README.md)
- [setup.py](setup.py)

</details>



This document covers the installation and initial configuration of AutoAttack, a framework for evaluating adversarial robustness using an ensemble of diverse parameter-free attacks. This page guides you through installing the package, verifying the installation, and understanding the basic entry points for different machine learning frameworks.

For information about running your first evaluation, see [Quick Start Guide](#1.2). For framework-specific integration details, see [Framework Integration](#4).

## Prerequisites and Dependencies

AutoAttack requires Python 3.x and is designed to work with popular machine learning frameworks. The package automatically handles most dependencies through its installation process.

### Core Dependencies

The following packages are automatically installed when you install AutoAttack:

| Component | Purpose | Framework Support |
|-----------|---------|-------------------|
| `torch` | PyTorch backend support | Native PyTorch models |
| `torchvision` | Image processing utilities | PyTorch datasets and transforms |
| `tensorflow` | TensorFlow backend support | TF 1.x and 2.x models |
| `numpy` | Numerical computations | All frameworks |

### Installation Flow

```mermaid
flowchart TD
    START["User initiates installation"] --> METHOD_CHECK{"Installation method?"}
    
    METHOD_CHECK -->|pip| PIP_INSTALL["pip install git+https://github.com/fra31/auto-attack"]
    METHOD_CHECK -->|source| CLONE_REPO["git clone repository"]
    
    PIP_INSTALL --> AUTO_DEPS["setuptools.find_packages()"]
    CLONE_REPO --> MANUAL_DEPS["pip install -e ."]
    
    AUTO_DEPS --> VERIFY["Verify installation"]
    MANUAL_DEPS --> VERIFY
    
    VERIFY --> IMPORT_TEST["from autoattack import AutoAttack"]
    IMPORT_TEST --> SUCCESS["Installation complete"]
    
    VERIFY --> FRAMEWORK_CHECK["Check framework availability"]
    FRAMEWORK_CHECK --> TORCH_CHECK["torch available?"]
    FRAMEWORK_CHECK --> TF_CHECK["tensorflow available?"]
    
    TORCH_CHECK -->|yes| TORCH_READY["PyTorch models supported"]
    TF_CHECK -->|yes| TF_READY["TensorFlow models supported"]
    
    TORCH_READY --> SUCCESS
    TF_READY --> SUCCESS
```

Sources: [README.md:154-158](), [setup.py:7-22]()

## Installation Methods

### Method 1: Direct pip Installation (Recommended)

Install AutoAttack directly from the GitHub repository:

```bash
pip install git+https://github.com/fra31/auto-attack
```

This method automatically handles all dependencies and installs the `autoattack` package using the configuration defined in `setup.py`.

### Method 2: Development Installation

For users who want to modify the source code or contribute to the project:

```bash
git clone https://github.com/fra31/auto-attack.git
cd auto-attack
pip install -e .
```

This creates an editable installation where changes to the source code immediately affect the installed package.

Sources: [README.md:154-158](), [setup.py:1-25]()

## Package Structure and Entry Points

After installation, AutoAttack provides several key entry points for different use cases and frameworks:

### Main Entry Points Mapping

```mermaid
graph TB
    subgraph "Package Structure"
        PKG["autoattack package"]
        MAIN_MODULE["autoattack.AutoAttack"]
        TF1_MODULE["autoattack.utils_tf"]
        TF2_MODULE["autoattack.utils_tf2"]
        EXAMPLES["examples/ directory"]
    end
    
    subgraph "Framework Adapters"
        PYTORCH_DIRECT["Direct PyTorch integration"]
        TF1_ADAPTER["utils_tf.ModelAdapter"]
        TF2_ADAPTER["utils_tf2.ModelAdapter"]
    end
    
    subgraph "Core Attack Classes"
        AUTOATTACK_CLASS["AutoAttack class"]
        APGD_ATTACKS["APGD attack variants"]
        FAB_ATTACKS["FAB attack variants"]
        SQUARE_ATTACK["Square attack"]
    end
    
    subgraph "User Interface"
        PYTHON_API["Python API usage"]
        EXAMPLE_SCRIPTS["Example scripts"]
    end
    
    PKG --> MAIN_MODULE
    PKG --> TF1_MODULE
    PKG --> TF2_MODULE
    PKG --> EXAMPLES
    
    MAIN_MODULE --> AUTOATTACK_CLASS
    TF1_MODULE --> TF1_ADAPTER
    TF2_MODULE --> TF2_ADAPTER
    
    PYTORCH_DIRECT --> AUTOATTACK_CLASS
    TF1_ADAPTER --> AUTOATTACK_CLASS
    TF2_ADAPTER --> AUTOATTACK_CLASS
    
    AUTOATTACK_CLASS --> APGD_ATTACKS
    AUTOATTACK_CLASS --> FAB_ATTACKS
    AUTOATTACK_CLASS --> SQUARE_ATTACK
    
    EXAMPLES --> EXAMPLE_SCRIPTS
    AUTOATTACK_CLASS --> PYTHON_API
```

Sources: [README.md:160-220](), [setup.py:16]()

## Installation Verification

### Basic Import Test

Verify your installation by importing the main AutoAttack class:

```python
from autoattack import AutoAttack
```

If this import succeeds without errors, the core AutoAttack functionality is properly installed.

### Framework-Specific Verification

Test framework-specific components based on your intended usage:

#### PyTorch Verification
```python
from autoattack import AutoAttack
import torch

# Verify PyTorch integration
dummy_model = lambda x: torch.randn(x.shape[0], 10)
adversary = AutoAttack(dummy_model, norm='Linf', eps=0.1, version='standard')
```

#### TensorFlow 1.x Verification
```python
from autoattack import utils_tf
import tensorflow as tf

# Verify TF 1.x ModelAdapter availability
print("TensorFlow 1.x adapter available:", hasattr(utils_tf, 'ModelAdapter'))
```

#### TensorFlow 2.x Verification
```python
from autoattack import utils_tf2
import tensorflow as tf

# Verify TF 2.x ModelAdapter availability
print("TensorFlow 2.x adapter available:", hasattr(utils_tf2, 'ModelAdapter'))
```

Sources: [README.md:160-220]()

## Initial Configuration Options

### AutoAttack Constructor Parameters

The main `AutoAttack` class accepts several key configuration parameters during initialization:

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `forward_pass` | callable | Model function that returns logits | Required |
| `norm` | str | Threat model norm ('Linf', 'L2', 'L1') | Required |
| `eps` | float | Perturbation bound | Required |
| `version` | str | Attack version ('standard', 'plus', 'rand', 'custom') | 'standard' |
| `is_tf_model` | bool | Whether using TensorFlow adapter | False |
| `log_path` | str | Path for logging results | None |

### Version Configurations

```mermaid
graph LR
    subgraph "AutoAttack Versions"
        STANDARD["version='standard'"]
        PLUS["version='plus'"]
        RAND["version='rand'"]
        CUSTOM["version='custom'"]
    end
    
    subgraph "Standard Attacks"
        APGD_CE["APGD-CE (untargeted)"]
        APGD_T["APGD-DLR (targeted)"]
        FAB_T["FAB (targeted)"]
        SQUARE["Square Attack"]
    end
    
    subgraph "Plus Attacks"
        APGD_CE_R["APGD-CE (5 restarts)"]
        APGD_DLR_R["APGD-DLR (5 restarts)"]
        FAB_R["FAB (5 restarts)"]
        SQUARE_PLUS["Square Attack (5000 queries)"]
        TARGETED_ATTACKS["Additional targeted attacks"]
    end
    
    subgraph "Randomized Attacks"
        APGD_CE_EOT["APGD-CE with EoT"]
        APGD_DLR_EOT["APGD-DLR with EoT"]
    end
    
    STANDARD --> APGD_CE
    STANDARD --> APGD_T
    STANDARD --> FAB_T
    STANDARD --> SQUARE
    
    PLUS --> APGD_CE_R
    PLUS --> APGD_DLR_R
    PLUS --> FAB_R
    PLUS --> SQUARE_PLUS
    PLUS --> TARGETED_ATTACKS
    
    RAND --> APGD_CE_EOT
    RAND --> APGD_DLR_EOT
```

Sources: [README.md:165-172](), [README.md:230-254]()

## Framework-Specific Setup

### PyTorch Models

For PyTorch models, AutoAttack expects:
- Input format: NCHW (batch, channels, height, width)
- Input range: [0, 1]
- Output: Raw logits (not probabilities)

```python
from autoattack import AutoAttack

# Standard setup for PyTorch models
adversary = AutoAttack(
    forward_pass=model,  # PyTorch model or function
    norm='Linf',
    eps=8/255,
    version='standard'
)
```

### TensorFlow Models

#### TensorFlow 1.x Setup
```python
from autoattack import utils_tf, AutoAttack

# Create ModelAdapter for TF 1.x
model_adapted = utils_tf.ModelAdapter(
    logits=logits_tensor,
    x_input=x_placeholder,
    y_input=y_placeholder,
    sess=tf_session
)

adversary = AutoAttack(
    model_adapted,
    norm='Linf',
    eps=8/255,
    version='standard',
    is_tf_model=True
)
```

#### TensorFlow 2.x Setup
```python
from autoattack import utils_tf2, AutoAttack

# Create ModelAdapter for TF 2.x
model_adapted = utils_tf2.ModelAdapter(tf_keras_model)

adversary = AutoAttack(
    model_adapted,
    norm='Linf',
    eps=8/255,
    version='standard',
    is_tf_model=True
)
```

Sources: [README.md:160-220]()

## Common Setup Issues and Solutions

### Import Errors

If you encounter import errors, verify that:
1. The package was installed correctly: `pip list | grep autoattack`
2. Your Python environment has the required dependencies
3. For TensorFlow support, ensure compatible TensorFlow versions are installed

### Framework Compatibility

- **PyTorch models**: Must return logits and accept inputs in [0, 1] range
- **TensorFlow 1.x**: Requires session-based models with placeholders
- **TensorFlow 2.x**: Works with Keras models without softmax activation

### Memory Considerations

AutoAttack can be memory-intensive. For large models or datasets:
- Use smaller batch sizes in evaluation methods
- Consider using `version='standard'` instead of `version='plus'` for initial testing
- Monitor GPU memory usage during evaluation

Sources: [README.md:160-220]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/add-defense.md](.github/ISSUE_TEMPLATE/add-defense.md)
- [README.md](README.md)
- [autoattack/examples/eval.py](autoattack/examples/eval.py)

</details>



This guide provides the fastest path to running AutoAttack for adversarial robustness evaluation. It covers basic installation, minimal configuration, and running your first evaluation. For detailed attack algorithms, see [Attack Algorithms](#3). For framework-specific integration details, see [Framework Integration](#4). For defense validation and advanced features, see [Defense Validation System](#5).

## Installation

Install AutoAttack directly from the GitHub repository:

```bash
pip install git+https://github.com/fra31/auto-attack
```

Sources: [README.md:154-158]()

## Basic Workflow Overview

The typical AutoAttack evaluation follows this pattern:

```mermaid
flowchart TD
    MODEL["Your Model"] --> ADAPTER["Model Adapter"]
    ADAPTER --> AA["AutoAttack Instance"]
    DATA["Test Data"] --> AA
    CONFIG["Config (norm, eps)"] --> AA
    AA --> EVAL["run_standard_evaluation()"]
    EVAL --> RESULTS["Adversarial Examples + Metrics"]
    
    subgraph "Framework Support"
        PT["PyTorch Models"] --> DIRECT["Direct Integration"]
        TF1["TensorFlow 1.x"] --> TF1_ADAPTER["utils_tf.ModelAdapter"]
        TF2["TensorFlow 2.x"] --> TF2_ADAPTER["utils_tf2.ModelAdapter"]
    end
    
    DIRECT --> ADAPTER
    TF1_ADAPTER --> ADAPTER
    TF2_ADAPTER --> ADAPTER
```

Sources: [README.md:160-221](), [autoattack/examples/eval.py:50-82]()

## PyTorch Models

For PyTorch models, AutoAttack integrates directly without requiring adapters:

### Basic Setup

```python
from autoattack import AutoAttack

# Initialize AutoAttack
adversary = AutoAttack(
    forward_pass,           # Your model's forward function
    norm='Linf',           # Threat model: 'Linf', 'L2', or 'L1'
    eps=8./255.,           # Perturbation budget
    version='standard'     # Attack version
)
```

### Model Requirements

Your `forward_pass` function must:
- Accept input tensors with components in `[0, 1]` range
- Expect NCHW format (batch, channels, height, width)  
- Return logits (not softmax probabilities)

### Running Evaluation

```python
# Standard evaluation (sequential attacks)
x_adv = adversary.run_standard_evaluation(images, labels, bs=batch_size)

# Individual evaluation (each attack on full dataset)
dict_adv = adversary.run_standard_evaluation_individual(images, labels, bs=batch_size)
```

Sources: [README.md:160-189](), [autoattack/examples/eval.py:51-53]()

## TensorFlow Models

AutoAttack supports both TensorFlow 1.x and 2.x through adapter classes:

### TensorFlow 1.x

```python
from autoattack import utils_tf, AutoAttack

# Create adapter for TF 1.x session-based models
model_adapted = utils_tf.ModelAdapter(
    logits,     # Tensor with model logits
    x_input,    # Input placeholder (NHWC format)
    y_input,    # Label placeholder  
    sess        # TensorFlow session
)

# Initialize AutoAttack
adversary = AutoAttack(
    model_adapted, 
    norm='Linf', 
    eps=epsilon, 
    version='standard',
    is_tf_model=True
)
```

### TensorFlow 2.x

```python
from autoattack import utils_tf2, AutoAttack

# Create adapter for TF 2.x eager execution
model_adapted = utils_tf2.ModelAdapter(tf_model)  # tf.keras model

# Initialize AutoAttack
adversary = AutoAttack(
    model_adapted,
    norm='Linf', 
    eps=epsilon, 
    version='standard',
    is_tf_model=True
)
```

**Important**: TensorFlow models should not include softmax activation in the final layer.

Sources: [README.md:190-221]()

## Complete Example Workflow

```mermaid
flowchart TD
    START["Load Model & Data"] --> FORMAT_CHECK{"Check Data Format"}
    FORMAT_CHECK -->|"PyTorch"| PT_PATH["Direct Integration"]
    FORMAT_CHECK -->|"TensorFlow"| TF_PATH["Create ModelAdapter"]
    
    PT_PATH --> INIT["Initialize AutoAttack"]
    TF_PATH --> INIT
    
    INIT --> CONFIG["Configure Parameters"]
    CONFIG --> RUN["Run Evaluation"]
    
    subgraph "Key Parameters"
        NORM["norm: 'Linf', 'L2', 'L1'"]
        EPS["eps: perturbation bound"]
        VERSION["version: 'standard', 'plus', 'rand'"]
    end
    
    CONFIG --> NORM
    CONFIG --> EPS  
    CONFIG --> VERSION
    
    RUN --> SEQUENTIAL["run_standard_evaluation()"]
    RUN --> INDIVIDUAL["run_standard_evaluation_individual()"]
    
    SEQUENTIAL --> OUTPUT["Adversarial Examples"]
    INDIVIDUAL --> OUTPUT
```

Sources: [autoattack/examples/eval.py:17-82]()

## Understanding Results

### Standard Evaluation Output

`run_standard_evaluation()` returns a tensor of adversarial examples where:
- Shape matches input images
- Examples that couldn't be fooled remain unchanged
- Robust accuracy = percentage of unchanged examples

### Individual Evaluation Output  

`run_standard_evaluation_individual()` returns a dictionary:
```python
{
    'apgd-ce': tensor,    # APGD with cross-entropy loss
    'apgd-dlr': tensor,   # APGD with DLR loss  
    'fab': tensor,        # Fast Adaptive Boundary
    'square': tensor      # Square Attack
}
```

### Attack Sequence

The standard version runs these attacks sequentially:
1. **APGD-CE**: Gradient-based, cross-entropy loss
2. **APGD-T**: Targeted gradient-based, DLR loss
3. **FAB-T**: Targeted boundary attack
4. **Square**: Query-efficient black-box attack

Each attack only processes samples that remain robust after previous attacks.

Sources: [README.md:174-189](), [autoattack/examples/eval.py:68-78]()

## Configuration Options

### Attack Versions

| Version | Description | Use Case |
|---------|-------------|----------|
| `'standard'` | Default 4-attack ensemble | Most evaluations |
| `'plus'` | Extended attack set with restarts | More thorough evaluation |
| `'rand'` | EoT-enabled for randomized defenses | Stochastic models |
| `'custom'` | User-defined attack subset | Specific research needs |

### Common Parameters

```python
adversary = AutoAttack(
    model,
    norm='Linf',              # Threat model
    eps=8./255.,              # Perturbation bound
    version='standard',       # Attack version
    seed=None,                # Random seed (optional)
    log_path='./log.txt'      # Log file path (optional)
)
```

### Custom Attack Selection

```python
if version == 'custom':
    adversary.attacks_to_run = ['apgd-ce', 'fab']
    adversary.apgd.n_restarts = 2
    adversary.fab.n_restarts = 2
```

Sources: [README.md:230-258](), [autoattack/examples/eval.py:61-64]()

## Complete Working Example

This example from [autoattack/examples/eval.py]() demonstrates a full evaluation:

```python
import torch
from autoattack import AutoAttack

# Load your model
model = load_pretrained_model()  # Your model loading code
model.eval()

# Load test data  
images, labels = load_test_data()  # Your data loading code

# Initialize AutoAttack
adversary = AutoAttack(
    model, 
    norm='Linf', 
    eps=8./255., 
    version='standard'
)

# Run evaluation
adv_examples = adversary.run_standard_evaluation(
    images[:1000], 
    labels[:1000], 
    bs=500
)

# Calculate robust accuracy
robust_accuracy = (adv_examples == images[:1000]).all(dim=(1,2,3)).float().mean()
print(f"Robust accuracy: {robust_accuracy:.2%}")
```

Sources: [autoattack/examples/eval.py:33-73]()

## Next Steps

- **For detailed attack explanations**: See [Attack Algorithms](#3)
- **For TensorFlow-specific details**: See [TensorFlow Integration](#4.2)  
- **For defense validation**: See [Defense Validation System](#5)
- **For resuming interrupted evaluations**: See [State Management](#6)
- **For performance optimization**: See [Performance and Troubleshooting](#8.2)

The default `'standard'` version provides reliable evaluation for most use cases. Consider `'plus'` version for more thorough evaluation or `'rand'` version if your model has stochastic components.

---

# Page: Core Architecture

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

# Page: AutoAttack Class

# AutoAttack Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoattack/autoattack.py](autoattack/autoattack.py)

</details>



This document provides detailed documentation of the `AutoAttack` class, the central orchestrator that coordinates adversarial attack execution and robustness evaluation. The class serves as the primary interface for users and manages the lifecycle of multiple attack algorithms against machine learning models.

For information about individual attack algorithms, see [Attack Algorithms](#3). For framework-specific integration details, see [Framework Integration](#4). For validation checks performed during evaluation, see [Defense Validation System](#5).

## Purpose and Overview

The `AutoAttack` class located in [autoattack/autoattack.py:12-339]() acts as the main entry point for adversarial robustness evaluation. It orchestrates multiple attack algorithms, manages evaluation state, performs defense validation checks, and provides a unified interface for both PyTorch and TensorFlow models.

Key responsibilities include:
- Initializing and configuring attack algorithms
- Coordinating sequential attack execution
- Managing evaluation state and resumption capabilities
- Performing validation checks on target models
- Providing standardized evaluation protocols

**Sources:** [autoattack/autoattack.py:1-339]()

## Class Structure and Components

The `AutoAttack` class integrates multiple attack implementations and supporting systems:

```mermaid
classDiagram
    class AutoAttack {
        +model
        +norm: str
        +epsilon: float
        +version: str
        +is_tf_model: bool
        +attacks_to_run: list
        +logger: Logger
        +apgd: APGDAttack
        +apgd_targeted: APGDAttack_targeted
        +fab: FABAttack_PT|FABAttack_TF
        +square: SquareAttack
        +__init__(model, norm, eps, ...)
        +run_standard_evaluation(x_orig, y_orig, ...)
        +get_logits(x)
        +set_version(version)
        +clean_accuracy(x_orig, y_orig, ...)
    }
    
    class APGDAttack {
        +perturb(x, y)
        +loss: str
        +n_restarts: int
    }
    
    class APGDAttack_targeted {
        +perturb(x, y)
        +n_target_classes: int
    }
    
    class FABAttack_PT {
        +perturb(x, y)
        +targeted: bool
        +n_restarts: int
    }
    
    class FABAttack_TF {
        +perturb(x, y)
        +targeted: bool
        +n_restarts: int
    }
    
    class SquareAttack {
        +perturb(x, y)
        +n_queries: int
        +p_init: float
    }
    
    class Logger {
        +log(message)
    }
    
    AutoAttack --> APGDAttack : "apgd"
    AutoAttack --> APGDAttack_targeted : "apgd_targeted"
    AutoAttack --> FABAttack_PT : "fab (PyTorch)"
    AutoAttack --> FABAttack_TF : "fab (TensorFlow)"
    AutoAttack --> SquareAttack : "square"
    AutoAttack --> Logger : "logger"
```

**Sources:** [autoattack/autoattack.py:12-67](), [autoattack/autoattack.py:31-48](), [autoattack/autoattack.py:50-67]()

## Initialization and Configuration

### Constructor Parameters

The `AutoAttack` class constructor accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | object | required | Target model (PyTorch or TensorFlow) |
| `norm` | str | `'Linf'` | Norm constraint (`'Linf'`, `'L2'`, `'L1'`) |
| `eps` | float | `0.3` | Perturbation budget |
| `seed` | int | `None` | Random seed for reproducibility |
| `verbose` | bool | `True` | Enable detailed logging |
| `attacks_to_run` | list | `[]` | Custom attack list (requires `version='custom'`) |
| `version` | str | `'standard'` | Predefined attack configuration |
| `is_tf_model` | bool | `False` | Whether model is TensorFlow-based |
| `device` | str | `'cuda'` | Computation device |
| `log_path` | str | `None` | Path for logging output |

### Framework-Specific Initialization

The initialization process differs based on the target framework:

```mermaid
flowchart TD
    A["AutoAttack.__init__()"] --> B{"is_tf_model?"}
    
    B -->|False| C["PyTorch Path"]
    B -->|True| D["TensorFlow Path"]
    
    C --> C1["APGDAttack (autopgd_base)"]
    C --> C2["FABAttack_PT (fab_pt)"]
    C --> C3["SquareAttack (square)"]
    C --> C4["APGDAttack_targeted (autopgd_base)"]
    
    D --> D1["APGDAttack (autopgd_base, is_tf_model=True)"]
    D --> D2["FABAttack_TF (fab_tf)"]
    D --> D3["SquareAttack (square, model.predict)"]
    D --> D4["APGDAttack_targeted (autopgd_base, is_tf_model=True)"]
    
    C1 --> E["Version Configuration"]
    C2 --> E
    C3 --> E
    C4 --> E
    D1 --> E
    D2 --> E
    D3 --> E
    D4 --> E
    
    E --> F["set_version()"]
```

**Sources:** [autoattack/autoattack.py:31-48](), [autoattack/autoattack.py:50-67](), [autoattack/autoattack.py:69-70]()

## Attack Version Configurations

The `set_version()` method configures predefined attack suites:

### Standard Version
- **Attacks:** `['apgd-ce', 'apgd-t', 'fab-t', 'square']`
- **Configuration:** Optimized for efficiency with reduced restarts
- **Norms:** All supported (`Linf`, `L2`, `L1`)

### Plus Version  
- **Attacks:** `['apgd-ce', 'apgd-dlr', 'fab', 'square', 'apgd-t', 'fab-t']`
- **Configuration:** Comprehensive evaluation with more restarts
- **Norms:** Primarily `Linf` and `L2`

### Rand Version
- **Attacks:** `['apgd-ce', 'apgd-dlr']`
- **Configuration:** Uses Expectation over Transformation (EoT) for randomized defenses
- **Special:** `eot_iter=20` for handling stochastic models

**Sources:** [autoattack/autoattack.py:302-338]()

## Main Evaluation Method

The `run_standard_evaluation()` method implements the core evaluation logic:

```mermaid
flowchart TD
    A["run_standard_evaluation()"] --> B["State Management"]
    B --> C["Defense Validation Checks"]
    C --> D["Initial Accuracy Calculation"]
    D --> E["Attack Execution Loop"]
    
    E --> F{"More Robust Samples?"}
    F -->|Yes| G["Execute Next Attack"]
    F -->|No| H["Final Validation"]
    
    G --> G1["apgd-ce: Cross-entropy loss"]
    G --> G2["apgd-dlr: DLR loss"]
    G --> G3["apgd-t: Targeted APGD"]
    G --> G4["fab: Boundary attack"]
    G --> G5["fab-t: Targeted boundary"]
    G --> G6["square: Query-based"]
    
    G1 --> I["Update Robust Flags"]
    G2 --> I
    G3 --> I
    G4 --> I
    G5 --> I
    G6 --> I
    
    I --> J["Save State"]
    J --> F
    
    H --> K["Return Adversarial Examples"]
    
    subgraph "State Management"
        B1["EvaluationState.from_disk()"]
        B2["Filter Completed Attacks"]
    end
    
    subgraph "Validation Checks"
        C1["check_randomized()"]
        C2["check_range_output()"]
        C3["check_dynamic()"]
        C4["check_n_classes()"]
    end
```

**Sources:** [autoattack/autoattack.py:81-260](), [autoattack/autoattack.py:155-241]()

### Attack Execution Logic

Each attack in the sequence operates only on currently robust samples:

```mermaid
sequenceDiagram
    participant AA as AutoAttack
    participant RF as robust_flags
    participant ATK as Attack Algorithm
    participant STATE as EvaluationState
    
    AA->>RF: Get robust sample indices
    AA->>ATK: perturb(x_robust, y_robust)
    ATK-->>AA: adversarial_examples
    AA->>AA: Check attack success
    AA->>RF: Update robust flags
    AA->>STATE: Save current state
    
    Note over AA,STATE: Process continues until no robust samples remain or all attacks complete
```

**Sources:** [autoattack/autoattack.py:164-241]()

## Key Methods

### get_logits()
Provides unified interface for model predictions across frameworks:

```python
def get_logits(self, x):
    if not self.is_tf_model:
        return self.model(x)  # PyTorch direct call
    else:
        return self.model.predict(x)  # TensorFlow adapter
```

**Sources:** [autoattack/autoattack.py:72-76]()

### clean_accuracy()
Computes baseline model accuracy on clean samples:

**Sources:** [autoattack/autoattack.py:262-274]()

### run_standard_evaluation_individual()
Executes attacks individually for detailed analysis:

**Sources:** [autoattack/autoattack.py:276-300]()

## Integration with Supporting Systems

The `AutoAttack` class integrates with several supporting systems:

```mermaid
graph TD
    AA["AutoAttack Class"] --> CHECKS["checks module"]
    AA --> STATE["EvaluationState"]
    AA --> LOGGER["Logger"]
    AA --> ATTACKS["Attack Algorithms"]
    
    CHECKS --> CHK1["check_randomized()"]
    CHECKS --> CHK2["check_range_output()"]  
    CHECKS --> CHK3["check_dynamic()"]
    CHECKS --> CHK4["check_square_sr()"]
    
    STATE --> ST1["State Persistence"]
    STATE --> ST2["Resume Capability"]
    STATE --> ST3["Attack Tracking"]
    
    ATTACKS --> ATK1["APGDAttack"]
    ATTACKS --> ATK2["FABAttack_PT/TF"]
    ATTACKS --> ATK3["SquareAttack"]
```

**Sources:** [autoattack/autoattack.py:8-9](), [autoattack/autoattack.py:111-119](), [autoattack/autoattack.py:87-99]()

## Error Handling and Validation

The class includes several validation mechanisms:

- **Version Conflicts:** Prevents overriding `attacks_to_run` when using predefined versions [autoattack/autoattack.py:28-29]()
- **Norm Validation:** Ensures supported norm types [autoattack/autoattack.py:18]()
- **State Consistency:** Validates attack configuration matches saved state [autoattack/autoattack.py:89-91]()
- **Defense Detection:** Runs comprehensive checks before evaluation [autoattack/autoattack.py:111-119]()

**Sources:** [autoattack/autoattack.py:28-29](), [autoattack/autoattack.py:18](), [autoattack/autoattack.py:89-91](), [autoattack/autoattack.py:111-119]()

---

# Page: Attack Orchestration

# Attack Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoattack/autoattack.py](autoattack/autoattack.py)
- [autoattack/state.py](autoattack/state.py)

</details>



This document explains how the AutoAttack system coordinates between different attack algorithms and manages the evaluation flow. It covers the sequential execution of attacks, state management across attack runs, and the orchestration logic that ensures comprehensive adversarial robustness evaluation.

For details about the AutoAttack class itself and its configuration options, see [AutoAttack Class](#2.1). For information about individual attack algorithms, see [Attack Algorithms](#3). For state persistence mechanisms, see [State Management](#6).

## Evaluation Flow Overview

The AutoAttack orchestration system follows a structured evaluation pipeline that executes multiple attacks sequentially while maintaining state and tracking robust samples throughout the process.

### Main Evaluation Pipeline

```mermaid
flowchart TD
    START["Input: x_orig, y_orig"] --> INIT["Initialize AutoAttack"]
    INIT --> STATE_CHECK{"State file exists?"}
    
    STATE_CHECK -->|Yes| RESTORE["EvaluationState.from_disk()"]
    STATE_CHECK -->|No| CREATE["Create new EvaluationState"]
    
    RESTORE --> VALIDATE_STATE["Validate attacks_to_run match"]
    CREATE --> SAVE_STATE["state.to_disk()"]
    VALIDATE_STATE --> FILTER_ATTACKS
    SAVE_STATE --> FILTER_ATTACKS
    
    FILTER_ATTACKS["Filter out completed attacks<br/>attacks_to_run - state.run_attacks"] --> DEFENSE_CHECKS["Run defense validation checks"]
    
    DEFENSE_CHECKS --> CALC_ACCURACY{"robust_flags exists?"}
    CALC_ACCURACY -->|No| INITIAL_ACC["Calculate initial accuracy<br/>Create robust_flags tensor"]
    CALC_ACCURACY -->|Yes| RESTORE_ACC["Restore robust_flags from state"]
    
    INITIAL_ACC --> ATTACK_LOOP
    RESTORE_ACC --> ATTACK_LOOP
    
    ATTACK_LOOP["For each attack in attacks_to_run"] --> CHECK_ROBUST{"num_robust > 0?"}
    CHECK_ROBUST -->|No| FINAL_CHECKS["Final validation checks"]
    CHECK_ROBUST -->|Yes| BATCH_LOOP["Process batches of robust samples"]
    
    BATCH_LOOP --> EXECUTE_ATTACK["Execute specific attack algorithm"]
    EXECUTE_ATTACK --> UPDATE_FLAGS["Update robust_flags tensor"]
    UPDATE_FLAGS --> UPDATE_STATE["state.add_run_attack()"]
    UPDATE_STATE --> ATTACK_LOOP
    
    FINAL_CHECKS --> SAVE_FINAL["state.to_disk(force=True)"]
    SAVE_FINAL --> RETURN["Return adversarial examples"]
```

Sources: [autoattack/autoattack.py:81-260](), [autoattack/state.py:11-90]()

### State Management Flow

```mermaid
flowchart LR
    subgraph "Initialization"
        A1["EvaluationState()"] --> A2["attacks_to_run: Set[str]"]
        A2 --> A3["robust_flags: None"]
        A3 --> A4["run_attacks: empty set"]
    end
    
    subgraph "During Execution"
        B1["Calculate initial accuracy"] --> B2["robust_flags = accuracy tensor"]
        B2 --> B3["state.robust_flags = robust_flags"]
        B3 --> B4["Auto-save via setter"]
        
        B5["Execute attack"] --> B6["Update robust_flags"]
        B6 --> B7["state.add_run_attack(attack)"]
        B7 --> B8["Auto-save state"]
    end
    
    subgraph "Persistence"
        C1["state.to_disk()"] --> C2["Convert to JSON-serializable dict"]
        C2 --> C3["robust_flags.cpu().tolist()"]
        C3 --> C4["Write JSON file"]
        
        C5["EvaluationState.from_disk()"] --> C6["Load JSON"]
        C6 --> C7["torch.tensor(robust_flags)"]
        C7 --> C8["Restore state object"]
    end
    
    A4 --> B1
    B8 --> C1
    C8 --> B5
```

Sources: [autoattack/state.py:21-47](), [autoattack/autoattack.py:87-99](), [autoattack/autoattack.py:124-141]()

## Attack Configuration and Selection

The orchestration system supports multiple predefined attack configurations through version settings, each optimized for different evaluation scenarios.

### Version-Based Attack Selection

| Version | Attacks | Purpose | Configuration |
|---------|---------|---------|---------------|
| `standard` | `apgd-ce`, `apgd-t`, `fab-t`, `square` | Standard robustness evaluation | Balanced speed/thoroughness |
| `plus` | `apgd-ce`, `apgd-dlr`, `fab`, `square`, `apgd-t`, `fab-t` | Extended evaluation | More comprehensive |
| `rand` | `apgd-ce`, `apgd-dlr` | Randomized defenses | EOT-enabled attacks |
| `custom` | User-defined | Flexible evaluation | Custom attack list |

The version configuration is handled by the `set_version()` method which configures attack parameters based on the chosen evaluation strategy.

```mermaid
graph TD
    INPUT["version parameter"] --> SWITCH{"version type"}
    
    SWITCH -->|"standard"| STD_CONFIG["Set standard attack list<br/>apgd.n_restarts = 1<br/>fab.n_restarts = 1<br/>square.n_queries = 5000"]
    
    SWITCH -->|"plus"| PLUS_CONFIG["Set extended attack list<br/>apgd.n_restarts = 5<br/>fab.n_restarts = 5<br/>Additional attacks enabled"]
    
    SWITCH -->|"rand"| RAND_CONFIG["Set randomized defense attacks<br/>apgd.eot_iter = 20<br/>Only gradient-based attacks"]
    
    SWITCH -->|"custom"| CUSTOM_CONFIG["Use user-provided<br/>attacks_to_run list"]
    
    STD_CONFIG --> NORM_CHECK{"norm type"}
    NORM_CHECK -->|"L1"| L1_CONFIG["apgd.use_largereps = True<br/>apgd.n_restarts = 5<br/>apgd_targeted.n_target_classes = 5"]
    NORM_CHECK -->|"Linf/L2"| DEFAULT_CONFIG["Default configurations"]
    
    L1_CONFIG --> COMPLETE
    DEFAULT_CONFIG --> COMPLETE
    PLUS_CONFIG --> COMPLETE
    RAND_CONFIG --> COMPLETE
    CUSTOM_CONFIG --> COMPLETE
    COMPLETE["attacks_to_run configured"]
```

Sources: [autoattack/autoattack.py:302-338](), [autoattack/autoattack.py:28-29](), [autoattack/autoattack.py:69-70]()

## Sequential Attack Execution

The orchestration system executes attacks sequentially, with each attack only operating on samples that remain robust after previous attacks. This approach maximizes efficiency by avoiding redundant computation.

### Attack Execution Loop

```mermaid
sequenceDiagram
    participant O as "Orchestrator"
    participant S as "EvaluationState"
    participant A as "Attack Algorithm"
    participant F as "robust_flags"
    
    loop For each attack in attacks_to_run
        O->>F: Count robust samples
        alt num_robust == 0
            O->>O: Break (all samples compromised)
        else
            O->>F: Get robust_lin_idcs
            loop For each batch of robust samples
                O->>F: Extract batch indices
                O->>O: Load batch data (x, y)
                O->>A: Execute attack.perturb(x, y)
                A-->>O: Return adversarial examples
                O->>O: Check attack success
                O->>F: Update robust_flags[false_batch] = False
                O->>S: Update state.robust_flags
            end
            O->>S: state.add_run_attack(attack)
            O->>O: Log robust accuracy
        end
    end
```

Sources: [autoattack/autoattack.py:155-241](), [autoattack/autoattack.py:162-177](), [autoattack/autoattack.py:221-229]()

### Attack Algorithm Dispatch

The orchestration system maps attack names to specific algorithm implementations and configurations:

```mermaid
graph LR
    subgraph "Attack Name Resolution"
        APGD_CE["'apgd-ce'"] --> APGD1["self.apgd.loss = 'ce'<br/>self.apgd.perturb(x, y)"]
        APGD_DLR["'apgd-dlr'"] --> APGD2["self.apgd.loss = 'dlr'<br/>self.apgd.perturb(x, y)"]
        APGD_T["'apgd-t'"] --> APGD3["self.apgd_targeted.perturb(x, y)"]
        FAB["'fab'"] --> FAB1["self.fab.targeted = False<br/>self.fab.perturb(x, y)"]
        FAB_T["'fab-t'"] --> FAB2["self.fab.targeted = True<br/>self.fab.n_restarts = 1<br/>self.fab.perturb(x, y)"]
        SQUARE["'square'"] --> SQUARE1["self.square.perturb(x, y)"]
    end
    
    subgraph "Algorithm Instances"
        APGD_INST["APGDAttack instance<br/>(self.apgd)"]
        APGD_T_INST["APGDAttack_targeted instance<br/>(self.apgd_targeted)"]
        FAB_INST["FABAttack_PT/TF instance<br/>(self.fab)"]
        SQUARE_INST["SquareAttack instance<br/>(self.square)"]
    end
    
    APGD1 --> APGD_INST
    APGD2 --> APGD_INST
    APGD3 --> APGD_T_INST
    FAB1 --> FAB_INST
    FAB2 --> FAB_INST
    SQUARE1 --> SQUARE_INST
```

Sources: [autoattack/autoattack.py:183-219](), [autoattack/autoattack.py:32-67]()

## Batch Processing and Efficiency

The orchestration system processes samples in batches to balance memory usage and computational efficiency. It dynamically adjusts batch sizes based on the number of remaining robust samples.

### Robust Sample Management

```mermaid
flowchart TD
    START["Start with robust_flags tensor"] --> COUNT["num_robust = torch.sum(robust_flags)"]
    COUNT --> CHECK{"num_robust > 0?"}
    CHECK -->|No| DONE["All samples compromised"]
    CHECK -->|Yes| INDICES["robust_lin_idcs = torch.nonzero(robust_flags)"]
    
    INDICES --> BATCHES["n_batches = ceil(num_robust / bs)"]
    BATCHES --> BATCH_LOOP["For batch_idx in range(n_batches)"]
    
    BATCH_LOOP --> EXTRACT["batch_datapoint_idcs = robust_lin_idcs[start:end]"]
    EXTRACT --> LOAD["x = x_orig[batch_datapoint_idcs]<br/>y = y_orig[batch_datapoint_idcs]"]
    LOAD --> ATTACK["Execute attack on batch"]
    ATTACK --> UPDATE["Update robust_flags for failed samples"]
    UPDATE --> NEXT_BATCH{"More batches?"}
    
    NEXT_BATCH -->|Yes| BATCH_LOOP
    NEXT_BATCH -->|No| COMPLETE["Attack complete"]
```

The system uses tensor indexing to efficiently extract only the samples that remain robust, avoiding computation on already-compromised samples.

Sources: [autoattack/autoattack.py:162-177](), [autoattack/autoattack.py:168-181]()

## Result Tracking and Aggregation

The orchestration system maintains comprehensive tracking of attack success rates and robust accuracy throughout the evaluation process.

### Accuracy Tracking

```mermaid
graph TD
    subgraph "Initial Setup"
        CLEAN["Calculate clean accuracy"] --> INIT_FLAGS["Initialize robust_flags tensor"]
        INIT_FLAGS --> CLEAN_ACC["robust_accuracy_dict['clean'] = accuracy"]
    end
    
    subgraph "Per-Attack Tracking"
        ATTACK_EXEC["Execute attack"] --> UPDATE_FLAGS["Update robust_flags"]
        UPDATE_FLAGS --> CALC_ACC["robust_accuracy = sum(robust_flags) / total"]
        CALC_ACC --> STORE_ACC["robust_accuracy_dict[attack] = accuracy"]
        STORE_ACC --> LOG_ACC["Log attack results"]
    end
    
    subgraph "Final Validation"
        ALL_COMPLETE["All attacks complete"] --> FINAL_CHECK["check_square_sr()"]
        FINAL_CHECK --> PERTURBATION_CHECK["Validate perturbation bounds"]
        PERTURBATION_CHECK --> FINAL_ACC["Log final robust accuracy"]
    end
    
    CLEAN_ACC --> ATTACK_EXEC
    LOG_ACC --> ALL_COMPLETE
```

The system tracks robust accuracy after each attack and performs final validation checks to ensure the evaluation was conducted properly.

Sources: [autoattack/autoattack.py:235-240](), [autoattack/autoattack.py:242-256](), [autoattack/autoattack.py:139-151]()

---

# Page: Attack Algorithms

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

# Page: APGD (Auto Projected Gradient Descent)

# APGD (Auto Projected Gradient Descent)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoattack/autopgd_base.py](autoattack/autopgd_base.py)

</details>



This document covers the APGD (Auto Projected Gradient Descent) attack implementation, which is one of the core gradient-based adversarial attacks in the AutoAttack framework. APGD provides adaptive projected gradient descent attacks with support for multiple norms (L∞, L2, L1) and loss functions.

For information about the broader attack orchestration system, see [Attack Orchestration](#2.2). For other attack algorithms like FAB and Square Attack, see [FAB (Fast Adaptive Boundary)](#3.2) and [Square Attack](#3.3).

## Algorithm Overview

APGD implements an adaptive variant of Projected Gradient Descent (PGD) with several key improvements over standard PGD:

- **Adaptive step size**: Automatically reduces step size when attack progress stagnates
- **Multiple norm support**: Native support for L∞, L2, and L1 perturbation constraints  
- **Oscillation detection**: Identifies when the attack is oscillating and reduces step size accordingly
- **Multiple restart capability**: Runs multiple random initializations to improve success rate
- **EOT integration**: Supports Expectation over Transformation for randomized defenses

## Class Architecture

```mermaid
graph TD
    subgraph "APGD Implementation"
        APGDAttack["APGDAttack<br/>Main untargeted attack"]
        APGDTargeted["APGDAttack_targeted<br/>Targeted variant"]
        L1Proj["L1_projection<br/>L1 norm projection function"]
    end
    
    subgraph "Loss Functions"
        DLRLoss["dlr_loss<br/>Difference of Logits Ratio"]
        DLRTargeted["dlr_loss_targeted<br/>Targeted DLR loss"]
        CETargeted["ce_loss_targeted<br/>Targeted cross-entropy"]
    end
    
    subgraph "Core Methods"
        AttackRun["attack_single_run<br/>Single attack execution"]
        Perturb["perturb<br/>Main entry point"]
        CheckOsc["check_oscillation<br/>Step size adaptation"]
        Normalize["normalize<br/>Gradient normalization"]
    end
    
    APGDTargeted --> APGDAttack
    APGDAttack --> AttackRun
    APGDAttack --> Perturb
    APGDAttack --> CheckOsc
    APGDAttack --> Normalize
    APGDAttack --> DLRLoss
    APGDTargeted --> DLRTargeted
    APGDTargeted --> CETargeted
    AttackRun --> L1Proj
```

Sources: [autoattack/autopgd_base.py:89-687]()

## Core Attack Process

The APGD attack follows a structured multi-phase process with adaptive mechanisms:

```mermaid
flowchart TD
    Start["perturb() entry point"] --> Init["Initialize parameters<br/>init_hyperparam()"]
    Init --> Restart["For each restart"]
    
    Restart --> InitAdv["Random initialization<br/>or custom x_init"]
    InitAdv --> SingleRun["attack_single_run()"]
    
    subgraph "Single Attack Run"
        GradStep["Gradient step<br/>Different per norm"]
        Project["Project to norm ball<br/>Clamp to valid range"]
        Forward["Forward pass<br/>Compute loss and gradients"]
        CheckProgress["Check oscillation<br/>check_oscillation()"]
        AdaptStep["Adapt step size<br/>if oscillating"]
    end
    
    SingleRun --> GradStep
    GradStep --> Project
    Project --> Forward
    Forward --> CheckProgress
    CheckProgress --> AdaptStep
    AdaptStep --> GradStep
    
    SingleRun --> UpdateBest["Update best adversarial<br/>examples found"]
    UpdateBest --> Restart
    Restart --> Return["Return adversarial<br/>examples"]
```

Sources: [autoattack/autopgd_base.py:445-541](), [autoattack/autopgd_base.py:201-443]()

## Norm-Specific Implementations

APGD implements different projection and gradient step mechanisms for each supported norm:

### L∞ Norm Implementation

For L∞ attacks, the algorithm uses sign-based gradient steps with box constraints:

```mermaid
graph LR
    subgraph "L∞ Attack Steps"
        GradSign["x_adv + step_size * sign(grad)"]
        BoxClamp["Clamp to [x-eps, x+eps]"]
        RangeClamp["Clamp to [0, 1]"]
        Momentum["Apply momentum term"]
    end
    
    GradSign --> BoxClamp
    BoxClamp --> RangeClamp  
    RangeClamp --> Momentum
```

The step size adaptation uses oscillation detection over a sliding window of loss values.

Sources: [autoattack/autopgd_base.py:328-334]()

### L2 Norm Implementation  

For L2 attacks, gradients are normalized and projected onto the L2 ball:

```mermaid
graph LR
    subgraph "L2 Attack Steps"
        NormGrad["step_size * normalize(grad)"]
        L2Project["Project to L2 ball<br/>radius = eps"]
        RangeClamp["Clamp to [0, 1]"]
        Momentum["Apply momentum term"]
    end
    
    NormGrad --> L2Project
    L2Project --> RangeClamp
    RangeClamp --> Momentum
```

Sources: [autoattack/autopgd_base.py:336-344]()

### L1 Norm Implementation

L1 attacks use sparse gradients and custom projection via the `L1_projection` function:

```mermaid
graph TD
    subgraph "L1 Attack Process"
        TopK["Select top-k gradient<br/>components by magnitude"]
        SparseGrad["Create sparse gradient<br/>sparsegrad = grad * mask"]
        StepL1["Step with L1-normalized<br/>sparse gradient"]
        L1Proj["L1_projection()<br/>Project to L1 ball"]
    end
    
    subgraph "L1_projection Function"
        BinarySearch["Binary search for<br/>optimal projection"]
        Constraints["Satisfy box constraints<br/>[0, 1] and L1 bound"]
    end
    
    TopK --> SparseGrad
    SparseGrad --> StepL1
    StepL1 --> L1Proj
    L1Proj --> BinarySearch
    BinarySearch --> Constraints
```

The L1 projection uses a sophisticated binary search algorithm to find the optimal projection that satisfies both the L1 norm constraint and box constraints.

Sources: [autoattack/autopgd_base.py:346-357](), [autoattack/autopgd_base.py:19-83]()

## Loss Functions

APGD supports multiple loss functions for different attack scenarios:

| Loss Function | Usage | Implementation |
|---------------|--------|----------------|
| `ce` | Standard untargeted attacks | Cross-entropy loss |
| `dlr` | Robust untargeted attacks | Difference of Logits Ratio |
| `dlr-targeted` | Targeted attacks | Targeted DLR variant |
| `ce-targeted` | Alternative targeted | Targeted cross-entropy |

### DLR Loss Implementation

The Difference of Logits Ratio (DLR) loss is designed to be more effective against robust models:

```mermaid
graph LR
    subgraph "DLR Loss Computation"
        SortLogits["Sort logits by value"]
        CheckCorrect["Check if prediction<br/>matches true label"]
        ComputeDLR["DLR = -(correct_logit - second_highest)<br/>/ (highest - third_highest)"]
    end
    
    SortLogits --> CheckCorrect
    CheckCorrect --> ComputeDLR
```

Sources: [autoattack/autopgd_base.py:191-197](), [autoattack/autopgd_base.py:595-600]()

## Configuration Parameters

The `APGDAttack` class supports extensive configuration through its constructor:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `predict` | Model forward function | Required |
| `n_iter` | Number of iterations | 100 |
| `norm` | Perturbation norm | 'Linf' |
| `n_restarts` | Random restarts | 1 |
| `eps` | Perturbation bound | Required |
| `loss` | Loss function type | 'ce' |
| `eot_iter` | EOT iterations | 1 |
| `rho` | Step size reduction factor | 0.75 |
| `verbose` | Enable logging | False |
| `is_tf_model` | TensorFlow model flag | False |

### Adaptive Parameters

APGD automatically sets several adaptive parameters based on the total iterations:

```mermaid
graph TD
    subgraph "Adaptive Parameter Setting"
        TotalIter["n_iter (total iterations)"]
        
        Iter2["n_iter_2 = max(0.22 * n_iter, 1)<br/>First checkpoint"]
        IterMin["n_iter_min = max(0.06 * n_iter, 1)<br/>Minimum checkpoint"]
        SizeDecr["size_decr = max(0.03 * n_iter, 1)<br/>Checkpoint reduction"]
    end
    
    TotalIter --> Iter2
    TotalIter --> IterMin  
    TotalIter --> SizeDecr
```

Sources: [autoattack/autopgd_base.py:105-156]()

## Framework Integration

APGD integrates with both PyTorch and TensorFlow models through conditional logic:

```mermaid
graph TD
    subgraph "Framework Support"
        ModelCheck{"`is_tf_model`<br/>flag check"}
        
        PyTorchPath["PyTorch Path<br/>Direct autograd<br/>torch.autograd.grad()"]
        TensorFlowPath["TensorFlow Path<br/>Model adapter methods<br/>get_logits_loss_grad_*()"]
    end
    
    ModelCheck -->|False| PyTorchPath
    ModelCheck -->|True| TensorFlowPath
```

For TensorFlow models, APGD delegates gradient computation to specialized adapter methods that handle TensorFlow's gradient computation mechanisms.

Sources: [autoattack/autopgd_base.py:239-281](), [autoattack/autopgd_base.py:364-378]()

## Targeted Attack Variant

The `APGDAttack_targeted` class extends the base APGD implementation for targeted attacks:

- **Multiple target classes**: Iterates through target classes ranked by model confidence
- **Targeted DLR loss**: Uses modified DLR loss that encourages misclassification to specific targets  
- **Same core algorithm**: Inherits all adaptive mechanisms from the base class

The targeted variant systematically tries different target classes (2nd highest confidence, 3rd highest, etc.) to maximize attack success rate.

Sources: [autoattack/autopgd_base.py:566-687]()

---

# Page: FAB (Fast Adaptive Boundary)

# FAB (Fast Adaptive Boundary)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoattack/fab_base.py](autoattack/fab_base.py)
- [autoattack/fab_projections.py](autoattack/fab_projections.py)
- [autoattack/fab_pt.py](autoattack/fab_pt.py)
- [autoattack/fab_tf.py](autoattack/fab_tf.py)
- [autoattack/other_utils.py](autoattack/other_utils.py)
- [autoattack/square.py](autoattack/square.py)

</details>



This document covers the Fast Adaptive Boundary (FAB) attack implementation in AutoAttack, a gradient-based adversarial attack that works by finding the decision boundary of neural networks. FAB supports multiple Lp norms (L∞, L2, L1) and both targeted and untargeted attack variants across PyTorch and TensorFlow frameworks.

For information about other gradient-based attacks, see [APGD (Auto Projected Gradient Descent)](#3.1). For black-box attacks, see [Square Attack](#3.3).

## Architecture Overview

The FAB attack implementation follows an inheritance-based architecture with framework-specific implementations extending a common base class.

### Class Hierarchy

```mermaid
classDiagram
    class FABAttack {
        +norm: str
        +n_restarts: int
        +n_iter: int
        +eps: float
        +alpha_max: float
        +eta: float
        +beta: float
        +attack_single_run(x, y)
        +perturb(x, y)
        +_predict_fn(x)*
        +get_diff_logits_grads_batch(imgs, la)*
    }
    
    class FABAttack_PT {
        +predict: function
        +_predict_fn(x)
        +get_diff_logits_grads_batch(imgs, la)
        +get_diff_logits_grads_batch_targeted(imgs, la, la_target)
    }
    
    class FABAttack_TF {
        +model: TF_model
        +_predict_fn(x)
        +get_diff_logits_grads_batch(imgs, la)
        +get_diff_logits_grads_batch_targeted(imgs, la, la_target)
    }
    
    FABAttack <|-- FABAttack_PT
    FABAttack <|-- FABAttack_TF
    
    note for FABAttack "Base class with shared algorithm logic"
    note for FABAttack_PT "PyTorch implementation with direct gradient computation"
    note for FABAttack_TF "TensorFlow implementation using model adapter"
```

Sources: [autoattack/fab_base.py:23-330](), [autoattack/fab_pt.py:20-115](), [autoattack/fab_tf.py:17-88]()

### Core Algorithm Components

```mermaid
flowchart TD
    A["FABAttack.perturb()"] --> B["Multiple Restarts Loop"]
    B --> C["attack_single_run()"]
    C --> D["Initialize x1 from im2"]
    D --> E{"use_rand_start?"}
    E -->|Yes| F["Add Random Perturbation"]
    E -->|No| G["Use Clean Image"]
    F --> H["Main Iteration Loop"]
    G --> H
    H --> I["get_diff_logits_grads_batch()"]
    I --> J["Compute Distance to Decision Boundary"]
    J --> K{"norm type"}
    K -->|Linf| L["projection_linf()"]
    K -->|L2| M["projection_l2()"]
    K -->|L1| N["projection_l1()"]
    L --> O["Update x1 with Projections"]
    M --> O
    N --> O
    O --> P["Check Adversarial Success"]
    P --> Q{"Adversarial?"}
    Q -->|Yes| R["Update Best Adversarial"]
    Q -->|No| S["Continue Iteration"]
    R --> T{"More Iterations?"}
    S --> T
    T -->|Yes| H
    T -->|No| U["Return Best Adversarial"]
```

Sources: [autoattack/fab_base.py:265-329](), [autoattack/fab_base.py:83-263](), [autoattack/fab_projections.py:7-162]()

## Framework-Specific Implementations

### PyTorch Implementation (`FABAttack_PT`)

The PyTorch implementation in `FABAttack_PT` directly computes gradients using PyTorch's autograd system.

**Key Methods:**
- `_predict_fn(x)`: Direct forward pass through the `predict` function [autoattack/fab_pt.py:68-69]()
- `get_diff_logits_grads_batch(imgs, la)`: Computes gradients for all classes using backward passes [autoattack/fab_pt.py:77-98]()
- `get_diff_logits_grads_batch_targeted(imgs, la, la_target)`: Specialized gradient computation for targeted attacks [autoattack/fab_pt.py:100-114]()

**Gradient Computation Process:**
```mermaid
sequenceDiagram
    participant Attack as "FABAttack_PT"
    participant Model as "PyTorch Model"
    participant Autograd as "torch.autograd"
    
    Attack->>Model: predict(im) with requires_grad=True
    Model->>Attack: logits tensor y
    loop For each class
        Attack->>Autograd: y.backward(grad_mask)
        Autograd->>Attack: gradients via im.grad.data
    end
    Attack->>Attack: Compute df, dg differences
```

Sources: [autoattack/fab_pt.py:77-98](), [autoattack/other_utils.py:51-58]()

### TensorFlow Implementation (`FABAttack_TF`)

The TensorFlow implementation uses model adapter methods for gradient computation.

**Key Methods:**
- `_predict_fn(x)`: Calls `model.predict(x)` through the adapter [autoattack/fab_tf.py:65-66]()
- `get_diff_logits_grads_batch(imgs, la)`: Uses `model.grad_logits()` for gradient computation [autoattack/fab_tf.py:74-80]()
- `get_diff_logits_grads_batch_targeted(imgs, la, la_target)`: Uses `model.get_grad_diff_logits_target()` [autoattack/fab_tf.py:82-87]()

Sources: [autoattack/fab_tf.py:65-87]()

## Algorithm Parameters

The FAB attack is configured through several key parameters that control its behavior:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `norm` | 'Linf' | Lp-norm constraint ('Linf', 'L2', 'L1') |
| `n_restarts` | 1 | Number of random restarts |
| `n_iter` | 100 | Maximum iterations per restart |
| `eps` | norm-dependent | Perturbation budget (0.3 for Linf, 1.0 for L2, 5.0 for L1) |
| `alpha_max` | 0.1 | Maximum step size scaling factor |
| `eta` | 1.05 | Overshooting parameter |
| `beta` | 0.9 | Backward step scaling factor |
| `targeted` | False | Whether to perform targeted attacks |
| `n_target_classes` | 9 | Number of target classes for targeted attacks |

Sources: [autoattack/fab_base.py:37-66](), [autoattack/fab_base.py:20]()

## Projection Functions

The FAB attack uses specialized projection functions to maintain norm constraints while finding the decision boundary. These are implemented in `fab_projections.py`:

### Projection Types

```mermaid
graph TD
    A["Projection Functions"] --> B["projection_linf()"]
    A --> C["projection_l2()"]
    A --> D["projection_l1()"]
    
    B --> E["Binary Search Algorithm"]
    B --> F["Clamps to [-eps, eps] box"]
    
    C --> G["Quadratic Programming Solution"]
    C --> H["Projects to L2 ball"]
    
    D --> I["Linear Programming Solution"]
    D --> J["Projects to L1 ball"]
    
    E --> K["O(n log n) complexity"]
    G --> K
    I --> K
```

**Function Signatures:**
- `projection_linf(points_to_project, w_hyperplane, b_hyperplane)` [autoattack/fab_projections.py:7-59]()
- `projection_l2(points_to_project, w_hyperplane, b_hyperplane)` [autoattack/fab_projections.py:62-114]()
- `projection_l1(points_to_project, w_hyperplane, b_hyperplane)` [autoattack/fab_projections.py:117-162]()

Sources: [autoattack/fab_projections.py:1-162]()

## Attack Execution Flow

The FAB attack follows a systematic approach to find adversarial examples by iteratively moving toward the decision boundary:

### Single Run Process

```mermaid
flowchart TD
    A["attack_single_run()"] --> B["Input Validation"]
    B --> C["Initialize Variables"]
    C --> D{"use_rand_start?"}
    D -->|Yes| E["Add Norm-specific Random Noise"]
    D -->|No| F["Start from Clean Image"]
    
    E --> G["Main Loop (n_iter)"]
    F --> G
    
    G --> H["Compute Logit Differences"]
    H --> I["Compute Gradient Differences"]
    I --> J["Calculate Distance to Boundary"]
    J --> K["Find Closest Class Boundary"]
    K --> L["Apply Norm-specific Projection"]
    L --> M["Update Current Point"]
    M --> N["Check Adversarial Success"]
    N --> O{"Found Adversarial?"}
    O -->|Yes| P["Update Best Result"]
    O -->|No| Q["Continue"]
    P --> R{"More Iterations?"}
    Q --> R
    R -->|Yes| G
    R -->|No| S["Return Best Adversarial"]
```

**Key Code Sections:**
- Random initialization: [autoattack/fab_base.py:130-161]()
- Main iteration loop: [autoattack/fab_base.py:164-251]()
- Distance computation: [autoattack/fab_base.py:170-183]()
- Projection application: [autoattack/fab_base.py:190-204]()

Sources: [autoattack/fab_base.py:83-263]()

### Multi-Restart Orchestration

The `perturb()` method manages multiple restarts and targeted attack variants:

```mermaid
flowchart TD
    A["perturb(x, y)"] --> B["Initialize Adversarial Tensor"]
    B --> C{"targeted?"}
    C -->|No| D["Untargeted Loop"]
    C -->|Yes| E["Targeted Loop"]
    
    D --> F["For each restart"]
    F --> G["Select Remaining Samples"]
    G --> H["attack_single_run()"]
    H --> I["Update Success Mask"]
    I --> J{"More Restarts?"}
    J -->|Yes| F
    J -->|No| K["Return Final Results"]
    
    E --> L["For each target class"]
    L --> M["For each restart"]
    M --> N["Select Remaining Samples"]
    N --> O["attack_single_run(targeted=True)"]
    O --> P["Update Success Mask"]
    P --> Q{"More Classes/Restarts?"}
    Q -->|Yes| L
    Q -->|No| K
```

Sources: [autoattack/fab_base.py:265-329]()

## Integration with AutoAttack

FAB is integrated into the main AutoAttack framework as one of the standard attacks. The framework automatically selects the appropriate implementation based on the model type:

- For PyTorch models: `FABAttack_PT` with direct function passing
- For TensorFlow models: `FABAttack_TF` with model adapter integration

The attack is typically used in the "fab-t" (targeted FAB) configuration within AutoAttack's standard evaluation suite.

Sources: [autoattack/fab_base.py:23-66](), [autoattack/fab_pt.py:35-66](), [autoattack/fab_tf.py:32-63]()

---

# Page: Square Attack

# Square Attack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoattack/fab_base.py](autoattack/fab_base.py)
- [autoattack/square.py](autoattack/square.py)

</details>



This document covers the Square Attack implementation in the AutoAttack framework, a query-efficient black-box adversarial attack algorithm. Square Attack is one of the four core attack methods used by AutoAttack for robustness evaluation. For information about other attack algorithms, see [APGD](#3.1) and [FAB](#3.2). For the overall attack orchestration system, see [Attack Orchestration](#2.2).

## Overview

Square Attack is a black-box adversarial attack that generates adversarial examples by iteratively modifying random square regions of input images. Unlike gradient-based attacks such as APGD and FAB, Square Attack operates without requiring gradient information, making it suitable for evaluating defenses that obfuscate or mask gradients.

The attack is based on the principle of query efficiency - it aims to find adversarial examples with minimal queries to the target model. It supports L∞, L2, and L1 norm constraints and can operate in both targeted and untargeted modes.

```mermaid
graph TD
    subgraph "Square Attack Core Components"
        SA["SquareAttack Class"]
        PERTURB["perturb()"]
        ASR["attack_single_run()"]
        MAL["margin_and_loss()"]
    end
    
    subgraph "Scheduling System"
        PS["p_selection()"]
        PINI["p_init parameter"]
        RESC["rescale_schedule"]
    end
    
    subgraph "Perturbation Generation"
        ETA["eta()"]
        ETARECT["eta_rectangles()"]
        NORM["normalize()"]
        PROJ["L1_projection()"]
    end
    
    subgraph "Query Management"
        NQUERIES["n_queries parameter"]
        COUNTER["n_queries tracking"]
        RESTART["n_restarts parameter"]
    end
    
    SA --> PERTURB
    PERTURB --> ASR
    ASR --> MAL
    ASR --> PS
    ASR --> ETA
    ASR --> NORM
    
    PS --> PINI
    PS --> RESC
    ETA --> ETARECT
    
    NQUERIES --> COUNTER
    RESTART --> ASR
```

Sources: [autoattack/square.py:20-66]()

## Algorithm Structure

The Square Attack algorithm follows a multi-restart iterative approach where each restart attempts to find adversarial examples by modifying square regions of the input image.

### Main Algorithm Flow

```mermaid
flowchart TD
    START["Input: x, y, model"] --> INIT["Initialize hyperparameters"]
    INIT --> RESTART_LOOP["For each restart"]
    
    RESTART_LOOP --> SELECT_SAMPLES["Select samples to attack<br/>(acc.nonzero())"]
    SELECT_SAMPLES --> INIT_BEST["Initialize x_best<br/>(random perturbation)"]
    
    INIT_BEST --> QUERY_LOOP["For each query iteration"]
    QUERY_LOOP --> SELECT_P["p_selection(i_iter)"]
    SELECT_P --> CALC_S["Calculate square size s"]
    CALC_S --> SELECT_REGION["Random square position<br/>(vh, vw)"]
    
    SELECT_REGION --> GEN_DELTA["Generate perturbation<br/>(norm-specific)"]
    GEN_DELTA --> APPLY_PERT["Apply perturbation"]
    APPLY_PERT --> EVAL_MARGIN["margin_and_loss()"]
    
    EVAL_MARGIN --> UPDATE_BEST["Update x_best if improved"]
    UPDATE_BEST --> CHECK_SUCCESS["Check if successful"]
    
    CHECK_SUCCESS -->|Continue| QUERY_LOOP
    CHECK_SUCCESS -->|All successful| NEXT_RESTART
    CHECK_SUCCESS -->|Max queries| NEXT_RESTART
    
    NEXT_RESTART --> RESTART_LOOP
    RESTART_LOOP -->|Done| RETURN["Return adversarial examples"]
```

Sources: [autoattack/square.py:549-618](), [autoattack/square.py:221-547]()

### Norm-Specific Implementation

The Square Attack implements different strategies for each supported norm constraint:

| Norm | Perturbation Strategy | Key Methods |
|------|----------------------|-------------|
| L∞ | Random ±ε values in square regions | Direct clamping [autoattack/square.py:233-304]() |
| L2 | Structured patterns with normalization | `eta()`, `normalize()` [autoattack/square.py:305-421]() |
| L1 | Similar to L2 with L1 projection | `L1_projection()` [autoattack/square.py:422-546]() |

## Core Components

### SquareAttack Class

The main `SquareAttack` class encapsulates all attack functionality and configuration:

```mermaid
classDiagram
    class SquareAttack {
        +predict: function
        +norm: str
        +n_queries: int
        +eps: float
        +p_init: float
        +n_restarts: int
        +targeted: bool
        +loss: str
        +rescale_schedule: bool
        
        +__init__(predict, norm, n_queries, eps, p_init, n_restarts, seed, verbose, targeted, loss, resc_schedule, device)
        +perturb(x, y) tensor
        +attack_single_run(x, y) tuple
        +margin_and_loss(x, y) tuple
        +p_selection(it) float
        +eta(s) tensor
        +eta_rectangles(x, y) tensor
        +normalize(x) tensor
        +lp_norm(x) tensor
        +init_hyperparam(x) void
        +random_target_classes(y_pred, n_classes) tensor
    }
```

Sources: [autoattack/square.py:36-66]()

### Square Size Scheduling

The attack uses an adaptive scheduling system to decrease square size over iterations:

```mermaid
graph LR
    subgraph "p_selection() Schedule"
        IT["Iteration i_iter"] --> RESCALE{"`rescale_schedule?`"}
        RESCALE -->|Yes| NORM_IT["it = i_iter/n_queries * 10000"]
        RESCALE -->|No| DIRECT_IT["it = i_iter"]
        
        NORM_IT --> RANGES
        DIRECT_IT --> RANGES
        
        RANGES["Schedule Ranges:<br/>≤10: p_init<br/>≤50: p_init/2<br/>≤200: p_init/4<br/>≤500: p_init/8<br/>≤1000: p_init/16<br/>≤2000: p_init/32<br/>≤4000: p_init/64<br/>≤6000: p_init/128<br/>≤8000: p_init/256<br/>>8000: p_init/512"]
        
        RANGES --> CALC_S["s = max(round(sqrt(p * n_features / c)), 1)"]
        CALC_S --> CLAMP_S["s = min(s, min(h, w))"]
    end
```

Sources: [autoattack/square.py:192-219](), [autoattack/square.py:254-256]()

### Perturbation Generation by Norm

#### L∞ Norm Strategy

For L∞ attacks, the algorithm uses simple random perturbations within epsilon bounds:

```mermaid
graph TD
    subgraph "L∞ Perturbation Process"
        INIT_RAND["Initial random perturbation<br/>x_best = clamp(x + eps * random_choice)"]
        ITER_START["Select square region (vh, vw, s)"]
        CREATE_DELTA["new_deltas = 2*eps*random_choice([c,1,1])"]
        APPLY_SQUARE["Apply to square region<br/>new_deltas[:, vh:vh+s, vw:vw+s]"]
        PROJECT["x_new = clamp(x_best + new_deltas, x-eps, x+eps)"]
        CLAMP_FINAL["x_new = clamp(x_new, 0, 1)"]
    end
    
    INIT_RAND --> ITER_START
    ITER_START --> CREATE_DELTA
    CREATE_DELTA --> APPLY_SQUARE
    APPLY_SQUARE --> PROJECT
    PROJECT --> CLAMP_FINAL
```

Sources: [autoattack/square.py:233-266]()

#### L2 Norm Strategy

For L2 attacks, the algorithm uses structured perturbation patterns:

```mermaid
graph TD
    subgraph "L2 Perturbation Process"
        INIT_PATTERN["Initialize with eta() patterns<br/>delta_init grid"]
        NORMALIZE_INIT["x_best = clamp(x + normalize(delta_init)*eps)"]
        
        SELECT_REGIONS["Select two square regions<br/>(vh,vw) and (vh2,vw2)"]
        COMPUTE_NORMS["Compute current norms<br/>norms_window_1, norms_image"]
        
        CREATE_NEW["new_deltas = eta(s) * random_choice"]
        ADD_OLD["new_deltas += old_deltas/norm"]
        RENORMALIZE["Renormalize to maintain L2 constraint"]
        
        APPLY_MASK["Apply to selected regions<br/>Zero out second region"]
        FINAL_NORM["x_new = clamp(x + normalize(delta)*eps)"]
    end
    
    INIT_PATTERN --> NORMALIZE_INIT
    NORMALIZE_INIT --> SELECT_REGIONS
    SELECT_REGIONS --> COMPUTE_NORMS
    COMPUTE_NORMS --> CREATE_NEW
    CREATE_NEW --> ADD_OLD
    ADD_OLD --> RENORMALIZE
    RENORMALIZE --> APPLY_MASK
    APPLY_MASK --> FINAL_NORM
```

Sources: [autoattack/square.py:305-380](), [autoattack/square.py:172-190]()

### Loss and Margin Computation

The attack uses margin-based optimization to guide the search:

```mermaid
graph LR
    subgraph "margin_and_loss() Function"
        INPUT["Input: x, y"] --> LOGITS["logits = predict(x)"]
        LOGITS --> XENT["xent = CrossEntropy(logits, y)"]
        LOGITS --> EXTRACT["y_corr = logits[u, y]<br/>y_others = max(logits without y_corr)"]
        
        EXTRACT --> TARGETED_CHECK{"`targeted?`"}
        TARGETED_CHECK -->|No| UNTARGETED["margin = y_corr - y_others<br/>loss = margin (or -xent)"]
        TARGETED_CHECK -->|Yes| TARGETED["margin = y_others - y_corr<br/>loss = xent"]
        
        UNTARGETED --> RETURN["Return: margin, loss"]
        TARGETED --> RETURN
    end
```

Sources: [autoattack/square.py:68-86]()

## Integration with AutoAttack

Square Attack integrates with the main AutoAttack system as one of the standard attack methods:

```mermaid
graph TD
    subgraph "AutoAttack Integration"
        AA["AutoAttack Class"] --> SQUARE_INIT["Initialize SquareAttack"]
        SQUARE_INIT --> SQUARE_CONFIG["Configure: norm, eps, n_queries"]
        SQUARE_CONFIG --> SQUARE_RUN["Run attack on remaining samples"]
        
        subgraph "Attack Sequence"
            APGD_CE["APGD-CE"] --> APGD_T["APGD-T"]
            APGD_T --> FAB_T["FAB-T"]
            FAB_T --> SQUARE["Square Attack"]
        end
        
        ROBUST_FLAGS["robust_flags tensor"] --> SQUARE_RUN
        SQUARE_RUN --> UPDATE_FLAGS["Update robust_flags"]
        UPDATE_FLAGS --> SAVE_STATE["Save to EvaluationState"]
    end
    
    AA --> APGD_CE
```

Sources: Based on AutoAttack orchestration patterns

## Configuration Parameters

The Square Attack supports extensive configuration through its constructor parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `predict` | function | Required | Model prediction function |
| `norm` | str | 'Linf' | Norm constraint ('Linf', 'L2', 'L1') |
| `n_queries` | int | 5000 | Maximum queries per restart |
| `eps` | float | None | Perturbation budget (norm-dependent) |
| `p_init` | float | 0.8 | Initial square size parameter |
| `n_restarts` | int | 1 | Number of random restarts |
| `targeted` | bool | False | Targeted vs untargeted attack |
| `loss` | str | 'margin' | Loss function ('margin', 'ce') |
| `resc_schedule` | bool | True | Enable adaptive scheduling |

Sources: [autoattack/square.py:36-49]()

### Query Efficiency Features

Square Attack includes several mechanisms for query efficiency:

- **Adaptive square sizing**: Starts with large squares and progressively reduces size
- **Early stopping**: Terminates when all samples are misclassified  
- **Selective sampling**: Only attacks samples that remain correctly classified
- **Progress tracking**: Monitors success rate and query consumption

Sources: [autoattack/square.py:290-303](), [autoattack/square.py:404-420](), [autoattack/square.py:526-545]()

---

# Page: Framework Integration

# Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoattack/fab_projections.py](autoattack/fab_projections.py)
- [autoattack/fab_pt.py](autoattack/fab_pt.py)
- [autoattack/other_utils.py](autoattack/other_utils.py)
- [autoattack/utils_tf.py](autoattack/utils_tf.py)
- [autoattack/utils_tf2.py](autoattack/utils_tf2.py)

</details>



This document explains how AutoAttack provides unified adversarial attack capabilities across different machine learning frameworks through adapter patterns and direct integration. AutoAttack supports PyTorch models natively and TensorFlow models (both 1.x and 2.x) through specialized adapter classes that handle framework-specific operations and data format conversions.

For information about the specific attack algorithms that leverage this framework integration, see [Attack Algorithms](#3). For examples of using AutoAttack with different frameworks, see [Examples and Tutorials](#7).

## Architecture Overview

AutoAttack implements framework integration through a combination of direct support and adapter patterns, enabling a unified interface regardless of the underlying ML framework:

```mermaid
graph TB
    subgraph UserModels["User Model Space"]
        PT_MODEL["PyTorch Models<br/>torch.nn.Module"]
        TF1_MODEL["TensorFlow 1.x Models<br/>Session-based"]
        TF2_MODEL["TensorFlow 2.x Models<br/>tf.keras.Model"]
    end
    
    subgraph AdapterLayer["Adapter Layer"]
        PT_DIRECT["Direct Integration<br/>NCHW format"]
        TF1_ADAPTER["utils_tf.ModelAdapter<br/>Session management"]
        TF2_ADAPTER["utils_tf2.ModelAdapter<br/>GradientTape"]
    end
    
    subgraph CommonInterface["Unified Interface"]
        PREDICT["predict(x)"]
        GRAD_LOGITS["grad_logits(x)"]
        GRAD_XENT["get_logits_loss_grad_xent(x, y)"]
        GRAD_DLR["get_logits_loss_grad_dlr(x, y)"]
        GRAD_TARGET["get_logits_loss_grad_target(x, y, y_target)"]
    end
    
    subgraph AttackLayer["Attack Implementation Layer"]
        FAB_PT["FABAttack_PT"]
        APGD["APGDAttack"]
        SQUARE["SquareAttack"]
    end
    
    PT_MODEL --> PT_DIRECT
    TF1_MODEL --> TF1_ADAPTER
    TF2_MODEL --> TF2_ADAPTER
    
    PT_DIRECT --> PREDICT
    TF1_ADAPTER --> PREDICT
    TF2_ADAPTER --> PREDICT
    
    PREDICT --> GRAD_LOGITS
    PREDICT --> GRAD_XENT
    PREDICT --> GRAD_DLR
    PREDICT --> GRAD_TARGET
    
    GRAD_LOGITS --> FAB_PT
    GRAD_XENT --> APGD
    GRAD_DLR --> APGD
    GRAD_TARGET --> FAB_PT
```

**Sources:** [autoattack/fab_pt.py:20-70](), [autoattack/utils_tf.py:5-42](), [autoattack/utils_tf2.py:5-42]()

## PyTorch Integration

PyTorch models are supported directly without requiring adapter classes. Attack implementations like `FABAttack_PT` work directly with PyTorch tensors and operations:

```mermaid
graph LR
    subgraph PyTorchFlow["PyTorch Integration Flow"]
        PT_INPUT["PyTorch Model<br/>torch.nn.Module"]
        PT_PREDICT["model.forward()"]
        PT_GRAD["torch.autograd"]
        PT_ATTACKS["Attack Classes<br/>FABAttack_PT"]
    end
    
    PT_INPUT --> PT_PREDICT
    PT_PREDICT --> PT_GRAD
    PT_GRAD --> PT_ATTACKS
    
    subgraph DataFormat["Data Format"]
        NCHW["NCHW<br/>[batch, channels, height, width]"]
    end
    
    PT_INPUT --> NCHW
```

Key characteristics of PyTorch integration:

| Component | Implementation | Key Features |
|-----------|----------------|--------------|
| **Model Interface** | Direct `predict` function | No wrapper required |
| **Data Format** | NCHW (channels first) | Native PyTorch format |
| **Gradient Computation** | `torch.autograd` | Native automatic differentiation |
| **Memory Management** | PyTorch tensors | GPU/CPU handling automatic |

**Sources:** [autoattack/fab_pt.py:35-70]()

## TensorFlow Integration

TensorFlow models require adapter classes that handle framework-specific operations and provide the unified interface expected by AutoAttack's attack algorithms.

### TensorFlow 1.x Adapter

The `utils_tf.ModelAdapter` class provides TensorFlow 1.x integration through session-based operations:

```mermaid
graph TB
    subgraph TF1_Integration["TensorFlow 1.x Integration"]
        TF1_SESS["tf.Session"]
        TF1_PLACEHOLDERS["tf.placeholders<br/>x_input, y_input, y_target"]
        TF1_OPS["Pre-computed Operations<br/>logits, grads, losses"]
        TF1_ADAPTER["utils_tf.ModelAdapter"]
    end
    
    subgraph TF1_Methods["ModelAdapter Methods"]
        TF1_PREDICT["predict(x)"]
        TF1_GRAD_LOGITS["grad_logits(x)"]
        TF1_GRAD_XENT["get_logits_loss_grad_xent(x, y)"]
        TF1_GRAD_DLR["get_logits_loss_grad_dlr(x, y)"]
    end
    
    subgraph DataConversion["Data Format Conversion"]
        PT_TENSOR["PyTorch Tensor<br/>NCHW"]
        NP_ARRAY["NumPy Array<br/>NHWC"]
        TF1_FEED["Feed Dict"]
    end
    
    TF1_SESS --> TF1_PLACEHOLDERS
    TF1_PLACEHOLDERS --> TF1_OPS
    TF1_OPS --> TF1_ADAPTER
    
    TF1_ADAPTER --> TF1_PREDICT
    TF1_ADAPTER --> TF1_GRAD_LOGITS
    TF1_ADAPTER --> TF1_GRAD_XENT
    TF1_ADAPTER --> TF1_GRAD_DLR
    
    PT_TENSOR --> NP_ARRAY
    NP_ARRAY --> TF1_FEED
    TF1_FEED --> TF1_SESS
```

Key implementation details:

- **Session Management**: Uses `tf.Session` for computation [autoattack/utils_tf.py:8]()
- **Pre-computed Gradients**: Gradients are computed once during initialization for efficiency [autoattack/utils_tf.py:14-18]()
- **Data Format Conversion**: Uses `np.moveaxis` to convert between NCHW and NHWC formats [autoattack/utils_tf.py:43-44]()

**Sources:** [autoattack/utils_tf.py:5-89]()

### TensorFlow 2.x Adapter

The `utils_tf2.ModelAdapter` class provides TensorFlow 2.x integration using eager execution and `GradientTape`:

```mermaid
graph TB
    subgraph TF2_Integration["TensorFlow 2.x Integration"]
        TF2_MODEL["tf.keras.Model"]
        TF2_TAPE["tf.GradientTape"]
        TF2_EAGER["Eager Execution"]
        TF2_ADAPTER["utils_tf2.ModelAdapter"]
    end
    
    subgraph TF2_Methods["ModelAdapter Methods"]
        TF2_PREDICT["predict(x)"]
        TF2_JACOBIAN["__get_jacobian(x)"]
        TF2_GRAD_XENT["__get_grad_xent(x, y)"]
        TF2_GRAD_DLR["__get_grad_dlr(x, y)"]
    end
    
    subgraph AutoDetection["Automatic Channel Detection"]
        CONV_LAYER["Conv2D Layers<br/>data_format attribute"]
        INPUT_SHAPE["Model Input Shape<br/>Heuristic analysis"]
        CHANNELS_LAST["channels_last<br/>NHWC"]
        CHANNELS_FIRST["channels_first<br/>NCHW"]
    end
    
    TF2_MODEL --> TF2_ADAPTER
    TF2_EAGER --> TF2_TAPE
    TF2_TAPE --> TF2_ADAPTER
    
    TF2_ADAPTER --> TF2_PREDICT
    TF2_ADAPTER --> TF2_JACOBIAN
    TF2_ADAPTER --> TF2_GRAD_XENT
    TF2_ADAPTER --> TF2_GRAD_DLR
    
    TF2_MODEL --> CONV_LAYER
    TF2_MODEL --> INPUT_SHAPE
    CONV_LAYER --> CHANNELS_LAST
    CONV_LAYER --> CHANNELS_FIRST
    INPUT_SHAPE --> CHANNELS_LAST
    INPUT_SHAPE --> CHANNELS_FIRST
```

Advanced features of TensorFlow 2.x adapter:

- **Automatic Channel Ordering Detection**: Analyzes model layers and input shapes [autoattack/utils_tf2.py:44-91]()
- **tf.function Decoration**: Uses `@tf.function` for performance optimization [autoattack/utils_tf2.py:180-182]()
- **Dynamic Gradient Computation**: Uses `tf.GradientTape` for on-demand gradient calculation [autoattack/utils_tf2.py:193-198]()

**Sources:** [autoattack/utils_tf2.py:5-500]()

## Data Format Handling

AutoAttack handles the fundamental difference in data format conventions between PyTorch (NCHW) and TensorFlow (NHWC):

```mermaid
graph LR
    subgraph InputFormat["Input Data Formats"]
        PT_FORMAT["PyTorch<br/>NCHW<br/>[batch, channels, height, width]"]
        TF_FORMAT["TensorFlow<br/>NHWC<br/>[batch, height, width, channels]"]
    end
    
    subgraph ConversionLayer["Format Conversion"]
        TF1_CONV["utils_tf.py<br/>np.moveaxis(x, 1, 3)"]
        TF2_CONV["utils_tf2.py<br/>tf.transpose(x, [0,2,3,1])"]
    end
    
    subgraph UnifiedInterface["Unified Interface"]
        COMMON_API["Common predict() API<br/>Always expects PyTorch tensors"]
    end
    
    PT_FORMAT --> COMMON_API
    TF_FORMAT --> TF1_CONV
    TF_FORMAT --> TF2_CONV
    TF1_CONV --> COMMON_API
    TF2_CONV --> COMMON_API
```

| Framework | Input Format | Conversion Method | Output Format |
|-----------|--------------|-------------------|---------------|
| **PyTorch** | NCHW | None (direct) | PyTorch tensor |
| **TensorFlow 1.x** | NHWC | `np.moveaxis(x, 1, 3)` | PyTorch tensor |
| **TensorFlow 2.x** | NHWC | `tf.transpose(x, [0,2,3,1])` | PyTorch tensor |

**Sources:** [autoattack/utils_tf.py:43-44](), [autoattack/utils_tf2.py:323-325]()

## Common Interface Methods

All framework adapters implement a consistent set of methods that attack algorithms can rely on:

| Method | Purpose | Return Values |
|--------|---------|---------------|
| `predict(x)` | Forward pass inference | Logits tensor |
| `grad_logits(x)` | Jacobian computation | Logits, gradients |
| `get_logits_loss_grad_xent(x, y)` | Cross-entropy loss and gradient | Logits, loss, gradient |
| `get_logits_loss_grad_dlr(x, y)` | DLR loss and gradient | Logits, loss, gradient |
| `get_logits_loss_grad_target(x, y, y_target)` | Targeted loss and gradient | Logits, loss, gradient |

```mermaid
graph TB
    subgraph InterfaceSpec["Common Interface Specification"]
        PREDICT_SIG["predict(x: torch.Tensor)<br/>→ torch.Tensor"]
        GRAD_LOGITS_SIG["grad_logits(x: torch.Tensor)<br/>→ (torch.Tensor, torch.Tensor)"]
        GRAD_XENT_SIG["get_logits_loss_grad_xent(x, y)<br/>→ (torch.Tensor, torch.Tensor, torch.Tensor)"]
        GRAD_DLR_SIG["get_logits_loss_grad_dlr(x, y)<br/>→ (torch.Tensor, torch.Tensor, torch.Tensor)"]
    end
    
    subgraph Implementations["Framework Implementations"]
        PT_IMPL["PyTorch<br/>Direct tensor operations"]
        TF1_IMPL["TensorFlow 1.x<br/>Session.run()"]
        TF2_IMPL["TensorFlow 2.x<br/>GradientTape"]
    end
    
    PREDICT_SIG --> PT_IMPL
    PREDICT_SIG --> TF1_IMPL
    PREDICT_SIG --> TF2_IMPL
    
    GRAD_LOGITS_SIG --> PT_IMPL
    GRAD_LOGITS_SIG --> TF1_IMPL
    GRAD_LOGITS_SIG --> TF2_IMPL
```

**Sources:** [autoattack/fab_pt.py:68-70](), [autoattack/utils_tf.py:42-46](), [autoattack/utils_tf2.py:311-333]()

## Implementation Details

### Memory and Performance Considerations

Each framework adapter handles memory management and performance optimization differently:

**PyTorch Direct Integration:**
- Uses native PyTorch autograd for gradient computation [autoattack/fab_pt.py:77-98]()
- Leverages `torch.enable_grad()` context manager [autoattack/fab_pt.py:79]()
- Automatic GPU/CPU tensor handling

**TensorFlow 1.x Adapter:**
- Pre-computes computational graphs during initialization [autoattack/utils_tf.py:14-31]()
- Uses session-based execution for efficiency
- Manual tensor device placement

**TensorFlow 2.x Adapter:**
- Uses `@tf.function` decorators for graph compilation [autoattack/utils_tf2.py:180]()
- Dynamic gradient computation with `GradientTape` [autoattack/utils_tf2.py:193]()
- Automatic mixed precision support

### Error Handling and Validation

The TensorFlow 2.x adapter includes robust channel ordering detection:

```python
# Channel ordering detection logic
if input_shape[3] == 3:  # RGB channels last
    data_format = 'channels_last'
elif input_shape[1] == 3:  # RGB channels first  
    data_format = 'channels_first'
```

**Sources:** [autoattack/utils_tf2.py:69-86](), [autoattack/fab_pt.py:51-66](), [autoattack/utils_tf.py:6-31]()

---

# Page: PyTorch Integration

# PyTorch Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoattack/autoattack.py](autoattack/autoattack.py)
- [autoattack/fab_projections.py](autoattack/fab_projections.py)
- [autoattack/fab_pt.py](autoattack/fab_pt.py)
- [autoattack/other_utils.py](autoattack/other_utils.py)

</details>



This document covers how AutoAttack integrates with PyTorch models, including model interface requirements, data format specifications, and the direct integration approach that leverages PyTorch's native capabilities.

For TensorFlow model integration using adapter patterns, see [TensorFlow Integration](#4.2). For the overall framework integration architecture, see [Framework Integration](#4).

## Model Interface Requirements

AutoAttack expects PyTorch models to follow a standard interface where the model can be called directly as a function that takes input tensors and returns logits. The model must be a PyTorch `nn.Module` or any callable that behaves equivalently.

### Direct Model Calling

Unlike TensorFlow models which require adapter layers, PyTorch models integrate directly with AutoAttack through simple function calls. The `AutoAttack` class detects PyTorch models when `is_tf_model=False` (the default) and calls the model directly.

```mermaid
graph TD
    subgraph "PyTorch Model Integration"
        INPUT["Input Tensor x"]
        MODEL["PyTorch Model"]
        LOGITS["Output Logits"]
        
        INPUT --> MODEL
        MODEL --> LOGITS
    end
    
    subgraph "AutoAttack Integration"
        AA_CLASS["AutoAttack Class"]
        GET_LOGITS["get_logits() method"]
        ATTACKS["Attack Algorithms"]
        
        AA_CLASS --> GET_LOGITS
        GET_LOGITS --> MODEL
        LOGITS --> ATTACKS
    end
```

The `get_logits` method in the `AutoAttack` class handles this direct integration:

**Sources:** [autoattack/autoattack.py:72-76]()

## Attack Class Initialization

When a PyTorch model is used, AutoAttack initializes PyTorch-specific attack implementations. The constructor branches based on the `is_tf_model` parameter to import and configure the appropriate attack classes.

### PyTorch-Specific Attack Classes

```mermaid
graph LR
    subgraph "AutoAttack Constructor"
        INIT["AutoAttack.__init__()"]
        CHECK["is_tf_model == False"]
    end
    
    subgraph "PyTorch Attack Classes"
        APGD["APGDAttack"]
        FAB_PT["FABAttack_PT"] 
        SQUARE["SquareAttack"]
        APGD_T["APGDAttack_targeted"]
    end
    
    subgraph "Import Sources"
        AUTOPGD_BASE["autopgd_base module"]
        FAB_PT_MOD["fab_pt module"]
        SQUARE_MOD["square module"]
    end
    
    INIT --> CHECK
    CHECK --> APGD
    CHECK --> FAB_PT
    CHECK --> SQUARE
    CHECK --> APGD_T
    
    AUTOPGD_BASE --> APGD
    AUTOPGD_BASE --> APGD_T
    FAB_PT_MOD --> FAB_PT
    SQUARE_MOD --> SQUARE
```

| Attack Class | Purpose | Module Source |
|--------------|---------|---------------|
| `APGDAttack` | Auto-PGD with cross-entropy and DLR losses | `autopgd_base` |
| `FABAttack_PT` | Fast Adaptive Boundary attack for PyTorch | `fab_pt` |
| `SquareAttack` | Query-efficient black-box attack | `square` |
| `APGDAttack_targeted` | Targeted version of Auto-PGD | `autopgd_base` |

**Sources:** [autoattack/autoattack.py:31-49]()

## Data Format and Device Management

### Input Tensor Format

PyTorch models in AutoAttack must accept input tensors in NCHW format (batch, channels, height, width). The framework handles device placement automatically based on the `device` parameter specified during AutoAttack initialization.

### Device Handling

```mermaid
flowchart TD
    subgraph "Device Management"
        DEVICE_PARAM["device parameter"]
        AUTO_DEVICE["AutoAttack.device"]
        TENSOR_TO["tensor.to(device)"]
    end
    
    subgraph "Data Flow"
        INPUT_DATA["Input Data"]
        BATCH_PROCESS["Batch Processing"]
        MODEL_FORWARD["Model Forward Pass"]
    end
    
    DEVICE_PARAM --> AUTO_DEVICE
    INPUT_DATA --> BATCH_PROCESS
    AUTO_DEVICE --> TENSOR_TO
    BATCH_PROCESS --> TENSOR_TO
    TENSOR_TO --> MODEL_FORWARD
```

The AutoAttack class automatically moves tensors to the specified device before passing them to the model and attacks. This includes handling both input data and intermediate computations during the attack process.

**Sources:** [autoattack/autoattack.py:25](), [autoattack/autoattack.py:131-132]()

## Gradient Computation

PyTorch's native autograd system enables direct gradient computation for white-box attacks without requiring special adapter layers. This is a key advantage of the PyTorch integration compared to TensorFlow.

### Native Autograd Integration

The `FABAttack_PT` class demonstrates how PyTorch's autograd is leveraged for gradient-based attacks:

```mermaid
graph TD
    subgraph "Gradient Computation Flow"
        INPUT_TENSOR["Input Tensor"]
        REQUIRES_GRAD["requires_grad_()"]
        ENABLE_GRAD["torch.enable_grad()"]
        FORWARD_PASS["Model Forward Pass"]
        LOSS_COMPUTE["Loss Computation"]
        BACKWARD["backward()"]
        GRAD_ACCESS["Access .grad"]
    end
    
    INPUT_TENSOR --> REQUIRES_GRAD
    REQUIRES_GRAD --> ENABLE_GRAD
    ENABLE_GRAD --> FORWARD_PASS
    FORWARD_PASS --> LOSS_COMPUTE
    LOSS_COMPUTE --> BACKWARD
    BACKWARD --> GRAD_ACCESS
    
    subgraph "Utility Functions"
        ZERO_GRAD["zero_gradients()"]
        GRAD_ACCESS --> ZERO_GRAD
    end
```

### Gradient Computation Implementation

The `get_diff_logits_grads_batch` method in `FABAttack_PT` shows the typical pattern for computing gradients with respect to each class:

**Sources:** [autoattack/fab_pt.py:77-98](), [autoattack/other_utils.py:51-58]()

## Attack Execution Architecture

The execution flow for PyTorch models follows a streamlined path without adapter overhead:

```mermaid
sequenceDiagram
    participant AA as "AutoAttack"
    participant Model as "PyTorch Model"
    participant Attack as "Attack Algorithm"
    participant Device as "CUDA/CPU Device"
    
    AA->>Device: Move tensors to device
    AA->>Attack: Initialize with model reference
    Attack->>Model: Direct model call model(x)
    Model->>Attack: Return logits
    Attack->>Model: Compute gradients via autograd
    Model->>Attack: Return gradients
    Attack->>AA: Return adversarial examples
```

### Standard Evaluation Process

The `run_standard_evaluation` method orchestrates attacks for PyTorch models using the same interface regardless of the specific attack algorithm:

1. **Batch Processing**: Input tensors are moved to the target device
2. **Model Inference**: Direct model calls via `get_logits()`
3. **Attack Execution**: Each attack uses the model reference directly
4. **Result Aggregation**: Adversarial examples are collected and validated

**Sources:** [autoattack/autoattack.py:155-244]()

## Tensor Operations and Utilities

AutoAttack includes PyTorch-specific utilities for tensor operations commonly used in adversarial attacks:

### Norm Calculations

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `L1_norm()` | L1 norm computation | `x.abs().view(x.shape[0], -1).sum(-1)` |
| `L2_norm()` | L2 norm computation | `(x ** 2).view(x.shape[0], -1).sum(-1).sqrt()` |
| `L0_norm()` | L0 norm computation | `(x != 0.).view(x.shape[0], -1).sum(-1)` |

### Gradient Management

The `zero_gradients()` utility function handles gradient zeroing for both individual tensors and collections of tensors, supporting the iterative nature of adversarial attacks.

**Sources:** [autoattack/other_utils.py:32-46](), [autoattack/other_utils.py:51-58]()

## Performance Considerations

PyTorch integration offers several performance advantages:

- **Direct Memory Access**: No tensor copying between frameworks
- **Native GPU Support**: Efficient CUDA operations without conversion overhead  
- **Autograd Optimization**: PyTorch's optimized gradient computation
- **Batch Processing**: Efficient batched operations for large datasets

The integration maintains compatibility with PyTorch's JIT compilation and other optimization features when available in the underlying model.

**Sources:** [autoattack/autoattack.py:31-49](), [autoattack/fab_pt.py:1-115]()

---

# Page: TensorFlow Integration

# TensorFlow Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoattack/fab_tf.py](autoattack/fab_tf.py)
- [autoattack/utils_tf.py](autoattack/utils_tf.py)
- [autoattack/utils_tf2.py](autoattack/utils_tf2.py)

</details>



This page documents AutoAttack's integration with TensorFlow models through adapter classes that provide a unified interface for both TensorFlow 1.x and 2.x models. The system handles data format conversion, gradient computation, and loss function evaluation to enable seamless adversarial evaluation of TensorFlow models using PyTorch-based attack implementations.

For PyTorch model integration, see [PyTorch Integration](#4.1). For details about the attack algorithms themselves, see [Attack Algorithms](#3).

## Architecture Overview

AutoAttack integrates TensorFlow models through `ModelAdapter` classes that abstract framework differences and provide a consistent PyTorch-compatible interface. The adapters handle the critical task of bridging TensorFlow's native data formats and computation graphs with AutoAttack's PyTorch-based attack implementations.

### TensorFlow Integration Architecture

```mermaid
graph TB
    subgraph "User_Models"
        TF1_MODEL[tf_session_model] --> TF1_LOGITS["logits_tensor"]
        TF1_MODEL --> TF1_PLACEHOLDERS["x_input, y_input"]
        TF2_MODEL[tf_keras_model] --> TF2_PREDICT["model(x, training=False)"]
    end
    
    subgraph "Adapter_Layer"
        TF1_ADAPTER["utils_tf.ModelAdapter"] --> TF1_SESSION["sess.run()"]
        TF2_ADAPTER["utils_tf2.ModelAdapter"] --> TF2_TAPE["tf.GradientTape"]
    end
    
    subgraph "Data_Conversion"
        PT_TO_TF["PyTorch -> TensorFlow"] --> CHANNELS_CONV["NCHW -> NHWC"]
        TF_TO_PT["TensorFlow -> PyTorch"] --> CHANNELS_CONV_BACK["NHWC -> NCHW"]
    end
    
    subgraph "Unified_Interface"
        PREDICT_API["predict(x)"]
        GRAD_LOGITS["grad_logits(x)"]
        GRAD_XENT["get_logits_loss_grad_xent(x, y)"]
        GRAD_DLR["get_logits_loss_grad_dlr(x, y)"]
    end
    
    subgraph "Attack_Integration"
        FAB_TF["FABAttack_TF"]
        APGD_TF["APGD with TF adapter"]
    end
    
    TF1_MODEL --> TF1_ADAPTER
    TF2_MODEL --> TF2_ADAPTER
    
    TF1_ADAPTER --> PT_TO_TF
    TF2_ADAPTER --> PT_TO_TF
    PT_TO_TF --> PREDICT_API
    
    PREDICT_API --> FAB_TF
    GRAD_LOGITS --> FAB_TF
    GRAD_XENT --> APGD_TF
    GRAD_DLR --> APGD_TF
```

Sources: [autoattack/utils_tf.py:1-105](), [autoattack/utils_tf2.py:1-500](), [autoattack/fab_tf.py:1-88]()

## TensorFlow 2.x Integration

The `utils_tf2.ModelAdapter` class provides integration for TensorFlow 2.x models using eager execution and `tf.GradientTape` for gradient computation.

### ModelAdapter Class Structure

```mermaid
graph TD
    subgraph "ModelAdapter_TF2"
        INIT["__init__(model, num_classes)"]
        DATA_FORMAT["data_format detection"]
        
        subgraph "Private_Methods"
            TF_TO_PT["__tf_to_pt()"]
            GET_LOGITS["__get_logits()"]
            GET_XENT["__get_xent()"]
            GET_DLR["__get_dlr()"]
            GET_JACOBIAN["__get_jacobian()"]
            GET_GRAD_XENT["__get_grad_xent()"]
            GET_GRAD_DLR["__get_grad_dlr()"]
        end
        
        subgraph "Public_API"
            PREDICT["predict(x)"]
            GRAD_LOGITS["grad_logits(x)"]
            GRAD_XENT_API["get_logits_loss_grad_xent(x, y)"]
            GRAD_DLR_API["get_logits_loss_grad_dlr(x, y)"]
            GRAD_TARGET["get_grad_diff_logits_target(x, y, y_target)"]
        end
        
        subgraph "TF_Function_Decorators"
            TF_FUNC1["@tf.function __get_jacobian"]
            TF_FUNC2["@tf.function __get_grad_xent"]
            TF_FUNC3["@tf.function __get_grad_dlr"]
        end
    end
    
    INIT --> DATA_FORMAT
    DATA_FORMAT --> GET_LOGITS
    
    GET_LOGITS --> TF_FUNC1
    GET_LOGITS --> TF_FUNC2
    GET_LOGITS --> TF_FUNC3
    
    TF_FUNC1 --> GRAD_LOGITS
    TF_FUNC2 --> GRAD_XENT_API
    TF_FUNC3 --> GRAD_DLR_API
    
    TF_TO_PT --> PREDICT
    TF_TO_PT --> GRAD_LOGITS
    TF_TO_PT --> GRAD_XENT_API
```

Sources: [autoattack/utils_tf2.py:5-500]()

### Key Features

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| **Automatic Data Format Detection** | `__check_channel_ordering()` | Detects 'channels_first' vs 'channels_last' from model layers |
| **TensorFlow Function Optimization** | `@tf.function` decorators | Compiles gradient computation into optimized TF graphs |
| **Tensor Conversion** | `__tf_to_pt()` | Converts TF tensors to PyTorch format with GPU placement |
| **Loss Functions** | `__get_dlr()`, `__get_xent()` | Implements cross-entropy and DLR loss in native TensorFlow |
| **Gradient Computation** | `tf.GradientTape` | Automatic differentiation for all loss functions |

The adapter automatically detects the model's data format by examining `Conv2D` layers or input shapes [autoattack/utils_tf2.py:44-91]() and handles the conversion between PyTorch's NCHW format and TensorFlow's NHWC format [autoattack/utils_tf2.py:324-325]().

## TensorFlow 1.x Integration

The `utils_tf.ModelAdapter` class provides integration for TensorFlow 1.x models using session-based computation and pre-computed gradient graphs.

### Session-Based Architecture

```mermaid
graph TB
    subgraph "TF1_Setup"
        LOGITS_TENSOR["logits_tensor"]
        X_PLACEHOLDER["x_input_placeholder"]
        Y_PLACEHOLDER["y_input_placeholder"]
        TF_SESSION["tf.Session"]
    end
    
    subgraph "Pre_Computed_Gradients"
        GRAD_SETUP["Pre-compute gradients for num_classes <= 10"]
        GRAD_ARRAY["self.grads = [grad_0, grad_1, ..., grad_n]"]
        GRAD_XENT["self.grad_xent = tf.gradients(xent, x_input)"]
        GRAD_DLR["self.grad_dlr = tf.gradients(dlr, x_input)"]
    end
    
    subgraph "Runtime_Execution"
        SESS_RUN["sess.run([tensors], feed_dict)"]
        DATA_TRANSPOSE["np.moveaxis() for channel conversion"]
        TENSOR_CONV["torch.from_numpy().cuda()"]
    end
    
    LOGITS_TENSOR --> GRAD_SETUP
    X_PLACEHOLDER --> GRAD_SETUP
    GRAD_SETUP --> GRAD_ARRAY
    GRAD_SETUP --> GRAD_XENT
    GRAD_SETUP --> GRAD_DLR
    
    GRAD_ARRAY --> SESS_RUN
    GRAD_XENT --> SESS_RUN
    GRAD_DLR --> SESS_RUN
    
    SESS_RUN --> DATA_TRANSPOSE
    DATA_TRANSPOSE --> TENSOR_CONV
```

Sources: [autoattack/utils_tf.py:6-41]()

### Constructor Requirements

The TensorFlow 1.x adapter requires explicit setup during initialization:

```python
ModelAdapter(logits, x, y, sess, num_classes=10)
```

| Parameter | Type | Purpose |
|-----------|------|---------|
| `logits` | `tf.Tensor` | Pre-softmax output tensor |
| `x` | `tf.placeholder` | Input placeholder |
| `y` | `tf.placeholder` | Label placeholder |
| `sess` | `tf.Session` | Active TensorFlow session |
| `num_classes` | `int` | Number of output classes |

The adapter pre-computes gradient tensors for efficiency [autoattack/utils_tf.py:14-17]() and sets up loss functions during initialization [autoattack/utils_tf.py:19-31]().

## Data Format Handling

Both adapters handle the critical conversion between PyTorch's NCHW (channels-first) and TensorFlow's NHWC (channels-last) data formats.

### Format Conversion Pipeline

```mermaid
flowchart LR
    subgraph "PyTorch_Input"
        PT_TENSOR["PyTorch Tensor NCHW"] --> CPU_CONV["x.cpu().numpy()"]
    end
    
    subgraph "TensorFlow_Conversion"
        CPU_CONV --> TF_TENSOR["tf.convert_to_tensor()"]
        TF_TENSOR --> TRANSPOSE["tf.transpose(perm=[0,2,3,1])"]
        TRANSPOSE --> TF_COMPUTE["TF Computation NHWC"]
    end
    
    subgraph "Result_Conversion"
        TF_COMPUTE --> TF_RESULT["TF Result"]
        TF_RESULT --> TRANSPOSE_BACK["tf.transpose(perm=[0,3,1,2])"]
        TRANSPOSE_BACK --> PT_RESULT["torch.from_numpy().cuda()"]
    end
    
    CPU_CONV --> TF_TENSOR
    TF_RESULT --> TRANSPOSE_BACK
```

Sources: [autoattack/utils_tf2.py:322-331](), [autoattack/utils_tf.py:42-46]()

The TensorFlow 2.x adapter uses automatic format detection [autoattack/utils_tf2.py:44-91](), while the TensorFlow 1.x adapter assumes standard NHWC format and performs explicit transposition [autoattack/utils_tf.py:43]().

## Attack Integration

### FAB Attack for TensorFlow

The `FABAttack_TF` class extends the base `FABAttack` implementation to work with TensorFlow models through the adapter interface.

```mermaid
graph TD
    subgraph "FABAttack_TF_Structure"
        FAB_INIT["FABAttack_TF.__init__()"]
        FAB_BASE["FABAttack base class"]
        
        subgraph "TF_Specific_Methods"
            PREDICT_FN["_predict_fn(x)"]
            GET_LABEL["_get_predicted_label(x)"]
            DIFF_LOGITS["get_diff_logits_grads_batch(imgs, la)"]
            DIFF_TARGET["get_diff_logits_grads_batch_targeted()"]
        end
        
        subgraph "Model_Adapter_Calls"
            MODEL_PREDICT["self.model.predict(x)"]
            MODEL_GRAD["self.model.grad_logits(imgs)"]
            MODEL_DIFF["self.model.get_grad_diff_logits_target()"]
        end
    end
    
    FAB_INIT --> FAB_BASE
    FAB_BASE --> PREDICT_FN
    PREDICT_FN --> MODEL_PREDICT
    DIFF_LOGITS --> MODEL_GRAD
    DIFF_TARGET --> MODEL_DIFF
```

Sources: [autoattack/fab_tf.py:17-88]()

The key methods delegate to the model adapter:
- `_predict_fn()` calls `model.predict()` [autoattack/fab_tf.py:65-66]()
- `get_diff_logits_grads_batch()` uses `model.grad_logits()` [autoattack/fab_tf.py:74-80]()
- `get_diff_logits_grads_batch_targeted()` calls `model.get_grad_diff_logits_target()` [autoattack/fab_tf.py:82-87]()

## Loss Function Implementation

Both adapters implement multiple loss functions optimized for adversarial attacks:

| Loss Function | TF1 Implementation | TF2 Implementation | Purpose |
|---------------|-------------------|-------------------|---------|
| **Cross-Entropy** | `tf.nn.sparse_softmax_cross_entropy_with_logits` | `tf.nn.sparse_softmax_cross_entropy_with_logits` | Standard classification loss |
| **DLR Loss** | `dlr_loss()` function | `__get_dlr()` method | Difference of Logits Ratio for robust optimization |
| **Targeted DLR** | `dlr_loss_targeted()` function | `__get_dlr_target()` method | Targeted version of DLR loss |

### DLR Loss Implementation

The DLR (Difference of Logits Ratio) loss is implemented differently in each version:

**TensorFlow 1.x**: Uses `tf.contrib.framework.sort` [autoattack/utils_tf.py:90-96]()
**TensorFlow 2.x**: Uses `tf.sort` with more robust numerical stability [autoattack/utils_tf2.py:124-154]()

The TF2 implementation includes additional logic to handle the case where predictions change during optimization [autoattack/utils_tf2.py:144-146]().

## Usage Patterns

### TensorFlow 2.x Example Setup
```python
# Model should be without softmax activation
model_adapter = utils_tf2.ModelAdapter(tf_model, num_classes=10)

# Use with AutoAttack
adversary = AutoAttack(model_adapter, norm='Linf', eps=8/255)
```

### TensorFlow 1.x Example Setup  
```python
# Requires session and explicit tensors
adapter = utils_tf.ModelAdapter(logits, x_input, y_input, sess, num_classes=10)

# Use with AutoAttack
adversary = AutoAttack(adapter, norm='Linf', eps=8/255)
```

Both adapters provide the same public API, ensuring that attack algorithms work identically regardless of the TensorFlow version.

Sources: [autoattack/utils_tf2.py:5-11](), [autoattack/utils_tf.py:5-11]()

---

# Page: Defense Validation System

# Defense Validation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoattack/checks.py](autoattack/checks.py)
- [flags_doc.md](flags_doc.md)

</details>



The Defense Validation System is AutoAttack's built-in mechanism for detecting potentially problematic defense behaviors that could lead to unreliable robustness evaluations. The system implements automated checks to identify defenses that require special evaluation strategies or adaptive attacks beyond the standard AutoAttack protocol.

For information about specific adaptations like randomized attack variants, see [Randomized Defense Detection](#5.1). For details on dynamic defense handling, see [Dynamic Defense Detection](#5.2).

## System Architecture

The validation system operates through a collection of specialized check functions that analyze model behavior patterns before and during attack execution. Each check targets a specific category of defense mechanism that can mislead standard adversarial attacks.

```mermaid
graph TB
    subgraph "Validation Pipeline"
        INPUT["Model Input"] --> PRERUN["Pre-execution Checks"]
        INPUT --> RUNTIME["Runtime Checks"]
        INPUT --> POSTRUN["Post-execution Checks"]
    end
    
    subgraph "Pre-execution Checks"
        RAND["check_randomized()<br/>Multiple runs analysis"]
        RANGE["check_range_output()<br/>Logits vs probabilities"]
        DYNAMIC["check_dynamic()<br/>Function call tracing"]
        NCLASS["check_n_classes()<br/>Target validation"]
    end
    
    subgraph "Runtime Checks"
        ZEROGRAD["check_zero_gradients()<br/>Gradient availability"]
    end
    
    subgraph "Post-execution Checks"
        SQUARE["check_square_sr()<br/>Attack comparison"]
    end
    
    PRERUN --> RAND
    PRERUN --> RANGE
    PRERUN --> DYNAMIC
    PRERUN --> NCLASS
    
    RUNTIME --> ZEROGRAD
    
    POSTRUN --> SQUARE
    
    RAND --> WARNING1["Randomized Defense Warning"]
    RANGE --> WARNING2["Softmax Output Warning"]
    DYNAMIC --> WARNING3["Dynamic Defense Warning"]
    ZEROGRAD --> WARNING4["Zero Gradient Warning"]
    SQUARE --> WARNING5["Gradient Masking Warning"]
```

**Sources:** `autoattack/checks.py:18-143`, `flags_doc.md:7-42`

## Check Implementation Details

The validation system implements six primary check functions, each targeting specific defense patterns that can compromise evaluation reliability.

### Core Check Functions

| Function | Purpose | Detection Method | Warning Trigger |
|----------|---------|------------------|-----------------|
| `check_randomized` | Randomized defenses | Multiple inference runs | Accuracy/output variation |
| `check_range_output` | Probability outputs | Output range analysis | Values in [0,1] summing to 1 |
| `check_dynamic` | Dynamic defenses | Function call tracing | Gradient computation during inference |
| `check_zero_gradients` | Gradient masking | Gradient magnitude analysis | Zero gradient vectors |
| `check_square_sr` | Gradient masking | Attack success comparison | Black-box outperforms white-box |
| `check_n_classes` | Configuration errors | Target class validation | Insufficient classes for targets |

**Sources:** `autoattack/checks.py:18-143`

### Randomized Defense Detection

The `check_randomized` function identifies non-deterministic models by running multiple forward passes and analyzing output consistency.

```mermaid
flowchart TD
    START["Input: model, x, y"] --> MULTI["Run n=5 forward passes"]
    MULTI --> COLLECT["Collect outputs and predictions"]
    COLLECT --> NORM["Normalize outputs by L2 norm"]
    NORM --> COMPARE["Compare accuracy and output differences"]
    
    subgraph "Analysis"
        ACC_CHECK["Check prediction consistency"]
        DIFF_CHECK["Check max L2 difference > alpha"]
    end
    
    COMPARE --> ACC_CHECK
    COMPARE --> DIFF_CHECK
    
    ACC_CHECK --> DECISION{"Randomized?"}
    DIFF_CHECK --> DECISION
    
    DECISION -->|Yes| WARN["Warning: Use version='rand'"]
    DECISION -->|No| PASS["Check passed"]
```

The implementation uses a threshold `alpha=1e-4` for L2 difference detection and runs `n=5` forward passes by default. Detection occurs when either predictions vary across runs or normalized output differences exceed the threshold.

**Sources:** `autoattack/checks.py:18-42`, `flags_doc.md:13-17`

### Output Range Validation

The `check_range_output` function detects models that return probability distributions instead of logits, which can cause numerical instabilities in gradient-based attacks.

```mermaid
graph LR
    INPUT["Model output"] --> CHECK1["output.max() < 1 + alpha"]
    INPUT --> CHECK2["output.min() > -alpha"]
    INPUT --> CHECK3["sum(-1) ≈ 1"]
    
    CHECK1 --> AND["All conditions true?"]
    CHECK2 --> AND
    CHECK3 --> AND
    
    AND -->|Yes| WARN["Warning: Probability output detected"]
    AND -->|No| VALID["Logits confirmed"]
```

The function applies three conditions with `alpha=1e-5`: maximum values near 1, minimum values near 0, and row sums approximately equal to 1.

**Sources:** `autoattack/checks.py:44-57`, `flags_doc.md:19-22`

### Dynamic Defense Detection

The `check_dynamic` function uses Python's trace mechanism to detect optimization operations during inference, indicating dynamic defenses that modify inputs before classification.

```mermaid
graph TB
    SETUP["sys.settrace(tracefunc)"] --> INFERENCE["model(x)"]
    INFERENCE --> CLEANUP["sys.settrace(None)"]
    CLEANUP --> CHECK["Check function call counts"]
    
    subgraph "Monitored Functions"
        GRAD["grad"]
        BACKWARD["backward"]
        MAKEGRADS["_make_grads"]
    end
    
    CHECK --> GRAD
    CHECK --> BACKWARD
    CHECK --> MAKEGRADS
    
    GRAD --> DECISION{"Any calls > 0?"}
    BACKWARD --> DECISION
    MAKEGRADS --> DECISION
    
    DECISION -->|Yes| WARN["Warning: Dynamic defense detected"]
    DECISION -->|No| CLEAN["Clean inference"]
```

The trace function monitors specific PyTorch gradient computation functions stored in the `funcs` dictionary.

**Sources:** `autoattack/checks.py:89-115`, `flags_doc.md:38-42`

## Runtime Validation Integration

The validation system integrates with AutoAttack's execution pipeline at multiple phases to provide comprehensive defense analysis.

```mermaid
sequenceDiagram
    participant AA as "AutoAttack"
    participant CHECKS as "Validation System"
    participant MODEL as "Target Model"
    participant LOGGER as "Logger"
    
    AA->>CHECKS: check_randomized(model, x, y)
    CHECKS->>MODEL: Multiple forward passes
    MODEL-->>CHECKS: Outputs and predictions
    CHECKS->>LOGGER: Warning if randomized
    
    AA->>CHECKS: check_range_output(model, x)
    CHECKS->>MODEL: Single forward pass
    MODEL-->>CHECKS: Output tensor
    CHECKS->>LOGGER: Warning if probabilities
    
    AA->>CHECKS: check_dynamic(model, x)
    CHECKS->>MODEL: Traced inference
    MODEL-->>CHECKS: Function call counts
    CHECKS->>LOGGER: Warning if dynamic
    
    Note over AA,LOGGER: Attack execution phase
    
    AA->>CHECKS: check_zero_gradients(grad)
    CHECKS->>LOGGER: Warning if zero gradients
    
    Note over AA,LOGGER: Post-attack analysis
    
    AA->>CHECKS: check_square_sr(acc_dict)
    CHECKS->>LOGGER: Warning if Square outperforms
```

**Sources:** `autoattack/checks.py:1-143`

## Warning System and Documentation

The validation system provides detailed warnings with specific remediation suggestions. All warnings reference `flags_doc.md` for comprehensive explanations and best practices.

### Warning Message Structure

Each warning follows a consistent pattern:
1. **Detection description**: What behavior was observed
2. **Impact explanation**: Why this affects evaluation reliability  
3. **Remediation suggestion**: Specific actions to improve evaluation
4. **Documentation reference**: Link to detailed guidance

```mermaid
graph LR
    CHECK["Check Function"] --> DETECT["Behavior Detection"]
    DETECT --> MSG["Warning Message"]
    MSG --> LOG["Logger Output"]
    MSG --> WARN["Python Warning"]
    
    subgraph "Message Components"
        DESC["Detection Description"]
        IMPACT["Impact Explanation"]
        REMEDY["Remediation Suggestion"]
        DOCREF["Documentation Reference"]
    end
    
    MSG --> DESC
    MSG --> IMPACT
    MSG --> REMEDY
    MSG --> DOCREF
```

The system supports both direct warning output and logger-based reporting for integration with AutoAttack's logging infrastructure.

**Sources:** `autoattack/checks.py:36-41,50-56,64-70,77-86,106-113`, `flags_doc.md:1-42`

## Integration Points

The Defense Validation System integrates with AutoAttack's core orchestration through strategic check placement at key evaluation phases.

| Check | Integration Point | Trigger Condition |
|-------|------------------|-------------------|
| `check_randomized` | Pre-attack initialization | Always executed |
| `check_range_output` | Pre-attack initialization | Always executed |
| `check_dynamic` | Pre-attack initialization | PyTorch models only |
| `check_n_classes` | Attack configuration | Targeted attacks enabled |
| `check_zero_gradients` | During APGD execution | DLR loss computation |
| `check_square_sr` | Post-attack analysis | Multiple attacks completed |

This strategic placement ensures comprehensive coverage while minimizing computational overhead through targeted execution based on attack configuration and model framework.

**Sources:** `autoattack/checks.py:95-115,117-141`

---

# Page: Randomized Defense Detection

# Randomized Defense Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoattack/checks.py](autoattack/checks.py)
- [flags_doc.md](flags_doc.md)

</details>



## Purpose and Scope

This document explains how AutoAttack detects randomized defenses that introduce non-deterministic behavior in model predictions. Randomized defenses require specialized evaluation techniques like Expectation over Transformations (EoT) to ensure reliable robustness assessment. This detection system automatically identifies when such defenses are present and recommends appropriate evaluation strategies.

For information about other defense validation checks, see [Dynamic Defense Detection](#5.2). For the broader context of the defense validation system, see [Defense Validation System](#5).

## Overview of Randomized Defenses

Randomized defenses introduce stochasticity into the model's prediction process, causing the same input to potentially produce different outputs across multiple evaluations. This non-deterministic behavior can mislead standard adversarial attacks, leading to overestimated robustness assessments.

### Common Sources of Randomization

- **Dropout layers** active during inference
- **Random noise injection** at various network layers  
- **Stochastic data augmentation** applied during inference
- **Random sampling** in ensemble methods
- **Monte Carlo techniques** embedded in the model architecture

### Why Detection Matters

Standard adversarial attacks assume deterministic model behavior. When randomization is present:
- Gradient-based attacks may receive inconsistent gradient signals
- Attack success rates become unreliable
- Robustness evaluation becomes invalid without proper accounting for randomness

## Detection Algorithm

The randomized defense detection implements a statistical approach to identify non-deterministic behavior by analyzing prediction consistency across multiple model evaluations.

### Detection Process Flow

```mermaid
flowchart TD
    START["Input: model, x, y"] --> INIT["Initialize: n=5 runs, alpha=1e-4"]
    INIT --> LOOP_START["Run model n times on same input"]
    
    subgraph "Multiple Evaluations"
        RUN1["Run 1: output1, predictions1"]
        RUN2["Run 2: output2, predictions2"] 
        RUN3["Run 3: output3, predictions3"]
        RUNN["Run n: outputn, predictionsn"]
    end
    
    LOOP_START --> RUN1
    RUN1 --> RUN2
    RUN2 --> RUN3
    RUN3 --> RUNN
    
    RUNN --> CHECK_ACC["Check prediction consistency"]
    RUNN --> CHECK_LOGITS["Check normalized logit differences"]
    
    CHECK_ACC --> ACC_VARY{"Predictions vary across runs?"}
    CHECK_LOGITS --> LOGIT_DIFF{"Max L2 difference > alpha?"}
    
    ACC_VARY -->|Yes| RANDOMIZED["Flag: Randomized Defense Detected"]
    LOGIT_DIFF -->|Yes| RANDOMIZED
    ACC_VARY -->|No| LOGIT_DIFF
    LOGIT_DIFF -->|No| DETERMINISTIC["No randomization detected"]
    
    RANDOMIZED --> RECOMMEND["Recommend: Use version='rand' with EoT"]
    DETERMINISTIC --> CONTINUE["Continue with standard evaluation"]
```

Sources: [autoattack/checks.py:18-42](), [flags_doc.md:13-17]()

### Implementation Details

The `check_randomized` function in [autoattack/checks.py:18-42]() implements the detection logic:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `model` | - | Model to evaluate |
| `x` | - | Input tensor batch |
| `y` | - | True labels |
| `bs` | 250 | Batch size (unused in current implementation) |
| `n` | 5 | Number of evaluation runs |
| `alpha` | 1e-4 | Threshold for logit difference detection |
| `logger` | None | Optional logger for warnings |

### Detection Criteria

The algorithm checks two conditions for randomization:

1. **Prediction Inconsistency**: Different predicted classes across runs
2. **Logit Variation**: Normalized logit outputs differ beyond threshold

```mermaid
graph TD
    subgraph "Prediction Check"
        PRED_VAR["corrcl = [(output.max(1)[1] == y).sum() for each run]"]
        PRED_DIFF["acc = [c != corrcl_curr for c in corrcl]"]
        PRED_FLAG["any(acc) → Randomization detected"]
    end
    
    subgraph "Logit Difference Check"
        NORMALIZE["outputs_norm = output / (L2_norm(output) + 1e-10)"]
        PAIRWISE["For each pair (i,j): diff = L2_norm(outputs[i] - outputs[j])"]
        MAX_DIFF["max_diff = max(all pairwise differences)"]
        LOGIT_FLAG["max_diff > alpha → Randomization detected"]
    end
    
    PRED_FLAG --> DECISION["Randomized Defense Flag"]
    LOGIT_FLAG --> DECISION
```

Sources: [autoattack/checks.py:18-42]()

## Integration with AutoAttack System

### Check System Integration

The randomized defense detection integrates with AutoAttack's broader validation framework:

```mermaid
graph LR
    subgraph "Pre-Evaluation Checks"
        RAND_CHECK["check_randomized()"]
        RANGE_CHECK["check_range_output()"]
        DYNAMIC_CHECK["check_dynamic()"]
    end
    
    subgraph "AutoAttack Core"
        AA_INIT["AutoAttack.__init__()"]
        VERSION_SELECT["Version Selection Logic"]
        ATTACK_CONFIG["Attack Configuration"]
    end
    
    subgraph "Attack Execution"
        STANDARD["Standard Attacks"]
        RAND_VERSION["'rand' Version with EoT"]
        EOT_APGD["APGD with EoT"]
    end
    
    RAND_CHECK --> VERSION_SELECT
    VERSION_SELECT -->|randomized detected| RAND_VERSION
    VERSION_SELECT -->|no randomization| STANDARD
    
    RAND_VERSION --> EOT_APGD
    STANDARD --> ATTACK_CONFIG
```

Sources: [autoattack/checks.py:18-42](), [flags_doc.md:13-17]()

### Response to Detection

When randomized defense is detected, the system:

1. **Issues Warning**: Alerts user about non-deterministic behavior
2. **Recommends EoT**: Suggests using `version='rand'` parameter
3. **Provides Documentation**: References detailed explanation in `flags_doc.md`

The warning message format from [autoattack/checks.py:36-41]():
```
"it seems to be a randomized defense! Please use version="rand". See flags_doc.md for details."
```

## Expectation over Transformations (EoT) Integration

### EoT Methodology

When randomized defenses are detected, AutoAttack recommends using EoT-enabled attacks:

- **Multiple Samples**: Each attack iteration uses multiple forward passes
- **Averaged Gradients**: Gradients computed across multiple samples reduce noise
- **Robust Evaluation**: Accounts for randomness in defense mechanism

### Version Configuration

| Version | Attack Suite | EoT Support | Use Case |
|---------|-------------|-------------|----------|
| `'standard'` | APGD-CE, APGD-T, FAB-T, Square | No | Deterministic models |
| `'plus'` | Extended attack set | No | Comprehensive evaluation |
| `'rand'` | APGD with EoT | Yes | Randomized defenses |

Sources: [flags_doc.md:13-17]()

## Implementation Architecture

### Code Organization

```mermaid
classDiagram
    class ChecksModule {
        +check_randomized(model, x, y, bs, n, alpha, logger)
        +check_range_output(model, x, alpha, logger)
        +check_dynamic(model, x, is_tf_model, logger)
        +check_zero_gradients(grad, logger)
        +check_square_sr(acc_dict, alpha, logger)
    }
    
    class AutoAttackCore {
        +version: str
        +attacks_to_run: list
        +run_standard_evaluation()
    }
    
    class Logger {
        +log(message)
        +warnings: list
    }
    
    ChecksModule --> Logger : uses
    AutoAttackCore --> ChecksModule : calls
    ChecksModule --> AutoAttackCore : influences version selection
```

### File Structure

- **[autoattack/checks.py]()**: Core detection implementation
- **[flags_doc.md]()**: User documentation and recommendations  
- **Integration**: Called from main AutoAttack evaluation pipeline

Sources: [autoattack/checks.py:1-143](), [flags_doc.md:1-42]()

## Limitations and Considerations

### Detection Sensitivity

- **Threshold Dependency**: `alpha=1e-4` parameter may need adjustment for specific models
- **Sample Size**: Default `n=5` runs may not capture all randomization patterns
- **Computational Cost**: Multiple forward passes increase evaluation time

### Edge Cases

- **Minimal Randomization**: Very small random variations might not exceed detection threshold
- **Conditional Randomization**: Randomness that only activates under specific conditions
- **Hardware Randomness**: GPU non-determinism may trigger false positives

### False Positives/Negatives

The detection system balances sensitivity with practicality:
- **False Positives**: Non-deterministic hardware/software effects
- **False Negatives**: Sophisticated randomization below detection threshold

Sources: [autoattack/checks.py:18-42](), [flags_doc.md:13-17]()

---

# Page: Dynamic Defense Detection

# Dynamic Defense Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoattack/checks.py](autoattack/checks.py)
- [flags_doc.md](flags_doc.md)

</details>



This page documents AutoAttack's dynamic defense detection system, which identifies models that perform optimization or gradient computation during inference. This detection mechanism helps users understand when standard adversarial attacks may be insufficient and adaptive attack strategies are needed.

For information about detecting randomized defenses, see [Randomized Defense Detection](#5.1). For the broader defense validation system, see [Defense Validation System](#5).

## Purpose and Scope

Dynamic defenses are neural network models that perform optimization loops, gradient computations, or other complex processing during inference time. These defenses often modify the input before classification, making them resistant to standard gradient-based adversarial attacks. AutoAttack's dynamic defense detection system automatically identifies such models by monitoring function calls during inference.

The detection system serves as an early warning mechanism, alerting users when AutoAttack's standard attack suite may provide insufficient robustness evaluation and when adaptive attacks should be considered.

## Dynamic Defense Characteristics

Dynamic defenses distinguish themselves from standard neural networks by performing additional computations during inference that go beyond simple forward propagation. Common characteristics include:

- **Optimization during inference**: Running gradient descent or other optimization algorithms on input data
- **Input preprocessing loops**: Iteratively modifying inputs before classification
- **Gradient-based transformations**: Using backpropagation to compute input modifications
- **Adversarial training at test time**: Performing mini-adversarial training during inference

These characteristics make dynamic defenses particularly challenging for standard adversarial attacks, as the attack assumes a fixed computational graph during evaluation.

**Dynamic Defense Detection Flow**
```mermaid
flowchart TD
    START["Model Inference Call"] --> TRACE["sys.settrace(tracefunc)"]
    TRACE --> MODEL["model(x)"]
    MODEL --> MONITOR["Monitor Function Calls"]
    
    subgraph "Monitored Functions"
        GRAD["grad()"]
        BACKWARD["backward()"]
        MAKEGRADS["_make_grads()"]
    end
    
    MONITOR --> GRAD
    MONITOR --> BACKWARD
    MONITOR --> MAKEGRADS
    
    GRAD --> COUNT["Increment Counter"]
    BACKWARD --> COUNT
    MAKEGRADS --> COUNT
    
    COUNT --> STOP["sys.settrace(None)"]
    STOP --> CHECK{"Any calls > 0?"}
    
    CHECK -->|Yes| FLAG["Flag as Dynamic Defense"]
    CHECK -->|No| PASS["No Dynamic Behavior"]
    
    FLAG --> WARN["Warning: Insufficient Evaluation"]
    PASS --> CONTINUE["Continue Standard Evaluation"]
```

Sources: [autoattack/checks.py:89-115](), [flags_doc.md:38-42]()

## Implementation Architecture

The dynamic defense detection system uses Python's built-in tracing functionality to monitor function calls during model inference. The implementation consists of three main components: function monitoring, call counting, and warning generation.

**Detection System Components**
```mermaid
graph TD
    subgraph "Function Registry"
        FUNCS["funcs dict"]
        GRAD_KEY["'grad': 0"]
        BACKWARD_KEY["'backward': 0"]
        MAKEGRADS_KEY["'_make_grads': 0"]
    end
    
    subgraph "Trace System"
        TRACEFUNC["tracefunc()"]
        SETTRACE["sys.settrace()"]
        FRAME["frame.f_code.co_name"]
    end
    
    subgraph "Detection Logic"
        CHECK_DYNAMIC["check_dynamic()"]
        IS_TF["is_tf_model check"]
        WARNING["Warning Generation"]
    end
    
    FUNCS --> GRAD_KEY
    FUNCS --> BACKWARD_KEY
    FUNCS --> MAKEGRADS_KEY
    
    TRACEFUNC --> FRAME
    TRACEFUNC --> FUNCS
    SETTRACE --> TRACEFUNC
    
    CHECK_DYNAMIC --> IS_TF
    CHECK_DYNAMIC --> SETTRACE
    CHECK_DYNAMIC --> WARNING
    
    FRAME -.-> |"function name match"| FUNCS
```

Sources: [autoattack/checks.py:9-13](), [autoattack/checks.py:90-103]()

## Detection Mechanism

The detection mechanism operates by intercepting function calls during model inference and checking for specific PyTorch gradient computation functions. The system maintains counters for each monitored function type.

### Monitored Functions

The system tracks three categories of PyTorch functions that indicate gradient computation during inference:

| Function | Purpose | Detection Significance |
|----------|---------|----------------------|
| `grad` | Compute gradients of tensors | Direct gradient computation |
| `backward` | Backward pass computation | Backpropagation during inference |
| `_make_grads` | Internal gradient creation | Low-level gradient operations |

### Trace Function Implementation

The `tracefunc` serves as the callback for Python's tracing system, incrementing counters when monitored functions are called:

```python
def tracefunc(frame, event, args):
    if event == 'call' and frame.f_code.co_name in funcs.keys():
        funcs[frame.f_code.co_name] += 1
```

This function examines each function call event and increments the appropriate counter if the function name matches one of the monitored gradient operations.

Sources: [autoattack/checks.py:90-92]()

## Detection Process

The `check_dynamic` function orchestrates the entire detection process through the following steps:

1. **Framework Check**: Verifies the model is not TensorFlow (detection only supports PyTorch)
2. **Trace Installation**: Installs the trace function using `sys.settrace(tracefunc)`
3. **Model Execution**: Runs a forward pass through the model
4. **Trace Removal**: Removes the trace function using `sys.settrace(None)`
5. **Counter Analysis**: Checks if any monitored functions were called
6. **Warning Generation**: Issues warnings if dynamic behavior is detected

**Detection Process Flow**
```mermaid
sequenceDiagram
    participant USER as "User Code"
    participant CHECK as "check_dynamic()"
    participant TRACE as "tracefunc()"
    participant MODEL as "PyTorch Model"
    
    USER->>CHECK: check_dynamic(model, x)
    CHECK->>CHECK: is_tf_model check
    CHECK->>TRACE: sys.settrace(tracefunc)
    CHECK->>MODEL: model(x)
    
    loop "During Inference"
        MODEL->>TRACE: function calls
        TRACE->>TRACE: increment counters
    end
    
    CHECK->>CHECK: sys.settrace(None)
    CHECK->>CHECK: analyze counters
    
    alt "Dynamic behavior detected"
        CHECK->>USER: Warning message
    else "No dynamic behavior"
        CHECK->>USER: Silent success
    end
```

Sources: [autoattack/checks.py:95-115]()

## Framework Limitations

The dynamic defense detection system has important limitations based on the underlying ML framework:

### PyTorch Support

PyTorch models receive full detection support through the tracing mechanism. The system can accurately identify when gradient computations occur during inference by monitoring PyTorch's internal function calls.

### TensorFlow Limitations

TensorFlow models (both 1.x and 2.x) are not supported by the dynamic defense detection system. When a TensorFlow model is detected, the system issues a warning message indicating that dynamic defense checking is unavailable:

```
"the check for dynamic defenses is not currently supported"
```

This limitation exists because:
- TensorFlow's internal function calling patterns differ from PyTorch
- The tracing mechanism is designed specifically for PyTorch's API
- TensorFlow's eager execution and graph modes have different computational patterns

Sources: [autoattack/checks.py:96-98]()

## Warning System Integration

The dynamic defense detection integrates with AutoAttack's broader warning system, supporting both direct warnings and logging through the evaluation system.

### Warning Message Content

When dynamic behavior is detected, the system generates a comprehensive warning message:

```
"it seems to be a dynamic defense! The evaluation with AutoAttack might be insufficient. See flags_doc.md for details."
```

This message alerts users to:
- The potential presence of a dynamic defense
- The inadequacy of standard AutoAttack evaluation
- The availability of detailed documentation for guidance

### Logging Integration

The warning system supports both standalone warnings and integration with AutoAttack's logging system:

- **Standalone Mode**: Uses `warnings.warn()` for direct warning emission
- **Logger Mode**: Integrates with AutoAttack's logger for unified logging output

Sources: [autoattack/checks.py:106-113](), [flags_doc.md:38-42]()

## Integration with AutoAttack Evaluation

The dynamic defense detection system integrates into AutoAttack's broader evaluation pipeline as part of the pre-evaluation checks. This early detection helps users understand evaluation limitations before running computationally expensive attack suites.

### Evaluation Impact

When dynamic defenses are detected, users should consider:

1. **Adaptive Attack Development**: Create attacks specifically designed for the defense mechanism
2. **Extended Attack Budgets**: Increase computational resources for attack attempts  
3. **Alternative Evaluation Methods**: Consider evaluation approaches beyond standard AutoAttack
4. **Defense-Specific Analysis**: Analyze the specific optimization or processing performed during inference

The detection serves as a guidance mechanism rather than a blocking check, allowing users to proceed with standard AutoAttack while being aware of potential limitations.

Sources: [flags_doc.md:38-42]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoattack/state.py](autoattack/state.py)

</details>



This document covers AutoAttack's state management system, which enables resumable adversarial evaluations by persisting attack progress and robustness results to disk. The system is built around the `EvaluationState` class that tracks which attacks have been executed, maintains robust flags for each sample, and provides automatic persistence with timeout-based saving.

For detailed information about the EvaluationState implementation specifics, see [EvaluationState System](#6.1).

## Overview

AutoAttack's state management system addresses the need for long-running adversarial evaluations to be resumable in case of interruption. Since comprehensive robustness evaluations can take hours or days to complete, the system automatically saves evaluation progress to disk and allows resumption from the last saved state.

The core component is the `EvaluationState` dataclass in [autoattack/state.py](), which maintains all necessary information to resume an evaluation including attack completion status, robust flags for each sample, and accuracy metrics.

**State Management Architecture**

```mermaid
graph TD
    INIT["EvaluationState.__init__()"] --> TRACK_ATTACKS["Set[str] _attacks_to_run"]
    INIT --> TRACK_RUN["Set[str] _run_attacks"]
    INIT --> ROBUST_FLAGS["torch.Tensor _robust_flags"]
    
    ATTACK1["Attack 1 Execution"] --> UPDATE_RUN["add_run_attack()"]
    UPDATE_RUN --> UPDATE_FLAGS["robust_flags.setter"]
    UPDATE_FLAGS --> AUTO_SAVE["to_disk() with timeout"]
    
    AUTO_SAVE --> JSON_FILE["state.json on disk"]
    JSON_FILE --> RESUME["from_disk() class method"]
    RESUME --> RESTORED_STATE["Restored EvaluationState"]
    
    ATTACK2["Attack 2 Execution"] --> UPDATE_RUN
    ATTACK3["Attack N Execution"] --> UPDATE_RUN
```

Sources: [autoattack/state.py:11-90]()

## EvaluationState Class Structure

The `EvaluationState` dataclass serves as the central state container with the following key attributes:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `_attacks_to_run` | `Set[str]` | Names of attacks planned for execution |
| `_run_attacks` | `Set[str]` | Names of attacks already completed |
| `_robust_flags` | `torch.Tensor` | Boolean tensor tracking robust samples |
| `path` | `Optional[Path]` | File system path for state persistence |
| `_clean_accuracy` | `float` | Accuracy on clean (unperturbed) samples |

The class enforces immutability for `_attacks_to_run` after construction, preventing accidental modification of the planned attack sequence [autoattack/state.py:70-72]().

**EvaluationState Data Flow**

```mermaid
graph LR
    subgraph "Initialization"
        ATTACKS_PLAN["_attacks_to_run<br/>{'apgd-ce', 'apgd-t', 'fab-t', 'square'}"]
        EMPTY_RUN["_run_attacks<br/>set()"]
        NO_FLAGS["_robust_flags<br/>None"]
    end
    
    subgraph "During Execution"
        ATTACK_COMPLETE["Attack Completes"]
        ADD_RUN["add_run_attack('apgd-ce')"]
        UPDATE_FLAGS["robust_flags = updated_tensor"]
        SAVE_STATE["to_disk() triggered"]
    end
    
    subgraph "Progress Tracking"
        REMAINING["attacks_to_run - run_attacks"]
        ACCURACY["robust_accuracy property"]
        COMPLETENESS["All attacks finished?"]
    end
    
    ATTACKS_PLAN --> ATTACK_COMPLETE
    EMPTY_RUN --> ADD_RUN
    NO_FLAGS --> UPDATE_FLAGS
    
    ADD_RUN --> SAVE_STATE
    UPDATE_FLAGS --> SAVE_STATE
    
    SAVE_STATE --> REMAINING
    UPDATE_FLAGS --> ACCURACY
    REMAINING --> COMPLETENESS
```

Sources: [autoattack/state.py:13-19](), [autoattack/state.py:62-64](), [autoattack/state.py:54-56]()

## Persistence Mechanism

The state management system uses JSON serialization for persistence with automatic timeout-based saving to balance data safety with performance. The `to_disk()` method implements a 60-second timeout to prevent excessive disk I/O [autoattack/state.py:21-33]().

### Serialization Process

The persistence mechanism handles conversion between Python objects and JSON format:

- **Torch tensors**: Converted to CPU and serialized as lists [autoattack/state.py:29-30]()
- **Sets**: Converted to lists for JSON compatibility [autoattack/state.py:31]()
- **Path objects**: Serialized as strings using default JSON string conversion [autoattack/state.py:33]()
- **Datetime objects**: Converted using ISO format strings [autoattack/state.py:46]()

### Recovery and Validation

The `from_disk()` class method reconstructs the state object with type conversion and validation:

```python
# Tensor reconstruction with explicit boolean dtype
d["_robust_flags"] = torch.tensor(d["_robust_flags"], dtype=torch.bool)

# Path validation with warning for mismatches
if path != d["path"]:
    warnings.warn(UserWarning("The given path is different..."))
```

Sources: [autoattack/state.py:35-47]()

**Persistence Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> InMemory: "EvaluationState created"
    
    InMemory --> CheckTimeout: "Property updated"
    CheckTimeout --> InMemory: "< 60 seconds since last save"
    CheckTimeout --> Serializing: "> 60 seconds OR force=True"
    
    Serializing --> ConvertTensor: "asdict(self)"
    ConvertTensor --> ConvertSets: "_robust_flags.cpu().tolist()"
    ConvertSets --> WriteJSON: "_run_attacks = list(...)"
    WriteJSON --> InMemory: "JSON written to disk"
    
    InMemory --> [*]: "Evaluation complete"
    
    note right of CheckTimeout
        _SAVE_TIMEOUT = 60 seconds
        Prevents excessive disk I/O
    end note
    
    note right of WriteJSON
        JSON format enables
        cross-language compatibility
    end note
```

Sources: [autoattack/state.py:21-33](), [autoattack/state.py:18]()

## Progress Tracking

The state management system tracks evaluation progress through set operations on attack names. The system maintains two sets that enable progress calculation and completion detection:

- **Planned attacks**: `_attacks_to_run` (immutable after construction)
- **Completed attacks**: `_run_attacks` (grows as attacks finish)

### Attack Completion Workflow

When an attack completes, the system updates both the attack registry and robust flags:

1. `add_run_attack(attack_name)` adds the attack to the completed set [autoattack/state.py:62-64]()
2. Setting `robust_flags` triggers immediate persistence [autoattack/state.py:54-56]()
3. Both operations call `to_disk()` with appropriate timing logic

The `robust_accuracy` property provides real-time robustness metrics but warns if accessed before all planned attacks complete [autoattack/state.py:84-90]().

## Accuracy Tracking

The state system maintains both clean and robust accuracy metrics:

### Clean Accuracy
- Set once during evaluation initialization
- Represents model performance on unperturbed samples
- Triggers immediate persistence when set [autoattack/state.py:78-81]()

### Robust Accuracy  
- Calculated dynamically from current `robust_flags` tensor
- Represents percentage of samples remaining robust after attacks
- Issues warnings if checked before evaluation completion [autoattack/state.py:87-89]()

**Accuracy Calculation Flow**

```mermaid
graph TD
    CLEAN_SAMPLES["Clean Input Samples"] --> CLEAN_PRED["Model Predictions"]
    CLEAN_PRED --> CLEAN_ACC["clean_accuracy = correct/total"]
    
    ROBUST_FLAGS["robust_flags tensor<br/>[True, False, True, ...]"] --> MEAN_CALC["robust_flags.float().mean()"]
    MEAN_CALC --> ROBUST_ACC["robust_accuracy percentage"]
    
    COMPLETION_CHECK{"All attacks<br/>completed?"} --> |No| WARNING["Issue completion warning"]
    COMPLETION_CHECK --> |Yes| FINAL_RESULT["Final robust accuracy"]
    
    CLEAN_ACC --> FORCE_SAVE["to_disk(force=True)"]
    ROBUST_ACC --> COMPLETION_CHECK
    
    WARNING --> ROBUST_ACC
    FINAL_RESULT --> ROBUST_ACC
```

Sources: [autoattack/state.py:75-81](), [autoattack/state.py:84-90]()

## Usage Patterns

The state management system operates transparently within AutoAttack evaluations. Users interact with it primarily through:

1. **Automatic state creation** during AutoAttack initialization
2. **Optional state file specification** for custom persistence locations  
3. **Automatic resumption** when restarting interrupted evaluations
4. **Progress monitoring** through accuracy properties and completion status

The system's timeout-based persistence ensures data safety without requiring explicit save operations, while the JSON format enables inspection and debugging of evaluation state outside the Python environment.

Sources: [autoattack/state.py:1-90]()

---

# Page: EvaluationState System

# EvaluationState System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoattack/state.py](autoattack/state.py)

</details>



The EvaluationState System provides persistent state management for AutoAttack evaluations, enabling interruption and resumption of long-running robustness assessments. This system tracks attack execution progress, maintains robust flags indicating which samples remain uncompromised, and automatically persists evaluation state to disk using JSON serialization.

For information about the broader attack orchestration that utilizes this state system, see [Attack Orchestration](#2.2). For details about the defense validation checks that inform state initialization, see [Defense Validation System](#5).

## Architecture Overview

The EvaluationState system centers around the `EvaluationState` dataclass, which encapsulates all persistent state needed to resume an interrupted evaluation. The system provides automatic state persistence with configurable save intervals and manual override capabilities.

### EvaluationState Class Structure

```mermaid
classDiagram
    class EvaluationState {
        -Set[str] _attacks_to_run
        -Optional[Path] path
        -Set[str] _run_attacks
        -Optional[Tensor] _robust_flags
        -datetime _last_saved
        -int _SAVE_TIMEOUT
        -float _clean_accuracy
        +to_disk(force: bool)
        +from_disk(path: Path) EvaluationState
        +add_run_attack(attack: str)
        +robust_flags: Tensor
        +run_attacks: Set[str]
        +attacks_to_run: Set[str]
        +clean_accuracy: float
        +robust_accuracy: float
    }
    
    class Path {
        +open()
    }
    
    class torch_Tensor {
        +cpu()
        +tolist()
        +float()
        +mean()
    }
    
    EvaluationState --> Path : "uses"
    EvaluationState --> torch_Tensor : "stores"
```

Sources: [autoattack/state.py:11-90]()

### State Persistence Flow

```mermaid
flowchart TD
    INIT["EvaluationState.__init__()"] --> SET_PATH["path = disk_location"]
    SET_PATH --> ATTACK_EXEC["attack execution begins"]
    
    ATTACK_EXEC --> UPDATE_FLAGS["robust_flags.setter"]
    UPDATE_FLAGS --> FORCE_SAVE["to_disk(force=True)"]
    
    ATTACK_EXEC --> ADD_ATTACK["add_run_attack()"]
    ADD_ATTACK --> CHECK_TIMEOUT["check _SAVE_TIMEOUT"]
    CHECK_TIMEOUT -->|"< 60 seconds"| SKIP_SAVE["skip save"]
    CHECK_TIMEOUT -->|">= 60 seconds"| AUTO_SAVE["to_disk()"]
    
    FORCE_SAVE --> JSON_SERIALIZE["asdict() + json.dump()"]
    AUTO_SAVE --> JSON_SERIALIZE
    
    JSON_SERIALIZE --> DISK_FILE["state.json on disk"]
    
    INTERRUPTION["evaluation interrupted"] --> RELOAD["EvaluationState.from_disk()"]
    RELOAD --> JSON_DESERIALIZE["json.load() + tensor reconstruction"]
    JSON_DESERIALIZE --> RESUME["resume evaluation"]
```

Sources: [autoattack/state.py:21-47]()

## State Persistence Mechanism

The persistence mechanism uses JSON serialization with special handling for PyTorch tensors and datetime objects. State is automatically saved to disk at configurable intervals to minimize I/O overhead while ensuring progress is not lost.

### Automatic Save Throttling

The system implements save throttling through the `_SAVE_TIMEOUT` constant (60 seconds) to prevent excessive disk writes during rapid state updates:

| Operation | Save Behavior | Timeout Applied |
|-----------|---------------|-----------------|
| `robust_flags` setter | Force save | No - immediate write |
| `clean_accuracy` setter | Force save | No - immediate write |
| `add_run_attack()` | Conditional save | Yes - respects timeout |
| Manual `to_disk()` call | Conditional save | Yes - respects timeout |
| `to_disk(force=True)` | Force save | No - immediate write |

Sources: [autoattack/state.py:18, 21-33, 54-56, 79-81]()

### JSON Serialization Details

The serialization process handles PyTorch tensors by converting them to CPU and extracting lists before JSON encoding:

```mermaid
flowchart LR
    TENSOR["torch.Tensor<br/>(GPU/CPU)"] --> CPU["tensor.cpu()"]
    CPU --> LIST["tensor.tolist()"]
    LIST --> JSON["JSON array"]
    
    SET["Set[str]"] --> LIST_CONV["list(set)"]
    LIST_CONV --> JSON_SET["JSON array"]
    
    DATETIME["datetime object"] --> ISO["default=str<br/>ISO format"]
    ISO --> JSON_DATE["JSON string"]
```

During deserialization, the process reverses these transformations:
- JSON arrays become `torch.tensor(data, dtype=torch.bool)`
- Path strings become `Path` objects  
- ISO datetime strings become `datetime` objects via `fromisoformat()`

Sources: [autoattack/state.py:28-47]()

## Attack Tracking and Management

The system maintains two core sets for tracking attack execution progress: `_attacks_to_run` (immutable after initialization) and `_run_attacks` (grows as attacks complete).

### Attack Set Management

```mermaid
stateDiagram-v2
    [*] --> INIT : "EvaluationState creation"
    INIT --> READY : "_attacks_to_run = initial_set<br/>_run_attacks = empty_set"
    
    READY --> RUNNING : "attack execution begins"
    
    state RUNNING {
        [*] --> ATTACK1
        ATTACK1 --> UPDATE1 : "add_run_attack('apgd-ce')"
        UPDATE1 --> ATTACK2 : "_run_attacks.add('apgd-ce')"
        ATTACK2 --> UPDATE2 : "add_run_attack('apgd-t')"
        UPDATE2 --> ATTACK3 : "_run_attacks.add('apgd-t')"
        ATTACK3 --> UPDATE3 : "add_run_attack('fab-t')"
        UPDATE3 --> COMPLETE : "_run_attacks.add('fab-t')"
    }
    
    RUNNING --> COMPLETE : "_attacks_to_run == _run_attacks"
    COMPLETE --> [*]
```

The `attacks_to_run` property is immutable after construction - attempts to modify it raise `ValueError`. This ensures evaluation consistency across resumption cycles.

Sources: [autoattack/state.py:67-72, 59-64]()

## Robust Flags Management

The `robust_flags` tensor tracks which samples remain robust (uncompromised) throughout the evaluation. This boolean tensor is updated after each attack and triggers immediate persistence due to its critical importance.

### Robust Flags Update Flow

```mermaid
sequenceDiagram
    participant A as "Attack Algorithm"
    participant ES as "EvaluationState"
    participant D as "Disk Storage"
    
    A->>ES: "update robust_flags"
    ES->>ES: "_robust_flags.setter"
    ES->>ES: "to_disk(force=True)"
    ES->>D: "JSON serialize + save"
    D-->>ES: "save complete"
    ES-->>A: "update acknowledged"
    
    Note over ES,D: "Force save bypasses timeout"
```

The setter automatically triggers forced persistence to ensure no robustness information is lost:

```python
@robust_flags.setter
def robust_flags(self, robust_flags: torch.Tensor) -> None:
    self._robust_flags = robust_flags
    self.to_disk(force=True)
```

Sources: [autoattack/state.py:54-56]()

## Accuracy Tracking

The system tracks both clean accuracy (performance on unmodified samples) and robust accuracy (performance considering all completed attacks).

### Accuracy Calculation Logic

```mermaid
flowchart TD
    CLEAN_ACC["clean_accuracy property"] --> STORED_VAL["_clean_accuracy<br/>(stored value)"]
    
    ROBUST_ACC["robust_accuracy property"] --> CHECK_FLAGS{"robust_flags<br/>is not None?"}
    CHECK_FLAGS -->|No| ERROR["raise ValueError"]
    CHECK_FLAGS -->|Yes| CHECK_COMPLETE{"all attacks<br/>completed?"}
    
    CHECK_COMPLETE -->|No| WARN["warnings.warn()"]
    CHECK_COMPLETE -->|Yes| CALCULATE["robust_flags.float().mean().item()"]
    
    WARN --> CALCULATE
    CALCULATE --> RETURN_ACC["return accuracy"]
```

The robust accuracy calculation provides warnings when accessed before all planned attacks have completed, indicating potentially incomplete evaluation results.

Sources: [autoattack/state.py:74-90]()

## Integration with AutoAttack

The EvaluationState system integrates with the broader AutoAttack framework to enable seamless evaluation resumption and progress tracking.

### State Lifecycle in AutoAttack

```mermaid
flowchart TD
    START["AutoAttack.run_standard_evaluation()"] --> INIT_STATE["create EvaluationState"]
    INIT_STATE --> SET_ATTACKS["attacks_to_run = attack_list"]
    SET_ATTACKS --> LOAD_DATA["load clean samples"]
    
    LOAD_DATA --> INIT_FLAGS["robust_flags = all True"]
    INIT_FLAGS --> CALC_CLEAN["calculate clean_accuracy"]
    CALC_CLEAN --> SAVE_CLEAN["state.clean_accuracy = accuracy"]
    
    SAVE_CLEAN --> ATTACK_LOOP["for attack in attacks_to_run"]
    ATTACK_LOOP --> CHECK_DONE{"attack in<br/>run_attacks?"}
    CHECK_DONE -->|Yes| SKIP["skip (already run)"]
    CHECK_DONE -->|No| EXECUTE["execute attack"]
    
    EXECUTE --> UPDATE_FLAGS["update robust_flags"]
    UPDATE_FLAGS --> MARK_COMPLETE["add_run_attack(attack)"]
    MARK_COMPLETE --> ATTACK_LOOP
    
    SKIP --> ATTACK_LOOP
    ATTACK_LOOP --> FINAL_ACC["calculate final robust_accuracy"]
```

This integration allows evaluations to be interrupted at any point and resumed from the exact state where they left off, preserving all progress made on expensive attack computations.

Sources: [autoattack/state.py:11-90]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoattack/examples/eval.py](autoattack/examples/eval.py)
- [autoattack/examples/eval_tf1.py](autoattack/examples/eval_tf1.py)
- [autoattack/examples/eval_tf2.py](autoattack/examples/eval_tf2.py)

</details>



This page provides practical examples demonstrating how to use AutoAttack across different machine learning frameworks and datasets. The examples show complete evaluation workflows from data loading through result generation, illustrating best practices for integrating AutoAttack into robustness evaluation pipelines.

For detailed explanations of specific attack algorithms, see [Attack Algorithms](#3). For framework integration details, see [Framework Integration](#4). For information about AutoAttack's defense validation capabilities, see [Defense Validation System](#5).

## Example Structure Overview

The AutoAttack repository provides three main example scripts that demonstrate evaluation workflows across different frameworks:

| Example Script | Framework | Dataset | Key Features |
|---|---|---|---|
| `eval.py` | PyTorch | CIFAR-10 | Standard evaluation, custom attack configurations, state persistence |
| `eval_tf1.py` | TensorFlow 1.x | MNIST | Session-based TF integration, ModelAdapter usage |
| `eval_tf2.py` | TensorFlow 2.x | MNIST | Eager execution, simplified TF2 ModelAdapter |

All examples follow a consistent pattern: data preparation, model loading, AutoAttack initialization, evaluation execution, and result storage.

Sources: [autoattack/examples/eval.py:1-83](), [autoattack/examples/eval_tf1.py:1-151](), [autoattack/examples/eval_tf2.py:1-146]()

## Common Evaluation Workflow

The following diagram illustrates the standard workflow implemented across all example scripts:

```mermaid
flowchart TD
    START["Script Execution"] --> ARGS["ArgumentParser<br/>Parse command line arguments"]
    ARGS --> DATA["Data Loading<br/>datasets.CIFAR10 or mnist_loader"]
    DATA --> PREPROCESS["Data Preprocessing<br/>transforms.ToTensor() or normalize"]
    PREPROCESS --> MODEL_LOAD["Model Loading<br/>torch.load() or load_weights()"]
    MODEL_LOAD --> ADAPT{"Framework<br/>Adaptation"}
    
    ADAPT -->|PyTorch| DIRECT["Direct Model Usage<br/>ResNet18().cuda()"]
    ADAPT -->|TensorFlow| TF_ADAPT["ModelAdapter<br/>utils_tf.ModelAdapter or utils_tf2.ModelAdapter"]
    
    DIRECT --> AA_INIT["AutoAttack Initialization<br/>AutoAttack(model, norm, eps, version)"]
    TF_ADAPT --> AA_INIT
    
    AA_INIT --> EVAL["Evaluation Execution<br/>run_standard_evaluation()"]
    EVAL --> SAVE["Result Storage<br/>torch.save() or np.save()"]
    SAVE --> END["Completion"]
```

Sources: [autoattack/examples/eval.py:33-82](), [autoattack/examples/eval_tf1.py:133-150](), [autoattack/examples/eval_tf2.py:131-145]()

## Framework-Specific Implementation Patterns

### PyTorch Integration Pattern

The PyTorch example demonstrates the most straightforward integration approach:

```mermaid
graph LR
    subgraph "Data Pipeline"
        CIFAR["datasets.CIFAR10<br/>CIFAR-10 dataset"]
        TRANSFORM["transforms.Compose<br/>ToTensor normalization"]
        LOADER["data.DataLoader<br/>Batch loading"]
    end
    
    subgraph "Model Pipeline"
        RESNET["ResNet18<br/>Model architecture"]
        CHECKPOINT["torch.load<br/>Load saved weights"]
        CUDA["model.cuda()<br/>GPU placement"]
    end
    
    subgraph "AutoAttack Pipeline"
        AA_INIT["AutoAttack(model, norm, eps)<br/>Direct model usage"]
        EVAL_METHOD["run_standard_evaluation<br/>Main evaluation function"]
        SAVE_RESULTS["torch.save<br/>Save adversarial examples"]
    end
    
    CIFAR --> TRANSFORM
    TRANSFORM --> LOADER
    RESNET --> CHECKPOINT
    CHECKPOINT --> CUDA
    CUDA --> AA_INIT
    LOADER --> EVAL_METHOD
    AA_INIT --> EVAL_METHOD
    EVAL_METHOD --> SAVE_RESULTS
```

Key characteristics:
- Direct model usage without adaptation layers
- Standard PyTorch data loading with `transforms.ToTensor()`
- Tensor format: NCHW (batch, channels, height, width)
- GPU memory management through `.cuda()` calls

Sources: [autoattack/examples/eval.py:33-44](), [autoattack/examples/eval.py:50-73]()

### TensorFlow Integration Pattern

Both TensorFlow examples use the ModelAdapter pattern but with framework-specific implementations:

```mermaid
graph TD
    subgraph "TensorFlow 1.x Pattern"
        TF1_SESSION["tf.compat.v1.Session<br/>Session management"]
        TF1_PLACEHOLDER["tf.placeholder<br/>Input/label placeholders"]
        TF1_ADAPTER["utils_tf.ModelAdapter<br/>(logits, x_input, y_input, sess)"]
    end
    
    subgraph "TensorFlow 2.x Pattern"
        TF2_EAGER["tf.config.experimental.set_memory_growth<br/>Eager execution setup"]
        TF2_MODEL["tf.keras.models.Model<br/>Model extraction"]
        TF2_ADAPTER["utils_tf2.ModelAdapter<br/>(model)"]
    end
    
    subgraph "Common Elements"
        MNIST_LOADER["mnist_loader<br/>Custom data class"]
        MODEL_EXTRACT["Model extraction<br/>Remove softmax layer"]
        FORMAT_CONVERT["np.transpose<br/>NHWC to NCHW conversion"]
        AA_TF["AutoAttack<br/>is_tf_model=True"]
    end
    
    TF1_SESSION --> TF1_ADAPTER
    TF1_PLACEHOLDER --> TF1_ADAPTER
    TF2_EAGER --> TF2_ADAPTER
    TF2_MODEL --> TF2_ADAPTER
    
    TF1_ADAPTER --> AA_TF
    TF2_ADAPTER --> AA_TF
    MNIST_LOADER --> FORMAT_CONVERT
    MODEL_EXTRACT --> TF1_ADAPTER
    MODEL_EXTRACT --> TF2_ADAPTER
    FORMAT_CONVERT --> AA_TF
```

Sources: [autoattack/examples/eval_tf1.py:117-144](), [autoattack/examples/eval_tf2.py:117-139]()

## Configuration and Customization Patterns

### Standard AutoAttack Configuration

The examples demonstrate several configuration approaches:

| Configuration Aspect | Implementation | File Reference |
|---|---|---|
| Attack Version | `version='standard'` (default 4 attacks) | [eval.py:53](), [eval_tf1.py:147]() |
| Norm Constraint | `norm='Linf'` with `eps=8./255` or `eps=0.3` | [eval.py:21](), [eval_tf1.py:125]() |
| Batch Size | `bs=500` or `bs=1000` for memory management | [eval.py:26](), [eval_tf1.py:124]() |
| Custom Attacks | `attacks_to_run=['apgd-ce', 'fab']` | [eval.py:62]() |
| State Persistence | `state_path=args.state_path` for resumption | [eval.py:70]() |

### Custom Attack Configuration Example

The PyTorch example shows how to customize attack parameters:

```mermaid
graph LR
    subgraph "Custom Configuration"
        VERSION_CHECK["args.version == 'custom'<br/>Conditional customization"]
        ATTACK_SELECT["attacks_to_run = ['apgd-ce', 'fab']<br/>Attack subset selection"]
        RESTART_CONFIG["apgd.n_restarts = 2<br/>fab.n_restarts = 2<br/>Restart configuration"]
    end
    
    subgraph "Evaluation Modes"
        STANDARD["run_standard_evaluation<br/>Sequential attack execution"]
        INDIVIDUAL["run_standard_evaluation_individual<br/>Independent attack runs"]
    end
    
    VERSION_CHECK --> ATTACK_SELECT
    ATTACK_SELECT --> RESTART_CONFIG
    RESTART_CONFIG --> STANDARD
    RESTART_CONFIG --> INDIVIDUAL
```

Sources: [autoattack/examples/eval.py:60-65](), [autoattack/examples/eval.py:68-81]()

## Data Format Handling

### Cross-Framework Data Conversion

The TensorFlow examples demonstrate critical data format conversions required for cross-framework compatibility:

```mermaid
flowchart TD
    subgraph "TensorFlow Native Format"
        TF_DATA["MNIST Data<br/>Shape: (N, 28, 28, 1)<br/>NHWC format"]
        TF_LABELS["One-hot Labels<br/>tf.keras.utils.to_categorical"]
    end
    
    subgraph "Conversion Process"
        ARGMAX["np.argmax(testY, axis=1)<br/>One-hot to integer labels"]
        TRANSPOSE["np.transpose(testX, (0, 3, 1, 2))<br/>NHWC to NCHW conversion"]
        TORCH_CONVERT["torch.from_numpy<br/>NumPy to PyTorch tensors"]
    end
    
    subgraph "AutoAttack Compatible Format"
        TORCH_DATA["PyTorch Tensors<br/>Shape: (N, 1, 28, 28)<br/>NCHW format"]
        INT_LABELS["Integer Labels<br/>Class indices"]
    end
    
    TF_DATA --> TRANSPOSE
    TF_LABELS --> ARGMAX
    TRANSPOSE --> TORCH_CONVERT
    ARGMAX --> TORCH_CONVERT
    TORCH_CONVERT --> TORCH_DATA
    TORCH_CONVERT --> INT_LABELS
```

The conversion is implemented consistently across both TensorFlow examples:

Sources: [autoattack/examples/eval_tf1.py:128-131](), [autoattack/examples/eval_tf2.py:127-129]()

## Model Adaptation Requirements

### TensorFlow Model Preparation

Both TensorFlow examples require specific model preparation steps:

```mermaid
graph TD
    subgraph "Model Loading"
        KERAS_MODEL["mnist_model()<br/>tf.keras.Sequential definition"]
        LOAD_WEIGHTS["load_weights(MODEL_PATH)<br/>Restore trained parameters"]
    end
    
    subgraph "Model Modification"
        LAYER_EXTRACT["get_layer(index=-2)<br/>Remove softmax activation"]
        MODEL_REBUILD["tf.keras.models.Model<br/>Rebuild without final activation"]
    end
    
    subgraph "Adapter Creation"
        TF1_SETUP["tf.placeholder setup<br/>Input/output definition"]
        TF2_DIRECT["Direct model usage<br/>Simplified approach"]
        ADAPTER["ModelAdapter instantiation<br/>Framework-specific wrapper"]
    end
    
    KERAS_MODEL --> LOAD_WEIGHTS
    LOAD_WEIGHTS --> LAYER_EXTRACT
    LAYER_EXTRACT --> MODEL_REBUILD
    MODEL_REBUILD --> TF1_SETUP
    MODEL_REBUILD --> TF2_DIRECT
    TF1_SETUP --> ADAPTER
    TF2_DIRECT --> ADAPTER
```

The key insight is that AutoAttack expects raw logits, not probability distributions, requiring removal of the final softmax activation layer.

Sources: [autoattack/examples/eval_tf1.py:137-144](), [autoattack/examples/eval_tf2.py:137-139]()

---

# Page: PyTorch CIFAR-10 Example

# PyTorch CIFAR-10 Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoattack/examples/eval.py](autoattack/examples/eval.py)

</details>



This page provides a comprehensive walkthrough of the example script that demonstrates how to evaluate adversarial robustness of a PyTorch ResNet18 model on the CIFAR-10 dataset using AutoAttack. The example covers model loading, dataset preparation, AutoAttack configuration, and evaluation execution.

For general AutoAttack usage patterns, see [Core Architecture](#2). For PyTorch-specific integration details, see [PyTorch Integration](#4.1).

## Script Overview

The example script at [autoattack/examples/eval.py]() demonstrates a complete evaluation pipeline for assessing the adversarial robustness of a CNN model trained on CIFAR-10. The script provides command-line arguments for configurable evaluation parameters and supports both standard and individual attack modes.

### Example Execution Flow

```mermaid
flowchart TD
    START["Script Start"] --> ARGS["Parse Command Line Arguments"]
    ARGS --> MODEL_LOAD["Load ResNet18 Model"]
    MODEL_LOAD --> DATA_LOAD["Load CIFAR-10 Test Dataset"]
    DATA_LOAD --> AA_INIT["Initialize AutoAttack"]
    AA_INIT --> VERSION_CHECK{"Version Check"}
    
    VERSION_CHECK -->|custom| CUSTOM["Configure Custom Attacks"]
    VERSION_CHECK -->|standard/plus/rand| STANDARD["Use Default Configuration"]
    
    CUSTOM --> MODE_CHECK{"Individual Mode?"}
    STANDARD --> MODE_CHECK
    
    MODE_CHECK -->|No| STANDARD_EVAL["run_standard_evaluation()"]
    MODE_CHECK -->|Yes| INDIVIDUAL_EVAL["run_standard_evaluation_individual()"]
    
    STANDARD_EVAL --> SAVE_STANDARD["Save Combined Results"]
    INDIVIDUAL_EVAL --> SAVE_INDIVIDUAL["Save Individual Attack Results"]
    
    SAVE_STANDARD --> END["Script Complete"]
    SAVE_INDIVIDUAL --> END
```

Sources: [autoattack/examples/eval.py:17-83]()

## Model Setup and Loading

The script uses a ResNet18 architecture specifically designed for CIFAR-10 classification. The model loading process involves importing the architecture, loading a pre-trained checkpoint, and configuring the model for evaluation.

### Model Configuration

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Architecture | `ResNet18()` | CNN model class from resnet module |
| Checkpoint Loading | `torch.load(args.model)` | Load pre-trained weights |
| Device Placement | `model.cuda()` | Move model to GPU |
| Evaluation Mode | `model.eval()` | Disable training-specific layers |

The model setup follows this pattern:

[autoattack/examples/eval.py:33-38]()

```python
model = ResNet18()
ckpt = torch.load(args.model)
model.load_state_dict(ckpt)
model.cuda()
model.eval()
```

Sources: [autoattack/examples/eval.py:33-38]()

## Dataset Preparation

The script loads the CIFAR-10 test dataset using PyTorch's built-in dataset classes and prepares the data for batch processing.

### Data Loading Pipeline

```mermaid
graph LR
    CIFAR10["datasets.CIFAR10"] --> TRANSFORM["transforms.ToTensor()"]
    TRANSFORM --> DATALOADER["data.DataLoader"]
    DATALOADER --> BATCH_COLLECT["Collect All Batches"]
    BATCH_COLLECT --> X_TEST["x_test tensor"]
    BATCH_COLLECT --> Y_TEST["y_test tensor"]
    
    X_TEST --> AA_INPUT["AutoAttack Input"]
    Y_TEST --> AA_INPUT
```

The data preparation process involves:

1. **Transform Definition**: [autoattack/examples/eval.py:41-42]()
2. **Dataset Creation**: [autoattack/examples/eval.py:43]()
3. **DataLoader Setup**: [autoattack/examples/eval.py:44]()
4. **Tensor Concatenation**: [autoattack/examples/eval.py:55-58]()

Sources: [autoattack/examples/eval.py:40-58]()

## AutoAttack Configuration

The script initializes AutoAttack with configurable parameters that control the attack strategy, perturbation constraints, and logging behavior.

### Configuration Parameters

| Parameter | Purpose | Default Value | Command Line Flag |
|-----------|---------|---------------|-------------------|
| `model` | Target model to attack | ResNet18 instance | N/A |
| `norm` | Perturbation norm constraint | 'Linf' | `--norm` |
| `eps` | Perturbation budget | 8/255 ≈ 0.031 | `--epsilon` |
| `log_path` | Attack progress logging | './log_file.txt' | `--log_path` |
| `version` | Attack suite variant | 'standard' | `--version` |

### AutoAttack Initialization

[autoattack/examples/eval.py:51-53]()

```python
adversary = AutoAttack(model, norm=args.norm, eps=args.epsilon, 
                      log_path=args.log_path, version=args.version)
```

Sources: [autoattack/examples/eval.py:51-53]()

## Attack Execution Modes

The script supports two evaluation modes: standard evaluation where attacks run sequentially until success, and individual evaluation where each attack runs on all samples independently.

### Evaluation Mode Selection

```mermaid
graph TD
    ARGS_CHECK{"args.individual flag"}
    ARGS_CHECK -->|False| STANDARD_MODE["Standard Sequential Mode"]
    ARGS_CHECK -->|True| INDIVIDUAL_MODE["Individual Attack Mode"]
    
    STANDARD_MODE --> RUN_STANDARD["adversary.run_standard_evaluation()"]
    INDIVIDUAL_MODE --> RUN_INDIVIDUAL["adversary.run_standard_evaluation_individual()"]
    
    RUN_STANDARD --> SAVE_COMBINED["Save Combined Adversarial Examples"]
    RUN_INDIVIDUAL --> SAVE_SEPARATE["Save Per-Attack Results"]
```

### Standard Evaluation Mode

In standard mode, the script calls `run_standard_evaluation()` which executes attacks sequentially and stops early for samples that are successfully attacked:

[autoattack/examples/eval.py:69-70]()

Parameters include:
- `x_test[:args.n_ex]`: Input images (limited by `n_ex`)
- `y_test[:args.n_ex]`: True labels
- `bs=args.batch_size`: Batch size for processing
- `state_path=args.state_path`: Optional state persistence

### Individual Evaluation Mode

Individual mode runs each attack on all test samples independently using `run_standard_evaluation_individual()`:

[autoattack/examples/eval.py:77-78]()

Sources: [autoattack/examples/eval.py:67-82]()

## Custom Attack Configuration

The script demonstrates how to customize AutoAttack behavior by modifying attack parameters when using the 'custom' version.

### Custom Configuration Example

```mermaid
graph LR
    VERSION_CUSTOM["version == 'custom'"] --> SET_ATTACKS["attacks_to_run = ['apgd-ce', 'fab']"]
    SET_ATTACKS --> APGD_RESTARTS["apgd.n_restarts = 2"]
    SET_ATTACKS --> FAB_RESTARTS["fab.n_restarts = 2"]
    
    APGD_RESTARTS --> REDUCED_SUITE["Reduced Attack Suite"]
    FAB_RESTARTS --> REDUCED_SUITE
```

The custom configuration includes:

[autoattack/examples/eval.py:61-64]()

```python
if args.version == 'custom':
    adversary.attacks_to_run = ['apgd-ce', 'fab']
    adversary.apgd.n_restarts = 2
    adversary.fab.n_restarts = 2
```

This demonstrates:
- **Attack Selection**: Limiting to specific attacks (`apgd-ce`, `fab`)
- **Parameter Modification**: Reducing restart counts for faster evaluation
- **Runtime Customization**: Modifying configuration after initialization

Sources: [autoattack/examples/eval.py:60-65]()

## Result Storage and Output

The script saves adversarial examples and evaluation results with descriptive filenames that encode evaluation parameters for easy identification and analysis.

### Output File Naming Convention

| Mode | Filename Pattern | Components |
|------|------------------|------------|
| Standard | `aa_{version}_1_{n_samples}_eps_{epsilon}.pth` | Attack suite, version, sample count, epsilon |
| Individual | `aa_{version}_individual_1_{n_ex}_eps_{epsilon}.pth` | Includes individual mode indicator |

### File Content Structure

- **Standard Mode**: Dictionary with `adv_complete` key containing final adversarial examples
- **Individual Mode**: Complete results structure from `run_standard_evaluation_individual()`

The save operations occur at:
- Standard: [autoattack/examples/eval.py:72-73]()
- Individual: [autoattack/examples/eval.py:80-81]()

Sources: [autoattack/examples/eval.py:72-82]()

## Command Line Interface

The script provides comprehensive command-line configuration options for flexible evaluation scenarios.

### Available Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--data_dir` | str | './data' | CIFAR-10 dataset directory |
| `--norm` | str | 'Linf' | Perturbation norm (Linf, L2, L1) |
| `--epsilon` | float | 8/255 | Perturbation budget |
| `--model` | str | './model_test.pt' | Model checkpoint path |
| `--n_ex` | int | 1000 | Number of test samples |
| `--individual` | flag | False | Enable individual attack mode |
| `--save_dir` | str | './results' | Output directory |
| `--batch_size` | int | 500 | Evaluation batch size |
| `--log_path` | str | './log_file.txt' | Attack log file |
| `--version` | str | 'standard' | AutoAttack version |
| `--state-path` | Path | None | State persistence file |

Sources: [autoattack/examples/eval.py:18-30]()

---

# Page: TensorFlow MNIST Examples

# TensorFlow MNIST Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoattack/examples/eval_tf1.py](autoattack/examples/eval_tf1.py)
- [autoattack/examples/eval_tf2.py](autoattack/examples/eval_tf2.py)

</details>



This document covers the TensorFlow MNIST examples provided in AutoAttack, demonstrating how to evaluate model robustness using AutoAttack with both TensorFlow 1.x and TensorFlow 2.x models. The examples showcase the complete workflow from data loading to adversarial evaluation on the MNIST dataset.

For general TensorFlow integration patterns, see [TensorFlow Integration](#4.2). For PyTorch examples, see [PyTorch CIFAR-10 Example](#7.1).

## Overview

AutoAttack provides two complete MNIST examples that demonstrate framework-specific integration patterns:

- **TensorFlow 1.x Example** ([autoattack/examples/eval_tf1.py]()) - Session-based execution with `utils_tf.ModelAdapter`
- **TensorFlow 2.x Example** ([autoattack/examples/eval_tf2.py]()) - Eager execution with `utils_tf2.ModelAdapter`

Both examples implement identical CNN architectures and evaluation workflows, differing only in their TensorFlow-specific setup and adapter usage.

### Example Workflow

```mermaid
flowchart TD
    START["Script Start"] --> PARSE["arg_parser()"]
    PARSE --> INIT_TF["TensorFlow Initialization"]
    INIT_TF --> LOAD_DATA["mnist_loader.get_normalized_data()"]
    LOAD_DATA --> CONVERT["Data Format Conversion"]
    CONVERT --> CREATE_MODEL["mnist_model()"]
    CREATE_MODEL --> LOAD_WEIGHTS["model.load_weights()"]
    LOAD_WEIGHTS --> REMOVE_SOFTMAX["Remove Softmax Layer"]
    REMOVE_SOFTMAX --> CREATE_ADAPTER["ModelAdapter Creation"]
    CREATE_ADAPTER --> AUTOATTACK["AutoAttack Instantiation"]
    AUTOATTACK --> RUN_EVAL["run_standard_evaluation()"]
    RUN_EVAL --> SAVE_ADV["Save Adversarial Examples"]
```

Sources: [autoattack/examples/eval_tf1.py:107-151](), [autoattack/examples/eval_tf2.py:107-146]()

## Data Loading and Preprocessing

Both examples use the `mnist_loader` class to handle MNIST dataset operations with consistent preprocessing:

| Component | Configuration |
|-----------|---------------|
| Image dimensions | 28×28×1 (Height×Width×Channels) |
| Pixel range | [0.0, 1.0] normalized |
| L∞ epsilon | 0.3 |
| Number of classes | 10 |
| Test set | Full MNIST test set |

### MNIST Loader Implementation

```mermaid
classDiagram
    class mnist_loader {
        +n_class: int = 10
        +dim_x: int = 28
        +dim_y: int = 28
        +dim_z: int = 1
        +img_min: float = 0.0
        +img_max: float = 1.0
        +epsilon: float = 0.3
        +download() tuple
        +get_raw_data() tuple
        +get_normalized_data() tuple
    }
    
    mnist_loader --> "tf.keras.datasets.mnist" : loads_from
    mnist_loader --> "tf.keras.utils.to_categorical" : uses
```

The `mnist_loader.get_normalized_data()` method performs several preprocessing steps:
- Loads MNIST data using `tf.keras.datasets.mnist.load_data()`
- Converts to float32 and normalizes pixel values to [0, 1]
- One-hot encodes labels using `tf.keras.utils.to_categorical()`
- Adds channel dimension with `np.expand_dims()`

Sources: [autoattack/examples/eval_tf1.py:20-67](), [autoattack/examples/eval_tf2.py:20-67]()

## Model Architecture

Both examples implement an identical CNN architecture through the `mnist_model()` function:

### Network Structure

| Layer Type | Configuration | Output Shape |
|------------|---------------|--------------|
| Input | shape=(28,28,1) | (28, 28, 1) |
| Conv2D | 16 filters, 3×3, ReLU | (28, 28, 16) |
| Conv2D | 16 filters, 3×3, ReLU | (28, 28, 16) |
| MaxPooling2D | 2×2 pool | (14, 14, 16) |
| Conv2D | 16 filters, 3×3, ReLU | (14, 14, 16) |
| Conv2D | 16 filters, 3×3, ReLU | (14, 14, 16) |
| MaxPooling2D | 2×2 pool | (7, 7, 16) |
| Flatten | - | (784,) |
| Dense | 256 units, ReLU | (256,) |
| Dense | 10 units, no activation | (10,) |
| Softmax | activation='softmax' | (10,) |

### Model Adapter Preparation

A critical step in both examples is removing the softmax activation layer before creating the model adapter:

```mermaid
graph LR
    FULL_MODEL["Full Model\n(with softmax)"] --> EXTRACT["tf.keras.models.Model\n(inputs, layer[-2].output)"]
    EXTRACT --> LOGIT_MODEL["Logit Model\n(without softmax)"]
    LOGIT_MODEL --> ADAPTER["ModelAdapter"]
    
    ADAPTER --> TF1_ADAPTER["utils_tf.ModelAdapter\n(TF 1.x)"]
    ADAPTER --> TF2_ADAPTER["utils_tf2.ModelAdapter\n(TF 2.x)"]
```

This ensures the adapter receives raw logits rather than softmax probabilities, which is required for gradient-based attacks.

Sources: [autoattack/examples/eval_tf1.py:70-93, 137-139](), [autoattack/examples/eval_tf2.py:70-93, 137-138]()

## TensorFlow 1.x Specific Setup

The TensorFlow 1.x example demonstrates session-based execution patterns required for older TensorFlow versions:

### Session Configuration

```mermaid
graph TD
    CLEAR["tf.compat.v1.keras.backend.clear_session()"] --> GPU_OPTS["tf.compat.v1.GPUOptions(allow_growth=True)"]
    GPU_OPTS --> SESSION["tf.compat.v1.Session()"]
    SESSION --> SET_SESSION["tf.compat.v1.keras.backend.set_session()"]
    SET_SESSION --> LEARNING_PHASE["tf.compat.v1.keras.backend.set_learning_phase(0)"]
```

### Model Adapter Creation

The TF1 adapter requires explicit placeholder definition and session management:

| Component | Purpose |
|-----------|---------|
| `y_input` | `tf.placeholder(tf.int64)` for labels |
| `x_input` | Model input tensor |
| `logits` | Model output tensor |
| `sess` | TensorFlow session object |

The `utils_tf.ModelAdapter` constructor takes these components: `ModelAdapter(logits, x_input, y_input, sess)`.

Sources: [autoattack/examples/eval_tf1.py:117-121, 141-144]()

## TensorFlow 2.x Specific Setup

The TensorFlow 2.x example uses eager execution with simplified GPU configuration:

### GPU Memory Management

```mermaid
graph TD
    LIST_GPUS["tf.config.list_physical_devices('GPU')"] --> LOOP["for gpu in gpus"]
    LOOP --> SET_MEMORY["tf.config.experimental.set_memory_growth(gpu, True)"]
```

### Model Adapter Creation

The TF2 adapter requires only the Keras model:

The `utils_tf2.ModelAdapter` constructor simply takes the model: `ModelAdapter(atk_model)`.

This simplified interface leverages TensorFlow 2.x's eager execution and automatic differentiation capabilities.

Sources: [autoattack/examples/eval_tf2.py:117-119, 139]()

## Data Format Conversion

Both examples perform critical data format conversion to bridge TensorFlow and PyTorch conventions:

### Format Transformation Pipeline

```mermaid
graph LR
    TF_FORMAT["TensorFlow Format\n(N, H, W, C)"] --> TRANSPOSE["np.transpose\n(0, 3, 1, 2)"]
    TRANSPOSE --> TORCH_FORMAT["PyTorch Format\n(N, C, H, W)"]
    
    ONEHOT["One-hot Labels\n(N, 10)"] --> ARGMAX["np.argmax\n(axis=1)"]
    ARGMAX --> CLASS_LABELS["Class Labels\n(N,)"]
    
    TORCH_FORMAT --> CUDA_TENSOR["torch.tensor.cuda()"]
    CLASS_LABELS --> TORCH_LABELS["torch.tensor"]
```

### Conversion Implementation

| Step | TensorFlow → PyTorch |
|------|---------------------|
| Image data | `np.transpose(testX, (0, 3, 1, 2))` |
| Label format | `np.argmax(testY, axis=1)` |
| Tensor creation | `torch.from_numpy().float().cuda()` |

This conversion ensures compatibility with AutoAttack's PyTorch-based internal implementation while maintaining the original TensorFlow model interface.

Sources: [autoattack/examples/eval_tf1.py:128-131](), [autoattack/examples/eval_tf2.py:127-129]()

## AutoAttack Execution

Both examples use identical AutoAttack configuration and execution:

### AutoAttack Configuration

```mermaid
graph TD
    MODEL_ADAPTER["ModelAdapter"] --> AUTOATTACK["AutoAttack Constructor"]
    CONFIG["Configuration:\nnorm='Linf'\neps=0.3\nversion='standard'\nis_tf_model=True"] --> AUTOATTACK
    AUTOATTACK --> RUN_EVAL["run_standard_evaluation()"]
    
    DATA["torch_testX, torch_testY"] --> RUN_EVAL
    PARAMS["bs=1000\nreturn_labels=True"] --> RUN_EVAL
    
    RUN_EVAL --> ADV_RESULTS["x_adv, y_adv"]
```

### Execution Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `norm` | 'Linf' | L∞ norm constraint |
| `eps` | 0.3 | Maximum perturbation |
| `version` | 'standard' | Standard attack suite |
| `is_tf_model` | True | TensorFlow model flag |
| `bs` | 1000 | Batch size |
| `return_labels` | True | Return adversarial labels |

### Output Processing

The adversarial examples are converted back to TensorFlow format for saving:
- `np.moveaxis(x_adv.cpu().numpy(), 1, 3)` converts from PyTorch (N,C,H,W) to TensorFlow (N,H,W,C)
- Results saved as `mnist_adv.npy`

Sources: [autoattack/examples/eval_tf1.py:147-150](), [autoattack/examples/eval_tf2.py:142-145]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoattack/autopgd_base.py](autoattack/autopgd_base.py)
- [autoattack/fab_base.py](autoattack/fab_base.py)
- [autoattack/square.py](autoattack/square.py)

</details>



This document covers advanced usage patterns, custom attack development techniques, and performance optimization strategies for the AutoAttack framework. It focuses on extending the core attack algorithms, implementing custom attacks, and optimizing evaluation performance for large-scale robustness testing.

For basic usage patterns and getting started, see [Quick Start Guide](#1.2). For detailed implementation guides on custom attacks, see [Custom Attack Development](#8.1). For troubleshooting and performance tuning, see [Performance and Troubleshooting](#8.2).

## Attack Algorithm Architecture

The AutoAttack framework is built around extensible base classes that provide common functionality for adversarial attacks. Understanding this architecture is essential for developing custom attacks or modifying existing ones.

### Base Class Hierarchy

```mermaid
classDiagram
    class APGDAttack {
        +predict: function
        +norm: str
        +n_iter: int
        +eps: float
        +loss: str
        +eot_iter: int
        +attack_single_run()
        +perturb()
        +normalize()
        +dlr_loss()
        +check_oscillation()
    }
    
    class APGDAttack_targeted {
        +n_target_classes: int
        +y_target: tensor
        +dlr_loss_targeted()
        +ce_loss_targeted()
        +perturb()
    }
    
    class FABAttack {
        +norm: str
        +n_restarts: int
        +n_iter: int
        +alpha_max: float
        +eta: float
        +beta: float
        +attack_single_run()
        +perturb()
        +_predict_fn()
        +get_diff_logits_grads_batch()
    }
    
    class SquareAttack {
        +predict: function
        +norm: str
        +n_queries: int
        +p_init: float
        +loss: str
        +attack_single_run()
        +perturb()
        +margin_and_loss()
        +p_selection()
        +eta()
    }
    
    APGDAttack <|-- APGDAttack_targeted
```

**Sources:** [autoattack/autopgd_base.py:89-687](), [autoattack/fab_base.py:23-330](), [autoattack/square.py:20-619]()

### Core Attack Interface Pattern

All attack classes follow a common interface pattern that enables seamless integration with the AutoAttack orchestrator:

```mermaid
flowchart TD
    subgraph "Attack Interface Contract"
        INIT["__init__(predict, norm, eps, ...)"]
        PERTURB["perturb(x, y) -> adversarial_examples"]
        SINGLE["attack_single_run(x, y) -> results"]
    end
    
    subgraph "Common Components"
        NORM["normalize(x)"]
        PROJ["projection_functions()"]
        LOSS["loss_functions(x, y)"]
        CHECK["shape_checking()"]
    end
    
    subgraph "Framework Integration"
        TF_CHECK["is_tf_model flag"]
        DEVICE["device management"]
        SEED["random seed control"]
        VERBOSE["logging and verbosity"]
    end
    
    INIT --> PERTURB
    PERTURB --> SINGLE
    SINGLE --> NORM
    SINGLE --> PROJ
    SINGLE --> LOSS
    SINGLE --> CHECK
    
    INIT --> TF_CHECK
    INIT --> DEVICE
    INIT --> SEED
    INIT --> VERBOSE
```

**Sources:** [autoattack/autopgd_base.py:105-151](), [autoattack/fab_base.py:37-66](), [autoattack/square.py:36-66]()

## Advanced Configuration Patterns

### Multi-Stage Attack Scheduling

Advanced attacks often use multi-stage scheduling to improve convergence and success rates. The APGD implementation demonstrates this pattern:

```mermaid
flowchart LR
    subgraph "APGD Scheduling"
        LARGER["use_largereps flag"]
        EPS1["3.0 * eps_orig"]
        EPS2["2.0 * eps_orig"] 
        EPS3["1.0 * eps_orig"]
        ITER1["0.3 * n_iter"]
        ITER2["0.3 * n_iter"]
        ITER3["0.4 * n_iter"]
    end
    
    subgraph "Square Attack Scheduling"
        P_INIT["p_init parameter"]
        P_SCHED["p_selection(iteration)"]
        P_VALUES["p_init/2, p_init/4, ..., p_init/512"]
        QUERIES["based on n_queries progress"]
    end
    
    LARGER --> EPS1
    EPS1 --> EPS2
    EPS2 --> EPS3
    EPS1 --> ITER1
    EPS2 --> ITER2
    EPS3 --> ITER3
    
    P_INIT --> P_SCHED
    P_SCHED --> P_VALUES
    P_SCHED --> QUERIES
```

**Sources:** [autoattack/autopgd_base.py:485-494](), [autoattack/square.py:192-219]()

### Expectation over Transformation (EoT) Integration

For handling randomized defenses, attacks support EoT through the `eot_iter` parameter:

| Parameter | Purpose | Implementation Location |
|-----------|---------|----------------------|
| `eot_iter` | Number of EoT iterations | [autoattack/autopgd_base.py:114]() |
| Gradient accumulation | Average gradients over iterations | [autoattack/autopgd_base.py:266-282]() |
| Loss computation | Average loss over iterations | [autoattack/autopgd_base.py:364-379]() |

## Custom Attack Development Patterns

### Essential Methods to Implement

When developing custom attacks, certain methods must be implemented to ensure compatibility:

```mermaid
graph TD
    subgraph "Required Methods"
        PERTURB["perturb(x, y)"]
        INIT["__init__(predict, ...)"]
        ATTACK_RUN["attack_single_run(x, y)"]
    end
    
    subgraph "Optional Override Methods"
        NORMALIZE["normalize(x)"]
        LOSS_FN["custom_loss_function(x, y)"]
        PROJECTION["custom_projection(x, eps)"]
        CHECK_SHAPE["check_shape(x)"]
    end
    
    subgraph "Framework Integration Methods"
        DEVICE_MGMT["device management"]
        SEED_CTRL["random seed control"]
        VERBOSE_LOG["verbose logging"]
    end
    
    INIT --> PERTURB
    PERTURB --> ATTACK_RUN
    ATTACK_RUN --> NORMALIZE
    ATTACK_RUN --> LOSS_FN
    ATTACK_RUN --> PROJECTION
    
    INIT --> DEVICE_MGMT
    INIT --> SEED_CTRL
    INIT --> VERBOSE_LOG
```

**Sources:** [autoattack/autopgd_base.py:445-540](), [autoattack/fab_base.py:265-329](), [autoattack/square.py:549-618]()

### Advanced Loss Functions

The framework supports multiple loss functions optimized for different attack scenarios:

| Loss Type | Use Case | Implementation |
|-----------|----------|----------------|
| `'ce'` | Standard cross-entropy | [autoattack/autopgd_base.py:241]() |
| `'dlr'` | Difference of Logits Ratio | [autoattack/autopgd_base.py:191-197]() |
| `'dlr-targeted'` | Targeted DLR variant | [autoattack/autopgd_base.py:595-600]() |
| `'margin'` | Margin-based loss | [autoattack/square.py:83-84]() |

## Performance Optimization Techniques

### Memory-Efficient Batch Processing

Large-scale evaluations require careful memory management. The attacks implement several optimization patterns:

```mermaid
flowchart TD
    subgraph "Batch Management"
        FULL_BATCH["Full batch input"]
        FILTER["acc.nonzero().squeeze()"]
        SUBSET["x[ind_to_fool]"]
        PROCESS["attack_single_run()"]
        UPDATE["Update only failed samples"]
    end
    
    subgraph "Memory Optimization"
        DETACH["tensor.detach().clone()"]
        NO_GRAD["torch.no_grad() context"]
        DEL_TEMP["Delete temporary tensors"]
        DEVICE_OPT["Optimal device placement"]
    end
    
    FULL_BATCH --> FILTER
    FILTER --> SUBSET
    SUBSET --> PROCESS
    PROCESS --> UPDATE
    
    PROCESS --> DETACH
    PROCESS --> NO_GRAD
    PROCESS --> DEL_TEMP
    PROCESS --> DEVICE_OPT
```

**Sources:** [autoattack/autopgd_base.py:500-523](), [autoattack/fab_base.py:278-297](), [autoattack/square.py:587-605]()

### Adaptive Step Size and Convergence Control

Advanced attacks implement sophisticated convergence detection and step size adaptation:

| Technique | Purpose | Implementation |
|-----------|---------|----------------|
| Oscillation detection | Prevent gradient oscillation | [autoattack/autopgd_base.py:166-171]() |
| Adaptive step size | Dynamic learning rate | [autoattack/autopgd_base.py:406-423]() |
| Early stopping | Terminate on convergence | [autoattack/square.py:302-303]() |
| Checkpoint scheduling | Periodic convergence checks | [autoattack/autopgd_base.py:152-155]() |

### Framework-Specific Optimizations

The attacks include optimizations for different ML frameworks:

```mermaid
graph LR
    subgraph "PyTorch Optimizations"
        PT_GRAD["torch.autograd.grad()"]
        PT_NOGRD["torch.no_grad()"]
        PT_SEED["torch.random.manual_seed()"]
    end
    
    subgraph "TensorFlow Optimizations"  
        TF_FLAG["is_tf_model flag"]
        TF_LOSS["model.get_logits_loss_grad_*()"]
        TF_PRED["model.predict()"]
    end
    
    subgraph "Device Management"
        DEVICE_AUTO["Automatic device detection"]
        DEVICE_OPT["Optimal tensor placement"]
        CUDA_SEED["torch.cuda.random.manual_seed()"]
    end
    
    PT_GRAD --> TF_FLAG
    PT_NOGRD --> TF_LOSS
    PT_SEED --> TF_PRED
    
    TF_FLAG --> DEVICE_AUTO
    TF_LOSS --> DEVICE_OPT
    TF_PRED --> CUDA_SEED
```

**Sources:** [autoattack/autopgd_base.py:266-281](), [autoattack/autopgd_base.py:145](), [autoattack/autopgd_base.py:497-498]()

This advanced architecture enables the development of sophisticated attacks while maintaining compatibility with the AutoAttack evaluation framework. The modular design allows for extensive customization while preserving the standardized interface required for robust evaluation protocols.

---

# Page: Custom Attack Development

# Custom Attack Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoattack/autopgd_base.py](autoattack/autopgd_base.py)
- [autoattack/fab_base.py](autoattack/fab_base.py)
- [autoattack/square.py](autoattack/square.py)

</details>



This document provides a technical guide for implementing new adversarial attack algorithms within the AutoAttack framework. It covers the base classes, required interfaces, and implementation patterns needed to create custom attacks that integrate seamlessly with the AutoAttack evaluation system.

For information about using existing attacks, see [Attack Algorithms](#3). For details about integrating custom attacks with different ML frameworks, see [Framework Integration](#4).

## Base Attack Classes

AutoAttack provides three primary base classes that serve as templates for different types of adversarial attacks. Each implements a common interface while supporting different algorithmic approaches.

```mermaid
classDiagram
    class APGDAttack {
        +predict: function
        +norm: str
        +n_iter: int
        +eps: float
        +loss: str
        +attack_single_run(x, y)
        +perturb(x, y)
        +dlr_loss(x, y)
        +normalize(x)
    }
    
    class APGDAttack_targeted {
        +n_target_classes: int
        +y_target: tensor
        +dlr_loss_targeted(x, y)
        +ce_loss_targeted(x, y)
    }
    
    class FABAttack {
        +norm: str
        +n_restarts: int
        +eps: float
        +attack_single_run(x, y, use_rand_start, is_targeted)
        +perturb(x, y)
        +_predict_fn(x)*
        +_get_predicted_label(x)*
        +get_diff_logits_grads_batch(imgs, la)*
    }
    
    class SquareAttack {
        +predict: function
        +norm: str
        +n_queries: int
        +eps: float
        +attack_single_run(x, y)
        +perturb(x, y)
        +margin_and_loss(x, y)
        +p_selection(it)
    }
    
    APGDAttack_targeted --|> APGDAttack
    
    note for FABAttack "Abstract methods marked with *\nmust be implemented by subclasses"
```

Sources: [autoattack/autopgd_base.py:89-148](), [autoattack/autopgd_base.py:566-594](), [autoattack/fab_base.py:23-82](), [autoattack/square.py:20-66]()

## Core Interface Requirements

All custom attacks must implement a standardized interface to integrate with AutoAttack's orchestration system. The following diagram shows the essential methods and their relationships:

```mermaid
flowchart TD
    subgraph "Required Interface"
        INIT["__init__(predict, norm, eps, ...)"]
        PERTURB["perturb(x, y)"]
        SINGLE_RUN["attack_single_run(x, y)"]
    end
    
    subgraph "Common Parameters"
        PREDICT["predict: callable"]
        NORM["norm: str ('Linf', 'L2', 'L1')"]
        EPS["eps: float"]
        RESTARTS["n_restarts: int"]
        VERBOSE["verbose: bool"]
        DEVICE["device: torch.device"]
    end
    
    subgraph "Attack-Specific Logic"
        GRAD_COMP["Gradient Computation"]
        PROJ_OPS["Projection Operations"]
        LOSS_FUNC["Loss Functions"]
        STEP_LOGIC["Stepping Logic"]
    end
    
    INIT --> PREDICT
    INIT --> NORM
    INIT --> EPS
    INIT --> RESTARTS
    INIT --> VERBOSE
    INIT --> DEVICE
    
    PERTURB --> SINGLE_RUN
    SINGLE_RUN --> GRAD_COMP
    SINGLE_RUN --> PROJ_OPS
    SINGLE_RUN --> LOSS_FUNC
    SINGLE_RUN --> STEP_LOGIC
    
    PERTURB --> |"Returns adversarial examples"| OUTPUT["torch.Tensor"]
```

Sources: [autoattack/autopgd_base.py:105-151](), [autoattack/fab_base.py:37-66](), [autoattack/square.py:36-66]()

### Essential Method Signatures

| Method | Purpose | Required Return Type |
|--------|---------|---------------------|
| `__init__(self, predict, ...)` | Initialize attack parameters | None |
| `perturb(self, x, y=None)` | Main entry point for attack execution | `torch.Tensor` |
| `attack_single_run(self, x, y)` | Core attack logic for single restart | Attack-specific |

The `predict` parameter must be a callable that takes a tensor `x` and returns model logits or predictions.

Sources: [autoattack/autopgd_base.py:445-541](), [autoattack/fab_base.py:265-329](), [autoattack/square.py:549-618]()

## Implementation Patterns

### Gradient-Based Attacks

For gradient-based attacks like APGD, the core pattern involves iterative gradient computation and projection:

```mermaid
flowchart TD
    START["Initialize perturbation"] --> LOOP_START["For each iteration"]
    LOOP_START --> GRAD_COMP["Compute gradients"]
    GRAD_COMP --> STEP["Apply gradient step"]
    STEP --> PROJECT["Project to constraint set"]
    PROJECT --> CLAMP["Clamp to valid range [0,1]"]
    CLAMP --> CHECK["Check stopping criteria"]
    CHECK --> |"Continue"| LOOP_START
    CHECK --> |"Stop"| RETURN["Return adversarial example"]
    
    subgraph "Norm-Specific Operations"
        PROJECT --> LINF_PROJ["L∞: torch.clamp(x, orig-eps, orig+eps)"]
        PROJECT --> L2_PROJ["L2: normalize + scale by eps"]
        PROJECT --> L1_PROJ["L1: L1_projection(x, delta, eps)"]
    end
```

Key implementation details:
- Gradient computation uses `torch.autograd.grad()` or equivalent
- Loss functions include cross-entropy (`ce`) and DLR (`dlr`)
- Projection operations maintain constraint adherence

Sources: [autoattack/autopgd_base.py:264-443](), [autoattack/autopgd_base.py:19-83]()

### Query-Based Attacks

Query-based attacks like Square Attack follow a different pattern focused on iterative sampling:

```mermaid
flowchart TD
    START["Initialize random perturbation"] --> LOOP_START["For each query"]
    LOOP_START --> SAMPLE["Sample perturbation candidate"]
    SAMPLE --> APPLY["Apply to current best"]
    APPLY --> QUERY["Query model prediction"]
    QUERY --> EVAL["Evaluate improvement"]
    EVAL --> |"Better"| UPDATE["Update best perturbation"]
    EVAL --> |"Worse"| REJECT["Reject candidate"]
    UPDATE --> CHECK["Check query budget"]
    REJECT --> CHECK
    CHECK --> |"Continue"| LOOP_START
    CHECK --> |"Stop"| RETURN["Return best adversarial example"]
    
    subgraph "Square Attack Specifics"
        SAMPLE --> SQUARES["Generate random squares"]
        SQUARES --> P_SCHEDULE["Apply p_selection schedule"]
    end
```

Key components:
- `margin_and_loss()` evaluates candidate quality
- `p_selection()` adapts square size over iterations
- No gradient computation required

Sources: [autoattack/square.py:221-547](), [autoattack/square.py:68-87](), [autoattack/square.py:192-219]()

## Framework Integration Patterns

### PyTorch Integration

Direct PyTorch integration follows the simplest pattern:

```python
# Constructor expects torch.nn.Module or callable
def __init__(self, predict, ...):
    self.model = predict

# Forward pass and gradient computation
with torch.enable_grad():
    logits = self.model(x_adv)
    loss = criterion(logits, y)
grad = torch.autograd.grad(loss, [x_adv])[0]
```

Sources: [autoattack/autopgd_base.py:126](), [autoattack/autopgd_base.py:268-273]()

### TensorFlow Integration

TensorFlow models require adapter pattern integration:

```mermaid
flowchart LR
    TF_MODEL["TensorFlow Model"] --> ADAPTER["ModelAdapter"]
    ADAPTER --> UNIFIED["Unified Interface"]
    UNIFIED --> ATTACK["Custom Attack"]
    
    subgraph "Adapter Methods"
        ADAPTER --> PREDICT["predict(x)"]
        ADAPTER --> LOGITS_LOSS["get_logits_loss_grad_*()"]
    end
```

Custom attacks check `is_tf_model` flag and use adapter methods instead of direct PyTorch operations.

Sources: [autoattack/autopgd_base.py:254-280](), [autoattack/autopgd_base.py:120](), [autoattack/autopgd_base.py:145]()

## Extension Approaches

### Extending Existing Base Classes

The most straightforward approach is extending existing base classes:

```python
class CustomAPGD(APGDAttack):
    def __init__(self, predict, custom_param=None, **kwargs):
        super().__init__(predict, **kwargs)
        self.custom_param = custom_param
    
    def custom_loss(self, x, y):
        # Implement custom loss function
        pass
    
    def attack_single_run(self, x, y, x_init=None):
        # Override with custom logic while maintaining interface
        pass
```

### Creating New Attack Classes

For fundamentally different algorithms, implement the core interface from scratch:

```python
class NewAttackAlgorithm:
    def __init__(self, predict, norm='Linf', eps=None, **kwargs):
        self.model = predict
        self.norm = norm
        self.eps = eps
        # Initialize other parameters
    
    def perturb(self, x, y=None):
        # Main entry point - must return adversarial examples
        pass
    
    def attack_single_run(self, x, y):
        # Core algorithm implementation
        pass
```

Sources: Pattern derived from [autoattack/autopgd_base.py:89-148](), [autoattack/square.py:36-66]()

### Norm Support Implementation

Supporting multiple norms requires implementing norm-specific operations:

| Norm | Projection | Normalization | Distance Metric |
|------|------------|---------------|-----------------|
| L∞ | `torch.clamp(x, low, high)` | `x / x.abs().max()` | `(x-y).abs().max()` |
| L2 | `x * min(eps, norm) / norm` | `x / x.norm()` | `(x-y).norm()` |
| L1 | `L1_projection(orig, delta, eps)` | `x / x.abs().sum()` | `(x-y).abs().sum()` |

Sources: [autoattack/autopgd_base.py:176-189](), [autoattack/autopgd_base.py:328-356](), [autoattack/square.py:121-133]()

## AutoAttack Integration

Custom attacks integrate with the main AutoAttack framework through the attack list configuration:

```mermaid
flowchart TD
    AUTOATTACK["AutoAttack.__init__()"] --> CONFIG["Configure attack list"]
    CONFIG --> CUSTOM["Add custom attack instance"]
    CUSTOM --> RUN["run_standard_evaluation()"]
    RUN --> ORCHESTRATE["Attack orchestration loop"]
    
    subgraph "Integration Points"
        CUSTOM --> VERSION["attacks_to_run list"]
        VERSION --> ROBUST_FLAGS["Update robust_flags tensor"]
        ROBUST_FLAGS --> STATE["EvaluationState tracking"]
    end
```

Custom attacks must return adversarial examples in the same format as built-in attacks to maintain compatibility with state management and result aggregation.

Sources: Architecture pattern from system overview and [autoattack/autopgd_base.py:445](), [autoattack/fab_base.py:265](), [autoattack/square.py:549]()

---

# Page: Performance and Troubleshooting

# Performance and Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoattack/autoattack.py](autoattack/autoattack.py)
- [autoattack/checks.py](autoattack/checks.py)
- [flags_doc.md](flags_doc.md)

</details>



This page provides guidance on optimizing AutoAttack performance and troubleshooting common issues that may arise during adversarial robustness evaluation. It covers performance tuning, memory management, and interpretation of validation warnings.

For information about the underlying validation system mechanics, see [Defense Validation System](#5). For state persistence implementation details, see [State Management](#6).

## Performance Optimization

### Memory Management and Batch Processing

AutoAttack employs several strategies to manage memory efficiently during evaluation. The primary mechanism is batch processing, which processes samples in configurable chunks to prevent out-of-memory errors.

```mermaid
flowchart TD
    INPUT["Input Data<br/>(x_orig, y_orig)"] --> BATCH_CALC["Calculate Batches<br/>n_batches = ceil(N / bs)"]
    BATCH_CALC --> ROBUST_FILTER["Filter Robust Samples<br/>robust_lin_idcs = nonzero(robust_flags)"]
    ROBUST_FILTER --> BATCH_LOOP["Process Batch Loop<br/>for batch_idx in range(n_batches)"]
    BATCH_LOOP --> GPU_TRANSFER["Transfer to Device<br/>x.clone().to(device)"]
    GPU_TRANSFER --> NO_GRAD["torch.no_grad() Context<br/>Disable gradient tracking"]
    NO_GRAD --> ATTACK_EXEC["Execute Attack<br/>adv_curr = attack.perturb(x, y)"]
    ATTACK_EXEC --> UPDATE_FLAGS["Update Robust Flags<br/>robust_flags[non_robust_idcs] = False"]
    UPDATE_FLAGS --> EARLY_STOP{All Samples<br/>Non-robust?}
    EARLY_STOP -->|Yes| COMPLETE["Complete Evaluation"]
    EARLY_STOP -->|No| BATCH_LOOP
```

**Performance Configuration Parameters:**

| Parameter | Default | Purpose | Memory Impact |
|-----------|---------|---------|---------------|
| `bs` | 250 | Batch size for processing | Linear |
| `n_restarts` | 1-5 | Attack restarts per sample | Multiplicative |
| `n_iter` | 100 | Iterations per attack | Constant |
| `device` | 'cuda' | Computation device | N/A |

The batch processing logic in [`autoattack/autoattack.py:123-244`]() implements dynamic sample filtering, where only robust samples are processed in subsequent attacks. This provides significant performance improvements as attacks progress.

Sources: [`autoattack/autoattack.py:81-244`]()

### GPU Optimization and Device Management

AutoAttack automatically manages device placement and memory transfers. The system uses several optimization strategies:

```mermaid
graph LR
    CPU_DATA["CPU Data Storage<br/>x_orig, y_orig"] --> GPU_BATCH["GPU Batch Transfer<br/>x.clone().to(device)"]
    GPU_BATCH --> GPU_COMPUTE["GPU Computation<br/>attack.perturb()"]
    GPU_COMPUTE --> CPU_RESULT["CPU Result Storage<br/>x_adv[idcs] = result.to(x_adv.device)"]
    CPU_RESULT --> MEMORY_CLEANUP["Automatic Cleanup<br/>Batch tensors released"]
    
    subgraph "Memory Optimization"
        NO_GRAD["torch.no_grad()<br/>Disable autograd"]
        CLONE["Tensor Cloning<br/>Minimize memory refs"]
        DEVICE_SYNC["Device Synchronization<br/>Proper tensor movement"]
    end
```

**GPU Memory Management Best Practices:**

1. **Reduce batch size** if encountering CUDA out-of-memory errors
2. **Use `torch.no_grad()`** context for inference-only operations
3. **Enable mixed precision** for compatible models (external to AutoAttack)
4. **Monitor GPU utilization** during long evaluations

The device management logic in [`autoattack/autoattack.py:131-132,175-176`]() ensures proper tensor placement and cleanup.

Sources: [`autoattack/autoattack.py:121-180`]()

### State Persistence for Long Evaluations

For large-scale evaluations, AutoAttack provides state persistence to resume interrupted runs:

```mermaid
flowchart TD
    START["Start Evaluation"] --> CHECK_STATE{State File<br/>Exists?}
    CHECK_STATE -->|Yes| RESTORE["EvaluationState.from_disk()<br/>Restore progress"]
    CHECK_STATE -->|No| CREATE["Create New State<br/>EvaluationState()"]
    
    RESTORE --> VALIDATE["Validate Attack Set<br/>set(attacks_to_run) == state.attacks_to_run"]
    CREATE --> SAVE_INITIAL["state.to_disk()<br/>Save initial state"]
    
    VALIDATE --> FILTER_ATTACKS["Filter Completed Attacks<br/>attacks_to_run - state.run_attacks"]
    SAVE_INITIAL --> FILTER_ATTACKS
    
    FILTER_ATTACKS --> RUN_ATTACK["Execute Remaining Attacks"]
    RUN_ATTACK --> UPDATE_STATE["state.add_run_attack(attack)<br/>state.robust_flags = robust_flags"]
    UPDATE_STATE --> SAVE_STATE["state.to_disk(force=True)<br/>Persist progress"]
    SAVE_STATE --> NEXT_ATTACK{More Attacks?}
    NEXT_ATTACK -->|Yes| RUN_ATTACK
    NEXT_ATTACK -->|No| COMPLETE["Complete Evaluation"]
```

**State Management Features:**

- **Automatic checkpointing** after each attack completes
- **Robust flags persistence** tracks which samples remain robust
- **Attack progress tracking** prevents duplicate work
- **Validation** ensures state consistency on resume

The state persistence implementation in [`autoattack/autoattack.py:87-99,237-244`]() enables reliable resumption of evaluations.

Sources: [`autoattack/autoattack.py:87-99,237-244`]()

## Troubleshooting Common Issues

### Validation Check System

AutoAttack includes comprehensive validation checks to detect problematic defense configurations and provide actionable guidance:

```mermaid
graph TD
    MODEL_INPUT["Model Input"] --> PRE_CHECKS["Pre-evaluation Checks"]
    
    subgraph "Defense Validation Checks"
        RAND_CHECK["check_randomized()<br/>Detect non-deterministic behavior"]
        RANGE_CHECK["check_range_output()<br/>Detect probability vs logits"]
        DYNAMIC_CHECK["check_dynamic()<br/>Detect optimization-based defenses"]
        GRAD_CHECK["check_zero_gradients()<br/>Detect gradient masking"]
        SQUARE_CHECK["check_square_sr()<br/>Compare attack effectiveness"]
        NCLASS_CHECK["check_n_classes()<br/>Validate target class counts"]
    end
    
    PRE_CHECKS --> RAND_CHECK
    PRE_CHECKS --> RANGE_CHECK
    PRE_CHECKS --> DYNAMIC_CHECK
    
    RAND_CHECK --> VERSION_WARN["Warning: Use version='rand'<br/>for randomized defenses"]
    RANGE_CHECK --> LOGITS_WARN["Warning: Ensure logits output<br/>not probability distribution"]
    DYNAMIC_CHECK --> ADAPTIVE_WARN["Warning: Consider adaptive attacks<br/>for dynamic defenses"]
    
    subgraph "Runtime Checks"
        GRAD_CHECK --> GRAD_WARN["Warning: Zero gradients detected<br/>May indicate gradient masking"]
        SQUARE_CHECK --> SQUARE_WARN["Warning: Black-box outperforms white-box<br/>Possible gradient obfuscation"]
        NCLASS_CHECK --> CLASS_WARN["Warning: Invalid target class configuration"]
    end
```

**Check Implementation Details:**

| Check Function | Purpose | Location | Triggers When |
|----------------|---------|----------|---------------|
| `check_randomized()` | Detect stochastic defenses | [`checks.py:18-42`]() | Accuracy/logits vary across runs |
| `check_range_output()` | Detect probability outputs | [`checks.py:44-57`]() | Output resembles softmax distribution |
| `check_dynamic()` | Detect optimization defenses | [`checks.py:95-114`]() | Gradient functions called during inference |
| `check_zero_gradients()` | Detect gradient masking | [`checks.py:60-71`]() | Zero gradients with DLR loss |
| `check_square_sr()` | Compare attack effectiveness | [`checks.py:73-87`]() | Square Attack outperforms white-box |

Sources: [`autoattack/checks.py`](), [`autoattack/autoattack.py:111-119,242-243`]()

### Common Failure Modes and Solutions

#### Randomized Defense Detection

**Problem:** Model predictions vary across multiple forward passes.

**Symptoms:**
- Warning: "it seems to be a randomized defense! Please use version='rand'"
- Inconsistent accuracy measurements
- Attack failure due to moving targets

**Solution:**
```python
# Use EoT-enabled version for randomized defenses
autoattack = AutoAttack(model, norm='Linf', eps=8/255, version='rand')
```

The randomized defense check in [`autoattack/checks.py:18-42`]() compares multiple model evaluations to detect non-deterministic behavior.

#### Gradient Masking Issues

**Problem:** Zero gradients prevent gradient-based attacks from making progress.

**Symptoms:**
- Warning: "there are X points with zero gradient!"
- APGD attacks fail to find adversarial examples
- Poor attack success rates

**Solutions:**
1. **Use margin-based losses:** DLR loss often works better than cross-entropy
2. **Increase iterations:** More steps may overcome gradient sparsity  
3. **Try black-box attacks:** Square Attack doesn't rely on gradients
4. **Use BPDA:** For defenses with non-differentiable components

The gradient check in [`autoattack/checks.py:60-71`]() identifies samples with vanishing gradients.

#### Memory and Performance Issues

**Common Memory Problems:**

| Issue | Symptoms | Solution |
|-------|----------|----------|
| CUDA OOM | "out of memory" errors | Reduce batch size (`bs` parameter) |
| CPU Memory Exhaustion | System freezing/swapping | Reduce dataset size or use state persistence |
| Slow GPU Utilization | Low GPU usage | Increase batch size or check data transfer bottlenecks |

**Performance Tuning Strategies:**

```mermaid
flowchart LR
    PERF_ISSUE["Performance Issue"] --> DIAGNOSE{Diagnose Bottleneck}
    
    DIAGNOSE -->|Memory| MEM_SOLUTIONS["Memory Solutions<br/>• Reduce batch_size<br/>• Enable state persistence<br/>• Use smaller datasets"]
    DIAGNOSE -->|Compute| COMPUTE_SOLUTIONS["Compute Solutions<br/>• Increase batch_size<br/>• Reduce n_restarts<br/>• Use fewer attacks"]
    DIAGNOSE -->|I/O| IO_SOLUTIONS["I/O Solutions<br/>• Faster storage for state<br/>• Reduce logging verbosity<br/>• Minimize data copying"]
    
    MEM_SOLUTIONS --> MONITOR["Monitor Performance"]
    COMPUTE_SOLUTIONS --> MONITOR
    IO_SOLUTIONS --> MONITOR
```

#### Framework-Specific Issues

**TensorFlow Models:**
- Ensure proper adapter usage for TF 1.x vs 2.x
- Verify NHWC vs NCHW data format conversion
- Check session management for TF 1.x models

**PyTorch Models:**
- Ensure model is in evaluation mode (`model.eval()`)
- Verify device placement consistency
- Check for gradient computation during inference

The framework detection logic in [`autoattack/autoattack.py:31-67`]() automatically configures appropriate attack implementations.

Sources: [`autoattack/autoattack.py:31-67`](), [`autoattack/checks.py`]()

### Advanced Troubleshooting

#### Debugging Attack Effectiveness

When attacks appear ineffective, use this diagnostic approach:

```mermaid
flowchart TD
    LOW_ASR["Low Attack Success Rate"] --> CHECK_CLEAN["Verify Clean Accuracy<br/>autoattack.clean_accuracy()"]
    CHECK_CLEAN --> CHECK_VERSION["Check AutoAttack Version<br/>standard vs plus vs rand"]
    CHECK_VERSION --> RUN_INDIVIDUAL["Run Individual Attacks<br/>run_standard_evaluation_individual()"]
    
    RUN_INDIVIDUAL --> COMPARE_RESULTS["Compare Attack Results"]
    COMPARE_RESULTS --> IDENTIFY_WEAK["Identify Weakest Attack"]
    IDENTIFY_WEAK --> TUNE_PARAMS["Tune Attack Parameters<br/>• Increase iterations<br/>• More restarts<br/>• Higher query budget"]
    
    TUNE_PARAMS --> VALIDATE_IMPROVED["Validate Improvement"]
    VALIDATE_IMPROVED --> ADAPTIVE{Consider Adaptive<br/>Attack?}
    ADAPTIVE -->|Yes| CUSTOM_ATTACK["Develop Custom Attack<br/>See Custom Attack Development"]
    ADAPTIVE -->|No| ACCEPT_RESULTS["Accept Results"]
```

#### Performance Monitoring

The evaluation process includes built-in timing and progress reporting:

```python
# Example output from verbose evaluation
# robust accuracy after APGD-CE: 45.2% (total time 23.4 s)
# robust accuracy after APGD-T: 42.1% (total time 67.8 s)  
# robust accuracy after FAB-T: 40.3% (total time 134.2 s)
# robust accuracy after SQUARE: 38.9% (total time 289.1 s)
```

The timing logic in [`autoattack/autoattack.py:154,239-240`]() tracks cumulative evaluation time and per-attack progress.

Sources: [`autoattack/autoattack.py:154,230-240,276-300`]()
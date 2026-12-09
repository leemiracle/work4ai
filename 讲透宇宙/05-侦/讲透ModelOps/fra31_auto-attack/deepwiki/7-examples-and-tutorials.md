<!-- source: DeepWiki mcp.deepwiki.com · repo fra31/auto-attack · page 7 Examples and Tutorials · fetched 2026-11-28 -->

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


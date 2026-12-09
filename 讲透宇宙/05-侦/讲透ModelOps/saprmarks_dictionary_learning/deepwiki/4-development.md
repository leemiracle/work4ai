<!-- source: DeepWiki mcp.deepwiki.com · repo saprmarks/dictionary_learning · page 4 Development · fetched 2026-11-28 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pretrained_dictionary_downloader.sh](pretrained_dictionary_downloader.sh)
- [tests/test_end_to_end.py](tests/test_end_to_end.py)

</details>



## Purpose and Scope
This document provides guidance for developers who want to contribute to or extend the dictionary learning system. It covers development environment setup, project structure, extension points, the testing framework, and example workflows. It is intended for technical users familiar with Python, PyTorch, and neural network concepts.

For information about using the system as an end user, please see [Usage Guide](#3).

Sources: [.gitignore]()

## Development Environment Setup

To set up a development environment for the dictionary learning project:

1. Clone the repository:
```bash
git clone https://github.com/saprmarks/dictionary_learning.git
cd dictionary_learning
```

2. Install the package in development mode:
```bash
pip install -e .
```

3. Install additional development dependencies:
```bash
pip install pytest
pip install wandb  # For experiment tracking
```

4. (Optional) Download pre-trained dictionaries for testing:
```bash
./pretrained_dictionary_downloader.sh
```

Sources: [pretrained_dictionary_downloader.sh](), [.gitignore:161-166]()

## Project Structure

The codebase follows a modular structure organized around core components:

Project Architecture
```mermaid
graph TD
    DL["dictionary_learning/"] --> D["dictionary.py (AutoEncoder models)"]
    DL --> TR["trainers/ (Training algorithms)"]
    DL --> BF["buffer.py (ActivationBuffer)"]
    DL --> TN["training.py (trainSAE function)"]
    DL --> EV["evaluation.py (Metrics)"]
    DL --> UT["utils.py (Utilities)"]
    DL --> OPT["optimizer.py (ConstrainedAdam)"]
    
    TR --> ST["standard.py (StandardTrainer)"]
    TR --> TK["top_k.py (TopKTrainer)"]
    TR --> GD["gated.py (GatedSAETrainer)"]
    TR --> JR["jump_relu.py (JumpReluTrainer)"]
    TR --> AN["anneal.py (PAnnealTrainer)"]
    
    TS["tests/"] --> TE["test_end_to_end.py"]
```

Sources: [tests/test_end_to_end.py:7-22]()

## Extending the System

### Adding New AutoEncoder Architectures

To add a new autoencoder architecture:

1. Extend one of the base AutoEncoder classes in `dictionary.py`
2. Implement the required methods: `encode()`, `decode()`, and `forward()`
3. (Optional) Implement a `from_pretrained()` class method if custom loading logic is needed

AutoEncoder Class Hierarchy
```mermaid
classDiagram
    class "AutoEncoder" {
        +encode()
        +decode()
        +forward()
        +from_pretrained()
    }
    
    class "GatedAutoEncoder" {
        +encode()
        +decode()
        +forward()
    }
    
    class "AutoEncoderTopK" {
        +encode()
        +decode()
        +forward()
    }
    
    class "JumpReluAutoEncoder" {
        +encode()
        +decode()
        +forward()
        +from_pretrained()
    }
    
    class "CustomAutoEncoder" {
        +encode()
        +decode()
        +forward()
    }
    
    "AutoEncoder" <|-- "GatedAutoEncoder"
    "AutoEncoder" <|-- "AutoEncoderTopK"
    "AutoEncoder" <|-- "JumpReluAutoEncoder"
    "AutoEncoder" <|-- "CustomAutoEncoder"
```

Sources: [tests/test_end_to_end.py:16-21]()

### Creating Custom Trainers

To create a new training algorithm:

1. Extend the base `Trainer` class or an existing trainer in the `trainers/` directory
2. Implement the `train_step()` method, which defines one step of the training process
3. Configure your trainer via the `trainer_configs` parameter in the `trainSAE()` function

Trainer Class Hierarchy
```mermaid
classDiagram
    class "Trainer" {
        +train_step()
    }
    
    class "StandardTrainer" {
        +train_step()
    }
    
    class "GatedSAETrainer" {
        +train_step()
    }
    
    class "TopKTrainer" {
        +train_step()
    }
    
    class "JumpReluTrainer" {
        +train_step()
    }
    
    class "PAnnealTrainer" {
        +train_step()
    }
    
    class "CustomTrainer" {
        +train_step()
    }
    
    "Trainer" <|-- "StandardTrainer"
    "Trainer" <|-- "GatedSAETrainer"
    "Trainer" <|-- "TopKTrainer"
    "Trainer" <|-- "JumpReluTrainer"
    "StandardTrainer" <|-- "PAnnealTrainer"
    "Trainer" <|-- "CustomTrainer"
```

Example configuration from the end-to-end test:

```python
trainer_configs = [
    {
        "trainer": TopKTrainer,
        "dict_class": AutoEncoderTopK,
        "activation_dim": activation_dim,
        "dict_size": expansion_factor * activation_dim,
        "k": k,
        "auxk_alpha": auxk_alpha,
        "warmup_steps": 0,
        "decay_start": decay_start,
        "steps": steps,
        "seed": RANDOM_SEED,
        "wandb_name": f"TopKTrainer-{MODEL_NAME}-{submodule_name}",
        "device": DEVICE,
        "layer": LAYER,
        "lm_name": MODEL_NAME,
        "submodule_name": submodule_name,
    }
]
```

Sources: [tests/test_end_to_end.py:8-9](), [tests/test_end_to_end.py:124-143]()

### Working with the ActivationBuffer

The `ActivationBuffer` class manages neural network activations for training. If you need to modify how activations are collected or processed:

1. Modify the `ActivationBuffer` class in `buffer.py`
2. Ensure compatibility with existing trainers and evaluation functions

Example ActivationBuffer configuration from the test:

```python
activation_buffer = ActivationBuffer(
    generator,
    model,
    submodule,
    n_ctxs=num_inputs_in_buffer,
    ctx_len=context_length,
    refresh_batch_size=llm_batch_size,
    out_batch_size=sae_batch_size,
    io=io,
    d_submodule=activation_dim,
    device=DEVICE,
)
```

Sources: [tests/test_end_to_end.py:15](), [tests/test_end_to_end.py:109-120]()

## Testing Framework

### End-to-End Tests

The project uses end-to-end tests to verify system correctness. The primary test file is `tests/test_end_to_end.py` which contains two main test functions:

1. `test_sae_training()`: Tests the autoencoder training process
2. `test_evaluation()`: Tests the evaluation of trained models against expected metrics

End-to-End Testing Flow
```mermaid
flowchart TD
    subgraph "test_sae_training()"
        A["Initialize model & seeds"] --> B["Setup ActivationBuffer"]
        B --> C["Configure trainers"]
        C --> D["Run trainSAE()"]
        D --> E["Verify dictionaries saved"]
    end
    
    subgraph "test_evaluation()"
        F["Initialize model & seeds"] --> G["Load dictionaries"]
        G --> H["Setup ActivationBuffer"]
        H --> I["Run evaluate()"]
        I --> J["Compare with EXPECTED_RESULTS"]
        J --> K["Assert within tolerance"]
    end
```

The tests ensure that:
- The training process runs successfully
- Dictionaries are saved correctly
- Evaluation metrics match expected values within tolerances
- Changes to the codebase don't break existing functionality

Sources: [tests/test_end_to_end.py:65-191](), [tests/test_end_to_end.py:192-260]()

### Test Configuration and Expected Results

The tests use these configurations:
- A small language model (`EleutherAI/pythia-70m-deduped`)
- Neural network layer 3 for activation extraction
- Specific random seeds (42) for reproducibility
- Expected evaluation metrics defined in `EXPECTED_RESULTS`

The expected results for each AutoEncoder type:

```python
EXPECTED_RESULTS = {
    "AutoEncoderTopK": {
        "l2_loss": 4.362327718734742,
        "l1_loss": 50.94957427978515,
        "l0": 40.0,
        "frac_variance_explained": 0.9578053653240204,
        # ... other metrics
    },
    "AutoEncoder": {
        "l2_loss": 6.822444677352905,
        "l1_loss": 19.382131576538086,
        "l0": 37.45087890625,
        # ... other metrics
    },
}
```

Sources: [tests/test_end_to_end.py:24-52](), [tests/test_end_to_end.py:55-62]()

### Adding New Tests

To add tests for new components:

1. Add test functions to `tests/test_end_to_end.py` or create new test files
2. For new architectures or trainers, add expected results to the `EXPECTED_RESULTS` dictionary
3. Use consistent random seeds for reproducibility
4. Run tests with:

```bash
# Run all tests
pytest

# Run a specific test
pytest tests/test_end_to_end.py::test_sae_training
```

When adding a new autoencoder architecture, you'll need to update the expected results:

```python
EXPECTED_RESULTS["NewArchitecture"] = {
    "l2_loss": expected_value,
    "l1_loss": expected_value,
    "l0": expected_value,
    # ... other metrics
}
```

Sources: [tests/test_end_to_end.py:24-52](), [tests/test_end_to_end.py:254-260]()

## Example Development Workflows

### Adding a New AutoEncoder Architecture

Development Flow for New Architectures
```mermaid
sequenceDiagram
    participant "Developer" as Dev
    participant "AutoEncoder" as AE
    participant "Trainer" as T
    participant "Tests" as Test
    
    Dev->>AE: Create new AutoEncoder subclass
    Dev->>T: Create/modify compatible trainer
    Dev->>Test: Add expected results to EXPECTED_RESULTS
    Dev->>Test: Run end-to-end tests
    Test-->>Dev: Verify results match expectations
```

Sources: [tests/test_end_to_end.py:16-21](), [tests/test_end_to_end.py:24-52]()

### Modifying a Training Algorithm

Development Flow for New Trainers
```mermaid
sequenceDiagram
    participant "Developer" as Dev
    participant "Trainer" as T
    participant "Test" as Test
    
    Dev->>T: Modify trainer algorithm
    Dev->>Test: Update expected results if needed
    Dev->>Test: Run end-to-end tests
    Test-->>Dev: Verify results match expectations
```

Sources: [tests/test_end_to_end.py:8-9](), [tests/test_end_to_end.py:124-167]()

### Experiment Tracking

The system supports Weights & Biases (wandb) for experiment tracking:

1. Install wandb: `pip install wandb`
2. Log in: `wandb login`
3. Set the `wandb_name` parameter in your trainer configuration:
   ```python
   "wandb_name": f"CustomTrainer-{MODEL_NAME}-{submodule_name}"
   ```
4. Run your training and monitor experiments in the wandb dashboard

Sources: [tests/test_end_to_end.py:138](), [tests/test_end_to_end.py:162](), [.gitignore:162]()

### Development Tips

1. **Deterministic Testing**: For fully deterministic results, use PyTorch 2.5.1 and nnsight 0.3.7 as noted in the test file comments
2. **Resource Management**: The tests are designed to run on a GPU with at least 24GB memory - adjust batch sizes for different hardware
3. **Contribution Workflow**:
   - Fork repository and create a feature branch
   - Make changes and ensure tests pass
   - Add tests for new functionality
   - Submit a pull request

Sources: [tests/test_end_to_end.py:65-69]()

---


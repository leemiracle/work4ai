<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/nanoGPT · page 5 Configuration System · fetched 2026-11-26 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/train_shakespeare_char.py](config/train_shakespeare_char.py)
- [configurator.py](configurator.py)

</details>



## Purpose and Scope

This document explains nanoGPT's configuration system, which controls all aspects of model training through a combination of Python configuration files and command-line overrides. The system is intentionally minimal, using simple Python scripts as configuration files and direct manipulation of the global namespace for parameter injection.

For detailed information about specific configuration files and their parameters, see [Configuration File Structure](#5.1). For the technical details of the command-line override mechanism, see [Command-Line Override System](#5.2). For practical examples of training and finetuning configurations, see [Training Configuration Examples](#5.3) and [Finetuning and Evaluation Configurations](#5.4).

**Sources:** configurator.py, config/train_shakespeare_char.py, README.md

## Design Philosophy

nanoGPT's configuration system follows a "poor man's configurator" approach that prioritizes simplicity over sophistication. Rather than using complex configuration libraries or nested data structures, the system treats configuration files as executable Python scripts that set variables directly in the global namespace.

The design philosophy, as stated in [configurator.py:1-15](), is intentionally controversial but pragmatic:

- Configuration files are plain Python scripts (`.py` files)
- Variables are set directly without prefixes or special syntax
- Command-line arguments override config file values
- Type checking ensures overrides match existing types
- The entire system is implemented in ~50 lines of code

This approach eliminates configuration complexity at the cost of using `exec()` and `globals()` manipulation, which are generally discouraged in Python but enable a remarkably simple user experience.

**Sources:** configurator.py:1-15

## System Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        ConfigFiles["Config Files<br/>config/*.py"]
        CLI["Command-Line Arguments<br/>--key=value"]
    end
    
    subgraph "Configurator System"
        Configurator["configurator.py<br/>exec() + globals()"]
        ArgParser["Argument Parser<br/>sys.argv processing"]
        TypeCheck["Type Checker<br/>literal_eval + type matching"]
    end
    
    subgraph "Training Script"
        Defaults["Default Values<br/>train.py globals"]
        TrainLoop["Training Loop<br/>uses config variables"]
    end
    
    ConfigFiles --> Configurator
    CLI --> ArgParser
    ArgParser --> TypeCheck
    TypeCheck --> Configurator
    
    Defaults --> Configurator
    Configurator -->|"injects into globals()"| TrainLoop
    
    note1["Execution Order:<br/>1. train.py sets defaults<br/>2. Config file overrides<br/>3. CLI args override"]
```

**Diagram: Configuration System Data Flow**

The configuration system processes parameters in three stages:

1. **Default Stage**: `train.py` defines default values for all configuration parameters as global variables
2. **Config File Stage**: If a config file is specified, `configurator.py` executes it using `exec()`, which sets variables in the global namespace
3. **CLI Override Stage**: Command-line arguments further override any previously set values

This layered approach allows defaults to be sensible for quick experimentation, config files to define complete training scenarios, and CLI arguments to provide quick parameter tweaks without editing files.

**Sources:** configurator.py:1-48, train.py (referenced in architecture diagrams)

## Configuration Execution Model

### Invocation Pattern

Configuration is invoked from `train.py` through a simple `exec()` call that runs `configurator.py`:

```python
# From train.py (typical usage pattern)
exec(open('configurator.py').read())
```

This reads and executes `configurator.py` in the current global scope, allowing it to modify variables directly.

### Argument Processing Flow

```mermaid
graph TD
    Start["sys.argv[1:]"] --> Check{"arg contains '='?"}
    
    Check -->|No| ConfigFile["Treat as config file path"]
    Check -->|Yes| CLIArg["Treat as --key=value"]
    
    ConfigFile --> ValidatePath{"File exists?"}
    ValidatePath -->|Yes| ExecConfig["exec(open(config_file).read())"]
    ValidatePath -->|No| Error1["AssertionError"]
    
    CLIArg --> StripDashes["key = arg[2:]<br/>Strip -- prefix"]
    StripDashes --> CheckExists{"key in globals()?"}
    
    CheckExists -->|No| Error2["ValueError: Unknown config key"]
    CheckExists -->|Yes| ParseValue["literal_eval(val)"]
    
    ParseValue --> CheckType{"type matches globals[key]?"}
    CheckType -->|No| Error3["AssertionError: Type mismatch"]
    CheckType -->|Yes| Update["globals()[key] = attempt"]
    
    ExecConfig --> NextArg
    Update --> NextArg
    NextArg["Process next argument"]
```

**Diagram: Argument Processing Logic**

The configurator processes arguments sequentially from [configurator.py:20-47]():

1. **Config File Arguments** (no `=` character): Arguments without `=` are treated as paths to Python configuration files. The file is opened, printed for visibility, and executed in the global scope using `exec()`.

2. **CLI Override Arguments** (contains `=`): Arguments with `=` are parsed as `--key=value` pairs. The key must already exist in `globals()` (i.e., defined in train.py or a config file). The value is evaluated using `literal_eval()` to convert strings like `"32"` to integers, `"True"` to booleans, etc. If evaluation fails, the string is used as-is. A type check ensures the new value matches the existing type.

**Sources:** configurator.py:20-47

### Type Safety Mechanism

The system implements basic type safety through [configurator.py:34-45]():

```python
# Type checking logic (from configurator.py)
if key in globals():
    try:
        attempt = literal_eval(val)  # Parse string to Python object
    except (SyntaxError, ValueError):
        attempt = val  # Fall back to string
    assert type(attempt) == type(globals()[key])  # Enforce type match
    globals()[key] = attempt
```

This ensures that:
- Boolean flags remain booleans (`--wandb_log=True`)
- Numeric parameters remain numbers (`--batch_size=32`)
- String parameters remain strings (`--dataset='custom'`)
- Type mismatches are caught immediately with clear error messages

**Sources:** configurator.py:34-45

## Configuration Parameter Categories

Configuration parameters in nanoGPT fall into several logical categories. While not enforced programmatically, understanding these categories helps organize training configurations:

| Category | Parameters | Purpose |
|----------|-----------|---------|
| **I/O** | `out_dir`, `eval_interval`, `log_interval`, `eval_iters`, `eval_only`, `always_save_checkpoint`, `init_from` | Control checkpointing, evaluation frequency, and model initialization |
| **Logging** | `wandb_log`, `wandb_project`, `wandb_run_name` | Weights & Biases integration for experiment tracking |
| **Data** | `dataset`, `gradient_accumulation_steps`, `batch_size`, `block_size` | Specify dataset and batch configuration |
| **Model** | `n_layer`, `n_head`, `n_embd`, `n_kv_head`, `dropout`, `bias` | Define model architecture (GPTConfig parameters) |
| **Optimization** | `learning_rate`, `max_iters`, `weight_decay`, `beta1`, `beta2`, `grad_clip` | Optimizer and training loop settings |
| **Learning Rate Schedule** | `decay_lr`, `warmup_iters`, `lr_decay_iters`, `min_lr` | Control learning rate warmup and decay |
| **System** | `device`, `dtype`, `compile` | Hardware and compilation settings |
| **DDP** | `backend` | Distributed training configuration |

This categorization is reflected in how configuration files are typically organized, with related parameters grouped together.

**Sources:** config/train_shakespeare_char.py:1-38, train.py (parameter definitions, referenced in architecture diagrams)

## Usage Patterns

### Pattern 1: Config File Only

```bash
python train.py config/train_shakespeare_char.py
```

This loads all parameters from the specified config file, overriding train.py defaults. The config file is executed and its output is printed for transparency.

### Pattern 2: Config File with CLI Overrides

```bash
python train.py config/train_shakespeare_char.py --batch_size=32 --max_iters=10000
```

This first applies the config file, then overrides specific parameters from the command line. This pattern is ideal for hyperparameter sweeps where you want to vary a few parameters while keeping the rest from a baseline configuration.

### Pattern 3: CLI Overrides Only

```bash
python train.py --device=cpu --compile=False --eval_iters=1
```

This runs with all train.py defaults except for the specified overrides. Useful for quick debugging or testing on different hardware.

### Pattern 4: Multiple Configs (Not Supported)

**Note:** The system processes arguments sequentially but does not support multiple config files in a single invocation. If multiple config files are specified, they will be executed in order, with later files potentially overriding earlier ones. This is not a recommended pattern.

**Sources:** configurator.py:1-48, README.md

## Integration with Training Script

### Execution in train.py

The training script integrates the configurator near the beginning of execution:

```python
# Typical pattern in train.py
# 1. Define all default configuration parameters as global variables
out_dir = 'out'
eval_interval = 2000
eval_iters = 200
# ... (many more parameters)

# 2. Execute configurator to apply overrides
exec(open('configurator.py').read())

# 3. Use configured values throughout training
os.makedirs(out_dir, exist_ok=True)
# ... rest of training code uses these globals
```

This pattern means that after `configurator.py` executes, all global variables in `train.py` reflect the final configured values, whether from defaults, config files, or CLI overrides.

### Variable Scope and Access

Because configuration parameters are global variables, they are accessible throughout `train.py` without any special syntax:

```python
# Parameters are used directly by name
if iter_num % eval_interval == 0:
    losses = estimate_loss()

if iter_num % log_interval == 0:
    print(f"iter {iter_num}: loss {lossf:.4f}")

if always_save_checkpoint or losses['val'] < best_val_loss:
    checkpoint = {...}
    torch.save(checkpoint, os.path.join(out_dir, 'ckpt.pt'))
```

This eliminates the need for a configuration object or dictionary, though it comes at the cost of using global variables.

**Sources:** train.py (referenced in architecture diagrams), configurator.py:1-15

## Configuration File Format

Configuration files are plain Python scripts. A typical structure follows this pattern from [config/train_shakespeare_char.py:1-38]():

```python
# Descriptive comment about the configuration
# Good for explaining the purpose and expected use case

# I/O Configuration
out_dir = 'out-shakespeare-char'
eval_interval = 250
eval_iters = 200
log_interval = 10
always_save_checkpoint = False

# Logging Configuration  
wandb_log = False
wandb_project = 'shakespeare-char'
wandb_run_name = 'mini-gpt'

# Data Configuration
dataset = 'shakespeare_char'
gradient_accumulation_steps = 1
batch_size = 64
block_size = 256

# Model Architecture
n_layer = 6
n_head = 6
n_embd = 384
dropout = 0.2

# Optimization
learning_rate = 1e-3
max_iters = 5000
lr_decay_iters = 5000
min_lr = 1e-4
beta2 = 0.99
warmup_iters = 100
```

**Key characteristics:**
- Simple variable assignments (no classes, functions, or complex structures)
- Comments explain reasoning and tradeoffs
- Grouped by logical categories
- Can include conditional logic if needed (though rarely used)
- Can contain comments for platform-specific settings (e.g., MacBook CPU-only mode)

**Sources:** config/train_shakespeare_char.py:1-38

## Example Configuration: Shakespeare Character-Level

The [config/train_shakespeare_char.py]() file demonstrates a minimal configuration for rapid experimentation:

```mermaid
graph LR
    subgraph "Model Architecture"
        Layer["n_layer = 6"]
        Head["n_head = 6"]
        Embd["n_embd = 384"]
        Drop["dropout = 0.2"]
    end
    
    subgraph "Training Setup"
        BS["batch_size = 64"]
        BLK["block_size = 256"]
        LR["learning_rate = 1e-3"]
        Iters["max_iters = 5000"]
    end
    
    subgraph "Hardware Suitability"
        CPU["Suitable for:<br/>- MacBook CPU<br/>- Single GPU<br/>- Quick experiments"]
    end
    
    Layer --> Model["Baby GPT<br/>~10M parameters"]
    Head --> Model
    Embd --> Model
    Drop --> Model
    
    BS --> Fast["Fast Training<br/>minutes on laptop"]
    BLK --> Fast
    LR --> Fast
    Iters --> Fast
    
    Model --> CPU
    Fast --> CPU
```

**Diagram: train_shakespeare_char.py Configuration Mapping**

This configuration exemplifies the "baby GPT" model mentioned in [config/train_shakespeare_char.py:21]() - a small 6-layer, 6-head, 384-embedding dimension model designed for rapid iteration. Key design choices:

- **Small context window** (`block_size = 256`): Character-level data doesn't require large context
- **High learning rate** (`learning_rate = 1e-3`): Small networks can tolerate more aggressive learning rates
- **Frequent evaluation** (`eval_interval = 250`): Small dataset overfits quickly, so monitor closely
- **Conditional checkpointing** (`always_save_checkpoint = False`): Only save when validation improves
- **Adjusted beta2** (`beta2 = 0.99`): Higher value compensates for small number of tokens per iteration

**Sources:** config/train_shakespeare_char.py:1-38

## Error Handling and Diagnostics

The configuration system provides several safety mechanisms:

### Unknown Parameter Detection

```python
# From configurator.py:46-47
else:
    raise ValueError(f"Unknown config key: {key}")
```

If a CLI argument specifies a parameter that doesn't exist in `globals()`, a clear error is raised. This prevents typos and ensures all parameters are defined in train.py or a config file before being overridden.

### Type Mismatch Detection

```python
# From configurator.py:42
assert type(attempt) == type(globals()[key])
```

If the parsed value type doesn't match the existing parameter type, an assertion error is raised. This prevents accidentally converting a boolean to a string (`--wandb_log='True'` instead of `--wandb_log=True`) or other type mismatches.

### Config File Validation

```python
# From configurator.py:23
assert not arg.startswith('--')
```

Arguments without `=` are treated as file paths and must not start with `--`, ensuring clear distinction between config files and CLI arguments.

### Transparency Through Printing

When a config file is loaded, its entire contents are printed [configurator.py:25-27]():

```python
print(f"Overriding config with {config_file}:")
with open(config_file) as f:
    print(f.read())
```

This ensures users can see exactly what configuration is being applied, useful for debugging and reproducibility.

**Sources:** configurator.py:23-47

## Limitations and Considerations

### Global Namespace Pollution

The configuration system modifies the global namespace of `train.py`, which can make it difficult to:
- Track where variables are defined
- Use IDE features like "go to definition"
- Avoid naming conflicts
- Write unit tests that isolate configuration

This is an intentional tradeoff for simplicity, as acknowledged in [configurator.py:12-14]().

### No Hierarchical Configuration

Unlike systems like Hydra or OmegaConf, nanoGPT's configurator doesn't support:
- Nested configuration structures
- Configuration composition
- Overriding nested values
- Configuration validation schemas

All parameters are flat global variables.

### Sequential Processing Only

Configuration files and CLI arguments are processed in the order they appear on the command line. There is no dependency resolution or intelligent merging. Later arguments simply overwrite earlier ones.

### String Parsing Limitations

The `literal_eval()` approach [configurator.py:37-40]() can only parse Python literals (numbers, strings, lists, dicts, bools). It cannot:
- Evaluate expressions (`--learning_rate=1e-3` works, but `--learning_rate=1/1000` doesn't)
- Call functions
- Reference other variables

Complex configuration logic must be handled in config files themselves.

**Sources:** configurator.py:1-48

## Best Practices

Based on the system design and example configurations:

1. **Use config files for complete scenarios**: Define all parameters for a training run (Shakespeare char-level, GPT-2 reproduction, finetuning) in dedicated config files

2. **Use CLI overrides for experimentation**: Tweak batch sizes, learning rates, or iteration counts without editing files

3. **Group related parameters**: Organize config files with comments separating I/O, model, optimization, etc.

4. **Document parameter choices**: Include comments explaining why specific values were chosen (e.g., "higher learning rate because baby network")

5. **Provide conditional settings**: Include commented-out lines for alternative configurations (e.g., CPU-only mode)

6. **Match parameter types**: When using CLI overrides, ensure string formatting matches expected types (`True` not `"True"`, `32` not `"32"`)

7. **Check printed output**: Always verify the configuration by reviewing what's printed when config files are loaded

**Sources:** config/train_shakespeare_char.py:1-38, configurator.py:1-48

---


<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/big_transfer · page 7 Utilities and Common Components · fetched 2026-11-24 -->

# Utilities and Common Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bit_common.py](bit_common.py)
- [bit_hyperrule.py](bit_hyperrule.py)
- [bit_pytorch/lbtoolbox.py](bit_pytorch/lbtoolbox.py)

</details>



This document covers the shared utilities and common components used across all framework implementations in the Big Transfer repository. These components provide consistent argument parsing, logging, hyperparameter management, and specialized utilities for training and data handling.

For framework-specific implementations, see [Framework Implementations](#3). For training workflows and command-line interfaces, see [Command Line Interface and Training](#5).

## Common Infrastructure

The BiT repository implements a shared infrastructure layer that provides consistent functionality across all three framework implementations (TensorFlow 2, PyTorch, and JAX/Flax).

### Argument Parsing and Configuration

The `bit_common.py` module provides the primary argument parsing interface through the `argparser` function. This creates a standardized command-line interface that accepts model selection, dataset configuration, training parameters, and logging options.

```mermaid
graph TD
    CLI["Command Line Interface"] --> argparser["argparser()"]
    argparser --> parser["ArgumentParser"]
    
    parser --> model_args["Model Arguments"]
    parser --> dataset_args["Dataset Arguments"] 
    parser --> training_args["Training Arguments"]
    parser --> logging_args["Logging Arguments"]
    
    model_args --> known_models["known_models list"]
    dataset_args --> bit_hyperrule["bit_hyperrule module"]
    training_args --> batch["--batch, --base_lr"]
    logging_args --> logdir["--logdir, --name"]
    
    argparser --> setup_logger["setup_logger()"]
    setup_logger --> file_handler["File Handler"]
    setup_logger --> stderr_handler["Stderr Handler"]
```

*Argument parsing and logging infrastructure*

The argument parser accepts the following key parameters:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `--name` | Run identifier for monitoring and checkpointing | Required |
| `--model` | BiT model variant selection | Required |
| `--dataset` | Target dataset selection | Required |
| `--logdir` | Training log output directory | Required |
| `--batch` | Training batch size | 512 |
| `--base_lr` | Base learning rate for fine-tuning | 0.003 |
| `--examples_per_class` | Few-shot learning examples per class | None |

Sources: [bit_common.py:26-55]()

### Logging System

The logging system provides dual output streams with different verbosity levels. The `setup_logger` function configures structured logging that outputs INFO-level messages to stderr and DEBUG-level messages to both stderr and a log file.

```mermaid
graph LR
    setup_logger["setup_logger(args)"] --> config["Logging Configuration"]
    
    config --> formatters["Formatters"]
    config --> handlers["Handlers"]
    config --> loggers["Loggers"]
    
    formatters --> standard_format["Standard Format<br/>%(asctime)s [%(levelname)s] %(name)s: %(message)s"]
    
    handlers --> stderr_handler["Stderr Handler<br/>Level: INFO"]
    handlers --> file_handler["File Handler<br/>Level: DEBUG<br/>train.log"]
    
    loggers --> root_logger["Root Logger<br/>Level: DEBUG"]
    
    file_handler --> log_file["logdir/name/train.log"]
```

*Logging system architecture*

The logging configuration creates structured output with timestamps, log levels, and hierarchical logger names. The file handler persists all debug information while the stderr handler provides real-time feedback during training.

Sources: [bit_common.py:58-98]()

## Hyperparameter Rules and Dataset Configuration

The `bit_hyperrule.py` module implements automatic hyperparameter selection based on dataset characteristics. This system eliminates manual hyperparameter tuning by providing empirically-validated rules based on dataset size and image resolution.

### Dataset Resolution Management

The resolution system determines appropriate image preprocessing parameters based on the native resolution of target datasets.

```mermaid
graph TD
    dataset["Dataset Name"] --> known_dataset_sizes["known_dataset_sizes dict"]
    known_dataset_sizes --> original_res["Original Resolution (H, W)"]
    
    original_res --> get_resolution["get_resolution()"]
    get_resolution --> area_check["Area < 96×96?"]
    
    area_check -->|Yes| small_res["(160, 128)<br/>precrop, crop"]
    area_check -->|No| large_res["(512, 480)<br/>precrop, crop"]
    
    small_res --> preprocessing["Image Preprocessing"]
    large_res --> preprocessing
```

*Resolution determination logic*

The system supports the following datasets with their native resolutions:

| Dataset | Native Resolution | Preprocessing Resolution |
|---------|------------------|-------------------------|
| `cifar10` | (32, 32) | (160, 128) |
| `cifar100` | (32, 32) | (160, 128) |
| `oxford_iiit_pet` | (224, 224) | (512, 480) |
| `oxford_flowers102` | (224, 224) | (512, 480) |
| `imagenet2012` | (224, 224) | (512, 480) |

Sources: [bit_hyperrule.py:15-34]()

### Learning Rate Scheduling

The hyperparameter system implements dataset-size-based learning rate scheduling with automatic warmup and decay phases.

```mermaid
graph TD
    dataset_size["Dataset Size"] --> schedule_type["Schedule Type"]
    
    schedule_type -->|"< 20,000"| small_schedule["Small Dataset<br/>[100, 200, 300, 400, 500]"]
    schedule_type -->|"< 500,000"| medium_schedule["Medium Dataset<br/>[500, 3000, 6000, 9000, 10000]"]
    schedule_type -->|">= 500,000"| large_schedule["Large Dataset<br/>[500, 6000, 12000, 18000, 20000]"]
    
    small_schedule --> get_lr["get_lr(step, dataset_size, base_lr)"]
    medium_schedule --> get_lr
    large_schedule --> get_lr
    
    get_lr --> warmup_check["step < supports[0]?"]
    get_lr --> end_check["step >= supports[-1]?"]
    get_lr --> decay_check["Between supports?"]
    
    warmup_check -->|Yes| linear_warmup["Linear Warmup<br/>base_lr * step / supports[0]"]
    end_check -->|Yes| training_end["Return None<br/>(End Training)"]
    decay_check -->|Yes| staircase_decay["Staircase Decay<br/>base_lr / 10"]
```

*Learning rate scheduling system*

The scheduling system also determines mixup augmentation parameters: 0.0 for datasets smaller than 20,000 samples and 0.1 for larger datasets.

Sources: [bit_hyperrule.py:36-64]()

## PyTorch Utilities

The PyTorch implementation includes specialized utilities in `lbtoolbox.py` for profiling, interrupt handling, and memory-mapped data operations.

### Profiling and Timing Infrastructure

The profiling system provides nested timing capabilities with the `Chrono` class and context managers for performance analysis.

```mermaid
graph TD
    Chrono["Chrono()"] --> measure["measure(what)"]
    measure --> Timer["Timer(donecb)"]
    
    Timer --> enter["__enter__()<br/>t0 = time.time()"]
    Timer --> exit["__exit__()<br/>t = time.time() - t0"]
    
    exit --> done_callback["_done(what, t)"]
    done_callback --> timings["timings[what].append(t)"]
    
    timings --> avgtime["avgtime(what, dropfirst)"]
    timings --> times["times(what)"]
    timings --> str_output["__str__() formatting"]
    
    str_output --> sorted_report["Sorted Performance Report"]
```

*Profiling system architecture*

The `Chrono` class accumulates multiple timing measurements for the same operation and provides statistical analysis with average times and formatted reporting.

Sources: [bit_pytorch/lbtoolbox.py:85-113]()

### Interrupt Handling

The `Uninterrupt` context manager provides graceful handling of system interrupts (SIGINT, SIGTERM) during training operations.

```mermaid
graph LR
    training_loop["Training Loop"] --> Uninterrupt["with Uninterrupt() as u:"]
    
    Uninterrupt --> setup["Signal Handler Setup"]
    setup --> original_handlers["Store Original Handlers"]
    setup --> custom_handler["Install Custom Handler"]
    
    custom_handler --> signal_received["Signal Received"]
    signal_received --> set_flag["u.interrupted = True"]
    signal_received --> restore_handlers["Restore Original Handlers"]
    
    set_flag --> loop_check["while not u.interrupted:"]
    loop_check --> graceful_exit["Graceful Training Exit"]
```

*Interrupt handling system*

This system allows training loops to complete current iterations and save checkpoints before terminating, preventing data loss during manual interruptions.

Sources: [bit_pytorch/lbtoolbox.py:26-69]()

### Memory-Mapped Data Handling

The module provides utilities for creating and loading memory-mapped numpy arrays with metadata persistence.

```mermaid
graph TD
    create_dat["create_dat(basename, dtype, shape, fillvalue, **meta)"] --> memmap["np.memmap(basename, mode='w+')"]
    create_dat --> metadata["JSON Metadata"]
    
    memmap --> ndarray["np.ndarray wrapper"]
    metadata --> json_file["basename.json"]
    
    json_file --> meta_content["dtype, shape, custom metadata"]
    
    load_dat["load_dat(basename, mode='r')"] --> read_json["json.load(basename.json)"]
    read_json --> read_memmap["np.memmap(basename, mode=mode)"]
    read_memmap --> loaded_array["Memory-mapped Array"]
```

*Memory-mapped data system*

The system supports large dataset handling with minimal memory footprint by creating persistent, memory-mapped arrays with associated metadata files for type and shape information.

Sources: [bit_pytorch/lbtoolbox.py:115-150]()

## Integration Patterns

The common components integrate across framework implementations through standardized interfaces and shared configuration systems.

```mermaid
graph TB subgraph "Framework Implementations"
        TF2["TensorFlow 2<br/>bit_tf2/train.py"]
        PyTorch["PyTorch<br/>bit_pytorch/train.py"] 
        JAX["JAX/Flax<br/>bit_jax/train.py"]
    end
    
    subgraph "Common Infrastructure"
        bit_common["bit_common.py<br/>argparser(), setup_logger()"]
        bit_hyperrule["bit_hyperrule.py<br/>get_lr(), get_schedule(), get_mixup()"]
    end
    
    subgraph "Framework-Specific Utilities"
        lbtoolbox["bit_pytorch/lbtoolbox.py<br/>Chrono, Uninterrupt, create_dat()"]
    end
    
    TF2 --> bit_common
    TF2 --> bit_hyperrule
    
    PyTorch --> bit_common
    PyTorch --> bit_hyperrule
    PyTorch --> lbtoolbox
    
    JAX --> bit_common
    JAX --> bit_hyperrule
    
    bit_common --> "Consistent CLI"
    bit_common --> "Structured Logging"
    bit_hyperrule --> "Automatic Hyperparameters"
    lbtoolbox --> "PyTorch Profiling"
```

*Cross-framework utility integration*

This integration pattern ensures consistent behavior across framework implementations while allowing framework-specific optimizations and utilities where needed.

Sources: [bit_common.py:23](), [bit_pytorch/lbtoolbox.py:1-150]()

---


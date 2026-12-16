<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/disentanglement_lib · page 12 Configuration · fetched 2026-11-24 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [disentanglement_lib/config/sample/irs/irs.gin](disentanglement_lib/config/sample/irs/irs.gin)
- [disentanglement_lib/config/tests/evaluation/evaluate_test_configs/irs.gin](disentanglement_lib/config/tests/evaluation/evaluate_test_configs/irs.gin)
- [disentanglement_lib/config/tests/evaluation/evaluate_test_configs/reduced_downstream_task.gin](disentanglement_lib/config/tests/evaluation/evaluate_test_configs/reduced_downstream_task.gin)
- [disentanglement_lib/config/tests/methods/udr/udr.gin](disentanglement_lib/config/tests/methods/udr/udr.gin)

</details>



The Configuration system in disentanglement_lib provides a flexible framework for managing hyperparameters, component selection, and experimental setups. This page explains how configuration works, how to create and modify configurations, and how they interface with the rest of the library.

## Introduction to Gin Configuration

disentanglement_lib uses [Gin](https://github.com/google/gin-config), a lightweight configuration framework for Python, to manage all configuration settings. Gin provides dependency injection that allows flexible configuration of Python code without modifying the underlying codebase.

Key benefits of the Gin configuration system in disentanglement_lib:

- **Reproducibility**: Configurations capture every experimental detail for perfect replication
- **Modularity**: Components can be swapped by changing configuration settings
- **Extensibility**: New experiments can be defined with minimal code changes
- **Transparency**: All settings are explicitly defined in configuration files

Sources: [README.md:92-94](), [README.md:18]()

## Configuration System Architecture

The diagram below illustrates how the configuration system integrates with the overall architecture of disentanglement_lib:

```mermaid
flowchart TD
    subgraph "Configuration System"
        ginConfig["Gin Configuration Files (.gin)"]
        ginBindings["Command-line Gin Bindings"]
        sweep["Configuration Sweeps"]
    end

    subgraph "Command Line Tools"
        train["dlib_train"]
        evaluate["dlib_evaluate"]
        reproduce["dlib_reproduce"]
        other["Other CLI Tools"]
    end

    subgraph "disentanglement_lib Components"
        models["Models (VAEs)"]
        datasets["Datasets"]
        metrics["Evaluation Metrics"]
        visualizations["Visualizations"]
    end

    ginConfig --> train
    ginConfig --> evaluate
    ginConfig --> reproduce
    ginConfig --> other
    
    ginBindings --> train
    ginBindings --> evaluate
    ginBindings --> reproduce
    
    sweep --> reproduce
    
    train --> models
    train --> datasets
    
    evaluate --> metrics
    evaluate --> datasets
    
    reproduce --> train
    reproduce --> evaluate
```

Sources: [README.md:20-30](), [README.md:92-107]()

## Configuration File Structure

A typical Gin configuration file in disentanglement_lib follows this structure:

```mermaid
graph TD
    A["Gin Configuration File (.gin)"] --> B["Component Selection"]
    A --> C["Hyperparameter Settings"]
    A --> D["Dataset Configuration"]
    A --> E["Random Seeds"]
    
    B --> B1["evaluation.evaluation_fn = @metric_name"]
    C --> C1["metric_name.batch_size = 16"]
    C --> C2["metric_name.num_train = 10000"]
    D --> D1["dataset.name = 'dsprites'"]
    E --> E1["evaluation.random_seed = 0"]
```

The configuration files are organized in the repository by component type and purpose:

- `disentanglement_lib/config/unsupervised_study_v1/`: Main study configs
- `disentanglement_lib/config/sample/`: Example configs
- `disentanglement_lib/config/tests/`: Test configs

Sources: [disentanglement_lib/config/sample/irs/irs.gin:1-23](), [disentanglement_lib/config/tests/methods/udr/udr.gin:1-24]()

## Configuration Example Breakdown

Let's examine a sample configuration file:

```
evaluation.evaluation_fn = @irs
dataset.name="auto"
evaluation.random_seed = 0
irs.num_train=10000
irs.batch_size=16
discretizer.num_bins=20
discretizer.discretizer_fn=@histogram_discretizer
```

This defines:
- The evaluation function to use (`irs`)
- The dataset to use (automatically detected based on context)
- A random seed for reproducibility
- IRS-specific parameters (training samples, batch size)
- Discretizer settings for the IRS metric

Each line follows the pattern `module.parameter = value` or `module.parameter = @reference` where `@reference` points to another configurable object.

Sources: [disentanglement_lib/config/sample/irs/irs.gin:16-22]()

## Using Configurations with Command-Line Tools

The following table shows how configurations are used with disentanglement_lib's command-line tools:

| Command | Description | Configuration Usage |
|---------|-------------|---------------------|
| `dlib_train` | Trains a model | `--gin_config=examples/model.gin --model_dir=<output_dir>` |
| `dlib_evaluate` | Evaluates a model | `--gin_config=metrics.gin --model_dir=<model_dir> --output_dir=<output_dir>` |
| `dlib_reproduce` | Runs full pipeline | `--model_num=<id>` or `--model_dir=<dir> --output_directory=<dir>` |
| `dlib_visualize_model` | Creates visualizations | Uses model's configuration |
| `dlib_postprocess` | Extracts representations | `--gin_config=postprocess.gin --model_dir=<dir> --output_dir=<dir>` |

When using these commands, you can also override specific configuration parameters with the `--gin_param` flag:

```
dlib_train --gin_config=model.gin --model_dir=output --gin_param="model.beta=5.0"
```

Sources: [README.md:97-107]()

## Configuration Flow

The diagram below shows the flow of configuration through the system when running an experiment:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command-Line Tool"
    participant Gin as "Gin Framework"
    participant Components as "disentanglement_lib Components"
    participant Storage as "Results Storage"
    
    User->>CLI: Run with --gin_config
    CLI->>Gin: Parse config file
    CLI->>Gin: Apply command-line overrides
    Gin->>Components: Configure components
    Components->>Components: Execute with config
    Components->>Storage: Save results
    Storage->>Storage: Save operative config
    CLI->>User: Return status
```

Note that the operative configuration (the exact configuration used for the experiment) is saved alongside the results for reproducibility.

Sources: [README.md:138-147]()

## Creating Your Own Configurations

To create a new configuration for your experiment:

1. Start with an existing configuration file as a template
2. Modify parameters to suit your experiment
3. Save as a new `.gin` file
4. Use with the appropriate command-line tool

Example workflow for creating a custom model configuration:

```
# Start with a copy of an existing configuration
cp disentanglement_lib/config/sample/model/beta_vae.gin my_model.gin

# Edit the parameters
# Use with dlib_train
dlib_train --gin_config=my_model.gin --model_dir=output
```

Best practices:
- Keep configurations modular and focused
- Document configuration choices with comments
- Test configurations with small datasets first
- Save configurations with meaningful names

Sources: [README.md:92-107](), [README.md:109-111]()

## Configuration Sweeps

disentanglement_lib supports systematic hyperparameter exploration through configuration sweeps. The main paper's experiments were conducted using a large-scale configuration sweep defined in `disentanglement_lib/config/unsupervised_study_v1/sweep.py`.

Each model in the sweep has a unique ID (0 to 12,599) and can be reproduced with:

```
dlib_reproduce --model_num=<id>
```

The sweep system:
1. Generates combinations of hyperparameters
2. Assigns each combination a unique ID
3. Enables reproducible experiments with that ID
4. Facilitates systematic exploration of the parameter space

Sources: [README.md:70-81](), [README.md:189-192]()

## Configuration Propagation and Storage

An important aspect of the configuration system is how it preserves and propagates configuration details:

```mermaid
graph TD
    A["Training Step"] --> B["Results/gin/train.gin"]
    A --> C["Results/json/train.json"]
    A --> D["Results/aggregate/train.json"]
    
    E["Postprocessing Step"] --> F["Results/gin/postprocess.gin"]
    E --> G["Results/json/postprocess.json"]
    E --> H["Results/aggregate/postprocess.json"]
    
    I["Evaluation Step"] --> J["Results/gin/evaluation.gin"]
    I --> K["Results/json/evaluation.json"]
    I --> L["Results/aggregate/evaluation.json"]

    B -.-> F
    C -.-> G
    D -.-> H
    
    F -.-> J
    G -.-> K
    H -.-> L
```

At each stage, the configuration is:
1. Saved in its original gin format
2. Converted to JSON for easier parsing
3. Aggregated with previous steps' configurations
4. Passed on to the next step

This ensures complete reproducibility and traceability of all experiments.

Sources: [README.md:138-147]()

## Conclusion

The Gin-based configuration system is central to disentanglement_lib's design, providing the flexibility and reproducibility needed for disentanglement research. By separating configuration from code, it enables researchers to focus on experimental design without modifying the underlying library.

For more information on specific components that can be configured:
- For model configuration details, see [Models](#6)
- For dataset configuration options, see [Datasets](#5)
- For evaluation metric configuration, see [Evaluation](#8)
- For command-line tool usage, see [Command-Line Interface](#11)

Sources: [README.md:92-94](), [README.md:138-147]()
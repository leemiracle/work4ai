<!-- source: DeepWiki mcp.deepwiki.com · repo descriptinc/descript-audio-codec · page 5 Development · fetched 2026-12-09 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This page provides information for developers who want to contribute to the Descript Audio Codec (DAC) project or train their own models. It covers development environment setup, training processes, and testing procedures. For usage information about the DAC system, see [Usage Guide](#3).

## Development Environment Setup

To begin development on the DAC project, you'll need to set up your environment with the appropriate dependencies. The project provides multiple ways to set up a development environment.

### Installing Development Dependencies

The DAC project uses separate dependency sets for regular usage and development. To install the development dependencies:

```bash
pip install -e ".[dev]"
```

This command installs the package in development mode (`-e`) with the additional development dependencies specified in the `[dev]` extra.

### Docker Development Environment

For a more isolated and reproducible development environment, you can use the provided Docker setup:

```bash
# Build the docker image
docker compose build

# Launch a container with Jupyter and TensorBoard ports exposed
docker compose run -p 8888:8888 -p 6006:6006 dev
```

The Docker environment includes:
- Jupyter notebook server (default password: `password`)
- TensorBoard for visualization
- All required dependencies pre-installed
- The repository mounted at `/u/home/src`

Sources: [README.md:143-163]()

## Training Process

The DAC system can be trained from scratch using the provided training scripts. The training process uses a configuration-based approach, where different model architectures and hyperparameters are specified in YAML configuration files.

### Training Pipeline Overview

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        Config["Configuration Files\n(YAML)"] --> Train["scripts/train.py"]
        Train --> Model["DAC Model"]
        Data["Audio Dataset"] --> Train
        Train --> Checkpoints["Model Checkpoints"]
        Train --> Logs["Training Logs"]
        Logs --> TensorBoard["TensorBoard Visualization"]
    end
    
    subgraph "Configuration Files"
        BaselineConfig["conf/ablations/baseline.yml"]
    end
    
    Config --> BaselineConfig
```

Sources: [README.md:134-139](), [README.md:166-176]()

### Single GPU Training

For training on a single GPU:

```bash
export CUDA_VISIBLE_DEVICES=0
python scripts/train.py --args.load conf/ablations/baseline.yml --save_path runs/baseline/
```

This command:
1. Restricts training to a single GPU (device 0)
2. Loads the baseline configuration file
3. Saves model checkpoints and logs to the `runs/baseline/` directory

Sources: [README.md:166-170]()

### Multi-GPU Training

For distributed training on multiple GPUs:

```bash
export CUDA_VISIBLE_DEVICES=0,1
torchrun --nproc_per_node gpu scripts/train.py --args.load conf/ablations/baseline.yml --save_path runs/baseline/
```

This command:
1. Restricts training to GPUs 0 and 1
2. Uses PyTorch's distributed training utility (`torchrun`)
3. Automatically scales the training process across available GPUs
4. Loads the same configuration and saves to the same directory as single-GPU training

Sources: [README.md:172-176]()

### Model Configuration Options

The training configuration files in the `conf/` directory define various model architectures and hyperparameters. Key configuration options include:

```mermaid
flowchart LR
    subgraph "Model Configurations"
        Config["Training Config"] --> ModelParams["Model Parameters"]
        Config --> DataParams["Data Parameters"]
        Config --> TrainingParams["Training Parameters"]
        
        ModelParams --> Encoder["Encoder Architecture"]
        ModelParams --> Decoder["Decoder Architecture"]
        ModelParams --> VQ["Vector Quantization\nParameters"]
        
        DataParams --> SampleRate["Sample Rate"]
        DataParams --> DataAugmentation["Data Augmentation"]
        
        TrainingParams --> LearningRate["Learning Rate"]
        TrainingParams --> BatchSize["Batch Size"]
        TrainingParams --> Optimizer["Optimizer Settings"]
    end
```

Sources: [README.md:134-176]()

## Testing

The project includes automated tests to validate both the command-line interface functionality and the training pipeline. Running these tests ensures that your development changes don't break existing functionality.

### Running Tests

To run the test suite:

```bash
python -m pytest tests
```

This command runs all tests in the `tests` directory. Make sure you have installed the development dependencies as described above before running tests.

Sources: [README.md:178-184]()

### Test Structure

The test suite consists of multiple components:

```mermaid
flowchart TD
    subgraph "Test Suite"
        TestRunner["pytest"] --> CLITests["CLI Tests"]
        TestRunner --> TrainingTests["Training Pipeline Tests"]
        
        CLITests --> EncodeTest["Encode Functionality"]
        CLITests --> DecodeTest["Decode Functionality"]
        
        TrainingTests --> ModelTest["Model Architecture Tests"]
        TrainingTests --> LossTest["Loss Function Tests"]
    end
```

Sources: [README.md:178-184]()

## Project Structure

Understanding the project structure is essential for effective development:

```mermaid
flowchart TD
    subgraph "Project Structure"
        Root["Root Directory"] --> Source["dac/"]
        Root --> Scripts["scripts/"]
        Root --> Tests["tests/"]
        Root --> Conf["conf/"]
        
        Source --> Models["dac/model.py\n(DAC Model)"]
        Source --> Utils["dac/utils/\n(Utility Functions)"]
        Source --> CLI["dac/__main__.py\n(CLI Entry Point)"]
        Source --> VQ["dac/nn/vq.py\n(Vector Quantization)"]
        
        Scripts --> TrainScript["scripts/train.py"]
        
        Conf --> ConfigFiles["YAML Configuration Files"]
        
        Tests --> TestCLI["tests/test_cli.py"]
        Tests --> TestTraining["tests/test_training.py"]
    end
```

This diagram shows the high-level organization of the codebase, highlighting the main components that developers will interact with.

Sources: [README.md:134-184]()

## Contributing Guidelines

When contributing to the DAC project, follow these general guidelines:

1. **Set up your development environment** using either the pip development installation or Docker.
2. **Run tests** before submitting any code changes to ensure they don't break existing functionality.
3. **Follow the existing code style** for consistency.
4. **Document your changes** appropriately, especially for public APIs.

### Development Workflow

```mermaid
flowchart LR
    subgraph "Development Workflow"
        Setup["Setup Environment"] --> Branch["Create Feature Branch"]
        Branch --> Develop["Implement Changes"]
        Develop --> Test["Run Tests"]
        Test --> PR["Submit Pull Request"]
    end
```

Sources: [README.md:143-163](), [README.md:178-184]()

## Troubleshooting

Common issues during development and their solutions:

| Issue | Solution |
|-------|----------|
| GPU out of memory during training | Reduce batch size in configuration file |
| CUDA not found | Ensure PyTorch is installed with CUDA support |
| Tests failing | Ensure all development dependencies are installed |
| Docker container cannot access GPU | Ensure NVIDIA Docker runtime is installed and `--gpus=all` flag is used |

Sources: [README.md:166-176]()

---


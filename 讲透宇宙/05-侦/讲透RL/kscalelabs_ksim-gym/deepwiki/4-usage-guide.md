<!-- source: DeepWiki mcp.deepwiki.com · repo kscalelabs/ksim-gym · page 4 Usage Guide · fetched 2026-12-07 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide provides comprehensive instructions for training, monitoring, converting, and deploying humanoid robot controllers using K-Sim Gym. The guide covers the complete workflow from setting up your environment to submitting your model to the K-Scale Leaderboard. For specific details about the training system architecture, see [Training System](#2), and for information about model conversion and deployment architecture, see [Model Conversion and Deployment](#3).

## Environment Setup

Before using K-Sim Gym, you'll need to set up your environment properly.

### Prerequisites

- Python 3.11 or later
- CUDA-compatible GPU (recommended)
- Git

### Installation

1. Clone the repository:
```bash
git clone git@github.com:<YOUR USERNAME>/ksim-gym.git
cd ksim-gym
```

2. Create a Python environment (conda recommended):
```bash
conda create -n ksim-gym python=3.11
conda activate ksim-gym
```

3. Install dependencies:
```bash
pip install -r requirements.txt
pip install 'jax[cuda12]'  # For GPU support
```

4. Verify GPU detection:
```bash
python -c "import jax; print(jax.default_backend())"  # Should print "gpu"
```

Sources: [README.md:33-46]()

## Training Workflow

The diagram below illustrates the standard training workflow in K-Sim Gym:

```mermaid
flowchart LR
    Start["Start Training
    python -m train"] --> Training["Training Process
    (HumanoidWalkingTask)"]
    Training -->|"Log metrics"| TensorBoard["Monitor with TensorBoard
    tensorboard --logdir humanoid_walking_task"]
    Training -->|"Save checkpoints"| Checkpoints["Checkpoint Files
    humanoid_walking_task/run_*/checkpoints/ckpt.bin"]
    Checkpoints -->|"View model"| Viewer["Interactive Viewer
    python -m train run_mode=view load_from_ckpt_path=..."]
    Checkpoints -->|"Convert model"| Conversion["Convert to K-Infer
    python -m convert ckpt.bin model.kinfer"]
    Conversion --> KInferSim["Visualization with kinfer-sim
    kinfer-sim model.kinfer kbot"]
    KInferSim --> Deployment["Submit to Leaderboard"]
```

Sources: [README.md:48-87]()

### Basic Training Command

To start training with default parameters:

```bash
python -m train
```

Training runs indefinitely until you either:
- Press `Ctrl+C` to stop it
- Set the `max_steps` parameter (e.g., `python -m train max_steps=100`)

The model typically begins to demonstrate walking behavior within approximately 80 training steps (about 30 minutes on an RTX 4090 GPU).

Sources: [README.md:48-59]()

### Training Command Options

To see all available command-line options:

```bash
python -m train --help
```

Common options include:

| Option | Description | Example |
|--------|-------------|---------|
| `max_steps` | Maximum number of training steps | `python -m train max_steps=100` |
| `run_mode` | Run mode (train or view) | `python -m train run_mode=view` |
| `load_from_ckpt_path` | Path to load checkpoint from | `python -m train load_from_ckpt_path=assets/ckpt.bin` |
| `batch_size` | Batch size for training | `python -m train batch_size=128` |
| `num_envs` | Number of parallel environments | `python -m train num_envs=1024` |

Sources: [README.md:95-99]()

## Monitoring Training Progress

### Using TensorBoard

K-Sim Gym automatically logs training metrics and videos to TensorBoard, which you can access by running:

```bash
tensorboard --logdir humanoid_walking_task
```

This command opens a web interface (typically at http://localhost:6006) where you can monitor:

- Learning metrics (reward, loss, curriculum level)
- Environment videos
- Model parameters

```mermaid
flowchart TD
    subgraph "TensorBoard Monitoring"
        TB["TensorBoard Server"] --- Metrics["Learning Metrics"]
        TB --- Videos["Environment Videos"]
        TB --- Histograms["Parameter Distributions"]
        
        Metrics --- Reward["Total Reward"]
        Metrics --- CurriculumLevel["Curriculum Level"]
        Metrics --- Loss["Policy Loss"]
        
        Videos --- TrainingVids["Training Videos"]
        Videos --- EvalVids["Evaluation Videos"]
    end
```

Sources: [README.md:60-63]()

## Interactive Model Visualization

After training, you can visualize your trained model in an interactive 3D viewer:

```bash
python -m train run_mode=view load_from_ckpt_path=humanoid_walking_task/run_<number>/checkpoints/ckpt.bin
```

Viewer controls:
- Use the mouse to move the camera
- Hold `Ctrl` and double-click to select a robot body
- Left or right click to apply forces to the selected body

Sources: [README.md:64-69]()

## Converting Models for Deployment

### Checkpoint to K-Infer Conversion

To deploy your model on a real robot or in the K-Infer simulator, convert your checkpoint to the K-Infer format:

```bash
python -m convert /path/to/ckpt.bin /path/to/model.kinfer
```

This conversion process extracts the needed functions from the model and converts them to ONNX format, then packages them into a K-Infer model.

```mermaid
flowchart LR
    Checkpoint["JAX Checkpoint
    (ckpt.bin)"] -->|"python -m convert"| Extractor["Function Extractor"]
    Extractor --> InitFn["init_fn"]
    Extractor --> StepFn["step_fn"]
    InitFn --> ONNXConverter1["ONNX Conversion"]
    StepFn --> ONNXConverter2["ONNX Conversion"]
    ONNXConverter1 --> Packager["K-Infer Packager"]
    ONNXConverter2 --> Packager
    Packager --> KInferModel["K-Infer Model
    (model.kinfer)"]
```

Sources: [README.md:71-75]()

## Visualizing with K-Infer Simulator

To visualize your converted model in the K-Infer simulator:

```bash
kinfer-sim assets/model.kinfer kbot --start-height 1.2 --save-video video.mp4
```

Key K-Infer simulator options:

| Option | Description | Example |
|--------|-------------|---------|
| `--start-height` | Initial robot height | `--start-height 1.2` |
| `--save-video` | Save simulation to video | `--save-video output.mp4` |
| `--duration` | Simulation duration (seconds) | `--duration 10.0` |

Sources: [README.md:77-81]()

## Submitting to the Leaderboard

To submit your model to the K-Scale Leaderboard:

1. Convert your best checkpoint to K-Infer format and record a demonstration video
2. Commit the K-Infer model and the recorded video to your repository
3. Make your repository public (use Git LFS if needed for large files)
4. Share your repository link in the KScale Discord #submissions channel
5. A KScale team member will test your model on a real robot and add it to the leaderboard

```mermaid
flowchart TD
    Convert["Convert to K-Infer"] --> Record["Record Demo Video"]
    Record --> Commit["Commit to Repository"]
    Commit --> Share["Share on Discord"]
    Share --> Testing["KScale Team Testing"]
    Testing --> Leaderboard["Added to Leaderboard"]
```

Sources: [README.md:82-87]()

## Advanced Usage

### Using Pre-trained Models

You can initialize training from a pre-trained checkpoint:

```bash
python -m train load_from_ckpt_path=assets/ckpt.bin
```

You can also directly visualize a pre-trained model:

```bash
python -m train load_from_ckpt_path=assets/ckpt.bin run_mode=view
```

Sources: [README.md:107-117]()

### Using Jupyter Notebook

The repository includes a Jupyter notebook version of the training code which can be run in Google Colab:

- Access the notebook at: [https://colab.research.google.com/github/kscalelabs/ksim-gym/blob/master/train.ipynb](https://colab.research.google.com/github/kscalelabs/ksim-gym/blob/master/train.ipynb)

If working locally with the notebook, you can use pre-commit to clean notebooks before committing:

```bash
pip install pre-commit
pre-commit install
```

Sources: [README.md:24-26](), [README.md:119-124]()

## Troubleshooting

If you encounter issues:

1. Check the [KSim documentation](https://docs.kscale.dev/docs/ksim#/)
2. Ensure your GPU is properly detected by JAX
3. Verify you're using Python 3.11 or later
4. Check that your environment has all required dependencies
5. Reach out on the [KScale Discord](https://url.kscale.dev/discord) for help

Sources: [README.md:89-91]()

---


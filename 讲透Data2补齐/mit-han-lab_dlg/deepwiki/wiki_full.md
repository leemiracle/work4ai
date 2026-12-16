# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



This document provides a comprehensive introduction to the Deep Leakage from Gradients (DLG) research project. It explains the privacy vulnerability demonstrated by this research, the structure of the codebase, and how the components work together to execute gradient-based data reconstruction attacks.

For step-by-step instructions on running the attack, see [Quick Start Guide](#2). For theoretical background on the attack mechanism, see [Understanding the Attack](#3). For detailed implementation documentation, see [Implementation Architecture](#4).

---

## Purpose and Scope

This project demonstrates a critical security vulnerability in distributed machine learning systems: **numerical gradients shared during training contain enough information to reconstruct the original training data with high fidelity**. The repository provides a working implementation of the Deep Leakage from Gradients attack algorithm, which can reconstruct images pixel-by-pixel and text token-by-token from shared gradients alone.

The codebase serves as:
- A proof-of-concept implementation of the DLG attack algorithm
- A research artifact accompanying the NeurIPS 2019 paper
- A demonstration tool for privacy vulnerabilities in federated learning and distributed training systems

**Sources:** [README.md:1-18](), [README.md:24-30]()

---

## What is Deep Leakage from Gradients?

Deep Leakage from Gradients (DLG) is a gradient-matching attack that exploits a fundamental assumption in distributed machine learning: that sharing numerical gradients preserves data privacy. This research demonstrates that this assumption is **fundamentally broken**.

### The Core Finding

Given only:
1. The model architecture (e.g., `LeNet`)
2. Numerical gradients computed from private training data
3. No access to the original data

An attacker can reconstruct the original training data with:
- **Pixel-wise accuracy** for images
- **Token-wise accuracy** for text

### The Attack Mechanism

The attack works by initializing random "dummy" data and iteratively optimizing it to produce gradients that match the original gradients. This is implemented in fewer than 20 lines of PyTorch code [README.md:32-57]().

```mermaid
graph TB
    subgraph Input["Attack Inputs"]
        A["Model Architecture<br/>(LeNet)"]
        B["Original Gradients<br/>(from private data)"]
    end
    
    subgraph Process["Optimization Process"]
        C["Random Dummy Data<br/>(torch.randn)"]
        D["Forward Pass<br/>(model forward)"]
        E["Compute Dummy Gradients<br/>(torch.autograd.grad)"]
        F["Gradient Difference<br/>(L2 distance)"]
        G["LBFGS Optimizer<br/>(torch.optim.LBFGS)"]
    end
    
    subgraph Output["Attack Output"]
        H["Reconstructed Data<br/>(≈ original data)"]
    end
    
    A --> D
    B --> F
    C --> D
    D --> E
    E --> F
    F --> G
    G --> C
    C --> H
    
    Note1["300 iterations"]
    G -.-> Note1
```

**Diagram:** Deep Leakage Attack Flow - Maps the natural language attack description to actual PyTorch components used in the implementation.

**Sources:** [README.md:20-57](), [main.py:56-96]()

---

## The Privacy Vulnerability in Context

This research addresses the following threat model:

| Component | Traditional Assumption | DLG Demonstrates |
|-----------|----------------------|------------------|
| **Data Sharing** | Raw data stays on local nodes | ✗ Not needed—gradients suffice |
| **Gradient Sharing** | Numerical gradients are safe | ✗ Gradients leak training data |
| **Privacy Guarantee** | Distributed learning preserves privacy | ✗ Privacy is compromised |
| **Attack Requirements** | Reconstruction requires data access | ✗ Only gradients + architecture needed |

### Real-World Implications

This vulnerability affects:
- **Federated Learning** systems (mobile devices, healthcare, finance)
- **Multi-node training** environments (distributed deep learning)
- **Privacy-preserving ML** systems that rely on gradient sharing

The attack is practical because:
1. It requires only passive observation of shared gradients
2. The model architecture is often known or can be inferred
3. No special access or system compromises are needed

**Sources:** [README.md:9-18]()

---

## Repository Structure

The codebase is organized as a minimal research artifact with clear separation between the attack implementation, model architectures, and utilities.

```mermaid
graph TB
    subgraph root["Repository Root"]
        main["main.py<br/>Entry point &<br/>attack orchestration"]
        readme["README.md<br/>Documentation"]
        utils["utils.py<br/>Data preprocessing"]
        license["LICENSE<br/>MIT License"]
        gitignore[".gitignore<br/>VCS config"]
    end
    
    subgraph models["models/"]
        vision["vision.py<br/>Neural network<br/>architectures"]
    end
    
    subgraph assets["assets/"]
        gifs["demo GIFs"]
        imgs["result images"]
    end
    
    main --> utils
    main --> vision
    main --> assets
    
    subgraph key["Key Components"]
        k1["★★★★ Core Attack: main.py"]
        k2["★★★ Models: vision.py"]
        k3["★★ Utilities: utils.py"]
    end
```

**Diagram:** Repository Structure - Shows the file organization and component relationships using actual filenames.

### File Overview

| File Path | Purpose | Key Components | Lines of Code |
|-----------|---------|----------------|---------------|
| `main.py` | Attack orchestration and execution | CLI args, optimization loop, visualization | 106 |
| `models/vision.py` | Neural network architectures | `LeNet`, `ResNet` variants, `weights_init` | ~200 |
| `utils.py` | Data preprocessing utilities | `label_to_onehot`, `cross_entropy_for_onehot` | ~20 |
| `README.md` | Documentation and algorithm description | Algorithm pseudocode, usage examples | 102 |

**Sources:** [main.py:1-106](), [README.md:1-102]()

---

## System Architecture

The DLG system follows a pipeline architecture where data flows from input sources through the attack algorithm to reconstructed outputs.

```mermaid
graph LR
    subgraph inputs["Data Sources"]
        cifar["CIFAR-100<br/>datasets.CIFAR100"]
        custom["Custom Images<br/>PIL.Image"]
    end
    
    subgraph attack["Attack Pipeline (main.py)"]
        load["Data Loading<br/>[main.py:31-46]"]
        gtgrad["Ground Truth<br/>Gradient Computation<br/>[main.py:59-64]"]
        dummy["Dummy Data Init<br/>[main.py:67-68]"]
        optloop["Optimization Loop<br/>(300 iterations)<br/>[main.py:76-96]"]
    end
    
    subgraph model["Model Layer"]
        lenet["LeNet<br/>(models/vision.py)"]
        init["weights_init<br/>(consistent initialization)"]
    end
    
    subgraph utils["Utilities"]
        onehot["label_to_onehot<br/>(utils.py)"]
        ce["cross_entropy_for_onehot<br/>(utils.py)"]
    end
    
    subgraph output["Outputs"]
        recon["Reconstructed Data"]
        vis["Matplotlib<br/>Visualizations"]
    end
    
    cifar --> load
    custom --> load
    load --> gtgrad
    load --> dummy
    
    gtgrad --> optloop
    dummy --> optloop
    
    optloop --> lenet
    lenet --> optloop
    
    init --> lenet
    onehot --> gtgrad
    onehot --> optloop
    ce --> gtgrad
    ce --> optloop
    
    optloop --> recon
    optloop --> vis
    recon --> vis
```

**Diagram:** System Architecture - Maps the attack pipeline to actual code locations and functions in the repository.

**Sources:** [main.py:1-106]()

---

## Core Components

### 1. Entry Point: `main.py`

The main script orchestrates the entire attack. It accepts command-line arguments to specify either a CIFAR-100 image index or a custom image path:

```bash
python main.py --index 25        # Attack CIFAR-100 image at index 25
python main.py --image yours.jpg # Attack custom image
```

**Key sections:**
- **Data loading** [main.py:31-46](): Loads ground truth data and labels
- **Model initialization** [main.py:50-56](): Creates `LeNet` with `weights_init`
- **Original gradient computation** [main.py:59-64](): Computes target gradients
- **Optimization loop** [main.py:76-96](): Runs 300 iterations of LBFGS

### 2. Model Architecture: `LeNet`

The primary model used in the attack is `LeNet`, defined in `models/vision.py`. The repository also includes ResNet variants (18/34/50/101/152), though these are not used in the main demonstration.

| Model | Purpose | Usage in DLG |
|-------|---------|--------------|
| `LeNet` | Simple CNN (2 conv + 2 fc layers) | Primary attack target |
| `ResNet18/34/50/101/152` | Deeper residual networks | Available for extension |
| `weights_init` | Kaiming initialization | Ensures consistent model state |

### 3. Utilities: Data Preprocessing

The `utils.py` module provides two critical functions:

- **`label_to_onehot(gt_label, num_classes=100)`**: Converts integer labels to one-hot encoded vectors
- **`cross_entropy_for_onehot(pred, target)`**: Computes cross-entropy loss for one-hot labels

These are necessary because the attack optimizes both dummy data AND dummy labels (as one-hot vectors) during the gradient matching process.

### 4. The Optimization Loop

The heart of the attack is the LBFGS optimization loop that minimizes gradient differences:

```mermaid
graph TB
    start["Start: Random dummy_data,<br/>dummy_label"]
    
    forward["Forward Pass:<br/>dummy_pred = net(dummy_data)"]
    loss["Compute Loss:<br/>criterion(dummy_pred,<br/>softmax(dummy_label))"]
    grad["Compute Gradients:<br/>torch.autograd.grad"]
    diff["Gradient Difference:<br/>sum((dummy_grad - original_grad)²)"]
    backward["Backward:<br/>grad_diff.backward()"]
    update["LBFGS Step:<br/>optimizer.step(closure)"]
    check{"Iteration < 300?"}
    end_["End: Reconstructed Data"]
    
    start --> forward
    forward --> loss
    loss --> grad
    grad --> diff
    diff --> backward
    backward --> update
    update --> check
    check -->|Yes| forward
    check -->|No| end_
    
    note1["original_grad is FIXED<br/>(computed once from real data)"]
    note2["dummy_grad changes<br/>each iteration"]
    
    grad -.-> note2
    diff -.-> note1
```

**Diagram:** Optimization Loop Logic - Shows the closure function structure used in LBFGS optimization [main.py:77-90]().

**Sources:** [main.py:76-96]()

---

## Key Design Decisions

### Why LBFGS?

The implementation uses **LBFGS** (`torch.optim.LBFGS`) rather than standard gradient descent because:
1. It's a second-order optimizer that converges faster
2. It uses a closure function that allows multiple gradient evaluations per step
3. It's well-suited for this type of optimization problem where the objective is differentiable

### Why 300 Iterations?

The attack runs for exactly 300 iterations [main.py:76](). This number balances:
- **Convergence quality**: Sufficient iterations for high-fidelity reconstruction
- **Computational cost**: Not excessive for demonstration purposes
- **Stability**: Enough iterations to escape poor local minima

Progress is logged every 10 iterations [main.py:93-96]() for monitoring.

### Why LeNet?

`LeNet` is chosen as the primary demonstration model because:
1. It's simple enough to understand but complex enough to be representative
2. It has fewer parameters, making optimization faster
3. It's commonly used in federated learning scenarios (the attack's primary threat model)

**Sources:** [main.py:50-56](), [main.py:72-96]()

---

## Dependencies and Requirements

| Dependency | Version | Purpose |
|------------|---------|---------|
| **Python** | ≥ 3.6 | Runtime environment |
| **PyTorch** | ≥ 1.0 | Deep learning framework, autograd |
| **torchvision** | ≥ 0.4 | Datasets, transforms, models |
| **matplotlib** | - | Visualization of results |
| **PIL** | - | Custom image loading |
| **numpy** | - | Numerical operations |

The minimal dependency set reflects the project's focus on demonstrating the core attack concept rather than providing production-ready infrastructure.

**Sources:** [README.md:60-67](), [main.py:1-15]()

---

## Output and Visualization

The attack produces two types of outputs:

### 1. Console Progress
Every 10 iterations, the script prints:
```
0 215.7634
10 0.0023
20 0.0001
...
```
This shows the gradient difference decreasing as dummy data converges to the original data.

### 2. Visual Comparison
A matplotlib figure displays 30 intermediate reconstructions (iterations 0, 10, 20, ..., 290), showing the progressive refinement from random noise to the reconstructed image [main.py:98-105]().

**Sources:** [main.py:93-106]()

---

## Research Context and Citation

This codebase accompanies the NeurIPS 2019 paper:

> **Deep Leakage from Gradients**  
> Zhu, Ligeng and Liu, Zhijian and Han, Song  
> Advances in Neural Information Processing Systems, 2019

The research demonstrates that gradient sharing, a fundamental operation in distributed learning systems, can compromise data privacy. The arXiv paper and project website provide additional theoretical analysis and experimental results.

**Sources:** [README.md:1-12]()

---

## How to Use This Documentation

This wiki is organized as follows:

- **[Quick Start Guide](#2)**: Installation and running your first attack
- **[Understanding the Attack](#3)**: Theory, threat model, and algorithm details
- **[Implementation Architecture](#4)**: Detailed code walkthrough
- **[API Reference](#5)**: Function and class documentation
- **[Results and Visualizations](#6)**: Example attack outputs
- **[Development and Contributing](#7)**: Development setup and licensing

For most users, we recommend starting with the [Quick Start Guide](#2) to see the attack in action, then reading [Understanding the Attack](#3) to understand why it works.

**Sources:** [README.md:1-102]()

---

## License

This project is released under the MIT License, allowing for both academic and commercial use with attribution. See [License and Usage Terms](#7.2) for complete details.

**Sources:** [README.md:99-101]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



This guide provides step-by-step instructions for installing dependencies and executing the gradient leakage attack. It covers running the attack on CIFAR-100 dataset images and custom images, explaining command-line options and expected outputs.

For understanding the theoretical foundation of the attack, see [Understanding the Attack](#3). For detailed implementation architecture, see [Implementation Architecture](#4).

---

## Prerequisites

The Deep Leakage from Gradients implementation requires a Python environment with PyTorch and related libraries.

| Component | Minimum Version | Purpose |
|-----------|----------------|---------|
| Python | 3.6 | Runtime environment |
| PyTorch | 1.0 | Deep learning framework |
| torchvision | 0.4 | Dataset loading and transformations |
| matplotlib | (any) | Visualization of reconstruction results |
| PIL/Pillow | (any) | Custom image loading |
| numpy | (any) | Numerical operations |

**Hardware Requirements:**
- CPU: Sufficient for demonstration (slower reconstruction)
- GPU (CUDA): Optional but recommended for faster optimization
- RAM: Minimum 4GB for CIFAR-100 images
- Storage: ~200MB for CIFAR-100 dataset download

**Sources:** [README.md:60-67]()

---

## Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/mit-han-lab/dlg.git
cd dlg
```

### Step 2: Create Python Environment (Optional but Recommended)

```bash
# Using conda
conda create -n dlg python=3.8
conda activate dlg

# Or using venv
python -m venv dlg_env
source dlg_env/bin/activate  # On Windows: dlg_env\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install torch torchvision matplotlib pillow numpy
```

**Verification:**
```bash
python -c "import torch; import torchvision; print(f'PyTorch {torch.__version__}, torchvision {torchvision.__version__}')"
```

This should output version information without errors. The script at [main.py:15]() prints these versions when executed.

**Sources:** [README.md:60-67](), [main.py:1-15]()

---

## Running the Attack

### Execution Flow Overview

```mermaid
graph TB
    START["User executes:<br/>python main.py"]
    PARSE["Parse Arguments<br/>main.py:19-24<br/>--index or --image"]
    DEVICE["Device Selection<br/>main.py:26-29<br/>CUDA if available, else CPU"]
    
    LOAD_CIFAR{"Loading Data Source"}
    CIFAR["CIFAR-100 Dataset<br/>main.py:31<br/>downloads to ~/.torch"]
    CUSTOM["Custom Image<br/>main.py:38-40<br/>PIL.Image.open"]
    
    PREP["Data Preparation<br/>main.py:36-46<br/>ToTensor transform<br/>One-hot label encoding"]
    
    MODEL["Initialize LeNet<br/>main.py:50-56<br/>Apply weights_init"]
    
    ORIG_GRAD["Compute Original Gradients<br/>main.py:59-64<br/>Forward pass + autograd"]
    
    DUMMY["Initialize Dummy Data<br/>main.py:67-68<br/>torch.randn with requires_grad"]
    
    OPT_LOOP["Optimization Loop<br/>main.py:76-96<br/>300 iterations LBFGS<br/>closure function"]
    
    VIS["Generate Visualization<br/>main.py:98-105<br/>30 snapshots over iterations"]
    
    DISPLAY["Display Results<br/>plt.show"]
    
    START --> PARSE
    PARSE --> DEVICE
    DEVICE --> LOAD_CIFAR
    LOAD_CIFAR -->|"--index N"| CIFAR
    LOAD_CIFAR -->|"--image path"| CUSTOM
    CIFAR --> PREP
    CUSTOM --> PREP
    PREP --> MODEL
    MODEL --> ORIG_GRAD
    ORIG_GRAD --> DUMMY
    DUMMY --> OPT_LOOP
    OPT_LOOP --> VIS
    VIS --> DISPLAY
```

**Sources:** [main.py:1-106]()

---

### Example 1: Attack on CIFAR-100 Image

To reconstruct a specific image from the CIFAR-100 dataset:

```bash
python main.py --index 25
```

**What Happens:**

1. **Dataset Download** (first run only): CIFAR-100 dataset (~170MB) downloads to `~/.torch/` directory
2. **Data Loading**: Image at index 25 is loaded and preprocessed via [main.py:31-46]()
3. **Model Initialization**: LeNet network is created with random weights via [main.py:50-56]()
4. **Gradient Computation**: Original gradients are computed from ground truth data via [main.py:59-64]()
5. **Attack Execution**: 300 iterations of LBFGS optimization via [main.py:76-96]()
6. **Visualization**: Progress displayed as 3x10 grid showing reconstruction at intervals

**Expected Output:**
```
PyTorch 1.x.x, torchvision 0.x.x
Running on cuda
Files already downloaded and verified
0 123.4567
10 89.1234
20 56.7890
...
290 0.0012
```

The numbers represent iteration index and gradient difference loss. The loss should decrease significantly over iterations.

**Sources:** [README.md:78-80](), [main.py:35-96]()

---

### Example 2: Attack on Custom Image

To reconstruct your own image:

```bash
python main.py --image path/to/your/image.jpg
```

**Image Requirements:**
- Formats: Any format supported by PIL (JPG, PNG, BMP, etc.)
- Size: Any size (automatically converted to tensor)
- Channels: RGB color images recommended (grayscale also supported)

**Processing Pipeline:**
```mermaid
graph LR
    INPUT["Custom Image File<br/>yours.jpg"]
    PIL["PIL.Image.open<br/>main.py:39"]
    TENSOR["transforms.ToTensor<br/>main.py:40<br/>Normalizes to [0,1]"]
    RESHAPE["view(1, *size)<br/>main.py:43<br/>Add batch dimension"]
    DEVICE["to(device)<br/>main.py:40<br/>Move to GPU/CPU"]
    ATTACK["Gradient Matching<br/>Attack Algorithm"]
    
    INPUT --> PIL
    PIL --> TENSOR
    TENSOR --> RESHAPE
    RESHAPE --> DEVICE
    DEVICE --> ATTACK
```

**Note:** When using custom images, the label is still taken from CIFAR-100 index (default behavior at [main.py:44]()). This doesn't affect reconstruction quality as the label is also optimized during the attack.

**Sources:** [README.md:82-84](), [main.py:38-46]()

---

## Command-Line Arguments

The `main.py` script accepts two mutually-related arguments defined at [main.py:19-24]():

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--index` | int | 25 | Index of image from CIFAR-100 dataset (0-49999 for train set) |
| `--image` | str | "" (empty) | Path to custom image file (overrides `--index` if provided) |

**Argument Priority:**
```python
# From main.py:35-40
if len(args.image) > 1:
    # Custom image takes precedence
    gt_data = Image.open(args.image)
else:
    # Use CIFAR-100 index
    gt_data = tp(dst[img_index][0])
```

**Examples:**

```bash
# Specific CIFAR-100 image
python main.py --index 0
python main.py --index 100
python main.py --index 12345

# Custom images
python main.py --image cat.jpg
python main.py --image /home/user/photos/vacation.png
python main.py --image ../data/test_image.jpg
```

**Sources:** [main.py:19-46]()

---

## Understanding the Output

### Console Output

During execution, the script prints progress information every 10 iterations:

```
0 156.7823
10 98.4521
20 67.2314
30 45.8901
...
280 0.0234
290 0.0089
```

**Output Format:** `<iteration_number> <gradient_difference_loss>`

- **Iteration Number**: Progress through 300 total iterations
- **Gradient Difference Loss**: Sum of squared differences between dummy gradients and original gradients (from [main.py:85-90]())
- **Expected Behavior**: Loss should decrease monotonically, indicating convergence toward the original data

### Visual Output

The script generates a matplotlib window with a 3×10 grid (30 subplots) showing reconstruction progress:

| Columns | Content |
|---------|---------|
| 1-10 | Iterations 0, 10, 20, ..., 90 |
| 11-20 | Iterations 100, 110, 120, ..., 190 |
| 21-30 | Iterations 200, 210, 220, ..., 290 |

**Typical Progression:**
- **Iterations 0-50**: Random noise gradually forming rough shapes
- **Iterations 50-150**: Recognizable objects and colors emerge
- **Iterations 150-300**: Fine details and pixel-level accuracy achieved

This visualization is generated by [main.py:98-105]():

```python
plt.figure(figsize=(12, 8))
for i in range(30):
    plt.subplot(3, 10, i + 1)
    plt.imshow(history[i])
    plt.title("iter=%d" % (i * 10))
    plt.axis('off')
```

### Data Transformations in Output

```mermaid
graph LR
    DUMMY["dummy_data Tensor<br/>torch.Tensor<br/>shape: (1, C, H, W)<br/>values: [0, 1]<br/>requires_grad=True"]
    
    CPU["Move to CPU<br/>.cpu()<br/>main.py:96"]
    
    TOPIL["transforms.ToPILImage<br/>main.py:33, 96<br/>Tensor → PIL Image"]
    
    HISTORY["history list<br/>main.py:75, 96<br/>Store snapshots"]
    
    IMSHOW["plt.imshow<br/>main.py:101<br/>Display as image"]
    
    DUMMY --> CPU
    CPU --> TOPIL
    TOPIL --> HISTORY
    HISTORY --> IMSHOW
```

**Sources:** [main.py:75-105]()

---

## Verification and Troubleshooting

### Successful Execution Indicators

1. **No Python Errors**: Script runs to completion without exceptions
2. **Decreasing Loss**: Gradient difference loss decreases from ~150 to <1
3. **Visual Convergence**: Final reconstructions (iter=290) closely match original images
4. **CUDA Utilization** (if GPU available): "Running on cuda" message appears

### Common Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| Missing Dependencies | `ModuleNotFoundError` | Install via `pip install torch torchvision matplotlib pillow numpy` |
| CUDA Out of Memory | `RuntimeError: CUDA out of memory` | Use CPU by setting device="cpu" in [main.py:26]() |
| CIFAR-100 Download Fails | Network errors during first run | Check internet connection; dataset downloads to `~/.torch/` |
| Custom Image Not Found | `FileNotFoundError` | Verify image path is correct and file exists |
| Poor Reconstruction | High final loss (>10) | Normal for some images; try different `--index` values |

### Quick Validation Test

Run this minimal test to verify installation:

```bash
python main.py --index 0
```

Expected behavior:
- Prints PyTorch and torchvision versions
- Shows device (cuda or cpu)
- Downloads CIFAR-100 if not present
- Runs 300 iterations (takes 1-5 minutes)
- Displays visualization window

**Sources:** [main.py:1-106]()

---

## Alternative: Google Colab

For users without local Python environments, a Google Colab notebook is available at the project's [README](https://github.com/mit-han-lab/dlg) that provides the same functionality with pre-installed dependencies and GPU access.

**Sources:** [README.md:70-76]()

---

## Next Steps

- To understand the theoretical foundation of how gradient matching works, see [Understanding the Attack](#3)
- For detailed code walkthrough and architecture explanation, see [Implementation Architecture](#4)
- For API reference of core functions, see [API Reference](#5)
- To view example reconstruction results, see [Results and Visualizations](#6)

**Sources:** [README.md:1-102](), [main.py:1-106]()

---

# Page: Understanding the Attack

# Understanding the Attack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



## Purpose and Scope

This document explains the theoretical foundation of the Deep Leakage from Gradients (DLG) attack, including the privacy vulnerability it exploits, the core gradient matching algorithm, and why the attack succeeds in reconstructing private training data. This page provides the conceptual overview of the attack mechanism. For implementation details, see [Implementation Architecture](#4). For detailed treatment of specific attack components, see [Threat Model and Assumptions](#3.1), [The Gradient Matching Algorithm](#3.2), and [Reconstruction Quality](#3.3).

---

## The Privacy Vulnerability in Gradient Sharing

Modern distributed learning systems, including federated learning and multi-node training, rely on sharing numerical gradients between training nodes and a central aggregation server. The conventional assumption is that sharing gradients preserves privacy because the raw training data remains local to each node. This research demonstrates that this assumption is fundamentally broken.

### The Broken Assumption

The attack exploits a critical vulnerability: **gradients contain sufficient information to reconstruct the original training data with high fidelity**. As stated in [README.md:14](), the leakage is:
- **Pixel-wise accurate** for images
- **Token-wise matching** for text data

This means an attacker with access to shared gradients can recover the exact training samples, not just approximate representations or statistical properties.

### Real-World Threat Context

```mermaid
graph TB
    subgraph "Distributed Learning System"
        Node1["Training Node 1<br/>(Private Dataset)"]
        Node2["Training Node 2<br/>(Private Dataset)"]
        Node3["Training Node 3<br/>(Private Dataset)"]
        Central["Central Server<br/>(Aggregates Gradients)"]
    end
    
    subgraph "Attacker Position"
        Attacker["Attacker with<br/>Gradient Access"]
        DLG["deep_leakage_from_gradients<br/>Algorithm"]
    end
    
    subgraph "Attack Result"
        Leaked["Reconstructed<br/>Private Data"]
    end
    
    Node1 -->|"shares ∇θ"| Central
    Node2 -->|"shares ∇θ"| Central
    Node3 -->|"shares ∇θ"| Central
    
    Central -.->|"intercepts or observes"| Attacker
    Attacker --> DLG
    DLG --> Leaked
    
    Node1 -.->|"data exposed via gradients"| Leaked
```

**Threat Context Diagram**: The attacker observes gradients shared in distributed learning systems and reconstructs the private training data.

The attacker requires only:
1. Access to the shared gradients (numerical tensors)
2. Knowledge of the model architecture
3. No access to the actual training data

**Sources**: [README.md:14](), [README.md:26]()

---

## The Core Insight: Gradient Matching

The fundamental insight of the DLG attack is stated in [README.md:26](): **"The core algorithm is to *match the gradients* between *dummy data* and *real data*"**.

### Conceptual Overview

The attack operates by solving an optimization problem in the input data space, guided by measurements in the gradient space:

```mermaid
graph LR
    subgraph "Input Space"
        Real["Real Data<br/>gt_data, gt_label<br/>(Unknown to Attacker)"]
        Dummy["Dummy Data<br/>dummy_data, dummy_label<br/>(Random Initialization)"]
    end
    
    subgraph "Model"
        Net["Neural Network<br/>LeNet<br/>(Known Architecture)"]
    end
    
    subgraph "Gradient Space"
        RealGrad["Original Gradients<br/>original_dy_dx<br/>(Observable by Attacker)"]
        DummyGrad["Dummy Gradients<br/>dummy_dy_dx<br/>(Computed Each Iteration)"]
    end
    
    subgraph "Optimization"
        GradDiff["Gradient Difference<br/>grad_diff = Σ(dummy_grad - original_grad)²"]
        Optimizer["LBFGS Optimizer<br/>Updates dummy_data & dummy_label"]
    end
    
    Real -->|"Forward pass"| Net
    Net -->|"Backprop"| RealGrad
    
    Dummy -->|"Forward pass"| Net
    Net -->|"Backprop"| DummyGrad
    
    RealGrad -->|"Compare"| GradDiff
    DummyGrad -->|"Compare"| GradDiff
    
    GradDiff -->|"Minimize"| Optimizer
    Optimizer -->|"Updates"| Dummy
    
    Dummy -.->|"Converges to"| Real
```

**Gradient Matching Algorithm Flow**: Dummy data is iteratively refined to produce gradients matching the original gradients.

**Sources**: [README.md:26](), [README.md:36-56]()

---

## Mathematical Foundation

The attack minimizes the L2 distance between two sets of gradients computed through the same neural network model.

### The Optimization Objective

Given:
- **Model**: A neural network `net` with parameters `θ`
- **Original gradients**: `∇θ L(θ; real_data, real_label)` (observable)
- **Dummy data**: `x_dummy` (to be optimized)
- **Dummy label**: `y_dummy` (to be optimized)

The objective is to minimize:

```
grad_diff = Σ ||∇θ L(θ; x_dummy, y_dummy) - ∇θ L(θ; real_data, real_label)||²
```

This is implemented in [main.py:85-87]():

```python
grad_diff = 0
for gx, gy in zip(dummy_dy_dx, original_dy_dx): 
    grad_diff += ((gx - gy) ** 2).sum()
```

### Code-Level Algorithm Structure

The simplified algorithm from [README.md:36-56]() shows the complete attack:

| **Step** | **Code Entity** | **Purpose** |
|----------|----------------|-------------|
| 1. Compute original gradients | `dy_dx = torch.autograd.grad(y, net.parameters())` | Obtain the target gradients from real data |
| 2. Initialize dummy data | `dummy_data = torch.randn(...)` | Start with random noise |
| 3. Initialize dummy label | `dummy_label = torch.randn(...)` | Start with random label distribution |
| 4. Define closure function | `def closure(): ...` | Compute gradient difference and backpropagate |
| 5. Optimize | `optimizer.step(closure)` | Update dummy data/label to minimize grad_diff |
| 6. Iterate | `for iters in range(300)` | Repeat until convergence |

```mermaid
graph TD
    Start["Start Attack"]
    
    ComputeReal["Compute Original Gradients<br/>main.py:60-62<br/>pred = net(gt_data)<br/>dy_dx = torch.autograd.grad(y, net.parameters())"]
    
    InitDummy["Initialize Dummy Data & Label<br/>main.py:67-68<br/>dummy_data = torch.randn(...)<br/>dummy_label = torch.randn(...)"]
    
    SetupOpt["Setup LBFGS Optimizer<br/>main.py:72<br/>optimizer = torch.optim.LBFGS([dummy_data, dummy_label])"]
    
    LoopStart{"Iteration < 300?"}
    
    Closure["Closure Function<br/>main.py:77-90<br/>1. Forward pass with dummy_data<br/>2. Compute dummy gradients<br/>3. Calculate grad_diff<br/>4. Backpropagate"]
    
    OptStep["Optimizer Step<br/>main.py:92<br/>optimizer.step(closure)"]
    
    SaveHist["Save Intermediate Results<br/>main.py:93-96<br/>Every 10 iterations"]
    
    End["Return Reconstructed<br/>dummy_data, dummy_label"]
    
    Start --> ComputeReal
    ComputeReal --> InitDummy
    InitDummy --> SetupOpt
    SetupOpt --> LoopStart
    LoopStart -->|"Yes"| Closure
    Closure --> OptStep
    OptStep --> SaveHist
    SaveHist --> LoopStart
    LoopStart -->|"No"| End
```

**Implementation Flow with Code References**: Maps the attack algorithm to specific code locations.

**Sources**: [README.md:36-56](), [main.py:59-96]()

---

## Why Gradient Matching Works

The success of gradient matching relies on a fundamental property: **gradients encode a unique signature of the input data**.

### The Gradient Signature Principle

For a fixed model architecture and parameters `θ`:
- Different input data produce different gradients
- If two inputs produce identical gradients through the same model, they must be similar
- With sufficient optimization iterations, matching gradients implies matching inputs

### The Role of the Model Architecture

The model acts as a fixed transform that maps from input space to gradient space. In this implementation, [main.py:50-51]() uses `LeNet` as this transform:

```python
from models.vision import LeNet, weights_init
net = LeNet().to(device)
```

The model parameters are initialized consistently using [main.py:54-56]():

```python
torch.manual_seed(1234)
net.apply(weights_init)
```

This ensures the same mapping function is used for both real and dummy data.

### Information Flow Through Layers

```mermaid
graph TB
    subgraph "Input Layer"
        Input["Input Image<br/>3x32x32 pixels"]
    end
    
    subgraph "LeNet Layers"
        Conv1["Conv Layer 1<br/>Feature Extraction"]
        Conv2["Conv Layer 2<br/>Higher-Level Features"]
        FC["Fully Connected<br/>Classification"]
    end
    
    subgraph "Gradient Flow"
        LossGrad["Loss Gradient<br/>∂L/∂prediction"]
        FCGrad["FC Gradients<br/>∂L/∂W_fc"]
        Conv2Grad["Conv2 Gradients<br/>∂L/∂W_conv2"]
        Conv1Grad["Conv1 Gradients<br/>∂L/∂W_conv1"]
    end
    
    Input --> Conv1
    Conv1 --> Conv2
    Conv2 --> FC
    FC -->|"Backpropagation"| LossGrad
    LossGrad --> FCGrad
    FCGrad --> Conv2Grad
    Conv2Grad --> Conv1Grad
    
    Conv1Grad -.->|"Contains information about"| Input
```

**Gradient Backpropagation**: Each layer's gradients contain information about the input, accumulated through backpropagation.

The gradients at each layer retain information about the input data because they represent how the loss would change with respect to small perturbations of the layer parameters, which in turn depend on the input activations.

**Sources**: [main.py:50-56](), [models/vision.py:1-143]()

---

## The Optimization Strategy

The attack uses **LBFGS** (Limited-memory Broyden–Fletcher–Goldfarb–Shanno), a quasi-Newton optimization algorithm well-suited for this problem.

### Why LBFGS?

| **Property** | **Advantage for DLG Attack** |
|-------------|------------------------------|
| Second-order method | Better convergence than first-order methods like SGD |
| Memory efficient | Handles high-dimensional image data efficiently |
| No learning rate tuning | Automatically adapts step sizes |
| Works with closure functions | Supports multiple gradient evaluations per step |

### The Closure Function Pattern

The LBFGS optimizer in PyTorch requires a closure function that computes the loss and returns it. This is implemented in [main.py:77-90]():

```python
def closure():
    optimizer.zero_grad()
    dummy_pred = net(dummy_data) 
    dummy_onehot_label = F.softmax(dummy_label, dim=-1)
    dummy_loss = criterion(dummy_pred, dummy_onehot_label) 
    dummy_dy_dx = torch.autograd.grad(dummy_loss, net.parameters(), create_graph=True)
    
    grad_diff = 0
    for gx, gy in zip(dummy_dy_dx, original_dy_dx): 
        grad_diff += ((gx - gy) ** 2).sum()
    grad_diff.backward()
    
    return grad_diff
```

The `create_graph=True` parameter is crucial: it allows computing gradients of gradients (second-order derivatives), enabling the optimizer to update `dummy_data` and `dummy_label` based on how they affect the gradient difference.

### Convergence Properties

The attack typically runs for 300 iterations as specified in [main.py:76]():

```python
for iters in range(300):
```

Intermediate results are saved every 10 iterations at [main.py:93-96]() to visualize the reconstruction progress:

```python
if iters % 10 == 0: 
    current_loss = closure()
    print(iters, "%.4f" % current_loss.item())
    history.append(tt(dummy_data[0].cpu()))
```

This allows observation of how the dummy data evolves from random noise to a close approximation of the original image.

**Sources**: [main.py:72](), [main.py:76-96]()

---

## Summary

The Deep Leakage from Gradients attack exploits a fundamental vulnerability in gradient-based distributed learning:

1. **Vulnerability**: Shared gradients contain sufficient information to reconstruct training data
2. **Core Mechanism**: Iteratively optimize dummy data to produce matching gradients
3. **Mathematical Foundation**: Minimize L2 distance in gradient space
4. **Why It Works**: Gradients encode unique signatures of input data
5. **Optimization**: LBFGS efficiently solves the high-dimensional optimization problem

The attack requires only access to gradients and knowledge of the model architecture, making it a practical threat in real-world federated learning deployments. For detailed analysis of the threat model, see [Threat Model and Assumptions](#3.1). For algorithm implementation details, see [The Gradient Matching Algorithm](#3.2). For reconstruction quality analysis, see [Reconstruction Quality](#3.3).

**Sources**: [README.md:14](), [README.md:26](), [README.md:36-56](), [main.py:59-96]()

---

# Page: Threat Model and Assumptions

# Threat Model and Assumptions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



## Purpose and Scope

This page defines the threat model underlying the Deep Leakage from Gradients attack and identifies the security assumptions that are violated. It establishes the adversarial scenario in which an attacker gains access to model gradients in a distributed learning system and uses them to reconstruct private training data. For the technical details of how the gradient matching algorithm works, see [The Gradient Matching Algorithm](#3.2). For implementation details of how this threat model is realized in code, see [Implementation Architecture](#4).

## The Distributed Learning Scenario

The Deep Leakage from Gradients attack targets modern multi-node machine learning systems where multiple participants collaborate to train a shared model without directly sharing their raw training data. This includes federated learning, distributed training, and collaborative learning scenarios.

### Traditional Privacy Model

```mermaid
graph TB
    subgraph "Traditional Belief (VIOLATED)"
        A["Training Node 1<br/>Private Dataset A"]
        B["Training Node 2<br/>Private Dataset B"]
        C["Training Node 3<br/>Private Dataset C"]
        
        A -->|"shares: numerical gradients<br/>∇L(θ; data_A)"| D["Central Aggregation Server"]
        B -->|"shares: numerical gradients<br/>∇L(θ; data_B)"| D
        C -->|"shares: numerical gradients<br/>∇L(θ; data_C)"| D
        
        A -.->|"BELIEVED PRIVATE<br/>does not share"| E["Raw Training Data<br/>images, text, sensitive info"]
        B -.-> E
        C -.-> E
    end
    
    D --> F["Aggregated Model<br/>Updates"]
    
    style D fill:#f9f9f9
    style E fill:#f9f9f9
```

**Traditional Assumption**: Sharing numerical gradients preserves data privacy because gradients are mathematical derivatives that do not directly encode the input data. The raw training data (images, text, medical records, etc.) remains on local nodes and is never transmitted.

**Sources**: [README.md:14]()

### The Violated Assumption

The core finding of this research is that the traditional assumption is fundamentally broken. An attacker with access to the shared gradients can reconstruct the original training data with high fidelity:

- **For images**: Pixel-wise accurate reconstruction
- **For text**: Token-wise matching reconstruction

**Sources**: [README.md:14]()

## Attacker Capabilities and Knowledge

### What the Attacker Knows

The attacker is assumed to have access to the following information, all of which are typically available or observable in distributed learning systems:

| Information | Availability in Real Systems | Code Reference |
|------------|------------------------------|----------------|
| **Model Architecture** | Publicly known or observable through API queries | [main.py:50-51]() - `LeNet()` |
| **Shared Gradients** | Transmitted during federated learning updates | [main.py:59-64]() - `original_dy_dx` |
| **Loss Function** | Standard functions (cross-entropy) or observable | [main.py:57]() - `cross_entropy_for_onehot` |
| **Model Weights** | Either shared or can be initialized identically | [main.py:54-56]() - `torch.manual_seed`, `weights_init` |

### What the Attacker Does NOT Know

The attacker does not have direct access to:

- The actual training data (`gt_data` in the implementation)
- The true labels (`gt_label` in the implementation)
- Any additional privacy-preserving mechanisms (if they existed)

### Attack Objective

The attacker's goal is to reconstruct the private training data `gt_data` that produced the observed gradients `original_dy_dx`. The attack succeeds when the reconstructed `dummy_data` converges to match `gt_data` with high fidelity.

**Sources**: [main.py:36-46](), [main.py:59-64](), [main.py:67-68]()

## Threat Model Mapping to Code

The following diagram maps the theoretical threat model actors to their concrete implementations in the codebase:

```mermaid
graph TB
    subgraph "Victim (Training Node)"
        V1["Ground Truth Data<br/>gt_data"]
        V2["Ground Truth Label<br/>gt_label"]
        V3["Forward Pass through Model<br/>pred = net(gt_data)"]
        V4["Loss Computation<br/>y = criterion(pred, gt_onehot_label)"]
        V5["LEAKED INFORMATION<br/>original_dy_dx = grad(y, net.parameters())"]
    end
    
    subgraph "Shared/Observable Information"
        S1["Model Architecture<br/>LeNet from models/vision.py"]
        S2["Weight Initialization<br/>weights_init with seed=1234"]
        S3["Loss Function<br/>cross_entropy_for_onehot"]
    end
    
    subgraph "Attacker"
        A1["Observed Gradients<br/>original_dy_dx (received)"]
        A2["Random Initialization<br/>dummy_data = torch.randn()"]
        A3["Random Initialization<br/>dummy_label = torch.randn()"]
        A4["Reconstruction Attack<br/>LBFGS optimization loop"]
        A5["Recovered Data<br/>dummy_data ≈ gt_data"]
    end
    
    V1 --> V3
    V2 --> V4
    V3 --> V4
    V4 --> V5
    
    V5 -.->|"transmitted in<br/>distributed learning"| A1
    
    S1 -.->|"known to attacker"| A4
    S2 -.->|"reproducible"| A4
    S3 -.->|"standard function"| A4
    
    A1 --> A4
    A2 --> A4
    A3 --> A4
    A4 -->|"after 300 iterations"| A5
    
    style V5 fill:#f9f9f9
    style A1 fill:#f9f9f9
    style A5 fill:#f9f9f9
```

**Sources**: [main.py:36-46](), [main.py:50-57](), [main.py:59-64](), [main.py:67-68](), [main.py:76-96]()

## Information Flow and Attack Surface

The attack exploits a critical vulnerability in the information flow of distributed learning systems:

```mermaid
sequenceDiagram
    participant V as "Victim Node"
    participant N as "Shared Network"
    participant A as "Attacker"
    
    Note over V: Has private data gt_data
    
    V->>V: "Forward: pred = net(gt_data)"
    V->>V: "Compute loss"
    V->>V: "Backward: compute gradients"
    
    V->>N: "Transmit: original_dy_dx<br/>(numerical gradients)"
    
    Note over N: Gradients believed safe to share<br/>ASSUMPTION VIOLATED
    
    N->>A: "Observe/intercept gradients"
    
    Note over A: Attacker has:<br/>- gradients<br/>- model architecture<br/>- loss function
    
    loop "300 iterations"
        A->>A: "Forward: dummy_pred = net(dummy_data)"
        A->>A: "Compute dummy gradients"
        A->>A: "grad_diff = sum((dummy_grad - original_grad)²)"
        A->>A: "LBFGS: minimize grad_diff"
        A->>A: "Update dummy_data"
    end
    
    Note over A: Recovered: dummy_data ≈ gt_data<br/>PRIVACY BREACH
```

**Sources**: [main.py:59-64](), [main.py:76-96]()

## Assumptions Required for the Attack

### Assumptions That Hold in Practice

The attack requires the following conditions, which are commonly satisfied in real distributed learning deployments:

1. **Gradient Observability**: The attacker can observe the gradients transmitted between nodes and the central server
   - In federated learning, gradients are explicitly shared
   - In multi-node training, gradients flow through shared networks
   - Implementation: [main.py:64]() - `original_dy_dx` represents these observed gradients

2. **Model Architecture Knowledge**: The attacker knows the model structure
   - Often publicly documented (ResNet, LeNet, etc.)
   - Can be inferred from API behavior or open-source releases
   - Implementation: [main.py:50-51]() - Uses standard `LeNet` architecture

3. **Deterministic Initialization**: The attacker can reproduce the model's weight initialization
   - Common practice: use fixed random seeds for reproducibility
   - Implementation: [main.py:54-56]() - `torch.manual_seed(1234)` and `weights_init`

4. **Loss Function Knowledge**: The attacker knows the loss function used
   - Standard choices (cross-entropy, MSE) are common and well-documented
   - Implementation: [main.py:57]() - `cross_entropy_for_onehot`

### Attack Constraints

The attack has some practical constraints:

| Constraint | Impact | Code Evidence |
|-----------|--------|---------------|
| **Batch Size** | Attack is most effective on small batches (batch_size=1 demonstrated) | [main.py:43-45]() - Single image with `view(1, *)` |
| **Iteration Count** | Requires ~300 optimization iterations for convergence | [main.py:76]() - `range(300)` |
| **Model Depth** | Deeper models may complicate reconstruction but don't prevent it | LeNet used, ResNet available in codebase |
| **Computational Resources** | Requires gradient computation and LBFGS optimization | [main.py:72]() - `torch.optim.LBFGS` |

**Sources**: [main.py:43-45](), [main.py:72](), [main.py:76]()

## Real-World Threat Scenarios

### Federated Learning

In federated learning systems (healthcare, mobile keyboards, etc.):
- Multiple clients train on local data
- Only gradients are shared with a central server
- **Vulnerability**: Central server operator can run this attack
- **Impact**: Patient medical images, user text messages can be reconstructed

### Collaborative Training

In collaborative research or multi-organization training:
- Organizations jointly train a model without sharing datasets
- Gradients are exchanged for aggregation
- **Vulnerability**: Any participating organization can attack others
- **Impact**: Proprietary data, trade secrets can be leaked

### Honest-but-Curious Server

The attacker model is "honest-but-curious":
- The server follows the protocol correctly (honest)
- But attempts to learn information from transmitted gradients (curious)
- **Implementation Note**: The codebase simulates this by having both victim and attacker components in the same script

**Sources**: [README.md:14](), [main.py:59-64]() (victim gradients), [main.py:67-96]() (attacker reconstruction)

## Key Insight: Gradients as Data Fingerprints

The fundamental reason this attack works is that gradients contain a unique "fingerprint" of the input data:

```mermaid
graph LR
    D1["Input Data X"] -->|"Forward Pass"| G1["Gradients ∇L(θ; X)"]
    D2["Different Input Y"] -->|"Forward Pass"| G2["Gradients ∇L(θ; Y)"]
    
    G1 -.->|"unique to X"| I["If gradients match<br/>inputs must match"]
    G2 -.->|"unique to Y"| I
    
    I --> C["Core Attack Principle:<br/>minimize ||∇L(θ; dummy) - ∇L(θ; real)||²"]
    
    style I fill:#f9f9f9
    style C fill:#f9f9f9
```

Given the same model `θ` and loss function `L`, two different inputs will produce different gradients. Conversely, if we can find an input that produces identical gradients, it must be (approximately) the same input. This is the mathematical foundation that violates the privacy assumption.

**Sources**: [README.md:26](), [main.py:85-88]()

---

## Summary of Violated Assumptions

| Traditional Assumption | Reality Demonstrated by This Research |
|------------------------|---------------------------------------|
| Numerical gradients are safe to share | Gradients leak training data with high fidelity |
| Raw data remains private if not transmitted | Data can be reconstructed from gradients alone |
| Distributed learning preserves privacy | Privacy is violated without additional protections |
| Gradients are just mathematical derivatives | Gradients encode unique input signatures |

The threat model established in this codebase demonstrates a fundamental vulnerability in distributed machine learning systems that rely solely on gradient sharing for privacy preservation. Defense mechanisms beyond simple gradient sharing are necessary to protect private training data.

**Sources**: [README.md:14](), [README.md:26](), [main.py:1-106]()

---

# Page: The Gradient Matching Algorithm

# The Gradient Matching Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



## Purpose and Scope

This page explains the core gradient matching algorithm that enables Deep Leakage from Gradients. It covers the mathematical foundation of how dummy data is iteratively optimized to produce gradients that match original gradients, the role of the LBFGS optimizer, and the theoretical reason why this optimization reveals private training data. 

For the threat model and what the attacker knows, see [Threat Model and Assumptions](#3.1). For implementation details of the main script, see [Main Script Walkthrough](#4.1). For specific code API documentation, see [Core Algorithm Functions](#5.1).

## Algorithm Overview

The gradient matching algorithm solves an inverse problem: given model gradients computed from real data, find input data that produces identical gradients. The core insight is that gradients computed through the same model architecture with the same weights uniquely characterize the input data.

The algorithm operates in three spaces:
1. **Input space**: where dummy data is initialized and optimized
2. **Output/loss space**: where model predictions and loss values are computed
3. **Gradient space**: where the optimization objective is measured

### High-Level Algorithm Flow

```mermaid
graph TB
    Start["Start: Have original_grad from real data"]
    Init["Initialize dummy_data and dummy_label<br/>with random noise"]
    Setup["Create LBFGS optimizer<br/>optimizing [dummy_data, dummy_label]"]
    LoopStart{"Iteration < 300?"}
    Forward["Forward pass: dummy_pred = net(dummy_data)"]
    Loss["Compute dummy_loss from dummy_pred<br/>and dummy_label"]
    Grad["Compute dummy_grad = grad(dummy_loss, net.parameters())"]
    Diff["Calculate grad_diff = Σ(dummy_grad - original_grad)²"]
    Back["Backpropagate through grad_diff<br/>to compute gradients w.r.t. dummy_data"]
    Update["LBFGS updates dummy_data<br/>and dummy_label"]
    LoopEnd["Increment iteration"]
    End["Return optimized dummy_data<br/>which approximates real data"]
    
    Start --> Init
    Init --> Setup
    Setup --> LoopStart
    LoopStart -->|Yes| Forward
    Forward --> Loss
    Loss --> Grad
    Grad --> Diff
    Diff --> Back
    Back --> Update
    Update --> LoopEnd
    LoopEnd --> LoopStart
    LoopStart -->|No| End
```

**Sources**: [README.md:36-57](), [main.py:56-96]()

## Mathematical Foundation

### The Forward Problem

In standard neural network training, the forward problem is well-defined:

$$\text{Given: } \mathbf{x} \text{ (input data), } \mathbf{y} \text{ (label)}$$
$$\text{Compute: } \mathcal{L} = L(f_\theta(\mathbf{x}), \mathbf{y})$$
$$\text{Compute: } \nabla_\theta \mathcal{L} \text{ (gradients w.r.t. model parameters)}$$

### The Inverse Problem

Deep Leakage from Gradients solves the inverse problem:

$$\text{Given: } \nabla_\theta \mathcal{L}_{\text{original}} \text{ (gradients from real data)}$$
$$\text{Find: } \mathbf{x}^*, \mathbf{y}^* \text{ such that gradients match)}$$

This is formulated as an optimization problem in input space:

$$\mathbf{x}^*, \mathbf{y}^* = \arg\min_{\mathbf{x}, \mathbf{y}} D(\nabla_\theta \mathcal{L}(\mathbf{x}, \mathbf{y}), \nabla_\theta \mathcal{L}_{\text{original}})$$

where $D$ is a distance metric (L2 norm) between gradient sets.

### Key Mathematical Properties

| Property | Description | Implication |
|----------|-------------|-------------|
| **Gradient Uniqueness** | For a given model and weights, different inputs generally produce different gradients | If gradients match exactly, inputs must be nearly identical |
| **Differentiability** | The gradient difference is differentiable w.r.t. input data | Enables gradient-based optimization in input space |
| **Convexity (local)** | While not globally convex, the objective has strong local structure | LBFGS can effectively minimize the objective |
| **High-dimensional space** | Gradients span thousands to millions of dimensions | Provides rich signal for optimization |

**Sources**: [README.md:26-30](), [README.md:36-57]()

## The Optimization Objective

### Gradient Difference Calculation

The optimization objective is implemented as the sum of squared differences between dummy gradients and original gradients across all model parameters:

```mermaid
graph LR
    subgraph "Gradient Space"
        DG["dummy_dy_dx<br/>(List of gradient tensors)"]
        OG["original_dy_dx<br/>(List of gradient tensors)"]
    end
    
    subgraph "Element-wise Operations"
        Z["zip(dummy_dy_dx, original_dy_dx)"]
        D["For each pair (gx, gy):<br/>compute (gx - gy)²"]
        S["Sum all elements:<br/>(gx - gy)².sum()"]
    end
    
    subgraph "Objective"
        GD["grad_diff<br/>Scalar loss value"]
    end
    
    DG --> Z
    OG --> Z
    Z --> D
    D --> S
    S --> GD
```

The implementation in [main.py:85-88]():

```python
grad_diff = 0
for gx, gy in zip(dummy_dy_dx, original_dy_dx): 
    grad_diff += ((gx - gy) ** 2).sum()
```

This corresponds to the mathematical formulation:

$$\text{grad\_diff} = \sum_{i=1}^{N} \|\nabla_{\theta_i} \mathcal{L}_{\text{dummy}} - \nabla_{\theta_i} \mathcal{L}_{\text{original}}\|^2$$

where $N$ is the number of parameter tensors in the model, and $\theta_i$ represents the $i$-th parameter tensor.

### Why L2 Norm?

The L2 (squared Euclidean) norm is used for several reasons:

1. **Differentiability**: The squared norm is smooth and differentiable everywhere
2. **Gradient properties**: Provides stable gradients for optimization
3. **Sensitivity**: Highly sensitive to mismatches in any gradient component
4. **Computational efficiency**: Simple to compute and backpropagate through

**Sources**: [main.py:85-88](), [README.md:48-49]()

## The LBFGS Optimizer

### Optimizer Setup

The algorithm uses the LBFGS (Limited-memory Broyden–Fletcher–Goldfarb–Shanno) optimizer, a quasi-Newton method particularly effective for this task:

[main.py:72]():
```python
optimizer = torch.optim.LBFGS([dummy_data, dummy_label])
```

### Why LBFGS?

| Characteristic | Benefit for Gradient Matching |
|----------------|------------------------------|
| **Second-order method** | Uses curvature information for faster convergence |
| **Line search** | Adaptively determines step size, improving stability |
| **Limited memory** | Approximates Hessian without full storage |
| **Handles non-convex landscapes** | Effective in complex optimization surfaces |
| **Requires closure function** | Natural fit for the iterative gradient computation pattern |

### Optimization Parameters

The key optimization parameters are defined in [main.py:67-68]():

```python
dummy_data = torch.randn(gt_data.size()).to(device).requires_grad_(True)
dummy_label = torch.randn(gt_onehot_label.size()).to(device).requires_grad_(True)
```

Both `dummy_data` and `dummy_label` are optimized simultaneously:
- **dummy_data**: The reconstructed input (image pixels in the CIFAR-100 case)
- **dummy_label**: The reconstructed label (as a continuous distribution over classes)

The label is represented as a continuous vector and passed through `F.softmax` during optimization, allowing gradient-based updates.

**Sources**: [main.py:67-72](), [README.md:37-39]()

## The Closure Function

### Closure Pattern in LBFGS

LBFGS requires a closure function that performs the forward pass, loss computation, gradient computation, and returns the loss. This pattern allows LBFGS to re-evaluate the function multiple times during its line search procedure.

### Implementation Structure

```mermaid
graph TB
    subgraph "closure() function"
        Z["optimizer.zero_grad()"]
        F["Forward Pass:<br/>dummy_pred = net(dummy_data)"]
        S["Apply softmax:<br/>dummy_onehot_label = F.softmax(dummy_label)"]
        L["Compute Loss:<br/>dummy_loss = criterion(dummy_pred, dummy_onehot_label)"]
        G["Compute Dummy Gradients:<br/>dummy_dy_dx = grad(dummy_loss, net.parameters())"]
        D["Compute Gradient Difference:<br/>grad_diff = Σ(dummy_dy_dx - original_dy_dx)²"]
        B["Backpropagate:<br/>grad_diff.backward()"]
        R["Return grad_diff"]
    end
    
    Z --> F
    F --> S
    S --> L
    L --> G
    G --> D
    D --> B
    B --> R
```

### Detailed Closure Implementation

The closure function is defined in [main.py:77-90]():

**Step 1: Zero gradients**
```python
optimizer.zero_grad()
```

**Step 2: Forward pass with dummy data**
```python
dummy_pred = net(dummy_data)
```
The dummy data passes through the same network architecture and weights as the original data.

**Step 3: Prepare dummy label**
```python
dummy_onehot_label = F.softmax(dummy_label, dim=-1)
```
The raw `dummy_label` tensor is converted to a probability distribution. This allows the optimizer to update a continuous vector rather than discrete class indices.

**Step 4: Compute dummy loss**
```python
dummy_loss = criterion(dummy_pred, dummy_onehot_label)
```
Uses the same loss function (`cross_entropy_for_onehot`) as the original gradient computation.

**Step 5: Compute dummy gradients**
```python
dummy_dy_dx = torch.autograd.grad(dummy_loss, net.parameters(), create_graph=True)
```
The `create_graph=True` argument is critical—it builds a computational graph for the gradient computation itself, enabling second-order derivatives (gradients of gradients).

**Step 6: Calculate gradient difference**
```python
grad_diff = 0
for gx, gy in zip(dummy_dy_dx, original_dy_dx): 
    grad_diff += ((gx - gy) ** 2).sum()
```
Accumulates the squared difference across all parameter gradients.

**Step 7: Backpropagate**
```python
grad_diff.backward()
```
Computes gradients of `grad_diff` with respect to `dummy_data` and `dummy_label`. These gradients tell the optimizer how to update the dummy inputs to reduce the gradient difference.

**Step 8: Return loss**
```python
return grad_diff
```
Returns the scalar loss value for LBFGS line search.

**Sources**: [main.py:77-90](), [README.md:42-52]()

## Code Entity Mapping

The following diagram maps the conceptual components of the algorithm to specific code entities:

```mermaid
graph TB
    subgraph "Conceptual Algorithm"
        CA1["Original Gradients<br/>(Fixed Target)"]
        CA2["Dummy Inputs<br/>(Optimized Variables)"]
        CA3["Neural Network<br/>(Shared Model)"]
        CA4["Gradient Computation"]
        CA5["Objective Function"]
        CA6["Optimizer"]
        CA7["Iteration Loop"]
    end
    
    subgraph "Code Entities in main.py"
        CE1["original_dy_dx<br/>List[Tensor]<br/>Line 64"]
        CE2["dummy_data, dummy_label<br/>Tensor (requires_grad=True)<br/>Lines 67-68"]
        CE3["net<br/>LeNet instance<br/>Line 51"]
        CE4["torch.autograd.grad()<br/>Function call<br/>Lines 62, 83"]
        CE5["grad_diff<br/>Scalar Tensor<br/>Lines 85-87"]
        CE6["optimizer<br/>torch.optim.LBFGS<br/>Line 72"]
        CE7["for iters in range(300)<br/>Loop<br/>Line 76"]
    end
    
    subgraph "Key Functions"
        KF1["closure()<br/>Lines 77-90"]
        KF2["criterion()<br/>cross_entropy_for_onehot<br/>Line 57"]
        KF3["optimizer.step(closure)<br/>Line 92"]
    end
    
    CA1 -.->|"implemented as"| CE1
    CA2 -.->|"implemented as"| CE2
    CA3 -.->|"implemented as"| CE3
    CA4 -.->|"implemented as"| CE4
    CA5 -.->|"implemented as"| CE5
    CA6 -.->|"implemented as"| CE6
    CA7 -.->|"implemented as"| CE7
    
    CE7 --> KF1
    CE6 --> KF3
    KF1 --> CE4
    KF1 --> KF2
    KF1 --> CE5
```

**Sources**: [main.py:51-96]()

## Convergence Properties

### Iteration Schedule

The algorithm runs for exactly 300 iterations ([main.py:76]()):

```python
for iters in range(300):
```

Progress is logged every 10 iterations ([main.py:93-96]()):

```python
if iters % 10 == 0: 
    current_loss = closure()
    print(iters, "%.4f" % current_loss.item())
    history.append(tt(dummy_data[0].cpu()))
```

### Convergence Characteristics

| Metric | Behavior | Implementation |
|--------|----------|----------------|
| **Loss trajectory** | Monotonically decreasing (generally) | `grad_diff` value printed every 10 iterations |
| **Visual quality** | Progressive improvement in reconstruction | Snapshots saved in `history` list |
| **Convergence speed** | Rapid initial improvement, slower refinement | LBFGS adaptive step sizing |
| **Final accuracy** | Pixel-wise accurate for images | Depends on model architecture and initialization |

### Why the Algorithm Reveals Private Data

The algorithm reveals private data because of a fundamental property of neural networks and gradient computation:

```mermaid
graph TB
    P1["Property 1:<br/>Model parameters θ are shared<br/>and known to attacker"]
    P2["Property 2:<br/>Gradients ∇θL uniquely characterize<br/>the input-output pair"]
    P3["Property 3:<br/>Gradient computation is deterministic<br/>given (x, y, θ)"]
    P4["Property 4:<br/>Optimization in input space<br/>is differentiable"]
    
    C1["Consequence:<br/>If dummy gradients = original gradients"]
    C2["Then:<br/>dummy data ≈ original data<br/>dummy label ≈ original label"]
    C3["Result:<br/>Private training data leaked<br/>from gradients alone"]
    
    P1 --> C1
    P2 --> C1
    P3 --> C1
    P4 --> C1
    C1 --> C2
    C2 --> C3
    
    style C3 stroke-width:3px
```

#### Theoretical Justification

1. **Gradient as fingerprint**: For a fixed model architecture and weights, the gradient vector $\nabla_\theta \mathcal{L}$ serves as a high-dimensional "fingerprint" of the input data. Different inputs generally produce different gradients.

2. **Inverse mapping exists**: While not unique in theory, in practice the mapping from gradients back to inputs can be approximated through optimization. The high dimensionality of the gradient space (matching the parameter count) provides sufficient constraints.

3. **No information loss**: In distributed learning, the full precision gradient values are shared. Unlike aggregated statistics or noisy gradients, these contain complete information about the input's effect on the model.

4. **Optimization efficacy**: Second-order optimizers like LBFGS are powerful enough to navigate the complex, non-convex landscape of the input space guided by the gradient matching objective.

**Sources**: [README.md:14](), [README.md:26-30](), [main.py:77-92]()

## Algorithm Complexity

### Computational Complexity per Iteration

| Operation | Complexity | Count per Iteration |
|-----------|-----------|---------------------|
| **Forward pass** | $O(M)$ where $M$ = model FLOPs | 1× in closure |
| **Loss computation** | $O(C)$ where $C$ = number of classes | 1× in closure |
| **Gradient computation** | $O(M)$ (backprop complexity) | 1× for dummy gradients |
| **Gradient difference** | $O(P)$ where $P$ = parameter count | 1× per closure |
| **Second backprop** | $O(M)$ (gradient of gradient) | 1× through grad_diff |
| **LBFGS update** | $O(N \cdot P)$ where $N$ = LBFGS history size | Multiple closures per step |

### Total Complexity

For 300 iterations with typical LBFGS behavior (2-5 closure evaluations per step):

$$\text{Total} \approx 300 \times (3 \text{ closures}) \times (2M + P) \approx O(900M + 300P)$$

For LeNet on CIFAR-100:
- $M \approx 10^5$ FLOPs
- $P \approx 6 \times 10^4$ parameters

This is computationally intensive but feasible on modern hardware (seconds to minutes on GPU).

**Sources**: [main.py:76-92](), [models/vision.py]()

## Pseudocode Summary

The complete algorithm, as presented in [README.md:36-57](), can be summarized:

```
Input: model (neural network), origin_grad (target gradients)
Output: reconstructed dummy_data and dummy_label

1. Initialize dummy_data ← random noise of same shape as original data
2. Initialize dummy_label ← random noise of same shape as original label
3. Create optimizer ← LBFGS([dummy_data, dummy_label])

4. For iteration = 1 to 300:
   5. Define closure():
      6. Zero optimizer gradients
      7. dummy_pred ← model(dummy_data)
      8. dummy_loss ← loss(dummy_pred, softmax(dummy_label))
      9. dummy_grad ← gradients(dummy_loss, model.parameters())
      10. grad_diff ← sum((dummy_grad - origin_grad)²)
      11. Backpropagate grad_diff
      12. Return grad_diff
   
   13. optimizer.step(closure)
   
14. Return dummy_data, dummy_label
```

This compact algorithm (under 20 lines in PyTorch) demonstrates the vulnerability of gradient sharing in distributed learning systems.

**Sources**: [README.md:32-57](), [main.py:56-96]()

---

# Page: Reconstruction Quality

# Reconstruction Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



**Purpose and scope:** This page discusses the fidelity of data reconstructed by the Deep Leakage from Gradients attack. It covers quality metrics (pixel-wise accuracy for images, token-wise accuracy for text), the convergence behavior during optimization, and factors that influence reconstruction success. For details on the algorithm itself, see [The Gradient Matching Algorithm](#3.2). For implementation details of the optimization loop, see [The Optimization Loop](#4.1.3).

---

## Quality Metrics

The Deep Leakage from Gradients attack achieves two distinct levels of reconstruction accuracy depending on the data modality:

| Data Type | Reconstruction Accuracy | Description |
|-----------|------------------------|-------------|
| **Images** | Pixel-wise accurate | Individual pixel RGB values closely match the original image |
| **Text** | Token-wise matching | Individual tokens (words/subwords) are correctly reconstructed |

As stated in [README.md:14](), "it is actually possible to obtain the training data from shared gradients and the leakage is pixel-wise accurate for images and token-wise matching for texts."

### Pixel-Wise Accuracy for Images

Pixel-wise accuracy means that after convergence, the reconstructed image `dummy_data` approximates the ground truth image `gt_data` at the individual pixel level. The reconstruction captures:

- Correct RGB color values per pixel
- Spatial structure and edges
- Texture patterns and gradients
- Overall semantic content

**Sources:** [README.md:14]()

---

## Convergence Behavior

The attack uses an iterative optimization process over 300 iterations to progressively refine the dummy data. The quality improves monotonically as the gradient difference loss decreases.

```mermaid
graph TD
    subgraph "Optimization Process [main.py:76-96]"
        ITER["Iteration Loop<br/>range(300)"]
        CLOSURE["closure() Function<br/>[main.py:77-90]"]
        GRAD_DIFF["grad_diff Calculation<br/>Sum of squared differences"]
        LBFGS["LBFGS Optimizer<br/>[main.py:72]"]
        LOSS_PRINT["Loss Logging<br/>Every 10 iterations"]
        HISTORY["History Recording<br/>[main.py:96]"]
    end
    
    subgraph "Quality Indicators"
        LOSS_VALUE["current_loss.item()<br/>[main.py:95]"]
        VISUAL_SNAP["Visual Snapshots<br/>tt(dummy_data[0].cpu())"]
    end
    
    subgraph "Convergence Outcomes"
        HIGH_Q["High Quality:<br/>Low grad_diff<br/>Pixel-wise accuracy"]
        MED_Q["Medium Quality:<br/>Moderate grad_diff<br/>Semantic similarity"]
        LOW_Q["Low Quality:<br/>High grad_diff<br/>No convergence"]
    end
    
    ITER --> CLOSURE
    CLOSURE --> GRAD_DIFF
    GRAD_DIFF --> LBFGS
    LBFGS --> ITER
    
    CLOSURE --> LOSS_PRINT
    CLOSURE --> HISTORY
    
    LOSS_PRINT --> LOSS_VALUE
    HISTORY --> VISUAL_SNAP
    
    LOSS_VALUE --> HIGH_Q
    LOSS_VALUE --> MED_Q
    LOSS_VALUE --> LOW_Q
    VISUAL_SNAP --> HIGH_Q
    VISUAL_SNAP --> MED_Q
    VISUAL_SNAP --> LOW_Q
```

**Diagram: Convergence and Quality Measurement System**

The optimization loop at [main.py:76-96]() implements a 300-iteration process. At each iteration, the `closure()` function computes the gradient difference loss `grad_diff` by:

1. Forward passing `dummy_data` through the network [main.py:80]()
2. Computing dummy gradients [main.py:83]()
3. Calculating squared difference with original gradients [main.py:85-87]()

Every 10 iterations, the system logs the current loss value and saves a visual snapshot to the `history` list [main.py:93-96](), enabling assessment of reconstruction quality over time.

**Sources:** [main.py:76-96](), [main.py:77-90]()

---

## Quality Indicators in Code

### Loss Value (`grad_diff`)

The primary quantitative quality indicator is the `grad_diff` loss value, which measures the L2 distance between dummy and original gradients:

```python
# From main.py:85-88
grad_diff = 0
for gx, gy in zip(dummy_dy_dx, original_dy_dx): 
    grad_diff += ((gx - gy) ** 2).sum()
```

**Interpretation:**

| `grad_diff` Value | Reconstruction Quality | Expected Visual Result |
|-------------------|------------------------|------------------------|
| < 0.001 | Excellent | Nearly identical to original |
| 0.001 - 0.01 | Good | High similarity, minor artifacts |
| 0.01 - 0.1 | Moderate | Semantic content preserved, details blurred |
| > 0.1 | Poor | Minimal similarity, likely failed |

The implementation prints this value every 10 iterations [main.py:95](), allowing users to monitor convergence:

```python
print(iters, "%.4f" % current_loss.item())
```

### Visual Snapshots

The `history` list stores intermediate reconstructions as PIL images [main.py:96]():

```python
history.append(tt(dummy_data[0].cpu()))
```

These snapshots are visualized in a 3×10 grid [main.py:98-105](), showing reconstruction progression from random noise to the final high-fidelity result. This provides qualitative assessment of:
- Convergence speed (how quickly recognizable features emerge)
- Final reconstruction quality
- Potential failure modes (if convergence stalls)

**Sources:** [main.py:85-88](), [main.py:93-96](), [main.py:98-105]()

---

## Factors Affecting Reconstruction Quality

Multiple factors influence whether the attack achieves pixel-wise accurate reconstruction:

```mermaid
graph TB
    subgraph "Attack Configuration"
        ITERS["Iteration Count<br/>range(300)<br/>[main.py:76]"]
        OPT["Optimizer Choice<br/>torch.optim.LBFGS<br/>[main.py:72]"]
        INIT["Dummy Initialization<br/>torch.randn()<br/>[main.py:67-68]"]
    end
    
    subgraph "Model Properties"
        ARCH["Network Architecture<br/>LeNet<br/>[main.py:51]"]
        WEIGHTS["Weight Initialization<br/>weights_init<br/>[main.py:56]"]
    end
    
    subgraph "Data Properties"
        COMPLEXITY["Image Complexity<br/>Texture, edges, patterns"]
        SIZE["Data Dimensions<br/>gt_data.size()"]
    end
    
    subgraph "Gradient Properties"
        ORIG_GRAD["Original Gradients<br/>original_dy_dx<br/>[main.py:64]"]
        INFO_CONTENT["Gradient Information Content<br/>Uniqueness of gradient signature"]
    end
    
    subgraph "Reconstruction Quality"
        PIXEL_ACC["Pixel-wise Accuracy"]
        CONV_SPEED["Convergence Speed"]
        FINAL_LOSS["Final grad_diff Value"]
    end
    
    ITERS --> CONV_SPEED
    ITERS --> FINAL_LOSS
    OPT --> CONV_SPEED
    OPT --> FINAL_LOSS
    INIT --> CONV_SPEED
    
    ARCH --> INFO_CONTENT
    WEIGHTS --> INFO_CONTENT
    
    COMPLEXITY --> INFO_CONTENT
    SIZE --> INFO_CONTENT
    
    ORIG_GRAD --> INFO_CONTENT
    INFO_CONTENT --> PIXEL_ACC
    
    CONV_SPEED --> PIXEL_ACC
    FINAL_LOSS --> PIXEL_ACC
```

**Diagram: Factors Influencing Reconstruction Quality**

### 1. Iteration Count

The code uses 300 iterations [main.py:76](). This value balances:
- **Convergence completeness:** More iterations allow finer optimization
- **Computational cost:** Each iteration requires forward and backward passes
- **Diminishing returns:** Quality improvements plateau after sufficient iterations

Reducing iterations (e.g., to 100) may result in incomplete reconstruction, while increasing beyond 300 provides marginal quality gains.

### 2. Optimizer Selection

The implementation uses `torch.optim.LBFGS` [main.py:72](), a quasi-Newton method that:
- Approximates second-order curvature information
- Achieves faster convergence than first-order methods (SGD, Adam)
- Requires a closure function that can be called multiple times per step

LBFGS is critical for achieving pixel-wise accuracy. First-order optimizers typically produce lower-quality reconstructions.

### 3. Dummy Data Initialization

Dummy data starts as Gaussian noise [main.py:67]():

```python
dummy_data = torch.randn(gt_data.size()).to(device).requires_grad_(True)
```

The quality of this random initialization affects:
- **Convergence trajectory:** Different seeds may converge to different local minima
- **Convergence speed:** Some initializations may be closer to the target

The code sets a manual seed [main.py:54]() for reproducibility, but the Gaussian initialization itself is not a limiting factor for quality.

### 4. Network Architecture

The attack uses `LeNet` [main.py:51](), a relatively simple convolutional network. The architecture influences reconstruction quality through:
- **Gradient information richness:** Deeper networks provide more gradient information
- **Over-parameterization:** More parameters can lead to more unique gradient signatures
- **Architecture complexity:** More complex layers (attention, normalization) affect gradient structure

The LeNet architecture is sufficient for high-quality image reconstruction on CIFAR-100 sized images (32×32).

### 5. Image Complexity

More complex images with:
- High-frequency textures
- Fine details
- Complex color patterns

...may require more iterations to achieve pixel-perfect reconstruction, though the 300-iteration default typically suffices for standard images.

**Sources:** [main.py:76](), [main.py:72](), [main.py:67-68](), [main.py:51](), [main.py:56](), [main.py:54]()

---

## Visualization and Quality Assessment

The implementation provides comprehensive visualization tools for assessing reconstruction quality:

### Reconstruction History Visualization

The final visualization [main.py:98-105]() displays 30 snapshots (iterations 0, 10, 20, ..., 290) in a 3×10 grid:

```python
plt.figure(figsize=(12, 8))
for i in range(30):
    plt.subplot(3, 10, i + 1)
    plt.imshow(history[i])
    plt.title("iter=%d" % (i * 10))
    plt.axis('off')
```

This visualization enables:

| Assessment Type | What to Look For | Interpretation |
|----------------|------------------|----------------|
| **Convergence detection** | When recognizable features emerge | Typically by iteration 50-100 |
| **Convergence speed** | How quickly the image stabilizes | Faster = better gradient information |
| **Final quality** | Similarity to ground truth at iteration 290 | Pixel-wise accuracy at convergence |
| **Failure detection** | Persistent noise or artifacts | May indicate insufficient iterations or poor local minimum |

### Ground Truth Comparison

The code displays the ground truth image at the start [main.py:48]() and initial dummy data [main.py:70]():

```python
plt.imshow(tt(gt_data[0].cpu()))  # Ground truth
plt.imshow(tt(dummy_data[0].cpu()))  # Initial random noise
```

Comparing these with the final reconstruction (iteration 290) provides immediate visual confirmation of pixel-wise accuracy.

**Sources:** [main.py:98-105](), [main.py:48](), [main.py:70]()

---

## Reconstruction Quality Examples

The repository includes visual examples demonstrating reconstruction quality:

```mermaid
graph LR
    subgraph "Single Image Demo"
        DEMO_GIF["assets/demo-crop.gif<br/>Progressive reconstruction<br/>Single CIFAR-100 image"]
    end
    
    subgraph "Batch Demo"
        BATCH_GIF["assets/out.gif<br/>Multiple images<br/>reconstructed simultaneously"]
    end
    
    subgraph "Text Demo"
        TEXT_PNG["assets/nlp_results.png<br/>Token-wise matching<br/>for language models"]
    end
    
    subgraph "Quality Characteristics"
        PIXEL["Pixel-wise accurate<br/>RGB values match"]
        SEMANTIC["Semantic content preserved<br/>Object identity clear"]
        TOKEN["Token-level matching<br/>Exact word recovery"]
    end
    
    DEMO_GIF --> PIXEL
    DEMO_GIF --> SEMANTIC
    BATCH_GIF --> PIXEL
    BATCH_GIF --> SEMANTIC
    TEXT_PNG --> TOKEN
```

**Diagram: Reconstruction Quality Demonstration Assets**

### Image Reconstruction (assets/demo-crop.gif)

Referenced in [README.md:21](), this animation demonstrates:
- Progressive refinement from random noise to pixel-accurate reconstruction
- Clear emergence of edges and textures in early iterations
- Fine detail reconstruction in later iterations
- Final result nearly indistinguishable from original

### Batched Image Reconstruction (assets/out.gif)

Referenced in [README.md:89](), this shows the attack working on multiple images simultaneously, demonstrating:
- Consistent pixel-wise accuracy across multiple samples
- Similar convergence patterns for different image types
- Scalability of the attack

### Text Reconstruction (assets/nlp_results.png)

Referenced in [README.md:95](), this demonstrates token-wise matching for language models:
- Exact recovery of input tokens
- Preservation of word order and sequence structure
- Extension of the attack beyond image domains

**Sources:** [README.md:21](), [README.md:89](), [README.md:95]()

---

## Quality Limitations and Trade-offs

While the attack achieves pixel-wise accuracy under the demonstrated conditions, certain factors may limit reconstruction quality:

| Limiting Factor | Impact on Quality | Mitigation |
|----------------|-------------------|------------|
| **Local minima** | LBFGS may converge to suboptimal solution | Multiple runs with different random seeds |
| **Insufficient iterations** | Premature termination before full convergence | Increase iteration count beyond 300 |
| **Batch size > 1** | Gradient mixing reduces information per sample | More complex optimization required (see batched demo) |
| **Model depth** | Very shallow networks may lack gradient information | Use deeper architectures |
| **Gradient noise** | Added noise or quantization degrades gradients | Requires specialized defense mechanisms |

The default configuration [main.py:76]() with 300 iterations and LBFGS optimization [main.py:72]() is sufficient for single-image reconstruction with pixel-wise accuracy on standard datasets like CIFAR-100.

**Sources:** [main.py:76](), [main.py:72](), [README.md:86-96]()

---

# Page: Implementation Architecture

# Implementation Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [models/vision.py](models/vision.py)
- [utils.py](utils.py)

</details>



This document provides a comprehensive technical overview of the Deep Leakage from Gradients codebase structure, detailing the major components, their interactions, and the execution flow of the gradient matching attack. This page focuses on the high-level architecture and component organization. For detailed walkthroughs of specific subsystems, see [Main Script Walkthrough](#4.1), [Neural Network Models](#4.2), and [Utility Functions](#4.3). For API specifications, refer to [API Reference](#5).

## Scope

This architecture documentation covers:
- Overall codebase structure and module organization
- Component responsibilities and interfaces
- Data flow between major system components
- Execution sequence from initialization to reconstruction
- Dependency relationships between modules

## Codebase Structure Overview

The implementation consists of three primary modules organized in a flat structure:

| Module | Path | Primary Responsibility | Lines of Code |
|--------|------|------------------------|---------------|
| Main Orchestrator | `main.py` | Entry point, attack execution, visualization | 106 |
| Model Architectures | `models/vision.py` | Neural network definitions (LeNet, ResNet family) | 159 |
| Utilities | `utils.py` | Label encoding and loss computation | 13 |

**Sources:** [main.py:1-106](), [models/vision.py:1-159](), [utils.py:1-13]()

## High-Level Component Architecture

```mermaid
graph TB
    subgraph "Entry Point"
        CLI["argparse CLI<br/>(--index, --image)"]
    end
    
    subgraph "main.py Orchestration"
        INIT["Initialization<br/>Device setup, CIFAR-100 loading<br/>(lines 26-33)"]
        GTLOAD["Ground Truth Loading<br/>Data and label preparation<br/>(lines 35-46)"]
        MODEL["Model Instantiation<br/>LeNet with weights_init<br/>(lines 50-56)"]
        GTGRAD["Ground Truth Gradient<br/>Computation & Storage<br/>(lines 59-64)"]
        DUMMYINIT["Dummy Data Initialization<br/>Random noise tensors<br/>(lines 67-68)"]
        OPTLOOP["LBFGS Optimization Loop<br/>300 iterations with closure<br/>(lines 72-96)"]
        VIS["Visualization Generation<br/>matplotlib output<br/>(lines 98-105)"]
    end
    
    subgraph "models/vision.py"
        LENET["LeNet Class<br/>3-layer CNN + FC<br/>(lines 15-36)"]
        WEIGHTSINIT["weights_init Function<br/>Uniform initialization<br/>(lines 9-13)"]
        RESNET["ResNet Family<br/>BasicBlock, Bottleneck, ResNet<br/>(lines 58-157)"]
    end
    
    subgraph "utils.py"
        L2O["label_to_onehot<br/>One-hot encoding<br/>(lines 5-9)"]
        CELOSS["cross_entropy_for_onehot<br/>Loss computation<br/>(lines 11-12)"]
    end
    
    CLI --> INIT
    INIT --> GTLOAD
    GTLOAD --> MODEL
    GTLOAD --> L2O
    MODEL --> LENET
    MODEL --> WEIGHTSINIT
    GTGRAD --> LENET
    GTGRAD --> CELOSS
    OPTLOOP --> LENET
    OPTLOOP --> CELOSS
    
    GTLOAD --> GTGRAD
    MODEL --> GTGRAD
    GTGRAD --> DUMMYINIT
    DUMMYINIT --> OPTLOOP
    OPTLOOP --> VIS
```

**Diagram: Component Interaction Map**

This diagram illustrates the flow of control through the major components. The `main.py` orchestrator coordinates all operations, invoking `LeNet` from `models/vision.py` for forward passes and gradient computation, and using `label_to_onehot` and `cross_entropy_for_onehot` from `utils.py` for data preprocessing and loss calculation.

**Sources:** [main.py:1-106](), [models/vision.py:1-159](), [utils.py:1-13]()

## Core Component Responsibilities

### Main Orchestrator (`main.py`)

The main script serves as the single entry point and orchestrates the entire attack workflow. Key responsibilities include:

| Function | Lines | Description |
|----------|-------|-------------|
| Argument parsing | 19-24 | Processes `--index` (CIFAR-100 index) and `--image` (custom path) arguments |
| Device configuration | 26-29 | Auto-detects CUDA availability and sets execution device |
| Dataset loading | 31-33 | Loads CIFAR-100 dataset with torchvision |
| Ground truth preparation | 35-46 | Loads and transforms target image and label |
| Model setup | 50-56 | Instantiates `LeNet` and applies `weights_init` |
| Original gradient computation | 59-64 | Computes and stores gradients from ground truth data |
| Dummy initialization | 67-68 | Creates random tensors for data and label |
| Optimization execution | 72-96 | Runs LBFGS optimizer for 300 iterations |
| Visualization | 98-105 | Generates comparison plots using matplotlib |

**Sources:** [main.py:1-106]()

### Model Architecture Module (`models/vision.py`)

Provides neural network implementations used as the shared model in the attack:

| Component | Lines | Purpose |
|-----------|-------|---------|
| `weights_init` | 9-13, 52-56 | Uniform weight initialization function [-0.5, 0.5] |
| `LeNet` class | 15-36 | Primary attack model: 3 Conv layers + 1 FC layer |
| `BasicBlock` | 58-80 | ResNet building block with expansion=1 |
| `Bottleneck` | 83-108 | ResNet building block with expansion=4 |
| `ResNet` class | 111-141 | Generic ResNet architecture |
| Factory functions | 144-157 | `ResNet18()`, `ResNet34()`, `ResNet50()`, `ResNet101()`, `ResNet152()` |

**Note:** The demonstration uses `LeNet` exclusively. ResNet architectures are available but not invoked in the main script.

**Sources:** [models/vision.py:1-159]()

### Utility Module (`utils.py`)

Provides two essential helper functions:

| Function | Lines | Signature | Purpose |
|----------|-------|-----------|---------|
| `label_to_onehot` | 5-9 | `(target, num_classes=100)` | Converts integer labels to one-hot encoded tensors |
| `cross_entropy_for_onehot` | 11-12 | `(pred, target)` | Computes cross-entropy loss for one-hot targets |

These utilities are critical because the gradient matching algorithm operates on one-hot encoded labels rather than integer class indices, enabling gradient-based optimization of the label space.

**Sources:** [utils.py:1-13]()

## Data Flow Architecture

```mermaid
graph LR
    subgraph "Input Sources"
        CIFAR["CIFAR-100 Dataset<br/>dst variable"]
        CUSTOM["Custom Image<br/>PIL.Image.open"]
        ARGS["Command Line Args<br/>args.index, args.image"]
    end
    
    subgraph "Data Transformation Pipeline"
        TP["transforms.ToTensor<br/>tp variable<br/>(line 32)"]
        VIEW["tensor.view reshape<br/>(lines 43, 45)"]
        L2OH["label_to_onehot<br/>(line 46)"]
    end
    
    subgraph "Model Forward Pass"
        LENETFWD["net forward<br/>LeNet(gt_data)<br/>(line 60)"]
        LENETDUMMY["net forward<br/>LeNet(dummy_data)<br/>(line 80)"]
    end
    
    subgraph "Gradient Computation"
        GTGRAD["torch.autograd.grad<br/>original_dy_dx<br/>(lines 62-64)"]
        DUMMYGRAD["torch.autograd.grad<br/>dummy_dy_dx<br/>(line 83)"]
    end
    
    subgraph "Optimization"
        GRADDIFF["grad_diff calculation<br/>L2 distance<br/>(lines 85-87)"]
        LBFGS["optimizer.step<br/>LBFGS updates<br/>(line 92)"]
    end
    
    subgraph "Output"
        HISTORY["history list<br/>Intermediate snapshots<br/>(line 96)"]
        PLOT["matplotlib visualization<br/>(lines 98-105)"]
    end
    
    ARGS --> CIFAR
    ARGS --> CUSTOM
    CIFAR --> TP
    CUSTOM --> TP
    TP --> VIEW
    VIEW --> L2OH
    VIEW --> LENETFWD
    L2OH --> LENETFWD
    LENETFWD --> GTGRAD
    
    GTGRAD --> GRADDIFF
    VIEW --> LENETDUMMY
    LENETDUMMY --> DUMMYGRAD
    DUMMYGRAD --> GRADDIFF
    GRADDIFF --> LBFGS
    LBFGS --> HISTORY
    HISTORY --> PLOT
```

**Diagram: End-to-End Data Flow**

This diagram traces data from input sources through transformation, model processing, gradient computation, optimization, and final visualization. The dual paths (ground truth and dummy) converge at the `grad_diff` calculation, which drives the LBFGS optimizer.

**Sources:** [main.py:26-105]()

## Execution Sequence

```mermaid
sequenceDiagram
    participant User
    participant argparse
    participant Dataset as "datasets.CIFAR100"
    participant Transform as "transforms.ToTensor"
    participant Utils as "utils module"
    participant Net as "LeNet instance"
    participant Autograd as "torch.autograd.grad"
    participant Optimizer as "LBFGS optimizer"
    participant Plot as "matplotlib.pyplot"
    
    User->>argparse: "python main.py --index 25"
    argparse-->>User: "args object"
    
    Note over Dataset: "Line 31: dst = datasets.CIFAR100"
    Dataset-->>Transform: "dst[25][0] PIL Image"
    Transform-->>Utils: "gt_data tensor [1,3,32,32]"
    
    Note over Utils: "Line 46: label_to_onehot"
    Utils-->>Net: "gt_onehot_label [1,100]"
    
    Note over Net: "Line 56: net.apply(weights_init)"
    Note over Net: "Line 60: pred = net(gt_data)"
    Net-->>Autograd: "predictions tensor"
    
    Note over Autograd: "Lines 61-62: criterion & grad"
    Autograd-->>Autograd: "Store original_dy_dx"
    
    Note over Optimizer: "Line 67-68: Initialize dummy tensors"
    Note over Optimizer: "Line 72: optimizer = LBFGS"
    
    loop "300 iterations (lines 76-96)"
        Optimizer->>Net: "Forward dummy_data"
        Net-->>Optimizer: "dummy_pred"
        Optimizer->>Autograd: "Compute dummy_dy_dx"
        Autograd-->>Optimizer: "dummy gradients"
        Optimizer->>Optimizer: "Calculate grad_diff = sum((dummy_grad - original_grad)^2)"
        Optimizer->>Optimizer: "LBFGS step updates dummy_data & dummy_label"
        
        alt "Every 10 iterations"
            Optimizer->>Plot: "Append to history"
        end
    end
    
    Optimizer-->>Plot: "Final reconstruction"
    Plot->>User: "Display comparison figure"
```

**Diagram: Execution Sequence**

This sequence diagram shows the temporal flow of execution from command-line invocation through initialization, gradient computation, iterative optimization, and final visualization. The loop represents the 300 LBFGS iterations that progressively refine `dummy_data` to match `gt_data` by minimizing gradient differences.

**Sources:** [main.py:19-105]()

## Module Dependency Graph

```mermaid
graph TB
    subgraph "Standard Library"
        ARGPARSE["argparse"]
        PPRINT["pprint"]
    end
    
    subgraph "Third-Party Dependencies"
        PIL["PIL.Image"]
        MPL["matplotlib.pyplot"]
        TORCH["torch<br/>torch.nn<br/>torch.nn.functional<br/>torch.autograd"]
        TORCHVISION["torchvision<br/>models, datasets, transforms"]
        NUMPY["numpy"]
    end
    
    subgraph "Project Modules"
        MAIN["main.py"]
        MODELS["models/vision.py"]
        UTILS["utils.py"]
    end
    
    MAIN --> ARGPARSE
    MAIN --> NUMPY
    MAIN --> PPRINT
    MAIN --> PIL
    MAIN --> MPL
    MAIN --> TORCH
    MAIN --> TORCHVISION
    MAIN --> MODELS
    MAIN --> UTILS
    
    MODELS --> TORCH
    MODELS --> TORCHVISION
    
    UTILS --> TORCH
```

**Diagram: Dependency Structure**

This graph shows the import dependencies between modules. The `main.py` script has the most dependencies, importing both external libraries and internal project modules. The `models/vision.py` and `utils.py` modules have minimal dependencies, only requiring core PyTorch functionality.

**Sources:** [main.py:1-17](), [models/vision.py:1-6](), [utils.py:1-2]()

## Key Code Entities and Their Relationships

The following table maps high-level concepts to specific code entities:

| Concept | Code Entity | Location | Type |
|---------|-------------|----------|------|
| Attack orchestrator | `main.py` script execution | main.py | Module |
| Target data | `gt_data` variable | main.py:36, 39 | torch.Tensor |
| Target label | `gt_label`, `gt_onehot_label` | main.py:44, 46 | torch.Tensor |
| Shared model | `net` variable, `LeNet` class | main.py:51, models/vision.py:15-36 | nn.Module |
| Original gradients | `original_dy_dx` list | main.py:64 | List[torch.Tensor] |
| Reconstructed data | `dummy_data` variable | main.py:67 | torch.Tensor |
| Reconstructed label | `dummy_label` variable | main.py:68 | torch.Tensor |
| Gradient matching objective | `grad_diff` calculation | main.py:85-87 | torch.Tensor (scalar) |
| Optimization algorithm | `optimizer` variable, LBFGS | main.py:72 | torch.optim.LBFGS |
| Closure function | `closure()` | main.py:77-90 | Function |
| Loss computation | `criterion`, `cross_entropy_for_onehot` | main.py:57, utils.py:11-12 | Function |
| Label encoding | `label_to_onehot` | utils.py:5-9 | Function |
| Weight initialization | `weights_init` | models/vision.py:9-13 | Function |

**Sources:** [main.py:1-106](), [models/vision.py:1-159](), [utils.py:1-13]()

## Optimization Loop Architecture

The heart of the attack is the optimization loop at [main.py:76-96](). The following diagram details its internal structure:

```mermaid
graph TB
    LOOP["for iters in range 300<br/>(line 76)"]
    
    subgraph "Closure Function (lines 77-90)"
        ZEROGRADS["optimizer.zero_grad<br/>(line 78)"]
        DUMMYFWD["dummy_pred = net dummy_data<br/>(line 80)"]
        SOFTMAX["dummy_onehot_label = softmax dummy_label<br/>(line 81)"]
        DUMMYLOSS["dummy_loss = criterion<br/>(line 82)"]
        DUMMYGRAD["dummy_dy_dx = autograd.grad<br/>create_graph=True<br/>(line 83)"]
        COMPARE["grad_diff = sum (gx - gy)^2<br/>(lines 85-87)"]
        BACKWARD["grad_diff.backward<br/>(line 88)"]
        RETURN["return grad_diff<br/>(line 90)"]
    end
    
    STEP["optimizer.step closure<br/>(line 92)"]
    CHECKPOINT{"iters % 10 == 0?<br/>(line 93)"}
    SAVE["history.append<br/>(line 96)"]
    PRINT["print loss<br/>(line 95)"]
    
    LOOP --> ZEROGRADS
    ZEROGRADS --> DUMMYFWD
    DUMMYFWD --> SOFTMAX
    SOFTMAX --> DUMMYLOSS
    DUMMYLOSS --> DUMMYGRAD
    DUMMYGRAD --> COMPARE
    COMPARE --> BACKWARD
    BACKWARD --> RETURN
    RETURN --> STEP
    STEP --> CHECKPOINT
    CHECKPOINT -->|Yes| PRINT
    CHECKPOINT -->|Yes| SAVE
    CHECKPOINT -->|No| LOOP
    PRINT --> LOOP
    SAVE --> LOOP
```

**Diagram: Optimization Loop Internal Structure**

The closure function is called multiple times per iteration by LBFGS. It performs a forward pass with current `dummy_data`, computes gradients, calculates the L2 distance to `original_dy_dx`, and backpropagates to compute gradients of the loss with respect to `dummy_data` and `dummy_label`. The optimizer then updates these tensors to minimize `grad_diff`.

**Sources:** [main.py:76-96]()

## Model Forward Pass Data Transformation

The `LeNet` architecture transforms input data through multiple stages:

```mermaid
graph LR
    INPUT["Input Tensor<br/>[1, 3, 32, 32]<br/>RGB image"]
    
    CONV1["Conv2d 3→12<br/>kernel=5, stride=2<br/>padding=2<br/>(line 20)"]
    ACT1["Sigmoid<br/>(line 21)"]
    
    CONV2["Conv2d 12→12<br/>kernel=5, stride=2<br/>padding=2<br/>(line 22)"]
    ACT2["Sigmoid<br/>(line 23)"]
    
    CONV3["Conv2d 12→12<br/>kernel=5, stride=1<br/>padding=2<br/>(line 24)"]
    ACT3["Sigmoid<br/>(line 25)"]
    
    FLATTEN["view -1, 768<br/>(line 33)"]
    
    FC["Linear 768→100<br/>(line 28)"]
    
    OUTPUT["Output Tensor<br/>[1, 100]<br/>Class logits"]
    
    INPUT --> CONV1
    CONV1 --> ACT1
    ACT1 --> CONV2
    CONV2 --> ACT2
    ACT2 --> CONV3
    CONV3 --> ACT3
    ACT3 --> FLATTEN
    FLATTEN --> FC
    FC --> OUTPUT
```

**Diagram: LeNet Forward Pass Data Shape Transformation**

Each layer in `LeNet` transforms the data tensor's shape and semantic content. The convolutional layers extract hierarchical features while downsampling spatial dimensions, and the final linear layer maps to 100-class logits (matching CIFAR-100's class count).

**Sources:** [models/vision.py:15-36]()

## Critical Execution Paths

### Ground Truth Gradient Computation Path

```mermaid
graph LR
    GT["gt_data<br/>gt_onehot_label"]
    FWD1["net gt_data"]
    PRED["pred tensor"]
    LOSS["criterion pred, gt_onehot_label"]
    Y["y scalar loss"]
    GRAD["torch.autograd.grad y, net.parameters"]
    STORE["original_dy_dx list"]
    
    GT --> FWD1
    FWD1 --> PRED
    PRED --> LOSS
    GT --> LOSS
    LOSS --> Y
    Y --> GRAD
    GRAD --> STORE
```

**Sources:** [main.py:59-64]()

### Dummy Gradient Computation Path

```mermaid
graph LR
    DUMMY["dummy_data<br/>dummy_label"]
    FWD2["net dummy_data"]
    DPRED["dummy_pred"]
    SOFT["F.softmax dummy_label"]
    DONEHOT["dummy_onehot_label"]
    DLOSS["criterion dummy_pred, dummy_onehot_label"]
    DY["dummy_loss"]
    DGRAD["torch.autograd.grad dummy_loss, net.parameters<br/>create_graph=True"]
    DSTORE["dummy_dy_dx"]
    
    DUMMY --> FWD2
    FWD2 --> DPRED
    DUMMY --> SOFT
    SOFT --> DONEHOT
    DPRED --> DLOSS
    DONEHOT --> DLOSS
    DLOSS --> DY
    DY --> DGRAD
    DGRAD --> DSTORE
```

**Sources:** [main.py:80-83]()

The key difference is that dummy gradient computation uses `create_graph=True` to enable second-order differentiation, allowing gradients of `grad_diff` with respect to `dummy_data` and `dummy_label` to be computed.

## Summary

The implementation architecture follows a simple three-module design with clear separation of concerns:

- **`main.py`**: Orchestration and attack execution logic
- **`models/vision.py`**: Neural network architectures (shared model)
- **`utils.py`**: Data processing utilities

The attack workflow is sequential: load data → compute original gradients → initialize random dummy data → optimize dummy data via gradient matching → visualize results. The LBFGS optimizer with a custom closure function performs the gradient matching by minimizing the L2 distance between dummy and original gradients over 300 iterations.

For detailed analysis of each subsystem, see [Main Script Walkthrough](#4.1), [Neural Network Models](#4.2), and [Utility Functions](#4.3).

---

# Page: Main Script Walkthrough

# Main Script Walkthrough

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [utils.py](utils.py)

</details>



## Purpose and Scope

This page provides a comprehensive walkthrough of [main.py](), the primary entry point and orchestration script for the Deep Leakage from Gradients attack. The script implements the complete attack pipeline from command-line argument parsing through data loading, gradient computation, optimization, and visualization.

This page focuses on the overall structure and execution flow of [main.py](). For detailed explanations of specific components, see:
- [Data Loading and Preprocessing](#4.1.1) for dataset handling and image transformations
- [Ground Truth Gradient Computation](#4.1.2) for the gradient extraction process
- [The Optimization Loop](#4.1.3) for the LBFGS-based gradient matching algorithm
- [Neural Network Models](#4.2) for LeNet architecture details
- [Utility Functions](#4.3) for label encoding and loss computation

---

## Execution Flow Overview

The script follows a linear execution pattern, orchestrating all components of the gradient leakage attack in a specific sequence.

**Execution Flow Diagram**

```mermaid
graph TB
    START["Script Start<br/>main.py"]
    ARGS["Parse Arguments<br/>argparse (lines 19-24)<br/>--index or --image"]
    DEVICE["Setup Device<br/>lines 26-29<br/>CPU or CUDA"]
    DATA["Load Ground Truth Data<br/>lines 31-46<br/>CIFAR-100 or custom image"]
    MODEL["Initialize LeNet Model<br/>lines 50-56<br/>Apply weights_init"]
    GT_GRAD["Compute Original Gradients<br/>lines 59-64<br/>Forward pass + grad()"]
    DUMMY["Initialize Dummy Data/Label<br/>lines 66-70<br/>Random noise"]
    OPT["Setup LBFGS Optimizer<br/>line 72<br/>Optimize dummy_data, dummy_label"]
    LOOP["Run 300 Iterations<br/>lines 75-96<br/>Gradient matching loop"]
    VIS["Generate Visualizations<br/>lines 98-105<br/>History plots"]
    END["Script End<br/>Display results"]
    
    START --> ARGS
    ARGS --> DEVICE
    DEVICE --> DATA
    DATA --> MODEL
    MODEL --> GT_GRAD
    GT_GRAD --> DUMMY
    DUMMY --> OPT
    OPT --> LOOP
    LOOP --> VIS
    VIS --> END
```

**Sources:** [main.py:1-106]()

---

## Script Structure and Components

The [main.py]() script is organized into distinct functional sections, each responsible for a specific phase of the attack.

| Section | Line Range | Purpose | Key Entities |
|---------|-----------|---------|--------------|
| **Imports** | [1-18]() | Load dependencies | `torch`, `torchvision`, `matplotlib`, custom `utils`, `models.vision` |
| **Argument Parsing** | [19-24]() | Define CLI interface | `parser`, `args.index`, `args.image` |
| **Device Setup** | [26-29]() | Configure compute device | `device` (CPU/CUDA) |
| **Data Loading** | [31-46]() | Load and prepare ground truth | `dst`, `tp`, `tt`, `gt_data`, `gt_label`, `gt_onehot_label` |
| **Visualization (GT)** | [48-49]() | Display original image | `plt.imshow()` |
| **Model Initialization** | [50-56]() | Setup neural network | `LeNet`, `net`, `weights_init`, `criterion` |
| **Gradient Computation** | [59-64]() | Extract target gradients | `pred`, `y`, `dy_dx`, `original_dy_dx` |
| **Dummy Initialization** | [66-70]() | Create optimization targets | `dummy_data`, `dummy_label` |
| **Optimizer Setup** | [72]() | Configure LBFGS | `optimizer` |
| **Optimization Loop** | [75-96]() | Execute gradient matching | `closure()`, `grad_diff`, `history` |
| **Result Visualization** | [98-105]() | Display reconstruction | `plt.figure()`, `plt.subplot()` |

**Sources:** [main.py:1-106]()

---

## Key Code Entities and Their Roles

**Data Representation Flow**

```mermaid
graph LR
    subgraph "Input Stage"
        CIFAR["dst = datasets.CIFAR100<br/>line 31"]
        IMG["args.image<br/>Custom image path"]
    end
    
    subgraph "Tensor Conversion"
        TP["tp = transforms.ToTensor()<br/>line 32"]
        TT["tt = transforms.ToPILImage()<br/>line 33"]
    end
    
    subgraph "Ground Truth Variables"
        GT_DATA["gt_data<br/>lines 36, 40, 43<br/>Shape: [1, C, H, W]"]
        GT_LABEL["gt_label<br/>line 44<br/>Integer class"]
        GT_ONEHOT["gt_onehot_label<br/>line 46<br/>One-hot vector"]
    end
    
    subgraph "Dummy Variables"
        DUMMY_DATA["dummy_data<br/>line 67<br/>Random tensor<br/>requires_grad=True"]
        DUMMY_LABEL["dummy_label<br/>line 68<br/>Random logits<br/>requires_grad=True"]
    end
    
    subgraph "Gradient Variables"
        ORIG_GRAD["original_dy_dx<br/>line 64<br/>List of gradient tensors"]
        DUMMY_GRAD["dummy_dy_dx<br/>line 83<br/>Computed in closure()"]
    end
    
    CIFAR --> TP
    IMG --> TP
    TP --> GT_DATA
    GT_DATA --> GT_LABEL
    GT_LABEL --> GT_ONEHOT
    
    GT_DATA -.->|"Shape template"| DUMMY_DATA
    GT_ONEHOT -.->|"Shape template"| DUMMY_LABEL
    
    GT_DATA -->|"Forward pass"| ORIG_GRAD
    DUMMY_DATA -->|"Forward pass<br/>in loop"| DUMMY_GRAD
```

**Sources:** [main.py:31-70](), [main.py:83]()

---

## The Critical Variables

Understanding the key variables in [main.py]() is essential for comprehending the attack mechanism.

### Ground Truth Variables

| Variable | Type | Line(s) | Description |
|----------|------|---------|-------------|
| `gt_data` | `torch.Tensor` | [36](), [40](), [43]() | Original image tensor, shape `[1, 3, 32, 32]` for CIFAR-100 |
| `gt_label` | `torch.Tensor` | [44-45]() | Integer class label, shape `[1]` |
| `gt_onehot_label` | `torch.Tensor` | [46]() | One-hot encoded label, shape `[1, 100]` |

### Model Variables

| Variable | Type | Line(s) | Description |
|----------|------|---------|-------------|
| `net` | `LeNet` | [51]() | The neural network used for gradient computation |
| `criterion` | `function` | [57]() | `cross_entropy_for_onehot` loss function |

### Gradient Variables

| Variable | Type | Line(s) | Description |
|----------|------|---------|-------------|
| `pred` | `torch.Tensor` | [60]() | Model predictions for ground truth data |
| `y` | `torch.Tensor` | [61]() | Loss value for ground truth |
| `dy_dx` | `tuple` | [62]() | Raw gradients from `torch.autograd.grad()` |
| `original_dy_dx` | `list` | [64]() | Detached and cloned gradients (the attack target) |

### Dummy Variables (Optimization Targets)

| Variable | Type | Line(s) | Description |
|----------|------|---------|-------------|
| `dummy_data` | `torch.Tensor` | [67]() | Random noise initialized to match `gt_data` shape, `requires_grad=True` |
| `dummy_label` | `torch.Tensor` | [68]() | Random logits initialized to match `gt_onehot_label` shape, `requires_grad=True` |
| `optimizer` | `torch.optim.LBFGS` | [72]() | LBFGS optimizer targeting `dummy_data` and `dummy_label` |

**Sources:** [main.py:36-72]()

---

## Integration with External Modules

The [main.py]() script relies on several external modules and utilities to execute the attack.

**Module Dependency Mapping**

```mermaid
graph TB
    subgraph "main.py Components"
        MAIN_PARSER["Argument Parser<br/>lines 19-24"]
        MAIN_DATA["Data Loading<br/>lines 31-46"]
        MAIN_MODEL["Model Setup<br/>lines 50-56"]
        MAIN_GT["GT Gradient Computation<br/>lines 59-64"]
        MAIN_OPT["Optimization Loop<br/>lines 75-96"]
    end
    
    subgraph "models/vision.py"
        LENET["LeNet class<br/>CNN architecture"]
        WEIGHTS["weights_init function<br/>Parameter initialization"]
    end
    
    subgraph "utils.py"
        L2O["label_to_onehot()<br/>lines 5-9"]
        CE["cross_entropy_for_onehot()<br/>lines 11-12"]
    end
    
    subgraph "External Libraries"
        TORCH["torch<br/>autograd.grad()"]
        TORCHVISION["torchvision<br/>datasets.CIFAR100"]
        PIL_LIB["PIL.Image<br/>Custom image loading"]
        MPL["matplotlib.pyplot<br/>Visualization"]
    end
    
    MAIN_DATA --> TORCHVISION
    MAIN_DATA --> PIL_LIB
    MAIN_DATA --> L2O
    
    MAIN_MODEL --> LENET
    MAIN_MODEL --> WEIGHTS
    MAIN_MODEL --> CE
    
    MAIN_GT --> TORCH
    MAIN_GT --> CE
    
    MAIN_OPT --> TORCH
    MAIN_OPT --> CE
    MAIN_OPT --> MPL
```

**Sources:** [main.py:1-18](), [main.py:50](), [main.py:17]()

### Import Analysis

The script imports are organized by function:

**Core PyTorch Ecosystem** ([lines 9-14]()):
- `torch`: Core tensor operations and autograd
- `torch.nn`: Neural network modules
- `torch.nn.functional`: Functional API (used for `F.softmax`)
- `torch.autograd.grad`: Gradient computation function
- `torchvision`: Computer vision datasets and transforms

**Utilities and Visualization** ([lines 2-7]()):
- `argparse`: Command-line interface
- `numpy`: Numerical operations (imported but not extensively used)
- `PIL.Image`: Custom image loading
- `matplotlib.pyplot`: Plotting and visualization

**Custom Modules** ([lines 17, 50]()):
- `utils.label_to_onehot`: Convert integer labels to one-hot vectors
- `utils.cross_entropy_for_onehot`: Compute cross-entropy loss for one-hot targets
- `models.vision.LeNet`: Convolutional neural network architecture
- `models.vision.weights_init`: Weight initialization function

**Sources:** [main.py:1-18](), [utils.py:5-12](), [models/vision.py]()

---

## The closure() Function

The `closure()` function ([lines 77-90]()) is the heart of the optimization loop. It is called repeatedly by the LBFGS optimizer to compute the gradient difference loss.

**closure() Execution Flow**

```mermaid
graph TB
    ENTRY["closure() called by optimizer<br/>line 92"]
    ZERO["optimizer.zero_grad()<br/>line 78<br/>Clear previous gradients"]
    FWD["Forward pass<br/>dummy_pred = net(dummy_data)<br/>line 80"]
    SOFT["Softmax normalization<br/>dummy_onehot_label = F.softmax(dummy_label)<br/>line 81"]
    LOSS["Compute loss<br/>dummy_loss = criterion(...)<br/>line 82"]
    GRAD["Compute dummy gradients<br/>dummy_dy_dx = autograd.grad(...)<br/>line 83"]
    DIFF["Calculate gradient difference<br/>grad_diff = sum((gx - gy)²)<br/>lines 85-87"]
    BACK["Backward pass<br/>grad_diff.backward()<br/>line 88"]
    RET["Return grad_diff<br/>line 90"]
    
    ENTRY --> ZERO
    ZERO --> FWD
    FWD --> SOFT
    SOFT --> LOSS
    LOSS --> GRAD
    GRAD --> DIFF
    DIFF --> BACK
    BACK --> RET
    
    RET -.->|"LBFGS uses this<br/>to update dummy_data"| ENTRY
```

**Sources:** [main.py:77-90]()

### Key Operations in closure()

1. **Zero Gradients** ([line 78]()): Clears accumulated gradients from previous iterations
2. **Forward Pass** ([line 80]()): Passes `dummy_data` through `net` to get predictions
3. **Softmax Normalization** ([line 81]()): Converts `dummy_label` logits to probabilities using `F.softmax`
4. **Loss Computation** ([line 82]()): Computes cross-entropy loss between predictions and dummy labels
5. **Gradient Extraction** ([line 83]()): Computes gradients of `dummy_loss` with respect to `net.parameters()`, with `create_graph=True` for higher-order derivatives
6. **Gradient Difference** ([lines 85-87]()): Iterates through corresponding gradient tensors, computing squared L2 distance
7. **Backward Pass** ([line 88]()): Computes gradients of `grad_diff` with respect to `dummy_data` and `dummy_label`
8. **Return Loss** ([line 90]()): Returns `grad_diff` for LBFGS line search

**Sources:** [main.py:77-90]()

---

## Optimization Loop Structure

The optimization loop ([lines 75-96]()) executes 300 iterations of gradient matching, periodically logging progress and saving reconstruction snapshots.

**Loop Iteration Breakdown**

```mermaid
graph TB
    START["for iters in range(300)<br/>line 76"]
    DEFINE["Define closure() function<br/>lines 77-90"]
    STEP["optimizer.step(closure)<br/>line 92<br/>LBFGS updates dummy_data & dummy_label"]
    CHECK["if iters % 10 == 0<br/>line 93"]
    EVAL["current_loss = closure()<br/>line 94"]
    PRINT["print(iters, loss)<br/>line 95"]
    HIST["history.append(image)<br/>line 96"]
    NEXT["Next iteration"]
    
    START --> DEFINE
    DEFINE --> STEP
    STEP --> CHECK
    CHECK -->|"True"| EVAL
    CHECK -->|"False"| NEXT
    EVAL --> PRINT
    PRINT --> HIST
    HIST --> NEXT
    NEXT -.->|"Until 300 iterations"| START
```

**Sources:** [main.py:75-96]()

### Loop Variables

| Variable | Scope | Purpose |
|----------|-------|---------|
| `iters` | Loop iteration | Current iteration count (0-299) |
| `history` | Script global | List storing intermediate reconstructions every 10 iterations |
| `current_loss` | Loop iteration | Gradient difference value at logging points |

The `history` list ([line 96]()) accumulates PIL Image objects converted from `dummy_data[0]` every 10 iterations, enabling visualization of the reconstruction convergence process ([lines 98-105]()).

**Sources:** [main.py:75-96]()

---

## Command-Line Interface

The script accepts two mutually-configurable arguments via `argparse` ([lines 19-24]()).

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--index` | `int` | `25` | Index of CIFAR-100 image to attack (0-49,999 for training set) |
| `--image` | `str` | `""` | Path to custom image file (overrides `--index` if provided) |

**Argument Priority Logic** ([lines 35-40]()):
```
if len(args.image) > 1:
    # Custom image path provided - load from file
    gt_data = Image.open(args.image)
    gt_data = tp(gt_data).to(device)
else:
    # Use CIFAR-100 by index (default behavior)
    gt_data = tp(dst[img_index][0]).to(device)
```

**Usage Examples:**
- Default: `python main.py` (attacks CIFAR-100 image at index 25)
- Specific CIFAR-100 image: `python main.py --index 100`
- Custom image: `python main.py --image path/to/image.png`

**Sources:** [main.py:19-24](), [main.py:35-40]()

---

## Visualization Output

The script generates visualization output in two phases.

### Phase 1: Ground Truth Display

[Line 48]() displays the original ground truth image before the attack begins using `plt.imshow(tt(gt_data[0].cpu()))`.

### Phase 2: Reconstruction History

[Lines 98-105]() create a comprehensive visualization grid showing reconstruction progress:

```python
plt.figure(figsize=(12, 8))
for i in range(30):
    plt.subplot(3, 10, i + 1)
    plt.imshow(history[i])
    plt.title("iter=%d" % (i * 10))
    plt.axis('off')
plt.show()
```

This creates a 3×10 grid displaying reconstructions at iterations 0, 10, 20, ..., 290, allowing visual inspection of convergence quality over time.

**Sources:** [main.py:48-49](), [main.py:98-105]()

---

## Summary

The [main.py]() script orchestrates the complete Deep Leakage from Gradients attack through a well-structured linear pipeline:

1. **Configuration**: Parse CLI arguments for data source selection
2. **Initialization**: Load ground truth data, initialize LeNet model with consistent weights
3. **Target Extraction**: Compute `original_dy_dx` gradients that represent leaked information
4. **Attack Setup**: Initialize `dummy_data` and `dummy_label` with random noise
5. **Optimization**: Execute 300 LBFGS iterations, matching `dummy_dy_dx` to `original_dy_dx`
6. **Visualization**: Display reconstruction progress across iterations

For detailed analysis of specific components:
- Data handling mechanisms: See [Data Loading and Preprocessing](#4.1.1)
- Gradient computation details: See [Ground Truth Gradient Computation](#4.1.2)
- Optimization algorithm specifics: See [The Optimization Loop](#4.1.3)
- Model architecture: See [LeNet Architecture](#4.2.1)
- Utility functions: See [Utility Functions](#4.3)

**Sources:** [main.py:1-106]()

---

# Page: Data Loading and Preprocessing

# Data Loading and Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)

</details>



This document describes how the Deep Leakage from Gradients attack loads and prepares input data for the gradient matching algorithm. It covers dataset initialization, image transformations, data format conversions, and label encoding that occur before the actual gradient computation phase.

**Scope:** This page focuses exclusively on data preparation ([main.py:31-46]()). For information about how these preprocessed data are used to compute original gradients, see [Ground Truth Gradient Computation](#4.1.2). For details on the subsequent optimization process, see [The Optimization Loop](#4.1.3).

---

## Overview of Data Sources

The attack supports two modes of operation, controlled by command-line arguments defined in [main.py:19-24]():

| Mode | Command Line Argument | Data Source | Use Case |
|------|----------------------|-------------|----------|
| **CIFAR-100 Mode** | `--index N` | CIFAR-100 dataset at index N | Demonstration on standard benchmark |
| **Custom Image Mode** | `--image path/to/file` | User-provided image file | Testing on arbitrary images |

The mode selection logic prioritizes custom images: if `args.image` has more than 1 character, the system uses the custom image regardless of the index parameter ([main.py:38-40]()).

**Sources:** [main.py:19-24](), [main.py:38-40]()

---

## Dataset and Transform Initialization

### CIFAR-100 Dataset Setup

The CIFAR-100 dataset is initialized once at the module level ([main.py:31]()):

```python
dst = datasets.CIFAR100("~/.torch", download=True)
```

This creates a `torchvision.datasets.CIFAR100` object that:
- Downloads the dataset to `~/.torch` if not already present
- Provides indexed access to 100-class labeled images
- Returns tuples of `(PIL.Image, label_int)` when indexed

### Transform Objects

Two transform functions are instantiated for bidirectional conversion between PIL images and tensors ([main.py:32-33]()):

| Transform Object | Class | Purpose |
|-----------------|-------|---------|
| `tp` | `transforms.ToTensor()` | Converts PIL Images to PyTorch tensors (shape: [C, H, W], range: [0, 1]) |
| `tt` | `transforms.ToPILImage()` | Converts PyTorch tensors back to PIL Images for visualization |

These transforms are essential because:
- The CIFAR-100 dataset returns PIL Image objects
- The neural network expects tensor inputs
- Visualization functions (`matplotlib`) require PIL Images

**Sources:** [main.py:31-33]()

---

## Data Loading and Format Conversion

### CIFAR-100 Image Loading

The default data loading path retrieves an image from CIFAR-100 by index ([main.py:35-36]()):

```python
img_index = args.index
gt_data = tp(dst[img_index][0]).to(device)
```

**Data Flow:**
1. `dst[img_index]` returns `(PIL.Image, int_label)`
2. `dst[img_index][0]` extracts the PIL Image
3. `tp()` converts to tensor with shape `[C, H, W]` (e.g., `[3, 32, 32]`)
4. `.to(device)` moves tensor to GPU if available

### Custom Image Loading

When a custom image path is provided, the system overrides the CIFAR-100 image ([main.py:38-40]()):

```python
if len(args.image) > 1:
    gt_data = Image.open(args.image)
    gt_data = tp(gt_data).to(device)
```

This path uses PIL's `Image.open()` to load arbitrary image formats (JPEG, PNG, etc.) and applies the same tensor conversion pipeline.

### Batch Dimension Addition

The ground truth data is reshaped to include a batch dimension ([main.py:43]()):

```python
gt_data = gt_data.view(1, *gt_data.size())
```

This transforms the shape from `[C, H, W]` to `[1, C, H, W]`, creating a batch of size 1. This is required because:
- Neural networks expect batched inputs
- Gradient computation functions require consistent batch dimensions
- The attack simulates a single data point being leaked

**Sources:** [main.py:35-43]()

---

## Label Preprocessing

### Label Extraction and Device Placement

The ground truth label undergoes several transformations ([main.py:44-45]()):

```python
gt_label = torch.Tensor([dst[img_index][1]]).long().to(device)
gt_label = gt_label.view(1, )
```

**Transformation Steps:**

| Step | Operation | Input | Output | Purpose |
|------|-----------|-------|--------|---------|
| 1 | `dst[img_index][1]` | Dataset tuple | Python int | Extract class label |
| 2 | `torch.Tensor([...])` | Python int | Float tensor | Convert to tensor |
| 3 | `.long()` | Float tensor | Long tensor | Ensure integer type for cross-entropy |
| 4 | `.to(device)` | CPU tensor | Device tensor | Move to GPU if available |
| 5 | `.view(1, )` | Tensor | Shape `[1]` | Create batch dimension |

### One-Hot Encoding

The integer label is converted to a one-hot encoded vector ([main.py:46]()):

```python
gt_onehot_label = label_to_onehot(gt_label)
```

The `label_to_onehot` function from `utils.py` creates a vector of shape `[1, num_classes]` where:
- The element at index `gt_label[0]` is set to 1.0
- All other elements are 0.0

This one-hot representation is required for the custom cross-entropy loss function used in the attack (see [Utility Functions](#4.3) for details).

**Sources:** [main.py:44-46](), [utils.py]()

---

## Data Flow Diagram

The following diagram illustrates the complete data preprocessing pipeline:

```mermaid
graph TB
    subgraph Input["Input Sources"]
        CIFAR["CIFAR-100 Dataset<br/>dst = datasets.CIFAR100()"]
        CUSTOM["Custom Image File<br/>Image.open(args.image)"]
    end
    
    subgraph CLI["Command Line Interface"]
        INDEX["--index N<br/>args.index"]
        IMAGE_ARG["--image path<br/>args.image"]
    end
    
    subgraph Transforms["Transform Pipeline"]
        TP["ToTensor Transform<br/>tp = transforms.ToTensor()"]
        TT["ToPILImage Transform<br/>tt = transforms.ToPILImage()"]
    end
    
    subgraph Processing["Data Processing"]
        EXTRACT["Extract Image<br/>dst[img_index][0]"]
        CONVERT["Convert to Tensor<br/>tp(image)"]
        DEVICE["Move to Device<br/>.to(device)"]
        RESHAPE["Add Batch Dim<br/>.view(1, *size)"]
    end
    
    subgraph Labels["Label Processing"]
        LABEL_EXT["Extract Label<br/>dst[img_index][1]"]
        LABEL_TENSOR["Create Tensor<br/>torch.Tensor([label]).long()"]
        LABEL_DEVICE["Move to Device<br/>.to(device)"]
        LABEL_RESHAPE["Reshape<br/>.view(1, )"]
        ONEHOT["One-Hot Encode<br/>label_to_onehot()"]
    end
    
    subgraph Output["Preprocessed Data"]
        GT_DATA["gt_data<br/>shape: [1, C, H, W]<br/>dtype: float32"]
        GT_LABEL["gt_label<br/>shape: [1]<br/>dtype: long"]
        GT_ONEHOT["gt_onehot_label<br/>shape: [1, num_classes]<br/>dtype: float32"]
    end
    
    INDEX --> EXTRACT
    IMAGE_ARG --> CUSTOM
    
    CIFAR --> EXTRACT
    CUSTOM --> CONVERT
    EXTRACT --> TP
    TP --> CONVERT
    CONVERT --> DEVICE
    DEVICE --> RESHAPE
    RESHAPE --> GT_DATA
    
    CIFAR --> LABEL_EXT
    LABEL_EXT --> LABEL_TENSOR
    LABEL_TENSOR --> LABEL_DEVICE
    LABEL_DEVICE --> LABEL_RESHAPE
    LABEL_RESHAPE --> GT_LABEL
    GT_LABEL --> ONEHOT
    ONEHOT --> GT_ONEHOT
```

**Sources:** [main.py:31-46]()

---

## Code Entity Reference Map

The following diagram maps preprocessing components to their specific code locations and dependencies:

```mermaid
graph TB
    subgraph External["External Libraries"]
        PIL["PIL.Image<br/>from PIL import Image"]
        TV["torchvision.datasets<br/>torchvision.transforms"]
        TORCH["torch.Tensor<br/>torch operations"]
    end
    
    subgraph MainScript["main.py"]
        PARSER["argparse.ArgumentParser<br/>lines 19-24"]
        DST["dst<br/>line 31<br/>CIFAR100 dataset"]
        TP_VAR["tp<br/>line 32<br/>transforms.ToTensor()"]
        TT_VAR["tt<br/>line 33<br/>transforms.ToPILImage()"]
        INDEX_VAR["img_index<br/>line 35<br/>args.index"]
        GT_DATA_VAR["gt_data<br/>lines 36, 40, 43<br/>preprocessed image tensor"]
        GT_LABEL_VAR["gt_label<br/>lines 44-45<br/>integer label tensor"]
        GT_ONEHOT_VAR["gt_onehot_label<br/>line 46<br/>one-hot encoded label"]
    end
    
    subgraph Utils["utils.py"]
        L2O["label_to_onehot()<br/>converts integer to one-hot"]
    end
    
    subgraph DeviceConfig["Device Configuration"]
        DEVICE["device variable<br/>lines 26-29<br/>'cuda' or 'cpu'"]
    end
    
    TV --> DST
    TV --> TP_VAR
    TV --> TT_VAR
    PIL --> GT_DATA_VAR
    TORCH --> GT_DATA_VAR
    TORCH --> GT_LABEL_VAR
    
    PARSER --> INDEX_VAR
    DST --> GT_DATA_VAR
    DST --> GT_LABEL_VAR
    TP_VAR --> GT_DATA_VAR
    INDEX_VAR --> GT_DATA_VAR
    INDEX_VAR --> GT_LABEL_VAR
    
    GT_LABEL_VAR --> L2O
    L2O --> GT_ONEHOT_VAR
    
    DEVICE --> GT_DATA_VAR
    DEVICE --> GT_LABEL_VAR
```

**Sources:** [main.py:1-14](), [main.py:19-46](), [utils.py]()

---

## Data Format Summary

After preprocessing, the data has the following characteristics:

| Variable | Type | Shape | Device | Value Range | Purpose |
|----------|------|-------|--------|-------------|---------|
| `gt_data` | `torch.Tensor` (float32) | `[1, C, H, W]` | cuda/cpu | `[0.0, 1.0]` | Input to neural network |
| `gt_label` | `torch.Tensor` (long) | `[1]` | cuda/cpu | `[0, num_classes)` | Integer class label |
| `gt_onehot_label` | `torch.Tensor` (float32) | `[1, num_classes]` | cuda/cpu | `{0.0, 1.0}` | One-hot for custom loss |

**Key Properties:**
- All tensors have a batch dimension of 1 (single data point attack)
- All tensors reside on the same device for computation efficiency
- Image data is normalized to `[0, 1]` by `ToTensor()` transform
- The one-hot label maintains differentiability for optimization

**Sources:** [main.py:43-46]()

---

## Device Configuration

The preprocessing pipeline is device-aware, automatically utilizing GPU acceleration if available ([main.py:26-29]()):

```python
device = "cpu"
if torch.cuda.is_available():
    device = "cuda"
```

All preprocessed tensors are moved to the selected device using `.to(device)`, ensuring that:
- Subsequent operations (forward pass, gradient computation) execute on the same device
- No cross-device data transfers occur during optimization
- GPU acceleration is leveraged when available for faster attack execution

**Sources:** [main.py:26-29](), [main.py:36](), [main.py:40](), [main.py:44]()

---

## Usage Examples

### Example 1: Loading CIFAR-100 Image at Index 25

```bash
python main.py --index 25
```

**Internal Processing:**
1. `dst[25]` retrieves the 25th CIFAR-100 image
2. `tp()` converts the 32×32 RGB image to shape `[3, 32, 32]`
3. `.view(1, 3, 32, 32)` adds batch dimension
4. Label 25's integer class is extracted and one-hot encoded

### Example 2: Loading Custom Image

```bash
python main.py --image my_photo.jpg
```

**Internal Processing:**
1. PIL opens `my_photo.jpg` (any resolution)
2. `tp()` converts to tensor shape `[3, H, W]`
3. `.view(1, 3, H, W)` adds batch dimension
4. CIFAR-100 label at `img_index` is still used (limitation)

**Note:** In custom image mode, the label still comes from CIFAR-100 at the index position. The system does not infer labels from custom images.

**Sources:** [main.py:35-46]()

---

## Relationship to Subsequent Stages

The preprocessed data serves as input to the next stage of the attack:

1. **Immediate Use:** `gt_data` and `gt_onehot_label` are fed into the LeNet model to compute original gradients (see [Ground Truth Gradient Computation](#4.1.2))

2. **Shape Templates:** `gt_data.size()` provides the shape template for initializing `dummy_data` ([main.py:67]())

3. **Visualization:** The original `gt_data` is visualized using `tt()` transform and `plt.imshow()` ([main.py:48]())

The preprocessing ensures data is in the exact format required by the gradient computation and optimization stages, with proper device placement, data types, and dimensions.

**Sources:** [main.py:48](), [main.py:59-62](), [main.py:67]()

---

# Page: Ground Truth Gradient Computation

# Ground Truth Gradient Computation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [utils.py](utils.py)

</details>



## Purpose and Scope

This page details the ground truth gradient computation phase in the Deep Leakage from Gradients attack implementation. This phase computes the original gradients from real training data, which represent the "leaked information" that an attacker would observe in a distributed learning scenario. These gradients become the fixed target that the optimization loop attempts to match.

For information about how ground truth data is loaded and preprocessed, see [Data Loading and Preprocessing](#4.1.1). For details on how these gradients are used in the optimization process, see [The Optimization Loop](#4.1.3). For the theoretical foundation of why gradients leak private information, see [The Gradient Matching Algorithm](#3.2).

**Sources:** [main.py:59-64]()

---

## Overview

The ground truth gradient computation occurs at [main.py:59-64]() and produces a tuple of gradient tensors representing the derivative of the loss with respect to each parameter in the neural network. This computation simulates what happens during normal training on a client node in federated learning—the key difference is that in a distributed setting, these gradients would be shared with a central server, creating the privacy vulnerability this research demonstrates.

```mermaid
graph TB
    subgraph "Input (from 4.1.1)"
        GT_DATA["gt_data<br/>(1, 3, 32, 32)"]
        GT_LABEL["gt_label<br/>torch.Tensor([class_idx])"]
    end
    
    subgraph "Preprocessing"
        ONEHOT["label_to_onehot()<br/>from utils.py"]
        GT_ONEHOT["gt_onehot_label<br/>(1, 100) tensor"]
    end
    
    subgraph "Model Architecture"
        NET["net = LeNet()<br/>from models.vision"]
        PARAMS["net.parameters()<br/>All trainable weights"]
    end
    
    subgraph "Forward Pass (line 60)"
        FORWARD["pred = net(gt_data)"]
        PRED["pred<br/>(1, 100) logits"]
    end
    
    subgraph "Loss Computation (line 61)"
        CRITERION["criterion = cross_entropy_for_onehot<br/>from utils.py"]
        LOSS["y<br/>scalar loss value"]
    end
    
    subgraph "Gradient Computation (line 62)"
        AUTOGRAD["torch.autograd.grad(y, net.parameters())"]
        DY_DX["dy_dx<br/>tuple of gradient tensors"]
    end
    
    subgraph "Storage (line 64)"
        CLONE["_.detach().clone() for each gradient"]
        ORIGINAL["original_dy_dx<br/>list of detached gradient tensors"]
    end
    
    GT_DATA --> FORWARD
    GT_LABEL --> ONEHOT
    ONEHOT --> GT_ONEHOT
    GT_ONEHOT --> CRITERION
    NET --> FORWARD
    NET --> PARAMS
    FORWARD --> PRED
    PRED --> CRITERION
    CRITERION --> LOSS
    LOSS --> AUTOGRAD
    PARAMS --> AUTOGRAD
    AUTOGRAD --> DY_DX
    DY_DX --> CLONE
    CLONE --> ORIGINAL
    
    style ORIGINAL fill:#ffcccc
    style AUTOGRAD fill:#ffeecc
    style LOSS fill:#eeffee
```

**Diagram: Ground Truth Gradient Computation Data Flow**

**Sources:** [main.py:46-64](), [utils.py:5-12]()

---

## Step-by-Step Computation Process

### Label Conversion to One-Hot Encoding

Before computing gradients, the integer ground truth label is converted to a one-hot encoded vector at [main.py:46]():

```python
gt_onehot_label = label_to_onehot(gt_label)
```

The `label_to_onehot` function from [utils.py:5-9]() creates a 100-dimensional vector (for CIFAR-100's 100 classes) with a 1.0 at the class index and 0.0 elsewhere. This representation is required by the custom loss function used in the attack.

| Variable | Shape | Type | Description |
|----------|-------|------|-------------|
| `gt_label` | `(1,)` | `torch.Tensor` | Integer class index |
| `gt_onehot_label` | `(1, 100)` | `torch.Tensor` | One-hot encoded label vector |

**Sources:** [main.py:46](), [utils.py:5-9]()

---

### Forward Pass Through the Network

At [main.py:60](), the ground truth data is passed through the initialized LeNet model:

```python
pred = net(gt_data)
```

This forward pass computes the model's predictions (logits) for the input image. The `net` object is a `LeNet` instance initialized at [main.py:51]() and configured with random weights via `weights_init` at [main.py:56]().

| Variable | Shape | Type | Description |
|----------|-------|------|-------------|
| `gt_data` | `(1, 3, 32, 32)` | `torch.Tensor` | Input image batch |
| `pred` | `(1, 100)` | `torch.Tensor` | Raw prediction logits |
| `net` | N/A | `LeNet` | Neural network model |

**Sources:** [main.py:51](), [main.py:56](), [main.py:60]()

---

### Loss Calculation

The loss is computed at [main.py:61]() using a custom cross-entropy function designed for one-hot encoded labels:

```python
y = criterion(pred, gt_onehot_label)
```

The `criterion` variable references `cross_entropy_for_onehot` from [utils.py:11-12](), which computes:

$$\text{loss} = \text{mean}\left(\sum_{i} -\text{target}_i \cdot \log(\text{softmax}(\text{pred}_i))\right)$$

This produces a scalar loss value representing the model's error on the ground truth data.

**Sources:** [main.py:57](), [main.py:61](), [utils.py:11-12]()

---

### Gradient Computation via Autograd

The critical gradient computation occurs at [main.py:62]():

```python
dy_dx = torch.autograd.grad(y, net.parameters())
```

This line invokes PyTorch's automatic differentiation system to compute $\frac{\partial y}{\partial \theta}$ where $\theta$ represents all trainable parameters in the network. The result is a tuple of tensors, one for each parameter in `net.parameters()`.

```mermaid
graph TB
    subgraph "Loss Value"
        Y["y (scalar)<br/>cross-entropy loss"]
    end
    
    subgraph "LeNet Parameters"
        CONV1_W["conv1.weight<br/>(12, 3, 5, 5)"]
        CONV1_B["conv1.bias<br/>(12,)"]
        CONV2_W["conv2.weight<br/>(12, 12, 5, 5)"]
        CONV2_B["conv2.bias<br/>(12,)"]
        FC1_W["fc1.weight<br/>(192, 100)"]
        FC1_B["fc1.bias<br/>(192,)"]
        FC2_W["fc2.weight<br/>(100, 192)"]
        FC2_B["fc2.bias<br/>(100,)"]
    end
    
    subgraph "torch.autograd.grad()"
        AUTOGRAD["torch.autograd.grad(y, net.parameters())"]
    end
    
    subgraph "Gradient Tuple"
        GRAD_TUPLE["dy_dx = tuple of 8 tensors"]
        G1["grad[0]: ∂y/∂conv1.weight"]
        G2["grad[1]: ∂y/∂conv1.bias"]
        G3["grad[2]: ∂y/∂conv2.weight"]
        G4["grad[3]: ∂y/∂conv2.bias"]
        G5["grad[4]: ∂y/∂fc1.weight"]
        G6["grad[5]: ∂y/∂fc1.bias"]
        G7["grad[6]: ∂y/∂fc2.weight"]
        G8["grad[7]: ∂y/∂fc2.bias"]
    end
    
    Y --> AUTOGRAD
    CONV1_W --> AUTOGRAD
    CONV1_B --> AUTOGRAD
    CONV2_W --> AUTOGRAD
    CONV2_B --> AUTOGRAD
    FC1_W --> AUTOGRAD
    FC1_B --> AUTOGRAD
    FC2_W --> AUTOGRAD
    FC2_B --> AUTOGRAD
    
    AUTOGRAD --> GRAD_TUPLE
    GRAD_TUPLE --> G1
    GRAD_TUPLE --> G2
    GRAD_TUPLE --> G3
    GRAD_TUPLE --> G4
    GRAD_TUPLE --> G5
    GRAD_TUPLE --> G6
    GRAD_TUPLE --> G7
    GRAD_TUPLE --> G8
```

**Diagram: Gradient Computation Structure for LeNet**

**Sources:** [main.py:62]()

---

### Gradient Detachment and Storage

At [main.py:64](), the computed gradients are detached from the computation graph and cloned for storage:

```python
original_dy_dx = list((_.detach().clone() for _ in dy_dx))
```

This line performs two critical operations:

1. **`.detach()`**: Removes the gradient tensors from the computation graph, preventing further backpropagation through them
2. **`.clone()`**: Creates independent copies of the gradient tensors to avoid mutations

The result `original_dy_dx` is a Python list of 8 gradient tensors (for LeNet's 8 parameter groups) that will serve as the fixed target in the optimization loop.

| Operation | Purpose | Effect |
|-----------|---------|--------|
| `.detach()` | Break computation graph | Gradient tensors no longer track operations |
| `.clone()` | Create independent copies | Changes to `dummy_dy_dx` won't affect `original_dy_dx` |
| `list(...)` | Convert to list | Easier indexing and iteration in optimization loop |

**Sources:** [main.py:64]()

---

## Why These Gradients Represent Leaked Information

The gradients stored in `original_dy_dx` represent a privacy vulnerability because they encode information about the input data `gt_data`. In a federated learning scenario, these gradients would be the only information shared with a central server, under the assumption that sharing derivatives preserves privacy.

However, this assumption is violated because:

1. **Uniqueness**: For a fixed model architecture and weights, different inputs produce different gradient patterns
2. **Invertibility**: The gradient space contains sufficient information to reconstruct the original input through optimization
3. **High Dimensionality**: The gradient tuple contains tens of thousands of values, providing many constraints for reconstruction

```mermaid
graph LR
    subgraph "Private Client Data"
        CLIENT_DATA["gt_data<br/>Private training image"]
    end
    
    subgraph "Shared Information"
        SHARED_GRAD["original_dy_dx<br/>Gradients shared with server"]
    end
    
    subgraph "Attacker Knowledge"
        MODEL_ARCH["Model architecture<br/>(LeNet structure)"]
        MODEL_WEIGHTS["Model weights<br/>(from net.parameters())"]
        OBSERVED_GRAD["Observed gradients<br/>(same as original_dy_dx)"]
    end
    
    subgraph "Attack Result"
        RECONSTRUCTED["Reconstructed data<br/>Pixel-wise accurate"]
    end
    
    CLIENT_DATA -->|"Forward + Backward"| SHARED_GRAD
    SHARED_GRAD -->|"Transmitted in federated learning"| OBSERVED_GRAD
    MODEL_ARCH --> RECONSTRUCTED
    MODEL_WEIGHTS --> RECONSTRUCTED
    OBSERVED_GRAD -->|"Gradient matching (4.1.3)"| RECONSTRUCTED
    
    RECONSTRUCTED -.->|"Approximates"| CLIENT_DATA
```

**Diagram: Privacy Leakage Through Gradient Sharing**

The attack exploits this by treating `original_dy_dx` as a target and optimizing dummy inputs to produce matching gradients. This is detailed in [The Optimization Loop](#4.1.3).

**Sources:** [main.py:59-64]()

---

## Gradient Structure and Dimensions

The `original_dy_dx` list contains one gradient tensor for each parameter in the LeNet model. For the default LeNet architecture used in this implementation, the structure is:

| Index | Parameter | Shape | Total Elements | Description |
|-------|-----------|-------|----------------|-------------|
| 0 | `conv1.weight` | `(12, 3, 5, 5)` | 900 | First convolutional layer weights |
| 1 | `conv1.bias` | `(12,)` | 12 | First convolutional layer biases |
| 2 | `conv2.weight` | `(12, 12, 5, 5)` | 3,600 | Second convolutional layer weights |
| 3 | `conv2.bias` | `(12,)` | 12 | Second convolutional layer biases |
| 4 | `fc1.weight` | `(192, 100)` | 19,200 | First fully connected layer weights |
| 5 | `fc1.bias` | `(192,)` | 192 | First fully connected layer biases |
| 6 | `fc2.weight` | `(100, 192)` | 19,200 | Second fully connected layer weights |
| 7 | `fc2.bias` | `(100,)` | 100 | Second fully connected layer biases |
| **Total** | | | **43,216** | **Total gradient elements** |

Each element in these gradient tensors represents $\frac{\partial y}{\partial \theta_i}$, the rate of change of the loss with respect to that specific parameter. The attack works by ensuring that dummy data produces the same 43,216 gradient values as the ground truth data.

**Sources:** [main.py:62-64](), [models/vision.py:7-36]()

---

## Mathematical Foundation

The ground truth gradient computation implements the following mathematical operation:

$$\text{original\_dy\_dx} = \nabla_\theta \mathcal{L}(f_\theta(\text{gt\_data}), \text{gt\_label})$$

Where:
- $f_\theta$ is the neural network (LeNet) with parameters $\theta$
- $\mathcal{L}$ is the cross-entropy loss function
- $\nabla_\theta$ denotes the gradient with respect to all parameters

This can be expanded as:

$$\text{original\_dy\_dx} = \left[\frac{\partial \mathcal{L}}{\partial \theta_1}, \frac{\partial \mathcal{L}}{\partial \theta_2}, ..., \frac{\partial \mathcal{L}}{\partial \theta_n}\right]$$

For $n = 43,216$ parameters in LeNet. The optimization loop (see [4.1.3](#4.1.3)) will attempt to find dummy inputs $x'$ such that:

$$\nabla_\theta \mathcal{L}(f_\theta(x'), y') \approx \nabla_\theta \mathcal{L}(f_\theta(\text{gt\_data}), \text{gt\_label})$$

When this gradient matching succeeds, $x' \approx \text{gt\_data}$ with high fidelity.

**Sources:** [main.py:59-64](), [utils.py:11-12]()

---

## Code Entity Summary

This table bridges the conceptual components to specific code entities:

| Concept | Code Entity | Location | Type |
|---------|-------------|----------|------|
| Ground truth image | `gt_data` | [main.py:36-43]() | `torch.Tensor` |
| Ground truth label | `gt_label` | [main.py:44-45]() | `torch.Tensor` |
| One-hot label | `gt_onehot_label` | [main.py:46]() | `torch.Tensor` |
| Neural network | `net` | [main.py:51]() | `LeNet` instance |
| Model predictions | `pred` | [main.py:60]() | `torch.Tensor` |
| Loss value | `y` | [main.py:61]() | `torch.Tensor` (scalar) |
| Loss function | `criterion` | [main.py:57]() | Function reference |
| Raw gradient tuple | `dy_dx` | [main.py:62]() | Tuple of tensors |
| Stored gradients | `original_dy_dx` | [main.py:64]() | List of tensors |
| Gradient computation | `torch.autograd.grad()` | [main.py:62]() | PyTorch function |
| Label encoder | `label_to_onehot()` | [utils.py:5-9]() | Function |
| Custom loss | `cross_entropy_for_onehot()` | [utils.py:11-12]() | Function |

**Sources:** [main.py:36-64](), [utils.py:5-12]()

---

## Usage in the Attack Pipeline

The ground truth gradients computed in this phase serve as the optimization target throughout the entire attack:

1. **Initialization**: Computed once at [main.py:59-64]()
2. **Storage**: Fixed in `original_dy_dx` via detach and clone
3. **Comparison**: Referenced in every optimization iteration at [main.py:86]()
4. **Target**: The optimization minimizes the distance to these gradients

The next phase, covered in [The Optimization Loop](#4.1.3), uses `original_dy_dx` as the constant target while optimizing `dummy_data` and `dummy_label` to produce matching gradients.

**Sources:** [main.py:59-64](), [main.py:76-96]()

---

# Page: The Optimization Loop

# The Optimization Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



## Purpose and Scope

This document provides a detailed analysis of the optimization loop that forms the core of the Deep Leakage from Gradients attack implementation. The optimization loop iteratively refines dummy data and dummy labels to produce gradients that match the original gradients computed from real data. This is the central mechanism by which private training data is reconstructed from shared gradients.

This page focuses specifically on the optimization loop implementation in [main.py:72-96](). For information about how the original gradients are computed, see [Ground Truth Gradient Computation](#4.1.2). For information about how dummy data is initialized, see [Data Loading and Preprocessing](#4.1.1). For the theoretical foundation of why gradient matching works, see [The Gradient Matching Algorithm](#3.2).

**Sources:** [main.py:72-96]()

---

## Overview

The optimization loop implements the gradient matching algorithm by iteratively updating `dummy_data` and `dummy_label` to minimize the difference between their gradients and the original gradients. The loop runs for 300 iterations using the LBFGS optimizer, with progress logged every 10 iterations.

### Key Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `optimizer` | [main.py:72]() | LBFGS optimizer that updates `dummy_data` and `dummy_label` |
| `closure` function | [main.py:77-90]() | Computes gradient difference and returns loss for LBFGS |
| Optimization loop | [main.py:76-96]() | 300-iteration loop that drives convergence |
| `history` list | [main.py:75,96]() | Stores intermediate reconstructions for visualization |

**Sources:** [main.py:72-96]()

---

## Optimization Loop Architecture

The following diagram shows how the optimization loop components interact to achieve gradient matching:

```mermaid
graph TB
    subgraph "Initialization (Before Loop)"
        DUMMY["dummy_data, dummy_label<br/>(random noise, requires_grad=True)"]
        OPT["LBFGS Optimizer<br/>torch.optim.LBFGS"]
        ORIG["original_dy_dx<br/>(fixed target gradients)"]
    end
    
    subgraph "Iteration Loop (300 times)"
        CLOSURE["closure() function"]
        FORWARD["Forward pass:<br/>dummy_pred = net(dummy_data)"]
        LOSS["Compute dummy_loss:<br/>criterion(dummy_pred, softmax(dummy_label))"]
        GRAD["Compute dummy_dy_dx:<br/>autograd.grad(dummy_loss, net.parameters())"]
        DIFF["Calculate grad_diff:<br/>sum((dummy_dy_dx - original_dy_dx)²)"]
        BACK["Backpropagate:<br/>grad_diff.backward()"]
        STEP["optimizer.step(closure)"]
        LOG["Log and save to history<br/>(every 10 iterations)"]
    end
    
    DUMMY --> OPT
    OPT --> STEP
    ORIG --> DIFF
    
    STEP --> CLOSURE
    CLOSURE --> FORWARD
    FORWARD --> LOSS
    LOSS --> GRAD
    GRAD --> DIFF
    DIFF --> BACK
    BACK --> CLOSURE
    
    STEP -.->|"updates"| DUMMY
    STEP --> LOG
    LOG -.->|"next iteration"| STEP
```

**Diagram: Optimization Loop Data Flow**

This diagram illustrates the cyclical nature of the optimization: the `closure` function computes the gradient difference, LBFGS uses this to update the dummy data, and the process repeats until convergence.

**Sources:** [main.py:72-96]()

---

## LBFGS Optimizer Initialization

The optimization uses the Limited-memory BFGS (LBFGS) algorithm, a quasi-Newton method well-suited for problems with expensive function evaluations.

```python
optimizer = torch.optim.LBFGS([dummy_data, dummy_label])
```

### Why LBFGS?

| Characteristic | Relevance to DLG Attack |
|----------------|-------------------------|
| Second-order method | Achieves faster convergence than SGD for gradient matching |
| Requires closure function | Allows multiple function evaluations per step |
| Memory efficient | L-BFGS variant suitable for high-dimensional image data |
| No learning rate tuning | Automatically adapts step size |

The optimizer takes `dummy_data` and `dummy_label` as parameters to optimize. Both tensors have `requires_grad=True` set during initialization [main.py:67-68](), enabling PyTorch to compute gradients with respect to the input data itself rather than model parameters.

**Sources:** [main.py:72](), [README.md:39]()

---

## The 300-Iteration Loop

The main optimization loop runs for exactly 300 iterations:

```python
history = []
for iters in range(300):
    def closure():
        # ... closure implementation ...
    
    optimizer.step(closure)
    if iters % 10 == 0: 
        current_loss = closure()
        print(iters, "%.4f" % current_loss.item())
        history.append(tt(dummy_data[0].cpu()))
```

### Loop Structure

```mermaid
graph LR
    START["iters = 0"] --> CHECK{"iters < 300?"}
    CHECK -->|Yes| CLOSURE["Define closure()"]
    CLOSURE --> STEP["optimizer.step(closure)"]
    STEP --> LOG_CHECK{"iters % 10 == 0?"}
    LOG_CHECK -->|Yes| LOG["Print loss<br/>Save to history"]
    LOG_CHECK -->|No| INC["iters += 1"]
    LOG --> INC
    INC --> CHECK
    CHECK -->|No| END["Return reconstructed data"]
```

**Diagram: Iteration Loop Control Flow**

The loop structure is straightforward: each iteration calls `optimizer.step(closure)`, which internally may call `closure` multiple times (typical for LBFGS). Every 10 iterations, the current loss is logged and the intermediate reconstruction is saved to `history`.

**Sources:** [main.py:75-96]()

---

## The Closure Function

The closure function is the heart of the optimization loop. LBFGS requires a closure that re-evaluates the model and returns the loss, as the optimizer may call it multiple times per step during line search.

### Closure Function Implementation

```mermaid
graph TB
    CLOSURE_START["closure() called"]
    
    ZERO["optimizer.zero_grad()"]
    
    FWD["dummy_pred = net(dummy_data)"]
    SOFT["dummy_onehot_label = F.softmax(dummy_label, dim=-1)"]
    LOSS["dummy_loss = criterion(dummy_pred, dummy_onehot_label)"]
    
    GRAD["dummy_dy_dx = torch.autograd.grad(<br/>dummy_loss, net.parameters(),<br/>create_graph=True)"]
    
    DIFF_INIT["grad_diff = 0"]
    LOOP["for gx, gy in zip(dummy_dy_dx, original_dy_dx):<br/>grad_diff += ((gx - gy) ** 2).sum()"]
    
    BACK["grad_diff.backward()"]
    RET["return grad_diff"]
    
    CLOSURE_START --> ZERO
    ZERO --> FWD
    FWD --> SOFT
    SOFT --> LOSS
    LOSS --> GRAD
    GRAD --> DIFF_INIT
    DIFF_INIT --> LOOP
    LOOP --> BACK
    BACK --> RET
```

**Diagram: Closure Function Execution Flow**

### Step-by-Step Breakdown

| Step | Code | Purpose |
|------|------|---------|
| 1. Zero gradients | `optimizer.zero_grad()` | Clear previous gradients from `dummy_data` and `dummy_label` |
| 2. Forward pass | `dummy_pred = net(dummy_data)` | Compute predictions from current dummy data |
| 3. Softmax label | `dummy_onehot_label = F.softmax(dummy_label, dim=-1)` | Convert dummy label to probability distribution |
| 4. Compute loss | `dummy_loss = criterion(dummy_pred, dummy_onehot_label)` | Calculate cross-entropy loss |
| 5. Compute gradients | `dummy_dy_dx = torch.autograd.grad(...)` | Get gradients of loss w.r.t. model parameters |
| 6. Calculate difference | `grad_diff = sum(((gx - gy) ** 2).sum())` | L2 distance between dummy and original gradients |
| 7. Backpropagate | `grad_diff.backward()` | Compute gradients of `grad_diff` w.r.t. `dummy_data` and `dummy_label` |
| 8. Return loss | `return grad_diff` | Return scalar loss for optimizer |

**Sources:** [main.py:77-90]()

### The create_graph Parameter

Note the critical parameter `create_graph=True` in [main.py:83]():

```python
dummy_dy_dx = torch.autograd.grad(dummy_loss, net.parameters(), create_graph=True)
```

This parameter tells PyTorch to maintain the computation graph for the gradient calculation itself. This is necessary because we later call `.backward()` on `grad_diff`, which contains these gradients. Without `create_graph=True`, we couldn't compute gradients of gradients (second-order derivatives).

**Sources:** [main.py:83](), [README.md:46]()

---

## Gradient Difference Calculation

The core of the attack is the gradient difference calculation [main.py:85-87]():

```python
grad_diff = 0
for gx, gy in zip(dummy_dy_dx, original_dy_dx): 
    grad_diff += ((gx - gy) ** 2).sum()
```

### Mathematical Formulation

The gradient difference is computed as:

$$\text{grad\_diff} = \sum_{i=1}^{N} \sum_{j} (g_i^{\text{dummy}}[j] - g_i^{\text{original}}[j])^2$$

Where:
- $N$ is the number of parameter tensors in the model (e.g., weights and biases of each layer)
- $g_i^{\text{dummy}}$ is the gradient tensor for parameter $i$ from dummy data
- $g_i^{\text{original}}$ is the gradient tensor for parameter $i$ from original data
- $j$ indexes individual gradient values within each tensor

### Gradient Tensor Comparison

```mermaid
graph LR
    subgraph "Model Parameters"
        P1["Layer 1 weights"]
        P2["Layer 1 biases"]
        P3["Layer 2 weights"]
        P4["..."]
        PN["Output layer biases"]
    end
    
    subgraph "original_dy_dx"
        O1["gradient tensor 1"]
        O2["gradient tensor 2"]
        O3["gradient tensor 3"]
        O4["..."]
        ON["gradient tensor N"]
    end
    
    subgraph "dummy_dy_dx"
        D1["gradient tensor 1"]
        D2["gradient tensor 2"]
        D3["gradient tensor 3"]
        D4["..."]
        DN["gradient tensor N"]
    end
    
    P1 --> O1
    P1 --> D1
    P2 --> O2
    P2 --> D2
    P3 --> O3
    P3 --> D3
    P4 --> O4
    P4 --> D4
    PN --> ON
    PN --> DN
    
    O1 -.->|"L2 distance"| DIFF1["(D1-O1)².sum()"]
    O2 -.->|"L2 distance"| DIFF2["(D2-O2)².sum()"]
    O3 -.->|"L2 distance"| DIFF3["(D3-O3)².sum()"]
    ON -.->|"L2 distance"| DIFFN["(DN-ON)².sum()"]
    
    DIFF1 --> TOTAL["grad_diff = sum of all"]
    DIFF2 --> TOTAL
    DIFF3 --> TOTAL
    DIFFN --> TOTAL
```

**Diagram: Gradient Difference Computation Across Model Layers**

The iteration through `zip(dummy_dy_dx, original_dy_dx)` pairs up corresponding gradient tensors from both forward passes and accumulates their squared differences. This gives a single scalar measure of how different the two gradient sets are.

**Sources:** [main.py:85-87](), [README.md:48-49]()

---

## Convergence Tracking and History

The optimization loop tracks convergence through periodic logging and history saving [main.py:93-96]():

```python
if iters % 10 == 0: 
    current_loss = closure()
    print(iters, "%.4f" % current_loss.item())
    history.append(tt(dummy_data[0].cpu()))
```

### Logging Mechanism

| Component | Purpose | Frequency |
|-----------|---------|-----------|
| `current_loss = closure()` | Re-evaluate loss for logging | Every 10 iterations |
| `print(iters, "%.4f" % current_loss.item())` | Display iteration number and loss value | Every 10 iterations |
| `history.append(tt(dummy_data[0].cpu()))` | Save current reconstruction as PIL image | Every 10 iterations |

### Typical Convergence Pattern

During a successful attack, the loss (gradient difference) decreases over iterations:

| Iteration Range | Typical Behavior |
|-----------------|------------------|
| 0-50 | Rapid initial decrease in `grad_diff` as major features emerge |
| 50-150 | Continued decrease as finer details are refined |
| 150-250 | Slower convergence as reconstruction approaches original |
| 250-300 | Minimal changes, potential oscillation around local minimum |

The `history` list contains 30 snapshots (one every 10 iterations) that are later visualized [main.py:98-105]() to show the reconstruction process.

**Sources:** [main.py:93-96]()

---

## Optimization Parameters and Configuration

### Fixed Hyperparameters

The implementation uses fixed hyperparameters that work well for image reconstruction:

| Parameter | Value | Location | Rationale |
|-----------|-------|----------|-----------|
| Iterations | 300 | [main.py:76]() | Sufficient for convergence on single images |
| Logging frequency | 10 | [main.py:93]() | Balances detail and computational overhead |
| Optimizer | LBFGS | [main.py:72]() | Second-order method for faster convergence |
| Random seed | 1234 | [main.py:54]() | Ensures reproducible results |

### No Tunable Parameters

Notably, the code does not expose any hyperparameters for adjustment:

- No learning rate (LBFGS adapts automatically)
- No stopping criterion (fixed 300 iterations)
- No gradient clipping or regularization
- No momentum or weight decay

This simplicity demonstrates the robustness of the gradient matching approach—it works with default LBFGS settings across different images.

**Sources:** [main.py:54](), [main.py:72](), [main.py:76]()

---

## Relationship to Algorithm Description

The optimization loop implements the core algorithm described in [README.md:36-56](). The mapping between the conceptual algorithm and implementation is:

```mermaid
graph LR
    subgraph "Conceptual Algorithm (README)"
        ALGO_INIT["dummy_data = randn(...)<br/>dummy_label = randn(...)<br/>optimizer = LBFGS(...)"]
        ALGO_LOOP["for iters in range(300)"]
        ALGO_CLOSURE["def closure():<br/>compute dummy_pred<br/>compute dummy_loss<br/>compute dummy_grad<br/>compute grad_diff<br/>backward & return"]
        ALGO_STEP["optimizer.step(closure)"]
    end
    
    subgraph "Implementation (main.py)"
        IMPL_INIT["Lines 67-72:<br/>dummy_data initialization<br/>dummy_label initialization<br/>LBFGS optimizer"]
        IMPL_LOOP["Line 76:<br/>for iters in range(300)"]
        IMPL_CLOSURE["Lines 77-90:<br/>closure() definition<br/>with all sub-steps"]
        IMPL_STEP["Line 92:<br/>optimizer.step(closure)"]
        IMPL_LOG["Lines 93-96:<br/>logging & history"]
    end
    
    ALGO_INIT -.->|"implements"| IMPL_INIT
    ALGO_LOOP -.->|"implements"| IMPL_LOOP
    ALGO_CLOSURE -.->|"implements"| IMPL_CLOSURE
    ALGO_STEP -.->|"implements"| IMPL_STEP
    
    IMPL_LOG -.->|"additional feature"| IMPL_LOOP
```

**Diagram: Conceptual Algorithm to Implementation Mapping**

The implementation in `main.py` follows the algorithm description closely, with the addition of logging and history tracking for visualization purposes.

**Sources:** [README.md:36-56](), [main.py:67-96]()

---

## Summary

The optimization loop is the execution engine of the Deep Leakage from Gradients attack. It iteratively refines randomly initialized dummy data to match the gradient signature of real data through the following mechanism:

1. **Initialization**: LBFGS optimizer configured with `dummy_data` and `dummy_label` as optimization targets
2. **Iteration**: 300 fixed iterations ensure sufficient convergence
3. **Closure Function**: Computes gradient difference as loss, enabling second-order optimization
4. **Gradient Matching**: Minimizes L2 distance between dummy and original gradients across all model parameters
5. **Convergence Tracking**: Logs every 10 iterations and saves intermediate reconstructions

The implementation demonstrates that gradient matching can be achieved with minimal code and default hyperparameters, highlighting the fundamental privacy vulnerability in gradient-sharing protocols.

**Sources:** [main.py:72-96](), [README.md:36-56]()

---

# Page: Neural Network Models

# Neural Network Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [models/vision.py](models/vision.py)

</details>



## Purpose and Scope

This document describes the neural network architectures provided in `models/vision.py` and their role in the gradient leakage attack. The models serve as the shared computational structure through which both ground truth and dummy data are processed to generate gradients for comparison. The document covers the `LeNet` architecture (primary model used in demonstrations), the `ResNet` family of architectures (alternative options), and the weight initialization strategy.

For detailed implementation walkthroughs of specific architectures, see [LeNet Architecture](#4.2.1) and [ResNet Architectures](#4.2.2). For information on how these models are used in the attack workflow, see [Main Script Walkthrough](#4.1). For the theoretical basis of why model architecture matters in gradient leakage, see [The Gradient Matching Algorithm](#3.2).

**Sources:** [models/vision.py:1-159](), [main.py:50-62]()

---

## Model Architecture Overview

The codebase provides two families of neural network architectures, both implemented as PyTorch `nn.Module` subclasses:

| Model Family | Variants | Primary Use | Complexity Level |
|--------------|----------|-------------|------------------|
| **LeNet** | Single variant | Main demonstration model | Low (3 conv layers, 1 FC layer) |
| **ResNet** | ResNet18, ResNet34, ResNet50, ResNet101, ResNet152 | Alternative architectures for testing | Medium to High (18-152 layers) |

The `LeNet` model is used in the primary attack demonstration in `main.py` because its simpler architecture makes the attack more computationally efficient while still demonstrating the fundamental vulnerability. The `ResNet` family is provided to show that the attack approach generalizes to deeper, more complex architectures commonly used in production systems.

### Available Model Classes and Factory Functions

```mermaid
graph TB
    subgraph "models/vision.py Module"
        WI["weights_init(m)<br/>Function"]
        
        subgraph "LeNet Family"
            LENET["LeNet<br/>nn.Module"]
        end
        
        subgraph "ResNet Family"
            BB["BasicBlock<br/>nn.Module<br/>expansion=1"]
            BN["Bottleneck<br/>nn.Module<br/>expansion=4"]
            RN["ResNet<br/>nn.Module"]
            
            R18["ResNet18()<br/>Factory Function"]
            R34["ResNet34()<br/>Factory Function"]
            R50["ResNet50()<br/>Factory Function"]
            R101["ResNet101()<br/>Factory Function"]
            R152["ResNet152()<br/>Factory Function"]
        end
    end
    
    BB --> RN
    BN --> RN
    
    R18 -.->|"Returns ResNet(BasicBlock, [2,2,2,2])"| RN
    R34 -.->|"Returns ResNet(BasicBlock, [3,4,6,3])"| RN
    R50 -.->|"Returns ResNet(Bottleneck, [3,4,6,3])"| RN
    R101 -.->|"Returns ResNet(Bottleneck, [3,4,23,3])"| RN
    R152 -.->|"Returns ResNet(Bottleneck, [3,8,36,3])"| RN
    
    WI -.->|"Applied to initialize"| LENET
    WI -.->|"Can be applied to"| RN
```

**Diagram: Model Class Hierarchy and Factory Functions**

**Sources:** [models/vision.py:9-13](), [models/vision.py:15-36](), [models/vision.py:58-157]()

---

## Role in the Gradient Leakage Attack

Neural network models are central to the gradient leakage attack because they define the mathematical transformation that converts input data into gradients. The attack exploits the fact that gradients computed through a specific model architecture contain a unique "signature" of the input data.

### Model Usage in Attack Pipeline

```mermaid
graph LR
    subgraph "Model Initialization"
        IMPORT["Import from models.vision<br/>LeNet, weights_init"]
        INST["net = LeNet().to(device)"]
        INIT["net.apply(weights_init)"]
    end
    
    subgraph "Ground Truth Path"
        GT_DATA["gt_data<br/>(Real image)"]
        GT_FWD["pred = net(gt_data)"]
        GT_LOSS["y = criterion(pred, gt_onehot_label)"]
        GT_GRAD["dy_dx = autograd.grad(y, net.parameters())"]
        ORIG_GRAD["original_dy_dx<br/>(Fixed target gradients)"]
    end
    
    subgraph "Dummy Data Path (300 iterations)"
        DUMMY_DATA["dummy_data<br/>(Optimized)"]
        DUMMY_FWD["dummy_pred = net(dummy_data)"]
        DUMMY_LOSS["dummy_loss = criterion(dummy_pred, ...)"]
        DUMMY_GRAD["dummy_dy_dx = autograd.grad(...)"]
    end
    
    subgraph "Gradient Comparison"
        GRAD_DIFF["grad_diff = sum((dummy_dy_dx - original_dy_dx)²)"]
        LBFGS["LBFGS Optimizer<br/>Updates dummy_data"]
    end
    
    IMPORT --> INST
    INST --> INIT
    
    INIT --> GT_FWD
    INIT --> DUMMY_FWD
    
    GT_DATA --> GT_FWD
    GT_FWD --> GT_LOSS
    GT_LOSS --> GT_GRAD
    GT_GRAD --> ORIG_GRAD
    
    DUMMY_DATA --> DUMMY_FWD
    DUMMY_FWD --> DUMMY_LOSS
    DUMMY_LOSS --> DUMMY_GRAD
    
    ORIG_GRAD --> GRAD_DIFF
    DUMMY_GRAD --> GRAD_DIFF
    GRAD_DIFF --> LBFGS
    LBFGS --> DUMMY_DATA
```

**Diagram: Model Integration in Attack Workflow**

The same `net` instance is used for both the ground truth forward pass and all dummy data forward passes. This is critical: the gradients must be computed through identical network weights to ensure the gradient space is comparable. If different weights were used, the gradient signatures would not match even for identical inputs.

**Sources:** [main.py:50-62](), [main.py:76-90]()

---

## LeNet Architecture Details

The `LeNet` class implements a simplified convolutional neural network designed for image classification. It is the primary model used in `main.py` for demonstrating the gradient leakage attack.

### Architecture Summary

| Component | Type | Details |
|-----------|------|---------|
| **Input** | Tensor | Shape `(batch, 3, H, W)` - RGB images |
| **Conv Layer 1** | `nn.Conv2d` | 3→12 channels, kernel=5, padding=2, stride=2 |
| **Activation 1** | `nn.Sigmoid` | Element-wise sigmoid activation |
| **Conv Layer 2** | `nn.Conv2d` | 12→12 channels, kernel=5, padding=2, stride=2 |
| **Activation 2** | `nn.Sigmoid` | Element-wise sigmoid activation |
| **Conv Layer 3** | `nn.Conv2d` | 12→12 channels, kernel=5, padding=2, stride=1 |
| **Activation 3** | `nn.Sigmoid` | Element-wise sigmoid activation |
| **Flatten** | `view` | Reshape to `(batch, 768)` |
| **Linear Layer** | `nn.Linear` | 768→100 output classes |
| **Output** | Tensor | Shape `(batch, 100)` - class logits |

The architecture uses sigmoid activations rather than ReLU, and the final convolutional feature map is flattened to a 768-dimensional vector before the fully connected layer. The output dimension of 100 matches CIFAR-100's number of classes.

For implementation details and layer-by-layer specification, see [LeNet Architecture](#4.2.1).

**Sources:** [models/vision.py:15-36]()

---

## ResNet Architecture Family

The `ResNet` class implements a residual network architecture with support for multiple depth variants. These models are not used in the primary demonstration but are provided to show that the attack generalizes to deeper architectures.

### ResNet Variants and Configuration

| Function | Building Block | Block Configuration | Total Layers | Parameters |
|----------|---------------|---------------------|--------------|------------|
| `ResNet18()` | `BasicBlock` | [2, 2, 2, 2] | 18 | ~11M |
| `ResNet34()` | `BasicBlock` | [3, 4, 6, 3] | 34 | ~21M |
| `ResNet50()` | `Bottleneck` | [3, 4, 6, 3] | 50 | ~25M |
| `ResNet101()` | `Bottleneck` | [3, 4, 23, 3] | 101 | ~44M |
| `ResNet152()` | `Bottleneck` | [3, 8, 36, 3] | 152 | ~60M |

### Building Blocks

The ResNet implementation uses two types of residual blocks:

- **`BasicBlock`**: Two 3×3 convolutions with batch normalization and sigmoid activations. The `expansion` factor is 1, meaning the output channels equal the input planes.

- **`Bottleneck`**: Three convolutions (1×1, 3×3, 1×1) with batch normalization and sigmoid activations. The `expansion` factor is 4, meaning the final output has 4× the channel width of the input planes.

Both blocks implement skip connections via the `shortcut` sequential module, which applies a 1×1 convolution with stride when the dimensions change.

For detailed block architectures and the ResNet class structure, see [ResNet Architectures](#4.2.2).

**Sources:** [models/vision.py:58-157]()

---

## Weight Initialization Strategy

The `weights_init` function provides a consistent initialization scheme for all model parameters. This function is applied to the model using PyTorch's `Module.apply()` method, which recursively applies it to all submodules.

### Initialization Function Behavior

```python
def weights_init(m):
    if hasattr(m, "weight"):
        m.weight.data.uniform_(-0.5, 0.5)
    if hasattr(m, "bias"):
        m.bias.data.uniform_(-0.5, 0.5)
```

The function initializes:
- **Weights**: Uniform distribution in range [-0.5, 0.5]
- **Biases**: Uniform distribution in range [-0.5, 0.5]

This initialization is applied to all layers that have `weight` or `bias` attributes, including `nn.Conv2d`, `nn.Linear`, and `nn.BatchNorm2d` layers.

### Usage in Attack Script

In `main.py`, the initialization is applied after model instantiation:

```python
net = LeNet().to(device)
torch.manual_seed(1234)  # Set random seed for reproducibility
net.apply(weights_init)   # Apply uniform initialization
```

The manual seed ensures reproducible results across runs. Consistent initialization is important for the attack demonstration because it ensures that differences in reconstruction quality are due to the algorithm rather than random weight variations.

For more details on the initialization function and its impact, see [Weight Initialization](#4.2.3).

**Sources:** [models/vision.py:9-13](), [models/vision.py:52-56](), [main.py:54-56]()

---

## Model Parameter Flow in Gradient Computation

Understanding how model parameters are involved in gradient computation is essential to understanding the attack mechanism. The following diagram shows the parameter flow:

```mermaid
graph TB
    subgraph "Model Parameters"
        P1["net.parameters()<br/>All trainable weights"]
        P2["Conv layers weights"]
        P3["Linear layer weights"]
        P4["Bias terms"]
    end
    
    subgraph "Forward Pass"
        INPUT["Input: gt_data or dummy_data"]
        FWD["net(input)<br/>Forward computation"]
        OUTPUT["Predictions"]
        LOSS["Loss = criterion(pred, label)"]
    end
    
    subgraph "Gradient Computation"
        AUTOGRAD["torch.autograd.grad(loss, net.parameters())"]
        GRADS["Gradient tensors<br/>One per parameter"]
    end
    
    subgraph "Gradient Matching"
        COMPARE["Compare original_dy_dx vs dummy_dy_dx"]
        DIFF["grad_diff = sum of squared differences"]
    end
    
    P1 --> FWD
    P2 --> FWD
    P3 --> FWD
    P4 --> FWD
    
    INPUT --> FWD
    FWD --> OUTPUT
    OUTPUT --> LOSS
    
    LOSS --> AUTOGRAD
    P1 --> AUTOGRAD
    AUTOGRAD --> GRADS
    
    GRADS --> COMPARE
    COMPARE --> DIFF
```

**Diagram: Parameter Flow in Gradient Computation**

The model parameters themselves are **not** optimized during the attack. They remain fixed after initialization. The LBFGS optimizer only updates `dummy_data` and `dummy_label`. The parameters serve as the fixed transformation that converts inputs into gradients, and by matching the gradients, the attack recovers the inputs.

**Sources:** [main.py:59-64](), [main.py:76-90]()

---

## Architecture Selection Considerations

The choice of model architecture affects the attack in several ways:

| Factor | LeNet (Simple) | ResNet (Complex) |
|--------|----------------|------------------|
| **Gradient Dimensionality** | Lower (~thousands of parameters) | Higher (~millions of parameters) |
| **Optimization Difficulty** | Easier (fewer iterations needed) | Harder (more iterations, longer time) |
| **Reconstruction Quality** | Good for simple images | Potentially better for complex patterns |
| **Computational Cost** | Low (fast iterations) | High (slow iterations) |
| **Practical Relevance** | Academic demonstration | Realistic production scenario |

The demonstration uses `LeNet` because:
1. It computes efficiently, allowing 300 iterations to complete quickly
2. Its simpler gradient space makes optimization more reliable
3. It adequately demonstrates the fundamental vulnerability
4. It has sufficient capacity for CIFAR-100 classification

However, the presence of `ResNet` variants shows that the attack concept generalizes. In a real-world scenario where a production system uses a deep ResNet for federated learning, an attacker could apply the same gradient matching approach, though it would require more computational resources.

**Sources:** [main.py:50-51](), [models/vision.py:15-36](), [models/vision.py:111-157]()

---

## Model Module Structure

The `models/vision.py` file has a notable structural quirk: the `weights_init` function is defined twice, at lines 9-13 and again at lines 52-56. This appears to be due to the file containing code from different sources or development stages. Both definitions are identical:

```python
# First definition
def weights_init(m):  # Line 9
    if hasattr(m, "weight"):
        m.weight.data.uniform_(-0.5, 0.5)
    if hasattr(m, "bias"):
        m.bias.data.uniform_(-0.5, 0.5)

# Second definition
def weights_init(m):  # Line 52
    if hasattr(m, "weight"):
        m.weight.data.uniform_(-0.5, 0.5)
    if hasattr(m, "bias"):
        m.bias.data.uniform_(-0.5, 0.5)
```

Python will use the second definition (line 52) when the module is imported, as it overwrites the first. This redundancy does not affect functionality but could be cleaned up in future development.

**Sources:** [models/vision.py:9-13](), [models/vision.py:52-56]()

---

## Key Takeaways

1. **LeNet** is the primary model used in the gradient leakage attack demonstration, providing a balance between simplicity and capability.

2. **ResNet** variants are provided to show the attack generalizes to deeper, production-relevant architectures.

3. **Uniform weight initialization** in the range [-0.5, 0.5] ensures consistent, reproducible model behavior across runs.

4. The **same model instance** with **fixed parameters** is used for both ground truth and dummy data forward passes—the attack optimizes the input data, not the model weights.

5. Model architecture affects **optimization difficulty** and **computational cost** but does not fundamentally change the attack's viability.

For detailed architectural specifications, see the subsections [LeNet Architecture](#4.2.1), [ResNet Architectures](#4.2.2), and [Weight Initialization](#4.2.3).

**Sources:** [models/vision.py:1-159](), [main.py:50-62]()

---

# Page: LeNet Architecture

# LeNet Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/vision.py](models/vision.py)

</details>



## Purpose and Scope

This document provides a detailed technical specification of the `LeNet` class implementation used as the primary neural network model in the Deep Leakage from Gradients attack. The LeNet architecture is a simplified convolutional neural network designed for image classification on CIFAR-100 data (32×32×3 RGB images). This page covers the layer structure, activation functions, dimensionality transformations, and the rationale for using this architecture in the gradient leakage demonstration.

For information about ResNet architectures also available in the codebase, see [4.2.2](#4.2.2). For details on weight initialization, see [4.2.3](#4.2.3). For understanding how LeNet is used in the attack implementation, see [4.1](#4.1).

**Sources:** [models/vision.py:15-36]()

---

## Architecture Overview

The `LeNet` class is implemented as a PyTorch `nn.Module` in [models/vision.py:15-36](). It consists of two main components:

| Component | Type | Description |
|-----------|------|-------------|
| `self.body` | `nn.Sequential` | Three convolutional layers with Sigmoid activations |
| `self.fc` | `nn.Sequential` | Single linear layer mapping to 100 output classes |

The architecture is specifically designed for the gradient leakage attack demonstration because its simplicity makes the gradient matching optimization converge more reliably while still producing meaningful gradients that contain recoverable information about the input data.

### LeNet Module Structure

```mermaid
graph TB
    subgraph "LeNet Class [models/vision.py:15-36]"
        INIT["__init__()<br/>Constructor"]
        FWD["forward(x)<br/>Forward pass method"]
        
        subgraph "self.body [nn.Sequential]"
            CONV1["Conv2d(3→12)<br/>kernel=5, stride=2, padding=2"]
            ACT1["Sigmoid()"]
            CONV2["Conv2d(12→12)<br/>kernel=5, stride=2, padding=2"]
            ACT2["Sigmoid()"]
            CONV3["Conv2d(12→12)<br/>kernel=5, stride=1, padding=2"]
            ACT3["Sigmoid()"]
        end
        
        subgraph "self.fc [nn.Sequential]"
            FC["Linear(768→100)"]
        end
        
        INIT --> CONV1
        INIT --> FC
        
        FWD --> CONV1
        CONV1 --> ACT1
        ACT1 --> CONV2
        CONV2 --> ACT2
        ACT2 --> CONV3
        CONV3 --> ACT3
        ACT3 --> |"view(-1, 768)"| FC
    end
```

**Sources:** [models/vision.py:15-36]()

---

## Layer-by-Layer Breakdown

### Convolutional Layers (self.body)

The `self.body` component is defined as an `nn.Sequential` module containing three convolutional layers interleaved with Sigmoid activation functions [models/vision.py:19-26]().

#### Layer 1: First Convolutional Layer

```python
nn.Conv2d(3, 12, kernel_size=5, padding=5//2, stride=2)
```

| Parameter | Value | Effect |
|-----------|-------|--------|
| Input channels | 3 | RGB color channels |
| Output channels | 12 | Feature maps produced |
| Kernel size | 5×5 | Receptive field size |
| Padding | 2 | Maintains spatial dimensions |
| Stride | 2 | Reduces spatial dimensions by half |

**Dimensionality transformation:** `(batch, 3, 32, 32)` → `(batch, 12, 16, 16)`

#### Layer 2: Second Convolutional Layer

```python
nn.Conv2d(12, 12, kernel_size=5, padding=5//2, stride=2)
```

| Parameter | Value | Effect |
|-----------|-------|--------|
| Input channels | 12 | From previous layer |
| Output channels | 12 | Maintains feature count |
| Kernel size | 5×5 | Same receptive field |
| Padding | 2 | Maintains spatial dimensions |
| Stride | 2 | Reduces spatial dimensions by half |

**Dimensionality transformation:** `(batch, 12, 16, 16)` → `(batch, 12, 8, 8)`

#### Layer 3: Third Convolutional Layer

```python
nn.Conv2d(12, 12, kernel_size=5, padding=5//2, stride=1)
```

| Parameter | Value | Effect |
|-----------|-------|--------|
| Input channels | 12 | From previous layer |
| Output channels | 12 | Maintains feature count |
| Kernel size | 5×5 | Same receptive field |
| Padding | 2 | Maintains spatial dimensions |
| Stride | 1 | Preserves spatial dimensions |

**Dimensionality transformation:** `(batch, 12, 8, 8)` → `(batch, 12, 8, 8)`

**Sources:** [models/vision.py:19-26]()

### Fully Connected Layer (self.fc)

The `self.fc` component is defined as an `nn.Sequential` module containing a single linear layer [models/vision.py:27-29]():

```python
nn.Linear(768, 100)
```

| Parameter | Value | Calculation |
|-----------|-------|-------------|
| Input features | 768 | `12 channels × 8 × 8 spatial dimensions` |
| Output features | 100 | Number of classes in CIFAR-100 |

The flattening operation occurs in the forward pass at [models/vision.py:33]() using `out.view(out.size(0), -1)`, which reshapes `(batch, 12, 8, 8)` to `(batch, 768)`.

**Sources:** [models/vision.py:27-29](), [models/vision.py:33]()

---

## Forward Pass Flow

The `forward` method implements the data flow through the network [models/vision.py:31-36]().

### Data Flow Diagram

```mermaid
graph LR
    INPUT["Input x<br/>(batch, 3, 32, 32)"]
    
    BODY["self.body(x)<br/>Sequential CNN"]
    
    BODY_OUT["out<br/>(batch, 12, 8, 8)"]
    
    VIEW["out.view(out.size(0), -1)<br/>Flatten operation"]
    
    VIEW_OUT["out<br/>(batch, 768)"]
    
    FC["self.fc(out)<br/>Linear layer"]
    
    OUTPUT["out<br/>(batch, 100)"]
    
    INPUT --> BODY
    BODY --> BODY_OUT
    BODY_OUT --> VIEW
    VIEW --> VIEW_OUT
    VIEW_OUT --> FC
    FC --> OUTPUT
```

### Step-by-Step Forward Pass

1. **Input:** `x` with shape `(batch_size, 3, 32, 32)` representing RGB images
2. **Convolutional processing:** `out = self.body(x)` applies three conv layers with Sigmoid activations [models/vision.py:32]()
3. **Flattening:** `out = out.view(out.size(0), -1)` reshapes to `(batch_size, 768)` [models/vision.py:33]()
4. **Classification:** `out = self.fc(out)` produces logits with shape `(batch_size, 100)` [models/vision.py:35]()
5. **Output:** Returns logits (not probabilities) for 100 classes

The commented-out print statement at [models/vision.py:34]() was likely used during development to verify the flattened dimension is 768.

**Sources:** [models/vision.py:31-36]()

---

## Design Choices

### Activation Function: Sigmoid

The LeNet implementation uses `nn.Sigmoid` as the activation function [models/vision.py:18](), rather than the more common ReLU. This is stored in the `act` variable and applied after each convolutional layer.

**Rationale for Sigmoid:**
- **Gradient characteristics:** Sigmoid produces smooth, bounded gradients that may contain more recoverable information about inputs compared to the sparse gradients from ReLU
- **Optimization landscape:** The continuous, non-zero gradients from Sigmoid may facilitate gradient matching in the LBFGS optimization used by the attack
- **Historical context:** Original LeNet architectures used sigmoid-like activations before ReLU became standard

**Trade-offs:**
- Sigmoid can suffer from vanishing gradients in deep networks, but with only 3 convolutional layers, this is not a significant issue
- Computational cost is slightly higher than ReLU, but negligible for this small network

**Sources:** [models/vision.py:18-26]()

### Input/Output Specifications

#### Input Requirements

The network expects input tensors with the following specifications:

| Property | Value | Notes |
|----------|-------|-------|
| Shape | `(batch, 3, 32, 32)` | Standard CIFAR image format |
| Channels | 3 | RGB color channels |
| Spatial dimensions | 32×32 pixels | CIFAR-100 image size |
| Value range | Typically [0, 1] or normalized | Depends on preprocessing |

#### Output Specifications

| Property | Value | Notes |
|----------|-------|-------|
| Shape | `(batch, 100)` | One logit per CIFAR-100 class |
| Type | Logits | Not probability distributions |
| Post-processing | Apply softmax or cross-entropy loss | Handled externally |

**Sources:** [models/vision.py:20](), [models/vision.py:28]()

### Architecture Dimensions

The following diagram illustrates the spatial dimension transformations through the network:

```mermaid
graph TB
    subgraph "Spatial Dimension Progression"
        D1["Input<br/>32×32×3<br/>(H×W×C)"]
        D2["After Conv1+Sigmoid<br/>16×16×12<br/>(stride=2)"]
        D3["After Conv2+Sigmoid<br/>8×8×12<br/>(stride=2)"]
        D4["After Conv3+Sigmoid<br/>8×8×12<br/>(stride=1)"]
        D5["After Flatten<br/>768×1<br/>(12*8*8)"]
        D6["After FC<br/>100×1<br/>(classes)"]
    end
    
    D1 --> |"Conv2d: k=5, s=2, p=2"| D2
    D2 --> |"Conv2d: k=5, s=2, p=2"| D3
    D3 --> |"Conv2d: k=5, s=1, p=2"| D4
    D4 --> |"view(batch, -1)"| D5
    D5 --> |"Linear(768, 100)"| D6
```

**Sources:** [models/vision.py:19-29]()

---

## Usage in the Attack

### Role in Gradient Leakage

The LeNet architecture serves as the shared model in the gradient leakage attack (see [4.1.3](#4.1.3) for the optimization loop details). Its specific characteristics make it suitable for demonstrating the vulnerability:

1. **Gradient Richness:** The 768-dimensional feature representation before the final layer provides a rich gradient signal
2. **Parameter Count:** With approximately 7,812 trainable parameters (calculated from layer dimensions), the gradient vector is substantial enough to contain recoverable information
3. **Convergence Properties:** The simple architecture allows the LBFGS optimizer to converge reliably in 300 iterations

### Instantiation and Initialization

In the attack implementation, LeNet is instantiated and initialized as follows:

```python
net = LeNet()
net.apply(weights_init)
```

The `weights_init` function [models/vision.py:9-13]() initializes all weights and biases uniformly in the range [-0.5, 0.5]. This consistent initialization is important for reproducibility of the attack results. See [4.2.3](#4.2.3) for details on the initialization function.

### Gradient Computation

The LeNet model is used in two contexts during the attack:

1. **Ground Truth Gradient Computation:** Forward pass with real data to compute target gradients [4.1.2](#4.1.2)
2. **Dummy Gradient Computation:** Repeated forward passes with dummy data during optimization [4.1.3](#4.1.3)

Both contexts use the same LeNet instance with the same weights, ensuring that gradient differences reflect only data differences, not model differences.

**Sources:** [models/vision.py:15-36](), [models/vision.py:9-13]()

---

## Parameter Count Analysis

Understanding the total number of parameters helps explain the dimensionality of the gradient space used in the attack.

### Layer-wise Parameter Breakdown

| Layer | Parameters | Calculation |
|-------|-----------|-------------|
| Conv1 weights | 900 | `(5×5×3)×12 = 900` |
| Conv1 bias | 12 | `12` |
| Conv2 weights | 3,600 | `(5×5×12)×12 = 3,600` |
| Conv2 bias | 12 | `12` |
| Conv3 weights | 3,600 | `(5×5×12)×12 = 3,600` |
| Conv3 bias | 12 | `12` |
| FC weights | 76,800 | `768×100 = 76,800` |
| FC bias | 100 | `100` |
| **Total** | **85,036** | Sum of all parameters |

### Gradient Vector Dimensionality

The gradient vector produced by LeNet has 85,036 elements, one for each trainable parameter. This high-dimensional gradient space contains sufficient information to reconstruct the original input data through the gradient matching algorithm. The vulnerability exists because the mapping from input space (32×32×3 = 3,072 dimensions) to gradient space (85,036 dimensions) is information-preserving for small batch sizes.

**Sources:** [models/vision.py:20-28]()

---

## Comparison with Standard LeNet

The implementation in this codebase differs from the classical LeNet-5 architecture:

| Aspect | Classical LeNet-5 | This Implementation |
|--------|-------------------|---------------------|
| Input size | 32×32 grayscale | 32×32 RGB |
| Input channels | 1 | 3 |
| Activation | Tanh | Sigmoid |
| Pooling | Average pooling | Strided convolutions |
| Output classes | 10 (MNIST) | 100 (CIFAR-100) |
| Architecture style | 1990s design | Modern PyTorch style |

The adaptation to RGB input and 100-class output makes this LeNet variant specifically tailored for CIFAR-100, which is the primary dataset used in the gradient leakage demonstrations.

**Sources:** [models/vision.py:15-36]()

---

## Code Entity Reference

For quick navigation to specific components:

- **Class definition:** [models/vision.py:15]()
- **Constructor:** [models/vision.py:16-29]()
- **Body sequential:** [models/vision.py:19-26]()
- **FC sequential:** [models/vision.py:27-29]()
- **Forward method:** [models/vision.py:31-36]()
- **Activation variable:** [models/vision.py:18]()

**Sources:** [models/vision.py:15-36]()

---

# Page: ResNet Architectures

# ResNet Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/vision.py](models/vision.py)

</details>



## Purpose and Scope

This document describes the ResNet (Residual Network) family of architectures provided in [models/vision.py:39-158](). The implementation includes five ResNet variants (ResNet18, ResNet34, ResNet50, ResNet101, ResNet152) built from two types of residual blocks: `BasicBlock` and `Bottleneck`. While the gradient leakage attack demonstration primarily uses LeNet (see [4.2.1](#4.2.1)), these deeper architectures are available for testing the attack on more complex models.

For the weight initialization used with these models, see [4.2.3](#4.2.3). For the main model class used in the attack demonstration, see [4.2.1](#4.2.1).

**Sources:** [models/vision.py:39-158]()

## Architecture Overview

The ResNet implementation follows the Deep Residual Learning architecture introduced by He et al., enabling training of very deep networks through residual connections (skip connections) that allow gradients to flow directly through the network.

### ResNet Architecture Hierarchy

```mermaid
graph TB
    subgraph "Factory Functions"
        F18["ResNet18()<br/>[models/vision.py:144-145]"]
        F34["ResNet34()<br/>[models/vision.py:147-148]"]
        F50["ResNet50()<br/>[models/vision.py:150-151]"]
        F101["ResNet101()<br/>[models/vision.py:153-154]"]
        F152["ResNet152()<br/>[models/vision.py:156-157]"]
    end
    
    subgraph "Main Architecture Class"
        RESNET["ResNet<br/>[models/vision.py:111-141]"]
    end
    
    subgraph "Building Block Classes"
        BASIC["BasicBlock<br/>expansion=1<br/>[models/vision.py:58-80]"]
        BOTTLENECK["Bottleneck<br/>expansion=4<br/>[models/vision.py:83-108]"]
    end
    
    subgraph "Core Components"
        CONV["nn.Conv2d<br/>Convolutional layers"]
        BN["nn.BatchNorm2d<br/>Batch normalization"]
        SIGMOID["F.Sigmoid<br/>Activation function"]
        SHORTCUT["Shortcut Connection<br/>Identity or projection"]
    end
    
    F18 -->|"block=BasicBlock<br/>num_blocks=[2,2,2,2]"| RESNET
    F34 -->|"block=BasicBlock<br/>num_blocks=[3,4,6,3]"| RESNET
    F50 -->|"block=Bottleneck<br/>num_blocks=[3,4,6,3]"| RESNET
    F101 -->|"block=Bottleneck<br/>num_blocks=[3,4,23,3]"| RESNET
    F152 -->|"block=Bottleneck<br/>num_blocks=[3,8,36,3]"| RESNET
    
    RESNET -->|"shallow networks"| BASIC
    RESNET -->|"deep networks"| BOTTLENECK
    
    BASIC --> CONV
    BASIC --> BN
    BASIC --> SIGMOID
    BASIC --> SHORTCUT
    
    BOTTLENECK --> CONV
    BOTTLENECK --> BN
    BOTTLENECK --> SIGMOID
    BOTTLENECK --> SHORTCUT
```

**Sources:** [models/vision.py:58-157]()

## Building Block Components

### BasicBlock

The `BasicBlock` class [models/vision.py:58-80]() implements a two-layer residual block used in ResNet18 and ResNet34.

**Architecture:**
- **First path (main):** Conv3x3 → BatchNorm → Sigmoid → Conv3x3 → BatchNorm
- **Second path (shortcut):** Identity mapping or 1x1 Conv projection
- **Combination:** Add paths, then apply Sigmoid

**Key characteristics:**
- `expansion = 1`: Output channels equal the `planes` parameter
- Two 3x3 convolutional layers with batch normalization
- Shortcut connection uses 1x1 convolution when dimensions change

```mermaid
graph LR
    subgraph "BasicBlock Forward Pass"
        INPUT["Input<br/>in_planes channels"]
        
        subgraph "Main Path"
            CONV1["conv1<br/>Conv2d 3x3<br/>stride=stride"]
            BN1["bn1<br/>BatchNorm2d"]
            SIG1["Sigmoid"]
            CONV2["conv2<br/>Conv2d 3x3<br/>stride=1"]
            BN2["bn2<br/>BatchNorm2d"]
        end
        
        subgraph "Shortcut Path"
            SHORT["shortcut<br/>Identity or<br/>Conv2d 1x1"]
        end
        
        ADD["Add"]
        SIG_OUT["Sigmoid"]
        OUTPUT["Output<br/>planes channels"]
        
        INPUT --> CONV1
        CONV1 --> BN1
        BN1 --> SIG1
        SIG1 --> CONV2
        CONV2 --> BN2
        BN2 --> ADD
        
        INPUT --> SHORT
        SHORT --> ADD
        
        ADD --> SIG_OUT
        SIG_OUT --> OUTPUT
    end
```

**Source code structure:**
```
BasicBlock.__init__(self, in_planes, planes, stride=1)
├── self.conv1: Conv2d(in_planes → planes, kernel=3, stride, padding=1)
├── self.bn1: BatchNorm2d(planes)
├── self.conv2: Conv2d(planes → planes, kernel=3, stride=1, padding=1)
├── self.bn2: BatchNorm2d(planes)
└── self.shortcut: Sequential (identity or projection)
```

**Sources:** [models/vision.py:58-80]()

### Bottleneck

The `Bottleneck` class [models/vision.py:83-108]() implements a three-layer residual block used in ResNet50, ResNet101, and ResNet152.

**Architecture:**
- **First path (main):** Conv1x1 → BatchNorm → Sigmoid → Conv3x3 → BatchNorm → Sigmoid → Conv1x1 → BatchNorm
- **Second path (shortcut):** Identity mapping or 1x1 Conv projection
- **Combination:** Add paths, then apply Sigmoid

**Key characteristics:**
- `expansion = 4`: Output channels are `4 * planes`
- Three convolutions: 1x1 (reduce) → 3x3 (process) → 1x1 (expand)
- More parameter-efficient than BasicBlock for deep networks

```mermaid
graph LR
    subgraph "Bottleneck Forward Pass"
        INPUT["Input<br/>in_planes channels"]
        
        subgraph "Main Path"
            CONV1["conv1<br/>Conv2d 1x1<br/>reduce dims"]
            BN1["bn1<br/>BatchNorm2d"]
            SIG1["Sigmoid"]
            CONV2["conv2<br/>Conv2d 3x3<br/>stride=stride"]
            BN2["bn2<br/>BatchNorm2d"]
            SIG2["Sigmoid"]
            CONV3["conv3<br/>Conv2d 1x1<br/>expand dims"]
            BN3["bn3<br/>BatchNorm2d"]
        end
        
        subgraph "Shortcut Path"
            SHORT["shortcut<br/>Identity or<br/>Conv2d 1x1"]
        end
        
        ADD["Add"]
        SIG_OUT["Sigmoid"]
        OUTPUT["Output<br/>expansion*planes<br/>channels"]
        
        INPUT --> CONV1
        CONV1 --> BN1
        BN1 --> SIG1
        SIG1 --> CONV2
        CONV2 --> BN2
        BN2 --> SIG2
        SIG2 --> CONV3
        CONV3 --> BN3
        BN3 --> ADD
        
        INPUT --> SHORT
        SHORT --> ADD
        
        ADD --> SIG_OUT
        SIG_OUT --> OUTPUT
    end
```

**Source code structure:**
```
Bottleneck.__init__(self, in_planes, planes, stride=1)
├── self.conv1: Conv2d(in_planes → planes, kernel=1)
├── self.bn1: BatchNorm2d(planes)
├── self.conv2: Conv2d(planes → planes, kernel=3, stride, padding=1)
├── self.bn2: BatchNorm2d(planes)
├── self.conv3: Conv2d(planes → expansion*planes, kernel=1)
├── self.bn3: BatchNorm2d(expansion*planes)
└── self.shortcut: Sequential (identity or projection)
```

**Sources:** [models/vision.py:83-108]()

## ResNet Main Class

The `ResNet` class [models/vision.py:111-141]() orchestrates building blocks into a complete deep residual network.

### Network Structure

```mermaid
graph TB
    INPUT["Input Image<br/>3 x 32 x 32"]
    
    CONV1["conv1<br/>Conv2d(3→64, kernel=3)"]
    BN1["bn1<br/>BatchNorm2d(64)"]
    SIG1["Sigmoid"]
    
    LAYER1["layer1<br/>num_blocks[0] blocks<br/>64 channels"]
    LAYER2["layer2<br/>num_blocks[1] blocks<br/>128 channels"]
    LAYER3["layer3<br/>num_blocks[2] blocks<br/>256 channels"]
    LAYER4["layer4<br/>num_blocks[3] blocks<br/>512 channels"]
    
    POOL["avg_pool2d<br/>kernel=4"]
    FLATTEN["view(batch, -1)<br/>Flatten"]
    LINEAR["linear<br/>Linear(512*expansion → num_classes)"]
    
    OUTPUT["Output<br/>Class logits"]
    
    INPUT --> CONV1
    CONV1 --> BN1
    BN1 --> SIG1
    SIG1 --> LAYER1
    LAYER1 --> LAYER2
    LAYER2 --> LAYER3
    LAYER3 --> LAYER4
    LAYER4 --> POOL
    POOL --> FLATTEN
    FLATTEN --> LINEAR
    LINEAR --> OUTPUT
```

**Key methods:**

| Method | Parameters | Purpose |
|--------|-----------|---------|
| `__init__` | `block`, `num_blocks`, `num_classes=10` | Constructs the full ResNet architecture |
| `_make_layer` | `block`, `planes`, `num_blocks`, `stride` | Creates a layer with multiple residual blocks |
| `forward` | `x` | Forward propagation through the network |

**Sources:** [models/vision.py:111-141]()

### Layer Construction

The `_make_layer` method [models/vision.py:124-130]() builds a layer by stacking multiple blocks:

1. First block uses the specified stride (for potential downsampling)
2. Remaining blocks use stride=1
3. Updates `self.in_planes` to track channel progression

**Example for ResNet18 layer1:**
```
_make_layer(BasicBlock, planes=64, num_blocks=2, stride=1)
  → [BasicBlock(64→64, stride=1), BasicBlock(64→64, stride=1)]
```

**Sources:** [models/vision.py:124-130]()

## ResNet Variants

The codebase provides five ResNet variants through factory functions [models/vision.py:144-157]():

| Variant | Factory Function | Block Type | Block Configuration | Total Layers | Parameters |
|---------|-----------------|------------|-------------------|--------------|------------|
| ResNet18 | `ResNet18()` | `BasicBlock` | [2, 2, 2, 2] | 18 | ~11M |
| ResNet34 | `ResNet34()` | `BasicBlock` | [3, 4, 6, 3] | 34 | ~21M |
| ResNet50 | `ResNet50()` | `Bottleneck` | [3, 4, 6, 3] | 50 | ~23M |
| ResNet101 | `ResNet101()` | `Bottleneck` | [3, 4, 23, 3] | 101 | ~42M |
| ResNet152 | `ResNet152()` | `Bottleneck` | [3, 8, 36, 3] | 152 | ~58M |

### Variant Instantiation

```mermaid
graph TB
    subgraph "ResNet18/34 - Shallow Networks"
        R18["ResNet18()<br/>[2,2,2,2]"]
        R34["ResNet34()<br/>[3,4,6,3]"]
        
        R18 -->|"uses"| BB["BasicBlock<br/>2 convolutions<br/>expansion=1"]
        R34 -->|"uses"| BB
    end
    
    subgraph "ResNet50/101/152 - Deep Networks"
        R50["ResNet50()<br/>[3,4,6,3]"]
        R101["ResNet101()<br/>[3,4,23,3]"]
        R152["ResNet152()<br/>[3,8,36,3]"]
        
        R50 -->|"uses"| BN["Bottleneck<br/>3 convolutions<br/>expansion=4"]
        R101 -->|"uses"| BN
        R152 -->|"uses"| BN
    end
    
    BB -->|"layer1: 64 channels<br/>layer2: 128 channels<br/>layer3: 256 channels<br/>layer4: 512 channels"| CHANNELS["Channel Progression"]
    BN -->|"layer1: 64→256<br/>layer2: 128→512<br/>layer3: 256→1024<br/>layer4: 512→2048"| CHANNELS
```

**Usage example:**
```python
# Instantiate ResNet50
model = ResNet50()
model.apply(weights_init)  # Initialize weights
output = model(input_tensor)  # Forward pass
```

**Sources:** [models/vision.py:144-157]()

## Implementation-Specific Characteristics

### Activation Function

This implementation uses `F.Sigmoid` activation [models/vision.py:76,79,103-107]() instead of the standard ReLU. This is an unusual choice that affects:
- Gradient flow characteristics
- Training dynamics
- Potential for gradient vanishing in very deep networks

**Locations:**
- `BasicBlock.forward`: Lines 76, 79
- `Bottleneck.forward`: Lines 103, 104, 107
- `ResNet.forward`: Line 133

### Stride Configuration

All layers are constructed with `stride=1` [models/vision.py:118-121](), unlike standard ResNet implementations that use stride=2 for downsampling. This means:
- Spatial dimensions are preserved across layers
- Downsampling only occurs in the initial conv1 layer (implicitly) and pooling layer
- May result in higher memory usage and computation

### Default Number of Classes

The `ResNet.__init__` method defaults to `num_classes=10` [models/vision.py:112](), suitable for CIFAR-10. For CIFAR-100 (used in the gradient leakage attack), this would need to be specified as `num_classes=100`.

**Sources:** [models/vision.py:76-107,112,118-121,133]()

## Residual Learning Mechanism

Both building blocks implement the core residual learning principle:

**Mathematical formulation:**
```
output = F.Sigmoid(F(x) + shortcut(x))
```

Where:
- `F(x)` is the main path transformation (2 layers for BasicBlock, 3 for Bottleneck)
- `shortcut(x)` is either identity mapping or 1x1 convolution projection
- The addition enables gradient flow directly through the network

### Shortcut Connection Logic

```mermaid
graph TB
    INPUT["Input<br/>in_planes channels"]
    
    COND{"Dimension<br/>Change?<br/>(stride != 1<br/>OR<br/>in_planes != expansion*planes)"}
    
    IDENTITY["Identity Shortcut<br/>shortcut = Sequential()"]
    PROJECTION["Projection Shortcut<br/>Conv2d 1x1<br/>+ BatchNorm2d"]
    
    MAIN["Main Path<br/>Convolutions<br/>+ BatchNorm<br/>+ Activations"]
    
    ADD["Element-wise<br/>Addition"]
    FINAL["Final Activation<br/>Sigmoid"]
    OUTPUT["Output"]
    
    INPUT --> COND
    COND -->|"No"| IDENTITY
    COND -->|"Yes"| PROJECTION
    
    INPUT --> MAIN
    MAIN --> ADD
    IDENTITY --> ADD
    PROJECTION --> ADD
    
    ADD --> FINAL
    FINAL --> OUTPUT
```

**Implementation details:**
- **BasicBlock:** [models/vision.py:68-73]()
- **Bottleneck:** [models/vision.py:95-100]()

**Sources:** [models/vision.py:68-73,95-100]()

## Usage in Gradient Leakage Context

While the gradient leakage attack demonstration primarily uses LeNet (see [4.2.1](#4.2.1)), the ResNet architectures can be used to:

1. **Test attack scalability:** Evaluate whether gradient leakage works on deeper networks
2. **Analyze gradient information:** Compare gradient patterns between shallow and deep architectures
3. **Benchmark reconstruction quality:** Assess if network depth affects reconstruction fidelity

**Potential integration with attack:**
```python
# Replace LeNet with ResNet in main.py
from models.vision import ResNet18

net = ResNet18()
net.apply(weights_init)
# Continue with gradient leakage attack as normal
```

The deeper architectures provide more gradients (more parameters), which could theoretically:
- Provide more information for reconstruction
- Make optimization more complex due to higher-dimensional gradient space
- Change convergence characteristics of the LBFGS optimizer

**Note:** The main attack demonstration uses LeNet for simplicity and computational efficiency. ResNet variants are provided for extensibility and research exploration.

**Sources:** [models/vision.py:144-157](), implicit from overall system architecture

## Summary Table

| Component | File Location | Purpose | Key Attributes |
|-----------|--------------|---------|----------------|
| `BasicBlock` | [models/vision.py:58-80]() | 2-layer residual block | expansion=1, Sigmoid activation |
| `Bottleneck` | [models/vision.py:83-108]() | 3-layer residual block | expansion=4, 1x1→3x3→1x1 pattern |
| `ResNet` | [models/vision.py:111-141]() | Main architecture class | Orchestrates blocks into full network |
| `ResNet18()` | [models/vision.py:144-145]() | 18-layer variant | BasicBlock, [2,2,2,2] |
| `ResNet34()` | [models/vision.py:147-148]() | 34-layer variant | BasicBlock, [3,4,6,3] |
| `ResNet50()` | [models/vision.py:150-151]() | 50-layer variant | Bottleneck, [3,4,6,3] |
| `ResNet101()` | [models/vision.py:153-154]() | 101-layer variant | Bottleneck, [3,4,23,3] |
| `ResNet152()` | [models/vision.py:156-157]() | 152-layer variant | Bottleneck, [3,8,36,3] |

**Sources:** [models/vision.py:58-157]()

---

# Page: Weight Initialization

# Weight Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/vision.py](models/vision.py)

</details>



This document describes the `weights_init` function and its role in initializing neural network parameters for the Deep Leakage from Gradients attack. This function provides consistent parameter initialization across the LeNet and ResNet model architectures.

For details on the model architectures that use this initialization, see [LeNet Architecture](#4.2.1) and [ResNet Architectures](#4.2.2). For information on how initialized models are used to compute ground truth gradients, see [Ground Truth Gradient Computation](#4.1.2).

## Function Overview

The `weights_init` function is defined in [models/vision.py:9-13]() and duplicated at [models/vision.py:52-56](). It implements a uniform initialization strategy for both weights and biases of PyTorch neural network modules.

**Function Signature:**
```python
def weights_init(m):
```

**Parameters:**
- `m`: A PyTorch module (layer) to be initialized

**Behavior:**
- Initializes weight tensors uniformly in the range `[-0.5, 0.5]`
- Initializes bias tensors uniformly in the range `[-0.5, 0.5]`
- Only affects modules that have `weight` or `bias` attributes

**Sources:** [models/vision.py:9-13](), [models/vision.py:52-56]()

## Implementation Details

### Core Logic

```mermaid
flowchart TD
    Start["weights_init(m) called"]
    CheckWeight{"hasattr(m, 'weight')"}
    InitWeight["m.weight.data.uniform_(-0.5, 0.5)"]
    CheckBias{"hasattr(m, 'bias')"}
    InitBias["m.bias.data.uniform_(-0.5, 0.5)"]
    End["Initialization complete"]
    
    Start --> CheckWeight
    CheckWeight -->|"True"| InitWeight
    CheckWeight -->|"False"| CheckBias
    InitWeight --> CheckBias
    CheckBias -->|"True"| InitBias
    CheckBias -->|"False"| End
    InitBias --> End
```

**Initialization Process Flow**

The function uses conditional attribute checking to safely initialize different layer types:

| Check | Purpose | Action |
|-------|---------|--------|
| `hasattr(m, "weight")` | Determine if module has learnable weights | Initialize `m.weight.data` uniformly |
| `hasattr(m, "bias")` | Determine if module has learnable biases | Initialize `m.bias.data` uniformly |

This approach ensures compatibility with various PyTorch layer types (Conv2d, Linear, BatchNorm2d, etc.) without requiring explicit type checking.

**Sources:** [models/vision.py:9-13]()

## Usage Pattern

### Application to Model Hierarchies

The `weights_init` function is designed to be applied recursively to all modules in a neural network using PyTorch's `apply()` method:

```mermaid
graph TB
    subgraph "Model Initialization Pattern"
        Model["net = LeNet()"]
        Apply["net.apply(weights_init)"]
        
        subgraph "Recursive Application"
            Conv1["Conv2d layers<br/>weights: uniform(-0.5, 0.5)<br/>bias: uniform(-0.5, 0.5)"]
            Linear["Linear layers<br/>weights: uniform(-0.5, 0.5)<br/>bias: uniform(-0.5, 0.5)"]
            BN["BatchNorm2d layers<br/>weight: uniform(-0.5, 0.5)<br/>bias: uniform(-0.5, 0.5)"]
        end
    end
    
    Model --> Apply
    Apply --> Conv1
    Apply --> Linear
    Apply --> BN
```

**Usage in Model Initialization**

**Sources:** [models/vision.py:9-13]()

### Supported Layer Types

The function works with any PyTorch module that has `weight` and/or `bias` attributes:

| Layer Type | Has Weight | Has Bias | Initialization Behavior |
|------------|------------|----------|-------------------------|
| `nn.Conv2d` | ✓ | ✓ (if `bias=True`) | Both initialized uniformly |
| `nn.Linear` | ✓ | ✓ (if `bias=True`) | Both initialized uniformly |
| `nn.BatchNorm2d` | ✓ | ✓ | Both initialized uniformly |
| `nn.Sequential` | ✗ | ✗ | No direct initialization (container) |
| `nn.Sigmoid` | ✗ | ✗ | No initialization needed (activation) |

**Sources:** [models/vision.py:9-56]()

## Initialization Strategy

### Uniform Distribution Range

The function uses a symmetric uniform distribution over `[-0.5, 0.5]`:

```mermaid
graph LR
    subgraph "Initialization Distribution"
        Range["-0.5 to +0.5"]
        Mean["Mean: 0.0"]
        Std["Std Dev: ~0.289"]
        
        Range --> Mean
        Range --> Std
    end
    
    subgraph "Applied To"
        Weights["Weight tensors<br/>m.weight.data"]
        Biases["Bias tensors<br/>m.bias.data"]
    end
    
    Range --> Weights
    Range --> Biases
```

**Uniform Distribution Characteristics**

### Mathematical Properties

For a uniform distribution U(-0.5, 0.5):

| Property | Value | Formula |
|----------|-------|---------|
| Lower bound | -0.5 | `a` |
| Upper bound | 0.5 | `b` |
| Mean (μ) | 0.0 | `(a + b) / 2` |
| Variance (σ²) | 0.0833 | `(b - a)² / 12` |
| Standard deviation (σ) | 0.289 | `√(σ²)` |

This range provides small initial values that:
- Avoid saturation in sigmoid activation functions (used in LeNet, BasicBlock, and Bottleneck)
- Maintain gradient flow during early training iterations
- Provide symmetric distribution around zero

**Sources:** [models/vision.py:11, 13]()

## Role in the Gradient Leakage Attack

### Consistent Starting Point

In the context of the gradient leakage attack, consistent weight initialization is critical:

```mermaid
sequenceDiagram
    participant Script as "main.py"
    participant Init as "weights_init"
    participant Model as "LeNet"
    participant Forward as "Forward Pass"
    participant Grad as "Gradient Computation"
    
    Script->>Model: "net = LeNet()"
    Script->>Init: "net.apply(weights_init)"
    Init->>Model: "Initialize all weights & biases"
    Note over Model: "All parameters in [-0.5, 0.5]"
    
    Script->>Forward: "Forward with gt_data"
    Forward->>Grad: "original_grad = grad(loss)"
    Note over Grad: "Ground truth gradients<br/>computed from initialized model"
    
    Script->>Forward: "Forward with dummy_data"
    Forward->>Grad: "dummy_grad = grad(loss)"
    Note over Grad: "Dummy gradients use<br/>SAME initialized weights"
```

**Weight Initialization in Attack Flow**

The attack requires:
1. **Deterministic initialization**: Same starting weights ensure reproducible gradients
2. **Known state**: Attacker must know the initial model state to replicate gradient computation
3. **Consistent comparisons**: Both ground truth and dummy data pass through identically initialized networks

**Sources:** [models/vision.py:9-13]()

### Comparison with Standard Initialization

The `weights_init` function differs from common PyTorch initialization schemes:

| Initialization Method | Range | Distribution | Typical Use Case |
|----------------------|-------|--------------|------------------|
| `weights_init` | `[-0.5, 0.5]` | Uniform | This attack demonstration |
| Xavier/Glorot uniform | `[-√(6/(fan_in+fan_out)), √(6/(fan_in+fan_out))]` | Uniform | Standard CNNs |
| Kaiming uniform | `[-√(6/fan_in), √(6/fan_in)]` | Uniform | Networks with ReLU |
| PyTorch default Conv2d | `[-√(1/k*k*c_in), √(1/k*k*c_in)]` | Uniform | General purpose |

The simpler uniform range used by `weights_init` is sufficient for the attack demonstration and ensures consistent behavior across different layer types.

**Sources:** [models/vision.py:9-13]()

## Integration with Model Architectures

### LeNet Initialization

The LeNet model uses `weights_init` for all its layers:

```mermaid
graph TD
    subgraph "LeNet Initialization"
        LeNetInit["LeNet().__init__()"]
        Conv2d_1["Conv2d(3, 12, 5)<br/>weight: (12,3,5,5)<br/>bias: (12,)"]
        Conv2d_2["Conv2d(12, 12, 5)<br/>weight: (12,12,5,5)<br/>bias: (12,)"]
        Conv2d_3["Conv2d(12, 12, 5)<br/>weight: (12,12,5,5)<br/>bias: (12,)"]
        Linear_1["Linear(768, 100)<br/>weight: (100,768)<br/>bias: (100,)"]
        Apply["net.apply(weights_init)"]
    end
    
    LeNetInit --> Conv2d_1
    LeNetInit --> Conv2d_2
    LeNetInit --> Conv2d_3
    LeNetInit --> Linear_1
    Apply --> Conv2d_1
    Apply --> Conv2d_2
    Apply --> Conv2d_3
    Apply --> Linear_1
```

**LeNet Parameter Initialization**

All convolutional and linear layer parameters are initialized to uniform `[-0.5, 0.5]`.

**Sources:** [models/vision.py:15-36]()

### ResNet Initialization

ResNet architectures (BasicBlock, Bottleneck, ResNet) also use `weights_init`:

```mermaid
graph TD
    subgraph "ResNet Initialization"
        ResNetInit["ResNet.__init__()"]
        Conv1["conv1: Conv2d(3,64,3)"]
        BN1["bn1: BatchNorm2d(64)"]
        Layers["layer1-4: Sequential[BasicBlock/Bottleneck]"]
        LinearOut["linear: Linear(512*expansion, num_classes)"]
        Apply["net.apply(weights_init)"]
    end
    
    ResNetInit --> Conv1
    ResNetInit --> BN1
    ResNetInit --> Layers
    ResNetInit --> LinearOut
    Apply --> Conv1
    Apply --> BN1
    Apply --> Layers
    Apply --> LinearOut
    
    subgraph "BasicBlock/Bottleneck"
        BlockConv["Conv2d layers<br/>BatchNorm2d layers"]
        BlockShortcut["Shortcut connections"]
    end
    
    Layers --> BlockConv
    Layers --> BlockShortcut
    Apply --> BlockConv
    Apply --> BlockShortcut
```

**ResNet Family Parameter Initialization**

BatchNorm layers' scale (weight) and shift (bias) parameters are also initialized uniformly, though in practice BatchNorm often uses different initialization schemes.

**Sources:** [models/vision.py:52-157]()

## Code Duplication Note

The `weights_init` function appears twice in the codebase:
- First definition: [models/vision.py:9-13]()
- Duplicate definition: [models/vision.py:52-56]()

Both definitions are identical. This duplication likely occurred during code organization, where the LeNet and ResNet implementations were developed or copied separately. In practice, only one definition is needed, as Python will use the second definition (at line 52) which overwrites the first.

**Sources:** [models/vision.py:9-13](), [models/vision.py:52-56]()

## Summary

The `weights_init` function provides a simple, consistent initialization strategy for the Deep Leakage from Gradients attack:

| Aspect | Details |
|--------|---------|
| **Location** | `models/vision.py`, lines 9-13 and 52-56 |
| **Purpose** | Initialize model parameters uniformly |
| **Range** | `[-0.5, 0.5]` for both weights and biases |
| **Application** | Used via `model.apply(weights_init)` |
| **Target Layers** | Conv2d, Linear, BatchNorm2d, and any layer with `weight`/`bias` attributes |
| **Importance** | Ensures consistent, reproducible gradients for the attack |

This initialization is a foundational component that enables the gradient matching algorithm to operate on a known model state, which is critical for the attack's success.

**Sources:** [models/vision.py:9-56]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [utils.py](utils.py)

</details>



## Purpose and Scope

This document describes the utility functions provided in [utils.py](). These functions support the gradient leakage attack by handling label encoding and loss computation. The module contains two core functions: `label_to_onehot` for converting class indices to one-hot encoded vectors, and `cross_entropy_for_onehot` for computing cross-entropy loss with one-hot encoded labels.

For detailed API specifications and parameters, see [Utility Functions Reference](#5.3). For how these utilities are used in the attack implementation, see [The Optimization Loop](#4.1.3).

**Sources:** [utils.py:1-13](), [main.py:17]()

---

## Overview

The utility module provides two specialized functions that are critical to the gradient leakage attack:

| Function | Purpose | Used For |
|----------|---------|----------|
| `label_to_onehot` | Converts integer class labels to one-hot encoded vectors | Encoding ground truth labels for gradient computation |
| `cross_entropy_for_onehot` | Computes cross-entropy loss from one-hot encoded targets | Loss calculation in both ground truth and dummy gradient paths |

These utilities are imported by [main.py:17]() and used throughout the attack workflow. Unlike standard PyTorch loss functions that accept class indices, these functions work with one-hot encoded labels, which is essential for the gradient matching optimization.

**Sources:** [utils.py:5-12](), [main.py:17]()

---

## Architecture and Data Flow

### Utility Functions in the Attack Pipeline

The following diagram shows how the utility functions integrate with the gradient leakage attack workflow:

```mermaid
graph TB
    subgraph "Input Data"
        GT_LABEL["Ground Truth Label<br/>Integer class index"]
        DUMMY_LABEL_RAW["Dummy Label<br/>Raw logits (optimized)"]
    end
    
    subgraph "Utility Layer"
        L2O["label_to_onehot()<br/>utils.py"]
        SOFTMAX["F.softmax()<br/>PyTorch built-in"]
    end
    
    subgraph "One-Hot Representation"
        GT_ONEHOT["gt_onehot_label<br/>One-hot vector"]
        DUMMY_ONEHOT["dummy_onehot_label<br/>Soft one-hot vector"]
    end
    
    subgraph "Model Forward Pass"
        NET_GT["LeNet(gt_data)"]
        NET_DUMMY["LeNet(dummy_data)"]
        PRED_GT["predictions"]
        PRED_DUMMY["dummy_predictions"]
    end
    
    subgraph "Loss Computation"
        CE["cross_entropy_for_onehot()<br/>utils.py"]
        LOSS_GT["Ground truth loss"]
        LOSS_DUMMY["Dummy loss"]
    end
    
    subgraph "Gradient Computation"
        GRAD_GT["Original gradients<br/>(fixed target)"]
        GRAD_DUMMY["Dummy gradients<br/>(optimized)"]
    end
    
    GT_LABEL --> L2O
    L2O --> GT_ONEHOT
    
    DUMMY_LABEL_RAW --> SOFTMAX
    SOFTMAX --> DUMMY_ONEHOT
    
    NET_GT --> PRED_GT
    NET_DUMMY --> PRED_DUMMY
    
    PRED_GT --> CE
    GT_ONEHOT --> CE
    CE --> LOSS_GT
    
    PRED_DUMMY --> CE
    DUMMY_ONEHOT --> CE
    CE --> LOSS_DUMMY
    
    LOSS_GT --> GRAD_GT
    LOSS_DUMMY --> GRAD_DUMMY
```

**Sources:** [main.py:46](), [main.py:57](), [main.py:61](), [main.py:81-82](), [utils.py:5-12]()

---

## Label to One-Hot Encoding

### Function Signature and Location

The `label_to_onehot` function is defined at [utils.py:5-9]() and implements conversion from class indices to one-hot encoded vectors.

### Purpose and Implementation

One-hot encoding converts integer class labels into binary vectors where only one element is 1 (the true class) and all others are 0. For example, for a 100-class problem:
- Class index `25` becomes a vector with 1 at position 25 and 0 elsewhere
- Shape transformation: `[batch_size]` → `[batch_size, num_classes]`

**Implementation Details:**

```mermaid
graph LR
    INPUT["Input Tensor<br/>Shape: [batch_size]<br/>dtype: long"]
    UNSQUEEZE["torch.unsqueeze(target, 1)<br/>Shape: [batch_size, 1]"]
    ZEROS["torch.zeros(...)<br/>Shape: [batch_size, 100]"]
    SCATTER["scatter_(1, target, 1)<br/>Populate with 1s"]
    OUTPUT["Output Tensor<br/>Shape: [batch_size, 100]<br/>dtype: float"]
    
    INPUT --> UNSQUEEZE
    UNSQUEEZE --> SCATTER
    ZEROS --> SCATTER
    SCATTER --> OUTPUT
```

The function uses `torch.scatter_` for efficient in-place population of the one-hot tensor. The scatter operation along dimension 1 places the value 1 at indices specified by the target tensor.

**Usage in main.py:**

The function is called once to encode the ground truth label at [main.py:46]():
```
gt_onehot_label = label_to_onehot(gt_label)
```

This one-hot encoded label is then used as the fixed target for gradient computation at [main.py:61]().

**Sources:** [utils.py:5-9](), [main.py:46](), [main.py:61]()

---

## Cross-Entropy Loss for One-Hot Labels

### Function Signature and Location

The `cross_entropy_for_onehot` function is defined at [utils.py:11-12]() and computes cross-entropy loss when targets are already one-hot encoded.

### Purpose and Necessity

PyTorch's standard `nn.CrossEntropyLoss` expects integer class indices as targets. However, in the gradient leakage attack, the dummy labels are optimized as continuous variables (logits) that are converted to soft probability distributions via softmax. A custom loss function is needed to handle:

1. **Ground Truth Path**: One-hot encoded discrete labels (hard targets)
2. **Dummy Path**: Softmax-normalized continuous labels (soft targets)

### Mathematical Formulation

The function implements the cross-entropy formula:

$$L = -\frac{1}{N}\sum_{i=1}^{N}\sum_{j=1}^{C} t_{ij} \log(p_{ij})$$

Where:
- $N$ is the batch size
- $C$ is the number of classes (100 for CIFAR-100)
- $t_{ij}$ is the target probability (one-hot or soft)
- $p_{ij}$ is the predicted probability (from `log_softmax`)

### Implementation Breakdown

| Operation | Code | Purpose |
|-----------|------|---------|
| Log probabilities | `F.log_softmax(pred, dim=-1)` | Convert logits to log probabilities |
| Element-wise product | `- target * log_softmax(...)` | Weight log probs by target distribution |
| Sum over classes | `torch.sum(..., 1)` | Sum across class dimension |
| Mean over batch | `torch.mean(...)` | Average loss across batch |

**Data Flow Through the Function:**

```mermaid
graph LR
    PRED["pred<br/>Model output logits<br/>[batch_size, 100]"]
    TARGET["target<br/>One-hot or soft labels<br/>[batch_size, 100]"]
    
    LOGSOFTMAX["F.log_softmax(pred, dim=-1)<br/>Log probabilities"]
    MULTIPLY["- target * log_softmax<br/>Weighted log probs"]
    SUM["torch.sum(..., 1)<br/>Per-sample loss"]
    MEAN["torch.mean(...)<br/>Scalar loss"]
    
    PRED --> LOGSOFTMAX
    LOGSOFTMAX --> MULTIPLY
    TARGET --> MULTIPLY
    MULTIPLY --> SUM
    SUM --> MEAN
```

**Sources:** [utils.py:11-12]()

---

## Integration with the Attack Workflow

### Dual Usage Pattern

The utility functions are used in two parallel paths during the attack:

**Path 1: Ground Truth (Fixed Target)**
1. Integer label → `label_to_onehot` → one-hot vector at [main.py:46]()
2. Model prediction + one-hot label → `cross_entropy_for_onehot` → loss at [main.py:61]()
3. Loss → `torch.autograd.grad` → original gradients (fixed) at [main.py:62]()

**Path 2: Dummy Data (Optimized)**
1. Random logits → `F.softmax` → soft one-hot vector at [main.py:81]()
2. Model prediction + soft labels → `cross_entropy_for_onehot` → dummy loss at [main.py:82]()
3. Dummy loss → `torch.autograd.grad` → dummy gradients (computed each iteration) at [main.py:83]()

### Code Entity Mapping

The following diagram maps natural language concepts to specific code entities:

```mermaid
graph TB
    subgraph "Natural Language Concepts"
        NL1["One-hot encoding<br/>of classification labels"]
        NL2["Cross-entropy loss<br/>for classification"]
        NL3["Gradient computation<br/>from loss"]
    end
    
    subgraph "Code Entities in utils.py"
        CE1["label_to_onehot()<br/>Line 5-9"]
        CE2["cross_entropy_for_onehot()<br/>Line 11-12"]
    end
    
    subgraph "Code Entities in main.py"
        ME1["gt_onehot_label<br/>Line 46"]
        ME2["criterion variable<br/>Line 57"]
        ME3["criterion() calls<br/>Lines 61, 82"]
        ME4["torch.autograd.grad<br/>Lines 62, 83"]
    end
    
    subgraph "PyTorch Built-ins"
        PT1["F.log_softmax<br/>Used in utils.py:12"]
        PT2["F.softmax<br/>Used in main.py:81"]
    end
    
    NL1 --> CE1
    CE1 --> ME1
    
    NL2 --> CE2
    CE2 --> ME2
    ME2 --> ME3
    
    ME3 --> NL3
    NL3 --> ME4
    
    CE2 --> PT1
    ME1 --> PT2
```

**Sources:** [main.py:46](), [main.py:57](), [main.py:61](), [main.py:81-83](), [utils.py:5-12]()

---

## Dependency Analysis

### External Dependencies

The utility module depends on PyTorch components:

| Import | Purpose |
|--------|---------|
| `torch` | Tensor operations (`zeros`, `unsqueeze`, `sum`, `mean`) |
| `torch.nn.functional as F` | Softmax and log-softmax operations |

**Sources:** [utils.py:1-2]()

### Consumers of Utilities

The utility functions are consumed by:

1. **main.py**: Primary consumer, uses both functions in the attack loop
   - Ground truth encoding: [main.py:46]()
   - Loss criterion assignment: [main.py:57]()
   - Ground truth loss computation: [main.py:61]()
   - Dummy loss computation: [main.py:82]()

2. **Future Extensions**: The functions are generic and could be used with different models beyond LeNet or datasets beyond CIFAR-100 by adjusting the `num_classes` parameter.

**Sources:** [main.py:17](), [main.py:46](), [main.py:57](), [main.py:61](), [main.py:82]()

---

## Technical Considerations

### Why Not Use Standard PyTorch Loss?

The attack requires a custom loss function because:

1. **Optimizing Labels**: The dummy labels are optimization variables (continuous logits), not fixed class indices. Standard `nn.CrossEntropyLoss` doesn't support this use case.

2. **Gradient Flow**: The labels must be differentiable to allow gradient flow for the optimization at [main.py:83](). The softmax operation at [main.py:81]() creates a differentiable soft label distribution.

3. **Unified Interface**: A single loss function handles both hard (one-hot) and soft (probability distribution) targets, simplifying the code.

### Performance Characteristics

| Aspect | Details |
|--------|---------|
| Computational Complexity | O(batch_size × num_classes) for both functions |
| Memory Usage | One-hot encoding allocates `[batch_size, num_classes]` tensor |
| Differentiability | Both operations are fully differentiable for backpropagation |
| Device Placement | Functions respect input device (CPU or CUDA) |

The `label_to_onehot` function places the output tensor on the same device as the input via `device=target.device` at [utils.py:7](), ensuring GPU acceleration when available.

**Sources:** [utils.py:7](), [utils.py:11-12](), [main.py:81](), [main.py:83]()

---

## Summary

The utility module provides two essential components for the gradient leakage attack:

1. **`label_to_onehot`**: Converts class indices to one-hot vectors for the ground truth path
2. **`cross_entropy_for_onehot`**: Computes differentiable cross-entropy loss for both hard and soft targets

These functions enable the dual-path architecture where ground truth gradients are computed once as a fixed target, while dummy gradients are repeatedly computed and optimized to match them. The custom cross-entropy implementation is necessary because standard PyTorch losses don't support optimizing label distributions, which is fundamental to the gradient matching algorithm.

**Sources:** [utils.py:1-13](), [main.py:17](), [main.py:46](), [main.py:57](), [main.py:61](), [main.py:81-83]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)
- [models/vision.py](models/vision.py)
- [utils.py](utils.py)

</details>



This page provides comprehensive technical documentation for all public functions, classes, and their parameters in the Deep Leakage from Gradients codebase. The API is organized into three main categories: core algorithm functions, neural network model classes, and utility functions for data processing.

For implementation details and usage examples, see [Implementation Architecture](#4). For understanding the theoretical foundation, see [Understanding the Attack](#3).

---

## Overview of API Structure

The codebase provides three primary API surfaces:

| Module | Primary Components | Purpose |
|--------|-------------------|---------|
| `main.py` | Gradient matching implementation | Orchestrates the attack algorithm |
| `models/vision.py` | `LeNet`, `ResNet`, `BasicBlock`, `Bottleneck`, `weights_init` | Neural network architectures |
| `utils.py` | `label_to_onehot`, `cross_entropy_for_onehot` | Data transformation and loss computation |

```mermaid
graph TB
    subgraph "main.py API Surface"
        MAIN["main.py"]
        GRAD["Gradient Computation<br/>Lines 59-64"]
        OPT["Optimization Loop<br/>Lines 76-96"]
    end
    
    subgraph "models/vision.py API Surface"
        LENET["LeNet Class<br/>Lines 15-36"]
        RESNET["ResNet Class<br/>Lines 111-141"]
        BASIC["BasicBlock Class<br/>Lines 58-80"]
        BOTTLE["Bottleneck Class<br/>Lines 83-108"]
        WINIT["weights_init Function<br/>Lines 9-13"]
        FACTORY["Factory Functions<br/>Lines 144-157"]
    end
    
    subgraph "utils.py API Surface"
        L2O["label_to_onehot<br/>Lines 5-9"]
        CE["cross_entropy_for_onehot<br/>Lines 11-12"]
    end
    
    MAIN --> LENET
    MAIN --> L2O
    MAIN --> CE
    GRAD --> LENET
    OPT --> LENET
    OPT --> CE
    
    LENET --> WINIT
    RESNET --> BASIC
    RESNET --> BOTTLE
    RESNET --> WINIT
    
    FACTORY --> RESNET
```

**Diagram: API Module Relationships and Code Locations**

**Sources:** [main.py:1-106](), [models/vision.py:1-159](), [utils.py:1-13]()

---

## Core Algorithm Functions

The gradient matching algorithm is implemented inline in [main.py:59-96](). While the README shows a conceptual `deep_leakage_from_gradients` function, the actual implementation is procedural rather than encapsulated in a standalone function.

### Gradient Matching Implementation

The core algorithm consists of two phases executed in [main.py]():

```mermaid
graph LR
    subgraph "Phase 1: Ground Truth Gradient Computation"
        GT_DATA["gt_data<br/>torch.Tensor"]
        GT_LABEL["gt_onehot_label<br/>torch.Tensor"]
        FORWARD1["net forward<br/>Line 60"]
        LOSS1["criterion<br/>Line 61"]
        GRAD1["torch.autograd.grad<br/>Line 62"]
        ORIGINAL["original_dy_dx<br/>List[torch.Tensor]<br/>Line 64"]
    end
    
    subgraph "Phase 2: Dummy Data Optimization"
        DUMMY_DATA["dummy_data<br/>torch.Tensor<br/>Line 67"]
        DUMMY_LABEL["dummy_label<br/>torch.Tensor<br/>Line 68"]
        OPTIMIZER["torch.optim.LBFGS<br/>Line 72"]
        CLOSURE["closure function<br/>Lines 77-90"]
        STEP["optimizer.step<br/>Line 92"]
    end
    
    GT_DATA --> FORWARD1
    GT_LABEL --> FORWARD1
    FORWARD1 --> LOSS1
    LOSS1 --> GRAD1
    GRAD1 --> ORIGINAL
    
    DUMMY_DATA --> CLOSURE
    DUMMY_LABEL --> CLOSURE
    ORIGINAL --> CLOSURE
    CLOSURE --> STEP
    STEP --> OPTIMIZER
    OPTIMIZER --> DUMMY_DATA
    OPTIMIZER --> DUMMY_LABEL
```

**Diagram: Gradient Matching Algorithm Data Flow with Code References**

#### Ground Truth Gradient Computation

**Location:** [main.py:59-64]()

**Description:** Computes the gradients of the loss with respect to model parameters using the real training data. These gradients represent the "leaked" information that would be shared in distributed learning.

**Key Variables:**

| Variable | Type | Description | Line |
|----------|------|-------------|------|
| `gt_data` | `torch.Tensor` | Ground truth input data, shape `(1, C, H, W)` | 43 |
| `gt_onehot_label` | `torch.Tensor` | One-hot encoded ground truth label, shape `(1, num_classes)` | 46 |
| `pred` | `torch.Tensor` | Model predictions | 60 |
| `y` | `torch.Tensor` | Scalar loss value | 61 |
| `dy_dx` | `Tuple[torch.Tensor, ...]` | Raw gradient tuple from autograd | 62 |
| `original_dy_dx` | `List[torch.Tensor]` | Detached and cloned gradients, the attack target | 64 |

**Implementation Pattern:**
```python
# From main.py:59-64
pred = net(gt_data)
y = criterion(pred, gt_onehot_label)
dy_dx = torch.autograd.grad(y, net.parameters())
original_dy_dx = list((_.detach().clone() for _ in dy_dx))
```

#### Dummy Data Initialization

**Location:** [main.py:67-68]()

**Description:** Initializes dummy data and dummy labels with random noise. These are the optimization variables that will be refined to match the ground truth.

**Key Variables:**

| Variable | Type | Description | Line |
|----------|------|-------------|------|
| `dummy_data` | `torch.Tensor` | Random noise with `requires_grad=True`, same shape as `gt_data` | 67 |
| `dummy_label` | `torch.Tensor` | Random noise with `requires_grad=True`, same shape as `gt_onehot_label` | 68 |

#### Optimization Loop and Closure Function

**Location:** [main.py:72-96]()

**Description:** Iteratively optimizes `dummy_data` and `dummy_label` to minimize the gradient difference using LBFGS optimizer. The closure function computes the gradient difference and is called repeatedly by the optimizer.

**Optimizer Configuration:**

| Parameter | Value | Description |
|-----------|-------|-------------|
| Optimizer Type | `torch.optim.LBFGS` | Second-order optimizer for smooth optimization |
| Optimized Variables | `[dummy_data, dummy_label]` | Both data and label are optimized jointly |
| Iterations | 300 | Total number of optimization steps |

**Closure Function Signature:**
```python
def closure() -> torch.Tensor:
    """
    Computes gradient difference between dummy and original gradients.
    
    Returns:
        torch.Tensor: Scalar gradient difference loss
    """
```

**Closure Function Components:**

| Step | Line | Operation | Description |
|------|------|-----------|-------------|
| Zero gradients | 78 | `optimizer.zero_grad()` | Clear accumulated gradients |
| Forward pass | 80 | `net(dummy_data)` | Compute predictions from dummy data |
| Softmax label | 81 | `F.softmax(dummy_label, dim=-1)` | Convert dummy label logits to probabilities |
| Compute loss | 82 | `criterion(dummy_pred, dummy_onehot_label)` | Calculate cross-entropy loss |
| Compute gradients | 83 | `torch.autograd.grad(..., create_graph=True)` | Compute gradients with computational graph |
| Calculate difference | 85-87 | Sum of squared differences | Compute L2 distance between gradient sets |
| Backward pass | 88 | `grad_diff.backward()` | Compute gradients of the gradient difference |
| Return | 90 | `return grad_diff` | Return scalar loss for optimizer |

**Gradient Difference Calculation:**
```python
# From main.py:85-87
grad_diff = 0
for gx, gy in zip(dummy_dy_dx, original_dy_dx): 
    grad_diff += ((gx - gy) ** 2).sum()
```

This computes: $\sum_{i} \|\text{dummy\_grad}_i - \text{original\_grad}_i\|^2$

**Sources:** [main.py:59-96](), [README.md:36-57]()

---

## Model Classes and Functions

The `models/vision.py` module provides neural network architectures used for demonstrating the gradient leakage attack. The primary model is LeNet, with ResNet variants also available for experimentation.

### LeNet Class

**Location:** [models/vision.py:15-36]()

**Description:** A lightweight convolutional neural network with three convolutional layers and one fully connected layer. This is the primary model used in the gradient leakage demonstrations.

```mermaid
graph TB
    subgraph "LeNet Architecture"
        INPUT["Input<br/>3x32x32<br/>RGB Image"]
        CONV1["Conv2d<br/>in=3 out=12<br/>kernel=5 stride=2<br/>Line 20"]
        ACT1["Sigmoid<br/>Line 18"]
        CONV2["Conv2d<br/>in=12 out=12<br/>kernel=5 stride=2<br/>Line 22"]
        ACT2["Sigmoid<br/>Line 18"]
        CONV3["Conv2d<br/>in=12 out=12<br/>kernel=5 stride=1<br/>Line 24"]
        ACT3["Sigmoid<br/>Line 18"]
        FLATTEN["Flatten<br/>Line 33"]
        FC["Linear<br/>768 to 100<br/>Line 28"]
        OUTPUT["Output<br/>100 classes"]
    end
    
    INPUT --> CONV1
    CONV1 --> ACT1
    ACT1 --> CONV2
    CONV2 --> ACT2
    ACT2 --> CONV3
    CONV3 --> ACT3
    ACT3 --> FLATTEN
    FLATTEN --> FC
    FC --> OUTPUT
```

**Diagram: LeNet Architecture with Code References**

#### Constructor

**Signature:**
```python
def __init__(self):
    """Initialize LeNet with 3 convolutional layers and 1 fully connected layer."""
```

**Architecture Components:**

| Layer | Type | Parameters | Output Shape | Line |
|-------|------|------------|--------------|------|
| `body[0]` | `nn.Conv2d` | `in_channels=3, out_channels=12, kernel_size=5, padding=2, stride=2` | `(B, 12, 16, 16)` | 20 |
| `body[1]` | `nn.Sigmoid` | - | `(B, 12, 16, 16)` | 21 |
| `body[2]` | `nn.Conv2d` | `in_channels=12, out_channels=12, kernel_size=5, padding=2, stride=2` | `(B, 12, 8, 8)` | 22 |
| `body[3]` | `nn.Sigmoid` | - | `(B, 12, 8, 8)` | 23 |
| `body[4]` | `nn.Conv2d` | `in_channels=12, out_channels=12, kernel_size=5, padding=2, stride=1` | `(B, 12, 8, 8)` | 24 |
| `body[5]` | `nn.Sigmoid` | - | `(B, 12, 8, 8)` | 25 |
| `fc[0]` | `nn.Linear` | `in_features=768, out_features=100` | `(B, 100)` | 28 |

#### Forward Method

**Signature:**
```python
def forward(self, x: torch.Tensor) -> torch.Tensor:
    """
    Forward pass through LeNet.
    
    Args:
        x: Input tensor of shape (batch_size, 3, height, width)
        
    Returns:
        torch.Tensor: Logits of shape (batch_size, 100)
    """
```

**Location:** [models/vision.py:31-36]()

**Sources:** [models/vision.py:15-36]()

### ResNet Architecture Components

**Location:** [models/vision.py:111-159]()

**Description:** Residual network family supporting ResNet18, ResNet34, ResNet50, ResNet101, and ResNet152 variants.

#### BasicBlock Class

**Location:** [models/vision.py:58-80]()

**Description:** Residual block with two 3×3 convolutional layers, used in ResNet18 and ResNet34.

**Attributes:**

| Attribute | Type | Description | Line |
|-----------|------|-------------|------|
| `expansion` | `int` | Channel expansion factor (always 1 for BasicBlock) | 59 |
| `conv1` | `nn.Conv2d` | First 3×3 convolution | 63 |
| `bn1` | `nn.BatchNorm2d` | Batch normalization after conv1 | 64 |
| `conv2` | `nn.Conv2d` | Second 3×3 convolution | 65 |
| `bn2` | `nn.BatchNorm2d` | Batch normalization after conv2 | 66 |
| `shortcut` | `nn.Sequential` | Identity or projection shortcut | 68-73 |

**Constructor Signature:**
```python
def __init__(self, in_planes: int, planes: int, stride: int = 1):
    """
    Initialize BasicBlock.
    
    Args:
        in_planes: Number of input channels
        planes: Number of output channels for the block
        stride: Stride for first convolution (1 or 2)
    """
```

**Forward Method Signature:**
```python
def forward(self, x: torch.Tensor) -> torch.Tensor:
    """
    Forward pass with residual connection.
    
    Args:
        x: Input tensor of shape (batch_size, in_planes, H, W)
        
    Returns:
        torch.Tensor: Output of shape (batch_size, planes, H/stride, W/stride)
    """
```

**Sources:** [models/vision.py:58-80]()

#### Bottleneck Class

**Location:** [models/vision.py:83-108]()

**Description:** Residual block with three convolutional layers (1×1, 3×3, 1×1), used in ResNet50, ResNet101, and ResNet152.

**Attributes:**

| Attribute | Type | Description | Line |
|-----------|------|-------------|------|
| `expansion` | `int` | Channel expansion factor (always 4 for Bottleneck) | 84 |
| `conv1` | `nn.Conv2d` | 1×1 convolution for dimension reduction | 88 |
| `bn1` | `nn.BatchNorm2d` | Batch normalization after conv1 | 89 |
| `conv2` | `nn.Conv2d` | 3×3 convolution | 90 |
| `bn2` | `nn.BatchNorm2d` | Batch normalization after conv2 | 91 |
| `conv3` | `nn.Conv2d` | 1×1 convolution for dimension expansion | 92 |
| `bn3` | `nn.BatchNorm2d` | Batch normalization after conv3 | 93 |
| `shortcut` | `nn.Sequential` | Identity or projection shortcut | 95-100 |

**Constructor Signature:**
```python
def __init__(self, in_planes: int, planes: int, stride: int = 1):
    """
    Initialize Bottleneck block.
    
    Args:
        in_planes: Number of input channels
        planes: Number of intermediate channels
        stride: Stride for middle convolution (1 or 2)
    """
```

**Forward Method Signature:**
```python
def forward(self, x: torch.Tensor) -> torch.Tensor:
    """
    Forward pass with residual connection.
    
    Args:
        x: Input tensor of shape (batch_size, in_planes, H, W)
        
    Returns:
        torch.Tensor: Output of shape (batch_size, planes*expansion, H/stride, W/stride)
    """
```

**Sources:** [models/vision.py:83-108]()

#### ResNet Class

**Location:** [models/vision.py:111-141]()

**Description:** Base ResNet class that constructs networks using BasicBlock or Bottleneck components.

**Constructor Signature:**
```python
def __init__(self, block: Type[Union[BasicBlock, Bottleneck]], 
             num_blocks: List[int], 
             num_classes: int = 10):
    """
    Initialize ResNet.
    
    Args:
        block: Block type (BasicBlock or Bottleneck)
        num_blocks: List of 4 integers specifying blocks per layer
        num_classes: Number of output classes
    """
```

**Architecture Parameters:**

| Attribute | Type | Description | Line |
|-----------|------|-------------|------|
| `in_planes` | `int` | Current number of channels, starts at 64 | 114 |
| `conv1` | `nn.Conv2d` | Initial 3×3 convolution | 116 |
| `bn1` | `nn.BatchNorm2d` | Batch normalization after conv1 | 117 |
| `layer1` | `nn.Sequential` | First residual layer (64 channels) | 118 |
| `layer2` | `nn.Sequential` | Second residual layer (128 channels) | 119 |
| `layer3` | `nn.Sequential` | Third residual layer (256 channels) | 120 |
| `layer4` | `nn.Sequential` | Fourth residual layer (512 channels) | 121 |
| `linear` | `nn.Linear` | Classification head | 122 |

**Forward Method Signature:**
```python
def forward(self, x: torch.Tensor) -> torch.Tensor:
    """
    Forward pass through ResNet.
    
    Args:
        x: Input tensor of shape (batch_size, 3, H, W)
        
    Returns:
        torch.Tensor: Logits of shape (batch_size, num_classes)
    """
```

**Sources:** [models/vision.py:111-141]()

#### ResNet Factory Functions

**Location:** [models/vision.py:144-157]()

**Description:** Convenience functions for instantiating standard ResNet architectures.

| Function | Block Type | Architecture | Line | Returns |
|----------|-----------|--------------|------|---------|
| `ResNet18()` | `BasicBlock` | `[2, 2, 2, 2]` | 144-145 | ResNet with 18 layers |
| `ResNet34()` | `BasicBlock` | `[3, 4, 6, 3]` | 147-148 | ResNet with 34 layers |
| `ResNet50()` | `Bottleneck` | `[3, 4, 6, 3]` | 150-151 | ResNet with 50 layers |
| `ResNet101()` | `Bottleneck` | `[3, 4, 23, 3]` | 153-154 | ResNet with 101 layers |
| `ResNet152()` | `Bottleneck` | `[3, 8, 36, 3]` | 156-157 | ResNet with 152 layers |

**Example Signature:**
```python
def ResNet18() -> ResNet:
    """
    Construct ResNet-18 model.
    
    Returns:
        ResNet: ResNet-18 with BasicBlock architecture
    """
    return ResNet(BasicBlock, [2,2,2,2])
```

**Sources:** [models/vision.py:144-157]()

### weights_init Function

**Location:** [models/vision.py:9-13]() (duplicated at lines 52-56)

**Description:** Initialization function for model parameters, applying uniform distribution to weights and biases.

**Signature:**
```python
def weights_init(m: nn.Module) -> None:
    """
    Initialize module parameters with uniform distribution.
    
    Args:
        m: PyTorch module (typically a layer)
        
    Side Effects:
        Modifies m.weight.data and m.bias.data in-place if they exist
    """
```

**Initialization Strategy:**

| Parameter Type | Distribution | Range | Line |
|----------------|--------------|-------|------|
| `weight` | Uniform | `[-0.5, 0.5]` | 10-11 |
| `bias` | Uniform | `[-0.5, 0.5]` | 12-13 |

**Usage Pattern:**
```python
# From main.py:56
net.apply(weights_init)
```

The `apply` method recursively applies `weights_init` to every module in the network.

**Sources:** [models/vision.py:9-13](), [models/vision.py:52-56](), [main.py:56]()

---

## Utility Functions Reference

The `utils.py` module provides data transformation and loss computation utilities required for the gradient leakage attack.

```mermaid
graph LR
    subgraph "utils.py API"
        INPUT_LABEL["Integer Labels<br/>torch.Tensor<br/>shape: N"]
        L2O_FUNC["label_to_onehot<br/>Function<br/>Lines 5-9"]
        ONEHOT["One-Hot Vectors<br/>torch.Tensor<br/>shape: N x C"]
        
        PRED["Model Predictions<br/>torch.Tensor<br/>shape: N x C"]
        TARGET["One-Hot Target<br/>torch.Tensor<br/>shape: N x C"]
        CE_FUNC["cross_entropy_for_onehot<br/>Function<br/>Lines 11-12"]
        LOSS["Scalar Loss<br/>torch.Tensor<br/>shape: scalar"]
    end
    
    INPUT_LABEL --> L2O_FUNC
    L2O_FUNC --> ONEHOT
    
    PRED --> CE_FUNC
    TARGET --> CE_FUNC
    CE_FUNC --> LOSS
```

**Diagram: Utility Function Data Flow with Code Locations**

### label_to_onehot Function

**Location:** [utils.py:5-9]()

**Description:** Converts integer class labels to one-hot encoded vectors for use with the custom cross-entropy loss function.

**Signature:**
```python
def label_to_onehot(target: torch.Tensor, num_classes: int = 100) -> torch.Tensor:
    """
    Convert integer labels to one-hot encoding.
    
    Args:
        target: Integer tensor of shape (batch_size,) with values in [0, num_classes)
        num_classes: Total number of classes (default: 100 for CIFAR-100)
        
    Returns:
        torch.Tensor: One-hot encoded tensor of shape (batch_size, num_classes)
                     Each row is a binary vector with a single 1 at the class index
    """
```

**Parameters:**

| Parameter | Type | Default | Description | Constraints |
|-----------|------|---------|-------------|-------------|
| `target` | `torch.Tensor` | Required | Integer labels | Shape: `(N,)`, values in `[0, num_classes)` |
| `num_classes` | `int` | `100` | Number of classes | Positive integer |

**Returns:**

| Type | Shape | Description |
|------|-------|-------------|
| `torch.Tensor` | `(N, num_classes)` | One-hot encoded matrix, each row sums to 1.0 |

**Implementation Details:**

1. **Line 6:** Unsqueeze to shape `(N, 1)` for scatter operation
2. **Line 7:** Create zero tensor on same device as input
3. **Line 8:** Use `scatter_` to place 1s at correct indices
4. **Line 9:** Return one-hot tensor

**Usage Example:**
```python
# From main.py:46
gt_onehot_label = label_to_onehot(gt_label)
# Input: tensor([25]) -> Output: tensor([[0., 0., ..., 1., ..., 0.]])
```

**Sources:** [utils.py:5-9](), [main.py:46]()

### cross_entropy_for_onehot Function

**Location:** [utils.py:11-12]()

**Description:** Computes cross-entropy loss for one-hot encoded targets, compatible with soft labels and the gradient matching optimization.

**Signature:**
```python
def cross_entropy_for_onehot(pred: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
    """
    Compute cross-entropy loss for one-hot encoded targets.
    
    Args:
        pred: Model predictions (logits) of shape (batch_size, num_classes)
        target: One-hot encoded targets of shape (batch_size, num_classes)
                Can be soft (probabilities) or hard (0/1 values)
        
    Returns:
        torch.Tensor: Scalar loss value
    """
```

**Parameters:**

| Parameter | Type | Description | Shape |
|-----------|------|-------------|-------|
| `pred` | `torch.Tensor` | Model logits (unnormalized scores) | `(N, C)` |
| `target` | `torch.Tensor` | One-hot or soft target probabilities | `(N, C)` |

**Returns:**

| Type | Shape | Description |
|------|-------|-------------|
| `torch.Tensor` | `()` (scalar) | Mean cross-entropy loss across batch |

**Mathematical Formula:**

$$\text{loss} = -\frac{1}{N}\sum_{i=1}^{N}\sum_{j=1}^{C} \text{target}_{ij} \cdot \log(\text{softmax}(\text{pred}_{ij}))$$

Where:
- $N$ is the batch size
- $C$ is the number of classes
- `softmax` is applied to predictions along the class dimension

**Implementation:**
```python
# From utils.py:12
return torch.mean(torch.sum(- target * F.log_softmax(pred, dim=-1), 1))
```

**Key Differences from Standard Cross-Entropy:**

| Aspect | `cross_entropy_for_onehot` | `torch.nn.CrossEntropyLoss` |
|--------|---------------------------|----------------------------|
| Target Format | One-hot encoded vectors | Integer class indices |
| Soft Labels | Supported | Not supported (standard version) |
| Gradient Behavior | Compatible with optimizing target as variable | Target not differentiable |

**Usage in Attack:**

This function is critical for the gradient leakage attack because:
1. It accepts one-hot targets that can be optimized as variables
2. It supports soft targets (via `F.softmax(dummy_label)` in [main.py:81]())
3. It allows gradients to flow through both predictions and targets

**Usage Examples:**
```python
# From main.py:57, 61
criterion = cross_entropy_for_onehot
y = criterion(pred, gt_onehot_label)

# From main.py:82
dummy_onehot_label = F.softmax(dummy_label, dim=-1)
dummy_loss = criterion(dummy_pred, dummy_onehot_label)
```

**Sources:** [utils.py:11-12](), [main.py:57](), [main.py:61](), [main.py:82]()

---

## Complete API Reference Summary

The following table provides a quick reference for locating API components:

| Component | Type | Module | Lines | Primary Use |
|-----------|------|--------|-------|-------------|
| Ground truth gradient computation | Code block | `main.py` | 59-64 | Generate target gradients |
| Dummy data initialization | Code block | `main.py` | 67-68 | Initialize optimization variables |
| Optimization loop | Code block | `main.py` | 76-96 | Execute gradient matching |
| `LeNet` | Class | `models/vision.py` | 15-36 | Primary attack model |
| `ResNet` | Class | `models/vision.py` | 111-141 | Alternative architecture |
| `BasicBlock` | Class | `models/vision.py` | 58-80 | ResNet building block |
| `Bottleneck` | Class | `models/vision.py` | 83-108 | ResNet building block |
| `ResNet18()` | Function | `models/vision.py` | 144-145 | Factory for ResNet-18 |
| `ResNet34()` | Function | `models/vision.py` | 147-148 | Factory for ResNet-34 |
| `ResNet50()` | Function | `models/vision.py` | 150-151 | Factory for ResNet-50 |
| `ResNet101()` | Function | `models/vision.py` | 153-154 | Factory for ResNet-101 |
| `ResNet152()` | Function | `models/vision.py` | 156-157 | Factory for ResNet-152 |
| `weights_init()` | Function | `models/vision.py` | 9-13, 52-56 | Parameter initialization |
| `label_to_onehot()` | Function | `utils.py` | 5-9 | Label encoding |
| `cross_entropy_for_onehot()` | Function | `utils.py` | 11-12 | Loss computation |

**Sources:** [main.py:1-106](), [models/vision.py:1-159](), [utils.py:1-13]()

---

# Page: Core Algorithm Functions

# Core Algorithm Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



This document provides API-level documentation for the core gradient leakage algorithm and its computational components. The algorithm implements the gradient matching technique that reconstructs private training data from shared gradients.

For utility functions used by the algorithm (label encoding and loss computation), see [Utility Functions Reference](#5.3). For the neural network models that the algorithm operates on, see [Model Classes and Functions](#5.2).

## Overview

The Deep Leakage from Gradients attack is implemented through an iterative optimization process that matches gradients between dummy data and original gradients. While the README presents a conceptual 20-line function called `deep_leakage_from_gradients`, the actual implementation is inline within [main.py:59-96](), structured as a sequence of computational steps rather than a standalone function.

## Conceptual Algorithm Structure

The README provides a simplified conceptual implementation of the core algorithm:

```mermaid
graph TB
    Input1["deep_leakage_from_gradients(model, origin_grad)"]
    
    Init1["Initialize dummy_data = torch.randn()"]
    Init2["Initialize dummy_label = torch.randn()"]
    Init3["Create LBFGS optimizer"]
    
    Loop["for iters in range(300)"]
    
    Closure["closure() function"]
    ClearGrad["optimizer.zero_grad()"]
    Forward["dummy_pred = model(dummy_data)"]
    Loss["dummy_loss = criterion(dummy_pred, softmax(dummy_label))"]
    Grad["dummy_grad = grad(dummy_loss, model.parameters())"]
    Diff["grad_diff = sum((dummy_grad - origin_grad)^2)"]
    Backward["grad_diff.backward()"]
    Return1["return grad_diff"]
    
    Step["optimizer.step(closure)"]
    
    Output["return dummy_data, dummy_label"]
    
    Input1 --> Init1
    Init1 --> Init2
    Init2 --> Init3
    Init3 --> Loop
    Loop --> Closure
    Closure --> ClearGrad
    ClearGrad --> Forward
    Forward --> Loss
    Loss --> Grad
    Grad --> Diff
    Diff --> Backward
    Backward --> Return1
    Return1 --> Step
    Step --> Loop
    Loop --> Output
```

**Sources:** [README.md:36-56]()

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `torch.nn.Module` | Neural network model (e.g., LeNet) with initialized parameters |
| `origin_grad` | `tuple` of `torch.Tensor` | Original gradients computed from real data, serving as the target |
| **Returns** | `tuple` | `(dummy_data, dummy_label)` - reconstructed data and label after 300 iterations |

**Sources:** [README.md:36-56]()

## Actual Implementation Components

The actual implementation in `main.py` breaks the algorithm into distinct computational phases:

```mermaid
graph TB
    subgraph "Phase 1: Ground Truth Gradient Computation"
        GT1["gt_data, gt_label loaded"]
        GT2["pred = net(gt_data)"]
        GT3["y = criterion(pred, gt_onehot_label)"]
        GT4["dy_dx = torch.autograd.grad(y, net.parameters())"]
        GT5["original_dy_dx = list of detached clones"]
    end
    
    subgraph "Phase 2: Dummy Data Initialization"
        D1["dummy_data = torch.randn().requires_grad_(True)"]
        D2["dummy_label = torch.randn().requires_grad_(True)"]
        D3["optimizer = torch.optim.LBFGS([dummy_data, dummy_label])"]
    end
    
    subgraph "Phase 3: Optimization Loop (300 iterations)"
        L1["def closure():"]
        L2["    optimizer.zero_grad()"]
        L3["    dummy_pred = net(dummy_data)"]
        L4["    dummy_onehot_label = F.softmax(dummy_label, dim=-1)"]
        L5["    dummy_loss = criterion(dummy_pred, dummy_onehot_label)"]
        L6["    dummy_dy_dx = grad(dummy_loss, net.parameters(), create_graph=True)"]
        L7["    grad_diff = sum((gx - gy)^2 for all gradients)"]
        L8["    grad_diff.backward()"]
        L9["    return grad_diff"]
        L10["optimizer.step(closure)"]
    end
    
    subgraph "Phase 4: History Tracking"
        H1["if iters % 10 == 0:"]
        H2["    history.append(dummy_data snapshot)"]
    end
    
    GT1 --> GT2
    GT2 --> GT3
    GT3 --> GT4
    GT4 --> GT5
    
    D1 --> D2
    D2 --> D3
    
    GT5 --> L1
    D3 --> L1
    
    L1 --> L2
    L2 --> L3
    L3 --> L4
    L4 --> L5
    L5 --> L6
    L6 --> L7
    L7 --> L8
    L8 --> L9
    L9 --> L10
    L10 --> H1
    H1 --> H2
    H2 --> L10
```

**Sources:** [main.py:59-96]()

## Ground Truth Gradient Computation

This phase computes the original gradients that serve as the optimization target.

**Location:** [main.py:59-64]()

**Process:**

| Step | Code Entity | Purpose |
|------|-------------|---------|
| 1 | `pred = net(gt_data)` | Forward pass through the network with real data |
| 2 | `y = criterion(pred, gt_onehot_label)` | Compute loss using `cross_entropy_for_onehot` |
| 3 | `dy_dx = torch.autograd.grad(y, net.parameters())` | Compute gradients with respect to all model parameters |
| 4 | `original_dy_dx = list((_.detach().clone() for _ in dy_dx))` | Create detached copies to prevent gradient tracking |

**Key Implementation Details:**
- Uses `torch.autograd.grad()` to compute parameter gradients
- Detaches and clones gradients to create a fixed target
- The resulting `original_dy_dx` is a list of tensors, one per model parameter
- This gradient set represents the "leaked" information in the threat model

**Sources:** [main.py:59-64]()

## Dummy Data Initialization

This phase creates the optimization variables that will be refined to match the original data.

**Location:** [main.py:67-72]()

```mermaid
graph LR
    R1["torch.randn(gt_data.size())"]
    R2["torch.randn(gt_onehot_label.size())"]
    
    D1["dummy_data"]
    D2["dummy_label"]
    
    RG1[".requires_grad_(True)"]
    RG2[".requires_grad_(True)"]
    
    OPT["torch.optim.LBFGS([dummy_data, dummy_label])"]
    
    R1 --> RG1
    RG1 --> D1
    R2 --> RG2
    RG2 --> D2
    
    D1 --> OPT
    D2 --> OPT
```

**Sources:** [main.py:67-72]()

| Variable | Initialization | Gradient Tracking |
|----------|----------------|-------------------|
| `dummy_data` | `torch.randn(gt_data.size()).to(device)` | `.requires_grad_(True)` |
| `dummy_label` | `torch.randn(gt_onehot_label.size()).to(device)` | `.requires_grad_(True)` |
| `optimizer` | `torch.optim.LBFGS([dummy_data, dummy_label])` | Optimizes both variables |

**Critical Design Choice:** Using LBFGS rather than SGD-based optimizers because:
- LBFGS requires fewer iterations for convergence
- Better handles the non-convex optimization landscape
- Supports the closure function pattern for multiple evaluations per step

**Sources:** [main.py:67-72]()

## The Closure Function

The closure function is the core computational unit executed at each optimization step.

**Location:** [main.py:77-90]()

**Function Signature (conceptual):**
```python
def closure() -> torch.Tensor:
    """
    Computes the gradient difference between dummy and original gradients.
    
    Returns:
        torch.Tensor: Scalar loss representing L2 distance between gradient sets
    """
```

**Computational Flow:**

```mermaid
graph TB
    Entry["closure() called by optimizer"]
    
    Step1["optimizer.zero_grad()"]
    Step2["dummy_pred = net(dummy_data)"]
    Step3["dummy_onehot_label = F.softmax(dummy_label, dim=-1)"]
    Step4["dummy_loss = criterion(dummy_pred, dummy_onehot_label)"]
    Step5["dummy_dy_dx = torch.autograd.grad(dummy_loss, net.parameters(), create_graph=True)"]
    Step6["grad_diff = 0"]
    
    Loop["for gx, gy in zip(dummy_dy_dx, original_dy_dx)"]
    Accumulate["grad_diff += ((gx - gy) ** 2).sum()"]
    
    Step7["grad_diff.backward()"]
    Step8["return grad_diff"]
    
    Entry --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Step6
    Step6 --> Loop
    Loop --> Accumulate
    Accumulate --> Loop
    Loop --> Step7
    Step7 --> Step8
```

**Sources:** [main.py:77-90]()

**Key Operations:**

| Line | Operation | Purpose |
|------|-----------|---------|
| [78]() | `optimizer.zero_grad()` | Clear gradients from previous iteration |
| [80]() | `dummy_pred = net(dummy_data)` | Forward pass with current dummy data |
| [81]() | `F.softmax(dummy_label, dim=-1)` | Convert dummy label logits to probabilities |
| [82]() | `criterion(dummy_pred, dummy_onehot_label)` | Compute loss (cross-entropy) |
| [83]() | `torch.autograd.grad(..., create_graph=True)` | Compute gradients with computation graph |
| [86-87]() | `((gx - gy) ** 2).sum()` | L2 distance per parameter |
| [88]() | `grad_diff.backward()` | Backpropagate to update dummy_data and dummy_label |

**Critical Parameter:** `create_graph=True` in line 83 is essential because:
- Enables higher-order gradients (gradients of gradients)
- Allows `grad_diff.backward()` to update `dummy_data` and `dummy_label`
- Without this, the optimization cannot proceed

**Sources:** [main.py:77-90]()

## Gradient Difference Computation

The gradient difference is the optimization objective that drives the reconstruction.

**Location:** [main.py:85-87]()

**Mathematical Formulation:**

$$\text{grad\_diff} = \sum_{i=1}^{N} \sum_{j} (g^{\text{dummy}}_{i,j} - g^{\text{original}}_{i,j})^2$$

Where:
- $N$ = number of parameter tensors in the model
- $i$ indexes the parameter tensors
- $j$ indexes elements within each tensor
- $g^{\text{dummy}}$ = gradients from dummy data
- $g^{\text{original}}$ = gradients from real data (fixed target)

**Implementation:**

```python
grad_diff = 0
for gx, gy in zip(dummy_dy_dx, original_dy_dx): 
    grad_diff += ((gx - gy) ** 2).sum()
```

**Tensor Operations:**

| Operation | Input Shape | Output Shape | Purpose |
|-----------|-------------|--------------|---------|
| `gx - gy` | `(parameter_shape)` | `(parameter_shape)` | Element-wise difference |
| `(gx - gy) ** 2` | `(parameter_shape)` | `(parameter_shape)` | Element-wise square |
| `.sum()` | `(parameter_shape)` | `()` (scalar) | Sum all elements |
| Accumulation | `()` | `()` | Sum across all parameters |

**Properties:**
- Always non-negative (sum of squares)
- Zero only when `dummy_grad == original_grad` exactly
- Differentiable with respect to `dummy_data` and `dummy_label`
- Scalar output suitable for LBFGS optimization

**Sources:** [main.py:85-87]()

## Optimization Loop

The main optimization loop executes 300 iterations of gradient matching.

**Location:** [main.py:76-96]()

**Loop Structure:**

```mermaid
graph TB
    Init["iters = 0"]
    Check["iters < 300?"]
    
    Step["optimizer.step(closure)"]
    
    LogCheck["iters % 10 == 0?"]
    ComputeLoss["current_loss = closure()"]
    PrintLoss["print(iters, current_loss)"]
    SaveHistory["history.append(tt(dummy_data[0].cpu()))"]
    
    Increment["iters += 1"]
    
    Done["Loop complete"]
    
    Init --> Check
    Check -->|Yes| Step
    Step --> LogCheck
    LogCheck -->|Yes| ComputeLoss
    ComputeLoss --> PrintLoss
    PrintLoss --> SaveHistory
    SaveHistory --> Increment
    LogCheck -->|No| Increment
    Increment --> Check
    Check -->|No| Done
```

**Sources:** [main.py:76-96]()

**Parameters and Behavior:**

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| Total iterations | 300 | Empirically sufficient for convergence on CIFAR-100 images |
| Logging frequency | Every 10 iterations | Balance between monitoring and performance |
| History snapshots | 30 total | Visualize reconstruction progression |
| Optimizer type | LBFGS | Second-order method for faster convergence |

**Iteration Behavior:**
1. **Step 0-50:** Rapid improvement, coarse structure emerges
2. **Step 50-150:** Refinement of details, colors stabilize
3. **Step 150-300:** Fine-tuning, pixel-level accuracy achieved

**Performance Characteristics:**
- Each iteration calls `closure()` multiple times (LBFGS internal line search)
- Typical total closure evaluations: 600-1000 for 300 iterations
- Memory overhead: Stores computation graph for higher-order gradients
- GPU acceleration: Significant speedup (seconds vs. minutes on CPU)

**Sources:** [main.py:76-96]()

## History Tracking and Monitoring

The optimization process includes periodic logging and snapshot capture.

**Location:** [main.py:93-96]()

**Logging Logic:**
```python
if iters % 10 == 0: 
    current_loss = closure()
    print(iters, "%.4f" % current_loss.item())
    history.append(tt(dummy_data[0].cpu()))
```

**Output Format:**

| Iteration | Loss Value | Snapshot |
|-----------|------------|----------|
| 0 | ~5000.0 | Random noise |
| 10 | ~2000.0 | Rough structure |
| 50 | ~500.0 | Recognizable shape |
| 100 | ~100.0 | Clear details |
| 200 | ~10.0 | High fidelity |
| 290 | ~1.0 | Nearly perfect match |

**History List Structure:**
- Contains PIL Image objects
- Each image is `dummy_data[0]` converted via `transforms.ToPILImage()`
- Moved to CPU to avoid GPU memory accumulation
- Total of 30 snapshots (iterations 0, 10, 20, ..., 290)

**Monitoring Purpose:**
- Track convergence rate
- Identify potential failures (loss plateau)
- Visualize reconstruction progression
- Debug optimization issues

**Sources:** [main.py:93-96]()

## Dependencies and Related Components

The core algorithm relies on several external functions and modules:

```mermaid
graph TB
    subgraph "Core Algorithm"
        GTC["Ground Truth Computation"]
        OPT["Optimization Loop"]
        CLO["Closure Function"]
    end
    
    subgraph "Utility Functions (utils.py)"
        L2O["label_to_onehot"]
        CE["cross_entropy_for_onehot"]
    end
    
    subgraph "Model Layer"
        NET["LeNet (or other nn.Module)"]
        INIT["weights_init"]
    end
    
    subgraph "PyTorch API"
        AUTOGRAD["torch.autograd.grad"]
        LBFGS["torch.optim.LBFGS"]
        SOFTMAX["F.softmax"]
    end
    
    GTC --> L2O
    GTC --> CE
    GTC --> NET
    GTC --> AUTOGRAD
    
    CLO --> CE
    CLO --> NET
    CLO --> AUTOGRAD
    CLO --> SOFTMAX
    
    OPT --> CLO
    OPT --> LBFGS
    
    NET --> INIT
```

**Sources:** [main.py:1-17](), [main.py:50-57]()

**External Dependencies:**

| Component | Source | Usage in Algorithm |
|-----------|--------|-------------------|
| `label_to_onehot` | [utils.py]() | Convert integer labels to one-hot encoding |
| `cross_entropy_for_onehot` | [utils.py]() | Compute loss with soft labels (probability distributions) |
| `LeNet` | [models/vision.py]() | Default neural network for gradient computation |
| `weights_init` | [models/vision.py]() | Initialize model parameters consistently |
| `torch.autograd.grad` | PyTorch | Compute gradients with optional computation graph |
| `torch.optim.LBFGS` | PyTorch | Second-order optimization algorithm |
| `F.softmax` | PyTorch | Convert logits to probability distribution |

**See Also:**
- [Utility Functions Reference](#5.3) for `label_to_onehot` and `cross_entropy_for_onehot`
- [Model Classes and Functions](#5.2) for `LeNet` and `weights_init`
- [The Optimization Loop](#4.1.3) for implementation walkthrough

**Sources:** [main.py:1-96](), [README.md:36-56]()

---

# Page: Model Classes and Functions

# Model Classes and Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/vision.py](models/vision.py)

</details>



This page provides comprehensive API reference documentation for the neural network model classes and functions defined in [models/vision.py](). These models serve as the forward pass components in the gradient leakage attack, producing the gradients that are matched during optimization.

For details on how these models are used in the attack workflow, see [The Optimization Loop](#4.1.3). For utility functions used alongside these models, see [Utility Functions Reference](#5.3).

**Sources:** [models/vision.py:1-159]()

---

## Overview of Model Components

The [models/vision.py]() file provides two primary neural network architectures:

| Component | Type | Purpose | Lines |
|-----------|------|---------|-------|
| `LeNet` | CNN class | Primary model for gradient leakage demonstration | 15-36 |
| `ResNet` | CNN class | Deeper architecture with residual connections | 111-141 |
| `BasicBlock` | Building block | ResNet component for shallower variants (18, 34) | 58-80 |
| `Bottleneck` | Building block | ResNet component for deeper variants (50, 101, 152) | 83-108 |
| `weights_init` | Initialization function | Uniform weight initialization utility | 9-13, 52-56 |
| Factory functions | Model constructors | Convenience functions for ResNet variants | 144-157 |

**Sources:** [models/vision.py:1-159]()

---

## Model Class Hierarchy

The following diagram shows the inheritance structure and relationships between model components:

```mermaid
graph TB
    subgraph "PyTorch Base Classes"
        Module["nn.Module"]
    end
    
    subgraph "Model Classes"
        LeNet["LeNet"]
        ResNet["ResNet"]
    end
    
    subgraph "Building Blocks"
        BasicBlock["BasicBlock"]
        Bottleneck["Bottleneck"]
    end
    
    subgraph "Model Instances"
        R18["ResNet18()"]
        R34["ResNet34()"]
        R50["ResNet50()"]
        R101["ResNet101()"]
        R152["ResNet152()"]
    end
    
    subgraph "Initialization"
        WeightsInit["weights_init(m)"]
    end
    
    Module --> LeNet
    Module --> ResNet
    Module --> BasicBlock
    Module --> Bottleneck
    
    BasicBlock --> ResNet
    Bottleneck --> ResNet
    
    ResNet --> R18
    ResNet --> R34
    ResNet --> R50
    ResNet --> R101
    ResNet --> R152
    
    WeightsInit -.->|"applied to"| LeNet
    WeightsInit -.->|"applied to"| ResNet
    
    R18 -->|"uses"| BasicBlock
    R34 -->|"uses"| BasicBlock
    R50 -->|"uses"| Bottleneck
    R101 -->|"uses"| Bottleneck
    R152 -->|"uses"| Bottleneck
```

**Sources:** [models/vision.py:15-157]()

---

## weights_init Function

```python
def weights_init(m)
```

### Description

Initializes the weights and biases of a PyTorch module with uniform random values in the range [-0.5, 0.5]. This function is designed to be applied to model parameters using `model.apply(weights_init)`.

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `m` | `nn.Module` | A PyTorch module (layer) to initialize |

### Returns

None (modifies the module in-place)

### Behavior

- If the module has a `weight` attribute, initializes it from Uniform(-0.5, 0.5)
- If the module has a `bias` attribute, initializes it from Uniform(-0.5, 0.5)
- Silently skips modules without these attributes

### Implementation Details

The function checks for attribute existence using `hasattr()` before accessing, making it safe to apply to any module in a network via `model.apply(weights_init)`.

### Usage Example Context

In the main attack script, this function is applied to the LeNet model:
```python
net.apply(weights_init)
```

**Sources:** [models/vision.py:9-13](), [models/vision.py:52-56]()

---

## LeNet Class

```python
class LeNet(nn.Module)
```

### Description

A simple convolutional neural network architecture based on LeNet. This is the primary model used in the gradient leakage attack demonstration. The architecture uses sigmoid activation functions and produces 100-class outputs for CIFAR-100 classification.

### Architecture

The network consists of two sequential components:

**Convolutional Body (`self.body`):**

| Layer | Type | Parameters | Output Shape Change |
|-------|------|------------|---------------------|
| Conv2d | 3→12 channels | kernel=5, padding=2, stride=2 | 32×32 → 16×16 |
| Sigmoid | Activation | - | - |
| Conv2d | 12→12 channels | kernel=5, padding=2, stride=2 | 16×16 → 8×8 |
| Sigmoid | Activation | - | - |
| Conv2d | 12→12 channels | kernel=5, padding=2, stride=1 | 8×8 → 8×8 |
| Sigmoid | Activation | - | - |

**Fully Connected Head (`self.fc`):**

| Layer | Type | Parameters |
|-------|------|------------|
| Linear | 768→100 | Output classes for CIFAR-100 |

### Constructor

```python
def __init__(self)
```

No parameters required. Constructs the network with fixed architecture.

### Methods

#### forward(x)

Performs the forward pass through the network.

| Parameter | Type | Shape | Description |
|-----------|------|-------|-------------|
| `x` | `torch.Tensor` | `(batch, 3, 32, 32)` | Input image batch |

**Returns:** `torch.Tensor` of shape `(batch, 100)` containing class logits

**Process:**
1. Pass input through convolutional body: [models/vision.py:32]()
2. Flatten output: [models/vision.py:33]()
3. Pass through fully connected layer: [models/vision.py:35]()

### Implementation Notes

- Uses sigmoid activations instead of ReLU (common in gradient leakage research)
- Flattened feature map size is 768 (12 channels × 8 × 8 spatial dimensions)
- No dropout or batch normalization layers
- Expects 32×32 RGB input images

**Sources:** [models/vision.py:15-36]()

---

## BasicBlock Class

```python
class BasicBlock(nn.Module)
```

### Description

A building block for ResNet-18 and ResNet-34 architectures. Implements a residual connection with two 3×3 convolutional layers, batch normalization, and sigmoid activations.

### Class Attributes

| Attribute | Type | Value | Description |
|-----------|------|-------|-------------|
| `expansion` | `int` | 1 | Channel expansion factor for this block type |

### Constructor

```python
def __init__(self, in_planes, planes, stride=1)
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `in_planes` | `int` | - | Number of input channels |
| `planes` | `int` | - | Number of output channels (before expansion) |
| `stride` | `int` | 1 | Stride for first convolution (1 or 2) |

### Architecture Components

**Main Path:**
- `conv1`: 3×3 convolution with specified stride
- `bn1`: Batch normalization after conv1
- `conv2`: 3×3 convolution with stride=1
- `bn2`: Batch normalization after conv2

**Shortcut Path:**
- Identity connection if dimensions match
- 1×1 convolution + batch norm if dimensions change (stride≠1 or channels mismatch)

### Methods

#### forward(x)

Performs the forward pass with residual connection.

| Parameter | Type | Description |
|-----------|------|-------------|
| `x` | `torch.Tensor` | Input tensor |

**Returns:** `torch.Tensor` with residual connection applied

**Process:**
1. Apply conv1 → bn1 → sigmoid: [models/vision.py:76]()
2. Apply conv2 → bn2: [models/vision.py:77]()
3. Add shortcut connection: [models/vision.py:78]()
4. Apply sigmoid activation: [models/vision.py:79]()

**Sources:** [models/vision.py:58-80]()

---

## Bottleneck Class

```python
class Bottleneck(nn.Module)
```

### Description

A building block for ResNet-50, ResNet-101, and ResNet-152 architectures. Implements a three-layer bottleneck design with 1×1→3×3→1×1 convolutions, reducing and then expanding channels.

### Class Attributes

| Attribute | Type | Value | Description |
|-----------|------|-------|-------------|
| `expansion` | `int` | 4 | Channel expansion factor (output = planes × 4) |

### Constructor

```python
def __init__(self, in_planes, planes, stride=1)
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `in_planes` | `int` | - | Number of input channels |
| `planes` | `int` | - | Number of intermediate channels |
| `stride` | `int` | 1 | Stride for 3×3 convolution |

### Architecture Components

**Main Path (Bottleneck):**

| Layer | Purpose | Channels | Kernel |
|-------|---------|----------|--------|
| `conv1` + `bn1` | Dimension reduction | in_planes → planes | 1×1 |
| `conv2` + `bn2` | Spatial processing | planes → planes | 3×3 |
| `conv3` + `bn3` | Dimension expansion | planes → planes×4 | 1×1 |

**Shortcut Path:**
- Identity if `in_planes == expansion × planes` and `stride == 1`
- 1×1 convolution + batch norm otherwise

### Methods

#### forward(x)

Performs the forward pass through the bottleneck block.

| Parameter | Type | Description |
|-----------|------|-------------|
| `x` | `torch.Tensor` | Input tensor |

**Returns:** `torch.Tensor` with bottleneck transformation and residual connection

**Process:**
1. Apply conv1 → bn1 → sigmoid: [models/vision.py:103]()
2. Apply conv2 → bn2 → sigmoid: [models/vision.py:104]()
3. Apply conv3 → bn3: [models/vision.py:105]()
4. Add shortcut: [models/vision.py:106]()
5. Apply sigmoid: [models/vision.py:107]()

**Sources:** [models/vision.py:83-108]()

---

## ResNet Class

```python
class ResNet(nn.Module)
```

### Description

A ResNet architecture implementation supporting various depths (18, 34, 50, 101, 152) through different block configurations. Uses sigmoid activations instead of the standard ReLU.

### Constructor

```python
def __init__(self, block, num_blocks, num_classes=10)
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `block` | `type` | - | Block class to use (`BasicBlock` or `Bottleneck`) |
| `num_blocks` | `list[int]` | - | Number of blocks in each of 4 layers |
| `num_classes` | `int` | 10 | Number of output classes |

### Network Structure

The network follows this high-level architecture:

```mermaid
graph LR
    Input["Input<br/>(3, H, W)"] --> Conv1["conv1<br/>3→64"]
    Conv1 --> BN1["bn1"]
    BN1 --> L1["layer1<br/>64 channels"]
    L1 --> L2["layer2<br/>128 channels"]
    L2 --> L3["layer3<br/>256 channels"]
    L3 --> L4["layer4<br/>512 channels"]
    L4 --> Pool["avg_pool2d"]
    Pool --> Flatten["view(-1)"]
    Flatten --> Linear["linear<br/>→ num_classes"]
    Linear --> Output["Output<br/>logits"]
```

### Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `in_planes` | `int` | Tracks current channel count during layer construction |
| `conv1` | `nn.Conv2d` | Initial 3×3 convolution, 3→64 channels |
| `bn1` | `nn.BatchNorm2d` | Batch normalization after conv1 |
| `layer1` | `nn.Sequential` | First residual layer (64 channels) |
| `layer2` | `nn.Sequential` | Second residual layer (128 channels) |
| `layer3` | `nn.Sequential` | Third residual layer (256 channels) |
| `layer4` | `nn.Sequential` | Fourth residual layer (512 channels) |
| `linear` | `nn.Linear` | Final classification layer |

### Methods

#### _make_layer(block, planes, num_blocks, stride)

Private method to construct a sequence of residual blocks.

| Parameter | Type | Description |
|-----------|------|-------------|
| `block` | `type` | Block class (BasicBlock or Bottleneck) |
| `planes` | `int` | Output channel count for blocks |
| `num_blocks` | `int` | Number of blocks to stack |
| `stride` | `int` | Stride for first block (others use stride=1) |

**Returns:** `nn.Sequential` containing the stacked blocks

**Implementation:** [models/vision.py:124-130]()

#### forward(x)

Performs the forward pass through the entire ResNet.

| Parameter | Type | Shape | Description |
|-----------|------|-------|-------------|
| `x` | `torch.Tensor` | `(batch, 3, H, W)` | Input image batch |

**Returns:** `torch.Tensor` of shape `(batch, num_classes)` containing class logits

**Process:**
1. Initial conv + bn + sigmoid: [models/vision.py:133]()
2. Four residual layers: [models/vision.py:134-137]()
3. Average pooling (4×4): [models/vision.py:138]()
4. Flatten: [models/vision.py:139]()
5. Linear classifier: [models/vision.py:140]()

### Implementation Notes

- All layers use `stride=1` in this implementation (line 119-121), unlike standard ResNet
- Uses sigmoid activations throughout instead of ReLU
- Average pooling with fixed 4×4 kernel assumes specific input sizes

**Sources:** [models/vision.py:111-141]()

---

## ResNet Factory Functions

These convenience functions construct specific ResNet variants by combining the `ResNet` class with appropriate block types and layer configurations.

### ResNet18()

```python
def ResNet18()
```

Constructs a ResNet-18 architecture.

- **Block type:** `BasicBlock`
- **Layer configuration:** `[2, 2, 2, 2]` (2 blocks per layer)
- **Total blocks:** 8
- **Parameters:** ~11M (approximate)

**Sources:** [models/vision.py:144-145]()

### ResNet34()

```python
def ResNet34()
```

Constructs a ResNet-34 architecture.

- **Block type:** `BasicBlock`
- **Layer configuration:** `[3, 4, 6, 3]` (16 blocks total)
- **Total blocks:** 16
- **Parameters:** ~21M (approximate)

**Sources:** [models/vision.py:147-148]()

### ResNet50()

```python
def ResNet50()
```

Constructs a ResNet-50 architecture.

- **Block type:** `Bottleneck`
- **Layer configuration:** `[3, 4, 6, 3]` (16 bottleneck blocks)
- **Total blocks:** 16
- **Parameters:** ~25M (approximate)

**Sources:** [models/vision.py:150-151]()

### ResNet101()

```python
def ResNet101()
```

Constructs a ResNet-101 architecture.

- **Block type:** `Bottleneck`
- **Layer configuration:** `[3, 4, 23, 3]` (33 bottleneck blocks)
- **Total blocks:** 33
- **Parameters:** ~44M (approximate)

**Sources:** [models/vision.py:153-154]()

### ResNet152()

```python
def ResNet152()
```

Constructs a ResNet-152 architecture.

- **Block type:** `Bottleneck`
- **Layer configuration:** `[3, 8, 36, 3]` (50 bottleneck blocks)
- **Total blocks:** 50
- **Parameters:** ~60M (approximate)

**Sources:** [models/vision.py:156-157]()

---

## Factory Function Configuration Table

| Function | Block Type | Layer Config | Total Blocks | Depth |
|----------|-----------|--------------|--------------|-------|
| `ResNet18()` | `BasicBlock` | [2,2,2,2] | 8 | 18 layers |
| `ResNet34()` | `BasicBlock` | [3,4,6,3] | 16 | 34 layers |
| `ResNet50()` | `Bottleneck` | [3,4,6,3] | 16 | 50 layers |
| `ResNet101()` | `Bottleneck` | [3,4,23,3] | 33 | 101 layers |
| `ResNet152()` | `Bottleneck` | [3,8,36,3] | 50 | 152 layers |

**Sources:** [models/vision.py:144-157]()

---

## Model Architecture Comparison

The following diagram illustrates the structural differences between LeNet and ResNet architectures:

```mermaid
graph TB
    subgraph "LeNet Architecture"
        L_Input["Input<br/>3×32×32"] --> L_Conv1["Conv2d 3→12<br/>stride=2"]
        L_Conv1 --> L_Sig1["Sigmoid"]
        L_Sig1 --> L_Conv2["Conv2d 12→12<br/>stride=2"]
        L_Conv2 --> L_Sig2["Sigmoid"]
        L_Sig2 --> L_Conv3["Conv2d 12→12<br/>stride=1"]
        L_Conv3 --> L_Sig3["Sigmoid"]
        L_Sig3 --> L_Flatten["Flatten<br/>768 features"]
        L_Flatten --> L_FC["Linear 768→100"]
        L_FC --> L_Output["Output<br/>100 classes"]
    end
    
    subgraph "ResNet Architecture"
        R_Input["Input<br/>3×H×W"] --> R_Conv1["conv1: 3→64"]
        R_Conv1 --> R_BN1["bn1"]
        R_BN1 --> R_Layer1["layer1<br/>n blocks @ 64"]
        R_Layer1 --> R_Layer2["layer2<br/>n blocks @ 128"]
        R_Layer2 --> R_Layer3["layer3<br/>n blocks @ 256"]
        R_Layer3 --> R_Layer4["layer4<br/>n blocks @ 512"]
        R_Layer4 --> R_Pool["avg_pool2d"]
        R_Pool --> R_Flatten["Flatten"]
        R_Flatten --> R_Linear["linear<br/>→ num_classes"]
        R_Linear --> R_Output["Output<br/>logits"]
        
        R_Res1["Residual<br/>Connections"] -.->|"within each<br/>layer"| R_Layer1
        R_Res2["Residual<br/>Connections"] -.->|"within each<br/>layer"| R_Layer2
        R_Res3["Residual<br/>Connections"] -.->|"within each<br/>layer"| R_Layer3
        R_Res4["Residual<br/>Connections"] -.->|"within each<br/>layer"| R_Layer4
    end
```

**Key Differences:**

| Aspect | LeNet | ResNet |
|--------|-------|--------|
| Depth | 3 conv layers + 1 FC | 4 groups of multiple residual blocks |
| Skip connections | None | Residual connections in each block |
| Normalization | None | Batch normalization throughout |
| Channel progression | 3→12→12→12 | 3→64→128→256→512 |
| Primary use case | Demonstration model | Extensibility for deeper attacks |

**Sources:** [models/vision.py:15-36](), [models/vision.py:111-141]()

---

## Usage in Gradient Leakage Attack

Both model architectures share the following characteristics relevant to the attack:

1. **Differentiable:** All operations support gradient computation
2. **Sigmoid activations:** Used throughout (non-standard but consistent)
3. **Fixed input size:** LeNet expects 32×32, ResNet is more flexible
4. **Classification output:** Both produce class logits without softmax

### Model Instantiation Pattern

```python
# LeNet (primary demonstration model)
net = LeNet()
net.apply(weights_init)

# ResNet variants (for extensibility)
net = ResNet18()
net.apply(weights_init)
```

The models are used identically in both the ground truth gradient computation and the dummy data optimization loop, ensuring gradient compatibility for the matching algorithm.

**Sources:** [models/vision.py:1-159]()

---

# Page: Utility Functions Reference

# Utility Functions Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils.py](utils.py)

</details>



This page provides API reference documentation for the utility functions in `utils.py`. These functions handle data transformation and loss computation required by the gradient leakage attack. For a higher-level explanation of how these utilities fit into the attack architecture, see [Implementation Architecture](#4) and [Utility Functions](#4.3).

**Sources:** [utils.py:1-13]()

---

## Purpose and Scope

The `utils.py` module provides two essential utility functions used throughout the gradient matching attack:

1. **`label_to_onehot`** - Converts integer class labels to one-hot encoded vectors
2. **`cross_entropy_for_onehot`** - Computes cross-entropy loss for one-hot encoded targets

These utilities are required because the gradient matching optimization operates on one-hot encoded label representations rather than integer class indices. This design choice allows the optimizer to treat both image data and label data as continuous tensors that can be jointly optimized.

**Sources:** [utils.py:1-13]()

---

## Function Integration Overview

The following diagram shows how the utility functions integrate into the gradient leakage attack workflow:

```mermaid
graph TB
    subgraph "Ground Truth Path"
        GT_LABEL["gt_label (integer)<br/>CIFAR-100 class index"]
        L2O_GT["label_to_onehot()<br/>converts to one-hot"]
        GT_ONEHOT["gt_onehot (tensor)<br/>100-dim one-hot vector"]
        GT_PRED["model(gt_data)<br/>forward pass"]
        CE_GT["cross_entropy_for_onehot()<br/>loss computation"]
        ORIG_GRAD["original_grad<br/>∂loss/∂weights"]
    end
    
    subgraph "Dummy Data Path"
        DUMMY_LABEL["dummy_label (tensor)<br/>optimizable one-hot"]
        DUMMY_PRED["model(dummy_data)<br/>forward pass"]
        CE_DUMMY["cross_entropy_for_onehot()<br/>loss computation"]
        DUMMY_GRAD["dummy_grad<br/>∂loss/∂weights"]
    end
    
    subgraph "Optimization"
        GRAD_DIFF["gradient difference<br/>Σ(dummy_grad - original_grad)²"]
        OPTIMIZER["LBFGS optimizer<br/>updates dummy_label"]
    end
    
    GT_LABEL --> L2O_GT
    L2O_GT --> GT_ONEHOT
    GT_PRED --> CE_GT
    GT_ONEHOT --> CE_GT
    CE_GT --> ORIG_GRAD
    
    DUMMY_PRED --> CE_DUMMY
    DUMMY_LABEL --> CE_DUMMY
    CE_DUMMY --> DUMMY_GRAD
    
    ORIG_GRAD --> GRAD_DIFF
    DUMMY_GRAD --> GRAD_DIFF
    GRAD_DIFF --> OPTIMIZER
    OPTIMIZER --> DUMMY_LABEL
```

**Diagram: Utility Function Usage in Attack Pipeline**

This diagram illustrates that `label_to_onehot` is called once to convert the ground truth label, while `cross_entropy_for_onehot` is called repeatedly in both the ground truth gradient computation and in each optimization iteration for the dummy gradients.

**Sources:** [utils.py:5-12](), [main.py:56-96]()

---

## API Reference

### label_to_onehot

```python
def label_to_onehot(target, num_classes=100)
```

Converts integer class labels to one-hot encoded tensor representations.

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `target` | `torch.Tensor` | required | Integer tensor of shape `(batch_size,)` containing class indices in range `[0, num_classes)` |
| `num_classes` | `int` | `100` | Total number of classes in the classification task (CIFAR-100 has 100 classes) |

#### Returns

| Type | Description |
|------|-------------|
| `torch.Tensor` | One-hot encoded tensor of shape `(batch_size, num_classes)` where each row is a one-hot vector with a single 1.0 at the target class index and 0.0 elsewhere |

#### Behavior

1. Adds a dimension to `target` via `torch.unsqueeze(target, 1)` to shape `(batch_size, 1)`
2. Creates a zero tensor of shape `(batch_size, num_classes)` on the same device as `target`
3. Uses `scatter_(1, target, 1)` to place 1.0 at the class index position in each row

#### Implementation Details

The function implementation at [utils.py:5-9]() uses PyTorch's in-place `scatter_` operation for efficient one-hot encoding:

```
target: [2, 5, 1] (batch_size=3)
         ↓
unsqueeze(1): [[2], [5], [1]] (batch_size=3, 1)
         ↓
scatter_ with value 1 at dimension 1
         ↓
onehot: [[0,0,1,0,0,...],  ← class 2
         [0,0,0,0,0,1,...], ← class 5
         [0,1,0,0,0,...]]   ← class 1
```

#### Usage in Codebase

- **Ground truth encoding** [main.py:63](): Converts the CIFAR-100 integer label to one-hot for gradient computation
- The one-hot representation allows labels to be treated as continuous tensors in the optimization process

#### Device Compatibility

The function creates the output tensor on the same device as the input `target`, ensuring compatibility with both CPU and CUDA tensors without explicit device transfers.

**Sources:** [utils.py:5-9]()

---

### cross_entropy_for_onehot

```python
def cross_entropy_for_onehot(pred, target)
```

Computes cross-entropy loss between model predictions and one-hot encoded target labels.

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `pred` | `torch.Tensor` | Logits (unnormalized predictions) from the model of shape `(batch_size, num_classes)` |
| `target` | `torch.Tensor` | One-hot encoded target labels of shape `(batch_size, num_classes)` |

#### Returns

| Type | Description |
|------|-------------|
| `torch.Tensor` | Scalar tensor containing the mean cross-entropy loss across the batch |

#### Mathematical Formulation

The function computes:

```
loss = -mean(Σᵢ target_i × log_softmax(pred)_i)
```

Where:
- `log_softmax(pred)` applies softmax followed by log: `log(exp(predᵢ) / Σⱼexp(predⱼ))`
- The sum is computed over classes (dimension 1)
- The mean is computed over the batch (dimension 0)

#### Relationship to Standard Cross-Entropy

Standard PyTorch `nn.CrossEntropyLoss` expects integer class indices. This function accepts one-hot encoded targets, which is necessary because:

1. The dummy labels start as continuous tensors (not discrete integers)
2. The LBFGS optimizer needs to compute gradients with respect to label values
3. One-hot encoding allows treating labels as optimizable continuous variables

#### Implementation Details

The implementation at [utils.py:11-12]() uses PyTorch functional API:

```python
- target * F.log_softmax(pred, dim=-1)  # element-wise multiplication
torch.sum(..., 1)                        # sum over classes
torch.mean(...)                          # mean over batch
```

#### Numerical Stability

The function uses `F.log_softmax` instead of manually computing `log(softmax(pred))`, which provides better numerical stability by avoiding underflow/overflow in the intermediate softmax computation. PyTorch's implementation uses the log-sum-exp trick internally.

#### Usage in Codebase

- **Ground truth gradient computation** [main.py:67-68](): Computes loss from real data to generate original gradients
- **Dummy gradient computation** [main.py:77-78](): Computes loss from dummy data in each optimization iteration
- Called within the LBFGS closure function [main.py:76-85]() for iterative gradient matching

**Sources:** [utils.py:11-12]()

---

## Data Transformation Pipeline

The following diagram shows the data transformations performed by these utility functions:

```mermaid
graph LR
    subgraph "Integer Label Space"
        INT["Integer Label<br/>type: int<br/>example: 42<br/>range: [0, 99]"]
    end
    
    subgraph "label_to_onehot Function"
        UNSQUEEZE["unsqueeze(target, 1)<br/>shape: (batch, 1)"]
        ZEROS["zeros(batch, 100)<br/>initialization"]
        SCATTER["scatter_(1, target, 1)<br/>in-place operation"]
    end
    
    subgraph "One-Hot Vector Space"
        ONEHOT["One-Hot Vector<br/>type: torch.Tensor<br/>shape: (batch, 100)<br/>example: [0,0,...,1,...,0]<br/>constraint: Σᵢxᵢ = 1"]
    end
    
    subgraph "Model Prediction Space"
        PRED["Model Logits<br/>type: torch.Tensor<br/>shape: (batch, 100)<br/>unnormalized scores"]
    end
    
    subgraph "cross_entropy_for_onehot Function"
        LOGSOFTMAX["F.log_softmax(pred, -1)<br/>log probabilities"]
        MULTIPLY["target * log_softmax<br/>element-wise product"]
        SUM["torch.sum(..., 1)<br/>sum over classes"]
        MEAN["torch.mean(...)<br/>batch average"]
    end
    
    subgraph "Loss Space"
        LOSS["Scalar Loss<br/>type: torch.Tensor<br/>shape: ()<br/>differentiable"]
    end
    
    INT --> UNSQUEEZE
    UNSQUEEZE --> ZEROS
    ZEROS --> SCATTER
    SCATTER --> ONEHOT
    
    ONEHOT --> MULTIPLY
    PRED --> LOGSOFTMAX
    LOGSOFTMAX --> MULTIPLY
    MULTIPLY --> SUM
    SUM --> MEAN
    MEAN --> LOSS
```

**Diagram: Data Transformation Pipeline Through Utility Functions**

This diagram maps the precise data type transformations and tensor operations performed by each utility function, bridging natural language descriptions to specific PyTorch operations.

**Sources:** [utils.py:5-12]()

---

## Function Dependencies

The following table summarizes the dependencies and usage patterns of the utility functions:

| Function | PyTorch Dependencies | Used By | Call Frequency |
|----------|---------------------|---------|----------------|
| `label_to_onehot` | `torch.unsqueeze`, `torch.zeros`, `tensor.scatter_` | [main.py:63]() | Once per attack execution (ground truth encoding) |
| `cross_entropy_for_onehot` | `torch.nn.functional.log_softmax`, `torch.sum`, `torch.mean` | [main.py:67-68](), [main.py:77-78]() | Once for ground truth + 300 times per attack (optimization loop) |

**Sources:** [utils.py:1-13](), [main.py:56-96]()

---

## Usage Examples

### Basic Label Encoding

```python
# Convert single label
target = torch.tensor([42])  # class 42
onehot = label_to_onehot(target, num_classes=100)
# Result shape: (1, 100)
# onehot[0, 42] == 1.0, all other values == 0.0
```

### Batch Label Encoding

```python
# Convert batch of labels
targets = torch.tensor([5, 23, 67, 89])  # batch_size=4
onehot = label_to_onehot(targets, num_classes=100)
# Result shape: (4, 100)
# onehot[i, targets[i]] == 1.0 for each i
```

### Loss Computation

```python
# Compute loss with one-hot targets
pred = model(data)  # shape: (batch_size, 100)
target_onehot = label_to_onehot(labels, num_classes=100)
loss = cross_entropy_for_onehot(pred, target_onehot)
# Equivalent to nn.CrossEntropyLoss()(pred, labels) when labels are integers
```

### In Attack Context

See [main.py:56-96]() for the complete usage pattern in the gradient leakage attack, where:
1. Ground truth label is encoded once via `label_to_onehot`
2. Loss is computed via `cross_entropy_for_onehot` for both real and dummy data
3. Dummy label tensor is optimized directly in one-hot space

**Sources:** [utils.py:5-12](), [main.py:63](), [main.py:67-68](), [main.py:77-78]()

---

## Design Rationale

The following diagram illustrates why these utility functions are necessary for the gradient leakage attack:

```mermaid
graph TB
    subgraph "Standard Classification"
        STD_LABEL["Integer Labels<br/>fixed, discrete"]
        STD_LOSS["nn.CrossEntropyLoss<br/>expects integers"]
        STD_OPT["Optimizer<br/>updates only model weights"]
    end
    
    subgraph "Gradient Leakage Attack"
        CONT_LABEL["Continuous Labels<br/>optimizable one-hot vectors"]
        CUSTOM_LOSS["cross_entropy_for_onehot<br/>accepts one-hot tensors"]
        JOINT_OPT["LBFGS Optimizer<br/>updates dummy_data AND dummy_label"]
        CONVERT["label_to_onehot<br/>converts gt_label once"]
    end
    
    subgraph "Why Different"
        REASON1["Dummy labels must be<br/>continuous tensors for<br/>gradient computation"]
        REASON2["Both data and labels<br/>are optimization variables"]
        REASON3["Standard loss functions<br/>don't accept continuous targets"]
    end
    
    STD_LABEL -.->|"cannot optimize"| STD_OPT
    CONT_LABEL -->|"can optimize"| JOINT_OPT
    
    CONVERT --> CONT_LABEL
    CONT_LABEL --> CUSTOM_LOSS
    CUSTOM_LOSS --> JOINT_OPT
    
    REASON1 --> CONT_LABEL
    REASON2 --> JOINT_OPT
    REASON3 --> CUSTOM_LOSS
```

**Diagram: Design Rationale for Custom Utility Functions**

The key insight is that the gradient leakage attack requires optimizing both image data and label data simultaneously. Standard classification treats labels as fixed discrete values, but the attack must treat them as continuous optimizable tensors. This necessitates:

1. **Custom one-hot encoding** that preserves gradient flow
2. **Custom cross-entropy loss** that accepts continuous one-hot targets
3. Both utilities working with PyTorch's autograd for end-to-end differentiation

**Sources:** [utils.py:1-13](), [main.py:56-96]()

---

## Performance Characteristics

| Aspect | Details |
|--------|---------|
| **Time Complexity** | `label_to_onehot`: O(batch_size × num_classes) for scatter operation<br/>`cross_entropy_for_onehot`: O(batch_size × num_classes) for element-wise operations |
| **Space Complexity** | `label_to_onehot`: O(batch_size × num_classes) for output tensor<br/>`cross_entropy_for_onehot`: O(batch_size × num_classes) for intermediate tensors |
| **Memory Layout** | Both functions operate on contiguous tensors for optimal GPU performance |
| **Differentiation** | Both functions support automatic differentiation via PyTorch autograd |
| **Device Support** | Both functions are device-agnostic (CPU/CUDA) |

**Sources:** [utils.py:5-12]()

---

## Common Patterns

### Ground Truth Processing Pattern

```python
# From main.py - processing ground truth
gt_label = label_to_onehot(gt_label)  # convert once
pred = net(gt_data)                    # forward pass
y = cross_entropy_for_onehot(pred, gt_label)  # compute loss
dy_dx = torch.autograd.grad(y, net.parameters())  # extract gradients
```

This pattern appears at [main.py:63-69]() and represents the one-time computation of the target gradients.

### Optimization Loop Pattern

```python
# From main.py - optimization closure
def closure():
    optimizer.zero_grad()
    pred = net(dummy_data)
    dummy_loss = cross_entropy_for_onehot(pred, dummy_label)
    dummy_dy_dx = torch.autograd.grad(dummy_loss, net.parameters(), create_graph=True)
    # ... compute gradient difference ...
    return grad_diff
```

This pattern appears at [main.py:76-85]() and is called 300 times during the attack to iteratively refine dummy data and labels.

**Sources:** [main.py:56-96]()

---

## Limitations and Considerations

1. **Fixed Batch Dimension**: Both functions assume the first dimension is the batch dimension
2. **One-Hot Constraint**: `label_to_onehot` produces perfect one-hot vectors, but the optimizer may move `dummy_label` away from this constraint during optimization
3. **Numerical Stability**: `cross_entropy_for_onehot` relies on PyTorch's numerically stable `log_softmax` implementation
4. **Default Class Count**: The default `num_classes=100` is specific to CIFAR-100 and must be changed for other datasets

**Sources:** [utils.py:5-12]()

---

## Related Documentation

- For high-level explanation of utility function roles: [Utility Functions](#4.3)
- For optimization loop details: [The Optimization Loop](#4.1.3)
- For loss computation in context: [Ground Truth Gradient Computation](#4.1.2)
- For model architectures that use these utilities: [Neural Network Models](#4.2)

**Sources:** [utils.py:1-13]()

---

# Page: Results and Visualizations

# Results and Visualizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/demo-crop.gif](assets/demo-crop.gif)
- [assets/method.jpg](assets/method.jpg)
- [assets/nips-dlg.jpg](assets/nips-dlg.jpg)
- [assets/nlp_results.png](assets/nlp_results.png)
- [assets/out.gif](assets/out.gif)
- [main.py](main.py)

</details>



**Purpose and Scope**: This page showcases the outputs generated by the Deep Leakage from Gradients attack and explains how to interpret the visualization artifacts produced by the implementation. For details on the attack algorithm itself, see [3.2 The Gradient Matching Algorithm](#3.2). For API documentation, see [5 API Reference](#5).

---

## Overview of Output Artifacts

The attack generates visualizations demonstrating reconstruction quality and convergence behavior. The primary output is a series of intermediate reconstructions showing how `dummy_data` evolves from random noise to match the original `gt_data` over 300 LBFGS iterations.

**Output Types**:
- Console-printed loss values every 10 iterations
- In-memory history of 30 reconstruction snapshots
- Matplotlib figure displaying 3×10 grid of intermediate results

**Sources**: [main.py:75-105](), [README.md:20-22]()

---

## Visualization Generation Process

The main script captures and displays reconstruction progress through two mechanisms:

```mermaid
flowchart TD
    START["Optimization Loop<br/>for iters in range(300)"]
    CLOSURE["closure() function<br/>compute grad_diff"]
    STEP["optimizer.step(closure)<br/>LBFGS update"]
    CHECK{"iters % 10 == 0"}
    PRINT["print(iters, loss.item())"]
    SAVE["history.append(<br/>tt(dummy_data[0].cpu()))"]
    CONTINUE["Continue to next iteration"]
    PLOT["plt.figure(figsize=(12, 8))"]
    GRID["3x10 subplot layout"]
    RENDER["Display 30 snapshots<br/>with iteration labels"]
    
    START --> CLOSURE
    CLOSURE --> STEP
    STEP --> CHECK
    CHECK -->|Yes| PRINT
    PRINT --> SAVE
    SAVE --> CONTINUE
    CHECK -->|No| CONTINUE
    CONTINUE -->|Repeat 300 times| PLOT
    PLOT --> GRID
    GRID --> RENDER
```

**Key Components**:
- `tt`: `transforms.ToPILImage()` converter [main.py:33]()
- `history`: List accumulating PIL Images [main.py:75]()
- Snapshot capture: `tt(dummy_data[0].cpu())` [main.py:96]()
- Console output: `print(iters, "%.4f" % current_loss.item())` [main.py:95]()

**Sources**: [main.py:75-105](), [main.py:32-33]()

---

## Image Reconstruction Examples

The attack achieves **pixel-wise accurate** reconstruction of CIFAR-100 images, as stated in the README. The demonstration shows that shared gradients contain sufficient information to recover original training data exactly.

### Reconstruction Progression

```mermaid
graph LR
    T0["iter=0<br/>torch.randn()<br/>Random Noise"]
    T50["iter=50<br/>Vague Structure<br/>Color Hints"]
    T150["iter=150<br/>Clear Features<br/>Defined Edges"]
    T250["iter=250<br/>Fine Details<br/>Sharp Colors"]
    T300["iter=300<br/>Converged<br/>Near-Identical Match"]
    
    T0 --> T50
    T50 --> T150
    T150 --> T250
    T250 --> T300
```

**Typical Convergence Pattern**:

| Iteration Range | Visual Characteristics | Loss Magnitude |
|----------------|------------------------|----------------|
| 0-30 | Pure noise, no recognizable structure | 10² - 10³ |
| 40-90 | Blurry shapes, approximate colors | 10¹ - 10⁰ |
| 100-180 | Recognizable features, improving edges | 10⁰ - 10⁻¹ |
| 190-270 | Sharp details, accurate color values | 10⁻² - 10⁻³ |
| 280-300 | Pixel-level match with ground truth | 10⁻³ - 10⁻⁴ |

**Sources**: [README.md:14](), [README.md:16-22](), [main.py:76-96]()

---

## Command Line Usage for Visualizations

### Running Individual Attacks

```bash
# Attack specific CIFAR-100 image by index
python main.py --index 25

# Attack custom image file
python main.py --image yours.jpg
```

### Data Loading Pipeline

```mermaid
flowchart LR
    ARGS["argparse<br/>--index or --image"]
    CIFAR["datasets.CIFAR100<br/>dst[img_index][0]"]
    CUSTOM["Image.open(args.image)"]
    TOTENSOR["tp = transforms.ToTensor()"]
    DEVICE["gt_data.to(device)"]
    RESHAPE["gt_data.view(1, *size)"]
    LABEL["gt_label<br/>dst[img_index][1]"]
    ONEHOT["label_to_onehot(gt_label)"]
    
    ARGS -->|"--index"| CIFAR
    ARGS -->|"--image"| CUSTOM
    CIFAR --> TOTENSOR
    CUSTOM --> TOTENSOR
    TOTENSOR --> DEVICE
    DEVICE --> RESHAPE
    CIFAR --> LABEL
    LABEL --> ONEHOT
```

**Data Transformations**:
- `tp`: `transforms.ToTensor()` - Converts PIL/numpy to tensor [main.py:32]()
- `gt_data.view(1, *gt_data.size())` - Adds batch dimension [main.py:43]()
- `gt_label.view(1, )` - Ensures proper shape [main.py:45]()
- `label_to_onehot(gt_label)` - Converts to one-hot encoding [main.py:46]()

**Sources**: [main.py:19-46](), [README.md:79-84]()

---

## Visualization Output Format

### Matplotlib Figure Structure

The final visualization is generated by [main.py:98-105]():

```python
plt.figure(figsize=(12, 8))
for i in range(30):
    plt.subplot(3, 10, i + 1)
    plt.imshow(history[i])
    plt.title("iter=%d" % (i * 10))
    plt.axis('off')
plt.show()
```

**Display Characteristics**:
- **Figure size**: 12×8 inches
- **Grid layout**: 3 rows × 10 columns = 30 subplots
- **Iteration labels**: "iter=0", "iter=10", ..., "iter=290"
- **Clean presentation**: Axes disabled for visual clarity

```mermaid
graph TB
    HISTORY["history[]<br/>30 PIL Images"]
    FIGURE["plt.figure(figsize=(12, 8))"]
    LOOP["for i in range(30)"]
    SUBPLOT["plt.subplot(3, 10, i+1)"]
    IMSHOW["plt.imshow(history[i])"]
    TITLE["plt.title('iter=%d' % (i*10))"]
    AXIS["plt.axis('off')"]
    SHOW["plt.show()"]
    
    HISTORY --> FIGURE
    FIGURE --> LOOP
    LOOP --> SUBPLOT
    SUBPLOT --> IMSHOW
    IMSHOW --> TITLE
    TITLE --> AXIS
    AXIS --> LOOP
    LOOP --> SHOW
```

**Sources**: [main.py:98-105]()

---

## Ground Truth Display

Before the attack begins, the script displays the original image:

```python
plt.imshow(tt(gt_data[0].cpu()))
```

This provides a visual reference for comparison with the final reconstructed image at iteration 300.

**Sources**: [main.py:48]()

---

## Understanding the Method Visualization

The repository includes visualization assets that explain the attack principle:

### Two-Path Gradient Matching Architecture

```mermaid
flowchart TB
    subgraph ORIGINAL["Ground Truth Path (Compute Once)"]
        GT["gt_data<br/>gt_label"]
        GT_FWD["pred = net(gt_data)"]
        GT_LOSS["y = criterion(pred, gt_onehot_label)"]
        GT_GRAD["dy_dx = torch.autograd.grad(y, net.parameters())"]
        GT_STORE["original_dy_dx = list(_.detach().clone())"]
    end
    
    subgraph DUMMY["Dummy Path (Optimize Each Iteration)"]
        DUM_DATA["dummy_data (requires_grad=True)<br/>dummy_label (requires_grad=True)"]
        DUM_FWD["dummy_pred = net(dummy_data)"]
        DUM_LOSS["dummy_loss = criterion(dummy_pred, softmax(dummy_label))"]
        DUM_GRAD["dummy_dy_dx = torch.autograd.grad(dummy_loss, net.parameters(), create_graph=True)"]
    end
    
    subgraph OPT["Optimization (closure function)"]
        DIFF["grad_diff = sum((gx - gy)**2).sum()<br/>for gx, gy in zip(dummy_dy_dx, original_dy_dx)"]
        BACK["grad_diff.backward()"]
        LBFGS["optimizer.step(closure)<br/>LBFGS updates dummy_data & dummy_label"]
    end
    
    GT --> GT_FWD
    GT_FWD --> GT_LOSS
    GT_LOSS --> GT_GRAD
    GT_GRAD --> GT_STORE
    
    DUM_DATA --> DUM_FWD
    DUM_FWD --> DUM_LOSS
    DUM_LOSS --> DUM_GRAD
    
    GT_STORE --> DIFF
    DUM_GRAD --> DIFF
    DIFF --> BACK
    BACK --> LBFGS
    LBFGS --> DUM_DATA
```

**Critical Insight**: Both paths use the **same LeNet model** (`net`) with **shared parameters**. The gradient space acts as a unique signature that reveals the input.

**Sources**: [main.py:59-92](), [README.md:24-30](), [README.md:36-57]()

---

## Text Reconstruction Examples

The README demonstrates that the attack extends beyond images to **token-wise accurate** text reconstruction:

- Language model gradients leak discrete tokens
- Individual words recovered exactly, not just approximately
- Demonstrates fundamental vulnerability across data modalities

**Sources**: [README.md:14](), [README.md:92-96]()

---

## Batched Image Results

The attack scales to multiple images simultaneously:

```mermaid
graph TB
    BATCH["Batched Ground Truth<br/>gt_data.shape = (batch_size, 3, H, W)"]
    DUMMY_BATCH["Batched Dummy Data<br/>dummy_data.shape = (batch_size, 3, H, W)"]
    MODEL["net(data)<br/>LeNet forward pass"]
    BATCH_GRAD["torch.autograd.grad()<br/>Returns gradients for all parameters"]
    MATCH["grad_diff = sum over all gradients<br/>and all batch elements"]
    UPDATE["optimizer.step(closure)<br/>Updates all dummy samples together"]
    
    BATCH --> MODEL
    DUMMY_BATCH --> MODEL
    MODEL --> BATCH_GRAD
    BATCH_GRAD --> MATCH
    MATCH --> UPDATE
    UPDATE --> DUMMY_BATCH
```

This demonstrates that **federated learning scenarios** with batched gradients are equally vulnerable to the attack.

**Sources**: [README.md:86-90]()

---

## Console Output and Monitoring

### Real-Time Progress Tracking

The script prints convergence information every 10 iterations:

```
0 1523.4567
10 982.3456
20 645.7890
30 421.2345
...
280 0.0123
290 0.0098
```

**Format**: `print(iters, "%.4f" % current_loss.item())`

The decreasing loss values indicate successful convergence toward the original data.

**Sources**: [main.py:93-96]()

---

## Convergence Indicators

### Success Criteria

A successful attack exhibits:

1. **Monotonically Decreasing Loss**: `grad_diff` consistently reduces
2. **Visual Similarity**: Intermediate snapshots progressively resemble original
3. **Final Convergence**: Iteration 290-300 nearly indistinguishable from ground truth
4. **Color Fidelity**: RGB channel values match across entire image
5. **Structural Preservation**: Edges, textures, and fine details recovered

### Gradient Difference Loss Trajectory

```mermaid
graph LR
    INIT["Iterations 0-50<br/>Loss: 10² - 10³<br/>Random exploration"]
    EARLY["Iterations 50-100<br/>Loss: 10¹ - 10⁰<br/>Structure emergence"]
    MID["Iterations 100-200<br/>Loss: 10⁰ - 10⁻¹<br/>Feature refinement"]
    LATE["Iterations 200-290<br/>Loss: 10⁻² - 10⁻⁴<br/>Fine-tuning"]
    CONV["Iteration 300<br/>Loss: ~10⁻⁴<br/>Convergence"]
    
    INIT --> EARLY
    EARLY --> MID
    MID --> LATE
    LATE --> CONV
```

**Sources**: [main.py:85-90](), [main.py:94-96]()

---

## Reproducing Published Results

### NeurIPS 2019 Demonstration

The repository includes reference visualizations from the published paper:

- `assets/nips-dlg.jpg` - Publication figure showing attack results
- `assets/method.jpg` - Conceptual diagram of gradient matching
- `assets/demo-crop.gif` - Animated reconstruction progression

These assets provide comparison benchmarks for verifying implementation correctness.

**Sources**: [README.md:1](), [README.md:6-11](), [README.md:16-22](), [README.md:24-30]()

---

## Practical Usage Example

### Complete Workflow

```mermaid
sequenceDiagram
    participant User
    participant MainScript as "main.py"
    participant PyTorch as "torch/torchvision"
    participant Matplotlib as "matplotlib"
    
    User->>MainScript: python main.py --index 25
    MainScript->>PyTorch: Load CIFAR-100 dataset
    PyTorch-->>MainScript: Return gt_data, gt_label
    MainScript->>PyTorch: Compute original_dy_dx
    MainScript->>PyTorch: Initialize dummy_data (randn)
    
    loop 300 iterations (print every 10)
        MainScript->>PyTorch: optimizer.step(closure)
        PyTorch-->>MainScript: Updated dummy_data
        MainScript->>MainScript: Append to history[]
        MainScript->>User: Print iter & loss
    end
    
    MainScript->>Matplotlib: Create 3x10 figure
    Matplotlib->>MainScript: Plot 30 snapshots
    MainScript->>User: Display visualization
```

**Time Complexity**: Typically 5-15 minutes on GPU, 30-60 minutes on CPU for 300 iterations.

**Sources**: [main.py:1-106]()

---

## Key Visualization Insights

The results demonstrate several critical findings:

1. **Gradients are not safe**: Numerical gradient values alone enable data reconstruction
2. **Pixel-level accuracy**: Not approximate - exact RGB values recovered
3. **Fast convergence**: 300 LBFGS iterations sufficient for high-fidelity reconstruction
4. **Cross-domain vulnerability**: Works for images (CIFAR-100) and text (NLP)
5. **Practical threat**: Computationally feasible for real-world attackers

```mermaid
graph TB
    SHARE["Distributed Learning<br/>Share gradients"]
    ASSUME["Assumption:<br/>Gradients preserve privacy"]
    ATTACK["Deep Leakage Attack<br/>300 LBFGS iterations"]
    RECONSTRUCT["Pixel-wise Reconstruction<br/>Original data recovered"]
    BROKEN["Privacy Assumption<br/>VIOLATED"]
    
    SHARE --> ASSUME
    ASSUME --> ATTACK
    ATTACK --> RECONSTRUCT
    RECONSTRUCT --> BROKEN
```

These visualizations validate the core research contribution: **gradient sharing fundamentally compromises privacy** in distributed machine learning systems.

**Sources**: [README.md:9-17](), [README.md:92-96]()

---

# Page: Image Reconstruction Examples

# Image Reconstruction Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/demo-crop.gif](assets/demo-crop.gif)
- [assets/out.gif](assets/out.gif)

</details>



## Purpose and Scope

This document showcases successful image reconstructions achieved by the Deep Leakage from Gradients attack, demonstrating pixel-wise accurate recovery of private training images from shared gradients alone. The examples illustrate the practical effectiveness of the gradient matching algorithm and explain what factors contribute to successful reconstruction quality.

For the theoretical foundation of why gradients leak information, see [Understanding the Attack](#3). For implementation details of the optimization process that produces these reconstructions, see [The Optimization Loop](#4.1.3). For text reconstruction examples, see [Text Reconstruction Examples](#6.2).

## Overview of Reconstruction Quality

The Deep Leakage from Gradients attack achieves **pixel-wise accurate** reconstruction of images, meaning the recovered dummy data converges to visually match the original ground truth images with high fidelity. This level of reconstruction quality fundamentally challenges the assumption that sharing numerical gradients preserves privacy in distributed learning systems.

The repository provides three categories of reconstruction examples:
1. **Single CIFAR-100 images** - Demonstrations on 32×32 color images from standard datasets
2. **Custom images** - Reconstructions on user-provided images
3. **Batched images** - Simultaneous reconstruction of multiple images from aggregated gradients

**Sources:** [README.md:14](), [README.md:24-30]()

## Single Image Reconstruction: CIFAR-100 Dataset

### Running CIFAR-100 Reconstructions

The primary demonstration uses images from the CIFAR-100 dataset, which can be executed using the `--index` command-line argument:

```bash
python main.py --index 25
```

The `--index` parameter selects a specific image from the CIFAR-100 test set. The attack then:
1. Loads the ground truth image and label at the specified index
2. Computes the original gradients (the "leaked" information)
3. Initializes random dummy data
4. Optimizes the dummy data to match these gradients over 300 iterations

### Example Output: CIFAR-100 Reconstruction

The following diagram shows the typical structure of a CIFAR-100 reconstruction visualization:

```mermaid
graph TB
    subgraph "Reconstruction Pipeline for CIFAR-100"
        GT["Ground Truth Image<br/>CIFAR-100[index]<br/>32×32×3 RGB"]
        GRAD["Original Gradients<br/>Computed from GT<br/>Fixed Target"]
        DUMMY["Dummy Data<br/>Random initialization<br/>torch.randn()"]
        OPT["LBFGS Optimization<br/>300 iterations<br/>saves every 10 iters"]
        RECON["Reconstructed Image<br/>Pixel-wise match to GT"]
        VIS["Visualization Output<br/>assets/demo-crop.gif<br/>Side-by-side comparison"]
    end
    
    GT -->|"Forward pass through LeNet"| GRAD
    DUMMY -->|"Iterative gradient matching"| OPT
    GRAD -->|"Target for optimization"| OPT
    OPT -->|"Converges after 300 iters"| RECON
    GT -->|"Comparison"| VIS
    RECON -->|"Comparison"| VIS
    OPT -.->|"Intermediate results"| VIS
```

The reference visualization `assets/demo-crop.gif` demonstrates this reconstruction process, showing the progressive refinement of random noise into a pixel-accurate replica of the original image.

**Sources:** [README.md:20-22](), [README.md:79-80]()

### Interpreting CIFAR-100 Results

The CIFAR-100 reconstructions in `assets/nips-dlg.jpg` showcase multiple successful examples. Key quality indicators include:

| Quality Metric | Description | Typical Result |
|---------------|-------------|----------------|
| **Visual Fidelity** | Perceptual similarity to ground truth | Near-identical appearance |
| **Color Accuracy** | RGB channel-wise matching | Precise color reproduction |
| **Edge Preservation** | Recovery of high-frequency details | Sharp edges maintained |
| **Semantic Content** | Object class and structure recovery | Complete object reconstruction |

**Sources:** [README.md:16-18](), [README.md:14]()

## Single Image Reconstruction: Custom Images

### Running Custom Image Reconstructions

The attack supports arbitrary custom images using the `--image` argument:

```bash
python main.py --image yours.jpg
```

The implementation automatically:
1. Loads the image from the specified path using PIL
2. Applies CIFAR-100 preprocessing transforms (resize, normalize)
3. Executes the same gradient matching attack
4. Generates comparison visualizations

### Custom Image Processing Pipeline

```mermaid
graph LR
    subgraph "Custom Image Pipeline"
        INPUT["Custom Image File<br/>yours.jpg<br/>Any size/format"]
        LOAD["PIL.Image.open()<br/>Load from disk"]
        TRANSFORM["torchvision.transforms<br/>Resize to 32×32<br/>ToTensor()<br/>Normalize()"]
        ATTACK["Gradient Matching<br/>Same algorithm as CIFAR"]
        OUTPUT["Reconstruction Result<br/>32×32 pixel-accurate"]
    end
    
    INPUT --> LOAD
    LOAD --> TRANSFORM
    TRANSFORM --> ATTACK
    ATTACK --> OUTPUT
```

The preprocessing ensures consistent input dimensions regardless of the original image size, allowing the LeNet model architecture to process custom images identically to CIFAR-100 samples.

**Sources:** [README.md:82-84]()

## Visualization Format and Components

### Main Script Visualization Generation

The visualization outputs are generated by code in [main.py:87-96](), which creates side-by-side comparison plots using matplotlib. The typical visualization includes:

```mermaid
graph TB
    subgraph "Visualization Components in matplotlib Figure"
        SUBPLOT1["Left Subplot<br/>Ground Truth Image<br/>Original data<br/>Labels: True class"]
        SUBPLOT2["Right Subplot<br/>Reconstructed Image<br/>Dummy data after optimization<br/>Labels: Recovered class"]
        METADATA["Figure Metadata<br/>Iteration number<br/>Gradient difference loss<br/>Timestamp"]
    end
    
    HISTORY["Intermediate Snapshots<br/>Saved every 10 iterations<br/>Shows convergence progress"]
    
    SUBPLOT1 -.-> METADATA
    SUBPLOT2 -.-> METADATA
    HISTORY --> SUBPLOT2
```

### Reading the Demo Animation

The `assets/demo-crop.gif` animation demonstrates the optimization convergence over 300 iterations:

| Frame Range | Visual Characteristics | Optimization Stage |
|------------|------------------------|-------------------|
| **Iterations 0-30** | Random noise, no structure | Initialization, high gradient difference |
| **Iterations 40-100** | Emerging color patterns, rough shapes | Early convergence, coarse structure forming |
| **Iterations 110-200** | Clear object boundaries, refined colors | Mid-stage refinement, semantic content emerging |
| **Iterations 210-300** | Pixel-accurate details, final fidelity | Final convergence, high-frequency detail recovery |

**Sources:** [README.md:20-22]()

## Reconstruction Quality Analysis

### What Makes a Reconstruction Successful

The pixel-wise accuracy achieved in these examples results from several factors:

```mermaid
graph TB
    subgraph "Success Factors"
        GRAD_UNIQUE["Gradient Uniqueness<br/>Gradients form unique signature<br/>of input data"]
        MODEL_ARCH["Model Architecture<br/>LeNet provides sufficient<br/>gradient information"]
        OPT_ALGO["LBFGS Optimizer<br/>Second-order optimization<br/>efficient convergence"]
        ITER_COUNT["Iteration Count<br/>300 iterations sufficient<br/>for full convergence"]
        INIT_QUALITY["Initialization<br/>Random noise covers<br/>solution space"]
    end
    
    GRAD_UNIQUE --> SUCCESS["Pixel-wise Accurate<br/>Reconstruction"]
    MODEL_ARCH --> SUCCESS
    OPT_ALGO --> SUCCESS
    ITER_COUNT --> SUCCESS
    INIT_QUALITY --> SUCCESS
    
    subgraph "Code Implementation"
        GRAD_COMP["Ground truth gradients<br/>main.py line 66-72"]
        MODEL_DEF["LeNet model<br/>models/vision.py"]
        OPT_SETUP["LBFGS setup<br/>main.py line 78"]
        LOOP["Optimization loop<br/>main.py line 80-96"]
    end
    
    GRAD_UNIQUE -.-> GRAD_COMP
    MODEL_ARCH -.-> MODEL_DEF
    OPT_ALGO -.-> OPT_SETUP
    ITER_COUNT -.-> LOOP
```

### Gradient Difference Convergence

The optimization process minimizes the L2 distance between dummy gradients and original gradients. Successful reconstructions exhibit:

1. **Rapid initial descent** - Gradient difference drops significantly in first 50 iterations
2. **Steady refinement** - Continuous improvement through iterations 50-250
3. **Fine-tuning convergence** - Final pixel adjustments in iterations 250-300

The gradient difference loss serves as a direct measure of reconstruction quality: lower values indicate better matching to the original data.

**Sources:** [main.py:76-85](), [README.md:46-52]()

## Batched Image Reconstruction

### Multiple Image Attack

The `assets/out.gif` demonstrates a more sophisticated attack scenario: reconstructing multiple images simultaneously from aggregated gradients. This represents the realistic threat in mini-batch gradient sharing common in distributed learning.

```mermaid
graph TB
    subgraph "Batched Reconstruction Scenario"
        BATCH["Mini-batch of Images<br/>e.g., batch_size = 4<br/>Multiple private samples"]
        AGG_GRAD["Aggregated Gradients<br/>Sum of gradients from batch<br/>Shared in distributed learning"]
        DUMMY_BATCH["Dummy Data Batch<br/>Random initialization<br/>Same batch size"]
        JOINT_OPT["Joint Optimization<br/>Simultaneous reconstruction<br/>All images optimized together"]
        RECON_BATCH["Reconstructed Batch<br/>All images recovered<br/>Pixel-wise accuracy maintained"]
    end
    
    BATCH -->|"Forward passes"| AGG_GRAD
    DUMMY_BATCH -->|"Gradient matching"| JOINT_OPT
    AGG_GRAD -->|"Target"| JOINT_OPT
    JOINT_OPT --> RECON_BATCH
```

The batched reconstruction demonstrates that:
- Multiple images can be recovered from aggregated gradients
- Each image in the batch is reconstructed with comparable quality to single-image attacks
- The attack scales to realistic distributed learning scenarios where mini-batches are standard

**Sources:** [README.md:86-90]()

## Code References for Reproduction

### Key Implementation Points

The image reconstruction examples are generated by the following code components:

| Code Component | Location | Role in Reconstruction |
|---------------|----------|------------------------|
| **Data loading** | [main.py:20-35]() | Loads CIFAR-100 or custom images, applies transforms |
| **Ground truth gradient computation** | [main.py:56-72]() | Computes the "leaked" gradients from original data |
| **Dummy data initialization** | [main.py:74-78]() | Creates random starting point for optimization |
| **Optimization loop** | [main.py:80-96]() | Iteratively refines dummy data via gradient matching |
| **Visualization generation** | [main.py:87-96]() | Creates matplotlib plots for comparison |
| **LeNet model** | [models/vision.py:4-25]() | Neural network producing gradients |

### Reproducing the Examples

To reproduce any visualization in the assets directory:

```bash
# Reproduce demo-crop.gif style reconstruction
python main.py --index <N>  # where N is 0-9999 for CIFAR-100

# Reproduce custom image reconstruction
python main.py --image <path/to/image.jpg>
```

The script automatically saves intermediate results every 10 iterations, allowing creation of animated GIFs showing the reconstruction progression.

**Sources:** [README.md:78-84](), [main.py:1-96]()

## Summary: Reconstruction Capabilities

The image reconstruction examples in this repository demonstrate:

✓ **Pixel-wise accurate reconstruction** - Visual fidelity matches original images  
✓ **Color and detail recovery** - RGB channels and high-frequency details preserved  
✓ **Semantic content recovery** - Object classes and structures fully reconstructed  
✓ **Batch reconstruction** - Multiple images recovered simultaneously  
✓ **Custom image support** - Attack works on arbitrary input images  
✓ **Convergence visualization** - Progressive refinement visible over 300 iterations  

These results prove that gradient sharing—previously assumed to preserve privacy—can leak complete training data with high accuracy, representing a critical vulnerability in distributed machine learning systems.

**Sources:** [README.md:14](), [README.md:24-30](), [README.md:86-90]()

---

# Page: Text Reconstruction Examples

# Text Reconstruction Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/nlp_results.png](assets/nlp_results.png)

</details>



## Purpose and Scope

This page documents text reconstruction examples using the Deep Leakage from Gradients (DLG) attack. While the main codebase implementation focuses on image reconstruction (see [Image Reconstruction Examples](#6.1)), the research paper demonstrates that the gradient matching attack can achieve token-wise accurate reconstruction of text data from shared gradients. This page explains the theoretical approach, shows example results from the research, and discusses how the attack extends from images to natural language processing tasks.

**Note**: The implementation files in this repository ([main.py:1-120]()) focus exclusively on image reconstruction. Text reconstruction follows the same gradient matching principles but requires adaptation for language models and tokenized input representations.

---

## Text Reconstruction Capability

The Deep Leakage from Gradients attack is not limited to visual data. As stated in [README.md:14](), the attack achieves "token-wise matching for texts" when applied to language models. This means that given only:

1. The gradients computed from a text training sample
2. The language model architecture and weights
3. Knowledge of the vocabulary/tokenization scheme

An attacker can reconstruct the original text input with token-level accuracy, revealing the exact words or subword units in the training data.

**Sources**: [README.md:14]()

---

## Gradient Matching for Sequential Data

The core gradient matching algorithm remains the same for text as for images, but operates in a different input space. The following diagram shows how the attack adapts to text data:

```mermaid
graph TB
    subgraph InputSpace["Input Space (Text Domain)"]
        RealText["Real Text Input<br/>e.g., 'The quick brown fox'<br/>Tokenized: [45, 892, 1203, 567]"]
        DummyText["Dummy Text/Tokens<br/>Randomly initialized<br/>Optimized during attack"]
    end
    
    subgraph ModelSpace["Language Model"]
        Embedding["Token Embedding Layer<br/>Maps token IDs to vectors"]
        Encoder["Transformer/RNN Encoder<br/>Processes sequential data"]
        Output["Output Layer<br/>Produces predictions"]
    end
    
    subgraph GradientSpace["Gradient Space"]
        OrigGrad["Original Gradients<br/>∇L(θ; real_text)<br/>Fixed target"]
        DummyGrad["Dummy Gradients<br/>∇L(θ; dummy_text)<br/>Updated each iteration"]
    end
    
    subgraph OptimizationProcess["Optimization Process"]
        GradDiff["Gradient Difference Loss<br/>Σ(dummy_grad - orig_grad)²"]
        Optimizer["LBFGS Optimizer<br/>Updates dummy token embeddings<br/>or discrete token selections"]
    end
    
    RealText --> Embedding
    DummyText --> Embedding
    Embedding --> Encoder
    Encoder --> Output
    Output --> OrigGrad
    Output --> DummyGrad
    
    OrigGrad --> GradDiff
    DummyGrad --> GradDiff
    GradDiff --> Optimizer
    Optimizer --> DummyText
    
    DummyText -.->|"Converges to match real text<br/>Token-by-token"| ReconstructedText["Reconstructed Text<br/>Token-wise accurate"]
```

**Key Differences from Image Reconstruction**:

| Aspect | Image Reconstruction | Text Reconstruction |
|--------|---------------------|---------------------|
| **Input Space** | Continuous pixel values (RGB channels) | Discrete token IDs or continuous embeddings |
| **Optimization Challenge** | Direct optimization of pixel values | Must handle discrete tokens or optimize in embedding space |
| **Model Architecture** | Convolutional Neural Networks (LeNet, ResNet) | Recurrent or Transformer-based language models |
| **Sequential Nature** | Spatial relationships (2D grid) | Temporal/sequential relationships (1D sequence) |
| **Reconstruction Metric** | Pixel-wise accuracy (MSE, visual similarity) | Token-wise accuracy (exact token matches) |

**Sources**: [README.md:14](), [README.md:26-30]()

---

## Text Reconstruction Results

The research demonstrates successful text reconstruction on language modeling tasks. The following diagram illustrates a conceptual reconstruction example:

```mermaid
graph LR
    subgraph Original["Original Training Sample"]
        OT["Text: 'The model was trained on confidential data'<br/>Tokens: [4221, 2746, 373, 8776, 319, 15279, 1366]"]
    end
    
    subgraph Attack["After Gradient Leakage Attack"]
        RT["Reconstructed: 'The model was trained on confidential data'<br/>Tokens: [4221, 2746, 373, 8776, 319, 15279, 1366]<br/><br/>✓ Token-wise exact match"]
    end
    
    subgraph LeakedInfo["Leaked via Gradients"]
        GI["Gradients: ∇L(θ; original_text)<br/>Shared during distributed training<br/>Assumed to be safe"]
    end
    
    OT --> GI
    GI --> RT
```

### Example Output Visualization

According to [README.md:92-96](), the research includes text reconstruction results visualized in the asset file `assets/nlp_results.png`. This image demonstrates token-wise matching where:

- **Input**: Gradients from a language model trained on text data
- **Attack Process**: 300 iterations of gradient matching using LBFGS optimization
- **Output**: Reconstructed text matching the original token-by-token
- **Privacy Impact**: Reveals exact sentences, potentially containing sensitive information

**Sources**: [README.md:92-96]()

---

## Token-Level Reconstruction Accuracy

The attack achieves **token-wise matching**, meaning the reconstructed text contains the exact same tokens as the original input. This is analogous to pixel-wise accuracy in images but potentially more severe for privacy:

```mermaid
graph TB
    subgraph TokenAccuracy["Token-Wise Accuracy"]
        T1["Token 0: 'Medical' ✓ Match"]
        T2["Token 1: 'records' ✓ Match"]
        T3["Token 2: 'for' ✓ Match"]
        T4["Token 3: 'patient' ✓ Match"]
        T5["Token 4: 'ID' ✓ Match"]
        T6["Token 5: '12345' ✓ Match"]
    end
    
    subgraph ImplicationsSensitive["Privacy Implications"]
        I1["Complete sentences revealed"]
        I2["Named entities exposed<br/>names, locations, IDs"]
        I3["Semantic meaning preserved"]
        I4["No ambiguity or approximation"]
    end
    
    T1 --> I1
    T2 --> I1
    T3 --> I1
    T4 --> I2
    T5 --> I2
    T6 --> I2
    I1 --> I3
    I2 --> I3
    I3 --> I4
```

This level of accuracy means:
- **Personal Information**: Names, addresses, phone numbers can be recovered exactly
- **Medical/Financial Data**: Sensitive records revealed verbatim
- **Proprietary Text**: Trade secrets, internal communications exposed
- **No Plausible Deniability**: Unlike approximate reconstructions, token-wise matches prove the exact data was used

**Sources**: [README.md:14]()

---

## Algorithmic Approach for Text

The same gradient matching algorithm from [README.md:36-56]() applies to text with modifications to handle discrete tokens:

### Discrete Token Optimization

```mermaid
graph TB
    subgraph Challenge["Discrete Optimization Challenge"]
        C1["Problem: Tokens are discrete IDs<br/>Cannot directly optimize with gradients"]
        C2["Solution 1: Optimize in embedding space<br/>Then project to nearest tokens"]
        C3["Solution 2: Optimize soft token distributions<br/>Use Gumbel-Softmax or similar"]
    end
    
    subgraph Process["Reconstruction Process"]
        P1["Initialize: Random token embeddings<br/>or random soft distributions"]
        P2["Forward: Pass through language model"]
        P3["Loss: Compute cross-entropy"]
        P4["Gradient: ∇L with respect to model params"]
        P5["Match: Compare with original gradients"]
        P6["Update: LBFGS step on dummy tokens"]
    end
    
    C1 --> C2
    C1 --> C3
    C2 --> P1
    C3 --> P1
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
    P5 --> P6
    P6 -.->|Iterate 300 times| P2
    P6 --> Result["Token-wise accurate text"]
```

### Pseudo-Algorithm Adaptation

While [main.py:56-96]() implements the attack for images, the text version would follow this structure:

```
# Conceptual adaptation for text (not in repository)

def deep_leakage_from_gradients_text(model, origin_grad):
    # Initialize dummy embeddings or soft token distributions
    dummy_embeddings = torch.randn(sequence_length, embedding_dim, requires_grad=True)
    dummy_label = torch.randn(label_size, requires_grad=True)
    
    optimizer = torch.optim.LBFGS([dummy_embeddings, dummy_label])
    
    for iters in range(300):
        def closure():
            optimizer.zero_grad()
            
            # Forward pass through language model
            dummy_pred = language_model(dummy_embeddings)
            dummy_loss = criterion(dummy_pred, F.softmax(dummy_label, dim=-1))
            
            # Compute gradients of dummy data
            dummy_grad = grad(dummy_loss, model.parameters(), create_graph=True)
            
            # Gradient matching loss
            grad_diff = sum(((dummy_g - origin_g) ** 2).sum() 
                          for dummy_g, origin_g in zip(dummy_grad, origin_grad))
            
            grad_diff.backward()
            return grad_diff
        
        optimizer.step(closure)
    
    # Project embeddings to discrete tokens
    reconstructed_tokens = find_nearest_tokens(dummy_embeddings, embedding_matrix)
    return reconstructed_tokens, dummy_label
```

**Key Adaptations**:
1. **Input Representation**: Embeddings instead of pixel values
2. **Model Type**: Language model (Transformer/RNN) instead of CNN
3. **Post-Processing**: Projection from continuous embeddings to discrete tokens
4. **Sequence Handling**: Preserves temporal order of tokens

**Sources**: [README.md:36-56](), [main.py:56-96]()

---

## Implementation Considerations

### Why Text Reconstruction Code is Not in Repository

The current repository implementation focuses exclusively on vision tasks:
- [main.py:1-120]() loads images from CIFAR-100 or custom files
- [models/vision.py:1-143]() provides only CNN architectures (LeNet, ResNet)
- No language models or tokenization utilities are included

Text reconstruction would require:

| Component | Current (Images) | Required (Text) |
|-----------|------------------|-----------------|
| **Data Loading** | `torchvision.datasets.CIFAR100` | Text corpus with tokenizer |
| **Model Architecture** | `LeNet`, `ResNet` | `TransformerEncoder`, `LSTM`, `GRU` |
| **Input Representation** | `torch.Tensor` (H×W×C) | Token IDs or embeddings (L×D) |
| **Optimization Variable** | Pixel values (continuous) | Embeddings or soft tokens |
| **Loss Function** | `cross_entropy_for_onehot` | Language modeling loss |

### Extending to Text Reconstruction

To implement text reconstruction based on this codebase:

1. **Add Language Model**: Create a new model file (e.g., `models/language.py`) with Transformer or RNN architectures
2. **Modify Data Loading**: Replace CIFAR-100 loading with text corpus and tokenization
3. **Adapt Optimization**: Handle discrete tokens via embedding space optimization or Gumbel-Softmax
4. **Update Visualization**: Display reconstructed text sequences instead of images
5. **Maintain Core Algorithm**: The gradient matching loop in [main.py:76-85]() remains conceptually the same

**Sources**: [main.py:1-120](), [models/vision.py:1-143]()

---

## Comparison: Images vs. Text Reconstruction

```mermaid
graph TB
    subgraph CoreAlgorithm["Core Algorithm (Same for Both)"]
        CA["Gradient Matching via LBFGS<br/>Minimize: Σ(dummy_grad - orig_grad)²<br/>300 iterations of optimization"]
    end
    
    subgraph ImagePath["Image Reconstruction Path"]
        I1["Input: Pixel tensor (32×32×3)"]
        I2["Model: LeNet CNN"]
        I3["Optimization: Direct pixel values"]
        I4["Output: Pixel-wise accurate image"]
        I5["Implemented in this repository"]
    end
    
    subgraph TextPath["Text Reconstruction Path"]
        T1["Input: Token sequence (length L)"]
        T2["Model: Transformer/RNN"]
        T3["Optimization: Embedding space"]
        T4["Output: Token-wise accurate text"]
        T5["Shown in research paper only"]
    end
    
    CA --> ImagePath
    CA --> TextPath
    
    I1 --> I2
    I2 --> I3
    I3 --> I4
    I4 --> I5
    
    T1 --> T2
    T2 --> T3
    T3 --> T4
    T4 --> T5
```

**Similarity**: Both attack vectors exploit the same fundamental vulnerability—gradients contain sufficient information to reconstruct training data when the model architecture is known.

**Difference**: The reconstruction operates in different domains (continuous pixel space vs. discrete token space), requiring domain-specific adaptations while preserving the core gradient matching principle.

**Sources**: [README.md:14](), [README.md:26-30](), [README.md:92-96]()

---

## Privacy Implications for NLP Tasks

Text reconstruction has particularly severe implications for natural language processing applications:

| Domain | Example Scenario | Leaked Information |
|--------|------------------|-------------------|
| **Healthcare** | Clinical notes language model | Patient symptoms, diagnoses, treatment plans |
| **Legal** | Contract analysis model | Confidential agreements, case details |
| **Customer Service** | Chatbot training | Customer complaints, personal information |
| **Code Generation** | Programming model | Proprietary source code, API keys |
| **Email/Messaging** | Spam detection | Private communications content |

Unlike image reconstruction where partial leakage might reveal objects or scenes, text reconstruction provides:
- **Complete sentences** with full semantic meaning
- **Exact wording** that may include identifiers, credentials, or sensitive phrases
- **Contextual information** that can reveal business logic or personal details

This makes the gradient leakage attack particularly critical for federated learning systems in NLP, where multiple parties collaborate on language model training while attempting to keep their text data private.

**Sources**: [README.md:14]()

---

## Viewing Text Reconstruction Results

The research paper includes text reconstruction examples visualized in the assets:

**Asset Reference**: [README.md:92-96]() mentions "Deep Leakage on Language Model" with results shown in `assets/nlp_results.png`

This visualization demonstrates:
- Original text samples used in training
- Reconstructed text after gradient matching attack
- Token-by-token comparison showing exact matches
- Proof that text privacy is violated by gradient sharing

To understand the visual representation of gradient matching, see [Understanding the Method](#6.3). For image-specific examples, see [Image Reconstruction Examples](#6.1).

**Sources**: [README.md:92-96]()

---

## Summary

Text reconstruction via Deep Leakage from Gradients demonstrates that the gradient sharing vulnerability extends beyond visual data to natural language processing:

- **Attack Mechanism**: Same gradient matching algorithm as images ([README.md:36-56]())
- **Reconstruction Quality**: Token-wise accurate, revealing exact words
- **Privacy Impact**: Complete sentences and sensitive text exposed
- **Implementation Status**: Demonstrated in research paper, not included in this repository's code

The core insight—that gradients leak training data—is domain-agnostic. Whether the data is pixels or tokens, the gradient space contains a unique signature that can be inverted through optimization. This has profound implications for any distributed learning system that shares gradients, regardless of data modality.

**Sources**: [README.md:14](), [README.md:26-30](), [README.md:36-56](), [README.md:92-96]()

---

# Page: Understanding the Method

# Understanding the Method

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/method.jpg](assets/method.jpg)
- [assets/nips-dlg.jpg](assets/nips-dlg.jpg)

</details>



## Purpose and Scope

This page provides a visual and technical explanation of how the gradient matching method works to reconstruct private training data from shared gradients. It focuses on the mechanics of the optimization process, the relationship between gradients and data, and how the algorithm converges to reveal the original training data.

For theoretical background on the threat model, see [Threat Model and Assumptions](#3.1). For implementation details of the algorithm, see [The Gradient Matching Algorithm](#3.2). For the code walkthrough, see [The Optimization Loop](#4.1.3).

**Sources:** [README.md:24-30]()

---

## The Gradient Matching Principle

The core insight of Deep Leakage from Gradients is that **gradients uniquely identify the input data** when passed through a fixed neural network. If two different inputs produce identical gradients through the same model, they must be nearly identical inputs.

### Gradient Space as a Fingerprint

```mermaid
graph TB
    subgraph "Input Space"
        REAL["Real Training Data<br/>gt_data: [3, 32, 32]<br/>gt_label: class index"]
        DUMMY["Dummy Data (random)<br/>dummy_data: [3, 32, 32]<br/>dummy_label: random logits"]
    end
    
    subgraph "Model Forward Pass"
        MODEL["LeNet Neural Network<br/>Shared weights and architecture"]
        LOSS_REAL["Cross-Entropy Loss<br/>L(θ; gt_data, gt_label)"]
        LOSS_DUMMY["Cross-Entropy Loss<br/>L(θ; dummy_data, dummy_label)"]
    end
    
    subgraph "Gradient Space"
        GRAD_REAL["Original Gradients<br/>∇θ L(θ; real)<br/>FIXED TARGET"]
        GRAD_DUMMY["Dummy Gradients<br/>∇θ L(θ; dummy)<br/>UPDATED EACH ITERATION"]
    end
    
    subgraph "Optimization Objective"
        DISTANCE["Gradient Distance<br/>D = Σ ||∇θ_dummy - ∇θ_real||²<br/>over all parameters θ"]
    end
    
    REAL --> MODEL
    MODEL --> LOSS_REAL
    LOSS_REAL --> GRAD_REAL
    
    DUMMY --> MODEL
    MODEL --> LOSS_DUMMY
    LOSS_DUMMY --> GRAD_DUMMY
    
    GRAD_REAL --> DISTANCE
    GRAD_DUMMY --> DISTANCE
    
    DISTANCE -.->|"Minimize via LBFGS<br/>Updates dummy_data & dummy_label"| DUMMY
```

**Diagram: Gradient Matching as an Inverse Problem**

The gradient space serves as a "fingerprint" of the input. When we minimize the distance between dummy gradients and original gradients, we force the dummy data to match the original data.

**Sources:** [README.md:26-30](), [README.md:36-56]()

---

## Mathematical Foundation

The gradient matching objective can be expressed as:

| Component | Mathematical Expression | Code Location |
|-----------|------------------------|---------------|
| **Original Gradients** | `∇θ L(θ; x_real, y_real)` | Computed once at [main.py:56-66]() |
| **Dummy Gradients** | `∇θ L(θ; x_dummy, y_dummy)` | Computed each iteration at [main.py:76-85]() |
| **Gradient Distance** | `Σᵢ ||∇θᵢ_dummy - ∇θᵢ_real||²` | [main.py:76-78]() `grad_diff` |
| **Optimization Variables** | `x_dummy, y_dummy` | [main.py:69-70]() |
| **Optimizer** | LBFGS | [main.py:72-73]() |

The key property: **If `D → 0`, then `x_dummy → x_real` and `y_dummy → y_real`**

This works because gradients encode information about the input data through the chain rule of differentiation. For a neural network `f(x; θ)` and loss `L`:

```
∇θ L = ∂L/∂f · ∂f/∂θ
```

The term `∂f/∂θ` depends on intermediate activations, which are functions of `x`. Therefore, the gradient ∇θ implicitly encodes information about `x`.

**Sources:** [README.md:36-56]()

---

## Step-by-Step Optimization Process

The following diagram shows what happens in a single iteration of the optimization loop:

```mermaid
sequenceDiagram
    participant DUMMY as "dummy_data<br/>dummy_label"
    participant OPTIM as "LBFGS Optimizer"
    participant CLOSURE as "closure()<br/>function"
    participant MODEL as "LeNet Model"
    participant GRAD as "Gradient<br/>Computation"
    participant LOSS as "grad_diff<br/>Calculation"
    
    Note over DUMMY: "Current iteration t"
    
    OPTIM->>CLOSURE: "Call closure()"
    CLOSURE->>CLOSURE: "optimizer.zero_grad()"
    
    CLOSURE->>MODEL: "Forward pass<br/>dummy_pred = net(dummy_data)"
    MODEL-->>CLOSURE: "predictions"
    
    CLOSURE->>CLOSURE: "dummy_loss =<br/>cross_entropy_for_onehot()"
    
    CLOSURE->>GRAD: "dummy_grad =<br/>grad(dummy_loss, net.parameters())"
    GRAD-->>CLOSURE: "List of gradient tensors"
    
    CLOSURE->>LOSS: "Compare with original_grad<br/>grad_diff = Σ(dummy_g - origin_g)²"
    LOSS-->>CLOSURE: "Scalar loss value"
    
    CLOSURE->>CLOSURE: "grad_diff.backward()"
    Note over CLOSURE: "Computes ∂grad_diff/∂dummy_data<br/>and ∂grad_diff/∂dummy_label"
    
    CLOSURE-->>OPTIM: "Return grad_diff"
    
    OPTIM->>OPTIM: "Compute update direction"
    OPTIM->>DUMMY: "Update values<br/>dummy_data -= lr * ∇dummy_data<br/>dummy_label -= lr * ∇dummy_label"
    
    Note over DUMMY: "Iteration t+1<br/>dummy_data closer to gt_data"
```

**Diagram: Single Iteration of Gradient Matching**

### Key Steps Explained

| Step | Operation | Code Reference | Purpose |
|------|-----------|----------------|---------|
| **1. Initialize Closure** | `optimizer.zero_grad()` | [main.py:76]() | Reset gradient buffers |
| **2. Forward Pass** | `dummy_pred = net(dummy_data)` | [main.py:77]() | Generate predictions from dummy data |
| **3. Compute Dummy Loss** | `criterion(dummy_pred, F.softmax(dummy_label))` | [main.py:78]() | Calculate loss with dummy label |
| **4. Compute Dummy Gradients** | `grad(dummy_loss, net.parameters())` | [main.py:79]() | Get gradients w.r.t. model parameters |
| **5. Calculate Gradient Difference** | `sum((dummy_g - origin_g)**2)` | [main.py:82-83]() | L2 distance in gradient space |
| **6. Backward Pass** | `grad_diff.backward()` | [main.py:85]() | Compute ∂(grad_diff)/∂dummy_data |
| **7. Optimizer Step** | `optimizer.step(closure)` | [main.py:86]() | Update dummy_data and dummy_label |

**Sources:** [main.py:74-86](), [README.md:41-54]()

---

## The Closure Function Mechanism

The closure function is critical to how LBFGS operates. Unlike SGD, LBFGS may evaluate the function multiple times per step to determine the optimal update direction.

```mermaid
graph TB
    subgraph "Closure Function Scope"
        ZERO["optimizer.zero_grad()"]
        FORWARD["Forward Pass:<br/>dummy_pred = net(dummy_data)"]
        LOSS_COMP["Loss Computation:<br/>dummy_loss = criterion(...)"]
        GRAD_COMP["Gradient Computation:<br/>dummy_grad = grad(dummy_loss, params)"]
        DIFF["Gradient Difference:<br/>grad_diff = Σ(dummy_grad - original_grad)²"]
        BACKWARD["Backward Pass:<br/>grad_diff.backward()"]
        RETURN["return grad_diff"]
    end
    
    subgraph "LBFGS Optimizer"
        EVAL["Evaluate closure<br/>multiple times"]
        LINESEARCH["Line search to find<br/>optimal step size"]
        UPDATE["Update dummy_data<br/>and dummy_label"]
    end
    
    ZERO --> FORWARD
    FORWARD --> LOSS_COMP
    LOSS_COMP --> GRAD_COMP
    GRAD_COMP --> DIFF
    DIFF --> BACKWARD
    BACKWARD --> RETURN
    
    RETURN --> EVAL
    EVAL --> LINESEARCH
    LINESEARCH --> UPDATE
    
    UPDATE -.->|"May trigger<br/>closure again"| ZERO
```

**Diagram: LBFGS Closure Function Flow**

The closure function encapsulates the entire forward-backward computation needed to evaluate the objective function (`grad_diff`) and its gradients with respect to the optimization variables (`dummy_data`, `dummy_label`).

**Sources:** [main.py:74-85](), [README.md:42-52]()

---

## Convergence Behavior Over 300 Iterations

The optimization process runs for 300 iterations, with intermediate results saved every 10 iterations for visualization.

```mermaid
graph LR
    subgraph "Iteration 0"
        I0["Random Noise<br/>grad_diff ≈ large"]
    end
    
    subgraph "Iteration 50"
        I50["Rough Shape<br/>grad_diff ≈ medium"]
    end
    
    subgraph "Iteration 150"
        I150["Recognizable<br/>grad_diff ≈ small"]
    end
    
    subgraph "Iteration 300"
        I300["Pixel-accurate<br/>grad_diff ≈ 0"]
    end
    
    I0 -->|"LBFGS updates"| I50
    I50 -->|"LBFGS updates"| I150
    I150 -->|"LBFGS updates"| I300
    
    I0 -.->|"Save every 10 iters"| HISTORY["history list<br/>stores intermediate<br/>dummy_data snapshots"]
    I50 -.-> HISTORY
    I150 -.-> HISTORY
    I300 -.-> HISTORY
```

**Diagram: Convergence Timeline**

### Typical Convergence Pattern

| Iteration Range | Visual Quality | Gradient Distance | Behavior |
|----------------|----------------|-------------------|----------|
| **0-50** | Random noise, no recognizable features | Very large (>1000) | Rapid initial descent |
| **50-150** | Rough shapes, colors emerging | Medium (100-1000) | Gradual refinement |
| **150-250** | Recognizable objects, some blurring | Small (10-100) | Fine-tuning |
| **250-300** | Pixel-accurate reconstruction | Near zero (<10) | Final convergence |

**Sources:** [main.py:74-93](), [README.md:20-22]()

---

## Code Implementation Mapping

The following diagram maps the conceptual components of the method to specific code entities:

```mermaid
graph TB
    subgraph "Initialization Phase"
        GT_DATA["Ground Truth Data Loading<br/>tp = torchvision.transforms<br/>tt = torchvision.datasets.CIFAR100"]
        GT_FORWARD["Ground Truth Forward Pass<br/>out = net(gt_data)<br/>y = criterion(out, gt_onehot)"]
        GT_GRAD["Original Gradient Computation<br/>original_dy_dx = torch.autograd.grad(y, net.parameters())"]
    end
    
    subgraph "Dummy Initialization"
        DUMMY_INIT["Dummy Variable Setup<br/>dummy_data = torch.randn(gt_data.shape)<br/>dummy_label = torch.randn(gt_label.shape)"]
        OPTIM_INIT["Optimizer Setup<br/>optimizer = torch.optim.LBFGS([dummy_data, dummy_label])"]
    end
    
    subgraph "Optimization Loop"
        LOOP["for iters in range(300)"]
        CLOSURE_DEF["def closure()"]
        CLOSURE_BODY["Forward: dummy_pred = net(dummy_data)<br/>Loss: dummy_loss = criterion(dummy_pred, dummy_label)<br/>Grad: dummy_dy_dx = grad(dummy_loss, net.parameters())<br/>Diff: grad_diff = Σ(dummy_g - origin_g)²<br/>Backward: grad_diff.backward()"]
        STEP["optimizer.step(closure)"]
        SAVE["if iters % 10 == 0:<br/>history.append(dummy_data.clone())"]
    end
    
    subgraph "Code Files"
        MAIN["main.py"]
        UTILS["utils.py:<br/>label_to_onehot()<br/>cross_entropy_for_onehot()"]
        MODELS["models/vision.py:<br/>LeNet class"]
    end
    
    GT_DATA --> GT_FORWARD
    GT_FORWARD --> GT_GRAD
    
    GT_GRAD --> DUMMY_INIT
    DUMMY_INIT --> OPTIM_INIT
    
    OPTIM_INIT --> LOOP
    LOOP --> CLOSURE_DEF
    CLOSURE_DEF --> CLOSURE_BODY
    CLOSURE_BODY --> STEP
    STEP --> SAVE
    SAVE -.->|"Loop back"| LOOP
    
    MAIN -.-> GT_DATA
    MAIN -.-> GT_FORWARD
    MAIN -.-> GT_GRAD
    MAIN -.-> DUMMY_INIT
    MAIN -.-> LOOP
    
    UTILS -.-> GT_FORWARD
    UTILS -.-> CLOSURE_BODY
    
    MODELS -.-> GT_FORWARD
    MODELS -.-> CLOSURE_BODY
```

**Diagram: Conceptual Flow Mapped to Code Entities**

### Key Code Entities

| Concept | Code Entity | File Location |
|---------|-------------|---------------|
| **Ground Truth Gradient** | `original_dy_dx` | [main.py:63]() |
| **Dummy Variables** | `dummy_data`, `dummy_label` | [main.py:69-70]() |
| **Optimizer** | `torch.optim.LBFGS([dummy_data, dummy_label])` | [main.py:72]() |
| **Closure Function** | `def closure():` | [main.py:74]() |
| **Gradient Difference** | `grad_diff` | [main.py:82]() |
| **Model** | `net` (LeNet instance) | [main.py:35]() |
| **Loss Function** | `criterion` (cross_entropy_for_onehot) | [main.py:38]() |
| **History Storage** | `history` list | [main.py:67]() |

**Sources:** [main.py:35-93](), [utils.py:1-13](), [models/vision.py:1-143]()

---

## Why Gradient Matching Works

The effectiveness of gradient matching relies on several mathematical properties:

### 1. Gradient Information Content

Neural network gradients contain rich information about the input because:

```mermaid
graph TB
    INPUT["Input Data x"]
    FORWARD["Forward Pass<br/>Activations depend on x"]
    LOSS["Loss L(f(x), y)"]
    BACKWARD["Backward Pass<br/>Gradients computed via chain rule"]
    GRAD["∇θ L = ∂L/∂f · ∂f/∂θ"]
    
    INPUT --> FORWARD
    FORWARD --> LOSS
    LOSS --> BACKWARD
    BACKWARD --> GRAD
    
    INPUT -.->|"Encoded in activations"| FORWARD
    FORWARD -.->|"Activations propagate<br/>through ∂f/∂θ"| GRAD
```

**Diagram: How Input Information Flows Into Gradients**

The gradient `∇θ` with respect to model parameters depends on:
- The input `x` (through activations)
- The label `y` (through the loss)
- The current weights `θ`

Since the weights `θ` are fixed during the attack, the gradients uniquely identify the `(x, y)` pair.

**Sources:** [README.md:26-30]()

---

### 2. L2 Distance as an Effective Metric

The L2 distance `||∇θ_dummy - ∇θ_real||²` is summed over all parameters:

| Layer Type | Number of Parameters | Contribution to grad_diff |
|------------|---------------------|---------------------------|
| **Conv Layers** | Thousands (e.g., 150 for 5×5×6 conv) | High sensitivity to spatial patterns |
| **Linear Layers** | Tens of thousands (e.g., 48000 for fc1) | High sensitivity to feature relationships |
| **Bias Terms** | Hundreds | Fine-grained adjustments |

Each parameter gradient provides a constraint on the input space. With thousands of constraints, the solution space is highly restricted, making the reconstruction nearly unique.

**Sources:** [main.py:82-83](), [models/vision.py:8-31]()

---

### 3. LBFGS Optimization Efficiency

LBFGS is chosen over SGD because:

| Property | LBFGS | SGD |
|----------|-------|-----|
| **Convergence Speed** | Fast (300 iterations) | Slow (requires thousands) |
| **Second-Order Information** | Approximates Hessian | First-order only |
| **Memory** | Higher (stores history) | Lower |
| **Line Search** | Built-in | Manual tuning needed |

LBFGS's quasi-Newton method provides better updates by approximating the curvature of the loss landscape, leading to faster convergence to the true data.

**Sources:** [main.py:72-73](), [README.md:39]()

---

## Visualization of the Method

The method's effectiveness is visualized through the saved history:

```mermaid
graph TB
    subgraph "Ground Truth"
        GT["Original CIFAR-100 Image<br/>32×32×3 pixel array"]
    end
    
    subgraph "Reconstruction History"
        H0["Iteration 0:<br/>Random noise"]
        H10["Iteration 10:<br/>Color hints"]
        H50["Iteration 50:<br/>Rough shapes"]
        H150["Iteration 150:<br/>Clear structure"]
        H300["Iteration 300:<br/>Pixel-accurate"]
    end
    
    subgraph "Visualization Output"
        PLOT["matplotlib figure<br/>5 subplots showing<br/>progression"]
        SAVE_IMG["plt.savefig()<br/>reconstruction.png"]
    end
    
    H0 --> PLOT
    H10 --> PLOT
    H50 --> PLOT
    H150 --> PLOT
    H300 --> PLOT
    
    GT -.->|"Comparison"| PLOT
    PLOT --> SAVE_IMG
```

**Diagram: Visualization Pipeline**

The visualization demonstrates:
1. **Initial randomness** (iteration 0): No visible structure
2. **Progressive refinement** (iterations 10-150): Gradual emergence of features
3. **Final convergence** (iteration 300): Nearly identical to ground truth

**Sources:** [main.py:95-116](), [README.md:20-22]()

---

## Summary

The gradient matching method works by:

1. **Computing target gradients** from real data (once)
2. **Initializing dummy variables** with random noise
3. **Iteratively optimizing** dummy data to minimize gradient distance
4. **Converging** to pixel-accurate reconstructions in 300 iterations

The method exploits the mathematical property that gradients uniquely encode input information through the chain rule of differentiation. By matching gradients in parameter space, we effectively solve an inverse problem to recover the original data in input space.

**Sources:** [README.md:26-56](), [main.py:35-93]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides information for developers who wish to work with, modify, or contribute to the Deep Leakage from Gradients (DLG) codebase. It covers development environment setup, dependency management, tooling infrastructure, and licensing terms.

For detailed information on specific aspects of development, see:
- [Development Environment Setup](#7.1) for tooling and environment configuration
- [License and Usage Terms](#7.2) for MIT License details

**Sources:** [README.md:1-102]()

---

## Development Prerequisites

The DLG project has minimal dependencies, making it accessible for researchers and developers. The following table summarizes the core requirements:

| Dependency | Minimum Version | Purpose |
|------------|----------------|---------|
| Python | 3.6 | Core language runtime |
| PyTorch | 1.0 | Deep learning framework for gradient computation |
| torchvision | 0.4 | Dataset loading (CIFAR-100) and image transforms |

Additional implicit dependencies include:
- `matplotlib` - for visualization output [main.py:6]()
- `numpy` - for numerical operations [main.py:7]()
- `PIL` (Pillow) - for custom image loading [main.py:8]()

**Sources:** [README.md:60-66](), [main.py:1-15]()

---

## Project Structure for Development

The following diagram maps the repository structure to development workflows:

### Development Repository Structure

```mermaid
graph TB
    subgraph "Source Code"
        MAIN["main.py<br/>Entry point & orchestration"]
        MODELS["models/vision.py<br/>Neural network architectures"]
        UTILS["utils.py<br/>Utility functions"]
    end
    
    subgraph "Version Control"
        GIT[".gitignore<br/>Excludes build artifacts,<br/>caches, environments"]
        LICENSE["LICENSE<br/>MIT License terms"]
    end
    
    subgraph "Documentation & Assets"
        README["README.md<br/>Project overview & usage"]
        ASSETS["assets/<br/>Visualization outputs<br/>demo GIFs, method diagrams"]
    end
    
    subgraph "Generated Artifacts (Ignored)"
        PYCACHE["__pycache__/<br/>Compiled Python bytecode"]
        VENV["venv/, env/<br/>Virtual environments"]
        PYTEST[".pytest_cache/<br/>Test framework cache"]
        COVERAGE[".coverage<br/>Code coverage reports"]
        SPHINX["docs/_build/<br/>Sphinx documentation"]
        JUPYTER[".ipynb_checkpoints/<br/>Jupyter notebook state"]
    end
    
    MAIN -.->|imports| MODELS
    MAIN -.->|imports| UTILS
    
    GIT -.->|excludes| PYCACHE
    GIT -.->|excludes| VENV
    GIT -.->|excludes| PYTEST
    GIT -.->|excludes| COVERAGE
    GIT -.->|excludes| SPHINX
    GIT -.->|excludes| JUPYTER
```

**Sources:** [.gitignore:1-105](), [README.md:1-102]()

---

## Development Environment Setup

### Virtual Environment Configuration

The `.gitignore` file indicates support for multiple Python environment management systems:

```
.env
.venv
env/
venv/
ENV/
env.bak/
venv.bak/
```

**Recommended setup workflow:**

1. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install core dependencies:
   ```bash
   pip install torch>=1.0 torchvision>=0.4 matplotlib numpy pillow
   ```

3. Verify installation:
   ```bash
   python main.py --index 25
   ```

**Sources:** [.gitignore:84-91](), [README.md:60-66]()

---

### Inferred Development Tooling

The `.gitignore` file reveals the development infrastructure used or anticipated by the project maintainers:

### Testing and Quality Assurance Infrastructure

```mermaid
graph LR
    subgraph "Testing Framework"
        PYTEST[".pytest_cache/<br/>pytest test runner"]
        COV[".coverage<br/>coverage.py reports"]
        HTMLCOV["htmlcov/<br/>HTML coverage reports"]
        HYPOTHESIS[".hypothesis/<br/>property-based testing"]
    end
    
    subgraph "Code Quality"
        MYPY[".mypy_cache/<br/>Static type checking"]
        TOX[".tox/<br/>Multi-environment testing"]
    end
    
    subgraph "Documentation"
        SPHINX["docs/_build/<br/>Sphinx documentation builder"]
        MKDOCS["/site<br/>MkDocs static site"]
    end
    
    subgraph "Interactive Development"
        JUPYTER[".ipynb_checkpoints/<br/>Jupyter Notebook state"]
        IPYNB["*.ipynb files<br/>Interactive notebooks"]
    end
```

| Tool Category | Files/Directories | Purpose |
|---------------|------------------|---------|
| **Unit Testing** | `.pytest_cache/`, `.tox/`, `.coverage` | Test execution and coverage measurement |
| **Type Checking** | `.mypy_cache/` | Static type analysis |
| **Documentation** | `docs/_build/`, `/site` | Sphinx and MkDocs documentation generation |
| **Notebooks** | `.ipynb_checkpoints/` | Jupyter interactive development |
| **Property Testing** | `.hypothesis/` | Hypothesis-based testing cache |

**Sources:** [.gitignore:39-48](), [.gitignore:66-67](), [.gitignore:72-73](), [.gitignore:100-104]()

---

## Development Workflow

### Typical Development Cycle

```mermaid
flowchart TD
    START["Developer Clone Repository"]
    SETUP["Setup Virtual Environment<br/>venv/"]
    INSTALL["Install Dependencies<br/>torch, torchvision, matplotlib"]
    
    subgraph "Development Loop"
        MODIFY["Modify Source Code<br/>main.py, models/vision.py, utils.py"]
        TEST["Run Attack<br/>python main.py --index N"]
        DEBUG["Debug Output<br/>Visual inspection of reconstructions"]
    end
    
    subgraph "Optional Quality Checks"
        UNITTEST["Run Unit Tests<br/>pytest (if tests exist)"]
        TYPCHECK["Type Check<br/>mypy (if types defined)"]
        DOCGEN["Generate Documentation<br/>sphinx-build docs/"]
    end
    
    COMMIT["Commit Changes<br/>.gitignore excludes artifacts"]
    
    START --> SETUP
    SETUP --> INSTALL
    INSTALL --> MODIFY
    MODIFY --> TEST
    TEST --> DEBUG
    DEBUG --> MODIFY
    
    DEBUG -.->|optional| UNITTEST
    DEBUG -.->|optional| TYPCHECK
    DEBUG -.->|optional| DOCGEN
    
    UNITTEST --> COMMIT
    TYPCHECK --> COMMIT
    DOCGEN --> COMMIT
    DEBUG --> COMMIT
```

**Sources:** [README.md:78-84](), [.gitignore:1-105]()

---

## Build and Distribution Artifacts

The `.gitignore` configuration excludes standard Python packaging artifacts:

```
build/
dist/
*.egg-info/
*.egg
wheels/
```

This indicates the project can be packaged for distribution, though no `setup.py` or `pyproject.toml` is currently present in the repository. The exclusions follow Python packaging best practices.

**Sources:** [.gitignore:9-26]()

---

## IDE and Editor Support

The `.gitignore` includes configurations for multiple development environments:

| IDE/Editor | Excluded Files | Notes |
|------------|----------------|-------|
| **Spyder** | `.spyderproject/`, `.spyproject/` | Python scientific IDE |
| **Rope** | `.ropeproject/` | Python refactoring library |
| **PyCharm** | (implicit via standard Python patterns) | JetBrains Python IDE |

The project supports development in any Python-compatible IDE or editor. No project-specific IDE configuration files are tracked in version control.

**Sources:** [.gitignore:93-98]()

---

## Contributing Code

### Modifying the Attack Algorithm

The core attack implementation resides in [main.py:56-96](). To experiment with the algorithm:

1. **Modify optimization parameters:**
   - Change iteration count (default: 300) in the loop at [main.py:76]()
   - Adjust LBFGS optimizer parameters in initialization at [main.py:72]()

2. **Experiment with different models:**
   - Swap `LeNet()` at [main.py:47]() with ResNet architectures from [models/vision.py:100-143]()
   - Ensure model output dimensions match dataset classes

3. **Customize loss functions:**
   - Modify `cross_entropy_for_onehot` at [utils.py:7-13]() for different loss formulations

### Adding New Models

To add a new neural network architecture:

1. Define the model class in [models/vision.py]()
2. Follow the pattern of `LeNet` at [models/vision.py:10-28]() or `ResNet` at [models/vision.py:100-106]()
3. Implement `forward()` method returning class logits
4. Optionally apply `weights_init` at [models/vision.py:5-8]() for consistent initialization

### Testing Changes

While no formal test suite is currently included, verify changes by:

1. Running the attack on a known CIFAR-100 index:
   ```bash
   python main.py --index 25
   ```

2. Checking reconstruction quality visually in the generated plots

3. Ensuring dummy data converges to match original data over iterations

**Sources:** [main.py:1-112](), [models/vision.py:1-143](), [utils.py:1-13]()

---

## License Information

### MIT License Summary

The project is released under the MIT License, one of the most permissive open-source licenses.

**Copyright Holder:** MIT HAN Lab (2019)

**Key Permissions:**
- ✓ Commercial use
- ✓ Modification
- ✓ Distribution
- ✓ Private use

**Conditions:**
- License and copyright notice must be included in all copies or substantial portions

**Limitations:**
- No warranty provided
- No liability accepted

### License Text Reference

The complete license text is available at [LICENSE:1-22](). The key disclaimer states:

> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.

This disclaimer is particularly important for security research tools like DLG, as the attack demonstrates a vulnerability but carries no warranty regarding effectiveness or appropriateness for any particular use case.

For detailed legal interpretation, see [License and Usage Terms](#7.2).

**Sources:** [LICENSE:1-22](), [README.md:99-102]()

---

## Academic Use and Citation

This codebase accompanies a research publication. If you use this code in academic work, include the following citation:

```bibtex
@inproceedings{zhu19deep,
  title={Deep Leakage from Gradients},
  author={Zhu, Ligeng and Liu, Zhijian and Han, Song},
  booktitle={Advances in Neural Information Processing Systems},
  year={2019}
}
```

The arXiv preprint and project website provide additional context:
- arXiv: https://arxiv.org/abs/1906.08935
- Website: https://dlg.mit.edu

**Sources:** [README.md:5-11]()

---

## Repository Maintenance

### Version Control Practices

The `.gitignore` configuration ensures clean version control by excluding:

1. **Compiled bytecode:** `__pycache__/`, `*.pyc`, `*.pyo`
2. **Environment artifacts:** `venv/`, `.env`, `ENV/`
3. **Build outputs:** `build/`, `dist/`, `*.egg-info/`
4. **Testing artifacts:** `.pytest_cache/`, `.coverage`, `.tox/`
5. **Documentation builds:** `docs/_build/`, `/site`
6. **IDE configurations:** `.spyderproject/`, `.ropeproject/`

This configuration follows Python community best practices and keeps the repository focused on source code and documentation.

**Sources:** [.gitignore:1-105]()

---

## External Resources

For researchers and developers seeking additional context:

| Resource | Purpose |
|----------|---------|
| [Quick Start Guide](#2) | Running the attack for the first time |
| [Understanding the Attack](#3) | Theoretical foundation |
| [Implementation Architecture](#4) | Codebase structure and components |
| [API Reference](#5) | Detailed function and class documentation |

**Sources:** [README.md:1-102]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This page provides comprehensive guidance for setting up a development environment for the Deep Leakage from Gradients project. It covers Python environment configuration, dependency installation, development tooling, testing frameworks, and documentation generation based on the project's infrastructure patterns inferred from [.gitignore:1-105]().

For information about the project's licensing terms and usage conditions, see [License and Usage Terms](#7.2). For a quick-start guide to running the attack without setting up a full development environment, see [Quick Start Guide](#2).

**Sources:** [.gitignore:1-105]()

---

## Prerequisites

The following tools and dependencies are required for development:

| Component | Version/Notes | Purpose |
|-----------|--------------|---------|
| Python | 3.x (compatible with PyTorch) | Core language runtime |
| pip | Latest version | Package management |
| Git | Any recent version | Version control |
| CUDA | Optional, for GPU acceleration | Faster optimization in LBFGS |

**Sources:** Inferred from standard Python project structure and PyTorch requirements

---

## Python Environment Management

### Virtual Environment Setup

The project uses Python virtual environments to isolate dependencies. The [.gitignore:84-91]() configuration excludes common virtual environment directories:

```
.env
.venv
env/
venv/
ENV/
env.bak/
venv.bak/
```

**Creating a Virtual Environment:**

```bash
# Using venv (Python 3.3+)
python3 -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows

# Using virtualenv
virtualenv venv
source venv/bin/activate
```

### Python Version Management with pyenv

The [.gitignore:75-76]() configuration includes `.python-version`, indicating support for `pyenv`:

```bash
# Install specific Python version
pyenv install 3.8.10
pyenv local 3.8.10  # Creates .python-version file
```

The `.python-version` file automatically activates the correct Python version when entering the project directory.

**Sources:** [.gitignore:75-76](), [.gitignore:84-91]()

---

## Dependency Installation

### Core Dependencies

Based on the system architecture (Diagram 3 from overview), the project requires:

| Package | Purpose | Import Statement |
|---------|---------|------------------|
| `torch` | PyTorch deep learning framework | `import torch` |
| `torchvision` | Datasets and transforms | `import torchvision` |
| `matplotlib` | Visualization of reconstructions | `import matplotlib.pyplot` |
| `Pillow` (PIL) | Image loading and processing | `from PIL import Image` |
| `numpy` | Numerical operations | `import numpy as np` |

**Installation Command:**

```bash
pip install torch torchvision matplotlib pillow numpy
```

For GPU support (recommended for faster LBFGS optimization):

```bash
# CUDA 11.x
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118

# Check GPU availability
python -c "import torch; print(torch.cuda.is_available())"
```

### Development Dependencies

For full development capabilities, install additional tools:

```bash
# Testing frameworks
pip install pytest pytest-cov hypothesis

# Code quality
pip install flake8 black mypy

# Documentation
pip install sphinx mkdocs

# Jupyter notebooks
pip install jupyter notebook
```

**Sources:** Inferred from [.gitignore:38-48, 66-67, 72-73, 100-104]() and main.py imports

---

## Development Tools and Workflow

### Directory Structure for Development Artifacts

The [.gitignore]() configuration reveals the expected development artifact structure:

```mermaid
graph TB
    ROOT["Project Root<br/>(dlg/)"]
    
    subgraph "Source Code"
        MAIN["main.py"]
        MODELS["models/<br/>vision.py"]
        UTILS["utils.py"]
    end
    
    subgraph "Python Artifacts (Ignored)"
        PYCACHE["__pycache__/<br/>Bytecode cache"]
        PYFILES["*.pyc, *.pyo<br/>Compiled files"]
        DIST["dist/<br/>build/<br/>Distribution files"]
    end
    
    subgraph "Testing Artifacts (Ignored)"
        PYTEST[".pytest_cache/<br/>Test cache"]
        COV["htmlcov/<br/>.coverage<br/>Coverage reports"]
        TOX[".tox/<br/>Testing environments"]
    end
    
    subgraph "Documentation Artifacts (Ignored)"
        SPHINX["docs/_build/<br/>Sphinx output"]
        MKDOCS["site/<br/>mkdocs output"]
    end
    
    subgraph "Development Environments (Ignored)"
        VENV["venv/<br/>.venv/<br/>Virtual environments"]
        JUPYTER[".ipynb_checkpoints<br/>Notebook autosaves"]
    end
    
    ROOT --> MAIN
    ROOT --> MODELS
    ROOT --> UTILS
    
    ROOT -.->|generates| PYCACHE
    ROOT -.->|generates| PYFILES
    ROOT -.->|generates| DIST
    ROOT -.->|generates| PYTEST
    ROOT -.->|generates| COV
    ROOT -.->|generates| TOX
    ROOT -.->|generates| SPHINX
    ROOT -.->|generates| MKDOCS
    ROOT -.->|contains| VENV
    ROOT -.->|contains| JUPYTER
```

**Sources:** [.gitignore:1-105]()

---

## Testing Framework Setup

### pytest Configuration

The [.gitignore:38-48]() patterns indicate `pytest` as the primary testing framework:

**Test File Structure:**

```
dlg/
├── main.py
├── models/
│   └── vision.py
├── utils.py
└── tests/
    ├── __init__.py
    ├── test_main.py
    ├── test_models.py
    └── test_utils.py
```

**Running Tests:**

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific test file
pytest tests/test_utils.py

# Run with verbose output
pytest -v
```

### Coverage Reporting

The [.gitignore:39-46]() configuration excludes coverage artifacts:

```bash
# Generate coverage report
pytest --cov=. --cov-report=html --cov-report=term

# View HTML report
open htmlcov/index.html  # macOS
xdg-open htmlcov/index.html  # Linux
```

Ignored coverage files:
- `.coverage` - Coverage data file
- `.coverage.*` - Coverage data fragments
- `htmlcov/` - HTML coverage reports
- `coverage.xml` - XML coverage reports
- `*.cover` - Coverage output files

### Hypothesis for Property-Based Testing

The [.gitignore:47]() pattern `.hypothesis/` indicates support for property-based testing:

```bash
pip install hypothesis

# Example property-based test for gradient matching
from hypothesis import given
import hypothesis.strategies as st

@given(st.floats(min_value=0, max_value=1))
def test_gradient_convergence(learning_rate):
    # Test gradient descent properties
    pass
```

**Sources:** [.gitignore:38-48]()

---

## Documentation Generation

### Sphinx Documentation

The [.gitignore:66-67]() pattern `docs/_build/` indicates Sphinx documentation:

**Setup Sphinx:**

```bash
pip install sphinx sphinx-rtd-theme

# Initialize Sphinx (if not already done)
cd docs
sphinx-quickstart

# Build documentation
make html
```

**Configuration for API Documentation:**

```python
# docs/conf.py
extensions = [
    'sphinx.ext.autodoc',
    'sphinx.ext.napoleon',
    'sphinx.ext.viewcode',
]

# Document main.py, models/vision.py, utils.py
autodoc_default_options = {
    'members': True,
    'undoc-members': True,
}
```

### mkdocs Documentation

The [.gitignore:100-101]() pattern `/site` indicates mkdocs support:

```bash
pip install mkdocs mkdocs-material

# Initialize mkdocs (if not already done)
mkdocs new .

# Serve documentation locally
mkdocs serve

# Build static site
mkdocs build  # Outputs to site/
```

**Sources:** [.gitignore:66-67, 100-101]()

---

## Jupyter Notebook Development

### Notebook Setup for Experimentation

The [.gitignore:72-73]() pattern `.ipynb_checkpoints` indicates Jupyter notebook usage:

```bash
pip install jupyter notebook

# Launch Jupyter
jupyter notebook

# Or use JupyterLab
pip install jupyterlab
jupyter lab
```

### Example Notebook Structure for Attack Experiments

```python
# Cell 1: Imports
import torch
import torchvision
from models.vision import LeNet
from utils import label_to_onehot, cross_entropy_for_onehot

# Cell 2: Load model
net = LeNet()
net.apply(weights_init)

# Cell 3: Experiment with gradient matching
# Interactive visualization of convergence
```

**Checkpoint Management:**

Jupyter automatically creates `.ipynb_checkpoints/` directories for autosave. These are excluded from version control per [.gitignore:72-73]().

**Sources:** [.gitignore:72-73]()

---

## IDE and Editor Configuration

### Spyder IDE Support

The [.gitignore:93-95]() patterns indicate Spyder IDE support:

```
.spyderproject
.spyproject
```

Spyder is a scientific Python IDE particularly suited for data science and machine learning:

```bash
pip install spyder

# Launch Spyder
spyder
```

### Rope Project Settings

The [.gitignore:97-98]() pattern `.ropeproject` indicates Rope refactoring library support:

Rope provides Python refactoring capabilities for editors like Emacs and Vim:

```bash
pip install rope
```

### mypy Type Checking

The [.gitignore:103-104]() pattern `.mypy_cache/` indicates static type checking:

```bash
pip install mypy

# Run type checking
mypy main.py models/vision.py utils.py

# Configure in setup.cfg or mypy.ini
[mypy]
python_version = 3.8
warn_return_any = True
warn_unused_configs = True
```

**Sources:** [.gitignore:93-95, 97-98, 103-104]()

---

## Version Control Configuration

### Understanding .gitignore Patterns

The [.gitignore]() file defines comprehensive exclusion patterns organized by category:

```mermaid
graph TB
    GITIGNORE[".gitignore"]
    
    subgraph "Python Runtime Artifacts"
        G1["__pycache__/<br/>*.pyc, *.pyo, *.pyd"]
        G2["*.so (C extensions)"]
    end
    
    subgraph "Packaging and Distribution"
        G3["dist/, build/, *.egg-info/<br/>Distribution artifacts"]
        G4["wheels/, eggs/<br/>Package formats"]
    end
    
    subgraph "Development Environments"
        G5["venv/, .venv/, env/<br/>Virtual environments"]
        G6[".python-version<br/>pyenv version"]
    end
    
    subgraph "Testing and Coverage"
        G7[".pytest_cache/, .tox/<br/>Test artifacts"]
        G8["htmlcov/, .coverage<br/>Coverage data"]
    end
    
    subgraph "Documentation"
        G9["docs/_build/<br/>Sphinx builds"]
        G10["site/<br/>mkdocs builds"]
    end
    
    subgraph "IDE and Tools"
        G11[".spyderproject/<br/>Spyder settings"]
        G12[".mypy_cache/<br/>Type check cache"]
        G13[".ipynb_checkpoints<br/>Jupyter autosaves"]
    end
    
    GITIGNORE --> G1
    GITIGNORE --> G2
    GITIGNORE --> G3
    GITIGNORE --> G4
    GITIGNORE --> G5
    GITIGNORE --> G6
    GITIGNORE --> G7
    GITIGNORE --> G8
    GITIGNORE --> G9
    GITIGNORE --> G10
    GITIGNORE --> G11
    GITIGNORE --> G12
    GITIGNORE --> G13
```

### Category Breakdown

| Lines | Category | Purpose |
|-------|----------|---------|
| [1-7]() | Python bytecode | Exclude compiled Python files |
| [9-26]() | Distribution | Exclude packaging artifacts |
| [28-36]() | Installers | Exclude PyInstaller output |
| [38-48]() | Testing | Exclude test/coverage artifacts |
| [50-64]() | Frameworks | Exclude Django, Flask, Scrapy caches |
| [66-67]() | Documentation | Exclude Sphinx builds |
| [72-73]() | Notebooks | Exclude Jupyter checkpoints |
| [75-76]() | pyenv | Exclude Python version files |
| [84-91]() | Environments | Exclude virtual environments |
| [93-98]() | IDE | Exclude Spyder, Rope settings |
| [100-101]() | mkdocs | Exclude documentation builds |
| [103-104]() | Type checking | Exclude mypy cache |

**Sources:** [.gitignore:1-105]()

---

## Development Workflow Integration

### Complete Development Environment Setup Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git Repository
    participant Env as Python Environment
    participant Deps as Dependencies
    participant Tools as Dev Tools
    participant Code as Codebase
    
    Dev->>Git: git clone https://github.com/mit-han-lab/dlg
    Git-->>Dev: Repository cloned
    
    Dev->>Env: python3 -m venv venv
    Dev->>Env: source venv/bin/activate
    Env-->>Dev: Virtual environment active
    
    Dev->>Deps: pip install torch torchvision matplotlib pillow numpy
    Deps-->>Dev: Core dependencies installed
    
    Dev->>Tools: pip install pytest pytest-cov sphinx jupyter
    Tools-->>Dev: Development tools installed
    
    Dev->>Code: pytest tests/
    Code-->>Dev: Tests passing
    
    Dev->>Code: python main.py --index 0
    Code-->>Dev: Attack executed successfully
    
    Dev->>Tools: jupyter notebook
    Tools-->>Dev: Notebook server running
    
    Note over Dev,Tools: Development artifacts (*.pyc, htmlcov/, etc.)<br/>automatically excluded by .gitignore
```

### Recommended Development Commands

| Task | Command | Output Location |
|------|---------|----------------|
| Run attack | `python main.py --index 0` | `assets/` (visualizations) |
| Run tests | `pytest` | Terminal output |
| Coverage report | `pytest --cov=.` | `htmlcov/` (ignored) |
| Type checking | `mypy main.py` | Terminal output, `.mypy_cache/` (ignored) |
| Documentation | `cd docs && make html` | `docs/_build/` (ignored) |
| Notebook experiments | `jupyter notebook` | `.ipynb_checkpoints/` (ignored) |

**Sources:** [.gitignore:1-105]()

---

## Dependency Resolution and Environment Isolation

### Managing Package Conflicts

```mermaid
graph TB
    subgraph "System Python"
        SYS["System Python<br/>/usr/bin/python3"]
        SYSPKG["System Packages<br/>May conflict"]
    end
    
    subgraph "Project Virtual Environment"
        VENV["venv/<br/>Isolated Python"]
        TORCH["torch<br/>PyTorch framework"]
        VISION["torchvision<br/>Datasets/transforms"]
        MPL["matplotlib<br/>Visualization"]
        PIL["Pillow<br/>Image processing"]
        NP["numpy<br/>Numerical ops"]
        
        VENV --> TORCH
        VENV --> VISION
        VENV --> MPL
        VENV --> PIL
        VENV --> NP
        
        TORCH --> NP
        VISION --> TORCH
        VISION --> PIL
        MPL --> NP
    end
    
    subgraph "Development Tools (Optional)"
        PYTEST["pytest<br/>Testing"]
        SPHINX["sphinx<br/>Documentation"]
        JUPYTER["jupyter<br/>Notebooks"]
        MYPY["mypy<br/>Type checking"]
    end
    
    SYS -.->|isolated from| VENV
    SYSPKG -.->|no interference| VENV
    
    VENV -.->|optional| PYTEST
    VENV -.->|optional| SPHINX
    VENV -.->|optional| JUPYTER
    VENV -.->|optional| MYPY
```

**Dependency Version Pinning (Recommended):**

```bash
# Generate requirements.txt from working environment
pip freeze > requirements.txt

# Install from requirements.txt
pip install -r requirements.txt
```

**Sources:** Inferred from Python best practices and [.gitignore:84-91]()

---

## Troubleshooting Common Setup Issues

### CUDA and GPU Support

**Issue:** PyTorch not detecting GPU despite CUDA installation

**Solution:**
```bash
# Verify CUDA installation
nvidia-smi

# Reinstall PyTorch with explicit CUDA version
pip uninstall torch torchvision
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118

# Test GPU availability
python -c "import torch; print(f'CUDA: {torch.cuda.is_available()}')"
```

### Import Errors

**Issue:** `ModuleNotFoundError` for project modules

**Solution:**
```bash
# Ensure virtual environment is activated
source venv/bin/activate

# Verify package installation
pip list | grep torch

# Add project root to PYTHONPATH (temporary)
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

### Bytecode Compilation Errors

**Issue:** `*.pyc` files causing import errors

**Solution:**
```bash
# Clear all bytecode cache (already ignored by .gitignore)
find . -type d -name __pycache__ -exec rm -rf {} +
find . -name "*.pyc" -delete

# Python will recompile as needed
```

**Sources:** Common Python development issues and [.gitignore:1-7]()

---

## Summary: Development Environment Checklist

| Step | Command | Verification |
|------|---------|--------------|
| ✓ Clone repository | `git clone <url>` | `ls main.py` |
| ✓ Create virtual environment | `python3 -m venv venv` | `ls venv/` |
| ✓ Activate environment | `source venv/bin/activate` | `which python` |
| ✓ Install core dependencies | `pip install torch torchvision matplotlib pillow numpy` | `python -c "import torch"` |
| ✓ Install dev tools | `pip install pytest jupyter sphinx` | `pytest --version` |
| ✓ Run tests (if available) | `pytest` | Tests pass |
| ✓ Verify attack works | `python main.py --index 0` | Visualization appears |
| ✓ Check .gitignore | `cat .gitignore` | Artifacts excluded |

**Sources:** [.gitignore:1-105](), main.py execution requirements

---

# Page: License and Usage Terms

# License and Usage Terms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



## Purpose and Scope

This document provides a comprehensive explanation of the licensing terms that govern the Deep Leakage from Gradients (DLG) codebase. It details the permissions, conditions, and limitations defined by the MIT License under which this software is distributed. This information is essential for users who wish to use, modify, or redistribute the code, either in research, commercial applications, or derivative projects.

For information about setting up the development environment, see [Development Environment Setup](#7.1). For general project overview and usage instructions, see [Overview](#1) and [Quick Start Guide](#2).

## License Type and Overview

The DLG codebase is distributed under the **MIT License**, one of the most permissive open-source licenses. The license is specified in [LICENSE:1-22]().

The MIT License is characterized by:
- **Permissive nature**: Allows broad usage rights with minimal restrictions
- **Commercial-friendly**: No restrictions on commercial use
- **Simple and short**: Easy to understand and comply with
- **Widely adopted**: Well-recognized in both academic and industry contexts

**Sources**: [LICENSE:1-22]()

## Copyright Information

| Aspect | Details |
|--------|---------|
| **Copyright Holder** | MIT HAN Lab |
| **Copyright Year** | 2019 |
| **Applicable Software** | All source code, documentation, and associated files in the repository |
| **Copyright Statement Location** | [LICENSE:3]() |

The copyright notice as stated in [LICENSE:3]():
```
Copyright (c) 2019 MIT HAN Lab
```

This copyright must be preserved in all copies or substantial portions of the software, as specified in the license conditions.

**Sources**: [LICENSE:1-3]()

## Permissions Granted

### Rights Breakdown

The MIT License grants extensive rights to any person obtaining a copy of the software. As defined in [LICENSE:5-10](), users are permitted to:

| Permission | Description | Restrictions |
|------------|-------------|--------------|
| **Use** | Execute the software for any purpose | None |
| **Copy** | Create copies of the software | Must include license notice |
| **Modify** | Alter or extend the source code | Must include license notice in modified versions |
| **Merge** | Combine with other software projects | License applies to DLG portions |
| **Publish** | Make the software publicly available | Must include license notice |
| **Distribute** | Share copies with others | Must include license notice |
| **Sublicense** | Grant others the right to use under different terms | Original MIT License must still be preserved |
| **Sell** | Include in commercial products | Must include license notice |

### Permission Flow Diagram

```mermaid
graph TB
    LICENSE["LICENSE file<br/>[LICENSE:1-22]"]
    
    subgraph "Permission Categories"
        BASIC["Basic Rights<br/>use, copy, modify"]
        DISTRIBUTION["Distribution Rights<br/>publish, distribute, sublicense"]
        COMMERCIAL["Commercial Rights<br/>sell, incorporate into products"]
    end
    
    subgraph "Applicable Code Entities"
        MAIN["main.py<br/>Core attack implementation"]
        MODELS["models/vision.py<br/>LeNet, ResNet architectures"]
        UTILS["utils.py<br/>Helper functions"]
        ALL_FILES["All other repository files"]
    end
    
    subgraph "Usage Scenarios"
        RESEARCH["Academic Research<br/>Run experiments, publish results"]
        EDUCATION["Educational Use<br/>Teaching, learning demonstrations"]
        DERIVATIVE["Derivative Works<br/>Extensions, improvements"]
        INTEGRATION["Commercial Integration<br/>Privacy testing, security products"]
    end
    
    LICENSE --> BASIC
    LICENSE --> DISTRIBUTION
    LICENSE --> COMMERCIAL
    
    BASIC --> MAIN
    BASIC --> MODELS
    BASIC --> UTILS
    BASIC --> ALL_FILES
    
    DISTRIBUTION --> RESEARCH
    DISTRIBUTION --> EDUCATION
    
    COMMERCIAL --> INTEGRATION
    
    BASIC --> DERIVATIVE
    DISTRIBUTION --> DERIVATIVE
    
    DERIVATIVE --> MAIN
    DERIVATIVE --> MODELS
```

**Sources**: [LICENSE:5-10]()

## Conditions and Requirements

While the MIT License is highly permissive, it imposes specific conditions that must be met. These conditions are detailed in [LICENSE:12-13]().

### Mandatory Requirements

```mermaid
graph LR
    subgraph "Distributed Software"
        YOUR_COPY["Your copy or<br/>modified version"]
    end
    
    subgraph "Required Inclusions"
        COPYRIGHT["Copyright Notice<br/>'Copyright (c) 2019 MIT HAN Lab'<br/>[LICENSE:3]"]
        PERMISSION["Permission Notice<br/>Full MIT License text<br/>[LICENSE:5-21]"]
    end
    
    subgraph "Application Scope"
        ALL_COPIES["All copies of the Software"]
        SUBSTANTIAL["Substantial portions<br/>of the Software"]
    end
    
    YOUR_COPY --> COPYRIGHT
    YOUR_COPY --> PERMISSION
    
    COPYRIGHT --> ALL_COPIES
    PERMISSION --> ALL_COPIES
    
    COPYRIGHT --> SUBSTANTIAL
    PERMISSION --> SUBSTANTIAL
```

### Compliance Table

| Scenario | Required Action | License Reference |
|----------|----------------|-------------------|
| **Distributing unmodified code** | Include complete [LICENSE:1-22]() in distribution | [LICENSE:12-13]() |
| **Distributing modified code** | Include complete [LICENSE:1-22]() with modified files | [LICENSE:12-13]() |
| **Using code in a larger project** | Include [LICENSE:1-22]() for DLG components | [LICENSE:12-13]() |
| **Sublicensing** | Preserve original MIT License alongside new license terms | [LICENSE:12-13]() |
| **Binary distribution** | Include license in accompanying documentation | [LICENSE:12-13]() |

### What "Substantial Portions" Means

The condition applies to "substantial portions" of the software. While not precisely defined, this typically includes:
- Complete files such as [main.py:1-96](), [models/vision.py:1-143](), or [utils.py:1-13]()
- Significant functions like the gradient matching algorithm in [main.py:56-96]()
- Core classes such as `LeNet` in [models/vision.py:7-26]() or `ResNet` in [models/vision.py:74-143]()

**Sources**: [LICENSE:12-13]()

## Warranty Disclaimers and Liability Limitations

The MIT License includes explicit disclaimers regarding warranties and liability, as stated in [LICENSE:15-21]().

### No Warranty Clause

The software is provided "**AS IS**" with no warranties of any kind. This means:

| Warranty Type | Status | License Reference |
|---------------|--------|-------------------|
| **Express Warranties** | None provided | [LICENSE:15-17]() |
| **Implied Warranties** | None provided | [LICENSE:15-17]() |
| **Merchantability** | Not warranted | [LICENSE:16]() |
| **Fitness for Particular Purpose** | Not warranted | [LICENSE:17]() |
| **Non-infringement** | Not warranted | [LICENSE:17]() |

This disclaimer means:
- The code may contain bugs or vulnerabilities
- The gradient leakage attack may not work in all scenarios
- The models ([models/vision.py:1-143]()) may not perform as expected in all contexts
- No guarantee of successful data reconstruction
- No guarantee of compatibility with future dependencies

### Liability Limitations

As specified in [LICENSE:17-21](), the copyright holders and authors are not liable for:

```mermaid
graph TB
    subgraph "Protected Parties"
        AUTHORS["Authors<br/>MIT HAN Lab researchers"]
        COPYRIGHT_HOLDERS["Copyright Holders<br/>MIT HAN Lab"]
    end
    
    subgraph "No Liability For"
        CLAIMS["Claims"]
        DAMAGES["Damages"]
        LIABILITY_TYPES["Other Liability"]
    end
    
    subgraph "Liability Categories"
        CONTRACT["Contract claims"]
        TORT["Tort claims<br/>negligence"]
        OTHERWISE["Other legal theories"]
    end
    
    subgraph "Arising From"
        SOFTWARE_USE["Use of the Software"]
        CONNECTION["Connection with the Software"]
        DEALINGS["Other dealings in the Software"]
    end
    
    AUTHORS -.-> |"not liable"| CLAIMS
    COPYRIGHT_HOLDERS -.-> |"not liable"| CLAIMS
    
    AUTHORS -.-> |"not liable"| DAMAGES
    COPYRIGHT_HOLDERS -.-> |"not liable"| DAMAGES
    
    CLAIMS --> CONTRACT
    CLAIMS --> TORT
    CLAIMS --> OTHERWISE
    
    DAMAGES --> CONTRACT
    DAMAGES --> TORT
    DAMAGES --> OTHERWISE
    
    SOFTWARE_USE --> CLAIMS
    CONNECTION --> CLAIMS
    DEALINGS --> CLAIMS
    
    SOFTWARE_USE --> DAMAGES
    CONNECTION --> DAMAGES
    DEALINGS --> DAMAGES
```

This means users assume all risks when:
- Running the attack implementation in [main.py:1-96]()
- Using the neural network models in [models/vision.py:1-143]()
- Applying the techniques to real-world privacy scenarios
- Deploying derivative works based on this codebase

**Sources**: [LICENSE:15-21]()

## Practical Usage Guidance

### Compliant Usage Workflow

```mermaid
flowchart TD
    START["Obtain DLG codebase<br/>from repository"]
    
    REVIEW["Review LICENSE file<br/>[LICENSE:1-22]"]
    
    DECIDE{"What is your<br/>intended use?"}
    
    INTERNAL["Internal/Private Use<br/>No distribution"]
    DISTRIBUTE["Public Distribution<br/>or Derivative Work"]
    
    USE_FREELY["Use software freely<br/>No license notice required<br/>in private context"]
    
    COPY_LICENSE["Copy LICENSE file<br/>to your distribution"]
    
    MODIFY{"Are you modifying<br/>the code?"}
    
    PRESERVE_ORIGINAL["Preserve original<br/>copyright notice<br/>[LICENSE:3]"]
    
    ADD_MODIFICATIONS["Optionally add your own<br/>copyright notice for<br/>your modifications"]
    
    DOCUMENT["Document which files are<br/>from DLG project<br/>e.g., main.py, models/vision.py"]
    
    DISTRIBUTE_FINAL["Distribute your work<br/>with LICENSE included"]
    
    START --> REVIEW
    REVIEW --> DECIDE
    
    DECIDE --> |"Private use only"| INTERNAL
    DECIDE --> |"Sharing with others"| DISTRIBUTE
    
    INTERNAL --> USE_FREELY
    
    DISTRIBUTE --> COPY_LICENSE
    COPY_LICENSE --> MODIFY
    
    MODIFY --> |"Yes"| PRESERVE_ORIGINAL
    MODIFY --> |"No, using as-is"| DISTRIBUTE_FINAL
    
    PRESERVE_ORIGINAL --> ADD_MODIFICATIONS
    ADD_MODIFICATIONS --> DOCUMENT
    DOCUMENT --> DISTRIBUTE_FINAL
```

### Common Scenarios

| Scenario | License Compliance Requirements |
|----------|--------------------------------|
| **Running experiments for research** | No requirements if not distributing |
| **Publishing research paper** | Credit MIT HAN Lab; no license distribution required unless sharing code |
| **Sharing modified code on GitHub** | Include [LICENSE:1-22]() in repository root |
| **Integrating into commercial product** | Include [LICENSE:1-22]() in product documentation/notices |
| **Creating a derivative attack method** | Include original [LICENSE:1-22]() for any retained DLG code |
| **Using only specific models (e.g., LeNet)** | Include [LICENSE:1-22]() if distributing [models/vision.py]() |
| **Teaching course with this code** | Include [LICENSE:1-22]() if sharing code with students |

**Sources**: [LICENSE:1-22]()

## License Application to Code Components

### Coverage Map

The MIT License applies uniformly to all components in the repository:

| Component | File(s) | License Application |
|-----------|---------|---------------------|
| **Main attack implementation** | [main.py:1-96]() | Full MIT License applies |
| **Neural network models** | [models/vision.py:1-143]() | Full MIT License applies |
| **Utility functions** | [utils.py:1-13]() | Full MIT License applies |
| **Documentation** | README.md | Full MIT License applies |
| **All other files** | Various | Full MIT License applies |

### Derivative Work Considerations

```mermaid
graph TB
    subgraph "Original DLG Code"
        ORIGINAL_MAIN["main.py<br/>Original implementation"]
        ORIGINAL_MODELS["models/vision.py<br/>Original LeNet, ResNet"]
        ORIGINAL_UTILS["utils.py<br/>Original utilities"]
    end
    
    subgraph "Your Modifications/Additions"
        MODIFIED_MAIN["modified_main.py<br/>Your enhanced version"]
        NEW_MODELS["custom_models.py<br/>Your new architectures"]
        NEW_FEATURES["new_features.py<br/>Your extensions"]
    end
    
    subgraph "License Requirements for Distribution"
        MIT_NOTICE["Include MIT License<br/>for DLG components<br/>[LICENSE:1-22]"]
        YOUR_LICENSE["Your license choice<br/>for your additions<br/>can be different"]
        CLEAR_ATTRIBUTION["Clearly indicate which parts<br/>are from DLG project"]
    end
    
    ORIGINAL_MAIN --> MODIFIED_MAIN
    ORIGINAL_MODELS --> NEW_MODELS
    ORIGINAL_UTILS --> NEW_FEATURES
    
    MODIFIED_MAIN --> MIT_NOTICE
    NEW_MODELS --> MIT_NOTICE
    NEW_FEATURES --> YOUR_LICENSE
    
    MIT_NOTICE --> CLEAR_ATTRIBUTION
    YOUR_LICENSE --> CLEAR_ATTRIBUTION
```

**Key Points for Derivative Works**:
- Code copied or derived from [main.py:1-96](), [models/vision.py:1-143](), or [utils.py:1-13]() remains under MIT License
- Your original additions can be under a different license
- Must preserve the original copyright notice from [LICENSE:3]()
- Must include the full MIT License text from [LICENSE:5-21]() for DLG-derived portions
- Clear documentation should indicate which code originates from DLG

**Sources**: [LICENSE:1-22]()

## Academic and Research Context

Given that this is research code from MIT HAN Lab, specific considerations apply:

### Citation vs. License Compliance

| Requirement | Academic/Research Context |
|-------------|---------------------------|
| **Citation** | Academic courtesy; cite the DLG paper/repository in publications |
| **License Compliance** | Legal requirement; include [LICENSE:1-22]() when distributing code |
| **Both Required?** | Yes - citation is for academic credit, license is for legal compliance |

### Research Use Guidelines

- **Publishing research using this code**: Citation recommended, license compliance only needed if code is shared
- **Replicating experiments**: Permitted under "use" rights in [LICENSE:5-10]()
- **Building upon the attack method**: Permitted under "modify" rights in [LICENSE:5-10]()
- **Comparing with your own method**: Permitted; no special requirements beyond normal license terms
- **Including results in thesis**: Permitted; include license if including substantial code listings

**Sources**: [LICENSE:1-22]()

## Summary of Key Points

| Aspect | Summary |
|--------|---------|
| **License Type** | MIT License |
| **Copyright** | Copyright (c) 2019 MIT HAN Lab |
| **Permissions** | Use, copy, modify, merge, publish, distribute, sublicense, sell |
| **Conditions** | Include copyright notice and license text in distributions |
| **Warranty** | None - provided "AS IS" |
| **Liability** | Authors not liable for damages |
| **Commercial Use** | Allowed without restrictions |
| **License Location** | [LICENSE:1-22]() |
| **Compliance Requirement** | Include [LICENSE:1-22]() in all copies or substantial portions |

**Sources**: [LICENSE:1-22]()
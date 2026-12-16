<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/dlg · page 1 Overview · fetched 2026-11-22 -->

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


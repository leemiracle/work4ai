<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/kubric · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [challenges/robust_nerf/README.md](challenges/robust_nerf/README.md)
- [challenges/robust_nerf/teaser.png](challenges/robust_nerf/teaser.png)
- [codecov.yml](codecov.yml)
- [docs/images/teaser.gif](docs/images/teaser.gif)
- [docs/index.rst](docs/index.rst)

</details>



Kubric is a Python framework for generating synthetic multi-object videos with rich annotations for computer vision research. This page provides a high-level overview of Kubric's purpose, architecture, and capabilities for synthetic data generation.

For detailed information about specific components, see [Core Architecture](#2), [Assets and Objects](#2.2), or [Renderers and Simulators](#2.3).

## Purpose and Motivation

Kubric addresses the need for better data in training and evaluating machine learning systems, especially for unsupervised multi-object video understanding. Current systems typically succeed on toy datasets but fail on real-world data. Kubric bridges this gap by enabling researchers to create customizable datasets with varying complexity, precise ground truth annotations, and controlled train/test splits to evaluate compositionality and generalization.

Key motivations include:
- Creating a pipeline for conveniently generating synthetic video data
- Providing physics simulation for realistic object interactions
- Offering fine-grained control over dataset complexity
- Delivering rich ground truth annotations for evaluation
- Supporting controlled train/test splits for systematic evaluation

Sources: [README.md:9-18](), [README.md:40-46]()

## System Architecture

Kubric is built primarily on two foundational technologies:
- **PyBullet**: Handles physics simulation
- **Blender**: Manages 3D rendering

The architecture is designed to be modular, potentially supporting different rendering backends.

### Core Architecture Diagram

```mermaid
graph TD
    subgraph "Core System"
        Scene["Scene Manager"] -- "manages" --> Assets["Asset System"]
        Scene -- "configures" --> Camera["Camera System"]
        Scene -- "creates" --> Views["Views"]
        
        Assets -- "includes" --> O3D["Object3D"]
        O3D -- "specializes to" --> PhysObj["PhysicalObject"]
        O3D -- "includes" --> Lights["Lights"]
        
        Views -- "renders with" --> Renderer["Renderers"]
        Views -- "simulates with" --> Simulator["Simulators"]
        
        Renderer -- "implements" --> Blender["Blender Renderer"]
        Simulator -- "implements" --> PyBullet["PyBullet Simulator"]
    end
```

Sources: [README.md:19-20]()

### Rendering and Simulation Pipeline

```mermaid
flowchart LR
    subgraph "Input Sources"
        AssetSource["AssetSource
        - Local files
        - Remote sources
        - Manifests"]
        
        RandomParams["Random Parameters
        - Positions
        - Rotations
        - Colors"]
    end
    
    subgraph "Scene Configuration"
        Scene["Scene
        - Frame settings
        - Resolution
        - Gravity"]
        
        Objects["Objects
        - Position, scale
        - Materials
        - Physics properties"]
        
        Cameras["Camera
        - Perspective/Orthographic
        - Position, rotation
        - Field of view"]
    end
    
    subgraph "Processing"
        PhysicsSimulator["PyBullet Simulator
        - Physics simulation
        - Collision detection
        - Animation data"]
        
        RenderEngine["Blender Renderer
        - RGB rendering
        - Multi-layer EXR
        - Segmentation"]
    end
    
    subgraph "Output"
        RenderLayers["Output Layers
        - RGB images
        - Depth maps
        - Segmentation masks
        - Optical flow
        - Normal maps"]
        
        Metadata["Metadata
        - Camera parameters
        - Object trajectories
        - Collision events
        - Visibility"]
    end
    
    AssetSource --> Objects
    RandomParams --> Objects
    RandomParams --> Cameras
    
    Objects --> Scene
    Cameras --> Scene
    
    Scene --> PhysicsSimulator
    PhysicsSimulator --> RenderEngine
    Scene --> RenderEngine
    
    RenderEngine --> RenderLayers
    PhysicsSimulator --> Metadata
    RenderEngine --> Metadata
```

Sources: [README.md:9-11]()

## Capabilities

Kubric enables the generation of:

1. **Synthetic videos** with multiple objects interacting through physics simulation
2. **Rich annotations** including:
   - Instance segmentation masks
   - Depth maps
   - Optical flow
   - Normal maps
   - Object trajectories
   - Camera parameters
   - Collision events
   - Visibility information
3. **Customizable scenes** with:
   - Controllable complexity
   - Various lighting conditions
   - Different materials and textures
   - Complex physical interactions

### Dataset Generation System

```mermaid
graph TD
    subgraph "Kubric Core"
        Scene["Scene"]
        Renderer["Renderer"]
        Simulator["Simulator"]
        PostProc["Post Processing"]
    end
    
    subgraph "Dataset Challenges"
        MOVi["MOVi A-F Datasets"] --> BeamBuilder["TFDS Beam Builders"]
        PT["Point Tracking"] --> TFDataset["TF Dataset"]
        SVR["Single View Reconstruction"]
        VBR["Video Based Reconstruction"]
        NeRF["NeRF Challenges"]
    end
    
    Scene --> Worker["Worker Scripts"]
    Renderer --> Worker
    Simulator --> Worker
    
    MOVi --> Worker
    PT --> Worker
    SVR --> Worker
    VBR --> Worker
    NeRF --> Worker
    
    Worker --> PostProc
    
    Worker --> K8sJob["Kubernetes Jobs"]
    Worker --> DockerRun["Local Docker Execution"]
    
    BeamBuilder --> OutputDS["Public Datasets"]
    TFDataset --> OutputDS
```

Sources: [README.md:49-61]()

## Challenges and Datasets

Kubric has been used to generate datasets for various computer vision challenges:

| Challenge Category | Examples | Purpose |
|-------------------|----------|---------|
| Multi-Object Video (MOVi) | MOVi A through F | Multi-object tracking and segmentation |
| NeRF-related | Texture-Structure, Robust NeRF | Neural radiance field research |
| Optical Flow | Optical Flow Challenge | Motion and flow estimation |
| Reconstruction | Single-view, Video-based | 3D reconstruction from limited data |
| Point Tracking | Point Tracking Challenge | Tracking 3D points across frames |
| Visual Representations | Pre-training Visual | Self-supervised learning |
| Material | Complex BRDF, Multi-view Matting | Material and texture modeling |

These datasets provide standardized benchmarks for various computer vision tasks, with fully controlled environments and ground truth annotations that would be difficult or impossible to obtain with real-world data.

Sources: [README.md:52-61](), [challenges/robust_nerf/README.md:1-15]()

## Getting Started

Kubric can be run using Docker to ensure consistent environments. The basic workflow involves:

1. Cloning the repository
2. Pulling the Docker image
3. Running a script to generate data
4. Accessing the output files

For detailed installation and usage instructions, refer to the [documentation](https://kubric.readthedocs.io).

Sources: [README.md:22-36]()

## Deployment Architecture

```mermaid
graph TD
    subgraph "Docker Images"
        Blender["Blender Image"] --> Kubruntu["Kubruntu Image"]
        Kubruntu --> KubruntuDev["KubruntuDev Image"]
    end
    
    subgraph "Execution Options"
        Local["Local Docker Run"] --> Kubruntu
        Cloud["Kubernetes/Cloud"] --> Kubruntu
    end
    
    subgraph "Usage Patterns"
        HelloWorld["Hello World Example"]
        CustomDataset["Custom Dataset Generation"]
        PredefinedChallenges["Predefined Challenges"]
    end
    
    Kubruntu --> HelloWorld
    Kubruntu --> CustomDataset
    Kubruntu --> PredefinedChallenges
    
    HelloWorld --> Output["Output Files
    - Images
    - Videos
    - Metadata
    - Annotations"]
    CustomDataset --> Output
    PredefinedChallenges --> Output
```

Sources: [README.md:25-36]()

This overview provides a foundation for understanding Kubric's architecture and capabilities. For more detailed information about specific components, refer to the other sections in this documentation.

---


<!-- source: DeepWiki mcp.deepwiki.com · repo timzhang642/3D-Machine-Learning · page 5 3D Datasets · fetched 2026-11-19 -->

# 3D Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [imgs/combinatorial_3d_shape_dataset.png](imgs/combinatorial_3d_shape_dataset.png)

</details>



This document provides a comprehensive overview of datasets used in 3D machine learning research and applications. It catalogs both individual 3D model collections and complete 3D scene datasets, detailing their characteristics, formats, and common use cases. For information about neural network architectures designed to process these 3D datasets, see [Neural Network Architectures for 3D Data](#4).

## Dataset Taxonomy and Overview

3D datasets can be categorized based on their content, acquisition method, and intended use. The following diagram illustrates the primary taxonomy:

```mermaid
graph TD
    ROOT["3D Datasets"] --> MODELS["3D Model Datasets"]
    ROOT --> SCENES["3D Scene Datasets"]
    
    MODELS --> M1["General Object Collections<br>(ShapeNet, ModelNet, etc.)"]
    MODELS --> M2["Domain-Specific Collections<br>(Mechanical, Furniture, etc.)"]
    MODELS --> M3["Human Body/Face Models<br>(VOCASET, etc.)"]
    
    SCENES --> S1["Indoor Scenes<br>(ScanNet, Matterport3D)"]
    SCENES --> S2["Outdoor Scenes<br>(Semantic3D)"]
    SCENES --> S3["Synthetic Environments<br>(SUNCG, THOR)"]
    SCENES --> S4["Real-world Scans<br>(NYU Depth, Gibson)"]
    
    style ROOT fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [README.md:60-64]()

## Data Representations

3D datasets utilize various representation formats, each with different advantages for specific tasks:

```mermaid
graph TD
    ROOT["3D Data Representations"] --> MV["Multi-view Images"]
    ROOT --> VOL["Volumetric"]
    ROOT --> PC["Point Cloud"]
    ROOT --> MESH["Polygonal Mesh"]
    ROOT --> PRIM["Primitive-based"]
    
    MV --> MV1["Rendered Views"]
    MV --> MV2["RGB-D Images"]
    
    VOL --> VOL1["Voxel Grids"]
    VOL --> VOL2["Octrees"]
    
    PC --> PC1["Unstructured Points"]
    PC --> PC2["Points with Attributes<br>(normals, color, etc.)"]
    
    MESH --> MESH1["Triangle Meshes"]
    MESH --> MESH2["Quad Meshes"]
    MESH --> MESH3["Textured Meshes"]
    
    PRIM --> PRIM1["CSG"]
    PRIM --> PRIM2["CAD Models"]
    
    style ROOT fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [README.md:5-10]()

## 3D Model Datasets

These datasets contain collections of individual 3D models, often used for object classification, part segmentation, and shape generation tasks.

### Timeline of Major 3D Model Datasets

```mermaid
timeline
    title Evolution of 3D Model Datasets
    
    section Early Datasets
        2003 : Princeton Shape Benchmark
        2013 : IKEA Models
    
    section Growth Period
        2015 : ModelNet
             : ShapeNet
        2016 : ObjectNet3D
             : Thingi10K
    
    section Recent Expansion
        2018 : ABC Dataset
        2019 : ScanObjectNN
             : VOCASET
        2020 : 3D-FUTURE
             : Fusion 360 Gallery
             : Mechanical Components Benchmark
```

Sources: [README.md:66-142]()

### Key 3D Model Datasets

| Dataset | Year | Size | Format | Description | Common Uses |
|---------|------|------|--------|-------------|-------------|
| Princeton Shape Benchmark | 2003 | 1,814 models | OFF | First standardized dataset for 3D shape retrieval | Shape retrieval, classification |
| ModelNet | 2015 | 127,915 models | CAD | ModelNet10 (4,899 models), ModelNet40 (12,311 models) | Classification benchmark |
| ShapeNet | 2015 | 3M+ models | Various | Large-scale, organized by WordNet taxonomy | Classification, segmentation, synthesis |
| ShapeNetCore | 2015 | 51,300 models | Various | Subset of ShapeNet with 55 common categories | Benchmarking |
| Thingi10K | 2016 | 10,000 models | STL | Models from Thingiverse, for 3D printing analysis | Structural analysis, shape optimization |
| ScanObjectNN | 2019 | 15,000+ objects | Point Cloud | Real-world scanned objects with background/occlusion | Robust classification |
| ABC Dataset | 2019 | 1M+ models | Various | CAD models with ground truth decomposition | Geometric deep learning |
| Fusion 360 Gallery | 2020 | Thousands | CAD | Parametric models with construction sequences | CAD reconstruction, segmentation |

Sources: [README.md:68-142]()

### Featured Model Datasets

#### Princeton Shape Benchmark (2003)
The first standardized dataset for evaluating shape-based retrieval and analysis algorithms, containing 1,814 models in OFF format collected from the web.

#### ModelNet (2015)
A large collection of 3D CAD models organized into categories:
- ModelNet10: 4,899 models from 10 categories
- ModelNet40: 12,311 models from 40 categories, uniformly oriented

#### ShapeNet (2015)
One of the most comprehensive 3D model repositories with over 3 million models and 4,000+ categories. ShapeNetCore is a subset with 51,300 models across 55 categories, widely used as a benchmark.

#### ScanObjectNN (2019)
A real-world point cloud object dataset based on scanned indoor scenes. Unlike synthetic datasets, it contains objects with clutter, background, and partial occlusions, providing a more challenging benchmark for point cloud classification.

Sources: [README.md:68-117]()

## 3D Scene Datasets

3D scene datasets contain complete environments rather than isolated objects, supporting tasks like semantic segmentation, scene understanding, and 3D reconstruction.

### Timeline of Major 3D Scene Datasets

```mermaid
timeline
    title Evolution of 3D Scene Datasets
    
    section Early Datasets
        2012 : NYU Depth Dataset V2
              
    section Growth Period
        2016 : SceneNN
        2017 : ScanNet
             : Matterport3D
             : SUNCG
             : AI2-THOR
    
    section Recent Expansion
        2018 : Gibson Environment
             : InteriorNet
             : Semantic3D
        2020 : Structured3D
             : 3D-FRONT
             : ThreeDWorld
```

Sources: [README.md:147-216]()

### Key 3D Scene Datasets

| Dataset | Year | Content | Description | Common Uses |
|---------|------|---------|-------------|-------------|
| NYU Depth V2 | 2012 | 1,449 RGB-D pairs | Aligned RGB and depth images from Kinect | Indoor scene understanding |
| SUNRGB-D | 2017 | 10,355 RGB-D images | 19 object categories with 3D bounding boxes | 3D object detection |
| ScanNet | 2017 | 2.5M views | RGB-D video scans with 3D camera poses | Indoor scene segmentation |
| Matterport3D | 2017 | 10,800 panoramic views | Complete building-scale scenes with semantic labels | 3D segmentation, navigation |
| SUNCG | 2017 | 45K scenes | Synthetic rooms with furniture layouts | Scene generation, layout prediction |
| Gibson | 2018 | 1,000 real spaces | Real-world spaces for embodied agents | Navigation, simulator training |
| Structured3D | 2020 | Thousands of scenes | Photo-realistic rooms with layout annotations | Indoor scene modeling |
| 3D-FRONT | 2020 | 10,000 houses, 70,000 rooms | Houses and apartments with layout information | Interior design, scene synthesis |

Sources: [README.md:147-216]()

### Featured Scene Datasets

#### ScanNet (2017)
An RGB-D video dataset containing 2.5 million views in more than 1,500 scans, annotated with 3D camera poses, surface reconstructions, and instance-level semantic segmentations. It's widely used for training 3D segmentation networks.

#### Matterport3D (2017)
Contains 10,800 panoramic views from 194,400 RGB-D images of 90 building-scale scenes. It provides instance-level semantic segmentations for both regions (living room, kitchen) and objects (sofa, TV).

#### Gibson Environment (2018)
Provides RGB data from 1,000 real-world spaces along with multimodal sensor data including surface normals and depth. It's designed for training embodied agents in realistic environments.

#### SUNCG (2017)
A dataset of over 45,000 synthetic indoor scenes with manually created realistic room and furniture layouts. All scenes are semantically annotated at the object level, making it valuable for scene understanding tasks.

Sources: [README.md:156-188]()

## Dataset Characteristics and Selection

### Dataset Size Comparison

```mermaid
graph LR
    ROOT["Dataset Sizes"] --> SM["Small Scale<br>(<5K samples)"]
    ROOT --> MD["Medium Scale<br>(5K-50K samples)"]
    ROOT --> LG["Large Scale<br>(50K-500K samples)"]
    ROOT --> VL["Very Large Scale<br>(>500K samples)"]
    
    SM --> SM1["Princeton Shape Benchmark<br>(1.8K models)"]
    SM --> SM2["NYU Depth Dataset V2<br>(1.4K images)"]
    
    MD --> MD1["ModelNet40<br>(12.3K models)"]
    MD --> MD2["Thingi10K<br>(10K models)"]
    MD --> MD3["SUNRGB-D<br>(10K images)"]
    
    LG --> LG1["ShapeNetCore<br>(51.3K models)"]
    LG --> LG2["3D-FRONT<br>(70K rooms)"]
    
    VL --> VL1["ShapeNet<br>(3M+ models)"]
    VL --> VL2["ABC Dataset<br>(1M+ models)"]
    VL --> VL3["ScanNet<br>(2.5M views)"]
    
    style ROOT fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [README.md:68-216]()

### Dataset Selection Guidelines

When selecting a dataset for 3D machine learning tasks, consider:

1. **Task Alignment**: Choose datasets designed for your specific task (classification, segmentation, reconstruction)
2. **Scale Requirements**: Consider dataset size needed for your model complexity
3. **Real vs. Synthetic**: Real-world data (ScanObjectNN, ScanNet) for robustness; synthetic data (ShapeNet, SUNCG) for larger scale
4. **Data Format**: Select datasets in formats compatible with your processing pipeline
5. **Annotation Quality**: Consider the granularity and quality of annotations (part-level, instance-level)
6. **Standardization**: Prefer established benchmark datasets for comparable results

Sources: [README.md:63-64](), [README.md:147-149]()

## Dataset Resources and Tools

For a comprehensive survey of RGB-D datasets, Michael Firman's collection and the associated paper "RGBD Datasets: Past, Present and Future" are valuable resources. Point Cloud Library also maintains a useful dataset catalog.

Common file formats for 3D datasets include:
- OFF (Object File Format)
- OBJ (Wavefront)
- PLY (Polygon File Format)
- STL (STereoLithography)
- GLTF/GLB (GL Transmission Format)
- Various proprietary CAD formats

Most datasets provide evaluation protocols and metrics for standardized benchmarking, enabling fair comparison between different approaches.

Sources: [README.md:63-64]()

## Summary

The 3D datasets ecosystem has evolved rapidly from the early Princeton Shape Benchmark (2003) to the current diverse landscape of specialized datasets. This evolution has enabled increasingly sophisticated 3D machine learning applications by providing data for training and evaluation.

The field continues to trend toward:
1. Larger scale datasets
2. More realistic and challenging scenarios
3. Higher quality annotations
4. Multi-modal data (combining RGB, depth, point clouds)
5. Domain-specific collections addressing particular applications

When working with 3D data, researchers should carefully evaluate dataset characteristics to ensure alignment with their specific research goals and computational resources.

Sources: [README.md:63-216]()

---


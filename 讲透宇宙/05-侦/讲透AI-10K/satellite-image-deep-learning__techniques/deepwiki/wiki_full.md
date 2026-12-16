# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/logo.png](images/logo.png)

</details>



## Purpose and Scope

The satellite-image-deep-learning/techniques repository serves as a comprehensive resource hub for deep learning techniques applied to satellite and aerial imagery. It provides an extensive collection of curated resources, including research papers, code repositories, tutorials, and datasets specifically focused on the application of deep learning to remote sensing data.

This repository addresses the unique challenges associated with satellite and aerial imagery analysis, such as vast image sizes, diverse spatial resolutions, and specialized data formats. It covers a wide range of computer vision tasks including classification, segmentation, object detection, regression, change detection, and specialized applications like crop classification and land use mapping.

For implementation details about specific techniques, refer to the corresponding sections in this wiki, such as [Classification](#2.1), [Segmentation](#2.2), and [Object Detection](#2.3).

Sources: [README.md:12-15]()

## Repository Organization

The satellite-image-deep-learning/techniques repository is structured as a curated knowledge base, with content primarily contained within its README.md file. The repository follows a task-oriented organization pattern, where resources are categorized by the type of computer vision task they address.

```mermaid
flowchart TD
    A["satellite-image-deep-learning/techniques"] --> B["README.md"]
    A --> C["images/"]
    A --> D["configuration files"]
    
    B --> T1["Classification"]
    B --> T2["Segmentation"]
    B --> T3["Object Detection"]
    B --> T4["Regression"]
    B --> T5["Cloud Detection & Removal"]
    B --> T6["Change Detection"]
    B --> T7["Time Series Analysis"]
    B --> T8["Specialized Applications"]
    
    C --> C1["Task illustrations"]
    C --> C2["Repository branding"]
    
    D --> D1["GitHub Actions"]
    D --> D2[".gitignore, LICENSE, etc."]
    
    T8 --> T8a["Crop Classification"]
    T8 --> T8b["Crop Yield Forecasting"]
    T8 --> T8c["Wealth & Economic Analysis"]
    
    style B fill:#f5f5f5,stroke:#333,stroke-width:2px
```

**Repository Structure Diagram**

Sources: [README.md:8-9](), [README.md:20-35]()

## Deep Learning Techniques Coverage

The repository encompasses a comprehensive range of deep learning techniques specifically tailored for satellite and aerial imagery analysis. Each technique addresses specific challenges in remote sensing data processing.

```mermaid
graph TD
    A["Deep Learning for Satellite Imagery"] --> B["Image-level Tasks"]
    A --> C["Pixel-level Tasks"]
    A --> D["Object-level Tasks"]
    A --> E["Temporal Analysis"]
    A --> F["Specialized Applications"]
    
    B --> B1["Classification"]
    B --> B2["Regression"]
    
    C --> C1["Semantic Segmentation"]
    C --> C2["Instance Segmentation"]
    C --> C3["Panoptic Segmentation"]
    
    D --> D1["Object Detection"]
    D --> D2["Oriented Bounding Boxes"]
    
    E --> E1["Change Detection"]
    E --> E2["Time Series Analysis"]
    E --> E3["Cloud Detection & Removal"]
    
    F --> F1["Crop Classification"]
    F --> F2["Crop Yield Forecasting"]
    F --> F3["Wealth & Economic Activity"]
    F --> F4["Land Use/Land Cover Mapping"]
    
    E3 -.->|preprocessing for| B1
    E3 -.->|preprocessing for| C1
    E3 -.->|preprocessing for| D1
    
    E2 -.->|enhances| E1
    E2 -.->|supports| F1
    E2 -.->|enables| F2
```

**Deep Learning Techniques Relationship Diagram**

Sources: [README.md:38-136]()

## Task Descriptions and Applications

### Classification
Classification in remote sensing involves assigning semantic labels to entire images, such as 'urban', 'forest', or 'agricultural land'. Image-level classification should not be confused with pixel-level classification (semantic segmentation). Classification models for satellite imagery range from traditional machine learning approaches to advanced deep learning architectures.

Sources: [README.md:38-46]()

### Segmentation
Segmentation assigns class labels to each pixel in an image, effectively transforming a 2D grid of pixels into a 2D grid of classified pixels. Common applications include road extraction, building footprint detection, land cover mapping, and vegetation analysis. Segmentation models for satellite imagery commonly utilize U-Net based architectures and their variations.

Sources: [README.md:209-217]()

### Object Detection
Object detection identifies and localizes specific objects within satellite imagery, such as buildings, vehicles, ships, or aircraft. This task is challenging in satellite imagery due to the small size of objects relative to the image size and the variety of perspectives.

Sources: [README.md:22]()

### Other Key Techniques
The repository also covers:
- Regression for predicting continuous variables
- Cloud detection and removal as preprocessing steps
- Change detection for monitoring landscape changes
- Time series analysis for temporal patterns
- Specialized applications like crop classification and yield forecasting

Sources: [README.md:23-36]()

## User Interaction and Resource Discovery

The repository serves as a reference guide where users can discover relevant techniques, implementations, and resources for their specific remote sensing tasks. The primary method of interaction is through browsing or searching the README.md file to find relevant resources.

```mermaid
sequenceDiagram
    participant User
    participant Repository as "GitHub Repository"
    participant ResourceLinks as "External Resources"
    
    User->>Repository: Access repository
    Repository->>User: Present README with techniques
    User->>Repository: Search for specific technique (Cmd/Ctrl+F)
    Repository->>User: Display matching technique sections
    User->>Repository: Select relevant technique
    Repository->>User: Show resources for technique
    User->>ResourceLinks: Access external code, papers, or datasets
    ResourceLinks->>User: Provide implementation details
    
    Note over User,Repository: Search functionality recommended in README.md line 16
```

**User Workflow Diagram**

Sources: [README.md:16]()

## Data Types and Processing Challenges

Satellite imagery presents unique challenges that necessitate specialized deep learning approaches:

1. **Large Image Sizes**: Satellite images often span tens of thousands of pixels in each dimension
2. **Multiple Spectral Bands**: Beyond RGB, including infrared, radar, and other wavelengths
3. **Variable Spatial Resolutions**: Ranging from sub-meter to kilometers per pixel
4. **Temporal Dimensions**: Time series of observations for the same location
5. **Atmospheric Interference**: Clouds, haze, and other atmospheric conditions
6. **Diverse Object Scales**: Objects of interest may span few to many pixels

The repository provides resources addressing these challenges across different deep learning tasks.

Sources: [README.md:14]()

## Example Applications

The repository covers resources for a wide range of practical applications including:

| Application Area | Related Techniques | Example Use Cases |
|-----------------|-------------------|-------------------|
| Urban Planning | Building Segmentation, Road Detection | Mapping urban growth, infrastructure planning |
| Agriculture | Crop Classification, Yield Forecasting | Crop monitoring, yield prediction, agricultural planning |
| Environmental Monitoring | Land Cover Classification, Change Detection | Deforestation tracking, habitat monitoring |
| Disaster Response | Flood Detection, Building Damage Assessment | Natural disaster impact assessment |
| Economic Analysis | Wealth Estimation, Development Tracking | Socioeconomic indicator prediction |

Sources: [README.md:27-29](), [README.md:25-26]()

## Repository Maintenance

The repository is maintained through GitHub workflow automation, particularly for checking and validating the links in the README.md file. This ensures that the resources remain accessible and up-to-date.

Sources: [README.md:8-9]()

## How to Use This Repository

Users are encouraged to:

1. Browse the README.md to explore available techniques
2. Use search functionality (Command+F or Control+F) to find specific techniques or applications
3. Follow links to external resources for implementation details
4. Refer to example images for visual understanding of techniques
5. For detailed information on specific techniques, refer to the corresponding wiki sections

Sources: [README.md:16]()

---

# Page: Deep Learning Techniques for Satellite Imagery

# Deep Learning Techniques for Satellite Imagery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/merced.png](images/merced.png)
- [images/object-detection.png](images/object-detection.png)
- [images/segmentation.png](images/segmentation.png)

</details>



This document provides a high-level overview of deep learning techniques applied to satellite and aerial imagery. It covers the range of computer vision tasks, architectures, and specialized approaches tailored to the unique challenges of satellite imagery. This page serves as a central reference to understand the landscape of deep learning methods for Earth observation data before exploring specific techniques in detail.

For implementation details on specific techniques, please refer to their dedicated wiki pages (e.g., [Classification](#2.1), [Segmentation](#2.2), [Object Detection](#2.3), etc.).

## Introduction to Deep Learning for Satellite Imagery

Deep learning has revolutionized the analysis and interpretation of satellite and aerial imagery, addressing unique challenges such as vast image sizes, multispectral data, and a wide array of object classes. These techniques enable automated extraction of insights from Earth observation data for applications ranging from environmental monitoring to urban planning and disaster response.

Satellite imagery presents specific challenges:
- Large image dimensions (often gigapixels)
- Multi-spectral and multi-temporal data
- Small objects of interest
- Varying atmospheric conditions
- Diverse viewing angles and illumination
- Limited labeled training data

Deep learning approaches help overcome these challenges through specialized architectures and techniques designed for remote sensing data.

Sources: [README.md:12-14]()

## Taxonomy of Deep Learning Techniques for Satellite Imagery

### Computer Vision Tasks Hierarchy

```mermaid
flowchart TD
    A["Satellite Imagery Deep Learning Techniques"] --> B["Image-level Tasks"]
    A --> C["Pixel-level Tasks"]
    A --> D["Object-level Tasks"]
    A --> E["Temporal Analysis Tasks"]
    
    B --> B1["Classification"]
    B --> B2["Regression"]
    
    C --> C1["Semantic Segmentation"]
    C --> C2["Instance Segmentation"]
    C --> C3["Panoptic Segmentation"]
    
    D --> D1["Object Detection"]
    D --> D2["Oriented Bounding Boxes"]
    D --> D3["Salient Object Detection"]
    
    E --> E1["Change Detection"]
    E --> E2["Time Series Analysis"]

    F["Pre-processing"] --> F1["Cloud Detection & Removal"]
    
    G["Specialized Applications"] --> G1["Crop Classification"]
    G --> G2["Crop Yield Forecasting"]
    G --> G3["Wealth & Economic Activity"]
    G --> G4["Cloud & Weather Analysis"]
    G --> G5["Land Cover Mapping"]
```

Sources: [README.md:20-36]()

### Relationships Between Techniques

```mermaid
graph TD
    A["Core Deep Learning Techniques"] --> B["Convolutional Neural Networks"]
    A --> C["Vision Transformers"]
    A --> D["LSTM/RNN Networks"]
    A --> E["Autoencoders"]
    A --> F["Generative Networks"]
    A --> G["Foundation Models"]
    
    B --> BA["UNet"]
    B --> BB["ResNet"]
    B --> BC["FCN"]
    
    C --> CA["ViT"]
    C --> CB["Swin Transformer"]
    
    H["Learning Paradigms"] --> HA["Supervised Learning"]
    H --> HB["Self-supervised Learning"]
    H --> HC["Few/Zero-shot Learning"]
    H --> HD["Contrastive Learning"]
    
    I["Application Areas"] --> IA["Classification"]
    I --> IB["Segmentation"]
    I --> IC["Object Detection"]
    I --> ID["Change Detection"]
    I --> IE["Time Series Analysis"]
    
    BA -->|used for| IB
    BB -->|used for| IA
    BB -->|backbone for| IC
    BC -->|used for| IB
    
    D -->|applied to| IE
    D -->|applied to| ID
    
    CA -->|used for| IA
    CB -->|used for| IB
    
    F -->|enables| J["Data Augmentation"]
    F -->|supports| K["Domain Adaptation"]
    
    G -->|powers| HA
    G -->|powers| HB
    G -->|powers| HC
```

Sources: [README.md:20-36]()

## Core Computer Vision Tasks

### Image-Level Classification

Image classification assigns semantic labels to entire satellite images (e.g., 'urban', 'forest', 'agricultural land'). This fundamental task serves as the foundation for many remote sensing applications.

Key approaches include:
- Transfer learning from pre-trained CNNs (ResNet, DenseNet, etc.)
- Vision Transformers adapted for satellite imagery
- Multi-label classification for images containing multiple land cover types
- Time-series classification incorporating temporal information

Popular benchmark datasets:
- UC Merced Land Use Dataset
- EuroSAT
- BigEarthNet
- RESISC45

```mermaid
graph LR
    A["Input Satellite Image"] --> B["Feature Extraction"]
    B --> C["Classification Model"]
    C --> D["Class Prediction"]
    
    B1["CNN Backbone<br>ResNet/DenseNet"] -.-> B
    B2["Vision Transformer"] -.-> B
    
    E["Pretrained Models"] -.-> C
    F["Fine-tuning"] -.-> C
```

Sources: [README.md:38-45](), [README.md:46-204]()

### Pixel-Level Segmentation

Segmentation assigns a class label to each pixel in a satellite image, enabling detailed analysis of land cover and feature extraction. Three primary types exist:

1. **Semantic Segmentation**: Classifies each pixel without distinguishing between instances of the same class
2. **Instance Segmentation**: Identifies individual instances of objects and their boundaries
3. **Panoptic Segmentation**: Combines semantic and instance segmentation

Leading architectures include:
- U-Net and variants (most widely used)
- DeepLabv3+
- FPN (Feature Pyramid Networks)
- Transformer-based models (e.g., Segformer)

```mermaid
graph TD
    A["Input Satellite Image"] --> B["Encoder Network"]
    B --> C["Decoder Network"]
    C --> D["Pixel-wise Classification"]
    D --> E["Segmentation Map"]
    
    F["Skip Connections"] -..-> |"U-Net architecture"| C
    G["Attention Mechanisms"] -..-> B
    G -..-> C
```

Sources: [README.md:208-216](), [README.md:217-303]()

### Object Detection

Object detection involves identifying specific objects within satellite imagery and localizing them with bounding boxes. This task is particularly challenging in remote sensing due to the small size of objects relative to image dimensions, variable orientations, and dense object distributions.

Key approaches include:
- Two-stage detectors (Faster R-CNN)
- Single-stage detectors (SSD, YOLO)
- Oriented bounding box detectors for rotated objects
- Specialized architectures for small object detection

Applications include:
- Vehicle detection
- Ship detection
- Aircraft detection
- Building detection
- Infrastructure mapping

```mermaid
flowchart LR
    A["Input Satellite Image"] --> B["Feature Extraction<br>Backbone"]
    B --> C["Region Proposal<br>Network"]
    C --> D["Object Classification<br>& Localization"]
    D --> E["Detection Results"]
    
    F["Anchor Boxes"] -.-> C
    G["Non-Maximum<br>Suppression"] -.-> E
```

Sources: [README.md:20-23]()

### Regression Tasks

Regression techniques predict continuous values from satellite imagery, in contrast to classification which assigns discrete labels. These approaches are essential for quantitative analysis of remote sensing data.

Common applications include:
- Population density estimation
- Building height prediction
- Vegetation index prediction
- Biomass estimation
- Temperature prediction
- Pollution concentration modeling

Methods typically involve CNNs adapted with regression output layers instead of classification heads, with architectures similar to those used for classification tasks.

Sources: [README.md:24]()

## Specialized Applications and Techniques

### Cloud Detection & Removal

Cloud detection and removal are critical preprocessing steps for satellite imagery analysis. Clouds obscure the Earth's surface and can significantly impact downstream analysis.

Approaches include:
- Cloud detection through semantic segmentation (U-Net, etc.)
- Cloud removal using GANs and image-to-image translation
- Multi-temporal techniques leveraging time series of images
- Physics-based approaches combined with deep learning

```mermaid
graph LR
    A["Cloudy Image"] --> B["Cloud Detection<br>Semantic Segmentation"]
    B --> C["Cloud Mask"]
    A --> D["Cloud Removal<br>GAN/Image-to-Image"]
    C --> D
    D --> E["Cloud-free Image"]
    
    F["Temporal Data"] -.-> D
```

Sources: [README.md:25]()

### Change Detection

Change detection identifies differences in the Earth's surface over time, a critical capability for monitoring deforestation, urban growth, disaster damage assessment, and other temporal phenomena.

Key approaches include:
- Siamese and dual-branch networks comparing image pairs
- 3D CNNs processing temporal stacks of imagery
- LSTM/RNN architectures for time series analysis
- Transformer models incorporating temporal attention mechanisms

```mermaid
graph TD
    A["Pre-event Image"] --> C["Siamese/Dual<br>Network"]
    B["Post-event Image"] --> C
    C --> D["Change Map"]
    
    E["Image Stack<br>Time Series"] --> F["3D CNN/LSTM"]
    F --> G["Sequential<br>Change Detection"]
```

Sources: [README.md:26]()

### Time Series Analysis

Time series analysis of satellite imagery captures dynamic processes on Earth's surface, crucial for understanding seasonal patterns, land use changes, and environmental trends.

Approaches include:
- LSTM networks for temporal modeling
- 3D CNNs for spatio-temporal analysis
- Attention mechanisms for highlighting relevant temporal patterns
- Transformer architectures with temporal encodings

Applications include:
- Crop phenology monitoring
- Seasonal land cover changes
- Urban development tracking
- Environmental change analysis

```mermaid
graph LR
    A["Image Time Series"] --> B["Feature Extraction<br>CNN"]
    B --> C["Temporal Modeling<br>LSTM/Transformer"]
    C --> D["Prediction/Classification"]
    
    E["Temporal<br>Attention"] -.-> C
```

Sources: [README.md:27]()

### Crop Classification and Yield Forecasting

Agricultural applications represent a major use case for satellite imagery analysis, with deep learning enabling automated crop mapping and yield prediction.

Key approaches include:
- Multi-temporal classification using seasonal imagery
- Pixel-based and field-based segmentation
- Integration of meteorological data with satellite imagery
- Specialized architectures incorporating crop phenological knowledge

```mermaid
graph TD
    A["Multi-temporal<br>Satellite Imagery"] --> B["Feature Extraction"]
    B --> C["Crop Type Classification"]
    C --> D["Crop Maps"]
    
    A --> E["Phenological<br>Feature Extraction"]
    E --> F["Yield Prediction<br>Model"]
    F --> G["Yield Forecast"]
    
    H["Weather Data"] -.-> F
    I["Historical Yield"] -.-> F
```

Sources: [README.md:28-29]()

### Wealth & Economic Activity Analysis

Deep learning enables estimation of socioeconomic indicators from satellite imagery, providing valuable data in regions where traditional surveys are limited.

Approaches include:
- Nighttime light analysis
- Building type and density classification
- Infrastructure and road network extraction
- Multi-modal fusion of satellite data with other sources

Applications include:
- Poverty mapping
- Economic development tracking
- Urban planning
- Informal settlement identification

Sources: [README.md:30]()

## Advanced Deep Learning Approaches

### Generative Networks

Generative models such as GANs and VAEs serve multiple purposes in satellite imagery analysis:

- Data augmentation for limited training datasets
- Super-resolution enhancement
- Domain adaptation between different sensors
- Image-to-image translation (e.g., SAR to optical)
- Cloud removal and image enhancement

```mermaid
graph LR
    A["Input Image"] --> B["Generator Network"]
    B --> C["Generated/Enhanced<br>Image"]
    C --> D["Discriminator<br>Network"]
    D --> E["Real/Fake<br>Classification"]
    
    F["Target Domain<br>Images"] -.-> D
```

Sources: [README.md:29]()

### Autoencoders, Dimensionality Reduction & Embeddings

Autoencoders perform unsupervised learning to compress and reconstruct satellite imagery, enabling efficient representation learning.

Applications include:
- Dimensionality reduction for hyperspectral imagery
- Feature extraction and embedding generation
- Anomaly detection
- Denoising and image enhancement
- Pretraining for downstream tasks

```mermaid
graph LR
    A["Input Image"] --> B["Encoder"]
    B --> C["Latent Space<br>Representation"]
    C --> D["Decoder"]
    D --> E["Reconstructed<br>Image"]
    
    C --> F["Downstream<br>Tasks"]
```

Sources: [README.md:30]()

### Self-supervised, Unsupervised & Contrastive Learning

These approaches address the challenge of limited labeled data in remote sensing by leveraging unlabeled satellite imagery for representation learning.

Methods include:
- Contrastive learning (SimCLR, BYOL)
- Masked image modeling (similar to BERT for vision)
- Jigsaw puzzle solving
- Colorization and inpainting tasks
- Temporal consistency in image sequences

```mermaid
graph TD
    A["Unlabeled<br>Satellite Images"] --> B["Pretext Task<br>Generation"]
    B --> C["Self-supervised<br>Training"]
    C --> D["Pretrained<br>Encoder Model"]
    D --> E["Fine-tuning on<br>Downstream Task"]
    E --> F["Task-specific<br>Model"]
```

Sources: [README.md:32]()

### SAR and Multi-modal Approaches

Synthetic Aperture Radar (SAR) provides valuable complements to optical imagery, offering all-weather, day-and-night imaging capabilities. Deep learning approaches for SAR include:

- SAR-specific architectures handling speckle noise
- Multi-modal fusion with optical imagery
- Transfer learning between optical and SAR domains
- Domain adaptation techniques for different sensor modalities

```mermaid
graph TD
    A["Optical Imagery"] --> C["Fusion<br>Network"]
    B["SAR Imagery"] --> C
    C --> D["Integrated<br>Feature Map"]
    D --> E["Task-specific<br>Prediction"]
```

Sources: [README.md:33]()

### Foundation Models and Large Vision-Language Models

Recent advances in foundation models and large vision-language models are being adapted for satellite imagery analysis:

- Pretrained vision transformers for Earth observation
- Vision-language models trained on satellite imagery and captions
- Few-shot and zero-shot adaptation techniques
- Multi-modal models integrating various data sources

```mermaid
graph TD
    A["Large-scale<br>Pretraining Dataset"] --> B["Foundation<br>Model Training"]
    B --> C["Pretrained<br>Foundation Model"]
    C --> D["Fine-tuning"]
    C --> E["Few-shot<br>Adaptation"]
    C --> F["Zero-shot<br>Inference"]
    
    D --> G["Task-specific<br>Model"]
    E --> H["Task-specific<br>Model"]
    F --> I["Direct<br>Application"]
```

Sources: [README.md:34-35]()

## Comparison of Techniques by Application Domain

The table below summarizes the most commonly used deep learning techniques for different satellite imagery analysis tasks:

| Task | Common Architectures | Key Challenges | Typical Data Requirements |
|------|----------------------|----------------|---------------------------|
| Classification | ResNet, DenseNet, Vision Transformers | Class imbalance, Multi-label classification | Moderate-sized labeled dataset |
| Segmentation | U-Net, DeepLabv3+, FPN | Class boundaries, Small objects | Pixel-level annotations |
| Object Detection | Faster R-CNN, YOLO, RetinaNet | Small objects, Dense distributions | Bounding box annotations |
| Change Detection | Siamese networks, 3D CNNs | Co-registration, Seasonal variations | Multi-temporal imagery |
| Cloud Detection | U-Net, Attention U-Net | Thin clouds, Cloud shadows | Cloud mask annotations |
| Crop Analysis | CNN-LSTM, Time-distributed CNN | Seasonal variations, Mixed pixels | Multi-temporal imagery |
| Time Series | LSTM, ConvLSTM, Transformers | Temporal resolution, Missing data | Regular time series |

Sources: [README.md:20-36]()

## Future Directions

Deep learning for satellite imagery continues to evolve rapidly, with several promising directions:

1. **Self-supervised learning** to leverage vast amounts of unlabeled satellite data
2. **Foundation models** pretrained on large-scale satellite imagery datasets
3. **Multimodal integration** combining optical, SAR, hyperspectral, and other data sources
4. **Explainable AI** approaches for more transparent and trustworthy models
5. **Edge deployment** for on-satellite processing and real-time applications
6. **Physics-informed neural networks** incorporating domain knowledge into model design

As these approaches mature, they promise to improve the accuracy, efficiency, and applicability of deep learning for satellite imagery analysis across a wide range of Earth observation applications.

Sources: [README.md:33-35]()

---

# Page: Classification

# Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/merced.png](images/merced.png)

</details>



Classification is a fundamental task in remote sensing data analysis, where the goal is to assign a semantic label to each satellite or aerial image. Unlike [segmentation](#2.2), which operates at the pixel level, classification works at the image level, categorizing entire images into classes such as 'urban', 'forest', or 'agricultural land'.

## Overview of Image Classification in Remote Sensing

Classification assigns labels to an entire image based on its content. While a single image may contain multiple land cover types (e.g., a forest with a river), image-level classification aims to identify the predominant class or multiple classes present. This process involves extracting features from the image and using a machine learning algorithm to predict the appropriate label(s).

```mermaid
flowchart LR
    A["Satellite/Aerial Image"] --> B["Feature Extraction"]
    B --> C["Classification Model"]
    C --> D["Image Label(s)\n(Urban, Forest, etc.)"]
    E["Training Data"] --> C
```

**Sources:** [README.md:38-46]()

## Image-Level vs. Pixel-Level Classification

It's important to understand the distinction between image-level classification and pixel-level classification (also known as semantic segmentation):

```mermaid
flowchart TB
    subgraph "Image-Level Classification"
        A1["Input Image"] --> B1["CNN/Classifier"]
        B1 --> C1["Single label or\nmultiple labels\nfor entire image"]
    end
    
    subgraph "Pixel-Level Classification (Segmentation)"
        A2["Same Input Image"] --> B2["Segmentation Model"]
        B2 --> C2["Each pixel gets\na class label"]
    end
```

**Sources:** [README.md:38-46]()

## Classification Approaches

### Traditional Machine Learning

Traditional machine learning approaches typically use handcrafted features with classifiers such as:

- K-means clustering
- Random Forests
- Support Vector Machines (SVM)
- Decision Trees

These methods can be effective for specific applications, especially when dealing with limited data or when interpretability is important.

**Sources:** [README.md:48-90]()

### Deep Learning Approaches

Deep learning has revolutionized satellite image classification, with Convolutional Neural Networks (CNNs) becoming the dominant approach due to their ability to automatically learn hierarchical features from raw image data.

```mermaid
flowchart TB
    A["Input Satellite Image"] --> B["CNN Backbone"]
    B --> C["Feature Maps"]
    C --> D["Global Pooling"]
    D --> E["Fully Connected Layers"]
    E --> F["Classification Output"]
    
    subgraph "Common CNN Architectures"
        G["ResNet"] 
        H["VGG"]
        I["DenseNet"]
        J["EfficientNet"]
    end
    
    subgraph "Modern Approaches"
        K["Vision Transformers"]
        L["Self-Supervised Models"]
        M["Attention Mechanisms"]
    end
```

**Sources:** [README.md:52-174]()

### Transfer Learning

Transfer learning is widely employed in satellite image classification due to the limited availability of labeled remote sensing data. This approach uses models pre-trained on large datasets (typically ImageNet) and fine-tunes them for specific remote sensing tasks.

```mermaid
flowchart LR
    A["Pre-trained CNN\n(ImageNet)"] --> B["Feature Extractor\n(Frozen Weights)"]
    B --> C["New Classification Head"]
    D["Satellite Imagery\nDataset"] --> C
    C --> E["Fine-tuned Model for\nRemote Sensing"]
```

**Sources:** [README.md:52-57](), [README.md:96-101]()

## Common Datasets

Several benchmark datasets are widely used for developing and evaluating satellite image classification methods:

| Dataset | Description | Resolution | Classes |
|---------|-------------|------------|---------|
| UC Merced | Land use classification | 0.3m | 21 |
| EuroSAT | Land use based on Sentinel-2 | 10m | 10 |
| RSI-CB | Large-scale benchmark | Various | Multiple |
| BigEarthNet | Multi-label land cover | 10-60m | 43 |
| RESISC45 | Scene classification | High | 45 |

**Sources:** [README.md:41-44](), [README.md:62-68]()

## Key Applications

### Land Cover and Land Use Classification

The most common application is identifying land cover types (physical land types) and land use patterns (how humans use the land). Examples include classifying urban areas, forests, agricultural land, and water bodies.

**Sources:** [README.md:56-57](), [README.md:96-101]()

### Urban Analysis

Classification techniques are applied to analyze urban environments, comparing different cities, detecting informal settlements, and identifying various urban features.

**Sources:** [README.md:58-60]()

### Environmental Monitoring

Detection of wildfires, deforestation, floods, and other environmental changes is another critical application of satellite image classification.

**Sources:** [README.md:108-110](), [README.md:172-173]()

### Specialized Applications

```mermaid
mindmap
    root(("Specialized Applications"))
        ("Crop Classification")
            ("Crop type identification")
            ("Agricultural monitoring")
        ("Damage Assessment")
            ("Building damage")
            ("Post-disaster analysis")
        ("Infrastructure")
            ("Swimming pool detection")
            ("Road network classification")
            ("Electrical substation detection")
        ("Environmental")
            ("Wildfire detection")
            ("Flood mapping")
            ("Marine debris detection")
        ("Economic Activity")
            ("Mining detection")
            ("Construction monitoring")
            ("Wealth estimation")
```

**Sources:** [README.md:110-198]()

## Technical Challenges

Several technical challenges are specific to satellite image classification:

1. **Multi-spectral data**: Satellite images often contain multiple spectral bands beyond RGB, requiring special handling.

2. **Class imbalance**: Some land cover types may be much more common than others in training datasets.

3. **Large image sizes**: Satellite images can be extremely large, requiring tiling or special processing techniques.

4. **Limited labeled data**: Creating labeled datasets for specific applications can be costly and time-consuming.

5. **Domain adaptation**: Models trained on one geographic region may not perform well on others due to differences in appearance.

**Sources:** [README.md:194-197]()

## Advanced Techniques

### Multi-label Classification

Many satellite images contain multiple land cover types, requiring multi-label classification approaches where an image can belong to several classes simultaneously.

**Sources:** [README.md:50-51]()

### Self-supervised and Contrastive Learning

These approaches leverage unlabeled satellite data to learn useful representations before fine-tuning on smaller labeled datasets.

**Sources:** [README.md:32]()

### Attention Mechanisms

Attention mechanisms help models focus on the most relevant parts of an image, improving classification accuracy, especially for complex scenes.

**Sources:** [README.md:80-81](), [README.md:145-146]()

### Vision Transformers

Transformer architectures, originally developed for natural language processing, have been adapted for satellite image classification with promising results.

**Sources:** [README.md:68-69](), [README.md:192]()

## Implementation Pipeline

A typical satellite image classification pipeline consists of the following stages:

```mermaid
flowchart LR
    A["Data Acquisition"] --> B["Preprocessing"]
    B --> C["Data Augmentation"]
    C --> D["Feature Extraction"]
    D --> E["Classification Model"]
    E --> F["Post-processing"]
    F --> G["Evaluation"]
    
    subgraph "Preprocessing"
        B1["Atmospheric Correction"]
        B2["Cloud Removal"]
        B3["Normalization"]
        B4["Resampling"]
    end
    
    subgraph "Model Training"
        E1["Model Selection"]
        E2["Hyperparameter Tuning"]
        E3["Transfer Learning"]
        E4["Ensemble Methods"]
    end
```

**Sources:** [README.md:48-198]()

## Conclusion

Classification of satellite imagery is a fundamental technique in remote sensing that enables a wide range of applications from environmental monitoring to urban planning. Advances in deep learning have significantly improved classification accuracy, but challenges remain in handling the unique characteristics of satellite data. The diverse range of approaches documented in the repository demonstrates the active development in this field, with continuous improvements in model architectures and training techniques.

**Sources:** [README.md:12-15](), [README.md:38-46]()

---

# Page: Segmentation

# Segmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/object-detection.png](images/object-detection.png)
- [images/segmentation.png](images/segmentation.png)

</details>



This document provides a comprehensive overview of segmentation techniques applied to satellite imagery. Segmentation involves the classification of individual pixels within an image into meaningful categories, allowing for detailed analysis of landscape features. Unlike traditional [Classification](#2.1) which assigns labels to entire images, segmentation creates a pixel-by-pixel mapping of classes.

## 1. Fundamentals of Image Segmentation

Image segmentation is a critical process in satellite image analysis that assigns class labels to each pixel in an image. The output is a semantically meaningful representation where regions of similar characteristics are grouped together. This pixel-level classification enables detailed analysis of landscape features, infrastructure, and environmental phenomena.

```mermaid
flowchart LR
    A["Input Satellite Image"] --> B["Segmentation Model"]
    B --> C["Segmented Output"]
    
    subgraph "Process"
        B
    end
    
    subgraph "Input"
        A
    end
    
    subgraph "Output"
        C
    end
```

**Diagram: Basic Segmentation Pipeline**

Sources: [README.md:211-217]()

### 1.1 Types of Segmentation

Three primary types of segmentation are employed in satellite imagery analysis:

1. **Semantic Segmentation**: Classifies each pixel into a predefined category (e.g., water, forest, urban) without distinguishing individual instances. Most common in satellite imagery analysis.
   
2. **Instance Segmentation**: Identifies individual objects of interest and separates them even if they belong to the same class (e.g., individual buildings).
   
3. **Panoptic Segmentation**: Combines semantic and instance segmentation, providing both class and instance information for every pixel.

```mermaid
graph TD
    A["Segmentation Types"] --> B["Semantic Segmentation"]
    A --> C["Instance Segmentation"]
    A --> D["Panoptic Segmentation"]
    
    B --> B1["Assigns class label to each pixel<br>e.g., water, forest, urban"]
    C --> C1["Identifies individual objects<br>e.g., separate buildings"]
    D --> D1["Combines semantic + instance<br>Complete scene understanding"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
```

**Diagram: Types of Segmentation in Satellite Imagery**

Sources: [README.md:211-217]()

## 2. Common Architectures for Satellite Image Segmentation

Several neural network architectures are commonly used for satellite image segmentation, with U-Net and its variants being the most prevalent.

### 2.1 U-Net Architecture

The U-Net architecture, characterized by its U-shaped structure with a contracting path and an expansive path, remains the backbone of many satellite image segmentation solutions.

```mermaid
flowchart TD
    Input["Input Satellite Image"] --> Conv1["Conv Block 1"]
    Conv1 --> MaxPool1["Max Pooling"]
    MaxPool1 --> Conv2["Conv Block 2"]
    Conv2 --> MaxPool2["Max Pooling"]
    MaxPool2 --> Conv3["Conv Block 3"]
    Conv3 --> MaxPool3["Max Pooling"]
    MaxPool3 --> Conv4["Conv Block 4"]
    Conv4 --> MaxPool4["Max Pooling"]
    MaxPool4 --> Conv5["Bottleneck<br>Conv Block 5"]
    
    Conv5 --> UpConv1["Upsampling + Conv"]
    UpConv1 --> Cat1{"Concatenate"}
    Conv4 -.-> Cat1
    Cat1 --> Conv6["Conv Block 6"]
    
    Conv6 --> UpConv2["Upsampling + Conv"]
    UpConv2 --> Cat2{"Concatenate"}
    Conv3 -.-> Cat2
    Cat2 --> Conv7["Conv Block 7"]
    
    Conv7 --> UpConv3["Upsampling + Conv"]
    UpConv3 --> Cat3{"Concatenate"}
    Conv2 -.-> Cat3
    Cat3 --> Conv8["Conv Block 8"]
    
    Conv8 --> UpConv4["Upsampling + Conv"]
    UpConv4 --> Cat4{"Concatenate"}
    Conv1 -.-> Cat4
    Cat4 --> Conv9["Conv Block 9"]
    
    Conv9 --> Output["Output Segmentation Map"]
```

**Diagram: U-Net Architecture for Satellite Image Segmentation**

Sources: [README.md:231-232](), [README.md:247-248]()

### 2.2 Common Variants and Improvements

Several modifications to the basic U-Net have been developed to address specific challenges in satellite imagery:

| Architecture | Key Features | Common Applications |
|--------------|--------------|---------------------|
| ResUNet-a | Incorporates residual connections | Land cover classification |
| DeepLabv3+ | Atrous spatial pyramid pooling | Road extraction, building detection |
| U-Net + LSTM | Temporal information integration | Crop monitoring, change detection |
| Attention U-Net | Attention mechanisms to focus on relevant features | Boundary refinement, fine details |
| SegNet | Encoder-decoder with unpooling | Urban mapping |
| HRNet | Maintains high resolution throughout | Detailed landscape analysis |

Sources: [README.md:238-239](), [README.md:246-248](), [README.md:316-317]()

## 3. Major Application Areas

Segmentation techniques are applied to various domains in satellite imagery analysis. The following sections outline the primary applications.

### 3.1 Land Use and Land Cover Classification

Land use and land cover (LULC) classification represents one of the most fundamental applications of segmentation in remote sensing.

```mermaid
graph TD
    A["Land Use & Land Cover Segmentation"] --> B["Input: Multi-spectral<br>Satellite Imagery"]
    B --> C["Preprocessing<br>- Atmospheric correction<br>- Cloud filtering<br>- Normalization"]
    C --> D["LULC Segmentation Model<br>e.g., U-Net, DeepLabv3+"]
    D --> E["Output: Pixel-level<br>LULC Classification"]
    E --> F["Applications"]
    
    F --> F1["Urban Planning"]
    F --> F2["Environmental Monitoring"]
    F --> F3["Climate Change Studies"]
    F --> F4["Agricultural Management"]
```

**Diagram: Land Use and Land Cover Segmentation Workflow**

Sources: [README.md:219-303]()

Notable implementations include:
- PEARL: A human-in-the-loop AI tool for LULC mapping [README.md:229-230]()
- LoveDA: A remote sensing land-cover dataset for domain adaptive semantic segmentation [README.md:241-242]()
- Dynamic World: Near real-time global 10m land use land cover mapping [README.md:288-289]()

### 3.2 Vegetation, Deforestation, and Agriculture

Segmentation plays a crucial role in monitoring vegetation, tracking deforestation, and analyzing agricultural lands.

Key applications include:
- Tree detection and forest monitoring [README.md:308-309](), [README.md:343-344]()
- Crop field boundary detection [README.md:310-312]()
- Crop type classification [README.md:315-317]()
- Deforestation tracking [README.md:358-359](), [README.md:370-371]()

The primary challenges in this domain include temporal variations, cloud cover, and the need for high-resolution imagery to detect subtle changes in vegetation.

Sources: [README.md:304-427]()

### 3.3 Water Bodies, Coastlines, and Flood Detection

Segmentation techniques are widely employed for water-related applications, including flood monitoring, coastline mapping, and river network extraction.

Applications include:
- Flood extent mapping and analysis [README.md:444-446](), [README.md:456-457]()
- Coastline change detection [README.md:464-465]()
- River and water body extraction [README.md:476-477]()
- Water quality monitoring

Sources: [README.md:441-512]()

### 3.4 Infrastructure and Urban Features

Segmentation is crucial for mapping human-made structures such as roads, buildings, and urban areas.

```mermaid
graph TD
    A["Infrastructure Segmentation"] --> B["Roads & Transportation"]
    A --> C["Buildings & Rooftops"]
    A --> D["Urban Area Classification"]
    
    B --> B1["Road Network Extraction<br>e.g., DeepGlobe Challenge"]
    B --> B2["Road Width & Type<br>Classification"]
    B --> B3["Transportation Network<br>Analysis"]
    
    C --> C1["Building Footprint<br>Detection"]
    C --> C2["Roof Type<br>Classification"]
    C --> C3["3D Building<br>Reconstruction"]
    
    D --> D1["Urban Growth<br>Monitoring"]
    D --> D2["Urban Heat<br>Island Studies"]
    D --> D3["City Planning<br>& Development"]
```

**Diagram: Infrastructure and Urban Feature Segmentation Applications**

Sources: [README.md:603-741]()

Key implementations include:
- RoadTracer: Automatic extraction of road networks from aerial images [README.md:619-620]()
- Building footprint detection with SpaceNet7 dataset [README.md:709-710]()
- Project Sunroof for analyzing rooftop solar potential [README.md:717-718]()

### 3.5 Environmental Monitoring and Disaster Management

Segmentation is vital for monitoring environmental changes and responding to natural disasters.

Applications include:
- Fire and burn area detection [README.md:516-517](), [README.md:520-521]()
- Landslide mapping [README.md:544-546]()
- Glacier and ice monitoring [README.md:558-559]()
- Other environmental applications (methane detection, oil spill monitoring) [README.md:575-577]()

Sources: [README.md:513-602]()

## 4. Technical Challenges and Solutions

### 4.1 Handling Large Geographic Areas

Satellite images often cover vast areas at high resolutions, creating computational challenges for segmentation models.

Solutions include:
- Tile-based processing (dividing images into manageable tiles)
- Multi-scale approaches [README.md:294-296]()
- Hierarchical models that preserve global context while processing local details

### 4.2 Class Imbalance

Many features of interest (e.g., roads, buildings, landslides) occupy a small portion of the total image area, creating class imbalance issues.

Solutions include:
- Weighted loss functions
- Focal Loss
- Sample reweighting
- Data augmentation [README.md:237-238]()

### 4.3 Domain Adaptation

Models trained on one geographic region often perform poorly in other regions due to differences in appearance, seasonality, and landscape patterns.

Solutions include:
- Unsupervised domain adaptation techniques [README.md:241-242](), [README.md:290-292]()
- Transfer learning approaches
- Self-supervised pretraining

## 5. Evaluation Metrics

Common metrics for evaluating segmentation performance include:

| Metric | Description | Best For |
|--------|-------------|----------|
| Intersection over Union (IoU) | Area of overlap divided by area of union | General segmentation quality |
| Dice Coefficient (F1-Score) | 2× area of overlap divided by sum of areas | Class-balanced evaluation |
| Precision | Proportion of predicted positives that are actually positive | Applications where false positives are costly |
| Recall | Proportion of actual positives correctly identified | Applications where false negatives are costly |
| Boundary F1-Score | F1-score computed only at object boundaries | Evaluating boundary accuracy |

## 6. Future Directions

The field of satellite image segmentation continues to evolve, with several promising research directions:

1. **Foundational models**: Pre-trained models that can be fine-tuned for specific segmentation tasks, similar to the approach of large language models [README.md:35-36]()

2. **Self-supervised learning**: Leveraging unlabeled satellite data for pre-training before fine-tuning on labeled data [README.md:32-33]()

3. **Multi-modal fusion**: Combining data from different satellite sensors (optical, SAR, thermal) for improved segmentation performance

4. **Temporal segmentation**: Incorporating time-series information to detect changes and trends over time [README.md:25-27](), [README.md:358-359]()

5. **Edge deployment**: Optimizing segmentation models for on-board processing on satellites, reducing the need for downlinking all data

Sources: [README.md:25-36](), [README.md:358-359]()

## 7. Summary

Segmentation represents a fundamental technique in satellite image analysis, enabling pixel-level classification of terrain features, infrastructure, and environmental phenomena. The U-Net architecture and its variants form the backbone of most segmentation solutions, with applications spanning land cover mapping, vegetation monitoring, water detection, and infrastructure mapping. Despite challenges related to data size, class imbalance, and domain adaptation, ongoing advancements in deep learning continue to improve the accuracy and efficiency of satellite image segmentation.

---

# Page: Object Detection

# Object Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/object-detection.png](images/object-detection.png)
- [images/segmentation.png](images/segmentation.png)

</details>



This document explains object detection techniques specifically for satellite imagery. Object detection is the task of localizing and classifying objects within images, which for satellite imagery commonly includes ships, vehicles, buildings, and aircraft. For related but distinct tasks, see [Classification](#2.1) for image-level labeling or [Segmentation](#2.2) for pixel-level classification.

## 1. Introduction to Object Detection in Satellite Imagery

Object detection in satellite imagery involves identifying the location and type of objects within remote sensing data. Unlike classification (which assigns labels to entire images) or segmentation (which classifies each pixel), object detection produces bounding boxes around distinct objects with associated class labels.

```mermaid
flowchart TD
    A["Satellite Image"] --> B["Object Detection Model"]
    B --> C["Object Localization\n(Bounding Boxes)"]
    B --> D["Object Classification\n(Class Labels)"]
    C --> E["Final Detection Results"]
    D --> E
    
    style A stroke-width:2px
    style B stroke-width:2px
    style E stroke-width:2px
```

Sources: [README.md:870-878]()

### 1.1 Key Challenges in Satellite Image Object Detection

Object detection in satellite imagery presents unique challenges compared to natural image object detection:

1. **Scale Issues**: Objects of interest are often extremely small (vehicles may be only 10-20 pixels in size)
2. **Large Image Sizes**: Satellite images can be gigapixels in size, requiring tiling strategies
3. **Orientation Variability**: Objects appear in arbitrary orientations, requiring rotation-invariant approaches
4. **Domain-Specific Features**: Objects like ships or aircraft have distinctive characteristics in overhead imagery
5. **Class Imbalance**: Many objects of interest (e.g., aircraft) are rare compared to background elements

Sources: [README.md:880-885](), [README.md:914-918]()

## 2. Object Detection Architectures

Several architectures have been adapted and optimized for satellite imagery object detection:

```mermaid
graph TD
    A["Object Detection\nArchitectures"] --> B["Two-Stage Detectors"]
    A --> C["Single-Stage Detectors"]
    A --> D["Specialized Detectors"]
    
    B --> B1["R-CNN Family"]
    B1 --> B11["Faster R-CNN"]
    B1 --> B12["Mask R-CNN"]
    
    C --> C1["YOLO Family"]
    C --> C2["SSD"]
    C --> C3["RetinaNet"]
    
    D --> D1["Rotated Bounding\nBox Detectors"]
    D --> D2["Oriented Object\nDetectors"]
    D --> D3["Multi-scale\nDetectors"]
    
    style A stroke-width:2px
```

Sources: [README.md:915-935](), [README.md:962-975]()

### 2.1 Two-Stage Detectors

Two-stage detectors first generate region proposals and then classify these proposals:

- **R-CNN Family**: These detectors (R-CNN, Fast R-CNN, Faster R-CNN) first propose regions of interest, then classify and refine these regions.
- **Advantages**: Generally achieve higher accuracy, especially for small objects.
- **Disadvantages**: Slower inference speed compared to single-stage detectors.

Sources: [README.md:915-925](), [README.md:940-950]()

### 2.2 Single-Stage Detectors

Single-stage detectors predict bounding boxes and class probabilities directly from input images in one forward pass:

- **YOLO (You Only Look Once)**: Divides the image into a grid and directly predicts bounding boxes and class probabilities for each grid cell.
- **SSD (Single Shot MultiBox Detector)**: Predicts bounding boxes from multiple feature maps of different scales.
- **RetinaNet**: Uses focal loss to address class imbalance between foreground and background.
- **Advantages**: Faster inference speed, suitable for real-time applications.
- **Disadvantages**: May be less accurate for small objects.

Sources: [README.md:925-935](), [README.md:962-975]()

### 2.3 Specialized Detectors for Satellite Imagery

Several approaches have been specifically developed or adapted for satellite imagery:

- **Oriented Object Detectors**: Special architectures that predict oriented bounding boxes (OBB) rather than axis-aligned ones to better fit objects at arbitrary orientations.
- **Multi-Scale Detectors**: Approaches that handle the extreme scale differences in satellite imagery, where objects can range from a few pixels to hundreds of pixels.
- **Attention Mechanisms**: Modified architectures that incorporate attention to focus on relevant parts of the image.

Sources: [README.md:950-960](), [README.md:990-1000]()

## 3. Domain-Specific Object Detection

Object detection in satellite imagery is often specialized by the type of object being detected, as different objects present unique challenges and opportunities.

```mermaid
graph TD
    A["Satellite Object\nDetection Domains"] --> B["Ship Detection"]
    A --> C["Aircraft Detection"]
    A --> D["Vehicle Detection"]
    A --> E["Building Detection"]
    
    B --> B1["Ocean Context"]
    B --> B2["Harbor Context"]
    
    C --> C1["Aircraft Bodies"]
    C --> C2["Airports/Runways"]
    
    D --> D1["Urban Roads"]
    D --> D2["Parking Lots"]
    
    E --> E1["Urban Buildings"]
    E --> E2["Industrial Structures"]
    
    style A stroke-width:2px
```

Sources: [README.md:875-1138]()

### 3.1 Ship Detection

Ship detection involves identifying vessels in open water, ports, and harbors:

- **Challenges**: Small object size, wake patterns, varying vessel sizes, and dock/harbor confusion.
- **Techniques**: Often uses specialized models that account for water background and harbor structures.
- **Applications**: Maritime surveillance, traffic monitoring, illegal fishing detection.

Notable repositories:
- Ships detection, classification and length estimation models
- SAR vessel detection with both classical algorithms and deep learning

Sources: [README.md:959-988]()

### 3.2 Aircraft Detection

Aircraft detection focuses on identifying airplanes, often at airports:

- **Challenges**: Very small objects, confusion with similarly-shaped structures.
- **Techniques**: High-resolution imagery and models optimized for small object detection.
- **Applications**: Airport monitoring, military surveillance.

Sources: [README.md:989-999]()

### 3.3 Vehicle Detection

Vehicle detection identifies cars, trucks, and other vehicles in road networks and parking areas:

- **Challenges**: Extremely small objects, occlusion by trees/buildings, shadow effects.
- **Techniques**: Multi-scale feature extraction, context-aware detection.
- **Applications**: Traffic monitoring, parking management, urban planning.

Sources: [README.md:1000-1019]()

### 3.4 Building Detection

Building detection focuses on identifying built structures:

- **Challenges**: Varying architectural styles, shadow effects, density variations.
- **Techniques**: Often combined with segmentation approaches for precise building footprints.
- **Applications**: Urban development monitoring, disaster response, population estimation.

Sources: [README.md:1020-1030]()

## 4. Handling Large Satellite Images

Satellite images are typically much larger than natural images used in computer vision. Several strategies have been developed to handle this challenge:

| Strategy | Description | Advantages | Disadvantages |
|----------|-------------|------------|--------------|
| Tiling | Dividing large images into smaller tiles for processing | Simple implementation, memory efficient | May miss objects at tile boundaries |
| Sliding Window | Moving a detection window across the image | Thorough coverage of image | Computationally expensive, redundant processing |
| Pyramid Methods | Creating image pyramids at different scales | Handles multi-scale objects effectively | Increased computation time |
| Patch-based Fusion | Processing image patches and merging results | Memory efficient | Complex post-processing required |

Sources: [README.md:880-885](), [README.md:950-965]()

## 5. Implementation Considerations

### 5.1 Data Preparation

```mermaid
flowchart LR
    A["Raw Satellite\nImagery"] --> B["Pre-processing"]
    B --> C["Tiling"]
    B --> D["Augmentation"]
    B --> E["Normalization"]
    C --> F["Training Data"]
    D --> F
    E --> F
    F --> G["Object Detection\nModel Training"]
    
    style A stroke-width:2px
    style F stroke-width:2px
    style G stroke-width:2px
```

Sources: [README.md:880-895]()

### 5.2 Post-Processing Techniques

Post-processing is crucial for improving raw detection results:

- **Non-Maximum Suppression (NMS)**: Removes redundant overlapping detections
- **Oriented NMS**: Specialized version for oriented bounding boxes
- **Score Filtering**: Removes low-confidence detections
- **Merging Detections**: Combines detections from overlapping tiles or different models
- **Context Refinement**: Uses contextual information to refine detections

Sources: [README.md:950-970]()

### 5.3 Evaluation Metrics

Object detection performance in satellite imagery is typically evaluated using:

- **Precision**: The ratio of true positive detections to all detections
- **Recall**: The ratio of true positive detections to all ground truth objects
- **F1-Score**: The harmonic mean of precision and recall
- **Average Precision (AP)**: The area under the precision-recall curve
- **Mean Average Precision (mAP)**: The mean of AP across multiple classes
- **IoU (Intersection over Union)**: Measure of overlap between predicted and ground truth bounding boxes

For oriented objects, specialized metrics like oriented IoU are used.

Sources: [README.md:880-910]()

## 6. Common Datasets

Several datasets are widely used for training and evaluating satellite image object detection:

| Dataset | Focus | Image Type | Resolution | Objects | Size |
|---------|-------|------------|------------|---------|------|
| DOTA | General | Aerial | 0.1-10m | 15 categories | 2806 images |
| xView | General | Satellite | 0.3m | 60 categories | 1M objects |
| FAIR1M | General | Satellite | 0.3-0.8m | 5 categories | 15k images |
| HRSC2016 | Ships | Satellite | 0.4-2m | Ships | 1070 images |
| SpaceNet | Buildings | Satellite | 0.3-0.5m | Buildings | Multiple AOIs |
| DIOR | General | Satellite | 0.5-30m | 20 categories | 23k images |
| SAR-Aircraft | Aircraft | SAR | 1-3m | Aircraft | 7k images |

Sources: [README.md:920-940](), [README.md:995-1010]()

## 7. Future Directions

Object detection in satellite imagery continues to evolve with several promising research directions:

- **Few-shot and zero-shot detection**: Detecting objects with limited or no training examples
- **Self-supervised learning**: Leveraging unlabeled satellite imagery for representation learning
- **Multi-modal fusion**: Combining optical, SAR, and other sensor data for improved detection
- **Temporal methods**: Incorporating time-series satellite imagery for change-based detection
- **Transformer architectures**: Adapting vision transformers for satellite object detection
- **Foundation models**: Large pre-trained models adapted for satellite imagery tasks

Sources: [README.md:1070-1090](), [README.md:1130-1138]()

## 8. Common Object Detection Libraries

Several deep learning libraries and frameworks provide implementations of object detection models suitable for satellite imagery:

- **MMDetection**: Comprehensive object detection toolbox with support for many architectures
- **Detectron2**: Facebook AI's object detection framework
- **YOLOv5/YOLOv8**: Ultralytics' implementation of YOLO
- **TensorFlow Object Detection API**: TensorFlow's framework for object detection
- **Solaris**: CosmiQ Works' library specifically for geospatial machine learning

Sources: [README.md:925-945](), [README.md:1100-1120]()

---

# Page: Regression

# Regression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Regression in remote sensing involves predicting continuous variables from satellite imagery, as opposed to classification tasks that predict discrete categories or segmentation tasks that identify pixel-level boundaries. Common applications include predicting physical measurements like wind speed, tree height, soil moisture, temperature, or pollution levels from satellite images. For image-level classification tasks, see [Classification](#2.1), and for pixel-wise labeling, see [Segmentation](#2.2).

## Overview

Regression models in satellite imagery analysis transform visual data into numerical predictions of continuous variables. These models create a function that maps the input features (pixels, bands, derived indices) to a continuous output value.

```mermaid
flowchart LR
    A["Satellite Image"] --> B["Feature Extraction"]
    B --> C["Regression Model"]
    C --> D["Continuous Value Prediction"]
    
    subgraph "Examples"
    E["Wind Speed"] 
    F["Tree Height"]
    G["Air Quality Index"]
    H["Soil Moisture"]
    end
    
    D --> E
    D --> F
    D --> G
    D --> H
```

Sources: [README.md:1724-1725]()

## Comparison with Other Techniques

| Technique | Output Type | Example Applications |
|-----------|-------------|----------------------|
| Regression | Continuous values | Wind speed prediction, canopy height estimation |
| Classification | Discrete categories | Land use categorization, cloud detection |
| Segmentation | Pixel-level masks | Building footprints, water body delineation |
| Object Detection | Bounding boxes | Vehicle counting, ship detection |

Sources: [README.md:1724-1727]()

## Approaches

### Classical Machine Learning

Classical machine learning approaches typically follow this workflow:

```mermaid
flowchart TD
    A["Satellite Image"] --> B["Feature Engineering"]
    B --> C["Feature Selection"]
    C --> D["Regression Algorithm"]
    D --> E["Prediction"]
    
    subgraph "Feature Engineering"
    B1["Spectral Indices"]
    B2["Texture Features"]
    B3["Statistical Features"]
    end
    
    subgraph "Regression Algorithms"
    D1["Linear Regression"]
    D2["Random Forest"]
    D3["Support Vector Regression"]
    D4["Gradient Boosting"]
    end
    
    B --> B1
    B --> B2
    B --> B3
    
    D --> D1
    D --> D2
    D --> D3
    D --> D4
```

Sources: [README.md:1724-1726]()

### Deep Learning Approaches

Deep learning approaches for regression typically use this architecture:

```mermaid
flowchart TD
    A["Satellite Image"] --> B["CNN Feature Extractor"]
    B --> C["Flattened Features"]
    C --> D["Fully Connected Network"]
    D --> E["Continuous Value Output"]
    
    subgraph "Common CNN Backbones"
    B1["ResNet"]
    B2["DenseNet"]
    B3["EfficientNet"]
    B4["Vision Transformer"]
    end
    
    B --> B1
    B --> B2
    B --> B3
    B --> B4
```

Sources: [README.md:1724-1726]()

## Common Applications

### Weather and Climate

Regression models are widely used for predicting weather parameters from satellite imagery. For example, several projects focus on estimating hurricane wind speeds using CNN-based regression:

```mermaid
flowchart LR
    A["Hurricane Satellite Image"] --> B["CNN Feature Extraction"]
    B --> C["Regression Layers"]
    C --> D["Wind Speed Prediction"]
    
    subgraph "Projects"
    E["python-windspeed"]
    F["hurricane-wind-speed-cnn"]
    G["tropical_cyclone_uq"]
    end
    
    D -.-> E
    D -.-> F
    D -.-> G
```

Sources: [README.md:1727-1731]()

### Vegetation and Forest Monitoring

Estimating forest canopy height is another important application of regression in remote sensing:

```mermaid
flowchart TD
    A["Satellite/LiDAR Data"] --> B["Feature Extraction"]
    B --> C["Height Regression Model"]
    C --> D["Canopy Height Map"]
    
    subgraph "Implementation Examples"
    E["GEDI-BDL"]
    F["Global-Canopy-Height-Map"]
    G["HighResCanopyHeight"]
    end
    
    D -.-> E
    D -.-> F
    D -.-> G
```

Sources: [README.md:1731-1736]()

### Environmental Monitoring

Regression techniques are also used for estimating air quality, pollution levels, and other environmental parameters:

```mermaid
flowchart LR
    A["Multi-source Data"] --> B["Data Fusion"]
    B --> C["Regression Model"]
    C --> D["Environmental Parameter Prediction"]
    
    subgraph "Input Data Types"
    A1["Optical Imagery"]
    A2["SAR Imagery"]
    A3["Meteorological Data"]
    A4["Ground Measurements"]
    end
    
    subgraph "Applications"
    D1["Air Quality Index"]
    D2["Pollution Concentration"]
    D3["Dengue Risk Prediction"]
    end
    
    A --> A1
    A --> A2
    A --> A3
    A --> A4
    
    D --> D1
    D --> D2
    D --> D3
```

Sources: [README.md:1737-1750]()

## Notable Projects and Implementations

### Wind Speed Prediction

Several projects focus on predicting hurricane and cyclone wind speeds from satellite imagery:

- **python-windspeed**: Uses CNN regression in Keras to predict hurricane wind speeds
- **hurricane-wind-speed-cnn**: CNN implementation for hurricane wind speed prediction
- **tropical_cyclone_uq**: Adds uncertainty quantification to tropical cyclone wind speed estimation from satellite data

Sources: [README.md:1727-1731](), [README.md:1748-1749]()

### Canopy Height Estimation

Forest canopy height estimation has seen significant development:

- **GEDI-BDL**: Global canopy height regression using LIDAR waveforms with deep ensembles for uncertainty estimation
- **Global-Canopy-Height-Map**: Large-scale canopy height mapping approach
- **HighResCanopyHeight**: Uses self-supervised vision transformers and convolutional decoders trained on Aerial LiDAR for high-resolution canopy height maps from RGB imagery

Sources: [README.md:1731-1736]()

### Other Applications

- **OpticalWaveGauging_DNN**: Uses deep neural networks for optical wave gauging
- **satellite-pose-estimation**: Adapts ResNet50 for satellite pose estimation
- **DengueNet**: Dengue prediction using spatiotemporal satellite imagery
- **AQNet**: Air quality prediction via multimodal AI and satellite imagery
- **Traffic density estimation**: Alternative to object detection-based approaches for traffic analysis

Sources: [README.md:1737-1750]()

## Technical Implementation Considerations

### Model Architecture Design

When designing regression models for satellite imagery, these considerations are important:

1. **Input representation**: How to handle multi-band imagery, temporal data, and resolution
2. **Feature extraction**: Selection of appropriate CNN backbone or feature engineering approach
3. **Loss function**: Mean Squared Error (MSE) is common, but Mean Absolute Error (MAE) may be more robust to outliers
4. **Output encoding**: Direct value prediction vs. classification-based approaches (e.g., binning continuous values)

### Evaluation Metrics

Common metrics for evaluating regression models in remote sensing include:

| Metric | Description | Use Case |
|--------|-------------|----------|
| RMSE | Root Mean Square Error | General performance evaluation |
| MAE | Mean Absolute Error | Less sensitive to outliers |
| R² | Coefficient of determination | Goodness of fit |
| MAPE | Mean Absolute Percentage Error | When scale matters |

Sources: [README.md:1724-1750]()

## Challenges and Future Directions

### Current Limitations

- Limited ground truth data for training and validation
- Handling multi-scale phenomena
- Uncertainty quantification
- Domain adaptation across different regions
- Interpretability of complex deep learning models

### Emerging Approaches

- **Uncertainty-aware models**: Probabilistic approaches like Bayesian neural networks for uncertainty quantification (e.g., GEDI-BDL and tropical_cyclone_uq)
- **Multi-modal fusion**: Combining optical, SAR, and other data sources for improved regression accuracy
- **Transformer architectures**: Adapting vision transformers for regression tasks in remote sensing
- **Self-supervised learning**: Leveraging unlabeled data to improve feature representation

Sources: [README.md:1731-1732](), [README.md:1748-1749]()

## Conclusion

Regression in satellite imagery analysis serves as a fundamental technique for extracting quantitative information from remote sensing data. It bridges the gap between visual representations and measurable physical parameters, enabling applications across meteorology, forestry, urban planning, and environmental monitoring. As deep learning approaches continue to evolve, regression models are becoming more accurate, robust, and capable of handling the complex challenges inherent in remote sensing.

---

# Page: Cloud Detection & Removal

# Cloud Detection & Removal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive overview of cloud detection and removal techniques in satellite imagery. Cloud detection involves identifying clouds in satellite images, while cloud removal (also known as cloud inpainting) aims to reconstruct the obscured areas to reveal the ground features beneath. These techniques are crucial preprocessing steps for many remote sensing applications, as clouds can significantly hinder the accuracy of downstream tasks such as classification, segmentation, and change detection.

For related techniques involving sequential satellite images over time, see [Time Series](#2.7).

## Overview

Clouds are a major challenge in remote sensing imagery analysis as they obscure the Earth's surface, making ground feature interpretation difficult or impossible. Up to 67% of the Earth is covered by clouds at any given time, which significantly impacts the usability of optical satellite data. Cloud detection and removal techniques aim to address this limitation.

```mermaid
flowchart LR
    A["Satellite Image"] --> B["Cloud Detection"]
    B --> C["Cloud Mask"]
    A --> D["Cloud Removal/Inpainting"]
    C --> D
    D --> E["Cloud-Free Image"]
    E --> F["Downstream Applications"]
    F --> G["Classification"]
    F --> H["Segmentation"]  
    F --> I["Change Detection"]
```

**Figure: Cloud Detection and Removal Pipeline**

Sources: [README.md:1760-1764](https://github.com/satellite-image-deep-learning/techniques/blob/master/README.md)

## Cloud Detection Approaches

Cloud detection can be performed using both classical algorithms and deep learning approaches. The output is typically a binary or probabilistic mask identifying cloud pixels.

```mermaid
flowchart TD
    A["Cloud Detection Methods"] --> B["Classical Methods"]
    A --> C["Deep Learning Methods"]
    
    B --> D["Thresholding-based"]
    B --> E["Random Forest"]
    B --> F["SVM"]
    B --> G["Bayesian Methods"]
    
    C --> H["Semantic Segmentation"]
    C --> I["CNN-based Classifiers"]
    C --> J["Transformer-based Models"]
    
    H --> K["U-Net Architectures"]
    H --> L["FCN Architectures"]
    I --> M["ResNet-based"]
    I --> N["ConvLSTM"]
    J --> O["Attention Mechanisms"]
```

**Figure: Cloud Detection Methodology Taxonomy**

Sources: [README.md:1763-1767](https://github.com/satellite-image-deep-learning/techniques/blob/master/README.md)

### Classical Methods

Classical algorithms typically rely on threshold-based techniques and handcrafted features to identify cloud pixels.

1. **Multi-band Thresholding**: These algorithms detect thresholds in multiple spectral bands to identify clouds. Common examples include:
   - Fmask (Function of mask) for Landsat and Sentinel-2
   - Rule-based approaches that exploit spectral properties of clouds

2. **Machine Learning Approaches**:
   - Random Forests
   - Support Vector Machines (SVM)
   - Stochastic Gradient Descent
   - Bayesian methods

These methods are often less computationally intensive than deep learning approaches but may be less accurate, especially for complex cloud patterns and varying image conditions.

Sources: [README.md:1765-1768](https://github.com/satellite-image-deep-learning/techniques/blob/master/README.md)

### Deep Learning Methods

Deep learning methods generally achieve higher accuracy for cloud detection by learning complex patterns from large datasets:

1. **Semantic Segmentation Networks**:
   - U-Net and its variants
   - FCN (Fully Convolutional Networks)
   - DeepLabV3+

2. **CNN-based Approaches**:
   - ResNet-based architectures
   - Cloud-Net
   - CloudX-Net
   - CDNet, CDNetV2

3. **Transformer-based Models**:
   - Lightweight Temporal Attention Encoder (L-TAE)
   - Vision Transformers for cloud detection

4. **Hybrid Approaches**:
   - CNN combined with attention mechanisms
   - Multi-scale feature fusion networks

Sources: [README.md:1767-1769, 1774-1782](https://github.com/satellite-image-deep-learning/techniques/blob/master/README.md)

## Cloud Removal Techniques

Cloud removal techniques aim to reconstruct the ground features obscured by clouds, producing cloud-free imagery that can be used for subsequent analysis.

```mermaid
flowchart TD
    A["Cloud Removal Techniques"] --> B["Classical Methods"]
    A --> C["Deep Learning Methods"]
    
    B --> D["Multi-temporal Compositing"]
    B --> E["Spatial Interpolation"]
    B --> F["Gap Filling"]
    
    C --> G["GAN-based Approaches"]
    C --> H["Autoencoder-based"]
    C --> I["Encoder-Decoder Architectures"]
    C --> J["Optical-SAR Fusion"]
    
    G --> K["CycleGAN"]
    G --> L["cGAN"]
    G --> M["CloudGAN"]
    H --> N["Deep-Gapfill"]
    I --> O["U-Net Variants"]
    J --> P["dsen2-cr"]
```

**Figure: Cloud Removal Methodology Taxonomy**

Sources: [README.md:1780-1790](https://github.com/satellite-image-deep-learning/techniques/blob/master/README.md)

### Classical Methods

1. **Multi-temporal Compositing**: 
   - Using cloud-free pixels from multiple images acquired at different times
   - Automated Time-Series Analysis (ATSA) method

2. **Spatial Interpolation**:
   - Using surrounding cloud-free pixels to estimate obscured areas
   - Filtering techniques

### Deep Learning Methods

1. **GAN-based Approaches**:
   - STGAN for Cloud Removal
   - CycleGAN variants (mcgan-cvprw2017, ES-CCGAN)
   - Conditional GANs (cGAN)
   - CloudGAN, CloudMattingGAN
   - FCD-GAN

2. **Autoencoder-based**:
   - Deep-Gapfill using convolutional autoencoders
   - UNet-based architectures for gap filling

3. **Optical-SAR Fusion**:
   - dsen2-cr: Deep residual neural networks using SAR-optical data fusion
   - PLFM-Clouds-Removal

4. **Multi-modal Approaches**:
   - MEcGANs (Multispectral Edge-filtered Conditional GANs)
   - SEN12MS-CR-TS: Multi-modal Multi-temporal data for cloud removal

5. **Recent Advanced Approaches**:
   - U-TILISE: Sequence-to-sequence model for cloud removal in time series
   - UnCRtainTS: Uncertainty quantification for cloud removal

Sources: [README.md:1780-1896](https://github.com/satellite-image-deep-learning/techniques/blob/master/README.md)

## Key Datasets

```mermaid
flowchart LR
    A["Cloud Detection & Removal Datasets"] --> B["Cloud Detection"]
    A --> C["Cloud Removal"]
    
    B --> D["CloudSEN12"]
    B --> E["38-Cloud"]
    B --> F["Sentinel-2 Cloud Masks"]
    B --> G["HRC_WHU"]
    
    C --> H["SEN12MS-CR-TS"]
    C --> I["Sentinel-2 datasets"]
    C --> J["Landsat datasets"]
```

**Figure: Major Datasets for Cloud Detection and Removal**

Sources: [README.md:1762-1763, 1776, 1862-1863](https://github.com/satellite-image-deep-learning/techniques/blob/master/README.md)

### Cloud Detection Datasets

1. **CloudSEN12**: A comprehensive Sentinel-2 cloud dataset with a variety of models
2. **38-Cloud Dataset**: Frequently used for training U-Net and other segmentation models
3. **Sentinel-2 Cloud Masks**: Various labeled datasets derived from Sentinel-2 imagery
4. **HRC_WHU**: High-Resolution Cloud Detection Dataset with 150 RGB images at 0.5-15m resolution

### Cloud Removal Datasets

1. **SEN12MS-CR-TS**: A Remote Sensing Data Set for Multi-modal Multi-temporal Cloud Removal
2. **Satellite cloudless datasets**: Paired cloudy and cloud-free images from various satellites

Sources: [README.md:1762-1863](https://github.com/satellite-image-deep-learning/techniques/blob/master/README.md)

## Key Implementations and Libraries

The following diagram shows some of the most important and widely-used implementations for cloud detection and removal:

```mermaid
flowchart TD
    A["Key Implementations"] --> B["Cloud Detection"]
    A --> C["Cloud Removal"]
    
    B --> D["CloudSEN12 models"]
    B --> E["sentinel2-cloud-detector"]
    B --> F["s2cloudmask"]
    B --> G["ukis-csmask"]
    B --> H["Cloud-Net"]
    B --> I["CloudX-Net"]
    B --> J["Fmask"]
    
    C --> K["dsen2-cr"]
    C --> L["decloud"]
    C --> M["Deep-Gapfill"]
    C --> N["STGAN"]
    C --> O["cloud-buster"]
    C --> P["MEcGANs"]
    
    D --> Q["Various DL models"]
    E --> R["Sentinel Hub's Python library"]
    J --> S["GERSL Matlab implementation"]
    K --> T["Deep residual network with SAR-optical fusion"]
    L --> U["CNES cloud removal for optical images"]
```

**Figure: Key Cloud Detection and Removal Implementations**

Sources: [README.md:1762-1896](https://github.com/satellite-image-deep-learning/techniques/blob/master/README.md)

### Important Cloud Detection Implementations

1. **CloudSEN12 models**: Collection of models for Sentinel-2 cloud detection
   - Repository: `cloudsen12/models`

2. **sentinel2-cloud-detector**: Sentinel Hub Cloud Detector for Sentinel-2 images
   - Repository: `sentinel-hub/sentinel2-cloud-detector`

3. **s2cloudmask**: ML-based cloud and shadow detection for Sentinel-2
   - Repository: `daleroberts/s2cloudmask`

4. **Cloud-Net**: Semantic segmentation CNN for cloud detection
   - Repository: `SorourMo/Cloud-Net-A-semantic-segmentation-CNN-for-cloud-detection`

5. **Fmask**: Function of mask for automated cloud, shadow, snow, and water masking
   - Repository: `GERSL/Fmask`

6. **ukis-csmask**: Package to mask clouds in Sentinel-2, Landsat-8, Landsat-7 and Landsat-5
   - Repository: `dlr-eoc/ukis-csmask`

Sources: [README.md:1762-1778, 1796-1810](https://github.com/satellite-image-deep-learning/techniques/blob/master/README.md)

### Important Cloud Removal Implementations

1. **dsen2-cr**: Cloud removal using deep residual neural networks and SAR-optical fusion
   - Repository: `ameraner/dsen2-cr`

2. **decloud**: Training deep networks to remove clouds in optical imagery
   - Repository: `CNES/decloud`

3. **Deep-Gapfill**: Optical image gap filling using convolutional autoencoders
   - Repository: `remicres/Deep-Gapfill`

4. **STGAN**: STGAN for Cloud Removal in Satellite Images
   - Repository: `ermongroup/STGAN`

5. **cloud-buster**: Sentinel-2 L1C and L2A Imagery with Fewer Clouds
   - Repository: `azavea/cloud-buster`

6. **MEcGANs**: Multispectral Edge-filtered Conditional GANs
   - Repository: `andrzejmizera/MEcGANs`

Sources: [README.md:1782-1890](https://github.com/satellite-image-deep-learning/techniques/blob/master/README.md)

## Challenges and Research Directions

### Current Challenges

1. **Thin/Cirrus Clouds**: Difficult to detect and remove due to their semi-transparent nature
2. **Cloud Shadows**: Often neglected but equally important to detect and remove
3. **Complex Terrain**: Areas with snow, bright urban surfaces, or water bodies can be confused with clouds
4. **Computational Efficiency**: Many deep learning methods require significant computational resources
5. **Temporal Consistency**: Ensuring temporal consistency when filling cloud gaps in time series data

### Research Directions

1. **Multi-modal Fusion**: Combining optical and SAR data for improved cloud detection and removal
2. **Uncertainty Quantification**: Assessing the reliability of cloud detection and removal results
3. **Self-supervised Learning**: Reducing dependency on large labeled datasets
4. **Temporal Models**: Leveraging temporal information for better cloud removal
5. **Generalization**: Developing methods that work across different sensors and geographical regions

Sources: [README.md:1765-1896](https://github.com/satellite-image-deep-learning/techniques/blob/master/README.md)

## Summary

Cloud detection and removal are essential preprocessing steps for many remote sensing applications. This document has provided an overview of:

1. Classical and deep learning approaches for cloud detection
2. Various techniques for cloud removal/inpainting
3. Key datasets and implementations
4. Current challenges and research directions

The field continues to evolve rapidly with advancements in deep learning, particularly with GANs, transformers, and multi-modal fusion approaches. Choosing the appropriate method depends on the specific application requirements, data availability, and computational resources.

Sources: [README.md:1760-1896](https://github.com/satellite-image-deep-learning/techniques/blob/master/README.md)

---

# Page: Change Detection

# Change Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Change detection is a vital technique in remote sensing that enables the monitoring and analysis of landscape transformations over time through satellite imagery. This document provides an overview of change detection methods, workflows, and applications in the satellite-image-deep-learning repository. For more information about time series analysis with satellite imagery, see [Time Series Analysis](#2.7). For cloud detection and removal, which can impact change detection results, see [Cloud Detection & Removal](#2.5).

## Purpose and Technical Overview

Change detection identifies modifications in the Earth's surface between two or more satellite images captured at different times. These techniques can detect changes such as:

- Urban development and infrastructure expansion
- Deforestation and reforestation
- Agricultural land use changes
- Post-disaster damage assessment
- Coastal erosion
- Glacier melting and water body changes

```mermaid
flowchart TD
    A["Input Images"] --> B["Preprocessing"]
    B --> C["Change Detection Algorithm"]
    C --> D["Post-processing"]
    D --> E["Change Map Output"]
    
    subgraph "Preprocessing"
    B1["Image Registration"] 
    B2["Radiometric Calibration"]
    B3["Cloud Masking"]
    end
    
    subgraph "Algorithms"
    C1["Traditional Methods"]
    C2["Deep Learning Approaches"]
    end
    
    subgraph "Post-processing"
    D1["Thresholding"]
    D2["Filtering"]
    D3["Vectorization"]
    end
    
    B --> B1
    B --> B2
    B --> B3
    C --> C1
    C --> C2
    D --> D1
    D --> D2
    D --> D3
```

Sources: [README.md:1905-1908]()

## Change Detection Methodologies

Change detection methods can be broadly categorized into traditional approaches and deep learning-based techniques:

### Traditional Methods

Traditional approaches often rely on mathematical and statistical operations:

1. **Pixel-based differencing**: Direct comparison of pixel intensities between temporal images
2. **PCA and K-means clustering**: Unsupervised detection of changes in multitemporal imagery
3. **Index-based methods**: Using normalized difference indices to highlight specific changes

### Deep Learning Approaches

Modern change detection leverages various deep learning architectures:

```mermaid
flowchart LR
    A["Input Image Pairs"] --> B["Feature Extraction"]
    B --> C["Change Analysis"]
    C --> D["Segmentation/Classification"]
    D --> E["Change Map"]
    
    subgraph "Network Architectures"
    F["Siamese Networks"]
    G["Transformer-based Models"]
    H["Encoder-Decoder Networks"]
    I["Attention Mechanisms"]
    end
    
    B -.-> F
    B -.-> G
    C -.-> H
    C -.-> I
```

Sources: [README.md:1911-1920](), [README.md:1940-1950]()

#### Key Architectural Approaches

1. **Siamese Networks**: Process image pairs through weight-sharing branches to extract comparable features
   - Examples: SNUNet-CD, SiamCRNN, FC-EF (Fully Convolutional Early Fusion)

2. **Transformer-based Models**: Leverage attention mechanisms for long-range dependencies
   - Examples: BIT_CD, ChangeFormer, DSAMNet

3. **Feature Fusion Networks**: Combine features from different network layers or temporal images
   - Examples: STANet, IAug_CDNet, MFPNet

4. **Specialized Loss Functions**: Optimized for change detection tasks
   - Examples: Contrastive loss, Focal loss, Metric learning approaches

Sources: [README.md:1911-1940]()

## Data Requirements and Processing

Effective change detection requires careful data preparation and consideration of multiple factors:

### Input Data Characteristics

| Characteristic | Description | Impact on Change Detection |
|----------------|-------------|----------------------------|
| **Temporal Resolution** | Time between acquisitions | Affects detectable change rate |
| **Spatial Resolution** | Pixel size | Determines minimum detectable change size |
| **Spectral Bands** | Available wavelengths | Enables detection of different change types |
| **Registration Quality** | Alignment between images | Critical for accuracy, misalignment creates false positives |
| **Atmospheric Conditions** | Cloud cover, haze | Can obstruct change detection |

### Processing Pipeline

A typical change detection workflow includes:

1. **Data Selection**: Choose appropriate image pairs/sequences
2. **Pre-processing**: 
   - Co-registration
   - Radiometric normalization
   - Cloud and shadow masking
3. **Change Detection**: Apply selected algorithm
4. **Post-processing**:
   - Thresholding
   - Filtering
   - Morphological operations
5. **Validation**: Accuracy assessment using ground truth data

Sources: [README.md:1905-1920]()

## Common Applications

Change detection techniques are applied across various domains:

```mermaid
graph TD
    A["Change Detection Applications"] --> B["Environmental Monitoring"]
    A --> C["Urban Development"]
    A --> D["Disaster Response"]
    A --> E["Agricultural Monitoring"]
    
    B --> B1["Deforestation Detection"]
    B --> B2["Glacier Monitoring"]
    B --> B3["Water Body Changes"]
    
    C --> C1["Urban Growth"]
    C --> C2["Infrastructure Development"]
    
    D --> D1["Flood Impact Assessment"]
    D --> D2["Fire Damage Evaluation"]
    D --> D3["Post-earthquake Analysis"]
    
    E --> E1["Crop Rotation Tracking"]
    E --> E2["Agricultural Expansion"]
```

Sources: [README.md:1946-1960](), [README.md:2040-2053]()

### Specialized Applications

#### Deforestation Monitoring

Several frameworks specifically target deforestation detection:
- Forest change segmentation with time-dependent models (Siamese, UNet-LSTM, UNet-diff)
- Specialized change detection for clearcuts in Sentinel imagery

Sources: [README.md:2045-2053]()

#### Urban Development Tracking

- Building expansion detection
- Infrastructure change monitoring
- Land use/land cover change mapping

Sources: [README.md:2080-2092]()

#### Disaster Response

- Damage assessment from natural disasters
- xView2 Challenge solutions for building damage assessment
- Flood detection and mapping

Sources: [README.md:1946-1950]()

## Notable Change Detection Implementations

The repository contains references to numerous change detection implementations with various approaches:

### Siamese Network Architectures

Siamese networks process image pairs through parallel branches with shared weights:

```mermaid
graph TD
    A["Input Image Pair"] --> B["Preprocessing"]
    B --> C["Image 1"]
    B --> D["Image 2"]
    
    C --> E["Feature Extraction Network\n(Shared Weights)"]
    D --> E
    
    E --> F["Feature Comparison"]
    F --> G["Change Map Generation"]
    
    subgraph "Key Implementations"
    H["SNUNet-CD"]
    I["FC-Siam-Diff"]
    J["SiamCRNN"]
    end
```

Key implementations:
- **SNUNet-CD**: Densely connected Siamese network with nested U-Net structure
- **Fully Convolutional Siamese Networks**: Basic architecture for change detection
- **SiamCRNN**: Combines CNN and RNN for temporal feature extraction

Sources: [README.md:1940-1942](), [README.md:2110-2116]()

### Transformer-Based Models

Transformer architectures leverage self-attention mechanisms to capture long-range dependencies:

- **BIT_CD**: Remote Sensing Image Change Detection with Transformers
- **ChangeFormer**: Transformer-Based Siamese Network
- **UCDFormer**: Unsupervised Change Detection Using Transformer-driven Image Translation

Sources: [README.md:1915-1917](), [README.md:1975-1977](), [README.md:2130-2133]()

### Unsupervised Approaches

Several methods perform change detection without labeled training data:

- **PCA and K-means clustering**: Classical unsupervised approach
- **Deep metric learning**: Learning embeddings that separate changed from unchanged regions
- **DSMSCN**: Deep Siamese Multi-scale Convolutional Network
- **BGAAE_CD**: Bipartite Graph Attention Autoencoders

Sources: [README.md:1970-1974](), [README.md:2100-2104]()

## Integration with Other Components

Change detection is closely related to other techniques in the satellite image processing pipeline:

```mermaid
graph TD
    A["Remote Sensing Processing Pipeline"] --> B["Cloud Detection & Removal"]
    A --> C["Change Detection"]
    A --> D["Time Series Analysis"]
    A --> E["Segmentation"]
    A --> F["Object Detection"]
    
    B -->|"Enables accurate"| C
    D -->|"Enhances temporal understanding"| C
    C -->|"Feeds into"| E
    C -->|"Supports"| F
    
    C -->|"Used for"| G["Applications"]
    
    G --> G1["Deforestation Monitoring"]
    G --> G2["Urban Development"]
    G --> G3["Disaster Assessment"]
    G --> G4["Agricultural Change"]
```

Sources: [README.md:24-26]()

### Pre-processing Requirements

Effective change detection depends on:

1. **Cloud Detection & Removal**: Clouds can create false positives in change detection
2. **Image Registration**: Accurate alignment between temporal images is critical
3. **Radiometric Calibration**: Normalizing image intensities between acquisitions

Sources: [README.md:1905-1908]()

### Post-processing Integration

Change detection outputs often require:

1. **Segmentation**: To refine detected change boundaries
2. **Classification**: To categorize types of changes detected
3. **Vectorization**: Converting raster change maps to vector format for GIS analysis

## Challenges and Limitations

Change detection faces several technical challenges:

1. **False Positives**: From seasonal variations, shadows, and illumination differences
2. **Cloud Interference**: Clouds and cloud shadows can mask or mimic real changes
3. **Mixed Pixels**: Changes occurring at sub-pixel level are difficult to detect accurately
4. **Complex Changes**: Gradual or cyclical changes are more challenging than abrupt changes
5. **Heterogeneous Data**: Working with images from different sensors or resolutions

Sources: [README.md:1905-1908]()

## Recent Trends and Future Directions

The field of change detection continues to evolve with several emerging trends:

1. **Multi-modal Fusion**: Combining optical, SAR, and other sensor data
2. **Self-supervised Learning**: Reducing dependence on labeled training data
3. **Temporal Consistency**: Incorporating multiple time steps rather than just image pairs
4. **Explainable AI**: Moving toward interpretable change detection models
5. **Foundation Models**: Adapting large pre-trained models like SAM for change detection

Sources: [README.md:2165-2167](), [README.md:2180-2216]()

## Conclusion

Change detection is a fundamental task in satellite image analysis with applications spanning environmental monitoring, urban planning, disaster response, and more. The field has evolved from traditional pixel-based approaches to sophisticated deep learning architectures that can detect subtle and complex changes with higher accuracy. Integration with other components like cloud detection and time series analysis further enhances the capabilities and applications of change detection systems.

---

# Page: Time Series Analysis

# Time Series Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an overview of time series analysis techniques for satellite imagery. Time series analysis in remote sensing refers to the study of sequential satellite images captured over time to extract temporal patterns, enhance classification accuracy, and forecast future conditions. Unlike Change Detection ([see Section 2.6](#2.6)), which focuses on identifying differences between specific points in time, time series analysis leverages the full temporal dimension to build comprehensive models of how areas evolve over time.

## Purpose and Applications

Time series analysis of satellite imagery enables a wide range of applications by capturing the dynamic nature of Earth's surface features. The temporal dimension provides valuable information that cannot be obtained from single-date imagery alone.

```mermaid
flowchart TD
    A["Time Series Analysis"] --> B["Enhanced Classification"]
    A --> C["Pattern Forecasting"]
    A --> D["Anomaly Detection"]
    A --> E["Seasonal Monitoring"]
    
    B --> B1["Land Cover Mapping"]
    B --> B2["Crop Type Classification"]
    
    C --> C1["Vegetation Growth Prediction"]
    C --> C2["Urban Development Trends"]
    
    D --> D1["Unusual Weather Patterns"]
    D --> D2["Ecosystem Disruptions"]
    
    E --> E1["Agricultural Cycles"]
    E --> E2["Snow/Ice Coverage"]
```

**Key applications include:**

- **Enhanced Classification**: Improving land cover and crop type classification by incorporating seasonal patterns
- **Pattern Forecasting**: Predicting future conditions such as vegetation growth or weather patterns
- **Anomaly Detection**: Identifying unusual events or patterns that deviate from expected temporal behavior
- **Seasonal Monitoring**: Tracking cyclical changes in vegetation, water bodies, and other environmental features

Sources: [README.md:2224-2230]()

## Technical Approaches

### Data Representation

Satellite image time series (SITS) data is typically organized as a 3D or 4D tensor, where dimensions represent:
- Spatial dimensions (height and width)
- Spectral bands
- Time steps

```mermaid
graph TD
    subgraph "Satellite Image Time Series"
        A["Raw Time Series Data"] --> B["Image Stack"]
        B --> C["Feature Extraction"]
        C --> D["Temporal Signatures"]
        
        subgraph "Data Formats"
            E["3D Tensor (x, y, t)"]
            F["4D Tensor (x, y, bands, t)"]
        end
        
        subgraph "Preprocessing"
            G["Cloud Filtering"]
            H["Gap Filling"]
            I["Temporal Alignment"]
            J["Normalization"]
        end
    end
```

### Modeling Approaches

Time series analysis for satellite imagery employs various modeling approaches, from classical statistical methods to advanced deep learning architectures.

#### Classical Approaches

- **Time-Weighted Dynamic Time Warping (DTW)**: Aligns temporal sequences despite irregular sampling
- **Harmonic Analysis**: Extracting seasonality and trends through decomposition
- **Statistical Models**: ARIMA, SARIMA for temporal forecasting

#### Deep Learning Approaches

```mermaid
flowchart TD
    A["Deep Learning Architectures\nfor Satellite Time Series"] --> B["Convolutional Networks"]
    A --> C["Recurrent Networks"]
    A --> D["Transformer Models"]
    A --> E["Hybrid Architectures"]

    B --> B1["1D CNN (Temporal)"]
    B --> B2["2D CNN (Spatial)"]
    B --> B3["3D CNN (Spatiotemporal)"]

    C --> C1["LSTM"]
    C --> C2["GRU"]
    C --> C3["ConvLSTM"]
    C --> C4["ConvTimeLSTM"]

    D --> D1["Temporal Transformers"]
    D --> D2["Spatiotemporal Transformers"]
    D --> D3["Light Temporal Attention Encoder"]

    E --> E1["CNN-RNN"]
    E --> E2["CNN-Transformer"]
```

Most prominent deep learning approaches include:

1. **Convolutional Neural Networks (CNNs)**
   - 1D CNNs for purely temporal patterns
   - 3D CNNs for spatiotemporal feature extraction

2. **Recurrent Neural Networks (RNNs)**
   - LSTM and GRU for modeling temporal dependencies
   - ConvLSTM integrating spatial and temporal features

3. **Transformer-based Models**
   - Self-attention mechanisms to capture long-range dependencies
   - Specialized architectures like Light Temporal Attention Encoder (L-TAE)

4. **Hybrid Approaches**
   - CNN-RNN combinations
   - Encoder-decoder architectures

Sources: [README.md:2232-2246](), [README.md:2249-2252](), [README.md:2265-2266]()

## Implementation Examples

### Architectures

Several specialized architectures have been developed specifically for satellite image time series analysis:

| Architecture | Description | Application Focus |
|--------------|-------------|-------------------|
| temporalCNN | Temporal Convolutional Neural Network | Land cover classification |
| PSETAE | Pixel-Set Encoders with Temporal Self-Attention | Multi-temporal classification |
| L-TAE | Light Temporal Attention Encoder | Efficient temporal attention |
| Presto | Pre-trained Transformers for RS Timeseries | Transfer learning for time series |
| MTLCC | Multitemporal Land Cover Classification Network | Land cover classification |
| SITS-Former | Pre-trained Spatio-Spectral-Temporal Transformer | Sentinel-2 time series classification |

### Handling Challenges

```mermaid
flowchart LR
    A["Time Series Challenges"] --> B["Irregular Sampling"]
    A --> C["Missing Data"]
    A --> D["Cloud Occlusion"]
    A --> E["Seasonal Variation"]
    
    B --> B1["Dynamic Time Warping"]
    B --> B2["Irregular Time Encodings"]
    
    C --> C1["Gap Filling Models"]
    C --> C2["Deep Learning Imputation"]
    
    D --> D1["Cloud Detection"]
    D --> D2["Cloud Removal Networks"]
    
    E --> E1["Seasonal Decomposition"]
    E --> E2["Cycle-Consistent Learning"]
```

Key challenges and solution approaches include:

1. **Irregular Sampling**: Satellite observations often have irregular time intervals
   - Solutions: Time encoding, Dynamic Time Warping (DTW)

2. **Missing Data**: Gaps due to sensor issues or acquisition failures
   - Solutions: Gap-filling neural networks, data fusion approaches

3. **Cloud Occlusion**: Clouds obscuring ground features
   - Solutions: Cloud detection and removal techniques, SAR/optical data fusion

4. **Computational Efficiency**: Processing large spatiotemporal datasets
   - Solutions: Lightweight models, efficient attention mechanisms

Sources: [README.md:2244-2245](), [README.md:2262-2263]()

## Key Projects and Implementations

### Weather and Climate Applications

Several projects focus on using time series analysis for weather and climate applications:

- **satflow**: Optical flow models for predicting future satellite images
- **ESA Superresolution Forecasting**: Air pollution forecasting using Sentinel-5p data
- **Wildfire Forecasting**: Daily wildfire danger prediction using ConvLSTM
- **Hurricane-Net**: Deep learning framework for Atlantic hurricane trajectory and intensity forecasting

### Land Use Classification

Time series approaches have been successfully applied to land use and land cover classification:

- **DeepSatModels**: Vision Transformers for Satellite Image Time Series
- **Time Series for LULC**: Using 1D convolutions for Land Use/Land Cover mapping
- **STENN-pytorch**: Spatio-temporal Encoding Neural Network for semantic segmentation

### Crop Monitoring

Time series analysis is particularly valuable for crop monitoring, including:

- **CNN-RNN based models**: Identifying correlations between optical and SAR data
- **Deep Learning for Cloud Gap-Filling**: Exporting dense NDVI time-series

Sources: [README.md:2238-2239](), [README.md:2246-2247](), [README.md:2258-2259](), [README.md:2270-2271](), [README.md:2265-2268]()

## Architecture Deep Dive: Temporal Models for Satellite Imagery

```mermaid
graph TD
    subgraph "Satellite Time Series Processing Pipeline"
        A["Input: Time Series\nSatellite Images"] --> B["Preprocessing"]
        B --> C["Feature Extraction"]
        C --> D["Temporal Modeling"]
        D --> E["Task-Specific Layers"]
        E --> F["Output: Prediction"]
        
        subgraph "Preprocessing"
            B1["Cloud Filtering"]
            B2["Normalization"]
            B3["Co-registration"]
            B4["Gap Filling"]
        end
        
        subgraph "Feature Extraction"
            C1["CNN Backbone"]
            C2["Patch Embedding"]
            C3["Spectral Encoding"]
        end
        
        subgraph "Temporal Modeling"
            D1["LSTM/GRU"]
            D2["Self-Attention"]
            D3["Temporal Convolution"]
        end
        
        subgraph "Task-Specific Layers"
            E1["Classification Head"]
            E2["Regression Head"]
            E3["Segmentation Decoder"]
        end
    end
```

Modern architectures for satellite time series typically follow this general structure:

1. **Preprocessing**: Addressing clouds, normalization, and alignment issues
2. **Feature Extraction**: Using CNNs or transformers to extract spatial and spectral features
3. **Temporal Modeling**: Capturing temporal dependencies through recurrent networks or attention mechanisms
4. **Task-Specific Outputs**: Specialized layers for classification, regression, or segmentation tasks

Sources: [README.md:2236-2237](), [README.md:2242-2243](), [README.md:2277-2282]()

## Integration with Other Components

Time series analysis is frequently integrated with other remote sensing techniques to enhance capabilities:

```mermaid
flowchart TD
    A["Time Series Analysis"] <--> B["Change Detection"]
    A <--> C["Cloud Detection & Removal"]
    A <--> D["Crop Classification"]
    A <--> E["Yield Forecasting"]
    
    B --> B1["Long-term Monitoring"]
    
    C --> C1["Gap Filling"]
    C --> C2["Temporal Consistency"]
    
    D --> D1["Phenology-based Classification"]
    
    E --> E1["Growth Pattern Modeling"]
    E --> E2["Seasonal Forecasts"]
```

Key integrations include:

- **Change Detection**: Time series enhances change detection by providing context and reducing false positives
- **Cloud Detection**: Temporal patterns help identify and remove cloud effects
- **Crop Classification**: Phenological patterns throughout the growing season improve accuracy
- **Yield Forecasting**: Historical patterns enable prediction of future crop conditions

Sources: [README.md:2169-2170](), [README.md:2248-2252](), [README.md:2266-2269]()

## Best Practices and Considerations

When implementing time series analysis for satellite imagery, consider the following:

1. **Data Preprocessing**:
   - Ensure consistent georeferencing across time series
   - Apply cloud masking or use cloud-resistant indices
   - Handle missing data through interpolation or specialized models

2. **Model Selection**:
   - Consider the temporal resolution of your data
   - Balance model complexity with available computational resources
   - Evaluate the trade-off between spatial and temporal modeling capacity

3. **Validation**:
   - Use appropriate temporal cross-validation techniques
   - Consider seasonality when splitting training/validation data
   - Evaluate against simple baselines (e.g., persistence models)

4. **Deployment Considerations**:
   - Memory requirements for storing temporal features
   - Computational efficiency for real-time applications
   - Handling new incoming data in operational systems

Sources: [README.md:2262-2264](), [README.md:2272-2275]()

## Conclusion

Time series analysis is a powerful approach for extracting insights from multi-temporal satellite imagery. By capturing the dynamic nature of Earth's surface, it enables more accurate classification, prediction, and monitoring than single-date imagery analysis. The field continues to evolve rapidly with advances in deep learning architectures specifically designed for spatiotemporal data.

For more detailed information on specific applications, see:
- [Crop Classification](#2.8)
- [Crop Yield & Vegetation Forecasting](#2.9)
- [Change Detection](#2.6)

---

# Page: Crop Classification

# Crop Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

Crop classification is a specialized application of remote sensing image classification focused on identifying and mapping different types of crops and agricultural land from satellite imagery. This page details the techniques, methodologies, and implementations used for crop classification tasks, which are critical for agricultural monitoring, food security assessment, and sustainable farming practices. For broader image classification techniques, see [Classification](#2.1), and for crop yield prediction, see [Crop Yield & Vegetation Forecasting](#2.9).

## Introduction to Crop Classification

Crop classification involves the identification and mapping of different crop types using satellite imagery. It's a fundamental task in agricultural remote sensing that enables large-scale monitoring of agricultural activities, crop health assessment, and production forecasting. The classification can be performed using single-date imagery, but multi-temporal approaches that leverage the distinct phenological cycles of different crops typically provide superior results.

Sources:
- [README.md:2627-2628]()
- [README.md:2629-2631]()

## Methods and Approaches

```mermaid
flowchart TD
    A["Input Data"] --> B["Pre-processing"]
    B --> C["Feature Extraction"]
    C --> D["Classification Model"]
    D --> E["Post-processing"]
    E --> F["Crop Map"]
    
    subgraph "Data Sources"
        A --> A1["Optical\nSentinel-2, Landsat"]
        A --> A2["SAR\nSentinel-1"]
        A --> A3["Time Series Data"]
    end
    
    subgraph "Classification Methods"
        D --> D1["Classical ML\nRandom Forest, SVM"]
        D --> D2["Deep Learning\nCNNs, RNNs, Transformers"]
        D --> D3["Time Series Models\nLSTM, 1D-CNN"]
    end
```

**Diagram: Crop Classification Workflow**

Crop classification approaches can be broadly categorized into:

1. **Traditional Machine Learning Methods**: 
   - Clustering algorithms applied to spectral bands
   - Support Vector Machines (SVM)
   - Random Forests
   - Decision Trees

2. **Deep Learning Approaches**:
   - Convolutional Neural Networks (CNNs)
   - Recurrent Neural Networks (RNNs) like LSTM for temporal data
   - Transformers and attention mechanisms for time series
   - Self-supervised and contrastive learning approaches

3. **Time Series Analysis**:
   - Leveraging multi-temporal satellite data to capture crop phenology
   - Using temporal features to distinguish between crops with similar spectral signatures
   - Addressing challenges like cloud cover through time series

Sources:
- [README.md:2630-2636]()
- [README.md:2667-2673]()
- [README.md:2674-2675]()

## Key Implementations and Projects

### Deep Learning for Crop Classification

Multiple architectures have been implemented for crop classification tasks:

| Approach | Description | Key Features |
|----------|-------------|--------------|
| LSTM-based | Detects crops from time series data | Handles temporal changes in crop appearance |
| U-Net variants | Semantic segmentation of crop fields | Detailed field boundary delineation |
| CNN + Attention | Combines spatial and spectral features | Better handling of mixed pixels |
| Transformers | Process time series satellite data | Captures long-range dependencies |

Notable implementations include:

1. **kenya-crop-mask**: Uses LSTM classifier to identify crop pixels from non-crop pixels using time series data from Google Earth Engine.

2. **crop-type-classification**: Integrates Sentinel-1 (SAR) and Sentinel-2 (optical) data with a U-Net + LSTM architecture for improved accuracy.

3. **SemSegBuildings**: Fast.ai-based semantic segmentation approach adapted for agricultural fields.

4. **DeepCropMapping**: Multi-temporal deep learning approach with improved spatial generalizability for dynamic corn and soybean mapping.

5. **Radiant Earth Spot the Crop Challenge**: Winning solutions for crop classification using Sentinel-2 multispectral time series data.

Sources:
- [README.md:2640-2643]()
- [README.md:2644-2646]()
- [README.md:2674-2675]()
- [README.md:2332-2339]()
- [README.md:2422-2423]()

### Multi-Sensor Approaches

```mermaid
graph TD
    S1["Sentinel-1\nSAR Data"] --> FE1["Feature\nExtraction"]
    S2["Sentinel-2\nOptical Data"] --> FE2["Feature\nExtraction"]
    TS["Time Series\nAcquisition"] --> FP["Feature\nProcessing"]
    
    FE1 --> FM["Feature\nMerging"]
    FE2 --> FM
    FP --> FM
    
    FM --> ML["Model\nLearning"]
    ML --> CM["Classification\nModel"]
    CM --> PM["Prediction\nMask"]
    
    PM --> EV["Evaluation\nMetrics"]
    PM --> CP["Crop\nProduction\nEstimates"]
```

**Diagram: Multi-Sensor Crop Classification System**

Combining multiple data sources has proven effective for crop classification:

1. **Optical + SAR Integration**:
   - Optical data (Sentinel-2, Landsat) provides spectral information
   - SAR data (Sentinel-1) offers all-weather monitoring capability
   - Integration improves classification accuracy, especially in cloudy regions

2. **U-netR**: Demonstrates advantages of combining Sentinel-1 and Sentinel-2 imagery for crop classification, showing significant improvement over single-sensor approaches.

3. **Multi-temporal Analysis**:
   - Captures different growth stages of crops
   - Improves discrimination between crops with similar spectral signatures at single time points
   - Handles seasonal variations and crop rotation patterns

Sources:
- [README.md:2644-2646]()
- [README.md:2206-2207]()
- [README.md:2331-2339]()

## Datasets and Resources

Common datasets used for crop classification include:

1. **Sen4AgriNet**: A comprehensive dataset for agricultural monitoring with Sentinel data.

2. **Radiant Earth Spot the Crop Dataset**: Time series of Sentinel-2 multispectral data for classifying crops in South Africa's Western Cape.

3. **EuroSAT**: Contains 10 classes including various agricultural land types.

4. **Sentinel-1 & Sentinel-2 Fusion Datasets**: Combined SAR and optical data for robust crop classification.

5. **AI4Boundaries**: Dataset facilitating the download of field boundary data, useful for crop classification within field boundaries.

Sources:
- [README.md:2369-2370]()
- [README.md:2422-2424]()
- [README.md:2433-2434]()

## Challenges and Future Directions

Crop classification faces several challenges:

1. **Small and Fragmented Fields**: Difficulty in classifying small agricultural plots with limited spatial resolution.

2. **Spectral Similarity**: Many crop types have similar spectral signatures, requiring temporal information for differentiation.

3. **Cloud Cover**: Frequent cloud cover in agricultural regions limits optical data availability.

4. **Intra-Class Variability**: Same crop types can appear different due to farming practices, soil conditions, and growth stages.

5. **Data Scarcity**: Limited labeled data for many regions and crop types, especially in developing countries.

Future directions include:

1. **Self-Supervised Learning**: Leveraging unlabeled satellite data for pre-training before fine-tuning on limited labeled crop data.

2. **Foundation Models**: Adapting large vision models (LVMs) for crop classification tasks.

3. **Multi-Modal Integration**: Better fusion of optical, SAR, and meteorological data for robust classification.

4. **Explainable AI**: Developing interpretable models to understand classification decisions for agricultural applications.

Sources:
- [README.md:2674-2681]()
- [README.md:2682-2684]()
- [README.md:34-35]()

## Integration with Other Systems

Crop classification serves as a foundation for several other agricultural applications:

```mermaid
graph TD
    CC["Crop Classification"] --> CD["Change Detection"]
    CC --> CY["Crop Yield Forecasting"]
    CC --> LU["Land Use Monitoring"]
    CC --> CM["Crop Management"]
    
    subgraph "Input Sources"
        S1["Sentinel-1"] --> CC
        S2["Sentinel-2"] --> CC
        L8["Landsat"] --> CC
        TS["Time Series Data"] --> CC
    end
    
    subgraph "Applications"
        CD --> D1["Deforestation"]
        CD --> D2["Agricultural Expansion"]
        CY --> Y1["Food Security"]
        CY --> Y2["Market Planning"]
        LU --> L1["Policy Compliance"]
        LU --> L2["Subsidy Verification"]
        CM --> M1["Precision Agriculture"]
        CM --> M2["Resource Optimization"]
    end
```

**Diagram: Crop Classification in the Agricultural Remote Sensing Ecosystem**

The outputs of crop classification systems feed into:

1. **Crop Yield Forecasting**: Using crop type maps as a foundation for yield prediction models.

2. **Change Detection**: Monitoring changes in agricultural land use over time.

3. **Agricultural Policy Compliance**: Verifying adherence to farming regulations and subsidy requirements.

4. **Precision Agriculture**: Enabling targeted interventions based on crop-specific needs.

Sources:
- [README.md:2173-2186]()
- [README.md:28-29]()
- [README.md:2268-2269]()

## Implementations and Results

Several notable crop classification implementations have demonstrated promising results:

1. **LightCDNet**: A lightweight change detection network adapted for crop classification with high accuracy and efficiency.

2. **farm-pin-crop-detection-challenge**: Uses eo-learn and fastai to identify crops from multi-spectral remote sensing data.

3. **Crop-Classification**: Multi-temporal satellite image classification approach for crop identification.

4. **Sen4AgriNet Models**: Various experiments on the Sen4AgriNet dataset showing state-of-the-art performance for crop classification.

5. **Multi-scale Filtering Building Index**: Technique adapted for crop field delineation to improve classification accuracy.

Performance metrics typically include:

- Overall accuracy (OA)
- Precision, recall, and F1 score per crop class
- Intersection over Union (IoU) for segmentation approaches
- Confusion matrices to identify commonly misclassified crops

Sources:
- [README.md:2139-2140]()
- [README.md:2324-2325]()
- [README.md:2330-2331]()
- [README.md:2369-2370]()

## Conclusion

Crop classification represents a specialized yet critical application of remote sensing image classification. By leveraging advances in machine learning, deep learning, and time series analysis, modern crop classification systems can accurately map agricultural landscapes, monitor crop health, and support food security initiatives. The integration of multiple data sources, particularly the combination of optical and SAR imagery, along with temporal information, continues to drive improvements in classification accuracy and robustness.

As satellite data becomes more accessible and machine learning techniques evolve, crop classification systems will play an increasingly important role in sustainable agriculture, climate change adaptation, and global food security monitoring.

---

# Page: Crop Yield & Vegetation Forecasting

# Crop Yield & Vegetation Forecasting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an overview of deep learning techniques for predicting crop yields and forecasting vegetation patterns using satellite imagery. It covers methods for estimating agricultural productivity, forecasting vegetation growth, monitoring forest canopy heights, and related vegetation assessment techniques. For crop classification techniques, see [Crop Classification](#2.8).

## Overview

Crop yield and vegetation forecasting involves using satellite imagery time series and environmental data to predict future vegetation states, crop production, and forest metrics. These techniques have critical applications in food security planning, agricultural management, and environmental monitoring.

```mermaid
flowchart TD
    A["Satellite Data Collection"] --> B["Preprocessing"]
    B --> C["Feature Extraction"]
    C --> D["Modeling"]
    D --> E["Yield/Vegetation Prediction"]
    
    B1["Temporal Series\nCollection"] --> C
    B2["Climate Data\nIntegration"] --> C
    
    D --> D1["Crop Yield\nEstimation"]
    D --> D2["Vegetation Health\nPrediction"]
    D --> D3["Canopy Height\nRegression"]
    D --> D4["Biomass\nEstimation"]
```

Sources: [README.md:1729-1748]()

## Key Data Sources

Satellite imagery used for crop yield and vegetation forecasting typically comes from multispectral and synthetic aperture radar (SAR) sources. The most commonly used datasets include:

| Satellite | Resolution | Key Bands | Common Applications |
|-----------|------------|-----------|---------------------|
| Sentinel-2 | 10-60m | RGB, NIR, Red Edge | Crop monitoring, NDVI calculation |
| Landsat-8/9 | 15-30m | RGB, NIR, SWIR | Long-term vegetation analysis |
| MODIS | 250-1000m | Various | Regional/global vegetation monitoring |
| Sentinel-1 | 5-40m | C-band SAR | All-weather crop monitoring |
| Planet | 3-5m | RGB, NIR | High-resolution crop monitoring |

Sources: [README.md:1729-1730](), [README.md:1740-1748]()

## Technical Approaches

```mermaid
graph TD
    A["Crop Yield & Vegetation Forecasting"] --> B["CNN-Based Approaches"]
    A --> C["Time Series Models"]
    A --> D["Regression Methods"]
    A --> E["Fusion Approaches"]
    
    B --> B1["Feature Extraction\nfrom Satellite Imagery"]
    B --> B2["Transfer Learning\nfor Vegetation Detection"]
    
    C --> C1["LSTM/RNN for\nTemporal Patterns"]
    C --> C2["Transformer-Based\nTime Series Analysis"]
    
    D --> D1["Gaussian Process\nRegression"]
    D --> D2["Random Forest\nRegression"]
    D --> D3["Deep Ensemble\nRegression"]
    
    E --> E1["Optical+SAR\nData Fusion"]
    E --> E2["Climate+Imagery\nMultimodal Models"]
```

Sources: [README.md:1729-1748]()

### Canopy Height Estimation

Several advanced methods have been developed to estimate tree canopy heights using satellite imagery:

1. **GEDI-BDL**: Uses deep ensembles for global canopy height regression and uncertainty estimation from GEDI LIDAR waveforms.

2. **Global-Canopy-Height-Map**: Implements methods for estimating canopy height at scale, featured in ICML 2024.

3. **HighResCanopyHeight**: Employs self-supervised vision transformers and convolutional decoders trained on aerial LIDAR to generate very high-resolution canopy height maps from RGB imagery.

4. **A global high-resolution canopy height model**: Provides worldwide canopy height measurements using consistent methodology.

Sources: [README.md:1731-1733](), [README.md:1735-1736](), [README.md:1420-1421]()

### Crop Yield Prediction Models

Crop yield prediction combines satellite imagery with weather data and historical yields through various machine learning approaches:

```mermaid
graph TD
    A["Input Data"] --> A1["Satellite Imagery"]
    A --> A2["Weather Data"]
    A --> A3["Historical Yield"]
    A --> A4["Soil Properties"]
    
    A1 --> B["Feature Engineering"]
    A2 --> B
    A3 --> B
    A4 --> B
    
    B --> C["Model Selection"]
    
    C --> C1["CNN-Based\nRegression"]
    C --> C2["LSTM/RNN\nSequence Models"]
    C --> C3["Random Forest\nRegression"]
    C --> C4["Deep Ensemble\nMethods"]
    
    C1 --> D["Yield Prediction"]
    C2 --> D
    C3 --> D
    C4 --> D
    
    D --> E["Validation"]
    E --> F["Deployment"]
```

Notable implementations include:

1. **Kenya-crop-mask**: Applies LSTM classifiers to identify crop pixels and multispectral forecasting to provide 12-month time series predictions from partial inputs. Data is sourced from Google Earth Engine with PyTorch Lightning for training.

2. **Crop-mask**: Implements an end-to-end workflow for high-resolution cropland mapping using Google Earth Engine and LSTM models.

Sources: [README.md:312-313](), [README.md:334-335](), [README.md:368-370]()

### Biomass Estimation

Accurately estimating biomass is crucial for understanding carbon sequestration and ecosystem health. Key projects include:

1. **BioMassters_baseline**: A PyTorch Lightning-based UNet implementation for the BioMassters challenge (biomass estimation).

2. **Top BioMassters solutions**: Several winning solutions demonstrate advanced approaches for biomass estimation.

3. **Biomass-estimation**: Azavea's implementation applied to Sentinel-1 and Sentinel-2 imagery.

Sources: [README.md:390-392](), [README.md:394-398]()

## Advanced Vegetation Monitoring Systems

### Time Series Approaches

Time series analysis is particularly important for vegetation forecasting as it captures seasonal patterns and gradual changes:

```mermaid
flowchart LR
    A["Satellite Time Series"] --> B["Temporal Feature\nExtraction"]
    B --> C["Sequential Models"]
    C --> D["Future State\nPrediction"]
    
    C1["LSTM Networks"] --> C
    C2["Transformer\nArchitectures"] --> C
    C3["ConvLSTM\nNetworks"] --> C
    
    E["Climate Variables"] --> B
    F["Vegetation Indices\n(NDVI, EVI)"] --> B
    
    D --> G["Yield Forecasts"]
    D --> H["Growth Predictions"]
    D --> I["Change Detection"]
```

Sources: [README.md:2232-2243](), [README.md:2252-2257](), [README.md:313-315]()

### Specialized Applications

Several specialized systems have been developed for particular applications:

1. **DengueNet**: Uses spatiotemporal satellite imagery for dengue prediction in resource-limited countries.

2. **Crop Type Classification with Multi-temporal Deep Learning**: Implements LSTM classifier to classify pixels as containing crops or not.

3. **SummerCrop_Deeplearning**: A transferable learning classification model for carbon sequestration estimation in cropland ecosystems.

Sources: [README.md:1745-1746](), [README.md:312-313](), [README.md:375-376]()

## Challenges and Considerations

### Technical Challenges

1. **Spatial Resolution Limitations**: Many satellite platforms lack the spatial resolution needed for precise field-level yield forecasting.

2. **Cloud Coverage**: Optical imagery is often affected by cloud cover, requiring sophisticated gap-filling techniques.

3. **Ground Truth Data Scarcity**: Limited availability of accurate ground-truth yield data for training and validation.

4. **Model Transferability**: Models trained in one geographic region often perform poorly when applied to different regions due to variations in soil, climate, and agricultural practices.

### Emerging Solutions

1. **Multi-sensor Fusion**: Combining optical and SAR data to overcome limitations of individual sensors.

2. **Transfer Learning**: Adapting pre-trained models to new regions with limited training data.

3. **Uncertainty Quantification**: Implementing ensemble methods for better estimation of prediction uncertainty.

4. **Self-supervised Learning**: Utilizing unlabeled data to improve model performance when labeled data is scarce.

Sources: [README.md:1731-1736](), [README.md:2242-2250]()

## Future Directions

The field of crop yield and vegetation forecasting is rapidly evolving with several promising research directions:

1. **Foundation Models for Agriculture**: Adapting vision-language foundation models to improve prediction accuracy with limited training data.

2. **Global Scale Models**: Developing models that can predict yield across diverse agricultural systems worldwide.

3. **Early-Season Forecasting**: Improving methods to predict yields earlier in the growing season.

4. **Integration with Climate Models**: Combining crop models with climate predictions to assess future productivity under changing conditions.

5. **Higher Resolution Analysis**: Leveraging commercial high-resolution imagery for field-level and sub-field yield variation prediction.

Sources: [README.md:1731-1748](), [README.md:2257-2282]()

## Conclusion

Crop yield and vegetation forecasting using satellite imagery represents a rapidly evolving field with significant practical applications. Deep learning approaches have demonstrated promising results, particularly when combining temporal data with multiple data sources. As models improve and more high-quality training data becomes available, these systems will play an increasingly important role in agricultural planning, food security, and environmental management.

---

# Page: Wealth & Economic Activity

# Wealth & Economic Activity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers deep learning techniques for estimating wealth and economic activity from satellite imagery. These methods enable researchers and organizations to measure, monitor, and predict economic indicators at various scales without relying solely on traditional survey-based approaches. This page focuses on technical approaches for extracting economic signals from remote sensing data, including nighttime lights analysis, infrastructure detection, and development index prediction.

For related topics on crop yield estimation, see [Crop Yield & Vegetation Forecasting](#2.9).

Sources: [README.md:28-29]()

## Overview of Wealth & Economic Estimation from Satellite Imagery

Satellite imagery provides valuable indicators of economic activity and wealth that can be extracted using deep learning techniques. These methods typically follow one of several approaches illustrated below:

```mermaid
flowchart TD
    A["Satellite Imagery"] --> B["Feature Extraction"]
    B --> C1["Direct Economic Indicator Prediction"]
    B --> C2["Proxy Detection & Quantification"]
    B --> C3["Change Detection Over Time"]
    
    C1 --> D1["GDP/Income Estimation"]
    C1 --> D2["Poverty Mapping"]
    C1 --> D3["Wealth Index Prediction"]
    
    C2 --> E1["Night Light Intensity"]
    C2 --> E2["Infrastructure Density"]
    C2 --> E3["Building Quality Assessment"]
    
    C3 --> F1["Development Tracking"]
    C3 --> F2["Economic Growth/Decline"]
    C3 --> F3["Asset Accumulation"]
    
    subgraph "Applications"
        G1["Policy Planning"]
        G2["Resource Allocation"]
        G3["Crisis Response"]
        G4["Market Analysis"]
    end
    
    D1 --> G1
    D2 --> G2
    D3 --> G3
    E1 --> G1
    E2 --> G4
    F1 --> G2
```

Sources: [README.md:12-36]()

## Key Approaches and Methodologies

### Nighttime Lights Analysis

Nighttime light imagery from satellites has been established as a reliable proxy for economic activity. Deep learning enhances traditional methods by addressing issues such as:

1. Light saturation in urban areas
2. Blooming effects
3. Distinguishing between different sources of light (residential, industrial, etc.)

```mermaid
flowchart LR
    A["Nighttime Light Imagery"] --> B["Preprocessing"]
    B --> C["Deep Learning Model"]
    
    C --> D1["CNN-based Feature Extraction"]
    C --> D2["Image-to-Image Translation"]
    C --> D3["Time Series Analysis"]
    
    D1 --> E1["Economic Activity Prediction"]
    D2 --> E2["Daytime-to-Nighttime Translation"]
    D3 --> E3["Growth Pattern Detection"]
    
    E1 --> F["Economic Indicators"]
    E2 --> F
    E3 --> F
```

Sources: [README.md:1724-1749]()

### Infrastructure and Asset Detection

This approach identifies and quantifies human-built structures and assets as indicators of economic development and wealth.

```mermaid
flowchart TD
    A["High-Resolution Satellite Imagery"] --> B["Object Detection/Segmentation"]
    
    B --> C1["Building Detection"]
    B --> C2["Road Network Extraction"]
    B --> C3["Vehicle Detection"]
    B --> C4["Industrial Facility Detection"]
    
    C1 --> D1["Building Density"]
    C1 --> D2["Building Quality/Size"]
    C2 --> D3["Road Network Complexity"]
    C3 --> D4["Vehicle Density/Type"]
    C4 --> D5["Industrial Activity"]
    
    D1 --> E["Wealth/Development Index"]
    D2 --> E
    D3 --> E
    D4 --> E
    D5 --> E
```

Sources: [README.md:1366-1409](), [README.md:701-876]()

### Transfer Learning for Economic Variable Prediction

Many successful approaches use transfer learning techniques to adapt pre-trained models to the task of economic prediction.

```mermaid
flowchart LR
    A["Pre-trained CNN\n(ResNet, VGG, etc.)"] --> B["Feature Extraction"]
    A --> C["Fine-tuning"]
    
    B --> D1["Feature Vector"]
    C --> D2["Specialized Model"]
    
    D1 --> E1["Regression Model"]
    D2 --> E2["Fine-tuned Prediction"]
    
    E1 --> F["Economic Variable Prediction"]
    E2 --> F
```

Sources: [README.md:37-46](), [README.md:1726-1749]()

## Technical Implementation Considerations

### Data Sources and Preparation

Economic assessment from satellite imagery requires careful selection and preparation of data:

| Data Type | Typical Resolution | Common Sources | Preprocessing Requirements |
|-----------|-------------------|----------------|----------------------------|
| Optical (RGB) | 0.3-10m | DigitalGlobe, Planet, Sentinel-2 | Atmospheric correction, Cloud removal |
| Nighttime Lights | 500m-1km | VIIRS, DMSP-OLS | Calibration, Outlier removal |
| Synthetic Aperture Radar (SAR) | 1-10m | Sentinel-1 | Speckle filtering, Terrain correction |
| Multi-temporal | Varies | Multiple satellites | Temporal alignment, Change detection preparation |

### Model Architectures

Different model architectures are suited to different aspects of economic estimation:

```mermaid
graph TD
    A["Input: Satellite Imagery"] --> B["Model Selection"]
    
    B --> C1["CNN for Feature Extraction"]
    B --> C2["Siamese Networks for Comparison"]
    B --> C3["Segmentation Models\nfor Infrastructure"]
    B --> C4["Time Series Models\nfor Temporal Analysis"]
    
    C1 --> D1["ResNet/VGG/EfficientNet"]
    C2 --> D2["Urban vs. Rural Comparison"]
    C3 --> D3["U-Net/DeepLab"]
    C4 --> D4["LSTM/Temporal CNN"]
    
    D1 --> E["Regression/Classification Output"]
    D2 --> E
    D3 --> E
    D4 --> E
    
    E --> F["Economic Indicators"]
```

Sources: [README.md:37-204](), [README.md:1726-1749]()

### Feature Engineering

Effective wealth estimation often requires engineered features that capture economic indicators:

1. **Density-based features**: Building density, road network density
2. **Texture features**: Urban morphology, development patterns
3. **Spectral indices**: Modified for human-made structures
4. **Temporal features**: Changes in infrastructure over time

Sources: [README.md:1726-1749](), [README.md:605-644]()

## Major Approaches and Techniques

### Deep Learning for Poverty Mapping

Several techniques have been developed specifically for poverty mapping from satellite imagery:

```mermaid
flowchart TD
    A["Satellite Imagery"] --> B["Deep Learning Approach"]
    
    B --> C1["Transfer Learning with\nNighttime Light Prediction"]
    B --> C2["Direct Asset Detection"]
    B --> C3["Multi-modal Fusion"]
    
    C1 --> D1["Feature Transfer"]
    C2 --> D2["Asset Counting\nand Classification"]
    C3 --> D3["Integration with\nSupplementary Data"]
    
    D1 --> E["Poverty/Wealth Index"]
    D2 --> E
    D3 --> E
```

The most commonly used technique involves using nighttime lights as a proxy training signal, where models first learn to predict nighttime light intensity from daytime imagery, then transfer this knowledge to predict economic variables.

Sources: [README.md:1726-1749]()

### Limitations and Challenges

When implementing wealth and economic activity estimation systems, several technical challenges must be considered:

1. **Data availability**: High-resolution imagery may be limited for certain regions
2. **Ground truth scarcity**: Economic data for training and validation can be sparse
3. **Temporal misalignment**: Mismatch between satellite imagery and economic surveys
4. **Regional variability**: Models trained in one geographic context may not transfer to others
5. **Urban-rural differences**: Different indicators are relevant in different settlement types

To address these challenges, techniques such as semi-supervised learning, domain adaptation, and multi-task learning are often employed.

Sources: [README.md:14-16](), [README.md:1726-1749]()

## Specific Applications

### GDP and Economic Activity Estimation

```mermaid
flowchart TD
    A["High-Resolution\nSatellite Imagery"] --> B["Feature Extraction"]
    A --> G["Nighttime Lights"]
    
    G --> H["Light Intensity Analysis"]
    
    B --> C1["Urban Features"]
    B --> C2["Transportation Networks"]
    B --> C3["Industrial Activity"]
    
    H --> D["Economic Activity Proxy"]
    C1 --> D
    C2 --> D
    C3 --> D
    
    D --> E["GDP Estimation"]
    E --> F1["National-level GDP"]
    E --> F2["Sub-national GDP"]
    E --> F3["GDP Growth Prediction"]
```

This application focuses on estimating GDP and economic activity at various administrative levels using a combination of visual features from daytime imagery and nighttime light intensity.

Sources: [README.md:1726-1749]()

### Socioeconomic Index Prediction

Deep learning models can predict various socioeconomic indices directly from satellite imagery:

| Index Type | Typical Features Used | Model Approaches | Output Resolution |
|------------|----------------------|------------------|-------------------|
| Asset Wealth Index | Building types, vehicles, infrastructure | CNN regression | Census unit / Grid cell |
| Consumption Expenditure | Building density, road quality, urban morphology | Transfer learning | Village / District |
| Multidimensional Poverty | Multiple infrastructure classes, texture features | Ensemble methods | Regional / National |
| Development Index | Time series infrastructure changes | LSTM / RNN | Grid cell / Administrative region |

Sources: [README.md:1726-1749]()

### Urban Development Monitoring

```mermaid
flowchart LR
    A["Multi-temporal\nSatellite Imagery"] --> B["Change Detection"]
    
    B --> C1["Building Construction"]
    B --> C2["Road Development"]
    B --> C3["Infrastructure Expansion"]
    
    C1 --> D["Urban Development Rate"]
    C2 --> D
    C3 --> D
    
    D --> E1["Economic Growth Indicators"]
    D --> E2["Urban Planning Applications"]
```

This application tracks urban development as a proxy for economic growth, using change detection techniques to identify new construction, infrastructure development, and urban expansion.

Sources: [README.md:1898-2212]()

## Implementation Examples

### DeepSolar: Solar Panel Detection for Economic Analysis

The DeepSolar project demonstrates how specific infrastructure detection can provide economic insights. By detecting solar panels in satellite imagery, researchers can analyze adoption patterns related to wealth and policy factors.

```mermaid
flowchart TD
    A["Satellite RGB Imagery"] --> B["CNN Classifier/Detector"]
    B --> C["Solar Panel Detection"]
    C --> D1["Panel Count/Density"]
    C --> D2["Panel Size/Capacity"]
    
    D1 --> E["Economic Analysis"]
    D2 --> E
    
    E --> F1["Wealth Correlation"]
    E --> F2["Policy Effectiveness"]
    E --> F3["Socioeconomic Factors"]
```

Sources: [README.md:876-927]()

### Nighttime Lights-Based Economic Indices

This implementation approach uses CNN models to extract features from daytime satellite imagery and predict nighttime light intensity, which serves as a proxy for economic activity:

```mermaid
flowchart LR
    A["Daytime Satellite Imagery"] --> B["CNN Encoder"]
    B --> C["Feature Extraction"]
    C --> D["Regression Head"]
    D --> E["Nighttime Light Prediction"]
    E --> F["Economic Index Calculation"]
    
    G["Ground Truth Economic Data\n(Limited Samples)"] --> H["Transfer Learning Fine-tuning"]
    H --> D
```

Sources: [README.md:1726-1749]()

## Evaluation Metrics

When evaluating models for wealth and economic activity estimation, several metrics are commonly used:

| Metric | Description | Application |
|--------|-------------|-------------|
| R² | Coefficient of determination | Continuous economic variables |
| RMSE | Root Mean Square Error | Wealth index prediction |
| MAE | Mean Absolute Error | GDP estimation |
| Correlation | Pearson/Spearman correlation | Relationship with ground truth |
| Precision-Recall | For classification tasks | Binary development indicators |
| Classification Accuracy | For categorical variables | Economic development classes |

Sources: [README.md:1726-1749]()

## Summary and Best Practices

When implementing wealth and economic activity estimation using satellite imagery and deep learning, consider these best practices:

1. **Combine multiple data sources**: Integrate optical, radar, and nighttime lights data
2. **Validate with ground truth**: Where available, use survey data for calibration
3. **Consider regional differences**: Train region-specific models or use domain adaptation
4. **Temporal consistency**: Use consistent imagery acquisition times for time series analysis
5. **Resolution matching**: Ensure spatial resolution is appropriate for the economic indicators being measured
6. **Ethical considerations**: Be mindful of privacy and potential biases in model predictions

Sources: [README.md:1726-1749](), [README.md:12-36]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/logo.png](images/logo.png)
- [images/merced.png](images/merced.png)
- [images/object-detection.png](images/object-detection.png)
- [images/segmentation.png](images/segmentation.png)

</details>



This page provides a technical overview of the organization and file structure of the `satellite-image-deep-learning/techniques` repository. It explains how the repository is organized to facilitate navigation and discovery of deep learning techniques for satellite imagery. For information about how the repository is maintained, see [Repository Maintenance](#4).

## Main Repository Components

The repository follows a simple structure with three primary components:

```mermaid
graph TD
    A["satellite-image-deep-learning/techniques"] --> B["Documentation"]
    A --> C["Images"]
    A --> D["Configuration"]
    
    B --> B1["README.md"]
    B --> B2["CITATION.cff"]
    
    C --> C1["Task Illustrations"]
    C --> C2["Branding"]
    
    D --> D1["GitHub Workflows"]
    D --> D2["Repository Configuration"]
    
    C1 --> C11["classification.png"]
    C1 --> C12["segmentation.png"]
    C1 --> C13["object-detection.png"]
    C1 --> C14["merced.png"]
    
    C2 --> C21["logo.png"]
    C2 --> C22["sponsor-logo.png"]
    
    D1 --> D11["action.yml"]
    D1 --> D12[".mlc_config.json"]
    
    D2 --> D21[".gitignore"]
    D2 --> D22["LICENSE"]
```

Sources: [README.md:1-44]()

## README.md as the Central Hub

The repository is organized with `README.md` serving as the primary entry point and knowledge hub. This file contains structured information about various deep learning techniques applicable to satellite and aerial imagery.

```mermaid
graph TD
    A["README.md"] --> B["Repository Header (lines 1-11)"]
    A --> C["Introduction (lines 12-16)"]
    A --> D["Techniques TOC (lines 18-36)"]
    A --> E["Technique Sections (lines 37+)"]
    
    B --> B1["Repository Title"]
    B --> B2["Logo Reference"]
    B --> B3["Website Link"]
    
    C --> C1["Purpose Statement"]
    C --> C2["Navigation Instructions"]
    
    D --> D1["Classification"]
    D --> D2["Segmentation"]
    D --> D3["Object Detection"]
    D --> D4["Regression"]
    D --> D5["Cloud Detection & Removal"]
    D --> D6["Change Detection"]
    D --> D7["More Techniques..."]
    
    E --> E1["Classification Section"]
    E --> E2["Segmentation Section"]
    E --> E3["Object Detection Section"]
    E --> E4["More Technique Sections..."]
```

The `README.md` file structure includes:
- Repository header with title, logo, and website link
- Introduction explaining the purpose of the repository
- Table of contents with links to technique sections
- Detailed sections for each deep learning technique

Sources: [README.md:1-44]()

## Technique Section Structure

Each deep learning technique section in the README.md follows a consistent structure designed to provide comprehensive information:

```mermaid
graph TD
    A["Technique Section"] --> B["Section Header"]
    A --> C["Illustrative Image"]
    A --> D["Technical Description"]
    A --> E["Resource Links"]
    
    B --> B1["Technique Name"]
    B --> B2["HTML Anchor"]
    
    C --> C1["Image Markup"]
    C --> C2["Caption"]
    
    D --> D1["Explanation"]
    D --> D2["Use Cases"]
    D --> D3["Key Concepts"]
    
    E --> E1["GitHub Repositories"]
    E --> E2["Academic Papers"]
    E --> E3["Tutorials"]
    E --> E4["Tools & Libraries"]
    E --> E5["Datasets"]
```

For example, the Classification section includes:
- A header labeled "Classification"
- An illustrative image (merced.png)
- A technical description of image classification for satellite imagery
- A list of resources including GitHub repositories, papers, tutorials, and tools

Sources: [README.md:37-205](), [images/merced.png]()

## Image Assets

The repository contains various image assets organized by purpose:

| File Path | Purpose | Referenced In |
|-----------|---------|--------------|
| `images/logo.png` | Repository branding | README.md header |
| `images/segmentation.png` | Illustrates semantic segmentation | Segmentation section |
| `images/merced.png` | Shows UC Merced dataset examples | Classification section |
| `images/object-detection.png` | Demonstrates object detection | Object Detection section |

These images enhance the documentation by providing visual examples of the techniques described.

Sources: [images/logo.png:1-10](), [images/segmentation.png:1-50](), [README.md:40-44]()

## Configuration Files

The repository includes several configuration files for maintenance and workflow automation:

| Category | File | Purpose |
|----------|------|---------|
| GitHub Workflows | `action.yml` | Defines GitHub Actions workflows |
| GitHub Workflows | `.mlc_config.json` | Configures the Markdown Link Checker |
| Repository Config | `.gitignore` | Specifies files to ignore in Git |
| Repository Config | `LICENSE` | Contains license information |

Sources: [README.md:1-44]()

## User Information Flow

The following diagram illustrates how users typically interact with the repository:

```mermaid
flowchart LR
    A["User"] -->|"Accesses"| B["README.md"]
    B -->|"Navigates via"| C["Table of Contents"]
    C -->|"Jumps to"| D["Technique Section"]
    D -->|"References"| E["External Resources"]
    
    E -->|"Links to"| F["GitHub Repositories"]
    E -->|"Links to"| G["Research Papers"]
    E -->|"Links to"| H["Tutorials"]
    E -->|"Links to"| I["Datasets"]
    
    J["GitHub Actions"] -->|"Validates"| K["README.md Links"]
    J -->|"Uses"| L[".mlc_config.json"]
    
    D -->|"Contains"| M["Technique Images"]
    M -->|"Stored in"| N["images/ Directory"]
```

The typical user journey involves:
1. Accessing the README.md file
2. Using the table of contents to navigate to a specific technique
3. Reading the technique description and viewing illustrative images
4. Following links to external resources such as GitHub repositories, papers, and tutorials

The GitHub Actions workflow automatically validates links in the README.md to ensure they remain accessible.

Sources: [README.md:1-44]()

## Technical Content Organization

The repository organizes deep learning techniques into distinct categories, facilitating access to specific types of techniques:

```mermaid
graph TD
    A["Deep Learning Techniques"] --> B["Image-level Tasks"]
    A --> C["Pixel-level Tasks"]
    A --> D["Object-level Tasks"]
    A --> E["Time-based Analysis"]
    A --> F["Domain-specific Applications"]
    
    B --> B1["Classification"]
    B --> B2["Regression"]
    
    C --> C1["Segmentation"]
    C --> C2["Cloud Detection/Removal"]
    
    D --> D1["Object Detection"]
    
    E --> E1["Change Detection"]
    E --> E2["Time Series Analysis"]
    
    F --> F1["Crop Classification"]
    F --> F2["Crop Yield Forecasting"]
    F --> F3["Wealth & Economic Activity"]
```

This organization allows users to quickly find techniques relevant to their specific needs, whether they're working on classification, segmentation, object detection, or specialized applications.

Sources: [README.md:18-36]()

The repository's structure is designed to be a comprehensive resource hub, providing organized access to a wide range of deep learning techniques specifically tailored for satellite and aerial imagery applications.

---

# Page: Repository Maintenance

# Repository Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/action.yml](.github/workflows/action.yml)
- [.gitignore](.gitignore)
- [.mlc_config.json](.mlc_config.json)
- [LICENSE](LICENSE)

</details>



## Purpose and Scope

This document details the maintenance procedures and infrastructure for the satellite-image-deep-learning/techniques repository. It explains the automated workflows, configuration files, and processes that ensure repository quality and accessibility. For specific details about the repository structure, see [Repository Structure](#3).

## Overview of Maintenance System

The satellite-image-deep-learning/techniques repository employs several automated maintenance mechanisms to ensure content quality, link validity, and proper version control. These systems work together to maintain the repository's integrity as a reliable resource for deep learning techniques in satellite imagery.

```mermaid
flowchart TD
    A["Repository Maintenance System"] --> B["Automated Maintenance"]
    A --> C["Version Control"]
    A --> D["License Management"]
    
    B --> B1["GitHub Actions Workflows"]
    B1 --> B2["Markdown Link Checker"]
    B2 --> B3[".mlc_config.json"]
    
    C --> C1[".gitignore Configuration"]
    
    D --> D1["Apache License 2.0"]
    
    B2 -.->|"validates"| E["README.md"]
    
    style A stroke-width:2px
    style B stroke-width:1.5px
    style C stroke-width:1.5px
    style D stroke-width:1.5px
```

Sources: [.github/workflows/action.yml](), [.mlc_config.json](), [.gitignore](), [LICENSE]()

## Automated Maintenance

### GitHub Actions Workflow

The repository implements a GitHub Actions workflow to automatically validate Markdown links within the README.md file. This ensures all external references remain accessible, maintaining the quality and usability of the documentation.

```mermaid
flowchart LR
    A["GitHub Event"] -->|"push or PR to master"| B["GitHub Actions Workflow"]
    B -->|"executes"| C["markdown-link-check job"]
    C -->|"runs on"| D["ubuntu-latest"]
    C -->|"uses"| E["gaurav-nelson/github-action-markdown-link-check"]
    E -->|"config file"| F[".mlc_config.json"]
    E -->|"checks"| G["README.md"]
    E -->|"output"| H["Link Validation Results"]
```

The workflow is triggered on:
- Push events to the master branch
- Pull request events targeting the master branch

Sources: [.github/workflows/action.yml:3-9]()

The workflow specification includes:
- Running on Ubuntu latest environment
- Using GitHub's checkout action to access repository contents
- Employing the `gaurav-nelson/github-action-markdown-link-check` action
- Configuring verbose output for detailed reporting
- Using a dedicated configuration file for link checking
- Targeting only the README.md file for validation

Sources: [.github/workflows/action.yml:11-22]()

### Markdown Link Checker Configuration

The Markdown link checker is configured through the `.mlc_config.json` file, which specifies acceptable HTTP status codes when validating links.

```
{
    "aliveStatusCodes": [
        200,   // OK
        403,   // Forbidden
        418,   // I'm a teapot
        429,   // Too Many Requests
        500,   // Internal Server Error
        503,   // Service Unavailable
        999    // Custom status code
    ]
}
```

This configuration allows the link checker to accept various HTTP status codes beyond the standard "200 OK" response, acknowledging that some valid resources might return different codes due to access restrictions or server configurations.

Sources: [.mlc_config.json:1-11]()

## Version Control Configuration

The repository uses a `.gitignore` file to exclude certain files and directories from version control tracking. This ensures that temporary files, build artifacts, and system/IDE-specific files do not clutter the repository.

Key exclusions include:
- Build and debug folders (`bin/`, `bin-debug/`, `bin-release/`, `[Oo]bj/`, `[Bb]in/`)
- Settings folders (`.settings/`)
- Executable files (`.swf`, `.air`, `.ipa`, `.apk`)
- Temporary files (`.ipynb_checkpoints`, `.DS_Store`)
- IDE configuration (`.vscode/settings.json`)

Sources: [.gitignore:1-24]()

## License Management

The repository is licensed under the Apache License 2.0, which governs how users can use, modify, and distribute the content.

```mermaid
flowchart TD
    A["Apache License 2.0"] --> B["Usage Rights"]
    A --> C["Obligations"]
    A --> D["Limitations"]
    
    B --> B1["Reproduce"]
    B --> B2["Prepare Derivative Works"]
    B --> B3["Distribute"]
    B --> B4["Sublicense"]
    
    C --> C1["Include License Copy"]
    C --> C2["State Changes"]
    C --> C3["Retain Notices"]
    
    D --> D1["No Trademark Rights"]
    D --> D2["No Warranty"]
    D --> D3["Limited Liability"]
```

The Apache License 2.0 provides:
- A permissive free software license
- Rights to use, modify, and distribute the work
- Requirements to include the license and copyright notices
- No warranty provisions
- Limitation of liability

For complete details about licensing and how to contribute to the repository, see [License & Contribution Guidelines](#4.2).

Sources: [LICENSE:1-203]()

## Maintenance Workflow Integration

The repository maintenance components integrate with the content management system to ensure ongoing quality and accessibility.

```mermaid
flowchart TD
    A["Repository Content"] --> B["README.md"]
    A --> C["Configuration Files"]
    
    D["Maintenance System"] --> E["GitHub Actions"]
    D --> F["Version Control"]
    D --> G["Licensing"]
    
    E -->|"runs"| H["Markdown Link Checker"]
    H -->|"validates"| B
    H -->|"uses"| I[".mlc_config.json"]
    
    F -->|"configures"| J[".gitignore"]
    
    G -->|"applies"| K["LICENSE"]
    
    C -->|"includes"| I
    C -->|"includes"| J
    C -->|"includes"| K
```

This integrated system ensures:
1. All external links in documentation remain valid
2. Only relevant files are tracked in version control
3. Clear licensing terms are established
4. Automated validation runs on code changes

Sources: [.github/workflows/action.yml](), [.mlc_config.json](), [.gitignore](), [LICENSE]()

## Summary

The repository maintenance system provides a foundation for ensuring the reliability and accessibility of the satellite-image-deep-learning/techniques repository. Through automated workflows, careful configuration, and clear licensing, the maintenance infrastructure supports the repository's primary purpose as a curated resource for deep learning techniques applied to satellite imagery.

---

# Page: Markdown Link Checking

# Markdown Link Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/action.yml](.github/workflows/action.yml)
- [.mlc_config.json](.mlc_config.json)

</details>



## Purpose and Scope

This document details the Markdown Link Checking system implemented in the satellite-image-deep-learning/techniques repository. The system automatically verifies that all external links in the README.md file remain valid and accessible, ensuring the repository maintains high-quality documentation and references. This is a critical maintenance feature as the repository serves primarily as a curated resource hub with numerous external links to papers, repositories, and other resources.

This page covers only the link checking mechanism. For information about other repository maintenance procedures, see [Repository Maintenance](#4), and for contribution guidelines, see [License & Contribution Guidelines](#4.2).

## Overview

The repository employs a GitHub Actions workflow that automatically checks all Markdown links in the README.md file whenever changes are pushed to the master branch or when pull requests targeting the master branch are submitted.

```mermaid
flowchart TD
    A["Push to master branch\nor Pull Request"] -->|"Triggers"| B["GitHub Actions\nWorkflow"]
    B -->|"Runs"| C["markdown-link-check job"]
    C -->|"Uses"| D["github-action-markdown-link-check"]
    D -->|"Configured by"| E[".mlc_config.json"]
    D -->|"Scans"| F["README.md"]
    F -->|"Contains"| G["External Links"]
    D -->|"Produces"| H["Link Check Results"]
    H -->|"Reports"| I["Valid Links"]
    H -->|"Reports"| J["Broken Links"]
    J -->|"May Cause"| K["Workflow Failure"]
```

**Sources:** [.github/workflows/action.yml:1-22]()

## Workflow Configuration

The Markdown link checking is implemented as a GitHub Actions workflow defined in the action.yml file located in the .github/workflows directory.

### Workflow Trigger Events

The workflow is triggered on the following events:

- Push to the master branch
- Pull requests targeting the master branch

This ensures that any changes to the repository's content, particularly the README.md file, are checked for link validity before and after they are merged.

```mermaid
stateDiagram-v2
    [*] --> "Repository at rest"
    "Repository at rest" --> "Workflow triggered" : Push to master
    "Repository at rest" --> "Workflow triggered" : Pull request to master
    "Workflow triggered" --> "Running link check"
    "Running link check" --> "Success" : All links valid
    "Running link check" --> "Failure" : Broken links found
    "Success" --> "Repository at rest"
    "Failure" --> "Repository at rest" : Needs fixing
```

**Sources:** [.github/workflows/action.yml:3-9]()

### Job Configuration

The workflow consists of a single job named `markdown-link-check` that runs on the latest Ubuntu environment. It performs the following steps:

1. Checks out the repository code using `actions/checkout@master`
2. Runs the Markdown link checker using `gaurav-nelson/github-action-markdown-link-check@v1`

The link checker is configured with the following options:

| Option | Value | Description |
|--------|-------|-------------|
| use-quiet-mode | 'no' | Provides detailed output during the checking process |
| use-verbose-mode | 'yes' | Shows additional information about the checking process |
| config-file | '.mlc_config.json' | Specifies the custom configuration file |
| file-path | './README.md' | Limits checking to only the README.md file |

**Sources:** [.github/workflows/action.yml:11-21]()

## Link Status Configuration

The `.mlc_config.json` file defines which HTTP status codes are considered "alive" for the purpose of link checking. This allows the system to handle temporary outages or access restrictions without causing false positives.

### Allowed Status Codes

The following HTTP status codes are considered valid:

| Status Code | Meaning | Justification |
|-------------|---------|---------------|
| 200 | OK | Standard success response |
| 403 | Forbidden | Site may block automated checks but link still exists |
| 418 | I'm a teapot | Rare joke response that indicates server is functioning |
| 429 | Too Many Requests | Rate limiting but link exists |
| 500 | Internal Server Error | Temporary server issue but link exists |
| 503 | Service Unavailable | Temporary outage but link exists |
| 999 | Custom code | Some services use non-standard codes |

```mermaid
flowchart TD
    A["Link Checker"] -->|"HTTP Request"| B["External Website"]
    B -->|"Response"| C["Status Code Evaluation"]
    C -->|"Status Code = 200"| D["Link is Valid"]
    C -->|"Status Code = 403"| D
    C -->|"Status Code = 418"| D
    C -->|"Status Code = 429"| D
    C -->|"Status Code = 500"| D
    C -->|"Status Code = 503"| D
    C -->|"Status Code = 999"| D
    C -->|"Any Other Status Code"| E["Link is Broken"]
    D -->|"Report"| F["Workflow Success"]
    E -->|"Report"| G["Workflow Failure"]
```

**Sources:** [.mlc_config.json:1-11]()

## System Integration

The Markdown link checking system is a key part of the repository's maintenance workflow. It ensures that the README.md file, which is the primary entry point for users, maintains its value as a curated resource by verifying that external references remain accessible.

```mermaid
flowchart LR
    subgraph "Repository Content"
        A["README.md"] -->|"Contains"| B["External Links"]
    end
    
    subgraph "GitHub Actions"
        C["action.yml"] -->|"Defines"| D["markdown-link-check"]
        E[".mlc_config.json"] -->|"Configures"| D
    end
    
    subgraph "External Resources"
        F["Papers"]
        G["GitHub Repositories"]
        H["Tutorials"]
        I["Documentation"]
    end
    
    B -->|"References"| F
    B -->|"References"| G
    B -->|"References"| H
    B -->|"References"| I
    
    D -->|"Validates"| B
```

**Sources:** [.github/workflows/action.yml:1-22](), [.mlc_config.json:1-11]()

## Usage in Development

When contributing to the repository, developers should be aware of the link checking process:

1. Before submitting a pull request, ensure all new links are accessible
2. Check that links follow standard formats and protocols (http, https)
3. Be aware that the link checker will run automatically on PR submission
4. If the workflow fails, examine the logs to identify and fix broken links

This automated check helps maintain the quality of the repository as a reliable reference for satellite image deep learning techniques.

## Troubleshooting Common Issues

If the link checking workflow fails, consider these common scenarios:

1. The linked resource may have moved or been removed
2. The URL might contain a typo or formatting error
3. The external site might be temporarily down
4. Some sites may block automated checks from GitHub Actions
5. The site might require authentication or have geographic restrictions

For persistent failures that you believe are false positives, consider adjusting the `.mlc_config.json` file to accommodate additional status codes or implementing exclusion patterns if necessary.

**Sources:** [.github/workflows/action.yml:1-22](), [.mlc_config.json:1-11]()

---

# Page: License & Contribution Guidelines

# License & Contribution Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document outlines the licensing terms that govern the satellite-image-deep-learning/techniques repository and provides guidelines for contributing to this collection of resources. Understanding these guidelines is essential for anyone looking to use content from the repository or contribute new material to it.

## 1. Repository License

The satellite-image-deep-learning/techniques repository is licensed under the Apache License 2.0, a permissive open-source license that provides significant freedom for users while maintaining certain basic requirements.

```mermaid
flowchart TD
    A["Repository Content"] --> B["Apache License 2.0"]
    B --> C["User Rights & Obligations"]
    
    C --> D["Rights"]
    C --> E["Obligations"]
    
    D --> D1["Use commercially"]
    D --> D2["Modify"]
    D --> D3["Distribute"]
    D --> D4["Patent use"]
    D --> D5["Create derivative works"]
    
    E --> E1["Include license copy"]
    E --> E2["State changes"]
    E --> E3["Include copyright notice"]
    E --> E4["Preserve attribution notices"]
```

Sources: [LICENSE:1-203]()

### 1.1 Key Terms of Apache License 2.0

The Apache License 2.0 is one of the most widely used open-source licenses. Below is a summary of its key provisions:

| Permissions | Conditions | Limitations |
|-------------|------------|-------------|
| ✓ Commercial use | ⓘ License and copyright notice | ✗ Liability |
| ✓ Modification | ⓘ State changes | ✗ Warranty |
| ✓ Distribution | ⓘ Preserve notices | ✗ Trademark use |
| ✓ Patent use | | |
| ✓ Private use | | |
| ✓ Sublicensing | | |

Sources: [LICENSE:7-165]()

### 1.2 License Requirements for Usage

When using code or content from this repository, you must comply with the following requirements:

1. Include a copy of the Apache License 2.0 in any significant portion of the work you distribute
2. Retain all copyright, patent, trademark, and attribution notices from the original work
3. Document any significant changes made to the original work
4. If a NOTICE file exists, include its contents in any derivative works

The license does not require that derivative works also be open-sourced, but does require proper attribution.

Sources: [LICENSE:90-129]()

## 2. Contribution Framework

Contributing to the satellite-image-deep-learning/techniques repository involves understanding both the license implications and the practical process of submitting contributions.

```mermaid
flowchart LR
    A["Contributor"] --> B["Fork Repository"]
    B --> C["Make Changes"]
    C --> D["Submit Pull Request"]
    D --> E["Review Process"]
    E --> F["Acceptance"]
    E --> G["Revision Request"]
    G --> C
    
    H["License Implications"] --> I["Contributed Code"]
    I --> J["Automatically Licensed<br>Under Apache 2.0"]
    I --> K["Becomes Part of<br>Repository"]
```

Sources: [LICENSE:131-138]()

### 2.1 Contribution License Agreement

By contributing to this repository, you implicitly agree that your contributions will be licensed under the same Apache License 2.0 that covers the rest of the repository. According to the Apache License 2.0:

> "Unless You explicitly state otherwise, any Contribution intentionally submitted for inclusion in the Work by You to the Licensor shall be under the terms and conditions of this License, without any additional terms or conditions."

This means that once your contribution is accepted, it becomes part of the repository and is subject to the same licensing terms as the rest of the codebase.

Sources: [LICENSE:131-138]()

## 3. Practical Contribution Guidelines

The following guidelines outline the recommended process for contributing to the repository:

### 3.1 Types of Contributions

The repository welcomes various types of contributions, including:

1. **New techniques**: Additions of new deep learning approaches for satellite imagery
2. **Updates to existing information**: Corrections or expansions of existing content
3. **Documentation improvements**: Clarifications or additional explanations
4. **Code examples**: Practical implementations that demonstrate techniques
5. **Dataset references**: Links to relevant datasets for satellite imagery analysis

### 3.2 Contribution Process

```mermaid
sequenceDiagram
    participant Contributor
    participant Repository
    participant Maintainers
    
    Contributor->>Repository: Fork repository
    Contributor->>Contributor: Make changes in fork
    Contributor->>Repository: Create pull request
    Repository->>Maintainers: Notification of PR
    Maintainers->>Repository: Review contribution
    alt Changes approved
        Maintainers->>Repository: Merge changes
        Repository->>Contributor: Notification of acceptance
    else Changes need revision
        Maintainers->>Contributor: Request modifications
        Contributor->>Repository: Submit revised changes
    end
```

Sources: [README.md:1-36]()

### 3.3 Contribution Quality Standards

To maintain the quality and usefulness of the repository, contributions should meet the following standards:

1. **Accuracy**: Information should be factually correct and up-to-date
2. **Clarity**: Content should be clear and understandable
3. **Relevance**: Contributions should be directly related to satellite image deep learning
4. **Proper attribution**: Sources and references should be appropriately cited
5. **Originality**: Content should not be plagiarized or violate third-party intellectual property rights

### 3.4 Documentation Guidelines

When contributing documentation:

1. Use clear, concise language
2. Include relevant diagrams or visualizations when helpful
3. Maintain consistent formatting with the existing repository
4. Provide examples where appropriate
5. Link to external resources when they provide additional valuable information

## 4. Attribution and Citation

### 4.1 How to Cite This Repository

When using content from this repository in academic or professional contexts, please cite it appropriately. While there is no specific citation format provided in the repository files, a standard citation might include:

```
Satellite Image Deep Learning Techniques. (Year accessed). 
https://github.com/satellite-image-deep-learning/techniques
```

### 4.2 Attribution in Derivative Works

When creating derivative works:

1. Include a statement indicating that your work is based on content from this repository
2. Provide a link to the original repository
3. Specify which portions of your work are derived from this repository
4. Include a copy of the Apache License 2.0

## 5. Intellectual Property Considerations

### 5.1 Patent Rights

The Apache License 2.0 includes an express grant of patent rights from contributors to users:

> "Subject to the terms and conditions of this License, each Contributor hereby grants to You a perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable (except as stated in this section) patent license to make, have made, use, offer to sell, sell, import, and otherwise transfer the Work..."

However, this patent license terminates if you initiate litigation alleging that the work infringes a patent.

Sources: [LICENSE:74-88]()

### 5.2 Trademark Usage

The Apache License 2.0 does not grant permission to use the trademarks, service marks, or product names of the licensor, except as required for reasonable and customary attribution.

Sources: [LICENSE:139-142]()

## 6. Relationship to Repository Maintenance

The license and contribution guidelines are essential components of the repository maintenance structure. They work alongside other maintenance elements such as the Markdown link checking described in wiki page 4.1.

```mermaid
graph TD
    A["Repository Maintenance<br>Structure"] --> B["License & Contribution<br>Guidelines"]
    A --> C["Markdown Link<br>Checking"]
    A --> D["Content Organization"]
    A --> E["Quality Control"]
    
    B --> B1["Legal Framework"]
    B --> B2["Contribution Process"]
    
    C --> C1["Link Validity"]
    C --> C2["Resource Accessibility"]
    
    D --> D1["Content Categories"]
    D --> D2["Resource Organization"]
    
    E --> E1["Accuracy Standards"]
    E --> E2["Relevance Criteria"]
```

Sources: [README.md:1-36]()

## 7. Conclusion

The Apache License 2.0 provides a flexible and permissive framework for using and contributing to the satellite-image-deep-learning/techniques repository. By understanding and following these license terms and contribution guidelines, you can effectively participate in the development and use of this valuable resource while ensuring compliance with legal requirements.

For specific questions about the license or contribution process not covered in this document, please contact the repository maintainers directly.
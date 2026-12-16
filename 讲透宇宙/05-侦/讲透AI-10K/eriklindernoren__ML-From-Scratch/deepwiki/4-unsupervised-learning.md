<!-- source: DeepWiki mcp.deepwiki.com · repo eriklindernoren/ML-From-Scratch · page 4 Unsupervised Learning · fetched 2026-11-19 -->

# Unsupervised Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mlfromscratch/deep_learning/activation_functions.py](mlfromscratch/deep_learning/activation_functions.py)
- [mlfromscratch/examples/demo.py](mlfromscratch/examples/demo.py)
- [mlfromscratch/unsupervised_learning/dcgan.py](mlfromscratch/unsupervised_learning/dcgan.py)
- [mlfromscratch/unsupervised_learning/generative_adversarial_network.py](mlfromscratch/unsupervised_learning/generative_adversarial_network.py)

</details>



## Introduction

This page documents the unsupervised learning algorithms implemented in the ML-From-Scratch repository. Unsupervised learning represents a category of machine learning techniques where algorithms learn patterns from unlabeled data. Unlike supervised learning (see [Supervised Learning](#3)), these algorithms don't require explicit target outputs during training.

The ML-From-Scratch repository provides transparent implementations of various unsupervised learning algorithms, focusing on educational clarity rather than computational efficiency. This page covers the architecture, implementation details, and usage of these algorithms.

## Taxonomy of Unsupervised Learning Algorithms

The repository implements several categories of unsupervised learning algorithms:

```mermaid
graph TD
    A["Unsupervised Learning"] --> B["Clustering"]
    A --> C["Dimensionality Reduction"]
    A --> D["Association Analysis"]
    A --> E["Generative Models"]
    
    B --> B1["K-Means"]
    B --> B2["DBSCAN"]
    B --> B3["Partitioning Around Medoids"]
    B --> B4["Gaussian Mixture Model"]
    
    C --> C1["Principal Component Analysis (PCA)"]
    
    D --> D1["Apriori"]
    D --> D2["FP-Growth"]
    
    E --> E1["Generative Adversarial Network (GAN)"]
    E --> E2["Deep Convolutional GAN (DCGAN)"]
    E --> E3["Restricted Boltzmann Machine (RBM)"]
    E --> E4["Autoencoder"]
    E --> E5["Genetic Algorithm"]
```

Sources: [README.md:293-305]()

## Clustering Algorithms

Clustering algorithms group data points based on similarity measures without prior labels. The repository implements:

| Algorithm | Description | File Path |
|-----------|-------------|-----------|
| K-Means | Partitions data into K clusters by minimizing within-cluster variances | mlfromscratch/unsupervised_learning/k_means.py |
| DBSCAN | Density-based clustering that finds clusters of arbitrary shape | mlfromscratch/unsupervised_learning/dbscan.py |
| Partitioning Around Medoids | More robust version of K-means using medoids instead of means | mlfromscratch/unsupervised_learning/partitioning_around_medoids.py |
| Gaussian Mixture Model | Probabilistic model assuming data is generated from a mixture of Gaussian distributions | mlfromscratch/unsupervised_learning/gaussian_mixture_model.py |

### DBSCAN Example

The DBSCAN implementation is showcased in the repository for clustering the moons dataset, as demonstrated in the README:

```mermaid
flowchart TD
    subgraph "DBSCAN Workflow"
        A["Load Dataset"] --> B["Initialize DBSCAN"]
        B --> C["Fit Model to Data"]
        C --> D["Identify Core Points"]
        D --> E["Expand Clusters"]
        E --> F["Assign Outliers"]
        F --> G["Visualize Clusters"]
    end
```

Sources: [README.md:86-94]()

## Dimensionality Reduction

The repository implements Principal Component Analysis (PCA) for dimensionality reduction:

```mermaid
flowchart LR
    subgraph "PCA Implementation"
        A["Input Data Matrix"] --> B["Compute Covariance Matrix"]
        B --> C["Eigendecomposition"]
        C --> D["Sort Eigenvectors by Eigenvalue"]
        D --> E["Project Data to Lower Dimension"]
    end
```

PCA is a fundamental preprocessing step in many machine learning pipelines, as demonstrated in the demo example, where it reduces digit data to 5 dimensions before classification:

```python
pca = PCA()
X = pca.transform(X, n_components=5) # Reduce to 5 dimensions
```

Sources: [mlfromscratch/examples/demo.py:44-45]()

## Association Analysis

Association analysis discovers relationships between variables in large datasets:

| Algorithm | Description | File Path |
|-----------|-------------|-----------|
| Apriori | Identifies frequent itemsets and generates association rules | mlfromscratch/unsupervised_learning/apriori.py |
| FP-Growth | More efficient algorithm for frequent pattern mining | mlfromscratch/unsupervised_learning/fp_growth.py |

The Apriori algorithm is demonstrated in the README with a simple transaction dataset, showing frequent itemsets and resulting rules:

```
Frequent Itemsets:
[1, 2, 3, 4, [1, 2], [1, 4], [2, 3], [2, 4], [3, 4], [1, 2, 4], [2, 3, 4]]
Rules:
1 -> 2 (support: 0.43, confidence: 1.0)
4 -> 2 (support: 0.57, confidence: 0.8)
[1, 4] -> 2 (support: 0.29, confidence: 1.0)
```

Sources: [README.md:246-267]()

## Generative Models

Generative models learn to generate new data samples that resemble the training data. The repository implements several types:

### Generative Adversarial Networks (GANs)

The repository implements both standard GANs and DCGANs (Deep Convolutional GANs). These networks consist of two competing neural networks:

```mermaid
flowchart LR
    subgraph "GAN Architecture"
        Z["Latent Space\n(Random Noise)"] --> G["Generator Network"]
        G --> F["Generated Images"]
        F --> D["Discriminator Network"]
        R["Real Images"] --> D
        D --> P["Probability\n(Real or Fake)"]
        P --> L["Training Loss"]
        L --> |"Update Generator"| G
        L --> |"Update Discriminator"| D
    end
```

The GAN implementation uses:
- A generator that transforms random noise into images
- A discriminator that classifies images as real or fake
- Adversarial training procedure where both networks improve together

Sources: [mlfromscratch/unsupervised_learning/generative_adversarial_network.py:16-79]()

#### GAN Implementation Details

The GAN implementation in the repository is specifically designed for generating MNIST handwritten digits:

```mermaid
classDiagram
    class GAN {
        +img_rows
        +img_cols
        +img_dim
        +latent_dim
        +discriminator
        +generator
        +combined
        +build_generator()
        +build_discriminator()
        +train()
        +save_imgs()
    }
    
    class Generator {
        +Dense(256)
        +LeakyReLU
        +BatchNormalization
        +Dense(512)
        +LeakyReLU
        +BatchNormalization
        +Dense(1024)
        +LeakyReLU
        +BatchNormalization
        +Dense(784)
        +Tanh
    }
    
    class Discriminator {
        +Dense(512)
        +LeakyReLU
        +Dropout
        +Dense(256)
        +LeakyReLU
        +Dropout
        +Dense(2)
        +Softmax
    }
    
    GAN --> Generator: creates
    GAN --> Discriminator: creates
```

Key components of the GAN implementation:
- **Generator**: Takes 100-dimensional random noise and produces 784-dimensional outputs (28×28 images)
- **Discriminator**: Binary classifier that distinguishes real images from generated ones
- **Training Process**: Alternating training of discriminator and generator networks

Sources: [mlfromscratch/unsupervised_learning/generative_adversarial_network.py:46-77]()

#### DCGAN Implementation Details

The DCGAN extends the standard GAN by using convolutional layers:

```mermaid
classDiagram
    class DCGAN {
        +img_rows
        +img_cols
        +channels
        +img_shape
        +latent_dim
        +discriminator
        +generator
        +combined
        +build_generator()
        +build_discriminator()
        +train()
        +save_imgs()
    }
    
    class Generator {
        +Dense(128*7*7)
        +LeakyReLU
        +Reshape(128,7,7)
        +BatchNormalization
        +UpSampling2D
        +Conv2D(128)
        +LeakyReLU
        +BatchNormalization
        +UpSampling2D
        +Conv2D(64)
        +LeakyReLU
        +BatchNormalization
        +Conv2D(1)
        +Tanh
    }
    
    class Discriminator {
        +Conv2D(32)
        +LeakyReLU
        +Dropout
        +Conv2D(64)
        +ZeroPadding2D
        +LeakyReLU
        +Dropout
        +BatchNormalization
        +Conv2D(128)
        +LeakyReLU
        +Dropout
        +BatchNormalization
        +Conv2D(256)
        +LeakyReLU
        +Dropout
        +Flatten
        +Dense(2)
        +Softmax
    }
    
    DCGAN --> Generator: creates
    DCGAN --> Discriminator: creates
```

The DCGAN offers several advantages over the standard GAN:
- Uses convolutional and upsampling layers for better image quality
- Handles the spatial structure of images explicitly
- Generally produces more stable and higher-quality results

Sources: [mlfromscratch/unsupervised_learning/dcgan.py:13-82]()

### Restricted Boltzmann Machine (RBM)

The repository implements an RBM that can be used for:
- Feature learning
- Dimensionality reduction
- Image reconstruction (as demonstrated in the README)

```mermaid
flowchart TD
    subgraph "RBM Architecture"
        V["Visible Layer\n(Input Data)"] <--> H["Hidden Layer\n(Feature Representation)"]
    end
```

Sources: [README.md:170-179]()

### Genetic Algorithm

The repository includes a genetic algorithm implementation that represents a different type of generative approach using evolutionary principles:

```mermaid
flowchart TD
    A["Initialize Population"] --> B["Evaluate Fitness"]
    B --> C["Selection"]
    C --> D["Crossover"]
    D --> E["Mutation"]
    E --> F["New Population"]
    F --> |"Next Generation"| B
```

The genetic algorithm is demonstrated in the README with a string matching problem, where it evolves candidates to match a target string ("Genetic Algorithm").

Sources: [README.md:216-244]()

## Training Process

The training process for generative models like GANs follows a specific workflow:

```mermaid
sequenceDiagram
    participant G as Generator
    participant D as Discriminator
    participant R as Real Data
    
    loop For each epoch
        D->>D: Set trainable
        R->>D: Feed real data
        G->>D: Generate fake data
        D->>D: Train on both (real=1, fake=0)
        D->>D: Set non-trainable
        G->>D: Generate fake data
        D->>G: Update to fool discriminator
    end
```

The implementation includes:

1. **Alternating training**: First the discriminator, then the generator
2. **Loss calculation**: Based on binary classification (real/fake)
3. **Visualization**: Periodic saving of generated samples

Sources: [mlfromscratch/unsupervised_learning/generative_adversarial_network.py:79-141](), [mlfromscratch/unsupervised_learning/dcgan.py:86-147]()

## Integration with Deep Learning Framework

The unsupervised learning algorithms, especially generative models, leverage the repository's deep learning framework:

```mermaid
flowchart TD
    subgraph "Unsupervised Learning Models"
        GAN["GAN"]
        DCGAN["DCGAN"]
        Autoencoder["Autoencoder"]
        RBM["RBM"]
    end
    
    subgraph "Deep Learning Framework"
        NN["Neural Network"]
        Layers["Layers"]
        Act["Activation Functions"]
        Loss["Loss Functions"]
        Opt["Optimizers"]
    end
    
    GAN --> NN
    DCGAN --> NN
    Autoencoder --> NN
    
    NN --> Layers
    NN --> Loss
    NN --> Opt
    Layers --> Act
```

Key components used:
- **Neural Network**: Base class for building networks ([mlfromscratch/deep_learning/neural_network.py]())
- **Layers**: Dense, Convolutional, Dropout, etc. ([mlfromscratch/deep_learning/layers.py]())
- **Activation Functions**: Sigmoid, TanH, ReLU, LeakyReLU ([mlfromscratch/deep_learning/activation_functions.py]())
- **Optimizers**: Adam optimizer is commonly used ([mlfromscratch/deep_learning/optimizers.py]())

Sources: [mlfromscratch/unsupervised_learning/generative_adversarial_network.py:10-13](), [mlfromscratch/deep_learning/activation_functions.py:6-74]()

## Example Usage

The repository provides example scripts to demonstrate the usage of these algorithms. For instance, to run the GAN example:

```bash
python mlfromscratch/unsupervised_learning/generative_adversarial_network.py
```

For DBSCAN clustering:

```bash
python mlfromscratch/examples/dbscan.py
```

The demo script also demonstrates using PCA for dimensionality reduction before classification:

```python
pca = PCA()
X = pca.transform(X, n_components=5)
```

Sources: [README.md:97-98](), [mlfromscratch/examples/demo.py:44-45]()

## Summary

The unsupervised learning implementations in ML-From-Scratch provide educational examples of algorithms that learn from unlabeled data. These include:

1. **Clustering algorithms**: Group similar data points together
2. **Dimensionality reduction techniques**: Reduce data to lower dimensions while preserving information
3. **Association rule learning**: Discover relationships between variables
4. **Generative models**: Learn to generate new samples resembling the training data

For more information on specific types of generative models, see [Generative Models](#4.1).

Sources: [README.md:293-305]()

---


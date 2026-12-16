<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/disentanglement_lib · page 3 Core Concepts · fetched 2026-11-24 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [disentanglement_lib/methods/unsupervised/vae.py](disentanglement_lib/methods/unsupervised/vae.py)

</details>



This page explains the fundamental concepts of disentanglement and the terminology used throughout the disentanglement_lib library. It aims to provide the theoretical foundation and technical overview necessary to understand how the library implements disentanglement learning. For information about the library's architecture and components, see [Architecture Overview](#4).

## What is Disentanglement?

Disentanglement refers to the process of learning representations where individual latent units are sensitive to changes in single generative factors while being relatively invariant to changes in other factors. In other words, a disentangled representation separates the underlying factors of variation in the data.

**Disentanglement Example**

```mermaid
flowchart LR
    subgraph "Data Space"
        img["Images of objects"]
    end
    
    subgraph "Entangled Representation"
        z1["z1"]
        z2["z2"]
        z3["z3"]
    end
    
    subgraph "Disentangled Representation"
        d1["z1 (shape)"]
        d2["z2 (position)"]
        d3["z3 (color)"]
    end
    
    img --> z1
    img --> z2
    img --> z3
    
    img --> d1
    img --> d2
    img --> d3
    
    style z1 fill:white
    style z2 fill:white
    style z3 fill:white
    style d1 fill:white
    style d2 fill:white
    style d3 fill:white
```

In the entangled representation, each latent variable may encode a mixture of factors (e.g., shape, color, position). In the disentangled representation, each latent variable exclusively represents a single factor of variation.

Sources: [README.md:4-15]()

## Variational Autoencoders (VAEs)

Variational Autoencoders form the backbone of most disentanglement methods in this library. VAEs are generative models that learn to encode data into a latent distribution and then decode samples from this distribution back to the data space.

**VAE Architecture in disentanglement_lib**

```mermaid
flowchart LR
    subgraph "BaseVAE"
        direction TB
        input["Input Data"] --> encoder["Gaussian Encoder"]
        encoder --> z_mean["z_mean"]
        encoder --> z_logvar["z_logvar"]
        z_mean & z_logvar --> sampling["Sampling"]
        sampling --> z["z (Latent Code)"]
        z --> decoder["Decoder"]
        decoder --> output["Reconstructed Data"]
        
        input & output --> recon_loss["Reconstruction Loss"]
        z_mean & z_logvar --> kl_loss["KL Loss"]
        recon_loss & kl_loss --> total_loss["Total Loss"]
    end
    
    style input fill:white
    style encoder fill:white
    style z_mean fill:white
    style z_logvar fill:white
    style sampling fill:white
    style z fill:white
    style decoder fill:white
    style output fill:white
    style recon_loss fill:white
    style kl_loss fill:white
    style total_loss fill:white
```

In the library, the `BaseVAE` class ([disentanglement_lib/methods/unsupervised/vae.py:36-100]()) implements this architecture with:
- An encoder that produces mean and log variance of a Gaussian distribution
- A sampling operation to draw samples from this distribution
- A decoder that reconstructs the input from the latent code
- Loss functions that balance reconstruction quality with desired properties of the latent space

Sources: [disentanglement_lib/methods/unsupervised/vae.py:36-100]()

## Disentanglement Models

The library implements several VAE variants that encourage disentanglement through different regularization strategies. All models inherit from the base `BaseVAE` class but modify the regularization term.

**Model Hierarchy**

```mermaid
classDiagram
    BaseVAE <|-- BetaVAE
    BaseVAE <|-- FactorVAE
    BaseVAE <|-- BetaTCVAE
    BaseVAE <|-- DIPVAE
    BaseVAE <|-- AnnealedVAE
    
    class BaseVAE {
        +gaussian_encoder()
        +sample_from_latent_distribution()
        +decode()
        +regularizer()
        +model_fn()
    }
    
    class BetaVAE {
        +beta
        +regularizer()
    }
    
    class FactorVAE {
        +gamma
        +model_fn()
    }
    
    class BetaTCVAE {
        +beta
        +regularizer()
    }
    
    class DIPVAE {
        +lambda_od
        +lambda_d_factor
        +dip_type
        +regularizer()
    }
    
    class AnnealedVAE {
        +gamma
        +c_max
        +iteration_threshold
        +regularizer()
    }
```

### Key Disentanglement Models

1. **Beta-VAE**: Enhances disentanglement by applying a stronger constraint (β > 1) on the KL divergence term.
   ```
   Loss = Reconstruction Loss + β * KL Loss
   ```

2. **Factor-VAE**: Encourages factorial representation by penalizing the total correlation in the latent code using a discriminator.
   ```
   Loss = Reconstruction Loss + KL Loss + γ * TC Loss
   ```

3. **Beta-TC-VAE**: Isolates and penalizes the total correlation term from the KL divergence.
   ```
   Loss = Reconstruction Loss + KL Loss + (β - 1) * TC Loss
   ```

4. **DIP-VAE**: Promotes disentanglement by regularizing the covariance matrix of the encoder outputs.
   ```
   Loss = Reconstruction Loss + KL Loss + Covariance Regularizer
   ```

5. **Annealed-VAE**: Gradually increases the capacity of the bottleneck during training.
   ```
   Loss = Reconstruction Loss + γ * |KL Loss - C|
   ```
   where C is annealed from 0 to a maximum value.

Each model implements a specific approach to encourage disentanglement in the learned representations.

Sources: [disentanglement_lib/methods/unsupervised/vae.py:135-439]()

## Evaluation Metrics

Evaluating disentanglement requires specialized metrics that assess different qualities of the learned representations. The library implements several metrics:

| Metric | Description | Key Properties Measured |
|--------|-------------|------------------------|
| BetaVAE Score | Measures disentanglement using a linear classifier | Linear separability |
| FactorVAE Score | Similar to BetaVAE score but with a different classifier approach | Axis-alignment |
| Mutual Information Gap (MIG) | Measures the gap in mutual information between the top two latent variables | Informativeness, uniqueness |
| SAP Score | Separated Attribute Predictability | Predictability, separability |
| DCI | Disentanglement, Completeness, and Informativeness | Multiple aspects of representation quality |
| Interventional Robustness Score (IRS) | Measures robustness to interventions on factors | Causal relationship |

These metrics typically require ground truth factors of variation to evaluate how well the learned representation captures these factors.

## Ground Truth Data

Disentanglement research relies heavily on datasets with known factors of variation. These serve as benchmarks for evaluating disentanglement methods.

**Ground Truth Data Structure**

```mermaid
flowchart TD
    subgraph "GroundTruthData Interface"
        direction TB
        factors["Ground Truth Factors"] --> images["Observed Images"]
        dataset["Dataset Implementation"] --> sample_factors["sample_factors()"]
        sample_factors --> sample_observations["sample_observations(factors)"]
        factors_num["num_factors"]
        values_per_factor["factors_num_values"]
        factor_bases["factor_bases"]
    end
    
    subgraph "Implementations"
        dsprites["DSprites"] --> gti["GroundTruthData"]
        colorDS["ColorDSprites"] --> gti
        noisyDS["NoisyDSprites"] --> gti
        screamDS["ScreamDSprites"] --> gti
        shapes3d["Shapes3D"] --> gti
        smallnorb["SmallNORB"] --> gti
        cars3d["Cars3D"] --> gti
        mpi3d["MPI3D"] --> gti
    end
    
    style gti fill:white
    style dsprites fill:white
    style colorDS fill:white
    style noisyDS fill:white
    style screamDS fill:white
    style shapes3d fill:white
    style smallnorb fill:white
    style cars3d fill:white
    style mpi3d fill:white
    style factors fill:white
    style images fill:white
    style dataset fill:white
    style sample_factors fill:white
    style sample_observations fill:white
    style factors_num fill:white
    style values_per_factor fill:white
    style factor_bases fill:white
```

The library provides several datasets with known factors of variation:

1. **dSprites and Variants**: 2D shapes with factors like position, scale, orientation, and shape
   - **Color-dSprites**: Adds color as a factor
   - **Noisy-dSprites**: Adds noise to the observations
   - **Scream-dSprites**: Adds the Scream painting as background

2. **3D Datasets**:
   - **Shapes3D**: 3D shapes with factors like floor/wall/object colors, object shape, scale, and orientation
   - **SmallNORB**: Objects with factors like category, instance, elevation, azimuth, and lighting
   - **Cars3D**: Car renderings with factors like model, elevation, and azimuth
   - **MPI3D**: Real and rendered objects with 7 factors of variation (color, shape, size, camera height, etc.)

These datasets provide a controlled environment to study disentanglement methods, as the ground truth factors are known and can be used to evaluate how well a model separates these factors in its learned representation.

Sources: [README.md:4-15]()

## Training Process

The training process in disentanglement_lib involves several key steps:

**Training Pipeline**

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        direction LR
        data["Ground Truth Data"] --> model["Model Training"]
        model --> trained["Trained Model"]
        trained --> postproc["Postprocessing (Representation Extraction)"]
        postproc --> repfn["Representation Function"]
        repfn --> eval["Evaluation"]
        eval --> metrics["Disentanglement Metrics"]
    end
    
    style data fill:white
    style model fill:white
    style trained fill:white
    style postproc fill:white
    style repfn fill:white
    style eval fill:white
    style metrics fill:white
```

1. **Model Training**: The model (e.g., BetaVAE, FactorVAE) is trained on a dataset using a specific objective function.

2. **Postprocessing**: After training, a representation function is extracted from the model, usually taking the mean of the encoder output.

3. **Evaluation**: The representation is evaluated using various disentanglement metrics.

The library provides a command-line interface and configuration system to easily run these steps and compare different models and hyperparameters.

Sources: [README.md:20-30]()

## Unsupervised, Semi-Supervised, and Weakly-Supervised Learning

The library supports different learning paradigms for disentanglement:

1. **Unsupervised Learning**: No labels or factor information is used during training. The model must discover the factors of variation solely from observations.

2. **Semi-Supervised Learning**: A small amount of labeled data (with known factors) is used alongside a larger amount of unlabeled data.

3. **Weakly-Supervised Learning**: Some form of weak supervision, such as known transitions along factors or group-level annotations, is used during training.

Each paradigm represents a different trade-off between supervision requirements and disentanglement performance.

Sources: [README.md:286-316]()

## Reproducibility Tools

The library places strong emphasis on reproducibility, providing tools to:

1. **Record Configurations**: All hyperparameters and settings are saved using the Gin configuration system.

2. **Save Models and Results**: Trained models are saved as TFHub modules, and all experimental results are recorded in JSON format.

3. **Reproduce Experiments**: The `dlib_reproduce` command allows exact reproduction of experiments.

4. **Aggregate Results**: The `dlib_aggregate_results` command combines results from multiple experiments for analysis.

These tools ensure that disentanglement research conducted with the library is transparent and reproducible.

Sources: [README.md:70-91]()

---


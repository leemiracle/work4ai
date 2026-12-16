<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/disentanglement_lib · page 7 Training · fetched 2026-11-24 -->

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bin/dlib_reproduce](bin/dlib_reproduce)
- [bin/dlib_reproduce_jmlr](bin/dlib_reproduce_jmlr)

</details>



## Purpose and Scope

This document explains how to train disentanglement models using the disentanglement_lib framework. Training is the first step in the workflow, followed by postprocessing, evaluation, and visualization. This page covers the training process, model architecture, configuration options, and command-line tools for training.

For information about the specific models available, see [Models](#6). For details on evaluation after training, see [Evaluation](#8).

## Training Workflow

The training process in disentanglement_lib follows a configurable workflow that leverages Gin for hyperparameter configuration and TensorFlow for model implementation.

### Training Workflow in disentanglement_lib

```mermaid
flowchart TD
    subgraph TrainingWorkflow["Training Workflow"]
        config["Configuration (Gin)"]
        data["GroundTruthData"]
        model["BaseVAE Model"]
        train["train.py::train_with_gin()"]
        
        config --> train
        data --> train
        model --> train
        train --> trainedModel["Trained Model (TFHub)"]
    end
    
    subgraph CodeEntities["Code Entities"]
        configFiles["disentanglement_lib/config/*.gin"]
        dataClass["disentanglement_lib/data/ground_truth/named_data.py"]
        modelClass["disentanglement_lib/methods/unsupervised/vae.py"]
        trainFunc["disentanglement_lib/methods/unsupervised/train.py"]
    end
    
    config -.-> configFiles
    data -.-> dataClass
    model -.-> modelClass
    train -.-> trainFunc
```

Sources: [README.md:20-26]()

The workflow consists of four key steps:
1. Configure model and training parameters using Gin
2. Create a model instance (e.g., BetaVAE, FactorVAE)
3. Train the model on a ground truth dataset
4. Save the trained model as a TFHub module

## Training Process

The training process is implemented in the `train.py` file in the `disentanglement_lib.methods.unsupervised` module. The central function is `train_with_gin()`, which takes a Gin configuration file and bindings, creates a model, and trains it.

### Training Process Implementation

```mermaid
flowchart TD
    subgraph TrainingProcess["disentanglement_lib.methods.unsupervised.train"]
        trainWithGin["train_with_gin()"]
        train["train()"]
        createModel["create_model()"]
        createTrainingHook["create_training_hook()"]
        runTraining["run_training()"]
        
        trainWithGin --> train
        train --> createModel
        train --> createTrainingHook
        train --> runTraining
    end
    
    subgraph ModelSystem["disentanglement_lib.methods.unsupervised.vae"]
        baseVAE["BaseVAE"]
        betaVAE["BetaVAE"]
        factorVAE["FactorVAE"]
        betaTCVAE["BetaTCVAE"]
        dipVAE["DIP-VAE"]
        
        baseVAE --> betaVAE
        baseVAE --> factorVAE
        baseVAE --> betaTCVAE
        baseVAE --> dipVAE
    end
    
    createModel --> ModelSystem
    runTraining --> modelDir["model_dir (TFHub module)"]
```

Sources: [bin/dlib_reproduce:89-100]()

The key steps in the training process are:
1. Set up the model using the specified Gin configuration
2. Create the model instance based on the model class (e.g., BetaVAE)
3. Create a training hook for monitoring the training process
4. Run the training loop with the specified optimizer
5. Save the trained model to disk

## Model Architecture

The models in disentanglement_lib are based on variational autoencoders (VAEs) with different regularization strategies to promote disentanglement.

### Model Architecture Detail

```mermaid
graph TD
    subgraph ModelArchitecture["disentanglement_lib.methods.unsupervised.vae.BaseVAE"]
        init["__init__()"]
        build["build()"]
        compute["compute_loss()"]
        sample["sample()"]
        reconstruct["reconstruct()"]
        
        init --> encoder["encoder (gaussian_encoder_fn)"]
        init --> decoder["decoder (decoder_fn)"]
        compute --> reconLoss["reconstruction_loss"]
        compute --> regLoss["regularizer_loss"]
    end
    
    subgraph SpecificModels["Specific Model Implementations"]
        beta["BetaVAE::compute_loss()"]
        factor["FactorVAE::compute_loss()"]
        btc["BetaTCVAE::compute_loss()"]
        dip["DIP-VAE::compute_loss()"]
    end
    
    compute --> SpecificModels
```

Sources: [README.md:165-173]()

All models inherit from the `BaseVAE` class, which provides common functionality for encoding and decoding. The specific models differ in how they regularize the latent space:

| Model | Regularization Strategy |
|-------|-------------------------|
| BetaVAE | Uses a fixed weight (beta) on the KL divergence term |
| FactorVAE | Adds a total correlation penalty using a discriminator |
| BetaTCVAE | Decomposes the ELBO to target the total correlation term |
| DIP-VAE I/II | Matches the covariance of the aggregated posterior to the prior |

Each model implements its own `compute_loss()` method that defines how the reconstruction loss and regularization loss are combined.

## Configuration with Gin

disentanglement_lib uses Gin for configuration, allowing for easy modification of hyperparameters without changing the code. Below is an example Gin configuration for training a BetaVAE:

```
# Model
model.model_fn = @beta_vae
beta_vae.beta = 4.0

# Encoder and decoder
encoder.num_latent = 10
decoder.num_channels = 3

# Training
train.batch_size = 64
train.optimizer = @adam
adam.learning_rate = 0.0001
```

Sources: [README.md:92-107]()

## Command-line Tools

disentanglement_lib provides several command-line tools for training models:

### Training Command-line Interface

```mermaid
flowchart TD
    subgraph CLI["Command-Line Interface"]
        dlibTrain["bin/dlib_train"]
        dlibReproduce["bin/dlib_reproduce"]
        dlibWeakly["bin/dlib_train_weakly_supervised"]
        dlibSemi["bin/dlib_train_semi_supervised"]
    end
    
    subgraph Pipeline["Training Pipeline"]
        ginConfig["gin config"]
        modelDir["model_dir"]
        bindings["gin bindings"]
        
        ginConfig --> train["disentanglement_lib.methods.unsupervised.train.train_with_gin()"]
        bindings --> train
        train --> modelDir
    end
    
    dlibTrain --> Pipeline
    dlibReproduce --> reproduce["disentanglement_lib.config.reproduce.train_with_gin()"]
    dlibWeakly --> weakly["disentanglement_lib.methods.weak.train_weakly_supervised()"]
    dlibSemi --> semi["disentanglement_lib.methods.semi.train_semi_supervised()"]
    
    reproduce --> modelDir
    weakly --> modelDir
    semi --> modelDir
```

Sources: [bin/dlib_train](), [bin/dlib_reproduce](), [README.md:284-316]()

The primary command-line tools for training are:

- `dlib_train`: Trains a model with a specified Gin config
  ```
  dlib_train --gin_config=examples/model.gin --model_dir=<model_output_directory>
  ```

- `dlib_reproduce`: Reproduces a model from a study, with optional model index
  ```
  dlib_reproduce --model_num=<model_index> --output_directory=<output>
  ```

- `dlib_train_weakly_supervised`: Trains a weakly-supervised model
- `dlib_train_semi_supervised`: Trains a semi-supervised model

## Training Paradigms

disentanglement_lib supports three training paradigms:

### Unsupervised Training

The primary focus of the library is unsupervised disentanglement, where models are trained without any label information. This includes models like BetaVAE, FactorVAE, BetaTCVAE, and DIP-VAE.

To train an unsupervised model, use either `dlib_train` with a custom configuration or `dlib_reproduce` to reproduce a model from the original study:

```
dlib_reproduce --model_num=<model_index> --output_directory=<output>
```

### Semi-Supervised Training

This paradigm, described in the paper "Disentangling Factors of Variation Using Few Labels", uses a small amount of labeled data to guide the disentanglement process.

To train a semi-supervised model, use:

```
dlib_reproduce_semi_supervised --output_directory=<output> \
   --gin_model_config_dir=<dir> \
   --gin_model_config_name=<name> \
   --num_labelled_samples=<num>
```

### Weakly-Supervised Training

This paradigm, described in the paper "Weakly-Supervised Disentanglement Without Compromises", uses weak supervision signals such as pairs of images with some shared factors.

To train a weakly-supervised model, use:

```
dlib_reproduce_weakly_supervised --output_directory=<output> \
   --gin_model_config_dir=<dir> \
   --gin_model_config_name=<name>
```

Sources: [README.md:284-316]()

Each paradigm has its own training script and configuration options, allowing researchers to explore different approaches to learning disentangled representations.

---


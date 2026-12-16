<!-- source: DeepWiki mcp.deepwiki.com · repo cmusatyalab/openface · page 5 Training · fetched 2026-11-19 -->

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/demo-3-classifier.md](docs/demo-3-classifier.md)
- [docs/training-new-models.md](docs/training-new-models.md)
- [docs/visualizations.md](docs/visualizations.md)
- [training/attic/sanitize.lua](training/attic/sanitize.lua)
- [training/model.lua](training/model.lua)
- [training/train.lua](training/train.lua)

</details>



This document provides a comprehensive overview of the training process in OpenFace. It covers how to train the deep neural network models that generate face embeddings, which is distinct from training a classifier on top of those embeddings. For information about training classifiers with pre-trained embeddings, see [Demo Applications](#4).

## Training Workflow Overview

Training a new face recognition model in OpenFace follows a structured workflow from raw data preparation to model evaluation:

```mermaid
flowchart TD
    A["Raw Image Dataset"] --> B["Face Alignment (align-dlib.py)"]
    B --> C["Aligned Images"]
    
    subgraph "Neural Network Training"
        C --> D["main.lua: Train with Triplet Loss"]
        D --> E["Model Checkpoints"]
        E --> F["Final Trained Model"]
    end
    
    F --> G["batch-represent: Generate Embeddings"]
    G --> H["Evaluation"]
    G --> I["Classifier Training (Optional)"]
```

Sources: [docs/training-new-models.md:11-30]()

## Data Preparation

Before training the neural network, you need to prepare your image dataset:

1. **Create raw image directory structure**: Images from different people should be in different subdirectories.
   ```
   data/mydataset/raw/
   ├── person-1/
   │   ├── image-1.jpg
   │   ├── image-2.png
   │   └── ...
   ├── person-2/
   │   └── ...
   ```

2. **Remove evaluation identities**: If computing LFW accuracies, remove LFW identities from your dataset.

3. **Align faces**: Run the face alignment script to prepare the training data.
   ```
   ./util/align-dlib.py <path-to-raw-data> align outerEyesAndNose <path-to-aligned-data> --size 96
   ```

4. **Prune insufficient data**: Remove directories with too few images.
   ```
   ./util/prune-dataset.py <path-to-aligned-data> --numImagesThreshold 3
   ```

Sources: [docs/training-new-models.md:28-68]()

## Triplet-Based Neural Network Training

The OpenFace training system uses triplet loss to learn face embeddings where images of the same person are close together while images of different people are far apart.

```mermaid
flowchart LR
    A["Image Batch"] --> B["Neural Network"]
    B --> C["Face Embeddings"]
    
    subgraph "Triplet Loss Calculation"
        C --> D["Extract Triplets (anchor, positive, negative)"]
        D --> E["Calculate Distance Differences"]
        E --> F["Apply Margin (alpha)"]
        F --> G["Compute Loss"]
    end
    
    G --> H["Backpropagation"]
    H --> I["Model Update"]
    I --> A
```

### Training Process Flow

1. **Batch Creation**: For each training batch, the system:
   - Selects `peoplePerBatch` different identities
   - Samples `imagesPerPerson` images for each identity
   - Creates a batch of size `peoplePerBatch × imagesPerPerson`

2. **Triplet Selection**: The training algorithm:
   - Computes embeddings for all images in the batch
   - For each anchor image, selects positive pairs (same person)
   - Finds hard negative examples (different person, but close in embedding space)
   - Only uses triplets that violate the margin constraint (`α`)

3. **Optimization**: Updates the model using the selected triplets with Adam optimizer

Sources: [training/train.lua:36-87](), [training/train.lua:140-259]()

## Training Configuration

The training is managed by `training/main.lua` with configuration options in `training/opts.lua`:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `peoplePerBatch` | Number of identities per batch | 15 |
| `imagesPerPerson` | Images per identity in each batch | 20 |
| `alpha` | Margin in triplet loss | 0.2 |
| `epochSize` | Batches per epoch | - |
| `cuda` | Use CUDA GPU acceleration | - |
| `cudnn` | Use cuDNN for GPU acceleration | - |
| `embSize` | Size of face embedding vector | 128 |

**Resource Requirements:**
- Training consumes approximately 12GB of GPU memory with default settings
- Training typically takes a day on a Tesla K40 GPU
- Large datasets (>500K images) are recommended for best results

Sources: [docs/training-new-models.md:70-79](), [training/train.lua:19-35]()

## Model Management

### Saving Models

The training process automatically saves models after each epoch:

```mermaid
flowchart TD
    A["Training Loop"] --> B["Complete Epoch"]
    B --> C["Check for NaNs"]
    C --> D["Save Model State"]
    D --> E["Save Optimizer State"]
    E --> A
    
    D --> F["model_N.t7"]
    E --> G["optimState_N.t7"]
```

Models are saved in the `work` directory as `model_[epoch].t7` files.

Sources: [training/train.lua:90-134]()

### Resuming Training

Training can be resumed from a saved model checkpoint:

```
./training/main.lua -retrain path/to/model_N.t7 -epochNumber N -manualSeed X
```

Where:
- `path/to/model_N.t7` is the model checkpoint
- `N` is the epoch number to continue from
- `X` is a different random seed for image sampling

Sources: [docs/training-new-models.md:87-93](), [training/model.lua:22-36]()

## Analyzing Training Results

After training, you can analyze the results:

1. **Visualize Loss**: Use `training/plot-loss.py` to visualize training loss over time

2. **Generate Embeddings**: Use batch-represent to generate embeddings for evaluation:
   ```
   ./batch-represent/main.lua -outDir features -data aligned-images
   ```

3. **Visualize Embeddings**: Use t-SNE to visualize the resulting embeddings:
   ```
   ./util/tsne.py features --names <name1> <name2> ...
   ```

4. **Evaluate Performance**: Test accuracy on standard benchmarks like LFW

Sources: [docs/training-new-models.md:94-98](), [docs/visualizations.md:1-66]()

## Model Architecture

OpenFace uses a deep convolutional neural network architecture for face embedding. The model architecture is defined in separate model definition files:

```mermaid
flowchart TD
    A["Input Image (96×96)"] --> B["Convolutional Layers"]
    B --> C["Pooling Layers"]
    C --> D["Inception Modules"]
    D --> E["Linear Layer"]
    E --> F["L2 Normalization"]
    F --> G["Face Embedding (128-dim)"]
```

The architectures are inspired by Google's FaceNet but optimized for performance and accuracy trade-offs. During model setup, the following happens:

1. Load model definition
2. Create model instance
3. Configure triplet loss criterion with margin `alpha`
4. Transfer to GPU if CUDA is enabled
5. Apply optimization settings

Sources: [training/model.lua:22-63]()

## Common Issues and Best Practices

1. **Memory Management**: If running out of GPU memory, reduce `peoplePerBatch` and `imagesPerPerson`

2. **Training Cache**: Metadata about the dataset is cached in `training/work/trainCache.t7`. Delete this file if you change your dataset.

3. **No Triplets Found**: If the log shows "nTripsFound == 0", the model may be stuck in a local minimum. Try adjusting the learning rate or using a different initialization.

4. **NaN Values**: The training script checks for NaN values which can indicate numerical instability. If detected, training will stop.

Sources: [training/train.lua:90-99](), [docs/training-new-models.md:81-85]()

---


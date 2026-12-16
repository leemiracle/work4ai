<!-- source: DeepWiki mcp.deepwiki.com · repo eriklindernoren/PyTorch-GAN · extra page CGAN · fetched 2026-11-19 -->

# CGAN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [implementations/cgan/cgan.py](implementations/cgan/cgan.py)

</details>



## Purpose and Scope

This document provides a technical overview of the Conditional Generative Adversarial Network (CGAN) implementation in the PyTorch-GAN repository. CGAN extends the standard GAN framework by conditioning both the generator and discriminator on additional information (such as class labels), enabling controlled image generation. 

This implementation demonstrates how to generate MNIST digits conditioned on specific digit classes. For information about other conditional GANs such as ACGAN and InfoGAN, see [ACGAN](#4.2.2) and [InfoGAN](#4.2.3) respectively.

## CGAN Architecture Overview

CGAN modifies the standard GAN architecture by incorporating class condition information into both the generator and discriminator networks. This allows the model to generate images of specific classes by conditioning the generation process.

```mermaid
flowchart LR
    subgraph "Generator"
        z["Random Noise (z)"] --> concat1["Concatenation"]
        label1["Class Label"] --> emb1["Label Embedding"] --> concat1
        concat1 --> gmodel["Generator Network"] --> gout["Generated Image"]
    end

    subgraph "Discriminator"
        img["Image (Real/Fake)"] --> flat["Flatten"] --> concat2["Concatenation"]
        label2["Class Label"] --> emb2["Label Embedding"] --> concat2
        concat2 --> dmodel["Discriminator Network"] --> dout["Real/Fake Prediction"]
    end

    gout --> img
```

Sources: [implementations/cgan/cgan.py:38-91]()

## Implementation Details

### Generator Network

The generator takes a random noise vector and a class label as input and produces a synthetic image matching the specified class.

```mermaid
flowchart LR
    noise["Random Noise (100dim)"] --> concat["Concatenate"]
    label["Class Label"] --> embedding["Label Embedding (10dim)"] --> concat
    concat --> fc1["Linear (128)"] --> lrelu1["LeakyReLU"]
    lrelu1 --> fc2["Linear (256)"] --> bn2["BatchNorm"] --> lrelu2["LeakyReLU"]
    lrelu2 --> fc3["Linear (512)"] --> bn3["BatchNorm"] --> lrelu3["LeakyReLU"]
    lrelu3 --> fc4["Linear (1024)"] --> bn4["BatchNorm"] --> lrelu4["LeakyReLU"]
    lrelu4 --> fc5["Linear (784)"] --> tanh["Tanh"] --> reshape["Reshape (1×28×28)"]
```

Key implementation features:
- Uses an embedding layer to convert class labels to vectors
- Concatenates the label embedding with the noise vector
- Employs a series of fully-connected layers with batch normalization
- Uses LeakyReLU activation (α=0.2) throughout the network
- Final Tanh activation ensures outputs are in range [-1, 1]
- Outputs are reshaped to match the image dimensions

Sources: [implementations/cgan/cgan.py:39-66]()

### Discriminator Network

The discriminator evaluates whether an image is real or fake, given both the image and its class label.

```mermaid
flowchart LR
    img["Image (1×32×32)"] --> flatten["Flatten"]
    label["Class Label"] --> embedding["Label Embedding (10dim)"]
    flatten --> concat["Concatenate"] 
    embedding --> concat
    concat --> fc1["Linear (512)"] --> lrelu1["LeakyReLU"]
    lrelu1 --> fc2["Linear (512)"] --> drop1["Dropout (0.4)"] --> lrelu2["LeakyReLU"]
    lrelu2 --> fc3["Linear (512)"] --> drop2["Dropout (0.4)"] --> lrelu3["LeakyReLU"]
    lrelu3 --> fc4["Linear (1)"] --> out["Validity Score"]
```

Key implementation features:
- Flattens the input image and concatenates with label embeddings
- Uses four fully-connected layers with LeakyReLU activations
- Incorporates dropout (p=0.4) for regularization
- Outputs a single scalar representing the prediction (real=1, fake=0)

Sources: [implementations/cgan/cgan.py:69-91]()

## Training Process

The CGAN training process follows the standard adversarial training procedure with the addition of class conditioning.

```mermaid
flowchart TD
    start["Start Training"] --> loadData["Load MNIST Dataset"]
    loadData --> initModels["Initialize Generator & Discriminator"]
    initModels --> trainLoop["Training Loop"]
    
    subgraph "Training Loop"
        getBatch["Get Batch (Images, Labels)"] --> trainG["Train Generator"]
        trainG --> trainD["Train Discriminator"]
        trainD --> sampler["Sample & Save Images"]
        sampler --> nextBatch{"More Batches?"}
        nextBatch -->|"Yes"| getBatch
        nextBatch -->|"No"| nextEpoch{"More Epochs?"}
        nextEpoch -->|"Yes"| getBatch
        nextEpoch -->|"No"| endTraining["End Training"]
    end
    
    subgraph "Train Generator"
        genNoise["Generate Random Noise"] --> genLabels["Sample Random Labels"]
        genLabels --> forwardG["Forward Pass: G(z, labels)"]
        forwardG --> discFake["Discriminator on Fake Images"]
        discFake --> calcLossG["Calculate G Loss"]
        calcLossG --> backpropG["Backpropagate & Update G"]
    end
    
    subgraph "Train Discriminator"
        realImg["Real Images with Real Labels"] --> forwardDReal["D(real_imgs, real_labels)"]
        forwardDReal --> lossReal["Calculate Real Loss"]
        genImg["Generated Images with Gen Labels"] --> forwardDFake["D(gen_imgs, gen_labels)"]
        forwardDFake --> lossFake["Calculate Fake Loss"]
        lossReal --> totalLoss["Calculate Total D Loss"]
        lossFake --> totalLoss
        totalLoss --> backpropD["Backpropagate & Update D"]
    end
```

Sources: [implementations/cgan/cgan.py:144-204]()

### Training Steps

1. **Data Preparation**:
   - Load MNIST dataset with 32×32 images and normalize to [-1, 1]
   - Create batches with both images and their corresponding labels

2. **Generator Training**:
   - Generate random noise and random class labels
   - Produce fake images conditioned on these labels
   - Calculate generator loss based on discriminator's judgment
   - Update generator parameters

3. **Discriminator Training**:
   - Feed real images with their true labels
   - Feed generated images with their conditioning labels
   - Calculate loss for both real and fake images
   - Update discriminator parameters

4. **Visualization**:
   - Periodically generate a grid of images conditioned on specific classes
   - Save the generated images to monitor training progress

Sources: [implementations/cgan/cgan.py:129-204]()

## Configuration Parameters

The implementation provides several command-line parameters to customize the training process:

| Parameter | Default | Description |
|-----------|---------|-------------|
| n_epochs | 200 | Number of training epochs |
| batch_size | 64 | Size of training batches |
| lr | 0.0002 | Learning rate for Adam optimizer |
| b1 | 0.5 | Adam: decay of first order momentum |
| b2 | 0.999 | Adam: decay of second order momentum |
| latent_dim | 100 | Dimensionality of the latent space |
| n_classes | 10 | Number of classes (for MNIST) |
| img_size | 32 | Size of each image dimension |
| channels | 1 | Number of image channels |
| sample_interval | 400 | Interval between image sampling |

Sources: [implementations/cgan/cgan.py:19-31]()

## Loss Function

The implementation uses Mean Squared Error (MSE) as the adversarial loss function:

```python
adversarial_loss = torch.nn.MSELoss()
```

This is applied in two contexts:
1. **Generator Loss**: MSE between discriminator outputs for generated images and "real" labels (all ones)
2. **Discriminator Loss**: Average of MSE for real images (compared to ones) and MSE for fake images (compared to zeros)

Sources: [implementations/cgan/cgan.py:95](), [implementations/cgan/cgan.py:172-192]()

## Image Sampling and Visualization

During training, the implementation periodically generates a grid of images showing digits 0-9 to visualize training progress:

```mermaid
flowchart LR
    noise["Generate Random Noise"] --> arrangeLabels["Arrange Labels 0-9"]
    arrangeLabels --> generate["Generate Images with G(z, labels)"]
    generate --> saveGrid["Save as Grid Image"]
```

This sampling function creates a grid where each row corresponds to a specific digit class, allowing visual confirmation that the conditioning is working properly.

Sources: [implementations/cgan/cgan.py:129-137](), [implementations/cgan/cgan.py:202-204]()

## Usage Example

To train the CGAN model with default parameters, you can run:

```bash
python implementations/cgan/cgan.py
```

To customize the training process, you can specify command-line arguments like:

```bash
python implementations/cgan/cgan.py --n_epochs 100 --batch_size 128 --lr 0.0001
```

Generated images will be saved in the "images" directory, showing the progression of training and the model's ability to generate class-conditioned digits.

Sources: [implementations/cgan/cgan.py:17-32]()

---


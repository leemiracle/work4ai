<!-- source: DeepWiki mcp.deepwiki.com · repo eriklindernoren/PyTorch-GAN · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/logo.png](assets/logo.png)

</details>



This page provides instructions for setting up and starting to use the PyTorch-GAN repository. You'll learn how to install the required dependencies, understand the repository structure, and run your first GAN implementation. For detailed information about specific GAN architectures, please refer to [GAN Architecture Overview](#3).

Sources: [README.md:5-9]()

## System Requirements

To use this repository, you need:

- Python 3.x
- PyTorch
- Additional dependencies listed in `requirements.txt`

Sources: [README.md:46-49]()

## Installation

Follow these steps to install the repository and its dependencies:

```
git clone https://github.com/eriklindernoren/PyTorch-GAN
cd PyTorch-GAN/
sudo pip3 install -r requirements.txt
```

Sources: [README.md:46-49]()

## Repository Structure

The following diagram shows the organization of the PyTorch-GAN codebase:

```mermaid
graph TD
    root["PyTorch-GAN"] --> readme["README.md"]
    root --> implementations["implementations/"]
    root --> data["data/"]
    root --> assets["assets/"]
    root --> requirements["requirements.txt"]
    
    implementations --> image_gen["Image Generation GANs"]
    implementations --> img2img["Image-to-Image Translation GANs"]
    implementations --> super_res["Super-Resolution GANs"]
    implementations --> conditional["Conditional GANs"]
    
    image_gen --> gan_dir["gan/gan.py"]
    image_gen --> wgan_dir["wgan/wgan.py"]
    image_gen --> wgan_gp["wgan_gp/wgan_gp.py"]
    image_gen --> began["began/began.py"]
    
    img2img --> cyclegan["cyclegan/cyclegan.py"]
    img2img --> pix2pix["pix2pix/pix2pix.py"]
    img2img --> discogan["discogan/discogan.py"]
    img2img --> dualgan["dualgan/dualgan.py"]
    
    super_res --> srgan["srgan/srgan.py"]
    super_res --> esrgan["esrgan/esrgan.py"]
    
    conditional --> cgan["cgan/cgan.py"]
    conditional --> acgan["acgan/acgan.py"]
    conditional --> infogan["infogan/infogan.py"]
```

The repository is organized as follows:
- `implementations/`: Contains subdirectories for each GAN implementation, organized by type
- `data/`: Used for datasets (contains scripts for downloading datasets)
- `assets/`: Contains images like the repository logo and example outputs
- `requirements.txt`: Lists all the dependencies

Each GAN implementation has its own directory with a Python file implementing the specific architecture.

Sources: [README.md:10-44]()

## Running Your First GAN

To run a GAN implementation, navigate to its directory and execute the Python file. For example, to run the original GAN:

```
cd implementations/gan/
python3 gan.py
```

Each implementation's Python file often includes command-line arguments for customizing the training process.

Here's a table showing how to run some of the key implementations:

| GAN Type | Command |
|----------|---------|
| Basic GAN | `cd implementations/gan/`<br>`python3 gan.py` |
| ACGAN | `cd implementations/acgan/`<br>`python3 acgan.py` |
| CycleGAN | `cd implementations/cyclegan/`<br>`python3 cyclegan.py --dataset_name monet2photo` |
| Pix2Pix | `cd implementations/pix2pix/`<br>`python3 pix2pix.py --dataset_name facades` |

Sources: [README.md:62-67](), [README.md:290-296](), [README.md:450-453](), [README.md:550-554]()

## Working with Datasets

Many GAN implementations require specific datasets. The repository includes scripts in the `data/` directory to download common datasets:

For CycleGAN:

```
cd data/
bash download_cyclegan_dataset.sh monet2photo
cd ../implementations/cyclegan/
python3 cyclegan.py --dataset_name monet2photo
```

For Pix2Pix:

```
cd data/
bash download_pix2pix_dataset.sh facades
cd ../implementations/pix2pix/
python3 pix2pix.py --dataset_name facades
```

For BicycleGAN:

```
cd data/
bash download_pix2pix_dataset.sh edges2shoes
cd ../implementations/bicyclegan/
python3 bicyclegan.py
```

Sources: [README.md:123-128](), [README.md:290-296](), [README.md:550-554]()

## Common GAN Architecture

The following diagram illustrates the common components across all GAN implementations:

```mermaid
graph TD
    trainingScript["Training Script (gan.py)"] --> generator["Generator (nn.Module)"]
    trainingScript --> discriminator["Discriminator (nn.Module)"]
    trainingScript --> dataLoader["DataLoader (torch.utils.data.DataLoader)"]
    trainingScript --> lossFunction["Loss Function (adversarial_loss)"]
    trainingScript --> optimizer["Optimizer (torch.optim.Adam)"]
    
    generator --> genArchitectures["Generator Architectures"]
    genArchitectures --> g1["Conv2d-based Generator"]
    genArchitectures --> g2["ResidualBlock Generator"]
    genArchitectures --> g3["UNet Generator"]
    
    discriminator --> discArchitectures["Discriminator Architectures"]
    discArchitectures --> d1["Conv2d-based Discriminator"]
    discArchitectures --> d2["PatchGAN Discriminator"]
    
    lossFunction --> lossTypes["Loss Types"]
    lossTypes --> l1["Adversarial Loss (nn.BCELoss)"]
    lossTypes --> l2["Wasserstein Loss"]
    lossTypes --> l3["Cycle Consistency Loss (nn.L1Loss)"]
    lossTypes --> l4["Perceptual Loss (VGG)"]
    
    trainingScript --> sampleGen["Sample Generation (torchvision.utils.save_image)"]
    trainingScript --> modelSaving["Model Checkpointing (torch.save)"]
```

Sources: [README.md]() (based on common patterns across implementations)

## Generic GAN Training Process

The standard training process in all GANs follows this pattern:

```mermaid
flowchart TD
    start["Start Training"] --> loadData["Load Dataset (DataLoader)"]
    loadData --> initModels["Initialize Models (Generator, Discriminator)"]
    initModels --> initOptimizers["Initialize Optimizers (Adam, RMSprop)"]
    initOptimizers --> trainingLoop["Training Loop (epochs)"]
    
    subgraph "Training Loop"
        getDataBatch["Get Real Data Batch"] --> generateFake["Generate Fake Data (generator(z))"]
        generateFake --> trainDisc["Train Discriminator:
        1. Calculate real loss
        2. Calculate fake loss
        3. Calculate total loss
        4. Backpropagate & update weights"]
        
        trainDisc --> trainGen["Train Generator:
        1. Generate new fake data
        2. Calculate adversarial loss
        3. Calculate additional losses (if any)
        4. Backpropagate & update weights"]
        
        trainGen --> logSamples["Log Progress & Save Samples"]
        logSamples --> saveModels["Save Model Checkpoints"]
        saveModels --> nextEpoch{"Next Epoch?"}
        nextEpoch -->|"Yes"| getDataBatch
        nextEpoch -->|"No"| endTraining["End Training"]
    end
```

This diagram represents the core training loop that is common across all GAN implementations in the repository. The primary differences between implementations are in the network architectures, loss functions, and specific training techniques.

Sources: [README.md]() (based on standard GAN training practices)

## Next Steps

After getting started with the repository, you might want to:

1. Explore specific GAN implementations based on your application needs:
   - For basic image generation, see implementations like GAN, WGAN, or BEGAN
   - For image-to-image translation, try CycleGAN, Pix2Pix, or MUNIT
   - For super-resolution tasks, check SRGAN or ESRGAN

2. Train GANs on your own datasets by modifying the data loading code

3. Experiment with different architectures, loss functions, or hyperparameters

4. For a comprehensive overview of all implemented GANs, refer to [GAN Taxonomy](#4)

Sources: [README.md:10-44]()

---


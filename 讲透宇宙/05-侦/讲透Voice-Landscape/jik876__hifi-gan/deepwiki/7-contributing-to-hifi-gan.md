<!-- source: DeepWiki mcp.deepwiki.com · repo jik876/hifi-gan · page 7 Contributing to HiFi-GAN · fetched 2026-12-09 -->

# Contributing to HiFi-GAN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides guidelines for contributing to the HiFi-GAN project, a GAN-based model for efficient and high-fidelity speech synthesis. It covers development environment setup, code structure, contribution workflow, and coding standards. For an overview of the full system, see [HiFi-GAN Overview](#1).

## Development Environment Setup

Before you can contribute to HiFi-GAN, you need to set up your development environment:

1. **Prerequisites**:
   - Python 3.6 or higher
   - CUDA-capable GPU (for training)
   - Git

2. **Clone the Repository**:
   ```
   git clone https://github.com/jik876/hifi-gan.git
   cd hifi-gan
   ```

3. **Install Dependencies**:
   ```
   pip install -r requirements.txt
   ```

4. **Prepare Datasets**:
   - For training and testing, download the LJ Speech dataset
   - Extract and move all WAV files to `LJSpeech-1.1/wavs`

Sources: [README.md:25-30]()

## Code Structure

### HiFi-GAN Component Diagram

```mermaid
graph TD
    subgraph "ModelComponents"
        gen["Generator"]
        mpd["MultiPeriodDiscriminator"]
        msd["MultiScaleDiscriminator"]
    end
    
    subgraph "DataProcessing"
        mel["MelDataset"]
        spec["mel_spectrogram"]
    end
    
    subgraph "Execution"
        train["train.py"]
        infwav["inference.py"]
        infmel["inference_e2e.py"]
    end
    
    subgraph "Configuration"
        config["config_v*.json"]
    end
    
    config --> gen
    config --> mpd
    config --> msd
    config --> train
    
    mel --> train
    spec --> mel
    
    gen --> train
    mpd --> train
    msd --> train
    
    gen --> infwav
    gen --> infmel
```

Sources: [models.py](), [meldataset.py](), [train.py](), [inference.py](), [inference_e2e.py]()

### Key Files and Their Purposes

| File | Purpose |
|------|---------|
| `models.py` | Defines Generator (V1, V2, V3) and Discriminator architectures |
| `meldataset.py` | Handles loading and preprocessing of audio data |
| `train.py` | Implements the training loop, loss calculation, and optimization |
| `inference.py` | Converts WAV files to new WAV outputs using a trained model |
| `inference_e2e.py` | Generates WAV files from mel-spectrograms |
| `utils.py` | Contains utility functions for audio processing |
| `config_v*.json` | Configuration files for different model versions |

For more detailed information about the project structure, see [Project Structure](#1.2).

## Code Components in Detail

### Generator-Discriminator Relationship

```mermaid
graph TD
    subgraph "CodeEntities"
        genv1["Generator_v1"]
        genv2["Generator_v2"]
        genv3["Generator_v3"]
        resblock["ResBlock"]
        mpd["MultiPeriodDiscriminator"]
        msd["MultiScaleDiscriminator"]
        pdiscr["PeriodDiscriminator"]
        sdisc["ScaleDiscriminator"]
        featmatch["feature_matching_loss"]
        adversarial["generator_adv_loss"]
    end
    
    resblock --> genv1
    resblock --> genv2
    resblock --> genv3
    
    pdiscr --> mpd
    sdisc --> msd
    
    genv1 --- mpd
    genv1 --- msd
    genv2 --- mpd
    genv2 --- msd
    genv3 --- mpd
    genv3 --- msd
    
    mpd --> featmatch
    msd --> featmatch
    mpd --> adversarial
    msd --> adversarial
```

Sources: [models.py](), [train.py]()

## Contribution Workflow

### Contribution Process Diagram

```mermaid
flowchart TD
    subgraph "Setup"
        fork["Fork Repository"]
        clone["Clone Locally"]
    end
    
    subgraph "Development"
        update["Update Local Main"]
        branch["Create Feature Branch"]
        code["Implement Changes"]
        test["Run Tests"]
        commit["Commit Changes"]
    end
    
    subgraph "Submission"
        push["Push to Fork"]
        pr["Create Pull Request"]
        review["Address Review Feedback"]
        merge["Merge to Main"]
    end
    
    fork --> clone
    clone --> update
    update --> branch
    branch --> code
    code --> test
    test --> |"Pass"| commit
    test --> |"Fail"| code
    commit --> push
    push --> pr
    pr --> review
    review --> |"Changes Needed"| code
    review --> |"Approved"| merge
```

Sources: [README.md]()

### Steps to Contribute

1. **Fork the Repository**:
   - Click the "Fork" button on the HiFi-GAN GitHub repository

2. **Clone Your Fork**:
   ```
   git clone https://github.com/YOUR-USERNAME/hifi-gan.git
   cd hifi-gan
   ```

3. **Keep Your Fork Updated**:
   ```
   git remote add upstream https://github.com/jik876/hifi-gan.git
   git fetch upstream
   git checkout main
   git merge upstream/main
   ```

4. **Create a Feature Branch**:
   ```
   git checkout -b feature-name
   ```

5. **Make Your Changes**:
   - Implement your feature or fix
   - Follow the coding guidelines
   - Add or update tests as needed

6. **Test Your Changes**:
   - Run existing training/inference scripts to ensure functionality
   - Test your new functionality

7. **Commit Your Changes**:
   ```
   git add .
   git commit -m "Description of changes"
   ```

8. **Push to Your Fork**:
   ```
   git push origin feature-name
   ```

9. **Create a Pull Request**:
   - Go to the original HiFi-GAN repository
   - Click "New Pull Request"
   - Select "compare across forks"
   - Select your fork and branch

10. **Address Review Feedback**:
    - Make any requested changes
    - Push additional commits to the same branch

## Coding Guidelines

When contributing to HiFi-GAN, please follow these guidelines to maintain code quality and consistency:

### Code Style
- Follow PEP 8 conventions for Python code
- Use meaningful variable and function names
- Keep functions focused and not too long
- Use comments to explain complex logic

### Documentation
- Add docstrings to all functions and classes
- Include parameter descriptions and return value explanations
- Comment complex algorithms or implementations
- Update the README.md if your changes affect usage instructions

### Testing
- Test your changes with different model versions (V1, V2, V3)
- For model changes, test both training and inference
- For dataset changes, test with different audio formats/sampling rates

### Commit Messages
- Use clear, concise commit messages
- Start with a short summary line (50 chars or less)
- Reference issue numbers if applicable (e.g., "Fixes #123")

### Pull Requests
- Keep changes focused on a single concern
- Provide a clear description of the changes and their purpose
- Link to any related issues

## Areas for Contribution

There are several areas where contributions to HiFi-GAN are welcome:

### Model Improvements
- Enhancing generator or discriminator architectures
- Optimizing performance or reducing computational requirements
- Adding support for new audio formats or sampling rates

### Training Enhancements
- Improving training stability
- Reducing training time
- Adding support for new datasets

### Inference Optimization
- Accelerating inference speed
- Reducing memory usage
- Adding quantization support

### Documentation
- Improving code documentation
- Enhancing the README and wiki
- Adding tutorials or examples

### Testing
- Adding more comprehensive tests
- Implementing benchmarks
- Creating test datasets

## License Information

HiFi-GAN is released under the MIT License. By contributing to the project, you agree to license your contributions under the same license.

Key points of the MIT License:
- You can freely use, modify, distribute, and sell the code
- You must include the original copyright notice and license text
- The software is provided "as is" without warranty

Sources: [LICENSE:1-21]()

## Getting Help

If you need help with your contribution, you can:
- Review the existing codebase for examples
- Check the [Model Architecture](#2) documentation
- Review the training process in [Training Process](#4)
- For inference-related contributions, see [Inference](#5)

Remember that HiFi-GAN is designed to efficiently generate high-fidelity speech while maintaining fast sampling speed, so contributions that maintain or improve these qualities are particularly welcome.

Sources: [README.md:9-20]()
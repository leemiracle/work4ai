<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/echomimic_v2 · page 6 EMTD Dataset · fetched 2026-11-12 -->

# EMTD Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- EMTD_dataset/ref_imgs_by_FLUX/.gitkeep
- EMTD_dataset/ref_imgs_by_FLUX/man/.gitkeep
- README.md
- configs/prompts/infer_acc.yaml

</details>



## Purpose and Scope

The EMTD (EchoMimic Training Dataset) dataset is a specialized collection of data used for training and evaluating the EchoMimicV2 system, which generates audio-driven human animations. This document covers the dataset's structure, acquisition process, and usage within the EchoMimicV2 framework. For specific information about reference images organization and usage within the dataset, see [Reference Images](#6.1).

## Dataset Overview

EMTD is a comprehensive dataset designed specifically for training audio-driven animation models. It contains:

- Reference images of human subjects in various poses and backgrounds
- Audio samples in both English and Chinese languages
- Pose data to guide animation motion
- Processing scripts for dataset preparation

This dataset enables the EchoMimicV2 system to learn the relationships between audio inputs and corresponding human animations, allowing for the generation of expressive, synchronized movements.

Sources: [README.md:229-240]()

## Dataset Structure

The EMTD dataset is organized in a structured manner to facilitate efficient processing and usage.

```mermaid
graph TD
    subgraph "EMTD_dataset"
        A["download.py"] --- B["slice.sh"]
        B --- C["preprocess.py"]
        
        D["ref_imgs_by_FLUX/"] --- E["man/"]
        D --- F["other_categories/"]
    end
```

**Dataset File Organization**

The dataset consists of:

1. **Reference Images**: Stored in the `ref_imgs_by_FLUX` directory, categorized by subject type (e.g., "man")
2. **Audio Samples**: Audio files in various languages used to drive the animation
3. **Pose Data**: Motion information that guides the animation generation
4. **Processing Scripts**: Tools for downloading, slicing, and preprocessing the dataset

Sources: [EMTD_dataset/ref_imgs_by_FLUX/.gitkeep](), [EMTD_dataset/ref_imgs_by_FLUX/man/.gitkeep](), [README.md:229-240]()

## Acquisition Process

The dataset can be acquired and prepared for use with EchoMimicV2 by following a three-step process:

```mermaid
flowchart LR
    A["download.py"] -->|"Downloads raw dataset"| B["slice.sh"]
    B -->|"Segments data into\nmanageable chunks"| C["preprocess.py"]
    C -->|"Prepares final dataset\nfor model training"| D["Processed EMTD Dataset"]
```

**Dataset Acquisition Workflow**

1. **Download**: Use the download script to obtain the raw dataset files
   ```bash
   python ./EMTD_dataset/download.py
   ```

2. **Slice**: Segment the dataset into manageable chunks using the slice script
   ```bash
   bash ./EMTD_dataset/slice.sh
   ```

3. **Preprocess**: Process the raw data into the format required by EchoMimicV2
   ```bash
   python ./EMTD_dataset/preprocess.py
   ```

These steps prepare the dataset for use in training and evaluation workflows.

Sources: [README.md:229-240]()

## Integration with EchoMimicV2

The EMTD dataset is tightly integrated with the EchoMimicV2 system's architecture and workflow:

```mermaid
graph TD
    subgraph "EMTD_dataset"
        A["Reference Images"] 
        B["Audio Samples"]
        C["Pose Data"]
    end
    
    subgraph "EchoMimicV2Pipeline"
        D["VAE Encoder"]
        E["Reference UNet"]
        F["Audio Processor"]
        G["Pose Encoder"]
        H["Denoising UNet"]
        
        D --> E
        F --> H
        G --> H
        E --> H
    end
    
    A --> D
    B --> F
    C --> G
    
    H --> I["Generated Animation"]
```

**Dataset Integration Flow**

- **Reference Images**: Input to the VAE Encoder to provide appearance information
- **Audio Samples**: Processed by the Audio Processor (Whisper model) to extract features that drive animation
- **Pose Data**: Encoded by the Pose Encoder to guide the motion in generated animations

This integration allows EchoMimicV2 to generate animations that maintain the appearance of the reference image while exhibiting motion that corresponds to the audio input and follows the provided pose guidance.

Sources: [README.md:229-240](), [configs/prompts/infer_acc.yaml:17-41]()

## Usage in Training and Inference

The EMTD dataset is used for both training the EchoMimicV2 models and providing test cases for inference. The dataset components are organized to facilitate easy access during these workflows.

**Inference Examples**:

The `infer_acc.yaml` configuration file demonstrates how reference images, audio files, and pose data from the dataset are used together during inference:

```yaml
test_cases:
  "./assets/halfbody_demo/refimag/natural_bk_openhand/0014.png":
    - "./assets/halfbody_demo/audio/chinese/echomimicv2_woman.wav"
    - "./assets/halfbody_demo/pose/01/"
  "./assets/halfbody_demo/refimag/natural_bk_openhand/0077.png":
    - "./assets/halfbody_demo/audio/chinese/ultraman.wav"
    - "./assets/halfbody_demo/pose/ultraman/"
```

Each test case consists of:
1. A reference image path
2. Associated audio file path
3. Corresponding pose data directory path

This format enables systematic testing and evaluation of the model's performance on diverse inputs.

Sources: [configs/prompts/infer_acc.yaml:17-41]()

## Conclusion

The EMTD dataset is a critical component of the EchoMimicV2 system, providing the necessary data for training models to generate audio-driven human animations. Through its structured organization and comprehensive processing scripts, it enables effective model training and evaluation. The dataset's components—reference images, audio samples, and pose data—work together to create expressive, synchronized animations that maintain the appearance of the reference subject while responding appropriately to audio inputs.

For more details on reference images specifically, please refer to the [Reference Images](#6.1) page.

---


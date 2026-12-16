<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/maxim · page 4 Using MAXIM · fetched 2026-11-24 -->

# Using MAXIM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [maxim/predict.py](maxim/predict.py)

</details>



This document provides a comprehensive guide on how to use the MAXIM (Multi-Axis MLP for Image Processing) system for various image processing tasks. You'll learn about the available interfaces, supported tasks, and step-by-step instructions for processing images using MAXIM.

For an overview of the MAXIM architecture, see [Overview](#1). For installation instructions, see [Installation and Setup](#2). For specific image processing tasks, see [Image Processing Tasks](#3).

## Interfaces for Using MAXIM

MAXIM provides several interfaces for using its image processing capabilities:

MAXIM Usage Interfaces:
```mermaid
graph TD
    InputImage["Input Image"] --> Methods
    
    subgraph "Methods for Using MAXIM"
        Methods --> CLI["Command Line Interface\nrun_eval.py"]
        Methods --> API["Python API\npredict.py"]
        Methods --> Demo["Interactive Demos"]
        
        Demo --> Colab["Colab Notebook"]
        Demo --> Replicate["Replicate Web Demo"]
        Demo --> HF["Hugging Face Spaces"]
    end
    
    CLI --> Processing
    API --> Processing
    Demo --> Processing
    
    subgraph "Processing"
        Processing --> Preprocess["Preprocessing\npadding, normalization"]
        Preprocess --> ModelInference["Model Inference"]
        ModelInference --> Postprocess["Postprocessing\nunpadding, clipping"]
    end
    
    Postprocess --> OutputImage["Output Image"]
```

Sources: [README.md:104-171](). [maxim/predict.py:85-148]()

### Command Line Interface

The `run_eval.py` script provides a command-line interface for running inference on images:

```bash
python3 maxim/run_eval.py --task <TASK> --ckpt_path <CHECKPOINT_PATH> \
  --input_dir <INPUT_DIRECTORY> --output_dir <OUTPUT_DIRECTORY> --has_target=False
```

Parameters:
- `--task`: Image processing task (Denoising, Deblurring, Deraining, Dehazing, Enhancement)
- `--ckpt_path`: Path to the pre-trained model checkpoint
- `--input_dir`: Directory containing input images
- `--output_dir`: Directory to save output images
- `--has_target`: Whether input directory contains target images (default: False)

Sources: [README.md:104-171]()

### Prediction API

For programmatic use, MAXIM provides a Python API through the `predict.py` module:

```python
from maxim.predict import Predictor

predictor = Predictor()
predictor.setup()

output_path = predictor.predict(
    model="Image Denoising",
    image="path/to/input/image.jpg"
)
```

The `predict` method takes:
- `model`: Selected model type (string)
- `image`: Path to the input image

Available model options:
| Model Type | Description |
|------------|-------------|
| Image Denoising | For removing noise from images |
| Image Deblurring (GoPro) | For removing blur trained on GoPro dataset |
| Image Deblurring (REDS) | For removing blur trained on REDS dataset |
| Image Deblurring (RealBlur_R) | For removing blur from RealBlur_R dataset |
| Image Deblurring (RealBlur_J) | For removing blur from RealBlur_J dataset |
| Image Deraining (Rain streak) | For removing rain streaks |
| Image Deraining (Rain drop) | For removing rain drops |
| Image Dehazing (Indoor) | For removing haze from indoor scenes |
| Image Dehazing (Outdoor) | For removing haze from outdoor scenes |
| Image Enhancement (Low-light) | For enhancing low-light images |
| Image Enhancement (Retouching) | For photo retouching |

Sources: [maxim/predict.py:41-148]()

### Interactive Demos

MAXIM offers several interactive demos:

1. **Colab Notebook**: An interactive Python notebook for trying MAXIM
   - Access via the "Open In Colab" badge in the README
   
2. **Replicate Web Demo**: A web interface for quickly testing MAXIM
   - Allows uploading your own images

3. **Hugging Face Spaces**: Task-specific demos
   - Separate demos available for denoising, deblurring, deraining, dehazing, and enhancement

Sources: [README.md:46-59]()

## Image Processing Pipeline

MAXIM processes images through the following standard pipeline:

```mermaid
flowchart LR
    Input["Input Image"] --> Preprocessing
    
    subgraph "Preprocessing"
        Preprocessing --> Norm["Normalize to [0,1]"]
        Norm --> EvenPad["make_shape_even()"]
        EvenPad --> ModPad["mod_padding_symmetric()"]
        ModPad --> BatchDim["Add Batch Dimension"]
    end
    
    BatchDim --> Model["MAXIM Model Inference"]
    
    Model --> Postprocessing
    
    subgraph "Postprocessing"
        Postprocessing --> Extract["Extract Output"]
        Extract --> Unpad["Remove Padding"]
        Unpad --> Clip["Clip to [0,1]"]
        Clip --> Scale["Scale to [0,255]"]
    end
    
    Scale --> Output["Output Image"]
```

Sources: [maxim/predict.py:112-146]()

### Key Processing Steps

1. **Preprocessing**:
   - The input image is normalized to the range [0, 1]
   - `make_shape_even()` pads images to have even dimensions
   - `mod_padding_symmetric()` adds padding to make dimensions multiples of 64
   - Batch dimension is added to match model input requirements

2. **Model Inference**:
   - The appropriate MAXIM model processes the image based on the selected task

3. **Postprocessing**:
   - Multi-scale outputs are handled
   - Padding is removed to restore original dimensions
   - Pixel values are clipped to [0, 1] and scaled to [0, 255]

Sources: [maxim/predict.py:112-146]()

## Tasks and Models

MAXIM provides pre-trained models for different image processing tasks:

```mermaid
graph TD
    subgraph "TaskModelMapping"
        subgraph "Image Processing Tasks"
            Denoising["Denoising\nSIDD, DND"]
            Deblurring["Deblurring\nGoPro, HIDE, REDS, RealBlur"]
            Deraining["Deraining\nRain13k, Raindrop"]
            Dehazing["Dehazing\nRESIDE-Indoor, RESIDE-Outdoor"]
            Enhancement["Enhancement\nLOL, FiveK"]
        end
        
        subgraph "Pre-trained Models"
            MAXIM3S["MAXIM-3S\n22.2M params, 339G FLOPs"]
            MAXIM2S["MAXIM-2S\n14.1M params, 216G FLOPs"]
        end
        
        MAXIM3S --> Denoising
        MAXIM3S --> Deblurring
        MAXIM2S --> Deraining
        MAXIM2S --> Dehazing
        MAXIM2S --> Enhancement
    end
```

Sources: [README.md:80-99]()

## Code Component Relationships

The following diagram shows the relationships between the main MAXIM code components:

```mermaid
graph TD
    subgraph "MAXIMCodeStructure"
        subgraph "User Interfaces"
            RunEval["run_eval.py\nCommand Line Interface"]
            PredictAPI["predict.py\nPrediction API"]
            Demos["Interactive Demos\nColab, Replicate, HF Spaces"]
        end
        
        subgraph "Core Implementation"
            Model["Model Implementation\nmodels/maxim.py"]
            ModelVariants["Model Variants Dict\n_MODEL_VARIANT_DICT"]
            PreprocessUtils["Preprocessing Utilities\nmake_shape_even(), mod_padding_symmetric()"]
            ModelConfigs["Model Configurations\n_MODEL_CONFIGS"]
        end
        
        RunEval --> Model
        RunEval --> ModelVariants
        RunEval --> PreprocessUtils
        
        PredictAPI --> Model
        PredictAPI --> ModelVariants
        PredictAPI --> PreprocessUtils
        PredictAPI --> ModelConfigs
        
        Demos --> PredictAPI
    end
```

Sources: [maxim/predict.py:28-39](), [README.md:107-170]()

## Task-Specific Usage

### Denoising

To run image denoising using the command line:

```bash
python3 maxim/run_eval.py --task Denoising --ckpt_path ${SIDD_CKPT_PATH} \
  --input_dir maxim/images/Denoising --output_dir maxim/images/Results --has_target=False
```

Model details:
- Variant: MAXIM-3S
- Parameters: 22.2M
- FLOPs: 339G
- Datasets: SIDD, DND

Sources: [README.md:107-113]()

### Deblurring

To run image deblurring using the command line:

```bash
python3 maxim/run_eval.py --task Deblurring --ckpt_path ${GOPRO_CKPT_PATH} \
  --input_dir maxim/images/Deblurring --output_dir maxim/images/Results --has_target=False
```

Multiple checkpoint options:
- GoPro
- HIDE
- REDS
- RealBlur-R
- RealBlur-J

Model details:
- Variant: MAXIM-3S
- Parameters: 22.2M
- FLOPs: 339G

Sources: [README.md:116-122]()

### Deraining

To run rain streak removal:

```bash
python3 maxim/run_eval.py --task Deraining --ckpt_path ${RAIN13K_CKPT_PATH} \
  --input_dir maxim/images/Deraining --output_dir maxim/images/Results --has_target=False
```

To run rain drop removal:

```bash
python3 maxim/run_eval.py --task Deraining --ckpt_path ${RAINDROP_CKPT_PATH} \
  --input_dir maxim/images/Deraining --output_dir maxim/images/Results --has_target=False
```

Model details:
- Variant: MAXIM-2S
- Parameters: 14.1M
- FLOPs: 216G

Sources: [README.md:125-138]()

### Dehazing

To run indoor dehazing:

```bash
python3 maxim/run_eval.py --task Dehazing --ckpt_path ${REDISE_INDOOR_CKPT_PATH} \
  --input_dir maxim/images/Dehazing --output_dir maxim/images/Results --has_target=False
```

To run outdoor dehazing:

```bash
python3 maxim/run_eval.py --task Dehazing --ckpt_path ${REDISE_OUTDOOR_CKPT_PATH} \
  --input_dir maxim/images/Dehazing --output_dir maxim/images/Results --has_target=False
```

Model details:
- Variant: MAXIM-2S
- Parameters: 14.1M
- FLOPs: 216G

Sources: [README.md:141-154]()

### Enhancement

To run low-light enhancement:

```bash
python3 maxim/run_eval.py --task Enhancement --ckpt_path ${LOL_CKPT_PATH} \
  --input_dir maxim/images/Enhancement --output_dir maxim/images/Results --has_target=False
```

To run photo retouching:

```bash
python3 maxim/run_eval.py --task Enhancement --ckpt_path ${FIVEK_CKPT_PATH} \
  --input_dir maxim/images/Enhancement --output_dir maxim/images/Results --has_target=False
```

Model details:
- Variant: MAXIM-2S
- Parameters: 14.1M
- FLOPs: 216G

Sources: [README.md:157-170]()

## Practical Examples

### Example 1: Using the Command Line Interface

To denoise an image using MAXIM from the command line:

1. Download the SIDD denoising checkpoint
2. Place your noisy images in an input directory
3. Run:
   ```bash
   python3 maxim/run_eval.py --task Denoising --ckpt_path path/to/sidd_checkpoint.npz \
     --input_dir path/to/input_images --output_dir path/to/output_directory --has_target=False
   ```
4. Find the denoised results in your output directory

Sources: [README.md:107-113]()

### Example 2: Using the Python API

To deblur an image using the MAXIM Python API:

```python
from maxim.predict import Predictor

# Initialize the predictor
predictor = Predictor()
predictor.setup()

# Process an image
output_path = predictor.predict(
    model="Image Deblurring (GoPro)",
    image="path/to/blurry_image.jpg"
)

# output_path now contains the path to the deblurred image
print(f"Processed image saved to: {output_path}")
```

Sources: [maxim/predict.py:85-148]()

### Example 3: Using Interactive Demos

For quick testing without local installation:

1. Open the [Colab Notebook](https://colab.research.google.com/github/google-research/maxim/blob/master/colab_inference_demo.ipynb)
2. Upload your image
3. Select the desired processing task
4. Run the notebook cells to process your image
5. Download the result

Alternatively, use the Replicate web demo for a simpler interface with similar functionality.

Sources: [README.md:46-59]()

## Performance and Requirements

- **Hardware Requirements**: 
  - GPU recommended for faster processing
  - Memory requirements increase with image resolution

- **Model Performance**:
  - MAXIM-3S (22.2M params, 339G FLOPs): Used for denoising and deblurring
  - MAXIM-2S (14.1M params, 216G FLOPs): Used for deraining, dehazing, and enhancement
  - Processing time depends on image size and hardware capabilities

Sources: [README.md:80-99]()

---


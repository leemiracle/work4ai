<!-- source: DeepWiki mcp.deepwiki.com · repo junyanz/pytorch-CycleGAN-and-pix2pix · page 7 Testing · fetched 2026-11-19 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [options/test_options.py](options/test_options.py)
- [scripts/test_before_push.py](scripts/test_before_push.py)
- [test.py](test.py)

</details>



This page provides a comprehensive guide to the testing/inference system in the pytorch-CycleGAN-and-pix2pix codebase. Testing refers to the process of using a trained model to perform image-to-image translation on new images. For information about training models, see [Training](#5).

## 1. Testing Overview

The testing system allows users to apply trained CycleGAN or pix2pix models to translate images. The primary entry point is the `test.py` script, which handles model loading, image processing, and result visualization.

```mermaid
flowchart TD
    subgraph "Testing System Overview"
        A["test.py"] --> B["Parse Options"]
        B --> C["Create Dataset"]
        C --> D["Create Model"]
        D --> E["Setup Model\n(Load Networks)"]
        E --> F["Create HTML Page"]
        F --> G["Testing Loop"]
        G --> H["model.set_input()"]
        H --> I["model.test()"]
        I --> J["Get Visuals"]
        J --> K["Save Results"]
    end
```

Sources: [test.py:42-80]()

## 2. Test Options

Test options are managed through the `TestOptions` class, which inherits from `BaseOptions` and adds testing-specific parameters.

### 2.1 Test-Specific Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--results_dir` | string | `./results/` | Directory where results are saved |
| `--aspect_ratio` | float | 1.0 | Aspect ratio of result images |
| `--phase` | string | `test` | Dataset phase to use (train, val, test) |
| `--eval` | boolean flag | False | Use evaluation mode during testing |
| `--num_test` | int | 50 | Number of test images to process |

Additionally, the `TestOptions` class sets some default values:
- Sets model to 'test' by default
- Sets `load_size` equal to `crop_size` to avoid unwanted cropping

Sources: [options/test_options.py:1-23]()

### 2.2 Inherited Base Options

Test options inherit common parameters from `BaseOptions`, including:

- **Basic parameters**: `--dataroot`, `--name`, `--gpu_ids`, `--checkpoints_dir`
- **Model parameters**: `--model`, `--input_nc`, `--output_nc`, `--netG`, `--netD`
- **Dataset parameters**: `--dataset_mode`, `--direction`, `--batch_size`

Sources: [options/base_options.py:22-56]()

## 3. Testing Workflow

The testing process follows a structured workflow that loads models, processes images, and saves results.

```mermaid
sequenceDiagram
    participant User
    participant TestScript as "test.py"
    participant Options as "TestOptions"
    participant Dataset as "Dataset"
    participant Model as "Model"
    participant HTML as "HTML Visualizer"
    
    User->>TestScript: Run test.py with options
    TestScript->>Options: Parse options
    Options-->>TestScript: Return opt
    
    TestScript->>TestScript: Set hardcoded parameters
    Note over TestScript: Set num_threads=0, batch_size=1, etc.
    
    TestScript->>Dataset: create_dataset(opt)
    Dataset-->>TestScript: Return dataset
    
    TestScript->>Model: create_model(opt)
    Model-->>TestScript: Return model
    TestScript->>Model: setup(opt)
    
    TestScript->>HTML: Create webpage
    
    loop For each image
        TestScript->>Dataset: Get next data
        Dataset-->>TestScript: Return data
        TestScript->>Model: set_input(data)
        TestScript->>Model: test()
        TestScript->>Model: get_current_visuals()
        Model-->>TestScript: Return visuals
        TestScript->>Model: get_image_paths()
        Model-->>TestScript: Return paths
        TestScript->>HTML: save_images(visuals, paths)
    end
    
    TestScript->>HTML: Save HTML page
```

Sources: [test.py:42-80]()

### 3.1 Hard-coded Parameters

The test script sets several parameters automatically to ensure proper testing:

```python
opt.num_threads = 0    # test code only supports single-thread loading
opt.batch_size = 1     # test code only supports batch size of 1
opt.serial_batches = True  # disables data shuffling
opt.no_flip = True     # disables image flipping
opt.display_id = -1    # disables Visdom display
```

These settings ensure deterministic results and compatibility with the testing pipeline.

Sources: [test.py:44-49]()

## 4. Testing Different Models

The codebase supports testing various model configurations for different image translation tasks.

### 4.1 Testing CycleGAN Models

CycleGAN can be tested in two ways:

1. **Testing both directions** (A→B and B→A):
   - Uses the `cycle_gan` model
   - Requires both source and target test images

2. **Testing one direction only** (A→B or B→A):
   - Uses the `test` model
   - Automatically sets `dataset_mode` to `single`
   - Only requires images from the source domain

Example commands:

```bash
# Test both directions
python test.py --dataroot ./datasets/maps --name maps_cyclegan --model cycle_gan

# Test one direction only
python test.py --dataroot datasets/horse2zebra/testA --name horse2zebra_pretrained --model test --no_dropout
```

Sources: [test.py:10-19]()

### 4.2 Testing Pix2Pix Models

Pix2Pix models require paired images for testing:

```bash
python test.py --dataroot ./datasets/facades --name facades_pix2pix --model pix2pix --direction BtoA
```

The `--direction` parameter determines the translation direction:
- `AtoB`: Translate from A domain to B domain
- `BtoA`: Translate from B domain to A domain

Sources: [test.py:22-23]()

## 5. Result Visualization and Output

The testing system automatically generates an HTML page with the test results for easy visualization.

### 5.1 Output Structure

```mermaid
flowchart LR
    subgraph "Results Directory Structure"
        A["results_dir\n(./results)"] --> B["experiment_name\n(opt.name)"]
        B --> C["phase_epoch\n(test_latest)"]
        C --> D["index.html"]
        C --> E["images/"]
        E --> F["real_A.png\nfake_B.png\netc."]
    end
```

The system creates:
- A main HTML file (`index.html`)
- An `images` directory containing all generated and input images
- Each image is named according to its type (e.g., `real_A`, `fake_B`, etc.)

Sources: [test.py:59-64](), [test.py:79-80]()

### 5.2 Viewing Results

Results can be viewed by:
1. Opening the generated HTML file in a web browser
2. Examining the saved images directly
3. Optionally viewing on Weights & Biases if `--use_wandb` is enabled

Sources: [test.py:54-57](), [test.py:79-80]()

## 6. Advanced Testing Options

### 6.1 Evaluation Mode

The `--eval` option allows testing using the model's evaluation mode:

```bash
python test.py --dataroot ./datasets/facades --name facades_pix2pix --model pix2pix --eval
```

This affects layers like BatchNorm and Dropout:
- For pix2pix: Can significantly impact results as it uses BatchNorm and Dropout
- For CycleGAN: Minimal impact as it uses InstanceNorm without Dropout

Sources: [test.py:65-69]()

### 6.2 Limiting Test Images

By default, the test script processes 50 images. This can be adjusted with `--num_test`:

```bash
python test.py --dataroot ./datasets/facades --name facades_pix2pix --model pix2pix --num_test 100
```

Sources: [options/test_options.py:17](), [test.py:70-72]()

### 6.3 Image Aspect Ratio

The aspect ratio of the output images can be controlled with the `--aspect_ratio` option:

```bash
python test.py --dataroot ./datasets/facades --name facades_pix2pix --model pix2pix --aspect_ratio 0.75
```

Sources: [options/test_options.py:13](), [test.py:79]()

## 7. Test Model Implementation

When testing CycleGAN models with the `--model test` option, the system uses the simplified `TestModel` class that only implements the generator part of the network for efficient inference.

```mermaid
classDiagram
    BaseModel <|-- TestModel
    
    class BaseModel {
        <<abstract>>
        +setup(opt)
        +set_input(input)
        +forward()
        +test()
    }
    
    class TestModel {
        +netG: Generator
        +set_input(input)
        +forward()
        +test()
    }
```

This implementation only loads the generator network (G) for the specified direction, making testing faster and more memory-efficient.

Sources: [test.py:16-19]()

## Summary

The testing system provides a flexible and user-friendly way to apply trained CycleGAN and pix2pix models to new images. By using the appropriate command-line options, users can control various aspects of the testing process, from image selection to output formatting.

---


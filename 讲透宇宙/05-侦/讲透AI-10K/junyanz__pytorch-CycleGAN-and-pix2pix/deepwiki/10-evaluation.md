<!-- source: DeepWiki mcp.deepwiki.com · repo junyanz/pytorch-CycleGAN-and-pix2pix · page 10 Evaluation · fetched 2026-11-19 -->

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README_es.md](docs/README_es.md)
- [docs/qa.md](docs/qa.md)
- [docs/tips.md](docs/tips.md)

</details>



This page documents the evaluation methods and metrics used in the pytorch-CycleGAN-and-pix2pix repository. It explains how to quantitatively and qualitatively assess the performance of trained image-to-image translation models. For information about testing procedures and inference, see [Testing](#6).

## Overview of Evaluation Approaches

Evaluating GANs and image-to-image translation models is challenging because traditional pixel-wise metrics often don't capture perceptual quality. The repository provides several approaches:

```mermaid
flowchart TD
    subgraph "Evaluation Methods"
        direction TB
        A["Qualitative Evaluation"] --> A1["Visual Inspection"]
        A --> A2["HTML Results Pages"]
        A --> A3["Visdom Visualization"]
        
        B["Quantitative Evaluation"] --> B1["Task-Specific Metrics"]
        B1 --> B11["FCN-Score (Cityscapes)"]
        B1 --> B12["User Studies"]
        
        B --> B2["Standard GAN Metrics"]
        B2 --> B21["FID"]
        B2 --> B22["Others (LPIPS, etc.)"]
    end
```

Sources: [docs/qa.md:97-102](), [docs/qa.md:92-93]()

## Qualitative Evaluation

The most basic form of evaluation is visual inspection of the generated results. The repository automatically generates HTML pages to help with visual comparison:

1. During testing, results are saved to `./results/[experiment_name]/` 
2. An HTML page is created that allows side-by-side comparison of inputs and outputs
3. The Visdom server can also be used during training to visualize progress

For optimal qualitative assessment:

- Examine a diverse set of test examples
- Look for common artifacts (checkerboard patterns, color shifts)
- Compare identity preservation in the output
- For unpaired translation, check if the style was transferred without changing the content

Sources: [docs/tips.md:7-9]()

## Quantitative Evaluation

### FCN-Score for Cityscapes Dataset

The repository includes a specialized evaluation method for the labels→photos task on the Cityscapes dataset. This approach uses a pre-trained FCN-8s semantic segmentation model to evaluate how well synthetic photos can be mapped back to semantic labels.

```mermaid
flowchart LR
    subgraph "Cityscapes Evaluation Pipeline"
        direction LR
        A["Generated Images"] --> B["FCN-8s Model"]
        B --> C["Semantic Segmentation"]
        C --> D["Compare with GT Labels"]
        D --> E["Compute Metrics:<br>- Mean pixel accuracy<br>- Mean class accuracy<br>- Mean class IoU"]
    end
```

To run the Cityscapes evaluation:

1. Download the pre-trained FCN-8s model:
   ```bash
   bash ./scripts/eval_cityscapes/download_fcn8s.sh
   ```

2. Add the evaluation code to your Python path:
   ```bash
   export PYTHONPATH=${PYTHONPATH}:./scripts/eval_cityscapes/
   ```

3. Run the evaluation script:
   ```bash
   python ./scripts/eval_cityscapes/evaluate.py \
       --cityscapes_dir /path/to/original/cityscapes/dataset/ \
       --result_dir /path/to/your/predictions/ \
       --output_dir /path/to/output/directory/
   ```

The script generates a text file with metrics including:
- Mean pixel accuracy
- Mean class accuracy
- Mean class IoU (Intersection over Union)
- Per-class accuracy and IoU for all 19 classes

**Important Notes:**
- The FCN model was trained on 256×256 images, which are upsampled to 1024×2048 for evaluation
- Your test results should be 256×256, which will be automatically upsampled by the evaluation code
- Be careful not to change the aspect ratio of original images during training

Sources: [scripts/eval_cityscapes/evaluate.py:17-66](), [docs/tips.md:59-74]()

### Implementation Details

The evaluation process for Cityscapes involves several steps:

1. Loading the pre-trained FCN-8s model with Caffe
2. Processing each generated image in the validation set
3. Computing a confusion matrix (histogram) between predicted and ground truth labels
4. Calculating evaluation metrics from this histogram

The key functions involved in this process are:

| Function | Purpose |
|----------|---------|
| `evaluate.main()` | Main evaluation loop |
| `segrun()` | Runs the FCN-8s model on an input image |
| `fast_hist()` | Creates a confusion matrix from predicted and ground truth labels |
| `get_scores()` | Calculates evaluation metrics from the confusion matrix |

Sources: [scripts/eval_cityscapes/evaluate.py:21-67](), [scripts/eval_cityscapes/util.py:17-42]()

## General GAN Evaluation Metrics

Beyond task-specific metrics, there are several general approaches to evaluate GANs that are commonly used with this codebase:

### Fréchet Inception Distance (FID)

FID is a popular metric that measures the distance between the feature distributions of real and generated images using an Inception network. Lower FID values indicate better quality and more realistic image generation.

While not directly implemented in the repository, many researchers use this metric when reporting results with models trained using this codebase.

### User Studies

For applications where perceptual quality is paramount, user studies remain one of the most reliable evaluation methods. The CycleGAN paper used:

- Forced-choice perceptual studies (A/B tests)
- "Real vs. Fake" tests to measure photorealism

When conducting user studies:
- Use Amazon Mechanical Turk or similar platforms
- Present images for limited time (e.g., 1 second)
- Collect responses from multiple participants
- Report statistical significance of results

Sources: [docs/qa.md:97-102]()

## Best Practices for Evaluation

### Loss Curves and Training Dynamics

It's important to note that loss curves alone aren't very informative for GAN evaluation:

- GAN losses typically oscillate during training and don't reliably converge
- For DCGAN and LSGAN objectives, G and D losses going up and down is normal
- Periodically generate samples to visually check progress rather than relying solely on loss values

### Custom Evaluation for Specific Applications

For specialized applications, consider domain-specific metrics:

- For style transfer: style and content similarity metrics
- For super-resolution: PSNR, SSIM
- For medical applications: domain-specific accuracy metrics

Sources: [docs/qa.md:41-42](), [docs/qa.md:46-47](), [docs/tips.md:46-47]()

## Edge Detection for Image Processing and Evaluation

The repository includes scripts for extracting edges from photos, which can be useful for certain evaluation tasks or as part of data preprocessing:

```mermaid
flowchart LR
    subgraph "Edge Detection Pipeline"
        A["Input Image"] --> B["HED Edge Detection<br>(batch_hed.py)"]
        B --> C["Edge Map (.mat file)"]
        C --> D["Post-processing<br>(PostprocessHED.m)"]
        D --> E["Final Simplified Edges"]
    end
```

To extract edges:

1. Set up the HED edge detection environment following instructions in `batch_hed.py`
2. Run the batch processing script:
   ```bash
   python batch_hed.py --images_dir=/path/to/photos/ --hed_mat_dir=/path/to/output/
   ```
3. Run MATLAB post-processing for edge simplification:
   ```matlab
   PostprocessHED.m
   ```

Sources: [scripts/edges/batch_hed.py:1-81](), [docs/tips.md:56-57]()

## Selecting the Right Evaluation Method

When evaluating models from this repository, consider:

1. **Task and dataset specifics**: Use specialized metrics when available (e.g., FCN-score for Cityscapes)
2. **Target application**: Prioritize metrics most relevant to your end use
3. **Computational resources**: Some metrics (FID) can be computationally expensive
4. **Perceptual quality**: For creative applications, visual inspection or user studies may be most appropriate

Remember that GANs and image-to-image translation models are often used for creative applications where subjective quality is hard to quantify automatically.

Sources: [docs/qa.md:97-102]()

---


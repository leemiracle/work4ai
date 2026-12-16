<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/multinerf · page 5 Preprocessing Tools · fetched 2026-11-24 -->

# Preprocessing Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/local_colmap_and_resize.sh](scripts/local_colmap_and_resize.sh)

</details>



This page documents the preprocessing tools available in the MultiNeRF repository that help prepare raw image data for training NeRF models. These tools focus on two main preprocessing tasks: camera pose estimation using COLMAP and image preparation (resizing). For information about actually using these preprocessed datasets during training, see [Using Custom Datasets](#2.3).

## Overview

Before training a Neural Radiance Field (NeRF) on a set of captured images, two critical preprocessing steps must be performed:

1. **Camera pose estimation**: Calculate the position and orientation of the camera for each input image
2. **Image resizing**: Create multiple resolution versions of the input images to support multi-resolution training

The MultiNeRF repository provides tools that automate these preprocessing steps, primarily through the `local_colmap_and_resize.sh` script.

```mermaid
flowchart TD
    A["Raw Images"] --> B["local_colmap_and_resize.sh"]
    B --> C["Camera Poses (COLMAP)"]
    B --> D["Multi-resolution Images"]
    
    C --> E["Dataset Ready for Training"]
    D --> E
    
    E --> F["MultiNeRF Training"]
```

Sources: [README.md:62-91](), [scripts/local_colmap_and_resize.sh:1-93]()

## COLMAP Integration

The preprocessing tools integrate [COLMAP](https://colmap.github.io/), an open-source Structure-from-Motion (SfM) pipeline, to reconstruct camera poses from input images.

### COLMAP Workflow

The COLMAP integration follows these steps:

```mermaid
flowchart TD
    A["Input Images"] --> B["Feature Extraction"]
    B --> C["Feature Matching"]
    C --> D["Bundle Adjustment"]
    D --> E["Sparse Reconstruction"]
    
    subgraph "COLMAP Pipeline"
        B
        C
        D
    end
    
    F["colmap feature_extractor"] --> B
    G["colmap exhaustive_matcher"] --> C
    H["colmap mapper"] --> D
```

1. **Feature extraction**: Extract SIFT features from all images
2. **Feature matching**: Match features between image pairs
3. **Bundle adjustment**: Solve for camera parameters and sparse 3D points

This process results in camera parameters (intrinsics and extrinsics) stored in the COLMAP sparse reconstruction format.

Sources: [scripts/local_colmap_and_resize.sh:29-62]()

### Camera Models

The preprocessing script supports different camera models through COLMAP:

| Camera Model | Description | Use Case |
| --- | --- | --- |
| OPENCV | Perspective pinhole camera with radial and tangential distortion | Default, works for most standard cameras |
| OPENCV_FISHEYE | Fisheye camera model | Better for wide-angle/fisheye lenses |

You can specify the camera model when running the preprocessing script:

```
bash scripts/local_colmap_and_resize.sh my_dataset_dir OPENCV_FISHEYE
```

Sources: [README.md:101-106](), [scripts/local_colmap_and_resize.sh:22]()

### Large Dataset Handling

For datasets with more than ~500 images, the script includes a commented-out alternative to the exhaustive matcher - the vocabulary tree matcher. This is more efficient for large datasets but requires downloading an external vocabulary tree file.

Sources: [scripts/local_colmap_and_resize.sh:43-50]()

## Image Preparation

After calculating camera poses, the preprocessing script creates multiple downsampled versions of the original images:

```mermaid
flowchart LR
    A["Original Images\n(images/)"] --> B["2× Downsampled\n(images_2/)"]
    A --> C["4× Downsampled\n(images_4/)"]
    A --> D["8× Downsampled\n(images_8/)"]
    
    B -- "mogrify -resize 50%" --> B
    C -- "mogrify -resize 25%" --> C
    D -- "mogrify -resize 12.5%" --> D
```

These downsampled versions serve several purposes:
- Allow training at lower resolutions for faster iteration
- Enable progressive training from coarse to fine detail
- Support multi-resolution techniques in mip-NeRF 360

The resizing is performed using the `mogrify` command (part of ImageMagick) with parallel processing to speed up the operation.

Sources: [README.md:100-101](), [scripts/local_colmap_and_resize.sh:75-93]()

## File Structure

The preprocessing tools expect and produce a specific file structure:

```mermaid
flowchart TD
    A["my_dataset_dir/"] --> B["images/"]
    A --> C["images_2/"]
    A --> D["images_4/"]
    A --> E["images_8/"]
    A --> F["sparse/0/"]
    A --> G["database.db"]
    
    B --> B1["image1.jpg"]
    B --> B2["image2.jpg"]
    B --> B3["..."]
    
    F --> F1["cameras.bin"]
    F --> F2["images.bin"]
    F --> F3["points3D.bin"]
    
    subgraph "Input (Required)"
        B
    end
    
    subgraph "Output (Generated)"
        C
        D
        E
        F
        G
    end
```

**Required input**:
- `my_dataset_dir/images/` - Directory containing all original input images

**Generated output**:
- `my_dataset_dir/sparse/0/` - COLMAP sparse reconstruction (camera parameters)
- `my_dataset_dir/images_2/` - 2× downsampled images
- `my_dataset_dir/images_4/` - 4× downsampled images
- `my_dataset_dir/images_8/` - 8× downsampled images
- `my_dataset_dir/database.db` - COLMAP database file

Sources: [README.md:110-114](), [scripts/local_colmap_and_resize.sh:30-93]()

## Using the Preprocessing Tools

### Prerequisites

Before using the preprocessing tools, ensure you have:
1. COLMAP installed and accessible in your PATH
2. ImageMagick installed (for the `mogrify` command)
3. A collection of images of a scene from different viewpoints

Sources: [README.md:94-96]()

### Running the Preprocessing Script

1. Create a directory for your dataset:
   ```
   mkdir -p my_dataset_dir/images
   ```

2. Copy your images to the images directory:
   ```
   cp /path/to/your/images/* my_dataset_dir/images/
   ```

3. Run the preprocessing script:
   ```
   bash scripts/local_colmap_and_resize.sh my_dataset_dir
   ```

4. Optionally specify a different camera model:
   ```
   bash scripts/local_colmap_and_resize.sh my_dataset_dir OPENCV_FISHEYE
   ```

Sources: [README.md:65-70](), [scripts/local_colmap_and_resize.sh:17-22]()

### GPU Acceleration

By default, the script uses GPU acceleration for COLMAP processing. If you don't have a GPU or experience issues, you can disable GPU acceleration by setting `USE_GPU=0` in the script.

Sources: [scripts/local_colmap_and_resize.sh:18]()

## Integration with Training Pipeline

After preprocessing, the dataset is ready to be used for training a NeRF model. The LLFF dataset loader in MultiNeRF automatically recognizes and loads datasets in this format.

```mermaid
flowchart LR
    A["Preprocessing\nlocal_colmap_and_resize.sh"] --> B["Preprocessed Dataset"]
    
    B --> C["Dataset Loader\n(internal/datasets.py)"]
    C --> D["LLFF Loader"]
    
    D --> E["Camera Poses\ncamtoworlds"]
    D --> F["Camera Intrinsics\npixtocams"]
    D --> G["Multi-resolution Images\nimages"]
    
    E --> H["Training Loop\n(train.py)"]
    F --> H
    G --> H
```

The main components that interact with the preprocessed data:

1. **LLFF Dataset Loader**: Loads COLMAP-processed datasets
2. **Camera Utils**: Converts between different camera conventions and formats
3. **Training System**: Uses the preprocessed data to generate rays for NeRF training

Sources: [README.md:146-148](), [README.md:71-91]()

## Customization Options

### Alternative Camera Models

Different camera models can be specified as the second argument to the preprocessing script:
```
bash scripts/local_colmap_and_resize.sh my_dataset_dir CAMERA_MODEL
```

Where `CAMERA_MODEL` can be any model supported by COLMAP, such as:
- `OPENCV` (default)
- `OPENCV_FISHEYE`
- `PINHOLE`
- `SIMPLE_PINHOLE`

Sources: [README.md:101-106](), [scripts/local_colmap_and_resize.sh:22]()

### Image Undistortion

The script includes a commented-out section for image undistortion, which can be used to undistort images into ideal pinhole camera images. This is not enabled by default but can be uncommented if needed.

Sources: [scripts/local_colmap_and_resize.sh:67-73]()

### Alternative Matching Methods

For large datasets (>500 images), the exhaustive matcher may be too slow. The script includes a commented-out alternative using the vocabulary tree matcher:

```
VOCABTREE_PATH=/path/to/vocab_tree_flickr100K_words32K.bin
colmap vocab_tree_matcher \
    --database_path "$DATASET_PATH"/database.db \
    --VocabTreeMatching.vocab_tree_path $VOCABTREE_PATH \
    --SiftMatching.use_gpu "$USE_GPU"
```

You need to download the vocabulary tree file separately and update the path.

Sources: [README.md:108-109](), [scripts/local_colmap_and_resize.sh:43-50]()

## Troubleshooting

### Common Issues

1. **COLMAP fails to reconstruct camera poses**:
   - Ensure images have sufficient overlap
   - Try using a different camera model
   - For texture-poor scenes, consider adding more textured objects temporarily

2. **Image resizing fails**:
   - Verify that ImageMagick is installed
   - Check that you have write permissions to the dataset directory

3. **Not enough images**:
   - NeRF typically works best with at least 20-30 images of a scene
   - For sparse captures, consider using the configurations designed for sparse inputs

Sources: [README.md:94-109]()

---


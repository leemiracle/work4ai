<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/frame-interpolation · page 5 Dataset Processing · fetched 2026-11-24 -->

# Dataset Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/create_vimeo90K_tfrecord.py](datasets/create_vimeo90K_tfrecord.py)
- [datasets/util.py](datasets/util.py)

</details>



## Purpose and Scope

This page describes the dataset processing pipelines used in the FILM (Frame Interpolation for Large Motion) system. The primary focus is on how raw video frame datasets are processed and converted into TFRecord files suitable for training and evaluating the frame interpolation models. For information about the supported datasets themselves, see [Supported Datasets](#5.1).

## Dataset Processing Overview

The FILM system requires datasets in a specific format for training and evaluation. Raw image triplets from video sequences need to be converted into TFRecord files containing serialized `tf.train.Example` protos. This conversion process involves reading image triplets, processing them if necessary (cropping, scaling), and serializing them into a standardized format.

```mermaid
flowchart TD
    A["Raw Dataset<br>(Image Triplets)"] --> B["Dataset Processing Scripts"]
    B --> C["TFRecord Files"]
    C --> D["Training Pipeline"]
    C --> E["Evaluation Pipeline"]
    
    subgraph "Processing Steps"
        F["Read Image Triplets"]
        G["Optional Image Processing<br>(Cropping, Scaling)"]
        H["Create tf.train.Example"]
        I["Serialize to TFRecord"]
    end
    
    B --> F
    F --> G
    G --> H
    H --> I
    I --> C
```

**Diagram: Dataset Processing Pipeline**

Sources: [datasets/create_vimeo90K_tfrecord.py:15-86](), [datasets/util.py:15-16]()

## TFRecord Format

The FILM system uses TFRecord files that contain serialized `tf.train.Example` protos. Each example contains three frames (a triplet) with the middle frame being the target for interpolation. The feature map for each example has the following structure:

```mermaid
classDiagram
    class "tf.train.Example" {
        +feature_map
    }
    
    class "feature_map" {
        +frame_0/encoded: bytes
        +frame_0/format: string
        +frame_0/height: int64
        +frame_0/width: int64
        +frame_1/encoded: bytes
        +frame_1/format: string
        +frame_1/height: int64
        +frame_1/width: int64
        +frame_2/encoded: bytes
        +frame_2/format: string
        +frame_2/height: int64
        +frame_2/width: int64
        +path: string
    }
    
    "tf.train.Example" --> "feature_map"
```

**Diagram: TFRecord Feature Map Structure**

Sources: [datasets/create_vimeo90K_tfrecord.py:50-79](), [datasets/util.py:51-168]()

Each frame in the triplet is stored with the following features:
- `encoded`: The raw bytes of the image
- `format`: The image format (e.g., 'jpg', 'png')
- `height`: The height of the image in pixels
- `width`: The width of the image in pixels

Additionally, the `path` feature stores the directory path where the triplet was sourced from, which is useful for debugging.

## Implementation Components

### ExampleGenerator

The `ExampleGenerator` class is a Beam DoFn that processes image triplets and generates serialized `tf.train.Example` protos for each triplet.

```mermaid
classDiagram
    class "ExampleGenerator" {
        -images_map: Mapping[str, Any]
        -scale_factor: int
        -center_crop_factor: int
        +__init__(images_map, scale_factor, center_crop_factor)
        +process(triplet_dict): List[bytes]
    }
    
    class "generate_image_triplet_example()" {
        +triplet_dict: Mapping[str, str]
        +scale_factor: int
        +center_crop_factor: int
        +return: tf.train.Example
    }
    
    "ExampleGenerator" --> "generate_image_triplet_example()"
```

**Diagram: ExampleGenerator Class and Related Functions**

Sources: [datasets/util.py:171-204](), [datasets/util.py:51-168]()

### Image Processing

The dataset processing pipeline includes functions for optional image processing operations:

1. **Center Cropping**: Images can be center-cropped and downsized by a specified factor
2. **Downsampling**: Images can be downsampled by a specified scale factor

These operations help create variations of the dataset for different training or evaluation needs.

Sources: [datasets/util.py:33-48](), [datasets/util.py:110-146]()

## Creating TFRecord Files for Vimeo-90K

The FILM system includes a specific script for creating TFRecord files from the Vimeo-90K dataset, which is a common benchmark for frame interpolation.

### Vimeo-90K Dataset Structure

The Vimeo-90K dataset contains triplets of consecutive frames extracted from video clips. For frame interpolation, the dataset provides:
- 73,171 triplets of size 448x256 pixels
- Pre-split into train set (51,313 triplets) and test set (3,782 triplets)

The dataset is structured as follows:

```
raw_vimeo_dataset/
  sequences/
    00001/
      0389/
        im1.png
        im2.png
        im3.png
      ...
    00002/
    ...
  readme.txt
  tri_trainlist.txt
  tri_testlist.txt
```

Sources: [datasets/create_vimeo90K_tfrecord.py:15-46](), [datasets/create_vimeo90K_tfrecord.py:97-116]()

### Processing Pipeline for Vimeo-90K

The TFRecord generation process for Vimeo-90K involves:

1. Reading a list of triplet directories from a text file (`tri_trainlist.txt` or `tri_testlist.txt`)
2. Creating a dictionary mapping frame keys to file paths for each triplet
3. Using Apache Beam to process the triplets and generate TFRecord files

```mermaid
flowchart TD
    A["Read Triplet List<br>(tri_trainlist.txt or tri_testlist.txt)"] --> B["Create Triplet Dictionaries"]
    B --> C["Apache Beam Pipeline"]
    C --> D["ReadInputTripletDicts"]
    D --> E["GenerateSingleExample<br>(ExampleGenerator)"]
    E --> F["WriteToTFRecord"]
    F --> G["Output TFRecord Files"]
    
    style A fill:none,stroke:black
    style B fill:none,stroke:black
    style C fill:none,stroke:black
    style D fill:none,stroke:black
    style E fill:none,stroke:black
    style F fill:none,stroke:black
    style G fill:none,stroke:black
```

**Diagram: Vimeo-90K TFRecord Generation Pipeline**

Sources: [datasets/create_vimeo90K_tfrecord.py:140-164]()

### Command-Line Usage

To create TFRecord files from the Vimeo-90K dataset, the following command can be used:

```
python3 -m frame_interpolation.datasets.create_vimeo90K_tfrecord \
  --input_dir=<root folder of vimeo90K dataset> \
  --input_triplet_list_filepath=<filepath of tri_{test|train}list.txt> \
  --output_tfrecord_filepath=<output tfrecord filepath> \
  --num_shards=<number of shards>
```

Where:
- `input_dir`: Path to the root directory of the Vimeo-90K dataset
- `input_triplet_list_filepath`: Path to the text file listing the triplet directories
- `output_tfrecord_filepath`: Path where the output TFRecord file will be saved
- `num_shards`: Number of shards for the output TFRecord file (recommended: 3 for test set, 200 for train set)

Sources: [datasets/create_vimeo90K_tfrecord.py:81-85](), [datasets/create_vimeo90K_tfrecord.py:128-130]()

## Other Dataset Processing Functions

The utility module provides general functions for processing image triplets that can be used across different datasets:

- `generate_image_triplet_example`: Creates a `tf.train.Example` proto from an image triplet
- `_resample_image`: Resamples an image to a specified size

These functions handle various image processing tasks such as:
- Reading images from file paths
- Converting image formats
- Applying transformations (cropping, scaling)
- Creating and serializing TensorFlow examples

Sources: [datasets/util.py:15-168]()

---


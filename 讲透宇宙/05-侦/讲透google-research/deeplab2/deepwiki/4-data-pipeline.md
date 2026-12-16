<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/deeplab2 · page 4 Data Pipeline · fetched 2026-11-24 -->

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [common.py](common.py)
- [data/build_dvps_data.py](data/build_dvps_data.py)
- [data/data_utils.py](data/data_utils.py)
- [data/sample_generator.py](data/sample_generator.py)
- [data/utils/create_step_panoptic_maps.py](data/utils/create_step_panoptic_maps.py)
- [g3doc/img/vip_deeplab/demo.gif](g3doc/img/vip_deeplab/demo.gif)
- [trainer/runner_utils.py](trainer/runner_utils.py)

</details>



The DeepLab2 data pipeline is responsible for processing input data for training and evaluation across all supported segmentation tasks (semantic, instance, panoptic, and video panoptic segmentation). This document describes the full flow of data through the system, from raw dataset conversion to generating properly formatted samples for model training and inference.

For information about model architectures that consume this data, see [Model Architecture](#3).

## Data Pipeline Overview

```mermaid
flowchart TD
    subgraph DataPrepStage["1. Data Preparation"]
        RawData["Raw Datasets<br>(Images & Annotations)"]
        BuildScripts["Dataset Conversion Scripts<br>(build_*_data.py)"]
        TFRecords["TFRecord Files"]
    end

    subgraph DataLoadStage["2. Data Loading"]
        InputReader["InputReader<br>(data/dataloader/input_reader.py)"]
        SegmentationDecoder["SegmentationDecoder<br>(data/data_utils.py)"]
        DecodedSamples["Decoded Samples"]
    end

    subgraph SampleGenStage["3. Sample Generation"]
        PanopticSampleGenerator["PanopticSampleGenerator<br>(data/sample_generator.py)"]
        Preprocessing["Preprocessing<br>(Resize, Crop)"]
        Augmentation["Augmentation<br>(Scale, Copy-Paste)"]
        LabelProcessing["Label Processing<br>(Semantic, Instance)"]
        ProcessedSample["Processed Sample"]
    end

    RawData --> BuildScripts
    BuildScripts --> TFRecords
    TFRecords --> InputReader
    InputReader --> SegmentationDecoder
    SegmentationDecoder --> DecodedSamples
    DecodedSamples --> PanopticSampleGenerator
    PanopticSampleGenerator --> Preprocessing
    Preprocessing --> Augmentation
    Augmentation --> LabelProcessing
    LabelProcessing --> ProcessedSample
    ProcessedSample --> ModelInput["To Model"]
```

Sources: [data/data_utils.py:15-30](). [data/sample_generator.py:16-27]().

## Dataset Preparation

DeepLab2 provides scripts to convert raw datasets into a standardized TFRecord format. Each script follows a naming pattern of `build_*_data.py` and is tailored to a specific dataset structure.

### TFRecord Format

The converted TFRecord files contain serialized `tf.train.Example` protos with the following structure:

```mermaid
classDiagram
    class TFExample {
        image/encoded: bytes
        image/filename: string
        image/format: string
        image/height: int64
        image/width: int64
        image/channels: int64
        image/segmentation/class/encoded: bytes?
        image/segmentation/class/format: string?
        video/sequence_id: string?
        video/frame_id: string?
        image/depth/encoded: bytes?
        image/depth/format: string?
        next_image/encoded: bytes?
        next_image/segmentation/class/encoded: bytes?
        prev_image/encoded: bytes?
        prev_image/segmentation/class/encoded: bytes?
    }
```

These fields are defined as constants in `common.py` with the prefix `KEY_` (e.g., `KEY_ENCODED_IMAGE`, `KEY_IMAGE_FILENAME`).

Sources: [common.py:96-122](). [data/data_utils.py:74-101]().

### Data Encoding

Dataset annotations are encoded in different formats depending on the task:

1. **Panoptic Labels**: Encoded as a single-channel raw int32 array where:
   ```
   panoptic_id = semantic_id * panoptic_label_divisor + instance_id
   ```

2. **Depth Maps**: Encoded as int32 values where:
   ```
   depth_map = depth_ground_truth * 256
   ```

Example of creating TF Examples for depth-aware video panoptic segmentation:

```python
data_utils.create_video_and_depth_tfexample(
    image_data,              # Current frame image data
    image_format,            # Image format (jpeg/png)
    filename,                # Image filename
    sequence_id,             # Video sequence ID
    image_id,                # Frame ID
    label_data,              # Panoptic label data
    label_format='raw',      # Label format
    next_image_data,         # Next frame image data
    next_label_data,         # Next frame label data
    depth_data,              # Depth data
    depth_format='raw'       # Depth format
)
```

Sources: [data/build_dvps_data.py:52-62](). [data/data_utils.py:238-292]().

## Data Loading

The data loading process in DeepLab2 begins with reading TFRecord files and decoding them into a format suitable for processing.

### Input Reader and Decoder

1. **Input Reader**: The `InputReader` class reads sharded TFRecord files and manages dataset operations like shuffling, prefetching, and batching.

2. **Segmentation Decoder**: The `SegmentationDecoder` class parses serialized `tf.train.Example` protos and extracts the relevant fields.

```mermaid
flowchart LR
    TFRecords["TFRecord Files"] --> |"tf.data.TFRecordDataset"| InputReader["InputReader"]
    InputReader --> |"parse_single_example"| SegmentationDecoder["SegmentationDecoder"]
    SegmentationDecoder --> DecodedDict["Dictionary with:
                                        - image
                                        - image_name
                                        - height
                                        - width
                                        - label
                                        - sequence (optional)
                                        - prev_image (optional)
                                        - prev_label (optional)
                                        - next_image (optional)
                                        - next_label (optional)
                                        - depth (optional)"]
```

The `SegmentationDecoder` is initialized with configuration flags that determine which components to decode:

```python
decoder = SegmentationDecoder(
    is_panoptic_dataset=True,        # Process panoptic segmentation data
    is_video_dataset=True,           # Process video sequence data
    is_depth_dataset=True,           # Process depth data
    use_two_frames=False,            # Include previous frame
    use_next_frame=True,             # Include next frame
    decode_groundtruth_label=True    # Decode ground truth labels
)
```

Sources: [data/data_utils.py:295-400](). [trainer/runner_utils.py:93-156]().

## Sample Generation

The `PanopticSampleGenerator` is the core component for processing decoded data into model-ready samples with proper preprocessing and augmentation.

### Sample Generator Workflow

```mermaid
flowchart TD
    DecodedDict["Decoded Dictionary"] --> |"call(sample_dict)"| SampleGenerator["PanopticSampleGenerator"]
    
    subgraph SampleGeneratorInternals["PanopticSampleGenerator Processing"]
        Preprocess["Image Preprocessing<br>- Resize<br>- Random Crop<br>- Scale"]
        Augment["Image Augmentation<br>- AutoAugment<br>- Panoptic Copy-Paste"]
        ProcessLabels["Label Processing<br>- Semantic Segmentation<br>- Panoptic Segmentation"]
        GenerateCenters["Instance Processing<br>- Center Heatmap<br>- Offset Regression"]
        GenerateWeights["Weight Generation<br>- Semantic Weights<br>- Center Weights<br>- Regression Weights"]
    end
    
    SampleGenerator --> Preprocess
    Preprocess --> Augment
    Augment --> ProcessLabels
    ProcessLabels --> GenerateCenters
    GenerateCenters --> GenerateWeights
    GenerateWeights --> OutputDict["Dictionary with:
                                  - image
                                  - gt_semantic
                                  - gt_panoptic
                                  - gt_instance_center
                                  - gt_instance_regression
                                  - semantic_loss_weight
                                  - center_loss_weight
                                  - regression_loss_weight
                                  - gt_frame_offset (optional)
                                  - gt_depth (optional)"]
```

Sources: [data/sample_generator.py:38-166](). [data/sample_generator.py:199-414]().

### Preprocessing and Augmentation

The sample generator applies various preprocessing and augmentation techniques:

1. **Image Resizing**: Resizes images within specified min/max dimensions
2. **Random Cropping**: Crops images to a specified size during training
3. **Random Scaling**: Applies random scale factors for scale augmentation
4. **AutoAugment**: Optional policy-based augmentation

For panoptic copy-paste augmentation (when enabled), the sample generator:
1. Resizes and crops a second image/label pair
2. Pastes thing and/or stuff instances from the second image onto the main image

Sources: [data/sample_generator.py:121-156](). [data/sample_generator.py:270-291]().

### Ground Truth Generation

The sample generator processes raw labels to create various ground truth targets:

#### Semantic and Panoptic Processing

```python
semantic_label, panoptic_label, thing_mask, crowd_region = dataset_utils.get_semantic_and_panoptic_label(
    dataset_info, label, ignore_label)
```

#### Instance Center and Offset Generation

For instance segmentation, the generator creates:
1. **Center Heatmap**: Gaussian peaks at instance centers
2. **Offset Map**: Per-pixel offsets to instance centers
3. **Frame Offsets**: For video data, offsets to centers in adjacent frames

```mermaid
flowchart TD
    PanopticLabel["Panoptic Label"] --> |"_generate_gt_center_and_offset()"| CenterMap["Instance Center Map<br>(Gaussian peaks)"]
    PanopticLabel --> OffsetMap["Instance Offset Map<br>(x,y offsets to centers)"]
    PanopticLabel --> |"If video data"| FrameOffsets["Frame Offset Map<br>(offsets to prev/next frames)"]
```

Sources: [data/sample_generator.py:297-310](). [data/sample_generator.py:593-740]().

## Output Format

The final output of the data pipeline is a dictionary with the following key components:

| Key | Description | Shape |
|-----|-------------|-------|
| `common.IMAGE` | Input image tensor | [height, width, 3] |
| `common.GT_SEMANTIC_KEY` | Semantic segmentation ground truth | [height, width] |
| `common.GT_PANOPTIC_KEY` | Panoptic segmentation ground truth | [height, width] |
| `common.GT_INSTANCE_CENTER_KEY` | Instance center heatmap | [height, width] |
| `common.GT_INSTANCE_REGRESSION_KEY` | Instance offset regression targets | [height, width, 2] |
| `common.SEMANTIC_LOSS_WEIGHT_KEY` | Weights for semantic loss | [height, width] |
| `common.CENTER_LOSS_WEIGHT_KEY` | Weights for center loss | [height, width] |
| `common.REGRESSION_LOSS_WEIGHT_KEY` | Weights for regression loss | [height, width] |
| `common.GT_DEPTH_KEY` | Depth ground truth (optional) | [height, width] |
| `common.GT_FRAME_OFFSET_KEY` | Frame offset map (optional) | [height, width, 2] |

This structured dictionary is then passed to the model for training or evaluation.

Sources: [data/sample_generator.py:288-413](). [common.py:19-62]().

## Support for Special Cases

### Video Panoptic Segmentation

For video data, the pipeline handles sequential frames with these additional components:

1. **Frame IDs and Sequence IDs**: Identifiers for frames in video sequences
2. **Previous/Next Frame Processing**: Loading adjacent frames for temporal context
3. **Frame Offsets**: Calculating instance offsets between frames

### Depth-Aware Segmentation

For depth-aware segmentation tasks, the pipeline:

1. Loads and processes depth maps
2. Normalizes depth values (stored as int32 × 256)
3. Provides depth targets to the model for joint learning

Sources: [data/build_dvps_data.py:16-62](). [data/sample_generator.py:254-257]().

## Dataset Creation Example

The following example demonstrates the conversion of a raw dataset into TFRecord format using the Depth-aware Video Panoptic Segmentation (DVPS) dataset:

```python
# Convert raw dataset to TFRecord format
for image_path in image_files:
    # Get corresponding panoptic and depth maps
    panoptic_map_path = image_path.replace('_leftImg8bit.png', '_gtFine_instanceTrainIds.png')
    depth_map_path = image_path.replace('_leftImg8bit.png', '_depth.png')
    
    # Get next frame
    next_image_path = _get_next_frame_path(image_path)
    next_panoptic_map_path = _get_next_frame_path(panoptic_map_path)
    
    # Create TF Example
    example = data_utils.create_video_and_depth_tfexample(
        image_data, image_format, image_name, 
        sequence_id=sequence_id, image_id=frame_id,
        label_data=label_data, next_image_data=next_image_data,
        next_label_data=next_label_data, depth_data=depth_data
    )
    
    # Write to TFRecord
    tfrecord_writer.write(example.SerializeToString())
```

Sources: [data/build_dvps_data.py:222-233](). [data/build_dvps_data.py:236-263]().

## Creating a Dataset for Training

To use the data pipeline for training, you'll typically:

1. Convert your raw dataset to TFRecord format using appropriate build scripts
2. Configure dataset options in your experiment config
3. Create the dataset using `runner_utils.create_dataset()`

```python
dataset = runner_utils.create_dataset(
    dataset_config=experiment_options.train_dataset_options,
    is_training=True
)
```

This will create a fully configured tf.data.Dataset that delivers batches of processed samples to your model.

Sources: [trainer/runner_utils.py:77-157]().

---


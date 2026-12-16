<!-- source: DeepWiki mcp.deepwiki.com · repo open-mmlab/mmdetection · page 5 Datasets · fetched 2026-11-19 -->

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/test.yml](.circleci/test.yml)
- [MANIFEST.in](MANIFEST.in)
- [configs/lvis/README.md](configs/lvis/README.md)
- [dataset-index.yml](dataset-index.yml)
- [demo/demo_multi_model.py](demo/demo_multi_model.py)
- [docs/en/user_guides/dataset_prepare.md](docs/en/user_guides/dataset_prepare.md)
- [docs/en/user_guides/useful_hooks.md](docs/en/user_guides/useful_hooks.md)
- [docs/en/user_guides/useful_tools.md](docs/en/user_guides/useful_tools.md)
- [docs/zh_cn/user_guides/dataset_prepare.md](docs/zh_cn/user_guides/dataset_prepare.md)
- [docs/zh_cn/user_guides/useful_hooks.md](docs/zh_cn/user_guides/useful_hooks.md)
- [docs/zh_cn/user_guides/useful_tools.md](docs/zh_cn/user_guides/useful_tools.md)
- [mmdet/datasets/__init__.py](mmdet/datasets/__init__.py)
- [mmdet/datasets/cityscapes.py](mmdet/datasets/cityscapes.py)
- [mmdet/datasets/coco.py](mmdet/datasets/coco.py)
- [mmdet/datasets/dataset_wrappers.py](mmdet/datasets/dataset_wrappers.py)
- [mmdet/datasets/lvis.py](mmdet/datasets/lvis.py)
- [mmdet/datasets/utils.py](mmdet/datasets/utils.py)
- [mmdet/datasets/voc.py](mmdet/datasets/voc.py)
- [mmdet/datasets/wider_face.py](mmdet/datasets/wider_face.py)
- [mmdet/datasets/xml_style.py](mmdet/datasets/xml_style.py)
- [mmdet/models/utils/wbf.py](mmdet/models/utils/wbf.py)
- [tests/test_models/test_seg_heads/test_panoptic_fpn_head.py](tests/test_models/test_seg_heads/test_panoptic_fpn_head.py)
- [tools/analysis_tools/fuse_results.py](tools/analysis_tools/fuse_results.py)
- [tools/dataset_converters/scripts/preprocess_coco2017.sh](tools/dataset_converters/scripts/preprocess_coco2017.sh)
- [tools/dataset_converters/scripts/preprocess_voc2007.sh](tools/dataset_converters/scripts/preprocess_voc2007.sh)
- [tools/dataset_converters/scripts/preprocess_voc2012.sh](tools/dataset_converters/scripts/preprocess_voc2012.sh)

</details>



This page documents the dataset system in MMDetection, which is responsible for loading, processing, and managing different object detection datasets. The dataset system ensures standardized access to various dataset formats and integrates with the transformation pipeline for data preprocessing.

For information about how to prepare datasets for training and evaluation, see [Dataset Preparation](#5.3). For details about data transformations, see [Data Transforms](#5.2).

## Dataset System Architecture

The dataset system in MMDetection follows a modular design with a uniform interface, making it easy to add support for new datasets while maintaining compatibility with the existing framework.

```mermaid
flowchart TD
    subgraph "Dataset System"
        BaseDetDataset["BaseDetDataset"] 
        XMLDataset["XMLDataset"] --> BaseDetDataset
        CocoDataset["CocoDataset"] --> BaseDetDataset
        VOCDataset["VOCDataset"] --> XMLDataset
        LVISDataset["LVISDataset"] --> CocoDataset
        CityscapesDataset["CityscapesDataset"] --> CocoDataset
        WIDERFaceDataset["WIDERFaceDataset"] --> XMLDataset
        ConcatDataset["ConcatDataset"]
        MultiImageMixDataset["MultiImageMixDataset"]
    end

    subgraph "Registry System"
        DATASETS["DATASETS Registry"]
    end

    subgraph "Data Processing"
        DataLoading["Data Loading"]
        Transforms["Transforms"]
        DetDataSample["DetDataSample"]
    end

    subgraph "Training System"
        DataLoader["DataLoader"]
        Trainer["Trainer"]
    end

    BaseDetDataset --> |"register_module()"| DATASETS
    BaseDetDataset --> DataLoading
    DataLoading --> Transforms
    Transforms --> DetDataSample
    DATASETS --> DataLoader
    DataLoader --> Trainer
```

Sources: [mmdet/datasets/__init__.py:1-53](), [mmdet/datasets/base_det_dataset.py](), [mmdet/datasets/coco.py:13-101](), [mmdet/datasets/xml_style.py:13-33]()

## Base Dataset Class

The foundation of MMDetection's dataset system is the `BaseDetDataset` class, which provides core functionality for all dataset implementations:

1. **Data Loading**: Loading annotations from dataset files
2. **Data Parsing**: Converting raw annotations to a standardized format
3. **Data Filtering**: Filtering instances based on configurable criteria
4. **Metadata Management**: Defining class names, palettes, and other dataset metadata

All specific dataset implementations inherit from this base class and implement dataset-specific loading and parsing logic.

Sources: [mmdet/datasets/base_det_dataset.py]()

## Dataset Registry

Datasets in MMDetection are registered with the `DATASETS` registry, allowing dynamic instantiation based on configuration files. This design enables users to easily switch between different dataset types in their experiments.

```python
@DATASETS.register_module()
class CocoDataset(BaseDetDataset):
    """Dataset for COCO."""
    # Implementation details...
```

Sources: [mmdet/datasets/coco.py:13-14](), [mmdet/datasets/voc.py:6-7](), [mmdet/datasets/lvis.py:12-13]()

## Standard Dataset Format

All datasets in MMDetection are converted to a standardized internal format, which consists of a list of dictionaries. Each dictionary represents one image and its annotations:

```mermaid
graph TD
    subgraph "Standardized Data Format"
        DataInfo["data_info dictionary"]
        ImgInfo["Image Information<br>- img_path<br>- img_id<br>- height<br>- width"]
        Instances["Instances List"]
        Instance["Instance<br>- bbox [x1,y1,x2,y2]<br>- bbox_label<br>- ignore_flag<br>- mask (optional)"]
        
        DataInfo --> ImgInfo
        DataInfo --> Instances
        Instances --> Instance
        Instances --> |"Multiple instances"| Instance
    end
```

Sources: [mmdet/datasets/coco.py:102-164](), [mmdet/datasets/xml_style.py:74-112]()

## Supported Dataset Types

MMDetection supports several common dataset formats out of the box:

### COCO Format Datasets

The `CocoDataset` class handles the COCO annotation format, which uses JSON files to store annotations.

```python
# COCO dataset example
{
    'img_path': 'data/coco/train2017/000000000001.jpg',
    'img_id': 1,
    'height': 480,
    'width': 640,
    'instances': [
        {'bbox': [10, 20, 100, 200], 'bbox_label': 0, 'ignore_flag': 0},
        # More instances...
    ]
}
```

Several datasets inherit from `CocoDataset`:
- COCO Detection
- COCO Panoptic
- LVIS (Large Vocabulary Instance Segmentation)
- Cityscapes (when converted to COCO format)

Sources: [mmdet/datasets/coco.py:13-201](), [mmdet/datasets/lvis.py:12-341](), [mmdet/datasets/cityscapes.py:9-61]()

### XML Format Datasets

The `XMLDataset` class handles datasets with XML annotation files, like Pascal VOC.

```python
# XML dataset example
{
    'img_path': 'data/VOCdevkit/VOC2007/JPEGImages/000001.jpg',
    'img_id': '000001',
    'height': 500,
    'width': 353,
    'instances': [
        {'bbox': [48, 240, 195, 371], 'bbox_label': 11, 'ignore_flag': 0},
        # More instances...
    ]
}
```

Datasets that inherit from `XMLDataset`:
- Pascal VOC
- WIDER Face

Sources: [mmdet/datasets/xml_style.py:13-186](), [mmdet/datasets/voc.py:6-31](), [mmdet/datasets/wider_face.py:14-90]()

## Dataset Wrappers

MMDetection provides dataset wrapper classes to extend functionality:

### ConcatDataset

`ConcatDataset` combines multiple datasets into a single dataset, allowing training on multiple datasets simultaneously.

### MultiImageMixDataset

`MultiImageMixDataset` supports advanced data augmentation techniques that involve mixing multiple images, such as Mosaic and MixUp.

```mermaid
flowchart TD
    Dataset1["Dataset 1"]
    Dataset2["Dataset 2"]
    Dataset3["Dataset 3"]
    ConcatDataset["ConcatDataset"]
    MultiImageMixDataset["MultiImageMixDataset"]
    MixAug["Mixing Augmentations<br>(Mosaic, MixUp)"]
    
    Dataset1 --> ConcatDataset
    Dataset2 --> ConcatDataset
    Dataset3 --> ConcatDataset
    
    Dataset1 --> MultiImageMixDataset
    MultiImageMixDataset --> MixAug
    MixAug --> |"Mixed Images"| Model["Model Training"]
    ConcatDataset --> |"Combined Data"| Model
```

Sources: [mmdet/datasets/dataset_wrappers.py:13-171](), [mmdet/datasets/dataset_wrappers.py:174-260]()

## Data Processing Pipeline

The dataset system integrates with MMDetection's transformation pipeline for data preprocessing:

```mermaid
flowchart LR
    subgraph "Dataset"
        Raw["Raw Annotations"]
        StandardFormat["Standardized Data Format"]
    end
    
    subgraph "Transform Pipeline"
        Loading["Loading Transforms<br>- LoadImageFromFile<br>- LoadAnnotations"]
        Augmentation["Augmentation Transforms<br>- Resize<br>- RandomFlip<br>- etc."]
        Formatting["Formatting Transforms<br>- PackDetInputs"]
    end
    
    subgraph "Model"
        DetDataSample["DetDataSample"]
        Network["Network Forward"]
    end
    
    Raw --> |"parse_data_info()"| StandardFormat
    StandardFormat --> Loading
    Loading --> Augmentation
    Augmentation --> Formatting
    Formatting --> DetDataSample
    DetDataSample --> Network
```

Sources: [mmdet/datasets/utils.py:9-48]()

## Dataset Metadata

Each dataset in MMDetection defines its metadata in a `METAINFO` attribute, which includes:

1. **classes**: List of class names
2. **palette**: Color palette for visualization
3. **Other dataset-specific information**

Example from `VOCDataset`:

```python
METAINFO = {
    'classes': (
        'aeroplane', 'bicycle', 'bird', 'boat', 'bottle', 'bus', 'car',
        'cat', 'chair', 'cow', 'diningtable', 'dog', 'horse', 'motorbike',
        'person', 'pottedplant', 'sheep', 'sofa', 'train', 'tvmonitor'
    ),
    'palette': [(106, 0, 228), (119, 11, 32), ...] # Color values for visualization
}
```

Sources: [mmdet/datasets/voc.py:10-21](), [mmdet/datasets/coco.py:17-54](), [mmdet/datasets/lvis.py:16-271]()

## Filter Mechanism

Datasets in MMDetection include a filtering mechanism to exclude certain samples based on configurable criteria:

1. **Empty GT Filter**: Skip images without annotations
2. **Size Filter**: Skip images smaller than a minimum size
3. **Custom Filters**: Dataset-specific filters (e.g., crowd annotations)

The filtering logic is implemented in the `filter_data` method of each dataset class.

Sources: [mmdet/datasets/coco.py:166-201](), [mmdet/datasets/xml_style.py:163-186](), [mmdet/datasets/cityscapes.py:22-61]()

## Conclusion

The dataset system in MMDetection provides a flexible and extensible framework for working with various object detection datasets. Its modular design allows for easy integration of new datasets while maintaining a consistent interface for the rest of the framework. The standardized data format ensures compatibility with the transformation pipeline and model training process.

---


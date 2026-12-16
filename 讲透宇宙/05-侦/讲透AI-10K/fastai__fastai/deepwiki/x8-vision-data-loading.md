<!-- source: DeepWiki mcp.deepwiki.com · repo fastai/fastai · extra page Vision Data Loading · fetched 2026-11-19 -->

# Vision Data Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/vision/core.py](fastai/vision/core.py)
- [fastai/vision/data.py](fastai/vision/data.py)
- [nbs/07_vision.core.ipynb](nbs/07_vision.core.ipynb)
- [nbs/08_vision.data.ipynb](nbs/08_vision.data.ipynb)

</details>



This document explains the vision data loading components of the fastai library, focusing on how to load and prepare image data (`ImageBlock`, `PointBlock`, `BBoxBlock`, `MaskBlock`, `BBoxLblBlock`) for computer vision tasks. It covers the specialized blocks for vision data, data loading factory methods (`ImageDataLoaders`, `SegmentationDataLoaders`), and utility functions (`clip_remove_empty`, `bb_pad`, `get_grid`) that simplify working with image datasets.

For information about image augmentation techniques, see [Image Augmentation](#3.1.2). For details on vision models and transfer learning, see [Vision Models and Transfer Learning](#3.1.3).

Sources: [fastai/vision/data.py:1-221](), [fastai/vision/core.py:1-310]()

## Overview of Vision Data Loading

The fastai vision data loading system provides a streamlined way to load image data from various sources (files, folders, dataframes) and prepare it for model training. It builds upon the core `DataBlock` API (see [Data Processing Pipeline](#2.2)) to provide vision-specific functionality.

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        files["Image Files"]
        folders["Folder Structure"]
        dataframes["DataFrames/CSV"]
        lists["Python Lists"]
    end

    subgraph "CodeEntitySpace"
        ImageBlock["ImageBlock"]
        MaskBlock["MaskBlock"]
        PointBlock["PointBlock"]
        BBoxBlock["BBoxBlock"]
        BBoxLblBlock["BBoxLblBlock"]
        ImageDataLoaders["ImageDataLoaders"]
        SegmentationDataLoaders["SegmentationDataLoaders"]
    end

    subgraph "OutputSpace"
        dls["DataLoaders"]
    end

    files --> ImageDataLoaders
    folders --> ImageDataLoaders
    dataframes --> ImageDataLoaders
    lists --> ImageDataLoaders
    
    ImageDataLoaders --> dls
    SegmentationDataLoaders --> dls
    
    ImageBlock --> ImageDataLoaders
    MaskBlock --> SegmentationDataLoaders
    PointBlock --> ImageDataLoaders
    BBoxBlock --> ImageDataLoaders
    BBoxLblBlock --> ImageDataLoaders
```

Sources: [fastai/vision/data.py:82-220]()

## Vision-Specific TransformBlocks

The fastai library provides specialized `TransformBlock` instances for different types of vision data. These blocks define how raw data should be loaded via type transforms (`type_tfms`), item transforms (`item_tfms`), and batch transforms (`batch_tfms`).

```mermaid
classDiagram
    class TransformBlock {
        +type_tfms
        +item_tfms
        +batch_tfms
    }
    
    class ImageBlock {
        +type_tfms: PILImage.create
        +batch_tfms: IntToFloatTensor
    }
    
    class MaskBlock {
        +type_tfms: PILMask.create
        +item_tfms: AddMaskCodes
        +batch_tfms: IntToFloatTensor
    }
    
    class PointBlock {
        +type_tfms: TensorPoint.create
        +item_tfms: PointScaler
    }
    
    class BBoxBlock {
        +type_tfms: TensorBBox.create
        +item_tfms: PointScaler
        +dls_kwargs: before_batch: bb_pad
    }
    
    class BBoxLblBlock {
        +type_tfms: MultiCategorize
        +item_tfms: BBoxLabeler
    }
    
    TransformBlock <|-- ImageBlock
    TransformBlock <|-- MaskBlock
    TransformBlock <|-- PointBlock
    TransformBlock <|-- BBoxBlock
    TransformBlock <|-- BBoxLblBlock
```

Sources: [fastai/vision/data.py:82-108]()

### Available Vision Blocks

1. **`ImageBlock`**: Loads and transforms images using `PILImage.create` and scales them with `IntToFloatTensor`.
   ```python
   ImageBlock(cls=PILImage)  # cls can be PILImage or PILImageBW
   ```[fastai/vision/data.py:83-86]()

2. **`MaskBlock`**: For segmentation masks, supporting vocabulary codes.
   ```python
   MaskBlock(codes=None)  # codes are vocabulary labels for segmentation classes
   ```[fastai/vision/data.py:88-93]()

3. **`PointBlock`**: For keypoints in images using `TensorPoint.create` and `PointScaler`.
   ```python
   PointBlock  # No parameters needed
   ```[fastai/vision/data.py:95-95]()

4. **`BBoxBlock`**: For bounding boxes in images using `TensorBBox.create`, `PointScaler`, and `bb_pad` for padding batch items.
   ```python
   BBoxBlock  # No parameters needed
   ```[fastai/vision/data.py:96-96]()

5. **`BBoxLblBlock`**: For labeled bounding boxes using `MultiCategorize` and `BBoxLabeler`.
   ```python
   BBoxLblBlock(vocab=None, add_na=True)  # vocab defines class labels
   ```[fastai/vision/data.py:102-108]()

Sources: [fastai/vision/data.py:82-108]()

## ImageDataLoaders

`ImageDataLoaders` is a class that provides factory methods to simplify creating `DataLoaders` for computer vision problems. It extends the base `DataLoaders` class [fastai/vision/data.py:110-111]().

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        folder_struct["FolderStructureDataset"]
        file_list["FileListWithLabelFunc"]
        regex_pattern["FileListWithRegex"]
        dataframe["DataFrameInput"]
        csv_file["CSVFileInput"]
        separate_lists["SeparateListsInput"]
    end

    subgraph "CodeEntitySpace"
        from_folder["ImageDataLoaders.from_folder"]
        from_path_func["ImageDataLoaders.from_path_func"]
        from_name_func["ImageDataLoaders.from_name_func"]
        from_path_re["ImageDataLoaders.from_path_re"]
        from_name_re["ImageDataLoaders.from_name_re"]
        from_df["ImageDataLoaders.from_df"]
        from_csv["ImageDataLoaders.from_csv"]
        from_lists["ImageDataLoaders.from_lists"]
    end

    folder_struct --> from_folder
    file_list --> from_path_func
    file_list --> from_name_func
    regex_pattern --> from_path_re
    regex_pattern --> from_name_re
    dataframe --> from_df
    csv_file --> from_csv
    separate_lists --> from_lists
    
    from_folder --> DataLoaders
    from_path_func --> DataLoaders
    from_name_func --> DataLoaders
    from_path_re --> DataLoaders
    from_name_re --> DataLoaders
    from_df --> DataLoaders
    from_csv --> DataLoaders
    from_lists --> DataLoaders
```

Sources: [fastai/vision/data.py:110-204]()

### Common Factory Methods

#### `from_folder`
Creates `DataLoaders` from an ImageNet-style dataset structure with training and validation subfolders [fastai/vision/data.py:114-125]().
```python
ImageDataLoaders.from_folder(
    path,                 # Root path containing the image folders
    train='train',        # Name of the training folder
    valid='valid',        # Name of the validation folder
    valid_pct=None,       # If provided, creates a random split instead of using separate folders
    seed=None,            # Random seed for reproducibility
    vocab=None,           # List of class names to include
    item_tfms=None,       # Transforms applied to individual items
    batch_tfms=None,      # Transforms applied to batches
    img_cls=PILImage,     # Image class (PILImage or PILImageBW)
    **kwargs              # Additional arguments for DataLoaders
)
```[fastai/vision/data.py:114-125]()

#### `from_path_func`
Creates `DataLoaders` from a list of image filenames with a custom labeling function [fastai/vision/data.py:127-137]().
```python
ImageDataLoaders.from_path_func(
    path,                 # Root path
    fnames,               # List of image filenames
    label_func,           # Function that takes a path and returns a label
    valid_pct=0.2,        # Percentage to use for validation
    seed=None,            # Random seed
    item_tfms=None,       # Item transforms
    batch_tfms=None,      # Batch transforms
    img_cls=PILImage,     # Image class
    **kwargs              # Additional arguments
)
```[fastai/vision/data.py:127-137]()

#### `from_df`
Creates `DataLoaders` from a pandas DataFrame containing filenames and labels [fastai/vision/data.py:164-179]().
```python
ImageDataLoaders.from_df(
    df,                   # DataFrame
    path='.',             # Root path
    valid_pct=0.2,        # Validation percentage
    seed=None,            # Random seed
    fn_col=0,             # Column with filenames
    folder=None,          # Optional subfolder to prepend
    suff='',              # Optional suffix to append
    label_col=1,          # Column with labels
    label_delim=None,     # Delimiter for multi-label tasks
    y_block=None,         # Block for labels
    valid_col=None,       # Column indicating validation set
    item_tfms=None,       # Item transforms
    batch_tfms=None,      # Batch transforms
    img_cls=PILImage,     # Image class
    **kwargs              # Additional arguments
)
```[fastai/vision/data.py:164-179]()

#### `from_csv`
Creates `DataLoaders` from a CSV file containing filenames and labels [fastai/vision/data.py:181-185]().
```python
ImageDataLoaders.from_csv(
    path,                 # Root path
    csv_fname='labels.csv', # CSV filename
    header='infer',       # Header row information
    delimiter=None,       # CSV delimiter
    **kwargs              # Additional arguments (passed to from_df)
)
```[fastai/vision/data.py:181-185]()

Sources: [fastai/vision/data.py:110-204]()

## SegmentationDataLoaders

`SegmentationDataLoaders` is specialized for image segmentation tasks, pairing input images with corresponding mask images [fastai/vision/data.py:207-221]().

```python
SegmentationDataLoaders.from_label_func(
    path,                 # Root path
    fnames,               # List of image filenames
    label_func,           # Function mapping image filename to mask filename
    valid_pct=0.2,        # Validation percentage
    seed=None,            # Random seed
    codes=None,           # List of class labels for segmentation
    item_tfms=None,       # Item transforms
    batch_tfms=None,      # Batch transforms
    img_cls=PILImage,     # Image class
    **kwargs              # Additional arguments
)
```[fastai/vision/data.py:207-221]()

Sources: [fastai/vision/data.py:207-221]()

## Helper Functions for Vision Data

The vision data module includes utility functions for data loading, clipping, padding, and visualization:

1. **`get_grid`**: Returns a grid of `n` matplotlib axes (`fig, axs`) [fastai/vision/data.py:19-42]().
   ```python
   get_grid(n, nrows=None, ncols=None, figsize=None, double=False)
   ```[fastai/vision/data.py:19-28]()

2. **`clip_remove_empty`**: Clips bounding boxes to image boundaries `[-1, 1]` and removes empty ones along with their labels [fastai/vision/data.py:45-52]().
   ```python
   clip_remove_empty(bbox, label)
   ```[fastai/vision/data.py:45-48]()

3. **`bb_pad`**: Collects samples of labeled bounding boxes and applies padding using `pad_idx` [fastai/vision/data.py:55-66]().
   ```python
   bb_pad(samples, pad_idx=0)
   ```[fastai/vision/data.py:55-58]()

4. **`show_batch`**: Dispatches batch visualization based on tensor types [fastai/vision/data.py:69-80]().
   ```python
   show_batch(x, y, samples, ctxs=None, max_n=10, **kwargs)
   ```[fastai/vision/data.py:70-72]()

Sources: [fastai/vision/data.py:19-80]()

## Common Data Loading Patterns

| Data Organization | Recommended Factory Method |
|-------------------|----------------------------|
| Images in class folders (train/valid split) | `ImageDataLoaders.from_folder` [fastai/vision/data.py:114]() |
| List of image paths with custom labeling logic | `ImageDataLoaders.from_path_func` [fastai/vision/data.py:127]() |
| List of image paths with labels derived from filename | `ImageDataLoaders.from_name_func` [fastai/vision/data.py:140]() |
| List of image paths with regex pattern for labels | `ImageDataLoaders.from_path_re` or `from_name_re` [fastai/vision/data.py:143-162]() |
| DataFrame with image paths and labels | `ImageDataLoaders.from_df` [fastai/vision/data.py:164]() |
| CSV file with image paths and labels | `ImageDataLoaders.from_csv` [fastai/vision/data.py:181]() |
| Separate lists of paths and labels | `ImageDataLoaders.from_lists` [fastai/vision/data.py:187]() |
| Segmentation task (images + mask images) | `SegmentationDataLoaders.from_label_func` [fastai/vision/data.py:207]() |

Sources: [fastai/vision/data.py:110-221]()

## Data Loading Pipeline

```mermaid
flowchart TD
    subgraph "DataSource"
        files["Image Files"]
        folders["Folders"]
        df["DataFrames/CSV"]
    end
    
    subgraph "FactoryLayer"
        factory["ImageDataLoaders Factory Method"]
    end
    
    subgraph "DataBlockPipeline"
        data_block["DataBlock"]
        image_block["ImageBlock"]
        category_block["CategoryBlock or y_block"]
        splitter["GrandparentSplitter or RandomSplitter"]
        item_tfms["Item Transforms"]
        batch_tfms["Batch Transforms"]
    end
    
    subgraph "OutputLoaders"
        dataloaders["DataLoaders"]
        train_dl["Training DataLoader"]
        valid_dl["Validation DataLoader"]
    end
    
    files --> factory
    folders --> factory
    df --> factory
    
    factory --> data_block
    
    data_block --> image_block
    data_block --> category_block
    data_block --> splitter
    data_block --> item_tfms
    data_block --> batch_tfms
    
    data_block --> dataloaders
    dataloaders --> train_dl
    dataloaders --> valid_dl
```

Sources: [fastai/vision/data.py:109-220]()

## Example Usage

```python
from fastai.vision.all import *

# Load dataset from folder structure
path = 'path/to/dataset'
dls = ImageDataLoaders.from_folder(
    path,
    valid_pct=0.2,
    seed=42,
    item_tfms=Resize(224),
    batch_tfms=aug_transforms()
)

# Create a learner and train
learn = vision_learner(dls, resnet34, metrics=error_rate)
learn.fine_tune(5)
```

Sources: [fastai/vision/data.py:110-125]()

---


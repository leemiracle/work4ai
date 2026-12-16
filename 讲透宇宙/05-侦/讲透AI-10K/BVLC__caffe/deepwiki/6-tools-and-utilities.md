<!-- source: DeepWiki mcp.deepwiki.com · repo BVLC/caffe · page 6 Tools and Utilities · fetched 2026-11-19 -->

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cifar10/convert_cifar_data.cpp](examples/cifar10/convert_cifar_data.cpp)
- [examples/images/cat_gray.jpg](examples/images/cat_gray.jpg)
- [include/caffe/util/io.hpp](include/caffe/util/io.hpp)
- [src/caffe/test/test_data_layer.cpp](src/caffe/test/test_data_layer.cpp)
- [src/caffe/test/test_io.cpp](src/caffe/test/test_io.cpp)
- [src/caffe/util/io.cpp](src/caffe/util/io.cpp)
- [tools/compute_image_mean.cpp](tools/compute_image_mean.cpp)
- [tools/convert_imageset.cpp](tools/convert_imageset.cpp)
- [tools/extract_features.cpp](tools/extract_features.cpp)

</details>



This page documents the command-line tools and utility functions provided by Caffe for data preparation, feature extraction, model manipulation, and other common tasks. These utilities form an essential part of the Caffe workflow, enabling users to prepare datasets, extract features from trained models, and handle various input/output operations.

For information about the Python interface to Caffe, see [Python Interface](#5).

## 1. Overview of Caffe Utilities

Caffe provides several categories of utilities:

1. **Command-line Tools**: Standalone executables for common tasks
2. **I/O Utilities**: Functions for reading/writing data and models
3. **Database Utilities**: Interfaces to databases like LMDB and LevelDB
4. **Image Processing Utilities**: Functions for manipulating images

```mermaid
graph TD
    subgraph "Caffe Utilities"
        CMD["Command-line Tools"]
        IO["I/O Utilities"]
        DB["Database Utilities"]
        IMG["Image Processing"]
    end

    subgraph "Command-line Tools"
        CONV["convert_imageset"]
        MEAN["compute_image_mean"]
        FEAT["extract_features"]
        CIFAR["convert_cifar_data"]
    end

    subgraph "I/O Utilities"
        PROTO["Protocol Buffer I/O"]
        IMG_IO["Image I/O"]
        FILE_IO["File I/O"]
    end
    
    subgraph "Database Utilities"
        LMDB["LMDB Interface"]
        LEVELDB["LevelDB Interface"]
    end
    
    subgraph "Image Processing"
        CV_MAT["CVMat Conversion"]
        DATUM["Datum Manipulation"]
    end

    CMD --> CONV
    CMD --> MEAN
    CMD --> FEAT
    CMD --> CIFAR
    
    IO --> PROTO
    IO --> IMG_IO
    IO --> FILE_IO
    
    CONV --> DB
    CONV --> IMG
    MEAN --> DB
    FEAT --> IO
    
    IMG --> CV_MAT
    IMG --> DATUM
```

Sources: [src/caffe/util/io.cpp](), [include/caffe/util/io.hpp](), [tools/convert_imageset.cpp](), [tools/extract_features.cpp](), [tools/compute_image_mean.cpp]()

## 2. Command-line Tools

Caffe includes several command-line utilities to facilitate common tasks in the deep learning workflow.

### 2.1 convert_imageset

The `convert_imageset` tool converts a set of images to a database format (LMDB or LevelDB) that Caffe can use for training.

**Usage:**
```
convert_imageset [FLAGS] ROOTFOLDER/ LISTFILE DB_NAME
```

**Parameters:**
- `ROOTFOLDER`: Root folder containing the images
- `LISTFILE`: Text file listing the relative image paths and labels
- `DB_NAME`: Output database name

**Flags:**
- `--gray` (bool): Treat images as grayscale
- `--shuffle` (bool): Randomly shuffle images
- `--backend` (string): Database backend (lmdb or leveldb)
- `--resize_width/height` (int): Dimensions to resize images to
- `--encoded` (bool): Store encoded image in datum
- `--encode_type` (string): Format to encode images as (e.g., jpg, png)

Example `LISTFILE` format:
```
folder1/image1.jpg 0
folder1/image2.jpg 1
folder2/image3.jpg 2
```

Sources: [tools/convert_imageset.cpp:1-57]()

### 2.2 compute_image_mean

This tool computes the mean image from a dataset in LMDB/LevelDB format, which is often used for data preprocessing.

**Usage:**
```
compute_image_mean INPUT_DB [OUTPUT_FILE]
```

**Parameters:**
- `INPUT_DB`: Input database
- `OUTPUT_FILE`: Output mean file (optional)

**Flags:**
- `--backend` (string): Database backend (lmdb or leveldb)

The tool outputs both the mean file and the per-channel mean values, which are useful for models that require mean subtraction.

Sources: [tools/compute_image_mean.cpp:1-120]()

### 2.3 extract_features

This tool extracts features from a trained network for a given dataset.

**Usage:**
```
extract_features pretrained_net_param feature_extraction_proto_file extract_feature_blob_name1[,name2,...] save_feature_dataset_name1[,name2,...] num_mini_batches db_type [CPU/GPU] [DEVICE_ID=0]
```

**Parameters:**
- `pretrained_net_param`: Trained model weights
- `feature_extraction_proto_file`: Network definition prototxt
- `extract_feature_blob_name`: Comma-separated list of blobs to extract
- `save_feature_dataset_name`: Output database names
- `num_mini_batches`: Number of mini-batches to extract
- `db_type`: Database type (lmdb or leveldb)
- `CPU/GPU`: Processing mode
- `DEVICE_ID`: GPU device ID (optional)

This tool is useful for feature extraction, transfer learning, and visualizing intermediate representations.

Sources: [tools/extract_features.cpp:1-180]()

### 2.4 convert_cifar_data

A specialized tool for converting the CIFAR-10 dataset to Caffe's database format.

**Usage:**
```
convert_cifar_data input_folder output_folder db_type
```

**Parameters:**
- `input_folder`: Folder containing CIFAR binary files
- `output_folder`: Output folder for databases
- `db_type`: Database type (lmdb or leveldb)

Sources: [examples/cifar10/convert_cifar_data.cpp:1-105]()

## 3. Data Processing Pipeline

Caffe's utilities support a standard data processing pipeline for preparing training datasets.

```mermaid
flowchart LR
    subgraph "Raw Data"
        Images["Image Files"]
        Lists["List Files"]
    end
    
    subgraph "Preprocessing"
        Convert["convert_imageset"]
        Resize["Image Resizing"]
        Encode["Optional Encoding"]
    end
    
    subgraph "Database Creation"
        LMDB_DB["LMDB Database"]
        LevelDB_DB["LevelDB Database"]
    end
    
    subgraph "Mean Computation"
        ComputeMean["compute_image_mean"]
        MeanFile["Mean File (.binaryproto)"]
    end
    
    subgraph "Training"
        DataLayer["Data Layer"]
        Net["Neural Network"]
    end
    
    Images --> Convert
    Lists --> Convert
    Convert --> Resize
    Resize --> Encode
    Encode --> LMDB_DB
    Encode --> LevelDB_DB
    
    LMDB_DB --> ComputeMean
    LevelDB_DB --> ComputeMean
    ComputeMean --> MeanFile
    
    LMDB_DB --> DataLayer
    LevelDB_DB --> DataLayer
    MeanFile --> DataLayer
    DataLayer --> Net
```

Sources: [tools/convert_imageset.cpp](), [tools/compute_image_mean.cpp](), [src/caffe/util/io.cpp]()

## 4. I/O Utilities

Caffe provides a comprehensive set of I/O functions in the `caffe::io` namespace for handling various data formats.

### 4.1 Protocol Buffer I/O

Protocol buffers are used extensively in Caffe for model definitions and serialization. The following functions handle protocol buffer I/O:

| Function | Description |
|----------|-------------|
| `ReadProtoFromTextFile` | Reads protocol buffer from text format |
| `WriteProtoToTextFile` | Writes protocol buffer to text format |
| `ReadProtoFromBinaryFile` | Reads protocol buffer from binary format |
| `WriteProtoToBinaryFile` | Writes protocol buffer to binary format |

Example usage:
```cpp
caffe::NetParameter param;
caffe::ReadProtoFromTextFile("model.prototxt", &param);
// Modify parameters
caffe::WriteProtoToBinaryFile(param, "model.caffemodel");
```

Sources: [src/caffe/util/io.cpp:34-70](), [include/caffe/util/io.hpp:52-91]()

### 4.2 Image I/O

Caffe includes several image I/O functions that depend on OpenCV:

| Function | Description |
|----------|-------------|
| `ReadImageToCVMat` | Reads an image to OpenCV Mat format |
| `ReadImageToDatum` | Reads an image to Datum format |
| `DecodeDatum` | Decodes an encoded Datum |
| `CVMatToDatum` | Converts OpenCV Mat to Datum |

These functions support operations like resizing, color conversion, and cropping.

Sources: [src/caffe/util/io.cpp:73-236](), [include/caffe/util/io.hpp:93-148]()

### 4.3 Datum Format

The `Datum` class is Caffe's internal representation for data samples. It contains:

- Image data (raw bytes or encoded)
- Label
- Dimensions (channels, height, width)
- Encoding status

```mermaid
classDiagram
    class Datum {
        +string data
        +repeated float float_data
        +int32 channels
        +int32 height
        +int32 width
        +int32 label
        +bool encoded
        +string GetData()
        +SetData(string)
    }
```

Sources: [src/caffe/util/io.cpp:192-236](), [include/caffe/util/io.hpp:128-147]()

## 5. Database Backends

Caffe supports multiple database backends for storing and accessing datasets.

### 5.1 LMDB

Lightning Memory-Mapped Database (LMDB) is the recommended database backend for Caffe due to its performance and reliability.

Key features:
- Memory-mapped files for fast access
- ACID transactions with crash recovery
- Multiple readers with a single writer

### 5.2 LevelDB

LevelDB is an alternative database backend supported by Caffe.

Key features:
- Key-value storage
- Automatic compression
- Log-structured merge tree for efficiency

Both database backends store data as key-value pairs where:
- Keys are typically strings (e.g., image IDs)
- Values are serialized Datum objects

Sources: [tools/convert_imageset.cpp:98-101](), [tools/extract_features.cpp:121-131]()

## 6. Common Usage Patterns

### 6.1 Preparing a Dataset

A typical workflow for preparing a dataset with Caffe utilities:

1. Collect images and create a list file with paths and labels
2. Use `convert_imageset` to create an LMDB/LevelDB database
3. Use `compute_image_mean` to calculate the mean image
4. Reference the database and mean file in your data layer prototxt

Example:
```bash
# Create list file
find /path/to/images -name "*.jpg" | sort > images.txt

# Convert to LMDB
./build/tools/convert_imageset --resize_height=256 --resize_width=256 \
  --shuffle /path/to/images/ images.txt /path/to/output_lmdb

# Compute mean
./build/tools/compute_image_mean /path/to/output_lmdb \
  /path/to/output_lmdb/mean.binaryproto
```

### 6.2 Extracting Features

To extract features from a pre-trained network:

1. Prepare a dataset using `convert_imageset`
2. Create a feature extraction prototxt file
3. Use `extract_features` to extract activations from specific layers

Example:
```bash
./build/tools/extract_features \
  models/bvlc_reference_caffenet/bvlc_reference_caffenet.caffemodel \
  models/bvlc_reference_caffenet/feat_extraction.prototxt \
  fc7 features_fc7 10 lmdb GPU 0
```

Sources: [tools/extract_features.cpp:31-47]()

## 7. Implementation Details

### 7.1 Image Processing Pipeline

The image processing workflow in Caffe involves several steps:

```mermaid
sequenceDiagram
    participant User
    participant Tool as "Command-line Tool"
    participant IO as "I/O Utilities"
    participant Datum as "Datum"
    participant DB as "Database"
    
    User->>Tool: Call with parameters
    Tool->>IO: ReadImageToDatum(filename, label, ...)
    IO->>IO: ReadImageToCVMat(filename)
    IO->>Datum: Convert CV::Mat to Datum
    Datum-->>IO: Return serialized data
    IO-->>Tool: Return Datum
    Tool->>DB: Write to database
```

The actual image processing is handled by the `ReadImageToDatum` function, which:
1. Reads the image using OpenCV
2. Optionally resizes the image
3. Optionally converts color space
4. Converts the image to Datum format
5. Optionally encodes the image in a specified format

Sources: [src/caffe/util/io.cpp:73-142](), [include/caffe/util/io.hpp:99-127]()

### 7.2 Protocol Buffer Handling

Protocol buffers are used for serialization and deserialization of models and other data structures:

```mermaid
sequenceDiagram
    participant User
    participant IO as "I/O Utilities"
    participant PB as "Protocol Buffers"
    participant FS as "File System"
    
    User->>IO: ReadProtoFromTextFile(filename, proto)
    IO->>FS: Open file
    FS-->>IO: File descriptor
    IO->>PB: Parse text format
    PB-->>IO: Success/failure
    IO-->>User: Return result
    
    User->>IO: WriteProtoToBinaryFile(proto, filename)
    IO->>FS: Open file
    FS-->>IO: File descriptor
    IO->>PB: Serialize to binary
    PB-->>IO: Success/failure
    IO-->>User: Return result
```

These utilities handle the complexities of file I/O and protocol buffer serialization formats.

Sources: [src/caffe/util/io.cpp:34-70](), [include/caffe/util/io.hpp:52-91]()

## 8. Best Practices

1. **Data Preparation**:
   - Use LMDB as the database backend for most cases
   - Apply shuffling during dataset creation to improve training
   - Consider using the `encoded` option for large datasets to save disk space

2. **Mean Subtraction**:
   - Always compute and use mean subtraction for better convergence
   - For color images, per-channel means often work better than per-pixel means

3. **Feature Extraction**:
   - Extract features from multiple layers to analyze network behavior
   - Batch processing improves extraction speed significantly

4. **Preprocessing**:
   - Match preprocessing steps between training and inference
   - Document preprocessing parameters for reproducibility

Sources: [tools/convert_imageset.cpp:31-44](), [tools/compute_image_mean.cpp:20-22]()

---


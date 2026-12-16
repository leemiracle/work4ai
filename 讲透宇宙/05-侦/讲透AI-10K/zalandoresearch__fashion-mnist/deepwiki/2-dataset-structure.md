<!-- source: DeepWiki mcp.deepwiki.com · repo zalandoresearch/fashion-mnist · page 2 Dataset Structure · fetched 2026-11-19 -->

# Dataset Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/fashion/train-images-idx3-ubyte.gz](data/fashion/train-images-idx3-ubyte.gz)
- [data/fashion/train-labels-idx1-ubyte.gz](data/fashion/train-labels-idx1-ubyte.gz)

</details>



This page describes the structure and organization of the Fashion-MNIST dataset, including its file formats, data organization, and label classes. For information about loading and using the dataset, see [Loading and Using the Dataset](#3). For detailed file format specifications, see [File Format and Specifications](#2.1).

## Dataset Overview

Fashion-MNIST consists of a training set of 60,000 examples and a test set of 10,000 examples. Each example is a 28x28 grayscale image associated with a label from 10 classes of fashion items. The dataset is structured as a drop-in replacement for the original MNIST dataset, sharing the same image size and structure of training and testing splits.

### High-Level Structure

```mermaid
flowchart TD
    A["Fashion-MNIST Dataset"] --> B["Training Set\n60,000 examples"]
    A --> C["Test Set\n10,000 examples"]
    
    B --> D["Images\ndata/fashion/train-images-idx3-ubyte.gz\n28x28 grayscale"]
    B --> E["Labels\ndata/fashion/train-labels-idx1-ubyte.gz\n10 classes"]
    
    C --> F["Images\ndata/fashion/t10k-images-idx3-ubyte.gz\n28x28 grayscale"]
    C --> G["Labels\ndata/fashion/t10k-labels-idx1-ubyte.gz\n10 classes"]
```

Sources: README.md:24-27, README.md:48-55

## Dataset Files

The dataset is distributed as four binary files in the IDX format. These files are stored in compressed gzip (.gz) format:

| File Name | Content | Examples | Size | MD5 Checksum |
| --- | --- | --- | --- | --- |
| `train-images-idx3-ubyte.gz` | Training set images | 60,000 | 26 MB | `8d4fb7e6c68d591d4c3dfef9ec88bf0d` |
| `train-labels-idx1-ubyte.gz` | Training set labels | 60,000 | 29 KB | `25c81989df183df01b3e8a0aad5dffbe` |
| `t10k-images-idx3-ubyte.gz` | Test set images | 10,000 | 4.3 MB | `bef4ecab320f06d8554ea6380940ec79` |
| `t10k-labels-idx1-ubyte.gz` | Test set labels | 10,000 | 5.1 KB | `bb300cfdad3c16e7a12a480ee83cd310` |

Sources: README.md:48-55

## Binary File Format

Fashion-MNIST uses the IDX file format, originally designed for the MNIST dataset. The format consists of two types of files:

### IDX File Format Structure

```mermaid
flowchart LR
    subgraph "Image File Format (idx3-ubyte)"
        A1["Magic Number\n(4 bytes)"] --> A2["Number of Images\n(4 bytes)"] --> A3["Number of Rows\n(4 bytes)"] --> A4["Number of Columns\n(4 bytes)"] --> A5["Pixel Values\n(1 byte per pixel)"]
    end
    
    subgraph "Label File Format (idx1-ubyte)"
        B1["Magic Number\n(4 bytes)"] --> B2["Number of Labels\n(4 bytes)"] --> B3["Label Values\n(1 byte per label)"]
    end
```

Sources: README.md:48-49

### Image Files (idx3-ubyte)

Each image file has the following binary structure:

1. **Magic Number** (32-bit integer): Always 2051 (0x00000803)
   - First two bytes (0x0000) indicate unsigned byte data type
   - Second two bytes (0x0803) indicate 3-dimensional array

2. **Number of Images** (32-bit integer): 60,000 for training, 10,000 for test

3. **Number of Rows** (32-bit integer): 28

4. **Number of Columns** (32-bit integer): 28

5. **Pixel Values** (unsigned bytes): One byte per pixel (0-255 grayscale values)
   - Each image consists of 784 (28×28) consecutive bytes
   - Images are stored sequentially (image 1's 784 bytes, then image 2's 784 bytes, etc.)

### Label Files (idx1-ubyte)

Each label file has the following binary structure:

1. **Magic Number** (32-bit integer): Always 2049 (0x00000801)
   - First two bytes (0x0000) indicate unsigned byte data type
   - Second two bytes (0x0801) indicate 1-dimensional array

2. **Number of Labels** (32-bit integer): 60,000 for training, 10,000 for test

3. **Label Values** (unsigned bytes): One byte per label (0-9)
   - Each label is a single byte representing one of the 10 fashion item classes

Sources: README.md:48-55, data/fashion/train-labels-idx1-ubyte.gz

## Image Representation

Each image in the Fashion-MNIST dataset can be represented in different ways when loaded into memory:

```mermaid
flowchart TD
    A["Fashion-MNIST Image\n28x28 pixels"] --> B["2D Array Representation\n(NumPy array shape=(28,28))"]
    
    subgraph "2D Pixel Grid"
        B1["array[0,0]"] --- B2["array[0,1]"] --- B3["..."] --- B4["array[0,27]"]
        B5["array[1,0]"] --- B6["array[1,1]"] --- B7["..."] --- B8["array[1,27]"]
        B9["..."] --- B10["..."] --- B11["..."] --- B12["..."]
        B13["array[27,0]"] --- B14["array[27,1]"] --- B15["..."] --- B16["array[27,27]"]
        
        B1 --- B5 --- B9 --- B13
        B2 --- B6 --- B10 --- B14
        B3 --- B7 --- B11 --- B15
        B4 --- B8 --- B12 --- B16
    end
    
    A --> C["1D Array Representation\n(NumPy array shape=(784,))"]
    
    C --> D["array[0]"] --> E["array[1]"] --> F["..."] --> G["array[783]"]
```

Sources: README.md:24-27

### Image Properties

Each image in the Fashion-MNIST dataset is:
- 28×28 pixels in size (784 pixels total)
- Grayscale with pixel values ranging from 0 to 255
- Centered using center of mass
- Normalized to fit in a 28×28 pixel box while preserving aspect ratio

## Label Classes

Fashion-MNIST contains 10 classes of fashion items, each represented by an integer label from 0 to 9:

| Label | Description |
| --- | --- |
| 0 | T-shirt/top |
| 1 | Trouser |
| 2 | Pullover |
| 3 | Dress |
| 4 | Coat |
| 5 | Sandal |
| 6 | Shirt |
| 7 | Sneaker |
| 8 | Bag |
| 9 | Ankle boot |

Sources: README.md:63-77

## Data Loading Process

When the dataset is loaded into memory, the binary files are processed to create usable data structures:

```mermaid
flowchart LR
    subgraph "Dataset Files"
        A1["data/fashion/train-images-idx3-ubyte.gz"]
        A2["data/fashion/train-labels-idx1-ubyte.gz"]
        A3["data/fashion/t10k-images-idx3-ubyte.gz"]
        A4["data/fashion/t10k-labels-idx1-ubyte.gz"]
    end
    
    subgraph "Loading Function"
        B1["utils/mnist_reader.load_mnist()"]
    end
    
    subgraph "Python Data Objects"
        C1["X_train (NumPy array shape=(60000,784))"]
        C2["y_train (NumPy array shape=(60000,))"]
        C3["X_test (NumPy array shape=(10000,784))"]
        C4["y_test (NumPy array shape=(10000,))"]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B1
    A4 --> B1
    
    B1 --> C1
    B1 --> C2
    B1 --> C3
    B1 --> C4
```

Sources: README.md:82-88

## Image and Label Correspondence

Each image in the dataset has exactly one corresponding label. The relationship is maintained by position - the nth label in the label file corresponds to the nth image in the image file:

```mermaid
flowchart LR
    subgraph "Training Set Correspondence"
        A1["Image #1"] --> L1["Label #1: 9\n(Ankle boot)"]
        A2["Image #2"] --> L2["Label #2: 0\n(T-shirt/top)"]
        A3["Image #3"] --> L3["Label #3: 3\n(Dress)"]
        A4["..."] --> L4["..."]
    end
    
    subgraph "Test Set Correspondence"
        B1["Image #1"] --> M1["Label #1: 2\n(Pullover)"]
        B2["Image #2"] --> M2["Label #2: 4\n(Coat)"]
        B3["Image #3"] --> M3["Label #3: 5\n(Sandal)"]
        B4["..."] --> M4["..."]
    end
```

Sources: README.md:24-27, README.md:63-77

## Storage and Access

The Fashion-MNIST dataset files can be:

1. Accessed directly from the repository under the `data/fashion/` directory
2. Downloaded from the AWS S3 links provided in the README
3. Loaded through various machine learning libraries that have integrated support

For more details on accessing and loading the data, see [Loading and Using the Dataset](#3).

Sources: README.md:46-57

---


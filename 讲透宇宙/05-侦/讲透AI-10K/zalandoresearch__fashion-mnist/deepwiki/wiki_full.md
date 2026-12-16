# Page: Fashion-MNIST Overview

# Fashion-MNIST Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ja.md](README.ja.md)
- [README.md](README.md)

</details>



This document provides a comprehensive introduction to Fashion-MNIST, a dataset of fashion item images created by Zalando Research as a direct drop-in replacement for the original MNIST dataset. For detailed information about the motivation behind Fashion-MNIST, see [Motivation and Comparison with MNIST](#1.1).

## Purpose and Scope

Fashion-MNIST is designed to serve as a benchmarking dataset for machine learning algorithms. It consists of 60,000 training images and 10,000 test images, with each image being a 28×28 grayscale representation of a fashion item belonging to one of 10 classes. The dataset maintains the same image size and structure as the original MNIST dataset to ensure compatibility with existing code and algorithms.

Sources: [README.md:24-26]()

## Dataset Structure

Fashion-MNIST follows the same file format as the original MNIST dataset:

```mermaid
graph TD
    A["Fashion-MNIST Dataset"] --> B["Training Set<br>60,000 examples"]
    A --> C["Test Set<br>10,000 examples"]
    
    B --> D["train-images-idx3-ubyte.gz<br>26 MB"]
    B --> E["train-labels-idx1-ubyte.gz<br>29 KB"]
    C --> F["t10k-images-idx3-ubyte.gz<br>4.3 MB"]
    C --> G["t10k-labels-idx1-ubyte.gz<br>5.1 KB"]
    
    D -.-> H["28x28 grayscale images"]
    F -.-> H
    E -.-> I["Labels (0-9)"]
    G -.-> I
    
    I --> J["0: T-shirt/top"]
    I --> K["1: Trouser"]
    I --> L["2: Pullover"]
    I --> M["3: Dress"]
    I --> N["4: Coat"]
    I --> O["5: Sandal"]
    I --> P["6: Shirt"]
    I --> Q["7: Sneaker"]
    I --> R["8: Bag"]
    I --> S["9: Ankle boot"]
```

Each image in the dataset is a standardized 28×28 pixel grayscale image, and each label corresponds to one of the 10 fashion item categories shown above.

Sources: [README.md:45-55](), [README.md:63-77]()

## Core System Components

The Fashion-MNIST repository contains several key components that work together to provide a complete benchmarking and research platform:

```mermaid
graph LR
    A["Fashion-MNIST System"] --> B["Dataset Files"]
    A --> C["Data Loading Utilities"]
    A --> D["Benchmarking System"]
    A --> E["Visualization Tools"]
    
    B --> B1["data/fashion/*.gz files"]
    
    C --> C1["utils/mnist_reader.py"]
    C --> C2["Various ML Framework Integrations"]
    
    D --> D1["benchmark/runner.py"]
    D --> D2["benchmark/convnet.py"]
    
    E --> E1["t-SNE"]
    E --> E2["PCA"]
    E --> E3["UMAP"]
    E --> E4["PyMDE"]
    
    C1 -.-> F["load_mnist() function"]
    D1 -.-> G["Automated benchmarking<br>of 129 classifiers"]
```

Each component serves a specific purpose in the overall system:

1. **Dataset Files**: The core data files in idx-ubyte format containing the images and labels
2. **Data Loading Utilities**: Tools for loading the dataset into various programming environments
3. **Benchmarking System**: Framework for evaluating and comparing machine learning model performance
4. **Visualization Tools**: Methods for exploring and understanding the dataset structure

Sources: [README.md:44-60](), [README.md:79-103](), [README.md:145-152](), [README.md:232-245]()

## Data Loading Mechanisms

Fashion-MNIST provides multiple ways to load and use the dataset across different programming languages and machine learning frameworks:

```mermaid
flowchart TD
    A["Fashion-MNIST<br>Data Access Methods"] --> B["Native Loading<br>with utils/mnist_reader"]
    A --> C["ML Library<br>Built-in Loaders"]
    A --> D["Other Programming<br>Language Loaders"]
    
    B --> B1["load_mnist() function"]
    B1 --> B2["Returns X_train, y_train<br>X_test, y_test as NumPy arrays"]
    
    C --> C1["TensorFlow/Keras"]
    C --> C2["PyTorch"]
    C --> C3["MXNet Gluon"]
    C --> C4["HuggingFace Datasets"]
    C --> C5["Other ML frameworks"]
    
    D --> D1["C/C++"]
    D --> D2["Java"]
    D --> D3["JavaScript"]
    D --> D4["Swift"]
    D --> D5["R"]
    D --> D6["Other languages"]
    
    B1 -.-> E["mnist_reader.load_mnist('data/fashion', kind='train')"]
    C1 -.-> F["tf.keras.datasets.fashion_mnist.load_data()"]
    C2 -.-> G["torchvision.datasets.FashionMNIST"]
```

### Python/NumPy Loading Example

```python
import mnist_reader
X_train, y_train = mnist_reader.load_mnist('data/fashion', kind='train')
X_test, y_test = mnist_reader.load_mnist('data/fashion', kind='t10k')
```

### TensorFlow Loading Example

```python
from tensorflow.examples.tutorials.mnist import input_data
data = input_data.read_data_sets('data/fashion')
data.train.next_batch(BATCH_SIZE)
```

Sources: [README.md:81-103](), [README.md:107-143]()

## Benchmarking System

Fashion-MNIST includes an automated benchmarking system that evaluates the performance of various machine learning algorithms on the dataset. The system covers 129 classifiers with different parameters and provides a standardized way to compare model performance.

### Benchmark Results

The project maintains a comprehensive list of benchmark results submitted by the community. Here is a sample of model performances:

| Classifier | Preprocessing | Fashion Test Accuracy |
|------------|---------------|------------------------|
| Human Performance | Crowd-sourced evaluation | 0.835 |
| 2 Conv+pooling | None | 0.876 |
| HOG+SVM | HOG | 0.926 |
| GRU+SVM with dropout | None | 0.897 |
| WRN40-4 8.9M params | Standard preprocessing & augmentation | 0.967 |

To run the benchmarking system, use the `benchmark/runner.py` script.

Sources: [README.md:145-152](), [README.md:153-193]()

## Visualization Techniques

Fashion-MNIST provides several visualization techniques to understand the dataset structure and compare it with the original MNIST dataset:

1. **t-SNE**: t-Distributed Stochastic Neighbor Embedding visualization
2. **PCA**: Principal Component Analysis visualization
3. **UMAP**: Uniform Manifold Approximation and Projection visualization
4. **PyMDE**: Python Minimum Distortion Embedding visualization

These visualizations help researchers understand the cluster structure and separability of the dataset classes compared to the original MNIST dataset.

Sources: [README.md:232-245]()

## Related Systems and Applications

Fashion-MNIST has been used in various research contexts, including:

1. **Generative Adversarial Networks (GANs)**: Generating synthetic fashion items
2. **Clustering Algorithms**: Unsupervised learning techniques
3. **Educational Applications**: Teaching machine learning concepts

The dataset's increased complexity over the original MNIST makes it more suitable for modern computer vision tasks while maintaining backward compatibility with MNIST-based code.

Sources: [README.md:198-225]()

## Conclusion

Fashion-MNIST provides a modern alternative to the original MNIST dataset with increased complexity and relevance to contemporary computer vision tasks. Its standardized format, comprehensive loading utilities, benchmarking system, and visualization tools make it an excellent resource for machine learning research and education.

For more information on why Fashion-MNIST was created, see [Motivation and Comparison with MNIST](#1.1).

Sources: [README.md:32-42]()

---

# Page: Motivation and Comparison with MNIST

# Motivation and Comparison with MNIST

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page explains why the Fashion-MNIST dataset was created and how it compares to the original MNIST dataset in terms of complexity, relevance, and performance characteristics. For information about the dataset structure and specifications, see [Dataset Structure](#2).

## Purpose of Fashion-MNIST

Fashion-MNIST was developed by Zalando Research to serve as a direct drop-in replacement for the original MNIST dataset. While maintaining the same image size (28x28 pixels), number of classes (10), and data split structure (60,000 training and 10,000 test examples), Fashion-MNIST addresses several limitations of the original handwritten digits dataset.

Sources: [README.md:24-25]()

## Limitations of the Original MNIST Dataset

The original MNIST dataset, while historically important, has several significant limitations that motivated the creation of Fashion-MNIST:

1. **Too easy for modern algorithms**: Convolutional neural networks can achieve 99.7% accuracy on MNIST, and even traditional machine learning algorithms can reach 97% accuracy with relative ease.

2. **Overused in the research community**: The dataset has been extensively used to the point where many researchers, including Google Brain research scientist Ian Goodfellow, have called for moving away from it.

3. **Not representative of modern computer vision tasks**: The simple digit recognition task does not capture the complexities and challenges of contemporary computer vision problems.

Sources: [README.md:32-42]()

## Dataset Comparison

### Structural Similarities

The following diagram illustrates how Fashion-MNIST maintains the same structure as the original MNIST to enable direct replacement:

```mermaid
graph LR
    subgraph "Dataset Structure Comparison"
        subgraph "MNIST"
            A1["60,000 training images<br>28x28 grayscale"]
            A2["10,000 test images<br>28x28 grayscale"]
            A3["10 classes<br>handwritten digits 0-9"]
            A4["idx file format"]
        end
        
        subgraph "Fashion-MNIST"
            B1["60,000 training images<br>28x28 grayscale"]
            B2["10,000 test images<br>28x28 grayscale"]
            B3["10 classes<br>fashion items"]
            B4["idx file format"]
        end
        
        A1 ---|"Same size"| B1
        A2 ---|"Same size"| B2
        A3 ---|"Same number"| B3
        A4 ---|"Compatible format"| B4
    end
```

Sources: [README.md:24-25](), [README.md:46-55]()

### Complexity Comparison

Fashion-MNIST presents a more challenging classification task compared to the original MNIST, as shown in the accuracy differences across algorithms:

```mermaid
graph TB
    subgraph "Classification Complexity Comparison"
        A["Classification Task"]
        
        B["MNIST<br>Handwritten Digits"]
        C["Fashion-MNIST<br>Clothing Items"]
        
        A --> B
        A --> C
        
        B --> D["Higher Accuracy<br>~99% with CNNs"]
        C --> E["Lower Accuracy<br>~93% with CNNs"]
        
        F["Human Performance<br>83.5% on Fashion-MNIST"]
        
        E --- F
    end
```

Sources: [README.md:40](), [README.md:188]()

## Visual Comparisons

The differences between Fashion-MNIST and MNIST become apparent when visualizing the datasets using dimensionality reduction techniques. These visualizations demonstrate why Fashion-MNIST provides a more challenging and realistic computer vision task.

### t-SNE Visualization Comparison

The t-SNE visualizations show that Fashion-MNIST classes (left) have more overlap and complexity compared to the clearly separated clusters in MNIST (right):

Sources: [README.md:235-236]()

### PCA Visualization Comparison

Principal Component Analysis similarly shows more complex relationships among Fashion-MNIST classes:

Sources: [README.md:238-239]()

### UMAP Visualization Comparison

UMAP visualizations further confirm the increased complexity of Fashion-MNIST:

Sources: [README.md:241-242]()

### PyMDE Visualization Comparison

PyMDE visualizations also demonstrate the more challenging nature of Fashion-MNIST:

Sources: [README.md:244-245]()

## Performance Benchmarking

The table below shows performance comparisons of selected algorithms on both datasets, highlighting the increased difficulty of Fashion-MNIST:

| Algorithm | Fashion-MNIST Accuracy | MNIST Accuracy | Difference |
|-----------|------------------------|----------------|------------|
| 2 Conv+3 FC ~500K parameters | 0.934 | 0.994 | 0.060 |
| GRU+SVM with dropout | 0.897 | 0.988 | 0.091 |
| ResNet18 | 0.949 | 0.979 | 0.030 |
| XgBoost | 0.898 | 0.958 | 0.060 |
| DENSER | 0.953 | 0.997 | 0.044 |
| Human Performance | 0.835 | - | - |

Sources: [README.md:146-194]()

## Implications for Machine Learning Research

The following diagram illustrates how Fashion-MNIST addresses the limitations of the original MNIST dataset for modern machine learning research:

```mermaid
flowchart LR
    subgraph "From MNIST to Fashion-MNIST"
        A["MNIST Limitations"]
        A1["Too Easy for<br>Modern Algorithms"]
        A2["Overused in<br>Research"]
        A3["Not Representative of<br>Modern CV Tasks"]
        
        B["Fashion-MNIST Solutions"]
        B1["More Challenging<br>Classification Task"]
        B2["Fresh Dataset for<br>Benchmarking"]
        B3["Realistic Fashion<br>Domain"]
        
        A --> A1
        A --> A2
        A --> A3
        
        B --> B1
        B --> B2
        B --> B3
        
        A1 -.-> B1
        A2 -.-> B2
        A3 -.-> B3
    end
```

Sources: [README.md:32-42]()

## Practical Applications

Fashion-MNIST has been widely adopted in the machine learning community and is now available as a built-in dataset in many popular libraries, including:

- TensorFlow and Keras
- PyTorch
- MXNet Gluon
- Hugging Face Datasets
- TensorFlow.js
- Kaggle
- And many others

This widespread adoption demonstrates the value and relevance of Fashion-MNIST as a benchmark dataset for modern machine learning research and education.

Sources: [README.md:107-122]()

---

# Page: Dataset Structure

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

# Page: File Format and Specifications

# File Format and Specifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/fashion/train-images-idx3-ubyte.gz](data/fashion/train-images-idx3-ubyte.gz)

</details>



## Purpose and Scope

This document provides detailed information about the file formats used in the Fashion-MNIST dataset, focusing on the idx3-ubyte and idx1-ubyte formats. It explains the binary structure, header format, and data organization to help developers implement custom data loaders. For information about dataset classes and labels, see [Dataset Classes and Labels](#2.2).

Sources: [README.md:48-55]()

## Dataset Files Overview

Fashion-MNIST consists of four main files organized as follows:

| File Name | Content | Examples | Size | Format |
|-----------|---------|----------|------|--------|
| `train-images-idx3-ubyte.gz` | Training set images | 60,000 | 26 MB | Compressed IDX3 |
| `train-labels-idx1-ubyte.gz` | Training set labels | 60,000 | 29 KB | Compressed IDX1 |
| `t10k-images-idx3-ubyte.gz` | Test set images | 10,000 | 4.3 MB | Compressed IDX3 |
| `t10k-labels-idx1-ubyte.gz` | Test set labels | 10,000 | 5.1 KB | Compressed IDX1 |

All files use the same format as the original MNIST dataset, making Fashion-MNIST a direct drop-in replacement. The files are compressed using gzip and must be decompressed before use with most loaders.

Sources: [README.md:48-55]()

## IDX File Format Structure

### IDX Format Overview

The IDX file format is a simple binary format for storing vectors and multidimensional matrices of various numeric types. The filename extensions identify the content type and dimensionality:

- **idx1-ubyte**: 1-dimensional array of unsigned bytes (used for labels)
- **idx3-ubyte**: 3-dimensional array of unsigned bytes (used for images)

```mermaid
flowchart TD
    A["IDX File Format"] --> B["Header Section"]
    A --> C["Data Section"]
    
    B --> D["Magic Number (4 bytes)"]
    B --> E["Dimensions (4 bytes per dimension)"]
    
    D --> F["First 2 bytes: Always 0"]
    D --> G["Third byte: Data Type (0x08 for unsigned byte)"]
    D --> H["Fourth byte: Number of Dimensions"]
    
    C --> I["Raw Data (Row-major order)"]
    
    classDef section stroke-width:2px;
    class B,C section;
```

**Diagram: IDX File Format Structure**

Sources: [README.md:48-55]()

### Binary Header Structure

Each IDX file begins with a header containing metadata about the file's contents:

#### Magic Number (First 4 bytes)
- **Byte 0-1**: Always 0 (zero)
- **Byte 2**: Data type code
  - 0x08: unsigned byte (used in Fashion-MNIST)
  - 0x09: signed byte
  - 0x0B: short (2 bytes)
  - 0x0C: int (4 bytes)
  - 0x0D: float (4 bytes)
  - 0x0E: double (8 bytes)
- **Byte 3**: Number of dimensions (1 for labels, 3 for images)

#### Dimension Sizes (4 bytes per dimension)
- Each dimension size is stored as a 32-bit integer in **big-endian** format

```mermaid
flowchart LR
    subgraph "IDX File Header"
        direction TB
        A["Byte 0-1: 0x00 0x00"] --> B["Byte 2: Data Type (0x08)"]
        B --> C["Byte 3: Dimensions (0x01 or 0x03)"]
        C --> D["Dimension Sizes (4 bytes per dimension)"]
    end
    subgraph "File Data"
        E["Raw data (unsigned bytes)"]
    end
    
    D --> E
```

**Diagram: Binary Header Format**

Sources: [README.md:48-55]()

## Specific File Formats in Fashion-MNIST

### Image Files (`*-images-idx3-ubyte`)

The image files contain 3-dimensional arrays with the following structure:

```mermaid
flowchart TD
    subgraph "Image File Header"
        A["Magic Number: 0x00000803"]
        B["Number of Images (4 bytes)"]
        C["Number of Rows (4 bytes): 28"]
        D["Number of Columns (4 bytes): 28"]
    end
    subgraph "Image File Data"
        E["Pixel Values (1 byte per pixel, 0-255)"]
    end
    
    A --> B --> C --> D --> E
```

**Diagram: Image File Structure**

- **Header**: 16 bytes total
  - First 4 bytes: Magic number (0x00000803)
  - Second 4 bytes: Number of images (60,000 for training, 10,000 for test)
  - Third 4 bytes: Number of rows (28)
  - Fourth 4 bytes: Number of columns (28)
- **Data**: Each pixel is represented as a single unsigned byte with a value between 0 and 255
  - Higher values indicate darker pixel (0 = white, 255 = black)
  - Images are stored row by row
  - Each image is 28×28 = 784 bytes

Sources: [README.md:24](), [README.md:48-55]()

### Label Files (`*-labels-idx1-ubyte`)

The label files contain 1-dimensional arrays with the following structure:

```mermaid
flowchart TD
    subgraph "Label File Header"
        A["Magic Number: 0x00000801"]
        B["Number of Labels (4 bytes)"]
    end
    subgraph "Label File Data"
        C["Label Values (1 byte per label, 0-9)"]
    end
    
    A --> B --> C
```

**Diagram: Label File Structure**

- **Header**: 8 bytes total
  - First 4 bytes: Magic number (0x00000801)
  - Second 4 bytes: Number of labels (60,000 for training, 10,000 for test)
- **Data**: Each label is represented as a single unsigned byte with a value between 0 and 9
  - Each value corresponds to a specific fashion item class

Sources: [README.md:48-55](), [README.md:64-77]()

## Data Organization

### File Relationships

The relationship between image and label files is maintained by index order. The nth image in the image file corresponds to the nth label in the label file.

```mermaid
flowchart TD
    A["train-images-idx3-ubyte"] --> B["Image #1"]
    A --> C["Image #2"]
    A --> D["..."]
    A --> E["Image #60,000"]
    
    F["train-labels-idx1-ubyte"] --> G["Label #1"]
    F --> H["Label #2"]
    F --> I["..."]
    F --> J["Label #60,000"]
    
    B -.-> G
    C -.-> H
    E -.-> J
    
    K["t10k-images-idx3-ubyte"] --> L["Image #1"]
    K --> M["Image #2"]
    K --> N["..."]
    K --> O["Image #10,000"]
    
    P["t10k-labels-idx1-ubyte"] --> Q["Label #1"]
    P --> R["Label #2"]
    P --> S["..."]
    P --> T["Label #10,000"]
    
    L -.-> Q
    M -.-> R
    O -.-> T
```

**Diagram: File Relationship Structure**

Sources: [README.md:48-55]()

### Image Data Representation

Each image in Fashion-MNIST is a 28×28 grayscale image, represented as a two-dimensional array of unsigned bytes.

```mermaid
flowchart TD
    subgraph "Single 28×28 Image"
        direction TB
        A["Row 1 (28 pixels)"]
        B["Row 2 (28 pixels)"]
        C["..."]
        D["Row 28 (28 pixels)"]
    end
    
    E["File Storage"] --> F["Flattened to 784 pixels"]
    F --> G["Stored row by row"]
    
    A --> F
    B --> F
    C --> F
    D --> F
```

**Diagram: Image Data Representation**

Sources: [README.md:24]()

## Compression Format

All four dataset files are compressed using gzip compression to reduce file size for distribution. Before using the files with most data loaders, they must be decompressed.

- Original extension: `.gz`
- Compression algorithm: gzip
- Decompressed file extensions: `.idx3-ubyte` (images) or `.idx1-ubyte` (labels)

Most programming languages and environments provide built-in tools for gzip decompression. The original idx files can be processed directly after decompression.

Sources: [README.md:48-55]()

## Implementing Custom Loaders

When implementing a custom loader for Fashion-MNIST, developers need to:

1. Decompress the gzip files
2. Parse the headers according to the IDX format specification
3. Read the data in correct byte order (big-endian)
4. Process images and labels by matching their indices

The code below illustrates the key operations needed to read IDX files:

- Read the magic number to determine data type and dimensions
- Read dimension sizes (number of items, rows, columns)
- Read data bytes according to dimensions
- Convert image data from 1D array to 2D or 3D representation
- Match images with corresponding labels

Several programming languages already have implementations for reading these files, as referenced in the main documentation.

Sources: [README.md:126-142]()

## Compatibility with Original MNIST

Fashion-MNIST is designed as a drop-in replacement for the original MNIST dataset, sharing identical:

- File format (IDX)
- Image dimensions (28×28)
- Training set size (60,000)
- Test set size (10,000)
- Grayscale pixel value range (0-255)
- Number of classes (10)

This compatibility allows developers to use existing MNIST loaders without modification.

Sources: [README.md:24](), [README.md:48]()

---

# Page: Dataset Classes and Labels

# Dataset Classes and Labels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/img/fashion-mnist-sprite.png](doc/img/fashion-mnist-sprite.png)

</details>



This document provides detailed information about the 10 fashion item classes in the Fashion-MNIST dataset and their corresponding numerical labels. These labels are used throughout the codebase to identify different clothing and accessory categories in the dataset.

For information about the file format specifications of the dataset, see [File Format and Specifications](#2.1).

## Class Categories

Fashion-MNIST consists of 10 distinct fashion item categories, each assigned a numerical label from 0 to 9. The following table lists each class with its corresponding label:

| Label | Description |
| ----- | ----------- |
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

Sources: [README.md:63-77]()

## Class Structure in the Dataset

The following diagram illustrates how the classes are organized in the Fashion-MNIST dataset:

```mermaid
graph TD
    FMD["Fashion-MNIST Dataset"]
    FMD --> Train["Training Set<br>(60,000 examples)"]
    FMD --> Test["Test Set<br>(10,000 examples)"]
    
    Train --> TImages["train-images-idx3-ubyte.gz"]
    Train --> TLabels["train-labels-idx1-ubyte.gz"]
    
    Test --> TestImages["t10k-images-idx3-ubyte.gz"]
    Test --> TestLabels["t10k-labels-idx1-ubyte.gz"]
    
    TLabels --> ClassLabels["Class Labels (0-9)"]
    TestLabels --> ClassLabels
    
    ClassLabels --> C0["0: T-shirt/top"]
    ClassLabels --> C1["1: Trouser"]
    ClassLabels --> C2["2: Pullover"]
    ClassLabels --> C3["3: Dress"]
    ClassLabels --> C4["4: Coat"]
    ClassLabels --> C5["5: Sandal"]
    ClassLabels --> C6["6: Shirt"]
    ClassLabels --> C7["7: Sneaker"]
    ClassLabels --> C8["8: Bag"]
    ClassLabels --> C9["9: Ankle boot"]
```

Sources: [README.md:24](), [README.md:45-55](), [README.md:63-77]()

## Label Representation in Code

This diagram shows how the Fashion-MNIST class labels bridge between natural language descriptions and actual code entities:

```mermaid
graph LR
    subgraph "Code Entity Space"
        YL["y_train/y_test Arrays"]
        MP["model.predict() Output"]
        EC["Evaluation Calculation<br>(accuracy, confusion matrix)"]
    end
    
    subgraph "Numerical Labels"
        L0["0"]
        L1["1"]
        L2["2"]
        L3["3"]
        L4["4"]
        L5["5"]
        L6["6"]
        L7["7"]
        L8["8"]
        L9["9"]
    end
    
    subgraph "Fashion Item Space"
        F0["T-shirt/top"]
        F1["Trouser"]
        F2["Pullover"]
        F3["Dress"]
        F4["Coat"]
        F5["Sandal"]
        F6["Shirt"]
        F7["Sneaker"]
        F8["Bag"]
        F9["Ankle boot"]
    end
    
    YL --> L0 & L1 & L2 & L3 & L4 & L5 & L6 & L7 & L8 & L9
    MP --> L0 & L1 & L2 & L3 & L4 & L5 & L6 & L7 & L8 & L9
    EC --> L0 & L1 & L2 & L3 & L4 & L5 & L6 & L7 & L8 & L9
    
    L0 --- F0
    L1 --- F1
    L2 --- F2
    L3 --- F3
    L4 --- F4
    L5 --- F5
    L6 --- F6
    L7 --- F7
    L8 --- F8
    L9 --- F9
```

Sources: [README.md:83-88](), [README.md:90-98]()

## Accessing Labels in Code

The class labels are stored as integers (0-9) in the dataset files. Here's how you can access these labels using different methods:

### Using the Repository's mnist_reader Utility

```python
import mnist_reader
X_train, y_train = mnist_reader.load_mnist('data/fashion', kind='train')
X_test, y_test = mnist_reader.load_mnist('data/fashion', kind='t10k')

# y_train and y_test contain the class labels (0-9)
```

Sources: [README.md:83-88]()

### Using TensorFlow

```python
from tensorflow.examples.tutorials.mnist import input_data
data = input_data.read_data_sets('data/fashion')

# Get a batch of images and their corresponding labels
images, labels = data.train.next_batch(BATCH_SIZE)
```

Sources: [README.md:90-98]()

### Using Other Machine Learning Libraries

Fashion-MNIST is supported as a built-in dataset in multiple libraries, including:

- TensorFlow/Keras
- PyTorch
- Apache MXNet Gluon
- TensorFlow.js
- HuggingFace Datasets

In these frameworks, the labels follow the same 0-9 numbering convention, maintaining compatibility with code developed for the original MNIST dataset.

Sources: [README.md:107-122]()

## Label Distribution

The Fashion-MNIST dataset contains:
- 60,000 training examples with labels (distributed across the 10 classes)
- 10,000 test examples with labels (distributed across the 10 classes)

The classes are approximately evenly distributed throughout both the training and test sets.

Sources: [README.md:24]()

## Visual Examples of Classes

Each class in the Fashion-MNIST dataset represents a distinct fashion item category. All images are grayscale, sized 28×28 pixels, and centered to highlight the fashion item.

When visualizing the dataset, it's important to note that class labels can sometimes be ambiguous or confusing, particularly between similar items like:
- T-shirt/top (0) and Shirt (6)
- Pullover (2) and Coat (4)
- Sneaker (7) and Ankle boot (9)

This inherent visual ambiguity makes Fashion-MNIST a more challenging and realistic dataset for evaluating machine learning models compared to the original MNIST digits dataset.

Sources: [README.md:26-28](), [README.md:35-42]()

---

# Page: Loading and Using the Dataset

# Loading and Using the Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ja.md](README.ja.md)
- [README.md](README.md)

</details>



This page provides comprehensive instructions for downloading and loading the Fashion-MNIST dataset in various programming environments. It covers multiple methods for accessing the data, from direct downloads to using built-in loaders in popular machine learning frameworks. For information about the dataset structure and file formats, see [Dataset Structure](#2).

## Dataset Access Overview

The Fashion-MNIST dataset can be accessed through several methods, depending on your workflow and requirements:

```mermaid
flowchart TD
    A["Fashion-MNIST Dataset"] --> B["Direct Download"]
    A --> C["Clone GitHub Repository"]
    A --> D["Built-in ML Library Support"]
    
    B --> B1["Download Individual Files"]
    B --> B2["AWS S3 Hosted Files"]
    
    C --> C1["Local Copy with All Files"]
    C --> C2["Access to Benchmark Scripts"]
    
    D --> D1["TensorFlow"]
    D --> D2["PyTorch"]
    D --> D3["Keras"]
    D --> D4["MXNet Gluon"]
    D --> D5["Other Libraries"]
    
    style A stroke-width:2px
```

Sources: [README.md:44-57](). [README.md:107-122]()

## Getting the Data

You can obtain the Fashion-MNIST dataset through direct download links or by cloning the GitHub repository.

### Direct Download

The dataset is stored in the same format as the original MNIST dataset and consists of four files:

| Name | Content | Examples | Size | Link | MD5 Checksum |
| --- | --- | --- | --- | --- | --- |
| `train-images-idx3-ubyte.gz` | Training set images | 60,000 | 26 MB | [Download](http://fashion-mnist.s3-website.eu-central-1.amazonaws.com/train-images-idx3-ubyte.gz) | `8d4fb7e6c68d591d4c3dfef9ec88bf0d` |
| `train-labels-idx1-ubyte.gz` | Training set labels | 60,000 | 29 KB | [Download](http://fashion-mnist.s3-website.eu-central-1.amazonaws.com/train-labels-idx1-ubyte.gz) | `25c81989df183df01b3e8a0aad5dffbe` |
| `t10k-images-idx3-ubyte.gz` | Test set images | 10,000 | 4.3 MB | [Download](http://fashion-mnist.s3-website.eu-central-1.amazonaws.com/t10k-images-idx3-ubyte.gz) | `bef4ecab320f06d8554ea6380940ec79` |
| `t10k-labels-idx1-ubyte.gz` | Test set labels | 10,000 | 5.1 KB | [Download](http://fashion-mnist.s3-website.eu-central-1.amazonaws.com/t10k-labels-idx1-ubyte.gz) | `bb300cfdad3c16e7a12a480ee83cd310` |

### Cloning the Repository

Alternatively, you can clone the GitHub repository, which includes the dataset in the `data/fashion` directory along with scripts for benchmarking and visualization:

```bash
git clone git@github.com:zalandoresearch/fashion-mnist.git
```

Sources: [README.md:48-61]()

## Data Loading Methods

```mermaid
flowchart LR
    subgraph "Fashion-MNIST Files"
        F1["train-images-idx3-ubyte.gz"]
        F2["train-labels-idx1-ubyte.gz"]
        F3["t10k-images-idx3-ubyte.gz"] 
        F4["t10k-labels-idx1-ubyte.gz"]
    end
    
    subgraph "Loading Methods"
        L1["Python/NumPy"] 
        L2["TensorFlow"]
        L3["PyTorch"]
        L4["Keras"]
        L5["Other ML Libraries"]
        L6["Other Languages"]
    end
    
    F1 & F2 & F3 & F4 --> L1
    F1 & F2 & F3 & F4 --> L2
    F1 & F2 & F3 & F4 --> L3
    F1 & F2 & F3 & F4 --> L4
    F1 & F2 & F3 & F4 --> L5
    F1 & F2 & F3 & F4 --> L6
    
    L1 --> R1["X_train, y_train, X_test, y_test"]
    L2 --> R2["data.train, data.test"]
    L3 & L4 & L5 --> R3["Framework-specific Dataset Objects"]
    L6 --> R4["Language-specific Data Structures"]
    
    style F1 stroke-width:2px
    style F2 stroke-width:2px
    style F3 stroke-width:2px
    style F4 stroke-width:2px
```

Sources: [README.md:79-142]()

### Loading Data with Python (NumPy)

Fashion-MNIST can be loaded using the `mnist_reader` utility in the repository:

```python
import mnist_reader
X_train, y_train = mnist_reader.load_mnist('data/fashion', kind='train')
X_test, y_test = mnist_reader.load_mnist('data/fashion', kind='t10k')
```

This returns NumPy arrays where:
- `X_train`: 60,000 training images (2D array of shape [60000, 784])
- `y_train`: 60,000 training labels (1D array of shape [60000])
- `X_test`: 10,000 test images (2D array of shape [10000, 784])
- `y_test`: 10,000 test labels (1D array of shape [10000])

Each image is represented as a 1D array of 784 values (28×28 pixels), with pixel values ranging from 0 to 255.

Sources: [README.md:82-88]()

### Loading Data with TensorFlow

TensorFlow includes tools to directly load the Fashion-MNIST dataset:

```python
from tensorflow.examples.tutorials.mnist import input_data
data = input_data.read_data_sets('data/fashion')

# Retrieve batches for training
batch_x, batch_y = data.train.next_batch(BATCH_SIZE)
```

Important note: Make sure you have downloaded the data and placed it in the `data/fashion` directory. Otherwise, TensorFlow will download and use the original MNIST dataset instead.

You can also specify the source URL directly:

```python
data = input_data.read_data_sets('data/fashion', 
    source_url='http://fashion-mnist.s3-website.eu-central-1.amazonaws.com/')
```

Additionally, TensorFlow provides a high-level API through `tf.keras` for training with Fashion-MNIST:

```python
# Import the Fashion MNIST dataset
fashion_mnist = tf.keras.datasets.fashion_mnist
(train_images, train_labels), (test_images, test_labels) = fashion_mnist.load_data()
```

Sources: [README.md:90-105]()

### Loading Data with Other Machine Learning Libraries

Many popular machine learning libraries now include Fashion-MNIST as a built-in dataset. This eliminates the need to download the dataset manually:

```mermaid
graph TD
    A["Built-in Fashion-MNIST Support"] --> B["PyTorch"]
    A --> C["Keras"]
    A --> D["TensorFlow"]
    A --> E["MXNet Gluon"]
    A --> F["TensorFlow.js"]
    A --> G["Kaggle"]
    A --> H["Edward"]
    A --> I["TensorFlow Datasets"]
    A --> J["Chainer"]
    A --> K["HuggingFace Datasets"]
    A --> L["JuliaML"]
    
    B --> B1["from torchvision import datasets<br>datasets.FashionMNIST(...)"]
    C --> C1["from keras.datasets import fashion_mnist<br>fashion_mnist.load_data()"]
    D --> D1["from tensorflow.keras.datasets import fashion_mnist<br>fashion_mnist.load_data()"]
    E --> E1["from mxnet.gluon.data.vision import datasets<br>datasets.FashionMNIST(...)"]
    F --> F1["JavaScript-based loading"]
    G --> G1["Kaggle notebook integration"]
    H --> H1["Edward probabilistic programming"]
    I --> I1["tfds.load('fashion_mnist')"]
    J --> J1["chainer.datasets.get_fashion_mnist()"]
    K --> K1["datasets.load_dataset('fashion_mnist')"]
    L --> L1["MLDatasets.FashionMNIST"]
    
    style A stroke-width:2px
```

#### Example with PyTorch:

```python
from torchvision import datasets, transforms

# Download and transform the data
transform = transforms.Compose([transforms.ToTensor()])
train_dataset = datasets.FashionMNIST('data', train=True, download=True, transform=transform)
test_dataset = datasets.FashionMNIST('data', train=False, download=True, transform=transform)

# Create data loaders
train_loader = torch.utils.data.DataLoader(train_dataset, batch_size=64, shuffle=True)
test_loader = torch.utils.data.DataLoader(test_dataset, batch_size=64, shuffle=False)
```

#### Example with Keras:

```python
from keras.datasets import fashion_mnist

# Load the data
(x_train, y_train), (x_test, y_test) = fashion_mnist.load_data()

# Normalize the data
x_train = x_train / 255.0
x_test = x_test / 255.0
```

Sources: [README.md:107-122]()

### Loading Data with Other Languages

As Fashion-MNIST follows the same format as the original MNIST dataset, you can use existing MNIST loaders in various programming languages. Here's a list of implementations that should work with Fashion-MNIST (may require decompressing the files first):

```mermaid
graph TD
    A["Fashion-MNIST Loaders<br>in Various Languages"] --> B["C/C++"]
    A --> C["Java"]
    A --> D["Go"]
    A --> E["C#"]
    A --> F["NodeJS"]
    A --> G["Swift"]
    A --> H["R"]
    A --> I["Matlab"]
    A --> J["Ruby"]
    A --> K["Rust"]
    A --> L["Scala"]
    
    B --> B1["wichtounet/mnist library<br>C++ implementation"]
    C --> C1["Java implementations<br>via StackOverflow"]
    D --> D1["neural-go/mnist<br>Go implementation"]
    E --> E1["C# implementation by<br>James McCaffrey"]
    F --> F1["mnist_dl and mnist<br>NodeJS packages"]
    G --> G1["MNISTKit<br>Swift implementation"]
    H --> H1["R implementations<br>on GitHub"]
    I --> I1["UFLDL wiki<br>Matlab implementation"]
    J --> J1["mnist-ruby-test<br>Ruby implementation"]
    K --> K1["vision-rs/fashion_mnist<br>Rust implementation"]
    L --> L1["MXNet Scala API<br>Scala implementation"]
    
    style A stroke-width:2px
```

The implementations for various languages can be found at:
- C: Stack Overflow implementations
- C++: https://github.com/wichtounet/mnist
- Java: Stack Overflow implementations
- Go: https://github.com/schuyler/neural-go/blob/master/mnist/mnist.go
- C#: Various blog posts and GitHub repositories
- NodeJS: Multiple npm packages
- Swift: https://github.com/simonlee2/MNISTKit
- R: Multiple GitHub repositories
- Matlab: UFLDL Stanford Wiki
- Ruby: https://github.com/gbuesing/mnist-ruby-test
- Rust: https://github.com/AtheMathmo/vision-rs
- Scala: MXNet Scala implementations

Sources: [README.md:126-142]()

## Typical Data Processing Pipeline

Once loaded, the Fashion-MNIST dataset typically goes through the following processing steps:

```mermaid
graph LR
    A["Raw Dataset Files"] --> B["Load Data"]
    B --> C["Reshape Data<br>from 784D to 28x28"]
    C --> D["Normalize Pixel Values<br>from [0,255] to [0,1]"]
    D --> E["One-Hot Encode Labels<br>Optional"]
    E --> F["Train/Validation Split<br>Optional"]
    F --> G["Data Augmentation<br>Optional"]
    G --> H["Feed to ML Model"]
    
    style A stroke-width:2px
    style H stroke-width:2px
```

### Common Data Preprocessing Steps

1. **Data reshaping**: Convert flat arrays (784 dimensions) to 2D images (28×28 pixels)
2. **Normalization**: Scale pixel values from [0, 255] to [0, 1] by dividing by 255
3. **One-hot encoding**: Convert label integers to one-hot vectors for certain models
4. **Data augmentation**: Apply transformations like rotation, flipping, or translation to increase effective dataset size

Example preprocessing code (Python with NumPy):

```python
# Load data
X_train, y_train = mnist_reader.load_mnist('data/fashion', kind='train')
X_test, y_test = mnist_reader.load_mnist('data/fashion', kind='t10k')

# Reshape data (if needed)
X_train = X_train.reshape(-1, 28, 28)
X_test = X_test.reshape(-1, 28, 28)

# Normalize pixel values
X_train = X_train / 255.0
X_test = X_test / 255.0
```

Sources: [README.md:82-88](), [README.md:146-196]()

## Summary

This page covered multiple methods for loading and using the Fashion-MNIST dataset:

1. **Direct download** of the four dataset files
2. **Repository cloning** to get the dataset and supporting code
3. **Loading with Python/NumPy** using the `mnist_reader` utility
4. **Loading with TensorFlow** using built-in functions
5. **Loading with other ML libraries** like PyTorch, Keras, etc.
6. **Loading with other programming languages** using existing MNIST loaders

For more detailed information on specific machine learning frameworks and training models with Fashion-MNIST, see the [Benchmarking System](#4) and [Research and Applications](#6) pages.

---

# Page: Using with Python and NumPy

# Using with Python and NumPy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page provides technical documentation on how to load and utilize the Fashion-MNIST dataset with Python and NumPy. Fashion-MNIST is designed to be a drop-in replacement for the original MNIST dataset, maintaining the same file format and structure.

For information about using Fashion-MNIST with TensorFlow, see [Using with TensorFlow](#3.2). For using Fashion-MNIST with PyTorch and other machine learning frameworks, see [Using with PyTorch and Other Frameworks](#3.3).

## Dataset Structure

The Fashion-MNIST dataset follows the same structure as the original MNIST dataset, consisting of four IDX format files:

| File Name | Content | Examples | Size |
| --- | --- | --- | --- |
| `train-images-idx3-ubyte.gz` | Training set images | 60,000 | 26 MB |
| `train-labels-idx1-ubyte.gz` | Training set labels | 60,000 | 29 KB |
| `t10k-images-idx3-ubyte.gz` | Test set images | 10,000 | 4.3 MB |
| `t10k-labels-idx1-ubyte.gz` | Test set labels | 10,000 | 5.1 KB |

Each example is a 28×28 grayscale image with pixel values ranging from 0 to 255. The labels are integers from 0 to 9, each representing a different fashion item category.

Sources: [README.md:45-55]()

## Data Flow Architecture

The following diagram illustrates how the Fashion-MNIST dataset is loaded and processed using Python and NumPy:

```mermaid
flowchart TB
    subgraph "Fashion-MNIST Files"
        train_images["train-images-idx3-ubyte.gz"]
        train_labels["train-labels-idx1-ubyte.gz"]
        test_images["t10k-images-idx3-ubyte.gz"]
        test_labels["t10k-labels-idx1-ubyte.gz"]
    end

    subgraph "mnist_reader Utility"
        load_mnist["load_mnist()"]
    end

    subgraph "NumPy Arrays"
        X_train["X_train (60000, 784)"]
        y_train["y_train (60000,)"]
        X_test["X_test (10000, 784)"]
        y_test["y_test (10000,)"]
    end

    subgraph "Data Processing"
        reshape["reshape(-1, 28, 28)"]
        normalize["normalize (/ 255.0)"]
    end

    train_images --> load_mnist
    train_labels --> load_mnist
    test_images --> load_mnist
    test_labels --> load_mnist
    
    load_mnist --> X_train
    load_mnist --> y_train
    load_mnist --> X_test
    load_mnist --> y_test
    
    X_train --> reshape
    X_test --> reshape
    X_train --> normalize
    X_test --> normalize
```

Sources: [README.md:80-88]()

## Loading Data with mnist_reader Utility

The Fashion-MNIST repository provides a utility module called `mnist_reader` for easy loading of the dataset. This is the simplest way to get started.

```mermaid
sequenceDiagram
    participant User as "Python Script"
    participant Reader as "mnist_reader.load_mnist()"
    participant Files as "Fashion-MNIST Files"
    participant NumPy as "NumPy Library"
    
    User->>Reader: Call with path and kind ('train' or 't10k')
    Reader->>Files: Open appropriate .gz files
    Files->>Reader: Binary data
    Reader->>NumPy: frombuffer() to create arrays
    NumPy->>Reader: Structured arrays
    Reader->>User: Return X (images) and y (labels)
```

To use the `mnist_reader` utility:

1. Ensure the Fashion-MNIST dataset is downloaded to your local machine
2. Import the `mnist_reader` module
3. Call the `load_mnist()` function with appropriate parameters

Example usage as shown in the repository:

```python
import mnist_reader
X_train, y_train = mnist_reader.load_mnist('data/fashion', kind='train')
X_test, y_test = mnist_reader.load_mnist('data/fashion', kind='t10k')
```

The returned variables will have the following structure:
- `X_train`: NumPy array of shape (60000, 784) containing flattened 28×28 grayscale images
- `y_train`: NumPy array of shape (60000,) containing integer labels from 0-9
- `X_test`: NumPy array of shape (10000, 784) containing flattened 28×28 grayscale images
- `y_test`: NumPy array of shape (10000,) containing integer labels from 0-9

Sources: [README.md:83-87]()

## Label Mapping

Each image in the dataset is assigned to one of the following labels:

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

Sources: [README.md:63-77]()

## Common Data Preprocessing Operations

After loading the dataset, several preprocessing operations are typically performed to prepare the data for machine learning models:

### Reshaping Images

Since the images are loaded as flattened arrays (784 pixels in a one-dimensional array), you'll often want to reshape them to their original 28×28 format:

```python
# Reshape to (num_examples, height, width)
X_train_images = X_train.reshape(-1, 28, 28)
X_test_images = X_test.reshape(-1, 28, 28)
```

### Normalizing Pixel Values

Most machine learning algorithms perform better with normalized input data. Common normalization techniques include:

```python
# Normalize to [0, 1] range
X_train_normalized = X_train / 255.0
X_test_normalized = X_test / 255.0

# Alternative: Standardize to mean=0, std=1
X_train_mean = X_train.mean()
X_train_std = X_train.std()
X_train_standardized = (X_train - X_train_mean) / X_train_std
X_test_standardized = (X_test - X_train_mean) / X_train_std
```

### Creating a Validation Set

It's often good practice to separate part of the training data into a validation set:

```python
# Create a validation set (e.g., 10,000 examples)
np.random.seed(42)  # For reproducibility
indices = np.random.permutation(len(X_train))
train_idx, val_idx = indices[10000:], indices[:10000]

X_val = X_train[val_idx]
y_val = y_train[val_idx]
X_train_subset = X_train[train_idx]
y_train_subset = y_train[train_idx]
```

Sources: [README.md:84-87]()

## Manual Loading with NumPy

If you prefer not to use the `mnist_reader` utility, you can load the Fashion-MNIST dataset directly with NumPy. This requires understanding the IDX file format used by the dataset.

The IDX file format consists of:
- Magic number (4 bytes) identifying the data type and dimensions
- Number of dimensions (4 bytes)
- Dimension sizes (4 bytes each)
- Data in row-major order

A manual implementation would involve opening the gzipped IDX files, reading the header information, and parsing the binary data into NumPy arrays.

Sources: [README.md:45-55]()

## Data Structure Visualization

This diagram shows how the Fashion-MNIST data is structured in memory after loading:

```mermaid
graph TD
    subgraph "Image Array (X_train)"
        X1["Image 1 (784 values)"]
        X2["Image 2 (784 values)"]
        X3["..."]
        X4["Image 60000 (784 values)"]
    end
    
    subgraph "Label Array (y_train)"
        y1["Label 1 (0-9)"]
        y2["Label 2 (0-9)"]
        y3["..."]
        y4["Label 60000 (0-9)"]
    end
    
    subgraph "Reshaped Image"
        R[["28x28 Grayscale Matrix"]]
    end
    
    X1 --> R
    y1 --> L["Fashion Item Category"]
    
    subgraph "Integration with ML Frameworks"
        D["Data Loader"]
        M["Model Training"]
        E["Evaluation"]
    end
    
    X_train["X_train (60000, 784)"] --> D
    y_train["y_train (60000,)"] --> D
    D --> M --> E
```

Sources: [README.md:24-28]()

## Benchmarking Considerations

When working with Fashion-MNIST in Python and NumPy, you may want to benchmark different preprocessing techniques and models. The Fashion-MNIST repository includes a benchmarking system that has evaluated 129 different classifiers.

Some common preprocessing techniques used in successful benchmarks include:
- Normalization
- Random horizontal flipping
- Random vertical flipping
- Random translation
- Random rotation

Sources: [README.md:145-152]()

## Conclusion

This page has covered how to load and process the Fashion-MNIST dataset using Python and NumPy. The dataset is designed to be a drop-in replacement for the original MNIST dataset, making it compatible with existing code and pipelines developed for MNIST.

For more advanced applications such as training specific model architectures, refer to the framework-specific pages or the benchmarking section.

---

# Page: Using with TensorFlow

# Using with TensorFlow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)

</details>



This page provides comprehensive instructions for loading and using the Fashion-MNIST dataset with TensorFlow. It covers both the legacy way of loading the dataset using the MNIST utilities in TensorFlow and the modern approach using TensorFlow's built-in datasets API. For information about using Fashion-MNIST with other frameworks, see [Using with PyTorch and Other Frameworks](#3.3).

## Data Loading Options

TensorFlow offers multiple ways to load the Fashion-MNIST dataset:

1. Using `tf.examples.tutorials.mnist.input_data` (legacy approach)
2. Using TensorFlow's built-in datasets module (`tf.keras.datasets.fashion_mnist`)
3. Using TensorFlow Datasets (`tfds.load('fashion_mnist')`)

The following sections detail each approach.

### Legacy Approach: Using input_data Module

The original MNIST dataset utilities in TensorFlow can be repurposed to load Fashion-MNIST. This is the most direct drop-in replacement method.

```mermaid
flowchart TD
    A["Fashion-MNIST Files"] --> B["input_data.read_data_sets()"]
    B --> C["DataSets Object"]
    C --> D["train.images/train.labels"]
    C --> E["test.images/test.labels"]
    C --> F["validation.images/validation.labels"]
    D --> G["Batching (train.next_batch())"]
    G --> H["TensorFlow Model"]
```

**Basic Usage:**

To use this approach, make sure you have downloaded the dataset (as described in [Dataset Structure](#2)) and placed it in a directory, for example `data/fashion`.

```python
from tensorflow.examples.tutorials.mnist import input_data
data = input_data.read_data_sets('data/fashion')

# Access training data
X_batch, y_batch = data.train.next_batch(BATCH_SIZE)
```

**Direct Download Method:**

Alternatively, you can specify a source URL to automatically download the dataset:

```python
data = input_data.read_data_sets('data/fashion', 
                                source_url='http://fashion-mnist.s3-website.eu-central-1.amazonaws.com/')
```

**Important Note:** If you don't specify the correct directory or source_url, TensorFlow will default to downloading and using the original MNIST dataset instead of Fashion-MNIST.

Sources: [README.md:90-103]()

### Modern Approach: Using tf.keras.datasets

For newer TensorFlow versions (>=1.10), the recommended approach is to use the built-in Fashion-MNIST dataset through the Keras API.

```mermaid
flowchart TD
    A["tf.keras.datasets.fashion_mnist"] --> B["fashion_mnist.load_data()"]
    B --> C["(X_train, y_train), (X_test, y_test)"]
    C --> D["Data Preprocessing"]
    D --> E["tf.keras Model"]
    E --> F["model.fit()"]
```

**Basic Usage:**

```python
import tensorflow as tf

# Load the Fashion-MNIST dataset
(X_train, y_train), (X_test, y_test) = tf.keras.datasets.fashion_mnist.load_data()

# Normalize the data
X_train = X_train / 255.0
X_test = X_test / 255.0

# Build and train a model
model = tf.keras.Sequential([
    tf.keras.layers.Flatten(input_shape=(28, 28)),
    tf.keras.layers.Dense(128, activation='relu'),
    tf.keras.layers.Dense(10)
])

model.compile(optimizer='adam',
              loss=tf.keras.losses.SparseCategoricalCrossentropy(from_logits=True),
              metrics=['accuracy'])

model.fit(X_train, y_train, epochs=10)
```

Sources: [README.md:104-105]()

### Using TensorFlow Datasets (TFDS)

TensorFlow Datasets provides an even more modern way to access Fashion-MNIST, with built-in preprocessing and augmentation options.

```mermaid
flowchart TD
    A["tensorflow_datasets Library"] --> B["tfds.load('fashion_mnist')"]
    B --> C["Dataset Object"]
    C --> D["ds.map(preprocessing)"]
    D --> E["ds.batch(batch_size)"]
    E --> F["ds.prefetch()"]
    F --> G["tf.keras Model"]
    G --> H["model.fit(ds_train)"]
```

**Basic Usage:**

```python
import tensorflow as tf
import tensorflow_datasets as tfds

# Load the dataset
ds_train, ds_test = tfds.load('fashion_mnist', split=['train', 'test'], as_supervised=True)

# Preprocessing function
def normalize_img(image, label):
    return tf.cast(image, tf.float32) / 255.0, label

# Apply preprocessing and create batches
ds_train = ds_train.map(normalize_img)
ds_train = ds_train.batch(128)
ds_train = ds_train.prefetch(tf.data.experimental.AUTOTUNE)

ds_test = ds_test.map(normalize_img)
ds_test = ds_test.batch(128)

# Build and train a model
model = tf.keras.Sequential([...])
model.compile(...)
model.fit(ds_train, epochs=10, validation_data=ds_test)
```

Sources: [README.md:117-118]()

## Data Structure and Format

When working with Fashion-MNIST in TensorFlow, it's important to understand the structure of the loaded data:

| Loading Method | Training Data Shape | Test Data Shape | Label Type | Image Value Range |
|----------------|---------------------|-----------------|------------|-------------------|
| input_data     | (60000, 784)        | (10000, 784)    | one-hot    | 0-1 (float)       |
| keras.datasets | (60000, 28, 28)     | (10000, 28, 28) | integer    | 0-255 (uint8)     |
| tfds           | (60000, 28, 28, 1)  | (10000, 28, 28, 1) | integer | 0-255 (uint8)     |

Note that with the legacy approach using `input_data`, images are flattened into 784-dimensional vectors (28×28=784). With keras.datasets, images maintain their 2D structure, and with tfds, a channel dimension is added (making the images 3D tensors).

## Official TensorFlow Tutorial

TensorFlow provides an official tutorial for using Fashion-MNIST with tf.keras. This tutorial demonstrates a complete workflow, including:

1. Loading the data
2. Exploring the data
3. Building a simple classification model
4. Training the model
5. Evaluating the model
6. Making predictions

The tutorial can be found at: https://www.tensorflow.org/tutorials/keras/classification

Sources: [README.md:105]()

## Troubleshooting

### Common Issues

**Loading Original MNIST Instead of Fashion-MNIST:**
- If you're using the legacy approach and see digits instead of clothing items, you might be loading the original MNIST dataset. Make sure you've specified the correct directory or source_url.

**Memory Issues with Large Batch Sizes:**
- Fashion-MNIST contains 60,000 training examples. Large batch sizes might cause memory issues on some hardware. Consider reducing batch size if you encounter out-of-memory errors.

**Image Shape Mismatches:**
- Different loading methods provide different tensor shapes. Ensure your model's input layer matches the shape of your data.

## Example Integration with TensorFlow Model

The following diagram shows a complete workflow for integrating Fashion-MNIST with a typical TensorFlow model:

```mermaid
flowchart TD
    A["fashion_mnist.load_data()"] --> B["(X_train, y_train), (X_test, y_test)"]
    B --> C["Data Preprocessing"]
    C --> D["input_layer = tf.keras.layers.Input(shape=(28, 28))"]
    D --> E["feature_layers = ..."]
    E --> F["output_layer = tf.keras.layers.Dense(10, activation='softmax')"]
    F --> G["model = tf.keras.Model(inputs=input_layer, outputs=output_layer)"]
    G --> H["model.compile(optimizer='adam', loss='sparse_categorical_crossentropy')"]
    H --> I["model.fit(X_train, y_train)"]
    I --> J["model.evaluate(X_test, y_test)"]
    J --> K["model.predict(new_samples)"]
```

Sources: [README.md:90-105](), [README.md:117-118]()

## Performance Considerations

When working with Fashion-MNIST in TensorFlow, consider these performance optimization techniques:

1. **Data Prefetching**: Use `dataset.prefetch()` to overlap data preprocessing and model execution
2. **Caching**: Use `dataset.cache()` after preprocessing steps that don't change between epochs
3. **Vectorized Operations**: Prefer vectorized operations over loops when preprocessing
4. **Mixed Precision Training**: On compatible hardware, use mixed precision to speed up training

These optimizations can significantly improve training speed, especially when working with more complex models.

By following the instructions on this page, you should be able to effectively load and utilize the Fashion-MNIST dataset within your TensorFlow projects, whether you're using legacy code or modern TensorFlow APIs.

---

# Page: Using with PyTorch and Other Frameworks

# Using with PyTorch and Other Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ja.md](README.ja.md)
- [README.md](README.md)

</details>



This document provides instructions for using the Fashion-MNIST dataset with PyTorch and various other machine learning frameworks. Many libraries now include built-in support for Fashion-MNIST, eliminating the need to manually download and process the dataset files.

For loading with Python and NumPy, see [Using with Python and NumPy](#3.1).
For TensorFlow-specific instructions, see [Using with TensorFlow](#3.2).
For loading with other programming languages, see [Loading Data with Other Languages](#3.4).

## Loading Fashion-MNIST with PyTorch

PyTorch provides built-in support for the Fashion-MNIST dataset through its `torchvision.datasets` module, making it easy to load and use the dataset for training and testing machine learning models.

### PyTorch Data Loading Pipeline

The diagram below illustrates the data loading pipeline for Fashion-MNIST in PyTorch:

```mermaid
graph TD
    A["Fashion-MNIST Dataset"] -->|"torchvision.datasets.FashionMNIST"| B["Raw Dataset"]
    B -->|"transform=transforms.Compose"| C["Transformed Dataset"]
    C -->|"torch.utils.data.DataLoader"| D["DataLoader"]
    D -->|"for batch in dataloader"| E["Training/Evaluation Loop"]
    
    F["Transformations"] -->|"transforms.ToTensor()"| G["Convert to Tensor"]
    G -->|"transforms.Normalize()"| H["Normalize Data"]
    F -.->|"Applied via"| C
```

Sources: [README.md:114]()

The `torchvision.datasets.FashionMNIST` class handles downloading the dataset if it's not already present in the specified directory. You can apply transformations to the data using the `transforms` module, which allows for operations like converting to tensors, normalization, and data augmentation.

### Common Transformations with PyTorch

Here are common transformations used with Fashion-MNIST in PyTorch:

| Transformation | Purpose | Parameters |
|----------------|---------|------------|
| `ToTensor` | Convert image to PyTorch tensor | None |
| `Normalize` | Normalize tensor with mean and std | mean=(0.5,), std=(0.5,) |
| `RandomHorizontalFlip` | Data augmentation by flipping | probability=0.5 |
| `RandomRotation` | Data augmentation by rotation | degrees=10 |
| `Resize` | Resize images | size=(32, 32) |

Sources: [README.md:114]()

## Using Fashion-MNIST with Other ML Frameworks

Many popular machine learning frameworks include built-in support for Fashion-MNIST, eliminating the need to download and process the dataset manually.

### Supported Frameworks

The table below shows the different frameworks that offer built-in support for Fashion-MNIST:

| Framework | API/Module | Access Method |
|-----------|------------|---------------|
| PyTorch | `torchvision.datasets` | `FashionMNIST` class |
| Keras | `keras.datasets` | `fashion_mnist.load_data()` |
| TensorFlow | `tf.keras.datasets` | `fashion_mnist.load_data()` |
| MXNet Gluon | `mxnet.gluon.data.vision.datasets` | `FashionMNIST` class |
| TensorFlow.js | `tfjs-examples` | Via data.js file |
| Chainer | `chainer.datasets` | `get_fashion_mnist()` function |
| Edward | API observations | `fashion_mnist` module |
| Torch | Community implementation | Via GitHub repo |
| HuggingFace Datasets | `datasets` library | `load("fashion_mnist")` |
| Activeloop Hub | Hub library | Documented API |
| TensorFlow Datasets | `tensorflow_datasets` | `load("fashion_mnist")` |
| JuliaML | `MLDatasets.jl` | `FashionMNIST` module |

Sources: [README.md:110-122]()

### Framework-Specific Loading Workflows

The diagram below illustrates how Fashion-MNIST is loaded in different frameworks:

```mermaid
flowchart TD
    A["Fashion-MNIST Dataset"] --> B["PyTorch"]
    A --> C["TensorFlow/Keras"]
    A --> D["MXNet Gluon"]
    A --> E["Other Frameworks"]
    
    subgraph "PyTorch"
        B1["torchvision.datasets.FashionMNIST"] --> B2["Apply Transformations"]
        B2 --> B3["Create DataLoader"]
        B3 --> B4["Iterate in Batches"]
    end
    
    subgraph "TensorFlow/Keras"
        C1["fashion_mnist.load_data()"] --> C2["Preprocess Arrays"]
        C2 --> C3["tf.data.Dataset (optional)"]
        C3 --> C4["Batch and Iterate"]
    end
    
    subgraph "MXNet Gluon"
        D1["gluon.data.vision.FashionMNIST"] --> D2["Apply Transformations"]
        D2 --> D3["Create DataLoader"]
        D3 --> D4["Iterate in Batches"]
    end
    
    subgraph "Other Frameworks"
        E1["Framework-specific API"] --> E2["Framework-specific Processing"]
        E2 --> E3["Framework-specific Batching"]
    end
    
    B --> B1
    C --> C1
    D --> D1
    E --> E1
```

Sources: [README.md:107-122]()

## Common Data Pre-processing and Augmentation Techniques

Proper pre-processing and data augmentation are important for achieving good performance on Fashion-MNIST. Below is a typical pre-processing pipeline used across frameworks:

```mermaid
flowchart LR
    A["Raw Images"] --> B["Convert to Float"]
    B --> C["Normalization"]
    C --> D["Reshape if needed"]
    D --> E["One-hot Encode Labels"]
    
    subgraph "Normalization Approaches"
        N1["Simple Scaling: X / 255.0"]
        N2["Zero-Centered: (X / 255.0) * 2 - 1"]
        N3["Mean/Std: (X - mean) / std"]
    end
    
    C --- N1
    C --- N2
    C --- N3
```

Sources: [README.md:157-177]()

### Pre-processing Techniques

| Technique | Description | Typical Implementation |
|-----------|-------------|------------------------|
| Normalization | Scale pixel values to range [0,1] or [-1,1] | Division by 255, then optionally rescale |
| Mean/Std Normalization | Subtract mean and divide by standard deviation | Apply channel-wise normalization |
| Reshape | Adapt image dimensions to model requirements | Add channel dimension for CNNs |
| One-hot Encoding | Convert categorical labels to one-hot vectors | Framework-specific one-hot encoding |

Sources: [README.md:157-187]()

### Data Augmentation Techniques

Data augmentation is widely used to improve model performance on Fashion-MNIST:

| Technique | Description | Performance Impact |
|-----------|-------------|-------------------|
| Random Horizontal Flips | Horizontally flip images randomly | Moderate improvement |
| Random Rotation | Rotate images by small angles | Small improvement |
| Random Crops | Crop and resize images | Moderate improvement |
| Random Erasing | Randomly erase rectangular regions | Significant improvement |
| Translation | Shift images by small amounts | Small improvement |

Sources: [README.md:157-187]()

## Model Architecture Patterns

Below is a comparison of different model architectures commonly used with Fashion-MNIST across frameworks:

```mermaid
flowchart TD
    Input["Input Image (28x28)"] --> CNN["CNN-based Models"]
    Input --> MLP["MLP-based Models"]
    Input --> ADV["Advanced Models"]
    
    subgraph "CNN Architectures"
        CNN1["Basic: 2 Conv + Pooling"]
        CNN2["Medium: 3 Conv + Pooling + BN"]
        CNN3["Complex: 5+ Conv + BN + Pooling"]
    end
    
    subgraph "MLP Architectures"
        MLP1["Simple: 256-128-100 Neurons"]
        MLP2["Medium: 512-256-128 Neurons"]
        MLP3["Deep: Multiple Hidden Layers"]
    end
    
    subgraph "Advanced Architectures"
        ADV1["ResNet/WideResNet"]
        ADV2["DenseNet"]
        ADV3["Capsule Networks"]
        ADV4["GRU+SVM Hybrid"]
    end
    
    CNN --> CNN1
    CNN --> CNN2
    CNN --> CNN3
    
    MLP --> MLP1
    MLP --> MLP2
    MLP --> MLP3
    
    ADV --> ADV1
    ADV --> ADV2
    ADV --> ADV3
    ADV --> ADV4
```

Sources: [README.md:157-193]()

## Performance Benchmarks

The Fashion-MNIST repository includes benchmarks comparing various models across different frameworks. Here's a selection of notable results:

| Model | Framework | Pre-processing | Test Accuracy |
|-------|-----------|----------------|--------------|
| 2 Conv+pooling | PyTorch | None | 0.903 |
| 2 Conv+pooling | TensorFlow | None | 0.916 |
| 2 Conv+pooling+BN | Keras | None | 0.934 |
| 3 Conv+2 FC | Various | None | 0.907 |
| WRN40-4 | PyTorch | Standard + Augmentation | 0.967 |
| DenseNet-BC | PyTorch | Standard + Augmentation | 0.954 |
| Capsule Network | TensorFlow | Normalization + Shift + Flip | 0.936 |
| Human Performance | N/A | N/A | 0.835 |

Sources: [README.md:146-193]()

## Framework Integration Details

### PyTorch Integration

The `torchvision.datasets.FashionMNIST` class in PyTorch inherits from `torch.utils.data.Dataset` and provides the following features:

- Automatic downloading and extraction of the dataset
- Application of transformations to images
- Integration with PyTorch's `DataLoader` for efficient batch loading
- Support for both training and test splits
- Conversion of label indices to human-readable class names

### Keras/TensorFlow Integration

In Keras and TensorFlow, the Fashion-MNIST dataset is integrated through:

- Direct API access via `tf.keras.datasets.fashion_mnist.load_data()`
- Returns NumPy arrays ready for model training
- Support for TensorFlow's data pipeline via `tf.data.Dataset`
- Integration with Keras model fitting API

### MXNet Gluon Integration

MXNet Gluon provides access to Fashion-MNIST through:

- The `mxnet.gluon.data.vision.datasets.FashionMNIST` class
- Support for transformations through the transform API
- Integration with Gluon's `DataLoader` for efficient batch processing
- Support for both training and test splits

### HuggingFace Datasets Integration

The HuggingFace Datasets library integrates Fashion-MNIST through:

- Simple loading via `datasets.load_dataset("fashion_mnist")`
- Returns a dataset dictionary with train and test splits
- Integration with the broader HuggingFace ecosystem
- Support for transformations and data processing operations

## Summary

Fashion-MNIST is widely supported across machine learning frameworks, making it easy to use as a drop-in replacement for the original MNIST dataset. This document has covered:

1. How to load and use Fashion-MNIST with PyTorch
2. How to access the dataset through other frameworks like Keras, TensorFlow, and MXNet Gluon
3. Common pre-processing and data augmentation techniques used with Fashion-MNIST
4. Performance benchmarks across different model architectures

For additional information about benchmarking and visualization, see the [Benchmark](#4) and [Visualization Techniques](#5) sections of the wiki.

Sources: [README.md:107-124](), [README.md:146-193]()

---

# Page: Loading Data with Other Languages

# Loading Data with Other Languages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ja.md](README.ja.md)
- [README.md](README.md)

</details>



This page provides instructions for loading Fashion-MNIST data in programming languages other than Python, TensorFlow, and PyTorch. Fashion-MNIST follows the same file format as the original MNIST dataset, making it compatible with existing MNIST loaders. For instructions on loading data with Python and NumPy, see [Using with Python and NumPy](#3.1), for TensorFlow, see [Using with TensorFlow](#3.2), and for PyTorch and other frameworks, see [Using with PyTorch and Other Frameworks](#3.3).

## File Format Compatibility

Fashion-MNIST maintains complete compatibility with the original MNIST file format. This means that existing MNIST data loaders, regardless of programming language, can typically load Fashion-MNIST without modification.

```mermaid
flowchart TD
    A["Fashion-MNIST Files"] --- B["Same Structure as MNIST"]
    B --> C["idx3-ubyte Format (Images)"]
    B --> D["idx1-ubyte Format (Labels)"]
    A --> E["Language Loaders"]
    E --> F["C/C++"]
    E --> G["Java"]
    E --> H["JavaScript"]
    E --> I["Go"]
    E --> J["Other Languages"]
```

Sources: [README.md:44-56](), [README.md:126-143]()

## Common Steps for Loading Data

Regardless of the programming language, most implementations follow these general steps to load the Fashion-MNIST data:

1. **Download the data files** from the official source
2. **Decompress the gzipped files** if they haven't been decompressed
3. **Parse the IDX file format** to extract images and labels
4. **Process the data** into a format suitable for your application

```mermaid
flowchart LR
    A["Download\nData Files"] --> B["Decompress\nGzip Files"]
    B --> C["Parse IDX\nFormat"]
    C --> D["Process Data for\nApplication"]
    
    E["File Headers"] --> C
    F["Byte Ordering"] --> C
```

Sources: [README.md:44-56](), [README.md:126-143]()

## IDX File Format Specification

To correctly load the data, you need to understand the IDX file format. IDX is a simple format for vectors and multidimensional matrices of various numerical types.

The basic format is:
- First 4 bytes: Magic number (MSB first integer)
- Second byte: Data type (0x08: unsigned byte, 0x09: signed byte, etc.)
- Third byte: Dimensionality of the data (1 for vectors, 2 for matrices, etc.)
- 4-byte integers: Size in each dimension

For Fashion-MNIST:
- Label files (`*-labels-idx1-ubyte`) contain 1D vectors (dimensionality=1)
- Image files (`*-images-idx3-ubyte`) contain 3D matrices (dimensionality=3) representing multiple 28×28 images

| File Type | Magic Number | Type | Dims | Dim Sizes | Data |
|-----------|--------------|------|------|-----------|------|
| Labels | 0x00000801 | unsigned byte | 1 | [60000] or [10000] | Label values (0-9) |
| Images | 0x00000803 | unsigned byte | 3 | [60000,28,28] or [10000,28,28] | Pixel values (0-255) |

Sources: [README.md:44-56]()

## Language-Specific Implementations

### C/C++

C and C++ implementations typically involve direct byte reading and handling of endianness conversion.

```mermaid
flowchart TD
    A["C/C++ Implementation"] --> B["File I/O Functions"]
    B --> C["fopen()/ifstream"]
    B --> D["fread()/read()"]
    A --> E["Byte Processing"]
    E --> F["Endian Conversion"]
    E --> G["Memory Allocation"]
    A --> H["Data Structures"]
    H --> I["Arrays/Vectors for\nImages and Labels"]
```

Existing implementations:
- [C implementation on Stack Overflow](https://stackoverflow.com/a/10409376)
- [C++ implementation by wichtounet](https://github.com/wichtounet/mnist)

Sources: [README.md:130-131]()

### Java and JVM Languages

Java implementations need to handle file reading and big-endian byte ordering.

```mermaid
flowchart TD
    A["Java Implementation"] --> B["File I/O"]
    B --> C["FileInputStream"]
    B --> D["DataInputStream"]
    A --> E["Byte Processing"]
    E --> F["ByteBuffer with\nBIG_ENDIAN order"]
    A --> G["Data Structures"]
    G --> H["Arrays/Lists for\nImages and Labels"]
    A --> I["Scala/JuliaML Wrappers"]
```

Existing implementations:
- [Java implementation on Stack Overflow](https://stackoverflow.com/a/8301949)
- [Scala tutorial for MNIST at MXNet](http://mxnet.io/tutorials/scala/mnist.html)
- [JuliaML datasets package](https://juliaml.github.io/MLDatasets.jl/latest/datasets/FashionMNIST/)

Sources: [README.md:132-133](), [README.md:120]()

### JavaScript and Node.js

JavaScript implementations can leverage Node.js Buffer capabilities for binary data processing.

```mermaid
flowchart TD
    A["JavaScript/Node.js"] --> B["File I/O"]
    B --> C["fs.readFile"]
    B --> D["Stream API"]
    A --> E["Binary Processing"]
    E --> F["Buffer Objects"]
    E --> G["TypedArrays"]
    A --> H["Data Structures"]
    H --> I["Arrays/Objects for\nImages and Labels"]
```

Existing implementations:
- [Node.js implementation by ApelSYN](https://github.com/ApelSYN/mnist_dl)
- [JavaScript implementation by cazala](https://github.com/cazala/mnist)

Sources: [README.md:137]()

### Other Languages

Several other languages have implementations available for loading Fashion-MNIST data.

| Language | Implementation Link | Notes |
|----------|---------------------|-------|
| Go | [neural-go/mnist.go](https://github.com/schuyler/neural-go/blob/master/mnist/mnist.go) | Uses Go's binary package |
| C# | [Reading MNIST with C#](https://jamesmccaffrey.wordpress.com/2013/11/23/reading-the-mnist-data-set-with-c/) | .NET implementation |
| Swift | [MNISTKit](https://github.com/simonlee2/MNISTKit) | Swift implementation |
| R | [MNIST with R](https://gist.github.com/brendano/39760) | R implementation |
| Matlab | [Using MNIST Dataset](http://ufldl.stanford.edu/wiki/index.php/Using_the_MNIST_Dataset) | Matlab tutorial |
| Ruby | [mnist_loader.rb](https://github.com/gbuesing/mnist-ruby-test/blob/master/train/mnist_loader.rb) | Ruby implementation |
| Rust | [vision-rs/fashion_mnist.rs](https://github.com/AtheMathmo/vision-rs/blob/master/src/fashion_mnist.rs) | Rust implementation |

Sources: [README.md:134-142]()

## Adapting Existing MNIST Loaders for Fashion-MNIST

Since Fashion-MNIST is fully compatible with the original MNIST format, existing MNIST loaders can be used with minimal or no modifications. Here are the key considerations:

```mermaid
flowchart TD
    A["Adapting MNIST Loaders"] --> B["File Path Changes"]
    B --> C["Point to\nFashion-MNIST files"]
    A --> D["Label Interpretation"]
    D --> E["Fashion-MNIST: 0=T-shirt, 1=Trouser, etc."]
    D --> F["MNIST: 0-9 are digits"]
    A --> G["Data Validation"]
    G --> H["Verify Image Count\n(60,000 train, 10,000 test)"]
    G --> I["Verify Image Size\n(28×28 pixels)"]
```

Key points when adapting:

1. **Update file paths**: Point to Fashion-MNIST files instead of original MNIST files
2. **Label interpretation**: Fashion-MNIST labels represent clothing items, not digits
3. **Verify dimensions**: Ensure that your loader correctly handles the 28×28 image size
4. **Data preprocessing**: Any preprocessing used for MNIST should work for Fashion-MNIST

Sources: [README.md:24-26](), [README.md:64-77](), [README.md:126-128]()

## Best Practices for Implementation

When implementing or adapting a loader for Fashion-MNIST, consider these best practices:

1. **Memory efficiency**: Fashion-MNIST contains 70,000 images total (60,000 training + 10,000 test). Consider batch loading for memory-constrained environments.

2. **Validation**: Implement sanity checks to verify that your loader is working correctly:
   - Check that you have the expected number of images and labels
   - Verify that image dimensions are 28×28
   - Confirm that labels are in the range 0-9

3. **Error handling**: Implement proper error checking for file operations and format parsing

4. **Reusability**: Design your loader to be reusable and configurable, potentially supporting both MNIST and Fashion-MNIST

```mermaid
flowchart TD
    A["Fashion-MNIST Loader\nImplementation"] --> B["Input Handling"]
    B --> C["File Path Configuration"]
    B --> D["Download Support"]
    A --> E["Format Processing"]
    E --> F["IDX Format Parser"]
    E --> G["Gzip Decompression"]
    A --> H["Output Interface"]
    H --> I["Native Data Structures"]
    H --> J["ML Framework\nCompatibility"]
    A --> K["Error Handling"]
    K --> L["File Access Errors"]
    K --> M["Format Validation"]
```

Sources: [README.md:44-56](), [README.md:126-143]()

## Verification of Loaded Data

To ensure your loader is working correctly, verify that:

1. **Training data** contains 60,000 images and labels
2. **Test data** contains 10,000 images and labels
3. **Each image** is 28×28 pixels (784 total pixels per image)
4. **Labels** range from 0 to 9, corresponding to the Fashion-MNIST classes
5. **Data distribution** looks reasonable (try visualizing some samples)

The Fashion-MNIST dataset contains the following label mappings:

| Label | Description |
|-------|-------------|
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

Sources: [README.md:64-77](), [README.md:126-143]()

## Conclusion

The Fashion-MNIST dataset is designed to be a drop-in replacement for the original MNIST dataset, maintaining the same file format and structure. This makes it compatible with existing MNIST loaders across various programming languages. By understanding the IDX file format and following the implementation guidelines provided, you can successfully load Fashion-MNIST data in your language of choice.

For further details on using Fashion-MNIST with specific machine learning frameworks, refer to the following pages:
- [Using with Python and NumPy](#3.1)
- [Using with TensorFlow](#3.2)
- [Using with PyTorch and Other Frameworks](#3.3)

Sources: [README.md:24-30](), [README.md:126-143]()

---

# Page: Benchmarking System

# Benchmarking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [app.py](app.py)
- [benchmark/__init__.py](benchmark/__init__.py)

</details>



## Purpose and Scope

The Benchmarking System is a core component of the Fashion-MNIST project that provides an automated framework for evaluating machine learning algorithms on the Fashion-MNIST dataset. This system enables consistent comparison of different classifier models, tracking their performance metrics, and visualizing the results. This document covers the architecture, components, and functionality of the benchmarking system, detailing how it evaluates machine learning models and organizes benchmark results.

For information about benchmark results and performance metrics, see [Benchmark Results and Performance Metrics](#4.1). For instructions on running the benchmark system yourself, see [Running the Benchmark System](#4.2).

Sources: [README.md:145-146]()

## System Overview

The Fashion-MNIST Benchmarking System is built around automated evaluation of machine learning classifiers. The system currently covers 129 different classifiers with various parameter configurations, primarily focusing on traditional machine learning approaches rather than deep learning models.

```mermaid
flowchart TD
    A["Fashion-MNIST Dataset"] --> B["Benchmarking System"]
    B --> C["benchmark/runner.py<br>JobManager Class"]
    C --> D["Classifier Evaluation"]
    C --> E["Results Collection"]
    E --> F["Performance Metrics"]
    F --> G["Web Visualization"]
    
    D --> D1["129+ Classifiers"]
    D --> D2["Parameter Configurations"]
    
    F --> F1["Accuracy"]
    F --> F2["Training Time"]
    
    H["Docker Environment"] --> C
```

The benchmarking system serves as a standardized evaluation platform, allowing researchers and practitioners to compare their models against a common baseline and assess the relative difficulty of Fashion-MNIST versus the original MNIST dataset.

Sources: [README.md:145-149](), [app.py:3]()

## Architecture and Components

The benchmarking system consists of several interconnected components that work together to evaluate models and collect performance data.

```mermaid
classDiagram
    class JobManager {
        +start()
        -evaluate_classifiers()
        -collect_results()
    }
    
    class UploadS3Thread {
        +start()
        +run()
    }
    
    class Classifier {
        +fit()
        +predict()
        +evaluate()
    }
    
    JobManager --> Classifier : evaluates
    JobManager --> UploadS3Thread : uses
```

### Core Components

1. **JobManager**: The central class that orchestrates the benchmarking process, including model training, evaluation, and result collection.

2. **Benchmark Runner**: Implemented in `benchmark/runner.py`, this component handles the execution of benchmarking tasks, including setting up the environment, loading data, and running evaluations.

3. **S3 Upload Thread**: A background process that synchronizes benchmark results to AWS S3 for public access and visualization.

4. **Docker Environment**: A containerized environment that ensures consistent execution across different systems and simplifies deployment.

Sources: [app.py:3-20](), [Dockerfile:1-19]()

## Benchmarking Process

The benchmarking system follows a standardized workflow to ensure consistent and reproducible evaluations:

```mermaid
sequenceDiagram
    participant U as User
    participant R as Benchmark Runner
    participant J as JobManager
    participant C as Classifiers
    participant S as S3 Storage
    
    U->>R: Run benchmark
    R->>J: Initialize with arguments
    J->>J: Configure evaluation parameters
    J->>C: Train models on Fashion-MNIST
    C->>J: Return performance metrics
    J->>S: Store results
    S->>U: Display visualization
```

1. **Initialization**: The system loads the Fashion-MNIST dataset and prepares it for model evaluation.

2. **Model Selection**: The JobManager selects classifiers to evaluate based on the configuration.

3. **Training and Evaluation**: Each classifier is trained on the Fashion-MNIST training set and evaluated on the test set.

4. **Metrics Collection**: Performance metrics such as accuracy and training time are collected.

5. **Result Storage**: Results are stored and optionally uploaded to AWS S3 for public access.

6. **Visualization**: Results are presented in a web-based visualization for easy comparison.

Sources: [README.md:145-149](), [app.py:15-20]()

## Model Classification and Types

The benchmarking system evaluates a diverse range of machine learning models, organized into several categories:

| Category | Description | Examples |
|----------|-------------|----------|
| Convolutional Networks | CNN-based architectures | 2-3 layer CNNs, WideResNet, ResNet18 |
| MLP Networks | Multi-layer perceptrons | MLP 256-128-100 |
| GRU+SVM Models | Recurrent networks with SVM | GRU+SVM with/without dropout |
| Traditional ML | Classic machine learning methods | HOG+SVM, XGBoost |
| Advanced Architectures | Specialized network designs | MobileNet, DenseNet, Capsule Network |

The system maintains a table of submitted benchmarks with details on preprocessing methods, Fashion-MNIST accuracy, MNIST accuracy (when available), submitter information, and links to implementation code.

Sources: [README.md:156-194]()

## Performance Metrics

The benchmarking system tracks several key performance metrics:

1. **Accuracy**: The primary metric, measuring the percentage of correctly classified test images.

2. **Training Time**: Time required to train the model, which helps assess computational efficiency.

3. **Human Performance Baseline**: The system includes a human performance baseline (83.5% accuracy) established through crowd-sourced evaluation, providing context for model performance.

The metrics are presented in an interactive web visualization that enables users to compare different models and understand performance tradeoffs.

Sources: [README.md:145-147](), [README.md:188]()

## Extension and Contribution

The benchmarking system is designed to be extensible, allowing users to:

1. Run existing benchmarks using the provided Docker environment.
2. Add new classifiers to the benchmarking suite.
3. Submit their own benchmark results for inclusion in the public table.

Contributions follow a standard process:

```mermaid
graph TD
    A["Run benchmark/runner.py"] --> B["Generate Results"]
    B --> C["Verify Results"]
    C --> D["Submit Issue with Results"]
    D --> E["Results Added to Table"]
```

Users are encouraged to verify that their benchmark doesn't already appear in the existing results before submission.

Sources: [README.md:150-152]()

## Integration with Other Systems

The benchmarking system integrates with other components of the Fashion-MNIST project:

```mermaid
graph TD
    A["Fashion-MNIST Dataset"] --> B["Data Loading Modules"]
    A --> C["Benchmarking System"]
    A --> D["Visualization Methods"]
    
    B --> C
    C --> D
    
    C --> E["Results Storage<br>AWS S3"]
    E --> F["Web Visualization<br>Performance Comparison"]
```

The system serves a key role in establishing Fashion-MNIST as a more challenging alternative to the original MNIST dataset. By providing comprehensive benchmarks, it demonstrates the relative difficulty of Fashion-MNIST and its value for evaluating modern computer vision algorithms.

Sources: [README.md:40-42](), [README.md:145-152]()

## Conclusion

The Fashion-MNIST Benchmarking System provides a standardized framework for evaluating and comparing machine learning models. Through its automated testing, consistent metrics, and accessible visualization, it enables researchers and practitioners to assess the performance of different approaches and understand the characteristics of the Fashion-MNIST dataset relative to the original MNIST.

The system continues to expand with community contributions, building a comprehensive performance database that serves as a valuable resource for the machine learning community.

---

# Page: Benchmark Results and Performance Metrics

# Benchmark Results and Performance Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ja.md](README.ja.md)
- [README.md](README.md)

</details>



This page presents and analyzes the performance of various machine learning models on the Fashion-MNIST dataset. The benchmarking results provide a comprehensive comparison of different architectures, from traditional machine learning algorithms to advanced deep learning models. For information about running the benchmark system yourself, see [Running the Benchmark System](#4.2).

## Benchmarking System Overview

Fashion-MNIST includes an automatic benchmarking system built on scikit-learn that covers 129 classifiers with different parameters. This system does not include deep learning models in its automated evaluation, but community-submitted deep learning results are tracked and presented alongside other results.

```mermaid
flowchart TD
    A["Fashion-MNIST Dataset"] --> B["Training Set<br>60,000 examples"]
    A --> C["Test Set<br>10,000 examples"]
    
    B --> D["benchmark/runner.py"]
    C --> D
    
    D --> E["Automated<br>Benchmarking System"]
    E --> F["129+ Classifiers<br>with Different Parameters"]
    
    G["Community-Submitted<br>Deep Learning Models"] --> H["Manual<br>Benchmark Results"]
    
    F --> I["Performance<br>Metrics"]
    H --> I
    
    I --> J["Web Visualization"]
    I --> K["Benchmark<br>Results Table"]
    
    L["Human Performance<br>83.5% Accuracy"] --> I
```

Sources: [README.md:145-152]()

## Interactive Benchmark Visualization

The complete benchmark results for the 129 traditional machine learning classifiers are available through an interactive web visualization. This visualization allows for exploration of different algorithms and their performance characteristics.

![Benchmark Visualization](doc/img/benchmark.gif)

The interactive visualization can be accessed at http://fashion-mnist.s3-website.eu-central-1.amazonaws.com/

Sources: [README.md:146-149]()

## Performance Metrics Taxonomy

The following diagram categorizes the main model types that have been benchmarked on Fashion-MNIST and their general performance ranges:

```mermaid
graph TD
    A["Fashion-MNIST<br>Model Performance"] --> B["Traditional ML<br>Algorithms"]
    A --> C["Convolutional Neural<br>Networks (CNNs)"]
    A --> D["Specialized<br>Architectures"]
    A --> E["Human<br>Performance"]
    
    B --> B1["HOG+SVM<br>92.6%"]
    B --> B2["XGBoost<br>89.8%"]
    B --> B3["MLP<br>88.3%"]
    
    C --> C1["Simple CNNs<br>87.6-93.4%"]
    C --> C2["Medium CNNs<br>93.5-94.9%"]
    C --> C3["Complex CNNs<br>95.0-96.7%"]
    
    D --> D1["GRU+SVM<br>88.8-89.7%"]
    D --> D2["Capsule Network<br>93.6%"]
    D --> D3["WideResNet<br>95.9-96.7%"]
    D --> D4["DenseNet<br>95.4%"]
    
    E --> E1["Human Baseline<br>83.5%"]
    
    classDef node font-family:Arial;
```

Sources: [README.md:154-192]()

## Benchmark Results Table

The table below presents a comprehensive list of models that have been benchmarked on Fashion-MNIST, ordered approximately by performance. This includes both automatically benchmarked classifiers and community-submitted models.

| Classifier | Preprocessing | Fashion Test Accuracy | MNIST Test Accuracy | 
| --- | --- | --- | --- |
| WRN-28-10 + Random Erasing | Standard preprocessing + augmentation | 0.963 | - |
| WRN40-4 8.9M params | Standard preprocessing + augmentation | 0.967 | - |
| CNN with shortcuts, dense-like connectivity | Standardization + augmentation + random erasing | 0.947 | - |
| DenseNet-BC 768K params | Standard preprocessing + augmentation | 0.954 | - |
| WRN-28-10 | Standard preprocessing + augmentation | 0.959 | - |
| Dual path network with wide resnet 28-10 | Standard preprocessing + augmentation | 0.957 | - |
| MobileNet | Augmentation (horizontal flips) | 0.950 | - |
| ResNet18 | Normalization + random flips/translation/rotation | 0.949 | 0.979 |
| DENSER | - | 0.953 | 0.997 |
| Google AutoML | 24 compute hours (higher quality) | 0.939 | - |
| 2 Conv+2 FC | Random Horizontal Flips | 0.939 | - |
| Fastai (Resnet50+Fine-tuning) | Softmax on last layer's activations | 0.9312 | - |
| 2 Conv+3 FC ~500K parameters | Augmentation, batch normalization | 0.934 | 0.994 |
| 2 Conv+pooling+BN | None | 0.934 | - |
| 2 Conv+3 FC ~1.8M parameters | Normalization | 0.932 | 0.994 |
| 5 Conv+BN+pooling | None | 0.931 | - |
| GoogleNet with cross-entropy loss | None | 0.937 | - |
| VGG16 26M parameters | None | 0.935 | - |
| Capsule Network 8M parameters | Normalization and shift at most 2 pixel and horizontal flip | 0.936 | - |
| HOG+SVM | HOG | 0.926 | - |
| 3 Conv+pooling+2 FC+dropout | None | 0.926 | - |
| 2 Conv | Normalization + random flips/translation/rotation | 0.919 | 0.971 |
| 2 Conv+pooling | None | 0.916 | - |
| 2 Conv ~113K parameters | Normalization | 0.922 | 0.993 |
| 2 Conv <100K parameters | None | 0.925 | 0.992 |
| Dyra-Net | Rescale to unit interval | 0.906 | - |
| 3 Conv+pooling+BN | None | 0.903 | 0.994 |
| 2 Conv+pooling+ELU activation (PyTorch) | None | 0.903 | - |
| 3 Conv+2 FC | None | 0.907 | - |
| AlexNet with Triplet loss | None | 0.899 | - |
| XgBoost | Scaling to mean=0.0 and var=1.0 | 0.898 | 0.958 |
| GRU+SVM with dropout | None | 0.897 | 0.988 |
| SqueezeNet with cyclical learning rate | None | 0.900 | - |
| GRU+SVM | None | 0.888 | 0.965 |
| MLP 256-128-100 | None | 0.883 | - |
| 2 Conv+pooling | None | 0.876 | - |
| Human Performance | Crowd-sourced evaluation | 0.835 | - |

Sources: [README.md:154-192]()

## Performance Analysis by Model Architecture

The benchmark results reveal several key patterns in model performance on the Fashion-MNIST dataset:

```mermaid
graph LR
    A["Architecture<br>Complexity"] --> B["Model<br>Performance"]
    
    C["Data<br>Augmentation"] --> B
    
    D["Preprocessing<br>Techniques"] --> B
    
    E["Parameter<br>Count"] --> A
    
    F["Network<br>Depth"] --> A
    
    G["Specialized<br>Architectures"] --> B
    
    subgraph "Key Performance Factors"
        C
        D
        G
    end
    
    subgraph "Complexity Factors"
        E
        F
    end
```

Sources: [README.md:154-192]()

### CNN Models

Convolutional Neural Networks (CNNs) dominate the benchmark leaderboard, with the best-performing models utilizing deep architectures like Wide ResNet (WRN) and DenseNet. Key observations:

1. **Simple CNN architectures** (2-3 convolutional layers) achieve 87.6-93.4% accuracy
2. **Deeper architectures** with specialized structures (WRN, DenseNet) reach 95-96.7% accuracy
3. **Data augmentation** techniques (horizontal flips, random crops) consistently improve performance
4. **Normalization** (mean/std subtraction/division) is essential for optimal performance

### Traditional Machine Learning Models

Non-deep learning approaches show competitive performance:

1. **HOG+SVM** achieves 92.6% accuracy, competitive with simpler CNN architectures
2. **XGBoost** reaches 89.8% accuracy with proper feature scaling
3. **MLP** with simple architecture (256-128-100) achieves 88.3% accuracy

### Specialized Architectures

Several specialized approaches show promising results:

1. **GRU+SVM** combinations achieve 88.8-89.7% accuracy
2. **Capsule Networks** reach 93.6% accuracy, demonstrating their capability for image recognition tasks

### Human Performance Baseline

Human performance on Fashion-MNIST (83.5%) serves as an important baseline. This was measured through crowd-sourced evaluation with no fashion expertise, using 1,000 randomly sampled test images with three labels per image and majority labeling.

The fact that most machine learning models exceed human performance highlights the challenging nature of the task and the effectiveness of automated approaches for fashion item classification.

Sources: [README.md:188]()

## Fashion-MNIST vs. Original MNIST Performance

Many benchmarks include performance comparisons between Fashion-MNIST and the original MNIST dataset. The results consistently show:

1. Fashion-MNIST is more challenging, with lower accuracy across all model types
2. The performance gap ranges from 1-6 percentage points depending on the model
3. Models that perform extremely well on MNIST (99%+ accuracy) still struggle to exceed 97% on Fashion-MNIST

This confirms Fashion-MNIST's value as a more challenging benchmark dataset for evaluating machine learning algorithms.

Sources: [README.md:40](), [README.md:154-192]()

## Contributing New Benchmark Results

The Fashion-MNIST project welcomes new benchmark submissions from the community. To submit new results:

1. Create a new issue on the GitHub repository
2. Verify that your benchmark doesn't already appear in the existing results
3. Include model details, preprocessing steps, and test accuracy
4. Provide a link to code that reproduces your results

The maintainers recommend deploying the provided Dockerfile for consistent reproduction of benchmark results.

Sources: [README.md:150-152]()

## Limitations and Considerations

When interpreting benchmark results, consider the following:

1. **Test accuracy differences** may result from variations in training epochs, batch size, and hyperparameters
2. **Results have not been independently verified** by the project maintainers
3. **Preprocessing and augmentation** techniques significantly impact performance, making direct model comparisons challenging
4. **Model complexity/parameter count** should be considered alongside accuracy for practical applications

Sources: [README.md:154]()

---

# Page: Running the Benchmark System

# Running the Benchmark System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [app.py](app.py)
- [requirements.txt](requirements.txt)

</details>



This document provides instructions for running the Fashion-MNIST benchmark system, which allows you to evaluate machine learning models on the Fashion-MNIST dataset. It covers setup, execution, and extending the system with your own models.

For information about benchmark results and performance metrics from existing model evaluations, see [Benchmark Results and Performance Metrics](#4.1).

## Benchmark System Architecture

The benchmark system in Fashion-MNIST provides a standardized framework for evaluating various machine learning algorithms. The system is designed to ensure consistent and fair comparisons between different models.

**Benchmark System Components**
```mermaid
graph TD
    A["app.py<br>Main Entry Point"] --> B["benchmark/runner.py<br>JobManager"]
    A --> C["utils/argparser.py<br>get_args_cli()"]
    A --> D["utils/helper.py<br>UploadS3Thread"]
    
    B --> E["Model Training & Evaluation"]
    E --> G["CNN Models"]
    E --> H["MLP Models"]
    E --> I["Traditional ML Models"]
    
    B --> F["Results Processing"]
    F --> J["Local Storage"]
    F --> K["AWS S3 Storage"]
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
```

Sources: [app.py:1-21](), [Dockerfile:1-19]()

## Environment Setup

### Requirements

The benchmark system requires the following packages:

| Package | Minimum Version | Purpose |
|---------|----------------|---------|
| scikit-learn | 0.19.0 | Machine learning algorithms |
| psutil | 5.2.2 | System resource monitoring |
| TensorFlow | latest | Deep learning framework (for Docker) |

Sources: [requirements.txt:1-3]()

### Installation Options

#### Option 1: Local Installation

```
git clone https://github.com/zalandoresearch/fashion-mnist.git
cd fashion-mnist
pip install -r requirements.txt
```

#### Option 2: Docker Environment

The repository provides a Dockerfile that configures a complete environment with TensorFlow and GPU support:

**Docker Environment Setup**
```mermaid
graph TD
    A["Dockerfile"] --> B["tensorflow/tensorflow:latest-gpu-py3<br>Base Image"]
    B --> C["Install AWS CLI & jq"]
    C --> D["Install Python Requirements"]
    D --> E["Add Repository Files"]
    E --> F["Set Entry Point<br>app.py or benchmark/convnet.py"]
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
    style F fill:white
```

To use Docker:

```
# Build the Docker image
docker build -t fashion-mnist-benchmark .

# Run benchmarks with the Docker container
docker run --gpus all -e ARGUMENTS="your arguments" fashion-mnist-benchmark
```

Sources: [Dockerfile:1-19]()

## Running Benchmarks

### Execution Flow

The benchmark system's execution is managed through `app.py`, which orchestrates the entire process:

**Benchmark Execution Flow**
```mermaid
sequenceDiagram
    participant "User" as U
    participant "app.py" as A
    participant "utils/argparser.py" as AP
    participant "utils/helper.py" as H
    participant "benchmark/runner.py (JobManager)" as R
    participant "AWS S3" as S3
    
    U->>A: Run with arguments
    A->>AP: get_args_cli()
    AP->>A: Return argument dictionary
    A->>H: start_s3_sync()
    H-->>S3: Begin periodic uploads
    A->>R: Create JobManager with args
    A->>R: jm.start()
    R->>R: Train and evaluate model
    R->>S3: Upload results
    R-->>U: Display results
```

Sources: [app.py:15-20](), [app.py:9-12]()

### Command-Line Usage

To run the benchmark system:

```
python app.py [arguments]
```

The arguments are processed by the `get_args_cli()` function in `utils/argparser.py`. While the specific arguments aren't detailed in the provided files, typical benchmark parameters would include model type, training configuration, and output settings.

Sources: [app.py:15-17]()

## Benchmark Process

When you execute a benchmark job, the following process occurs:

1. Command-line arguments are parsed using `get_args_cli()` in `utils/argparser.py`
2. An S3 upload thread (`UploadS3Thread`) is started to synchronize results to AWS
3. A `JobManager` instance from `benchmark/runner.py` is initialized with the provided arguments
4. The `JobManager` starts the benchmark, training and evaluating the specified model
5. Results are stored locally and uploaded to AWS S3

The background `UploadS3Thread` ensures results are periodically synchronized to AWS S3 storage.

Sources: [app.py:9-20]()

## Docker-based Execution

The repository includes a Dockerfile that provides a consistent environment for benchmarking. The Docker container:

1. Uses TensorFlow with GPU support as the base image
2. Installs required packages from `requirements.txt`
3. Sets up AWS CLI for S3 integration
4. Provides an entrypoint to `app.py` for running benchmarks

When using Docker, arguments are passed through the `ARGUMENTS` environment variable, as shown in the entrypoint configuration:

```
ENTRYPOINT python ./app.py $ARGUMENTS
```

Sources: [Dockerfile:1-19]()

## Extending the Benchmark System

To add your own model to the benchmark system:

1. Create a new model implementation in the `benchmark` directory
2. Implement the necessary interface expected by the `JobManager` in `benchmark/runner.py`
3. Update any configuration as needed to make your model available to the benchmark system

The `JobManager` in `benchmark/runner.py` is responsible for:
- Loading the Fashion-MNIST dataset
- Initializing your model with the provided parameters
- Training and evaluating the model
- Computing and storing performance metrics

Sources: [app.py:18-20]()

## Results Storage and Analysis

Benchmark results include:
- Performance metrics (accuracy, precision, recall)
- Training time and resource usage (monitored via psutil)
- Model parameters and configuration

These results are stored locally and synchronized to AWS S3 for long-term storage and comparison via the `UploadS3Thread` in `utils/helper.py`.

Sources: [app.py:9-12]()

## Troubleshooting

Common issues and their solutions when running the benchmark system:

| Issue | Solution |
|-------|----------|
| S3 upload errors | Check AWS credentials and network connectivity |
| GPU not detected | Verify CUDA and TensorFlow GPU configuration |
| Memory errors | Reduce batch size or model complexity |
| Package conflicts | Ensure all dependencies match required versions in `requirements.txt` |

Sources: [requirements.txt:1-3](), [Dockerfile:1-14]()

---

# Page: Visualization Techniques

# Visualization Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/img/pymde_example_fashion_mnist.png](doc/img/pymde_example_fashion_mnist.png)
- [doc/img/pymde_example_mnist.png](doc/img/pymde_example_mnist.png)
- [doc/img/umap_example_fashion_mnist1.png](doc/img/umap_example_fashion_mnist1.png)
- [doc/img/umap_example_mnist1.png](doc/img/umap_example_mnist1.png)

</details>



This page provides an overview of the visualization techniques used in the Fashion-MNIST project to understand dataset structure and characteristics. The visualizations help illustrate the distribution and relationships between different classes in the dataset and enable comparisons with the original MNIST dataset. For detailed explanations of specific dimensionality reduction methods, see [Dimensionality Reduction Visualizations](#5.1), and for direct comparisons with MNIST, see [Comparison with MNIST Visualizations](#5.2).

## Purpose of Visualizations

The Fashion-MNIST visualizations serve several important purposes:

1. Demonstrating data complexity and class separability
2. Highlighting the dataset's structure compared to the original MNIST
3. Supporting the claim that Fashion-MNIST is more challenging than MNIST
4. Providing insights for machine learning researchers and practitioners

Sources: [README.md:233-246]()

## Visualization Techniques Overview

Fashion-MNIST employs four primary dimensionality reduction techniques to visualize the high-dimensional image data (28x28 pixels = 784 dimensions) in 2D space:

| Technique | Description | Characteristics |
|-----------|-------------|-----------------|
| t-SNE     | t-Distributed Stochastic Neighbor Embedding | Preserves local neighborhood structure, non-linear |
| PCA       | Principal Component Analysis | Preserves global variance, linear transformation |
| UMAP      | Uniform Manifold Approximation and Projection | Balance of local and global structure, faster than t-SNE |
| PyMDE     | Python Minimum Distortion Embedding | Flexible objective functions, balances local and global structure |

Each technique has different properties and reveals different aspects of the dataset structure.

Sources: [README.md:235-245]()

## Visualization Pipeline

The following diagram illustrates the process of creating visualizations from the Fashion-MNIST dataset:

**Fashion-MNIST Visualization Pipeline**

```mermaid
flowchart TD
    A["Raw Fashion-MNIST Data<br>(60,000 training + 10,000 test samples)"] --> B["Data Preprocessing"]
    B --> C["Dimensionality Reduction"]
    C --> D["Visualization Generation"]
    D --> E["Interpretation & Comparison"]
    
    subgraph "Preprocessing Steps"
        B1["Reshape Images<br>(28x28 → 784-dim vectors)"]
        B2["Normalize Pixel Values<br>(0-255 → 0-1)"]
        B --> B1 --> B2
    end
    
    subgraph "Dimensionality Reduction Methods"
        C1["t-SNE"]
        C2["PCA"]
        C3["UMAP"]
        C4["PyMDE"]
        C --> C1
        C --> C2
        C --> C3
        C --> C4
    end
    
    subgraph "Visualization Outputs"
        D1["2D Scatter Plots"]
        D2["Class-Colored Points"]
        D --> D1 --> D2
    end
    
    subgraph "Analysis"
        E1["Fashion-MNIST Structure"]
        E2["Comparison with MNIST"]
        E3["Class Separability Analysis"]
        E --> E1
        E --> E2
        E --> E3
    end
```

Sources: [README.md:233-246]()

## Visualization Relationship to Dataset Structure

This diagram shows how the visualization techniques relate to the inherent structure of the Fashion-MNIST dataset and what aspects they reveal:

**Relationship Between Dataset Features and Visualizations**

```mermaid
graph TD
    A["Fashion-MNIST Dataset<br>10 Classes of Fashion Items"] --> B["High-dimensional Feature Space<br>(784 dimensions)"]
    
    B --> C1["t-SNE Visualization"]
    B --> C2["PCA Visualization"]
    B --> C3["UMAP Visualization"]
    B --> C4["PyMDE Visualization"]
    
    C1 --> D1["Local Structure<br>Similar Items Cluster Together"]
    C2 --> D2["Global Variance<br>Principal Axes of Variation"]
    C3 --> D3["Multi-scale Structure<br>Balance of Local and Global"]
    C4 --> D4["Customizable Structure<br>Based on Distance Objectives"]
    
    D1 --> E["Dataset Complexity Analysis"]
    D2 --> E
    D3 --> E
    D4 --> E
    
    E --> F1["Class Separability"]
    E --> F2["Dataset Difficulty"]
    E --> F3["Comparison with MNIST"]
    
    subgraph "Class Information"
        G0["Label 0: T-shirt/top"]
        G1["Label 1: Trouser"]
        G2["Label 2: Pullover"]
        G3["Label 3: Dress"]
        G4["Label 4: Coat"]
        G5["Label 5: Sandal"]
        G6["Label 6: Shirt"]
        G7["Label 7: Sneaker"]
        G8["Label 8: Bag"]
        G9["Label 9: Ankle boot"]
    end
    
    A --- G0
    A --- G1
    A --- G2
    A --- G3
    A --- G4
    A --- G5
    A --- G6
    A --- G7
    A --- G8
    A --- G9
```

Sources: [README.md:64-77](), [README.md:233-246]()

## Key Visualizations

### t-SNE Visualizations

The t-SNE visualization technique is particularly effective at preserving local structure, making it useful for identifying clusters in the data. Fashion-MNIST's t-SNE plot shows more complex cluster structures than the original MNIST.

![t-SNE visualization of Fashion-MNIST (left) and original MNIST (right)](doc/img/34d72c08.png)

Sources: [README.md:235-236]()

### PCA Visualizations

PCA provides a linear projection that maximizes variance. The PCA visualization of Fashion-MNIST shows less distinct separation between classes compared to MNIST, indicating higher complexity.

![PCA visualization of Fashion-MNIST (left) and original MNIST (right)](doc/img/f04ba662.png)

Sources: [README.md:238-239]()

### UMAP Visualizations

UMAP offers a balance between preserving local and global structure. The UMAP visualization of Fashion-MNIST demonstrates the algorithm's ability to maintain both local relationships and global structure of the data.

![UMAP visualization of Fashion-MNIST (left) and original MNIST (right)](doc/img/umap_example_fashion_mnist1.png)

Sources: [README.md:241-242](), [doc/img/umap_example_fashion_mnist1.png]()

### PyMDE Visualizations

PyMDE (Python Minimum Distortion Embedding) provides flexible objective functions for dimensionality reduction. The PyMDE visualization shows another perspective on the dataset structure.

![PyMDE visualization of Fashion-MNIST (left) and original MNIST (right)](doc/img/pymde_example_fashion_mnist.png)

Sources: [README.md:244-245]()

## Interpretation of Visualizations

The various visualization techniques reveal important characteristics of Fashion-MNIST:

1. **More Complex Structure**: All visualizations show that Fashion-MNIST has more complex class relationships than MNIST.

2. **Overlapping Clusters**: Fashion items with similar visual features (like T-shirts, shirts, and pullovers) show more overlap, making classification more challenging.

3. **Varied Separation**: Some classes are well-separated (like trousers or ankle boots), while others have significant overlap (shirts and T-shirts), representing real-world classification challenges.

4. **Higher Difficulty**: The less distinct separation between clusters visually supports the claim that Fashion-MNIST is a more challenging dataset than MNIST.

These visualizations help explain why convolutional networks achieve lower accuracy on Fashion-MNIST (around 93-96%) compared to MNIST (99%+).

Sources: [README.md:34-42](), [README.md:233-246]()

## Visualization in the Broader Context

The visualization techniques are an integral part of the Fashion-MNIST project, connecting to other aspects of the repository:

**Visualization in Fashion-MNIST Ecosystem**

```mermaid
graph TB
    subgraph "Fashion-MNIST Dataset"
        A1["Training Data<br>60,000 Images"]
        A2["Test Data<br>10,000 Images"]
    end
    
    subgraph "Data Loading"
        B1["NumPy Loading"]
        B2["Framework Loaders<br>(TensorFlow, PyTorch, etc.)"]
    end
    
    subgraph "Visualization Techniques"
        C1["t-SNE"]
        C2["PCA"]
        C3["UMAP"]
        C4["PyMDE"]
    end
    
    subgraph "Benchmarking System"
        D1["Model Training"]
        D2["Performance Evaluation"]
        D3["Benchmark Results"]
    end
    
    subgraph "Research Applications"
        E1["Educational Use"]
        E2["Algorithm Development"]
        E3["Model Comparison"]
    end
    
    A1 --> B1
    A1 --> B2
    A2 --> B1
    A2 --> B2
    
    B1 --> C1
    B1 --> C2
    B1 --> C3
    B1 --> C4
    
    B1 --> D1
    B2 --> D1
    D1 --> D2 --> D3
    
    C1 --> E1
    C2 --> E1
    C3 --> E1
    C4 --> E1
    
    D3 --> E2
    D3 --> E3
    
    C1 --> E2
    C2 --> E2
    C3 --> E2
    C4 --> E2
```

Sources: [README.md:44-55](), [README.md:146-152](), [README.md:233-246]()

## Significance and Usage

The visualizations in Fashion-MNIST serve as powerful tools for:

1. **Model Development**: Understanding dataset structure helps in designing appropriate models.

2. **Educational Purposes**: Visualization provides intuitive understanding of dimensionality reduction techniques.

3. **Dataset Comparison**: Visual comparison between Fashion-MNIST and MNIST illustrates why Fashion-MNIST is a more challenging and realistic benchmark.

4. **Algorithm Evaluation**: Comparing how different dimensionality reduction techniques represent the same data provides insights into their strengths and weaknesses.

5. **Supporting Research Claims**: Visualizations provide empirical support for the claim that Fashion-MNIST is more challenging and better represents modern computer vision tasks than the original MNIST dataset.

Sources: [README.md:32-42](), [README.md:233-246]()

## Conclusion

The visualization techniques employed in Fashion-MNIST play a crucial role in demonstrating the dataset's complexity and advantages over the original MNIST. By providing multiple perspectives on the data structure through different dimensionality reduction methods, they help researchers and practitioners understand the dataset's characteristics and the challenges it presents for machine learning algorithms.

For more detailed explanations of specific dimensionality reduction techniques, refer to [Dimensionality Reduction Visualizations](#5.1), and for comprehensive comparisons with MNIST visualizations, see [Comparison with MNIST Visualizations](#5.2).

Sources: [README.md:32-42](), [README.md:233-246]()

---

# Page: Dimensionality Reduction Visualizations

# Dimensionality Reduction Visualizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/img/853c717e.png](doc/img/853c717e.png)
- [doc/img/ae143b2d.png](doc/img/ae143b2d.png)
- [doc/img/dd83f448.png](doc/img/dd83f448.png)
- [doc/img/e9514ab1.png](doc/img/e9514ab1.png)
- [doc/img/umap_example_fashion_mnist1.png](doc/img/umap_example_fashion_mnist1.png)
- [doc/img/umap_example_mnist1.png](doc/img/umap_example_mnist1.png)

</details>



This document explains the dimensionality reduction techniques used to visualize the Fashion-MNIST dataset and their comparison with the original MNIST dataset. These visualizations help demonstrate the structural differences between the two datasets and provide insights into the distribution of classes in the feature space.

For information about benchmarking Fashion-MNIST with different machine learning algorithms, see [Benchmark Results and Performance Metrics](#4.1).

## 1. Overview of Dimensionality Reduction Techniques

Fashion-MNIST consists of 28×28 grayscale images, which means each image is represented as a 784-dimensional vector. To visualize these high-dimensional data points in a comprehensible way, dimensionality reduction techniques are used to project the data into 2D space while preserving as much of the original structure as possible.

The following techniques are applied to both Fashion-MNIST and original MNIST datasets:

- t-SNE (t-Distributed Stochastic Neighbor Embedding)
- PCA (Principal Component Analysis)
- UMAP (Uniform Manifold Approximation and Projection)
- PyMDE (Python Minimum Distortion Embedding)

Each technique offers a different perspective on how the data is structured, with varying emphasis on local versus global relationships between data points.

```mermaid
flowchart LR
    A["784-dimensional\nImage Vectors"] --> B["Dimensionality\nReduction"]
    B --> C1["t-SNE"]
    B --> C2["PCA"]
    B --> C3["UMAP"]
    B --> C4["PyMDE"]
    C1 --> D["2D Visualization"]
    C2 --> D
    C3 --> D
    C4 --> D
```

Sources: [README.md:233-246]()(showing the visualization section)

## 2. Visualization Techniques Comparison

### 2.1 t-SNE Visualization

t-SNE is a nonlinear dimensionality reduction technique that is particularly good at preserving local relationships in data. It works by modeling the probability distribution of pairwise similarities in both high and low dimensions and minimizing the KL divergence between them.

The t-SNE visualizations of Fashion-MNIST show clearer cluster separation compared to the original MNIST, highlighting the differences in dataset complexity.

![t-SNE comparison between Fashion-MNIST and MNIST](doc/img/34d72c08.png) ![t-SNE comparison for original MNIST](doc/img/01e0c4be.png)

Sources: [README.md:235-236]()

### 2.2 PCA Visualization

PCA is a linear dimensionality reduction technique that works by identifying the principal components (directions of maximum variance) in the high-dimensional data. While simpler than t-SNE, it preserves global structure better.

The PCA visualizations reveal that Fashion-MNIST has more overlapping class distributions compared to the original MNIST, indicating increased difficulty for classification tasks.

![PCA comparison between Fashion-MNIST and MNIST](doc/img/f04ba662.png) ![PCA comparison for original MNIST](doc/img/4433f0e1.png)

Sources: [README.md:238-239]()

### 2.3 UMAP Visualization

UMAP is a more recent dimensionality reduction algorithm that aims to preserve both local and global structure. It's often faster than t-SNE and sometimes provides better visualizations.

The UMAP visualizations of Fashion-MNIST show more complex boundaries between clusters than the original MNIST, further demonstrating the greater complexity of the fashion dataset.

![UMAP comparison between Fashion-MNIST and MNIST](doc/img/umap_example_fashion_mnist1.png) ![UMAP comparison for original MNIST](doc/img/umap_example_mnist1.png)

Sources: [README.md:241-242](), [doc/img/umap_example_fashion_mnist1.png]()

### 2.4 PyMDE Visualization

PyMDE (Python Minimum Distortion Embedding) is a newer technique that allows more control over the properties of the embedding. It offers a flexible framework for dimensionality reduction with customizable distortion functions.

The PyMDE visualizations complement the other techniques, providing another perspective on the dataset structure and separation.

![PyMDE comparison between Fashion-MNIST and MNIST](doc/img/pymde_example_fashion_mnist.png) ![PyMDE comparison for original MNIST](doc/img/pymde_example_mnist.png)

Sources: [README.md:244-245]()

## 3. Technical Implementation Pipeline

The dimensionality reduction visualizations are generated through a pipeline that processes the raw image data into 2D coordinates. Below is a representation of this pipeline and the key components involved.

```mermaid
flowchart TD
    subgraph "Data Preprocessing"
        A["Raw Fashion-MNIST Data"] --> B["Image Flattening\n28×28 → 784 dimensions"]
        B --> C["Data Normalization"]
    end

    subgraph "Dimensionality Reduction"
        C --> D1["t-SNE Implementation"]
        C --> D2["PCA Implementation"]
        C --> D3["UMAP Implementation"]
        C --> D4["PyMDE Implementation"]
    end

    subgraph "Visualization"
        D1 --> E1["2D t-SNE Plot"]
        D2 --> E2["2D PCA Plot"]
        D3 --> E3["2D UMAP Plot"]
        D4 --> E4["2D PyMDE Plot"]
    end

    E1 --> F["Comparative Analysis"]
    E2 --> F
    E3 --> F
    E4 --> F
```

Sources: [README.md:233-246]()

## 4. Dataset Structure Visualization

These dimensionality reduction techniques provide valuable insights into the structure of Fashion-MNIST compared to the original MNIST dataset.

```mermaid
flowchart TD
    subgraph "Fashion-MNIST Structure"
        F1["Fashion-MNIST\n784-dimensional Space"] --> F2["Complex Class\nBoundaries"]
        F2 --> F3["More Overlap\nBetween Classes"]
        F3 --> F4["Higher Difficulty\nfor Classification"]
    end

    subgraph "Original MNIST Structure"
        M1["MNIST\n784-dimensional Space"] --> M2["Cleaner Class\nBoundaries"]
        M2 --> M3["Less Overlap\nBetween Classes"]
        M3 --> M4["Lower Difficulty\nfor Classification"]
    end

    F4 --> C["Comparative\nBenchmarking"]
    M4 --> C
```

Sources: [README.md:32-42](), [README.md:233-246]()

## 5. Class Distribution in Reduced Space

The visualizations reveal how the 10 fashion item classes in Fashion-MNIST are distributed in the reduced dimensionality space. Below is a representation of how classes are typically clustered according to their semantic relationships.

```mermaid
flowchart TD
    subgraph "Fashion-MNIST Class Clusters"
        A["Class 0: T-shirt/top"] --- B["Class 6: Shirt"]
        A --- C["Class 2: Pullover"]
        A --- D["Class 4: Coat"]
        A --- E["Class 3: Dress"]
        F["Class 1: Trouser"] --- G["Class 9: Ankle boot"]
        F --- H["Class 7: Sneaker"]
        F --- I["Class 5: Sandal"]
        J["Class 8: Bag"] --- D
    end
```

Sources: [README.md:63-77]() (class labels), [doc/img/umap_example_fashion_mnist1.png]()

## 6. Insights from Visualizations

The dimensionality reduction visualizations provide several key insights:

1. **Increased Complexity**: Fashion-MNIST presents more complex class boundaries than the original MNIST, making it a more challenging dataset for machine learning algorithms.

2. **Class Relationships**: The visualizations reveal semantic relationships between classes. For example, similar clothing items like T-shirts, shirts, and pullovers tend to cluster together.

3. **Justification for Fashion-MNIST**: The visualizations support the motivation for creating Fashion-MNIST as a more challenging alternative to MNIST, with properties that better represent modern computer vision tasks.

4. **Benchmark Context**: These visualizations provide context for understanding the benchmark results by illustrating the inherent difficulty of the classification task.

| Technique | Strengths | Visualization Highlights |
|-----------|-----------|--------------------------|
| t-SNE | Preserves local structure, good cluster separation | Shows clear distinction between most fashion item classes |
| PCA | Preserves global structure, computationally efficient | Reveals broader patterns but with more class overlap |
| UMAP | Balance of local and global structure | Provides clear visualization of class relationships |
| PyMDE | Flexible control over embedding properties | Offers alternative perspective on dataset structure |

Sources: [README.md:32-42](), [README.md:233-246]()

## 7. Applications of Visualizations

The dimensionality reduction visualizations of Fashion-MNIST serve multiple purposes in the machine learning community:

1. **Dataset Comparison**: They provide visual evidence of the increased complexity of Fashion-MNIST compared to MNIST.

2. **Algorithm Development**: Researchers can use these visualizations to understand the challenges of their classification algorithms.

3. **Educational Tool**: The visualizations serve as an educational resource for explaining dimensionality reduction techniques.

4. **Research Integration**: Many research papers on clustering, classification, and generative models reference these visualizations to explain their approaches.

These visualizations have contributed to the widespread adoption of Fashion-MNIST as a standard benchmark dataset for machine learning research and education.

Sources: [README.md:32-42](), [README.md:197-203]()

---

# Page: Comparison with MNIST Visualizations

# Comparison with MNIST Visualizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/img/pymde_example_mnist.png](doc/img/pymde_example_mnist.png)
- [doc/img/umap_example_fashion_mnist1.png](doc/img/umap_example_fashion_mnist1.png)
- [doc/img/umap_example_mnist1.png](doc/img/umap_example_mnist1.png)

</details>



This document presents a systematic comparison of visualizations between Fashion-MNIST and the original MNIST dataset. The purpose is to highlight structural differences between these datasets that explain why Fashion-MNIST presents a more challenging and realistic benchmark for machine learning algorithms. For detailed explanations of individual dimensionality reduction techniques applied to Fashion-MNIST, see [Dimensionality Reduction Visualizations](#5.1).

## Overview of Visualization Comparison

Fashion-MNIST was created as a drop-in replacement for the original MNIST dataset, maintaining the same image size (28x28), data format, and training/testing split while presenting a more challenging task. Visualizations provide insights into why Fashion-MNIST is more difficult and more representative of real-world computer vision problems.

```mermaid
flowchart TD
    A["Dataset Structure Comparison"]
    B["Fashion-MNIST (60K train, 10K test)"]
    C["Original MNIST (60K train, 10K test)"]
    D["Dimensionality Reduction Techniques"]
    E["t-SNE"]
    F["PCA"]
    G["UMAP"]
    H["PyMDE"]
    
    A --- B
    A --- C
    B --> D
    C --> D
    D --> E
    D --> F
    D --> G
    D --> H
    
    I["Visualization Insights"]
    E --> I
    F --> I
    G --> I
    H --> I
    
    I --> J["Class Separation Analysis"]
    I --> K["Cluster Structure Analysis"]
    I --> L["Feature Distribution Analysis"]
```

Sources: [README.md:232-245]()

## Comparison Using t-SNE

t-SNE (t-Distributed Stochastic Neighbor Embedding) visualizations reveal significant structural differences between Fashion-MNIST and MNIST. In the MNIST visualization, digit classes form more distinct and well-separated clusters, while Fashion-MNIST shows more complex class boundaries and overlapping regions.

Key differences:
- Fashion-MNIST exhibits more overlapping between certain clothing categories (particularly shirts, t-shirts, and pullovers)
- MNIST digits form more compact, separated clusters
- Fashion-MNIST has more complex intra-class variance

The t-SNE visualizations can be found in the repository at `doc/img/34d72c08.png` (Fashion-MNIST) and `doc/img/01e0c4be.png` (MNIST).

```mermaid
flowchart LR
    subgraph "Fashion-MNIST t-SNE"
        F1["T-shirt/Top"] --- F2["Shirt"]
        F2 --- F3["Pullover"]
        F4["Trousers"] --- F5["Dress"]
        F6["Coat"]
        F7["Sandal"] --- F8["Sneaker"]
        F8 --- F9["Ankle Boot"]
        F10["Bag"]
    end
    
    subgraph "MNIST t-SNE"
        M1["Digit 0"] --- M2["Digit 1"]
        M3["Digit 2"] --- M4["Digit 3"]
        M5["Digit 4"] --- M6["Digit 5"]
        M7["Digit 6"] --- M8["Digit 7"]
        M9["Digit 8"] --- M10["Digit 9"]
    end
    
    note["Note: Fashion-MNIST shows more overlap and less distinct cluster separation"]
```

Sources: [README.md:236-237]()

## Comparison Using PCA

Principal Component Analysis (PCA) visualizations further highlight structural differences between the datasets. PCA is a linear dimensionality reduction technique that preserves global structure, making it particularly useful for comparing the overall variance and distribution of the datasets.

Observations:
- Fashion-MNIST displays less discernible class separation in PCA space compared to MNIST
- MNIST's first two principal components capture more variance and provide better class discrimination
- Fashion-MNIST requires more principal components to achieve the same level of explained variance

The PCA visualizations are available at `doc/img/f04ba662.png` (Fashion-MNIST) and `doc/img/4433f0e1.png` (MNIST).

```mermaid
flowchart TB
    subgraph "PCA Visualization Process"
        A["Raw Images (28x28 pixels)"] --> B["Flatten to 784-dimensional vectors"]
        B --> C["Apply PCA"]
        C --> D["Project to 2D space"]
        D --> E["Visualize with class colors"]
    end
    
    subgraph "Comparison Results"
        F["Fashion-MNIST: More overlap, complex boundaries"]
        G["MNIST: Clearer separation, simpler boundaries"]
    end
    
    E --> F
    E --> G
```

Sources: [README.md:238-239]()

## Comparison Using UMAP

Uniform Manifold Approximation and Projection (UMAP) visualizations offer further insights into the topological differences between Fashion-MNIST and MNIST. UMAP is particularly effective at preserving both local and global structure.

Key observations:
- UMAP shows more distinct clusters for MNIST digits than for Fashion-MNIST items
- Fashion-MNIST displays more complex manifold structure
- Certain Fashion-MNIST categories (particularly tops, shirts, and pullovers) form a continuous region rather than distinct clusters

The UMAP visualizations can be found at `doc/img/umap_example_fashion_mnist1.png` (Fashion-MNIST) and `doc/img/umap_example_mnist1.png` (MNIST).

```mermaid
graph TD
    subgraph "Dataset Complexity Analysis"
        A["UMAP Visualization Comparison"]
        A --> B["Cluster Separation Metric"]
        A --> C["Boundary Complexity Analysis"]
        
        B --> D["Fashion-MNIST: Lower cluster separation"]
        B --> E["MNIST: Higher cluster separation"]
        
        C --> F["Fashion-MNIST: More complex, fuzzy boundaries"]
        C --> G["MNIST: Simpler, clearer boundaries"]
    end
```

Sources: [README.md:241-242](), [doc/img/umap_example_fashion_mnist1.png]()

## Comparison Using PyMDE

PyMDE (Python Minimum-Distortion Embedding) visualizations provide an additional perspective on the structural differences. PyMDE optimizes for preserving specific aspects of the data structure, such as distances or neighborhoods.

Notable differences:
- PyMDE shows more overlapping regions in Fashion-MNIST than in MNIST
- MNIST categories form more discrete islands in the embedding space
- Fashion-MNIST exhibits more complex interconnections between categories

The PyMDE visualizations are available at `doc/img/pymde_example_fashion_mnist.png` (Fashion-MNIST) and `doc/img/pymde_example_mnist.png` (MNIST).

```mermaid
flowchart LR
    subgraph "Complexity Metrics"
        A["Silhouette Score"]
        B["Inter-class Distance"]
        C["Intra-class Distance"]
        D["Decision Boundary Complexity"]
    end
    
    A --> E["Fashion-MNIST: Lower"]
    A --> F["MNIST: Higher"]
    
    B --> G["Fashion-MNIST: Smaller"]
    B --> H["MNIST: Larger"]
    
    C --> I["Fashion-MNIST: Higher"]
    C --> J["MNIST: Lower"]
    
    D --> K["Fashion-MNIST: Higher"]
    D --> L["MNIST: Lower"]
```

Sources: [README.md:244-245]()

## Implications for Machine Learning Models

The visualization comparisons provide concrete evidence for why Fashion-MNIST presents a more challenging benchmark than the original MNIST dataset:

| Aspect | Fashion-MNIST | MNIST | Implication for ML Models |
|--------|---------------|-------|---------------------------|
| Class separation | Less distinct | More distinct | Higher risk of misclassification |
| Cluster structure | Complex, overlapping | Simple, discrete | Requires more complex decision boundaries |
| Feature distribution | Higher intra-class variance | Lower intra-class variance | Needs better feature extraction capabilities |
| Linear separability | Lower | Higher | Simple models less effective |
| Required model complexity | Higher | Lower | More sophisticated architectures needed |

These visualizations support the claim that "MNIST is too easy" as stated in the Fashion-MNIST introduction. As shown in the benchmark results, convolutional neural networks can achieve up to 99.7% accuracy on MNIST, while Fashion-MNIST presents a more realistic challenge with human performance at approximately 83.5%.

Sources: [README.md:32-42](), [README.md:188]()

## Summary of Key Differences

Across all dimensionality reduction techniques (t-SNE, PCA, UMAP, and PyMDE), consistent patterns emerge in the comparison:

1. **Cluster Separation**: Fashion-MNIST consistently shows less separated clusters than MNIST, indicating a more challenging classification task.

2. **Boundary Complexity**: Fashion-MNIST exhibits more complex and fuzzy boundaries between classes, requiring more sophisticated decision boundaries from models.

3. **Intra-class Variance**: Fashion items within the same category show higher variance than digits of the same class in MNIST.

4. **Inter-class Similarity**: Some Fashion-MNIST categories (like shirts, t-shirts, and pullovers) have inherent visual similarities that make them difficult to distinguish.

```mermaid
graph TB
    subgraph "Classification Difficulty Factors"
        A["Dataset Structure Comparison"]
        A --> B["Cluster Separation"]
        A --> C["Boundary Complexity"]
        A --> D["Intra-class Variance"]
        A --> E["Inter-class Similarity"]
        
        B --- B1["MNIST: High separation"]
        B --- B2["Fashion-MNIST: Lower separation"]
        
        C --- C1["MNIST: Simpler boundaries"]
        C --- C2["Fashion-MNIST: Complex boundaries"]
        
        D --- D1["MNIST: Lower variance within classes"]
        D --- D2["Fashion-MNIST: Higher variance within classes"]
        
        E --- E1["MNIST: Low similarity between digits"]
        E --- E2["Fashion-MNIST: High similarity between some categories"]
    end
```

These differences explain why Fashion-MNIST serves as a more representative benchmark for modern computer vision tasks, requiring models to deal with the kinds of challenges encountered in real-world applications.

Sources: [README.md:32-42](), [README.md:236-245]()

---

# Page: Research and Applications

# Research and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ja.md](README.ja.md)
- [README.md](README.md)

</details>



This page documents the various ways the Fashion-MNIST dataset is used in machine learning research and practical applications. Since its introduction in 2017, Fashion-MNIST has emerged as a popular alternative to the original MNIST dataset, offering increased complexity while maintaining the same format and ease of use.

For information about the dataset structure and characteristics, see [Dataset Structure](#2). For loading and integration details, see [Loading and Using the Dataset](#3).

## Research Applications Overview

Fashion-MNIST has been widely adopted in the machine learning research community, serving as a standard benchmark dataset and as input for various machine learning techniques.

```mermaid
graph TD
    FashionMNIST["Fashion-MNIST Dataset"] --> Benchmark["Benchmarking Research"]
    FashionMNIST --> Generative["Generative Models Research"]
    FashionMNIST --> Clustering["Clustering Research"]
    FashionMNIST --> Visualization["Visualization Research"]
    
    Benchmark --> BenchSystem["benchmark/runner.py System"]
    Benchmark --> ModelComparison["129+ ML Algorithms"]
    Benchmark --> HumanPerf["Human Performance (83.5%)"]
    
    Generative --> GAN["Generative Adversarial Networks"]
    Generative --> VAE["Variational Autoencoders"]
    
    GAN --> DCGAN["Deep Convolutional GAN"]
    GAN --> CGAN["Conditional GAN"]
    GAN --> GANCollection["TensorFlow GAN Collections"]
    
    Clustering --> DEC["Deep Embedding Clustering"]
    Clustering --> UMAP["UMAP Clustering"]
    
    Visualization --> TSNE["t-SNE"]
    Visualization --> PCA["Principal Component Analysis"]
    Visualization --> UMAPVis["UMAP Visualization"]
    Visualization --> PyMDE["PyMDE Visualization"]
```

Sources: [README.md:145-153](), [README.md:203-212](), [README.md:235-244]()

## Benchmarking Machine Learning Algorithms

One of the primary research applications of Fashion-MNIST is as a benchmark for evaluating and comparing machine learning algorithms. The repository includes an automated benchmarking system that covers 129 classifier algorithms with different parameters.

```mermaid
flowchart TD
    FashionMNIST["Fashion-MNIST Dataset"] --> BenchmarkSystem["benchmark/runner.py"]
    BenchmarkSystem --> ModelTypes["Model Types"]
    BenchmarkSystem --> Metrics["Performance Metrics"]
    
    ModelTypes --> CNN["Convolutional Networks"]
    ModelTypes --> MLP["Multi-Layer Perceptrons"]
    ModelTypes --> GRUSVM["GRU+SVM Models"]
    ModelTypes --> WRN["Wide ResNet Models"]
    ModelTypes --> DenseNet["DenseNet Models"]
    ModelTypes --> Traditional["Traditional ML Models"]
    
    Metrics --> Accuracy["Accuracy"]
    Metrics --> ComparisonMNIST["MNIST Comparison"]
    
    ComparisonMNIST --> InsightDifficulty["Fashion-MNIST is more difficult"]
    
    FashionMNIST --> HumanBenchmark["Human Performance"]
    HumanBenchmark --> HumanAccuracy["83.5% Accuracy"]
```

Sources: [README.md:145-153](), [README.md:154-193]()

The benchmark results are publicly available and demonstrate that:

- Fashion-MNIST presents a greater challenge than the original MNIST, with top models achieving ~96% accuracy compared to ~99% on MNIST
- Human performance benchmark shows 83.5% accuracy, demonstrating the dataset's inherent complexity
- A wide variety of architectures have been evaluated, from simple convolutional networks to complex models like WideResNet

| Model Architecture | Preprocessing | Fashion-MNIST Accuracy | Notes |
|-------------------|---------------|------------------------|-------|
| WRN-28-10 + Random Erasing | Standard + Augmentation | 0.963 | Best reported accuracy |
| DenseNet-BC | Standard + Augmentation | 0.954 | 768K parameters |
| CNN with Shortcuts | Standardization + Augmentation | 0.947 | Dense-like connectivity |
| Human Performance | None | 0.835 | Crowd-sourced evaluation |

Sources: [README.md:154-193]()

## Generative Models and GANs

Fashion-MNIST has proven particularly valuable for research into generative models, especially Generative Adversarial Networks (GANs) and Variational Autoencoders (VAEs).

```mermaid
graph TD
    FashionMNIST["Fashion-MNIST Dataset"] --> GANResearch["GAN Research Applications"]
    
    GANResearch --> TFGenerative["tensorflow-generative-model-collections"]
    GANResearch --> GhostWardrobe["Ghost Wardrobe DCGAN"]
    GANResearch --> ChineseGAN["fashion-mnist的gan玩具"]
    GANResearch --> CGAN["Conditional GAN Implementation"]
    GANResearch --> GANPlayground["GAN Playground Browser Tool"]
    
    TFGenerative --> ModelComparison["Various GAN Architecture Comparison"]
    ModelComparison --> VisualDifference["Visual Differences between\nFashion-MNIST and MNIST"]
    
    GhostWardrobe --> FashionGeneration["Generated Fashion Items"]
    CGAN --> ConditionalGeneration["Class-Controlled Generation"]
    
    GANPlayground --> InteractiveExploration["Interactive Exploration of GANs"]
```

Sources: [README.md:203-208]()

Notable GAN and generative model research using Fashion-MNIST includes:

- Comparative studies showing how different GAN architectures produce varying results on Fashion-MNIST versus the original MNIST, highlighting visual differences that aren't apparent with simpler digit images
- "Ghost wardrobe" generation using Deep Convolutional GANs (DCGANs)
- Conditional GAN implementations that generate specific fashion items based on class constraints
- Interactive exploration tools like GAN Playground that let researchers experiment with GANs in the browser
- TensorFlow.js implementations of VAEs that work with Fashion-MNIST

The visual complexity of fashion items compared to digits provides more interesting generation challenges and results, making Fashion-MNIST particularly suitable for generative model research.

## Clustering Research

Fashion-MNIST has been used extensively in clustering algorithm research, particularly for unsupervised learning approaches.

Notable clustering research applications include:

- Xifeng Guo's implementation of Unsupervised Deep Embedding for Clustering Analysis (DEC) using Keras
- Leland McInnes's Uniform Manifold Approximation and Projection (UMAP) research

These implementations demonstrate how Fashion-MNIST's more complex structure makes it suitable for evaluating clustering algorithms that need to handle real-world data complexity.

Sources: [README.md:210-212]()

## Educational Applications

Fashion-MNIST has become a staple in educational contexts, serving as an introduction to machine learning concepts for students and practitioners.

```mermaid
graph TD
    FashionMNIST["Fashion-MNIST Dataset"] --> Education["Educational Applications"]
    
    Education --> Tutorials["Official Framework Tutorials"]
    Education --> VideoContent["Video Tutorials"]
    Education --> FirstProject["Entry-Level ML Projects"]
    
    Tutorials --> TFTutorial["TensorFlow Classification Tutorial"]
    Tutorials --> KaggleKernels["Kaggle Kernels"]
    
    VideoContent --> GoogleCloudVideo["Google Cloud: ML Meets Fashion"]
    VideoContent --> KaggleVideo["Introduction to Kaggle Kernels"]
    VideoContent --> MXNetChinese["MXNet Chinese Channel"]
    VideoContent --> MXNetKorean["MXNet Korean Deep Learning"]
    
    FirstProject --> IntroduceML["Introduction to ML Concepts"]
    FirstProject --> AlgorithmComparison["Algorithm Comparison Exercises"]
```

Sources: [README.md:214-227]()

Fashion-MNIST serves educational purposes through:

- Official tutorials by major ML frameworks including TensorFlow, PyTorch, and Keras
- Video content from platforms like Google Cloud and Kaggle
- As a first dataset for new ML practitioners, replacing MNIST while providing more challenging and relevant computer vision tasks
- Academic courses that use Fashion-MNIST as a teaching tool

The dataset's simplicity in format combined with its greater complexity in content makes it ideal for educational settings where students need to move beyond the overly simple MNIST dataset.

## Visualization Research

Fashion-MNIST has contributed significantly to visualization research, particularly in dimensionality reduction techniques.

```mermaid
graph TD
    FashionMNIST["Fashion-MNIST Dataset"] --> VisualizationTechniques["Visualization Techniques"]
    
    VisualizationTechniques --> TSNE["t-SNE Visualization"]
    VisualizationTechniques --> PCA["PCA Visualization"]
    VisualizationTechniques --> UMAP["UMAP Visualization"]
    VisualizationTechniques --> PyMDE["PyMDE Visualization"]
    
    TSNE & PCA & UMAP & PyMDE --> Comparison["Comparison with Original MNIST"]
    Comparison --> StructuralInsights["Dataset Structural Differences"]
    StructuralInsights --> ComplexBoundaries["More Complex Class Boundaries"]
    StructuralInsights --> ClassOverlap["Greater Class Overlap"]
```

Sources: [README.md:235-244]()

Key visualization research insights:

- Side-by-side visualizations using t-SNE, PCA, UMAP, and PyMDE demonstrate the structural differences between Fashion-MNIST and the original MNIST
- Fashion-MNIST shows more complex class boundaries and greater overlap between classes
- These visualizations help explain why Fashion-MNIST presents a more challenging task for machine learning algorithms

## Research Impact and Citations

Fashion-MNIST has made a significant impact on the machine learning research community since its introduction.

The original paper introducing Fashion-MNIST has been widely cited:

**Fashion-MNIST: a Novel Image Dataset for Benchmarking Machine Learning Algorithms**  
*Han Xiao, Kashif Rasul, Roland Vollgraf*  
arXiv:1708.07747

A comprehensive [Year in Review](https://hanxiao.github.io/2018/09/28/Fashion-MNIST-Year-In-Review/) analysis documents the dataset's adoption and influence within its first year of release.

The dataset is frequently referenced in research papers indexed on [Google Scholar](https://scholar.google.com/scholar?hl=en&as_sdt=0%2C5&q=fashion-mnist&btnG=&oq=fas), demonstrating its widespread use in the academic community.

Sources: [README.md:199-201](), [README.md:255-271]()

## Integration with Machine Learning Frameworks

Fashion-MNIST's adoption has been accelerated by its integration into major machine learning frameworks, making it accessible for both research and applications.

```mermaid
graph LR
    FashionMNIST["Fashion-MNIST Dataset"] --> Frameworks["ML Framework Integration"]
    
    Frameworks --> TF["TensorFlow"]
    Frameworks --> PyTorch["PyTorch"]
    Frameworks --> Keras["Keras"]
    Frameworks --> MXNet["MXNet Gluon"]
    Frameworks --> TFjs["TensorFlow.js"]
    Frameworks --> HF["HuggingFace Datasets"]
    
    TF --> TFImpl["tf.keras.datasets.fashion_mnist"]
    PyTorch --> PyTorchImpl["torchvision.datasets.FashionMNIST"]
    Keras --> KerasImpl["keras.datasets.fashion_mnist"]
    MXNet --> MXNetImpl["mxnet.gluon.data.vision.datasets.FashionMNIST"]
    TFjs --> TFjsImpl["tfjs-examples/fashion-mnist-vae/data.js"]
    HF --> HFImpl["datasets/fashion_mnist"]
```

Sources: [README.md:107-122]()

This integration across multiple frameworks has facilitated research by lowering the barrier to entry and enabling easy comparison of results across different implementations.

## Conclusion

Fashion-MNIST has established itself as a valuable resource for machine learning research and applications. Its greater complexity compared to the original MNIST dataset, combined with its familiar format and wide integration, has made it a standard benchmark for evaluating algorithms, exploring generative models, and teaching machine learning concepts.

The dataset continues to be widely used in academic research, educational contexts, and as a testing ground for new machine learning techniques, demonstrating its enduring value to the machine learning community.

---

# Page: Generative Models and GANs

# Generative Models and GANs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a technical overview of how generative models, particularly Generative Adversarial Networks (GANs), are used with the Fashion-MNIST dataset. We examine common architectures, notable implementations, and the unique characteristics of generative models when applied to fashion item generation. For information on data visualization techniques, see [Visualization Techniques](#5), and for clustering approaches, see [Dimensionality Reduction Visualizations](#5.1).

## Generative Modeling with Fashion-MNIST

Fashion-MNIST's 28×28 grayscale images serve as an ideal testbed for generative models due to their simplicity yet greater complexity compared to digit recognition. Generative models learn to create new fashion item images that resemble the training data, effectively capturing the underlying distribution of the dataset.

```mermaid
flowchart TD
    subgraph "Fashion-MNIST Data Flow for Generative Models"
        A["mnist_reader.load_mnist()"] --> B["X_train (60,000 images)"]
        B --> C["Preprocessing\nNormalization (-1 to 1)\nReshaping for Model Input"]
        C --> D["Generative Model Training"]
        D --> E["Generated Fashion Images"]
    end
    
    subgraph "Common Generation Approaches"
        F["GANs\n(Adversarial Training)"] --> D
        G["VAEs\n(Variational Encoding)"] --> D
    end
```

Sources: [README.md:84-88](), [README.md:203-209]()

## GAN Architecture for Fashion-MNIST

Generative Adversarial Networks consist of two competing neural networks: a generator that creates fashion images and a discriminator that attempts to distinguish between real and generated images. This adversarial setup drives both networks to improve.

```mermaid
graph TB
    subgraph "Fashion-MNIST GAN Architecture"
        Z["Random Noise Vector (z)"] --> G["Generator Network"]
        G --> FI["Generated Fashion Image\n(28×28 grayscale)"]
        FI --> D["Discriminator Network"]
        R["Real Fashion Image\nFrom X_train"] --> D
        D --> P["Probability\n(Real vs Fake)"]
    end
    
    subgraph "Data Loading"
        ML["mnist_reader.load_mnist()\nFrom utils/mnist_reader.py"] --> R
    end
    
    subgraph "Loss Computation"
        P --> L["Adversarial Loss Functions"]
        L --> GU["Generator Update"]
        L --> DU["Discriminator Update"]
    end
```

Sources: [README.md:203-209](), [utils/mnist_reader.py]()

## Notable GAN Implementations

The Fashion-MNIST repository highlights several successful GAN implementations specifically tested on the dataset. These implementations demonstrate how Fashion-MNIST serves as a more challenging and visually interesting alternative to the original MNIST for generative modeling.

### 1. TensorFlow Generative Model Collections

A comprehensive collection of various GAN architectures implemented in TensorFlow, demonstrating how different generative approaches produce varying results on Fashion-MNIST:

| Architecture | Characteristics with Fashion-MNIST |
|--------------|------------------------------------|
| DCGAN | Uses convolutional layers, produces clearer structure in fashion items |
| WGAN | Improves training stability, better at capturing trouser and shoe shapes |
| InfoGAN | Learns disentangled feature representation of fashion attributes |
| BEGAN | Balance discriminator/generator learning, smoother image generation |

### 2. DCGAN "Ghost Wardrobe"

The "ghost wardrobe" implementation applies Deep Convolutional GAN architecture to generate fashion items that don't exist in the original dataset. This approach effectively demonstrates how GANs can extend beyond the training data to create novel fashion concepts.

### 3. Conditional GAN (CGAN)

This implementation adds class conditioning to control which type of fashion item is generated. After 5000 training steps, the model can generate specific items (e.g., shirts, shoes, or bags) based on conditional inputs.

### 4. Interactive GAN Playground

A browser-based tool that allows exploration of GAN architecture parameters when generating Fashion-MNIST items, providing intuitive visualization of how parameter tuning affects generation quality.

Sources: [README.md:203-209]()

## Data Preparation for Generative Models

When preparing Fashion-MNIST data for generative models, several preprocessing steps are typically required:

```mermaid
flowchart LR
    subgraph "Data Preparation Pipeline for GANs"
        A["load_mnist() Function"] --> B["Raw Images\n(0-255 pixel values)"]
        B --> C["Normalization\n(-1 to 1 or 0 to 1)"]
        C --> D["Reshaping\n(Batch, 28, 28, 1)"]
        D --> E["Data Augmentation\n(Optional)"]
        E --> F["Batching for Training"]
    end
```

The typical loading pattern for Fashion-MNIST when used with generative models:

1. Load the data using `mnist_reader.load_mnist()` from `utils/mnist_reader.py`
2. Normalize pixel values (typically to [-1, 1] range for GANs)
3. Reshape images to include channel dimension
4. Create batching mechanism for training

Sources: [utils/mnist_reader.py](), [README.md:84-88]()

## Comparative Analysis: Fashion-MNIST vs Original MNIST for GANs

Fashion-MNIST offers several advantages over the original MNIST dataset when working with generative models:

| Aspect | Fashion-MNIST | Original MNIST |
|--------|---------------|----------------|
| Visual Diversity | Higher intra-class variation | More uniform digit structure |
| Generation Challenge | More complex shapes and textures | Simpler stroke patterns |
| Failure Modes | More readily apparent in clothing details | Less obvious in digit structure |
| Evaluation | Easier to visually assess quality | Harder to distinguish good/bad generations |

As noted in the repository documentation, different GAN architectures produce noticeably different results on Fashion-MNIST, an effect that is not as easily observed with the original MNIST dataset.

Sources: [README.md:203-205]()

## Implementation Considerations

When implementing generative models for Fashion-MNIST, consider the following technical aspects:

1. **Input normalization**: Fashion-MNIST images should be normalized to the range expected by your GAN implementation (typically [-1, 1])

2. **Architecture design**: For 28×28 images, a generator with 2-3 upsampling layers and a discriminator with 2-3 downsampling layers is usually sufficient

3. **Batch size**: Starting with 64-128 samples per batch typically works well for Fashion-MNIST GANs

4. **Mode collapse**: Fashion-MNIST's greater complexity can help reveal mode collapse (generating limited variety) more clearly than MNIST

5. **Evaluation metrics**: Consider using Inception Score, FID, or simple visual inspection to evaluate generation quality

Sources: [README.md:203-209]()

## Application Areas

Generative models using Fashion-MNIST have been applied in several research and practical areas:

1. **Educational tool**: The dataset serves as an ideal introduction to generative modeling due to its simplicity yet greater complexity than MNIST

2. **Benchmarking**: Comparing different GAN architectures on Fashion-MNIST provides insights into their strengths and weaknesses

3. **Data augmentation**: Generated samples can supplement the training data for classifier improvement

4. **Style transfer**: Learning to transfer characteristics between fashion categories (e.g., applying shoe patterns to shirts)

Sources: [README.md:203-209]()

## Conclusion

Fashion-MNIST provides an excellent dataset for experimenting with generative models, particularly GANs. Its structured nature, combined with greater visual complexity than the original MNIST, makes it ideal for demonstrating the capabilities and limitations of various generative approaches. The notable implementations highlighted in the repository documentation showcase how Fashion-MNIST can reveal subtle differences between generative architectures that might not be apparent with simpler datasets.

Sources: [README.md:203-209]()

---

# Page: Educational Applications

# Educational Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ja.md](README.ja.md)
- [README.md](README.md)

</details>



This document describes how the Fashion-MNIST dataset is used for teaching and learning machine learning concepts. For information about generative models using Fashion-MNIST, see [Generative Models and GANs](#6.1).

## Overview

Fashion-MNIST has become a valuable educational resource in machine learning education due to its balance of simplicity and challenge. While maintaining the same format as the original MNIST dataset, it provides more realistic and challenging patterns that better represent modern computer vision problems.

```mermaid
graph TD
    A["Fashion-MNIST Educational Applications"] --> B["Teaching Uses"]
    A --> C["Learning Resources"]
    A --> D["Technical Progression"]
    
    B --> B1["Introductory ML Courses"]
    B --> B2["Computer Vision Classes"]
    B --> B3["Algorithm Comparison"]
    B --> B4["Model Evaluation"]
    
    C --> C1["Official Tutorials"]
    C --> C2["Video Content"]
    C --> C3["Benchmark System"]
    C --> C4["Visualization Examples"]
    
    D --> D1["Basic ML Models"]
    D --> D2["CNN Architectures"]
    D --> D3["Advanced Techniques"]
    D --> D4["Research Implementations"]
```

Sources: [README.md:32-42]()

## Educational Value Compared to Original MNIST

Fashion-MNIST addresses several educational limitations of the original MNIST dataset:

| Aspect | MNIST | Fashion-MNIST | Educational Benefit |
|--------|-------|---------------|---------------------|
| Difficulty | Too easy (99.7% CNN accuracy) | More challenging | Students learn more robust models |
| Relevance | Handwritten digits | Fashion items | Better represents modern CV tasks |
| Discrimination | Can be distinguished by single pixels | Requires feature learning | Teaches feature extraction |
| Human Baseline | Not well-established | 83.5% accuracy | Provides context for model performance |

This difficulty balance makes Fashion-MNIST particularly useful for teaching scenarios where MNIST would be too simple but more complex datasets would be overwhelming.

Sources: [README.md:40-42](), [README.md:188]()

## Framework Integration for Education

One of the primary educational benefits of Fashion-MNIST is its integration with major machine learning libraries, allowing students to focus on learning concepts rather than data preparation:

```mermaid
graph TD
    A["utils/mnist_reader.py"] --> B["Data Loading Methods"]
    
    B --> C["Python/NumPy Loading"]
    B --> D["Framework-Specific Loading"]
    
    C --> C1["mnist_reader.load_mnist()"]
    
    D --> D1["TensorFlow/Keras API"]
    D --> D2["PyTorch DataLoader"]
    D --> D3["MXNet Gluon"]
    D --> D4["Hugging Face Datasets"]
    
    D1 --> E1["tensorflow.examples.tutorials.mnist.input_data"]
    D1 --> E2["tf.keras.datasets.fashion_mnist"]
    D2 --> F1["torchvision.datasets.FashionMNIST"]
    D3 --> G1["mxnet.gluon.data.vision.datasets.FashionMNIST"]
    D4 --> H1["datasets.load_dataset('fashion_mnist')"]
```

Sources: [README.md:83-87](), [README.md:90-102](), [README.md:107-122]()

## Learning Progression Through Model Complexity

Fashion-MNIST enables a structured learning path from basic to advanced machine learning concepts. The repository demonstrates this progression through benchmark results:

| Learning Stage | Model Type | Typical Accuracy | Key Educational Concepts |
|----------------|------------|------------------|--------------------------|
| Beginner | MLP (256-128-100) | 0.883 | Basic neural networks, backpropagation |
| Elementary | 2-Conv layers | 0.91-0.92 | Convolution operations, feature maps |
| Intermediate | CNN with BN, pooling | 0.92-0.94 | Regularization, optimization techniques |
| Advanced | ResNet, MobileNet | 0.94-0.95 | Modern architectures, skip connections |
| Expert | WRN, DenseNet with augmentation | 0.95-0.96 | State-of-the-art approaches, ensembles |

This progression allows instructors to introduce concepts gradually and students to benchmark their understanding against established performance metrics.

Sources: [README.md:154-193]()

## Educational Tutorials and Resources

Fashion-MNIST is supported by multiple dedicated educational resources:

```mermaid
graph LR
    A["Educational Resources"] --> B["Official Tutorials"]
    A --> C["Video Content"]
    A --> D["Benchmark System"]
    
    B --> B1["TensorFlow Tutorial"]
    B1 --> B1a["tf.keras Classification Tutorial"]
    
    C --> C1["Machine Learning Meets Fashion<br>by Yufeng G @ Google Cloud"]
    C --> C2["Introduction to Kaggle Kernels<br>by Yufeng G @ Google Cloud"]
    C --> C3["动手学深度学习<br>by Mu Li @ Amazon AI"]
    C --> C4["Apache MXNet으로 배워보는 딥러닝<br>by 김무현 @ AWS"]
    
    D --> D1["benchmark/runner.py"]
    D1 --> D1a["129+ Models Comparison"]
    D1 --> D1b["Performance Metrics"]
```

Sources: [README.md:105](), [README.md:146-152](), [README.md:214-227]()

## Visualization for Educational Understanding

Visualization techniques applied to Fashion-MNIST serve as powerful educational tools for understanding data structure and model behavior:

| Visualization | Educational Purpose | Fashion-MNIST vs. MNIST |
|---------------|---------------------|-------------------------|
| t-SNE | Teaches non-linear dimensionality reduction | Shows more challenging cluster separation |
| PCA | Demonstrates linear projection techniques | Reveals different feature importance |
| UMAP | Introduces manifold learning concepts | Displays more complex relationships |
| PyMDE | Explains minimum-distortion embedding | Shows intricate class boundaries |

These visualizations help students understand the underlying structure of the data and the challenges models face when trying to classify it.

```mermaid
graph TD
    A["Visualization for Learning"] --> B["t-SNE"]
    A --> C["PCA"]
    A --> D["UMAP"]
    A --> E["PyMDE"]
    
    B --> F["Fashion-MNIST t-SNE"]
    C --> G["Fashion-MNIST PCA"]
    D --> H["Fashion-MNIST UMAP"]
    E --> I["Fashion-MNIST PyMDE"]
    
    F --> J["Class Separation Analysis"]
    G --> K["Feature Importance"]
    H --> L["Local/Global Structure"]
    I --> M["Distance Preservation"]
    
    N["Comparative Learning"] --> O["Side-by-side with MNIST"]
    O --> P["Enhanced Pattern Complexity"]
```

Sources: [README.md:233-245]()

## Educational Benchmark System

The repository includes a comprehensive benchmarking system that educators and students can use to understand model performance and trade-offs:

```mermaid
graph TD
    A["benchmark/runner.py"] --> B["Educational Benchmark System"]
    
    B --> C["Model Categories"]
    B --> D["Performance Metrics"]
    B --> E["Implementation Examples"]
    
    C --> C1["Basic CNNs"]
    C --> C2["RNN-based (GRU+SVM)"]
    C --> C3["Modern Architectures"]
    C --> C4["Traditional ML Models"]
    
    D --> D1["Accuracy Comparison"]
    D --> D2["Preprocessing Impact"]
    D --> D3["Architecture Effects"]
    
    E --> E1["Code References"]
    E --> E2["Parameter Counts"]
    E --> E3["Training Methods"]
    
    F["Human Baseline<br>83.5% Accuracy"] --> D
```

This benchmark system allows students to:
1. Compare different model architectures objectively
2. Understand the impact of preprocessing on performance
3. Evaluate architecture complexity against accuracy gains
4. Analyze the effectiveness of regularization techniques

Sources: [README.md:146-152](), [README.md:154-193](), [README.md:188]()

## Classroom Applications

Fashion-MNIST is widely used in educational settings for various teaching purposes:

1. **Introduction to Machine Learning**: As a step up from simpler datasets while maintaining accessibility
2. **Computer Vision Fundamentals**: Teaching feature extraction and representation learning
3. **Model Comparison Exercises**: Allowing students to implement different architectures and compare results
4. **Cross-Framework Learning**: Demonstrating how to implement the same model in different ML frameworks
5. **Preprocessing Impact Analysis**: Teaching the importance of data preparation on model performance

The inclusion of a human baseline (83.5% accuracy) provides an important reference point for students to understand the context of their model performance.

Sources: [README.md:32-42](), [README.md:188]()

## Educational Integration Pathways

Educational institutions can incorporate Fashion-MNIST through multiple integration paths:

| Framework | Integration Method | Educational Use Case |
|-----------|-------------------|----------------------|
| Python/NumPy | `mnist_reader.load_mnist()` | Raw data manipulation, low-level implementation |
| TensorFlow | `tf.keras.datasets.fashion_mnist` | Deep learning fundamentals, sequential models |
| PyTorch | `torchvision.datasets.FashionMNIST` | Dynamic computation graphs, research implementations |
| JavaScript | `TensorFlow.js` examples | Web-based ML applications, interactive demos |
| Kaggle | Pre-loaded dataset | Competition-based learning, notebook-based teaching |

This multi-framework support allows educational institutions to use Fashion-MNIST regardless of their preferred teaching environment.

Sources: [README.md:83-87](), [README.md:90-102](), [README.md:107-122]()

## Conclusion

Fashion-MNIST has established itself as a valuable educational resource in machine learning education by providing:

1. A balanced challenge level appropriate for learning
2. Comprehensive framework integration for accessible teaching
3. Clear performance benchmarks for objective comparison
4. Visualization tools for understanding data structure
5. Real-world relevance lacking in the original MNIST dataset

The combination of these factors makes Fashion-MNIST an ideal dataset for teaching machine learning concepts from beginner to advanced levels, bridging the gap between oversimplified examples and overly complex real-world problems.

Sources: [README.md:32-42](), [README.md:146-152](), [README.md:233-245]()

---

# Page: Contributing to Fashion-MNIST

# Contributing to Fashion-MNIST

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [MAINTAINERS](MAINTAINERS)

</details>



This document provides guidelines and instructions for contributing to the Fashion-MNIST project. It covers the contribution process, commit guidelines, and project governance. For information about using the dataset itself, see [Loading and Using the Dataset](#3), and for benchmarking, see [Benchmarking System](#4).

## 1. Contribution Process

The Fashion-MNIST project welcomes various types of contributions, from code improvements to dataset enhancements, visualizations, and benchmark submissions. The project follows a structured process to ensure smooth collaboration.

```mermaid
flowchart TB
    A["Check Existing Issues"] --> B{"Issue Exists?"}
    B -->|"Yes"| C["Comment on Existing Issue"]
    B -->|"No"| D["Open New Issue"]
    C --> E["Discuss Approach"]
    D --> E
    E --> F["Implement Changes"]
    F --> G["Create Pull Request"]
    G --> H["Code Review"]
    H --> I{"Changes Approved?"}
    I -->|"Yes"| J["Merge Pull Request"]
    I -->|"No"| K["Address Feedback"]
    K --> H
```

The contribution process consists of the following steps:

1. Check if there is already an issue for your concern in the project's issue tracker
2. If no issue exists, open a new one to start a discussion
3. Once the approach is agreed upon, implement your changes
4. Submit a pull request following the commit guidelines
5. Address any feedback from code review
6. Changes get merged after approval

Sources: [CONTRIBUTING.md:3-7]()

## 2. Types of Contributions

The Fashion-MNIST project accepts various types of contributions, each with specific requirements and guidelines.

```mermaid
graph TD
    A["Fashion-MNIST Contributions"] --> B["Dataset Improvements"]
    A --> C["Code Contributions"]
    A --> D["Documentation"]
    A --> E["Research Artifacts"]
    
    B --> B1["Quality Improvements"]
    B --> B2["Visualization Examples"]
    
    C --> C1["New Features"]
    C --> C2["Bug Fixes"]
    C --> C3["Refactoring"]
    C --> C4["Tests"]
    
    D --> D1["Documentation Updates"]
    D --> D2["Style Improvements"]
    
    E --> E1["Citations"]
    E --> E2["Benchmarks"]
    
    subgraph "First-Time Contributors"
        F["'Help Wanted' Issues"]
    end
    
    F --> C
    F --> D
```

Newcomers to the project are encouraged to start with issues labeled "help wanted", which are suitable for first-time contributors.

Sources: [CONTRIBUTING.md:9-10]()

## 3. Git Commit Guidelines

The project uses semantic commit messages to maintain a clear and organized commit history. Each commit message should follow a specific format depending on the type of contribution.

| Prefix | Purpose |
|--------|---------|
| citation | Submitting papers/applications that used this dataset |
| visualization | Submitting interesting visualization |
| quality | Improving the quality of the data (images/labels) |
| benchmark | Submitting new benchmark |
| feat | New feature |
| fix | Bug fix |
| docs | Changes to documentation |
| style | Formatting, missing semi colons, etc. (no code change) |
| refactor | Refactoring production code |
| test | Adding missing tests, refactoring tests (no production code change) |
| chore | Updating grunt tasks etc. (no production code change) |

If your commit relates to an existing issue, include the issue number at the start of your commit message.

Example commit message: `#42 citation: I used it in my paper, here is my bibtex`

Sources: [CONTRIBUTING.md:11-29]()

## 4. Development Environment Setup

The Fashion-MNIST project is primarily a dataset project, so the development environment requirements are relatively minimal compared to large software projects.

```mermaid
graph TD
    A["Development Requirements"] --> B["Git"]
    A --> C["Python Environment"]
    A --> D["Optional: ML Frameworks"]
    
    C --> C1["Basic Python Libraries"]
    C --> C2["NumPy"]
    
    D --> D1["TensorFlow"]
    D --> D2["PyTorch"]
    D --> D3["Other ML Libraries"]
    
    E["Repository Structure"] --> F["Dataset Files"]
    E --> G["Benchmark Code"]
    E --> H["Utility Scripts"]
    E --> I["Documentation"]
    
    J["Basic Workflow"] --> K["Fork Repository"]
    J --> L["Clone Repository"]
    J --> M["Create Branch"]
    J --> N["Make Changes"]
    J --> O["Commit Changes"]
    J --> P["Push Changes"]
    J --> Q["Open Pull Request"]
```

To set up a development environment for Fashion-MNIST:

1. Fork and clone the repository from GitHub
2. Set up a Python environment with necessary dependencies
3. Create a branch for your changes
4. Make your changes and test them
5. Commit your changes following the commit guidelines
6. Push your changes and open a pull request

The repository structure is relatively straightforward, with the main components being the dataset files, benchmark code, utility scripts, and documentation.

## 5. Project Governance and Licensing

### 5.1 Project Maintainers

The Fashion-MNIST project is maintained by a small team of maintainers who are responsible for reviewing contributions and making decisions about the project's direction.

Current maintainers:
- Han Xiao (hanhxiao@tencent.com)
- Kashif Rasul (kashif.rasul@zalando.de)

Sources: [MAINTAINERS:1-2]()

### 5.2 Licensing

Fashion-MNIST is licensed under the MIT License, which is a permissive open-source license that allows for reuse, modification, and distribution with minimal restrictions.

```mermaid
graph LR
    A["MIT License"] --> B["Use"]
    A --> C["Modify"]
    A --> D["Distribute"]
    A --> E["Sell"]
    
    F["Requirements"] --> G["Include Original License"]
    F --> H["Include Copyright Notice"]
    
    I["No Warranty/Liability"] --> J["Software Provided 'AS IS'"]
```

Key points of the MIT License:

1. You can freely use, modify, distribute, and sell the software
2. You must include the original copyright notice and license in all copies
3. The software is provided "as is" without warranty of any kind
4. The authors are not liable for any damages or liability

Sources: [LICENSE:1-7]()

## 6. Contribution Examples

Here are some examples of how you might contribute to Fashion-MNIST:

1. **Dataset Quality Improvements**: Identify and correct mislabeled images or quality issues
2. **Visualizations**: Create and submit new visualizations of the dataset using different techniques
3. **Benchmarks**: Implement and submit benchmarks for new models or frameworks
4. **Documentation**: Improve or translate documentation to make the project more accessible
5. **Citations**: Submit papers or projects that have used Fashion-MNIST
6. **Bug fixes**: Fix issues in the dataset loading code or benchmark system

When submitting any contribution, remember to follow the process outlined above and use the appropriate semantic commit message.

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [requirements.txt](requirements.txt)

</details>



This document provides comprehensive instructions for setting up a development environment to work with the Fashion-MNIST project. The guide covers both local Python setup and Docker-based environment configuration. For information about contributing guidelines and project governance, see [Project Governance and Licensing](#7.2).

## Environment Setup Overview

```mermaid
flowchart TD
    subgraph "Development Environment Options"
        A["Local Python Environment"]
        B["Docker Container Environment"]
    end
    
    subgraph "Fashion-MNIST Codebase"
        C["Dataset Utilities"]
        D["Benchmarking System"]
        E["Visualization Tools"]
    end
    
    A --> C
    A --> D
    A --> E
    
    B --> C
    B --> D
    B --> E
    
    F["requirements.txt"] --> A
    F --> B
    
    G["Dockerfile"] --> B
```

Sources: [requirements.txt:1-3](), [Dockerfile:1-19]()

## Prerequisites

Before setting up your development environment for Fashion-MNIST, ensure you have the following installed:

1. Python 3.x
2. Git (for cloning the repository)
3. Docker (optional, if using the Docker-based environment)

## Required Dependencies

Fashion-MNIST has minimal dependencies, making it easy to set up. The core dependencies are:

| Package | Minimum Version | Purpose |
|---------|----------------|---------|
| scikit-learn | 0.19.0 | Machine learning algorithms and evaluation metrics |
| psutil | 5.2.2 | Process and system utilities for benchmarking |

Additional dependencies may be required depending on which ML framework you plan to use (TensorFlow, PyTorch, etc.).

Sources: [requirements.txt:1-3]()

## Local Python Environment Setup

Setting up a local Python environment is straightforward:

1. Clone the repository:
   ```bash
   git clone https://github.com/zalandoresearch/fashion-mnist.git
   cd fashion-mnist
   ```

2. Create and activate a virtual environment (recommended):
   ```bash
   python -m venv env
   # On Windows
   env\Scripts\activate
   # On macOS/Linux
   source env/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

If you plan to run benchmarks or visualizations, you may need additional ML frameworks:

```bash
pip install tensorflow  # For TensorFlow support
pip install torch       # For PyTorch support
```

Sources: [requirements.txt:1-3]()

## Development Environment Architecture

```mermaid
flowchart TD
    subgraph "Development Dependencies"
        A["scikit-learn >= 0.19.0"] 
        B["psutil >= 5.2.2"]
    end
    
    subgraph "Optional ML Frameworks"
        C["TensorFlow"]
        D["PyTorch"]
        E["Other Frameworks"]
    end
    
    subgraph "Project Components"
        F["utils/mnist_reader"]
        G["benchmark/runner.py"]
    end
    
    A --> F
    A --> G
    
    B --> G
    
    C & D & E -.-> F
    C & D & E -.-> G
```

Sources: [requirements.txt:1-3]()

## Docker-based Environment Setup

The repository includes a Dockerfile that creates a development environment with all necessary dependencies. This option is especially useful if you want to use GPU acceleration or maintain a consistent environment.

1. Build the Docker image:
   ```bash
   docker build -t fashion-mnist .
   ```

2. Run the Docker container:
   ```bash
   docker run -it --rm fashion-mnist
   ```

The Docker container is based on TensorFlow's GPU-enabled Python 3 image and includes:
- TensorFlow with GPU support
- scikit-learn and psutil (from requirements.txt)
- AWS CLI and jq for additional utilities

To use your local code within the container, you can mount the repository directory:

```bash
docker run -it --rm -v $(pwd):/fashion-mnist -w /fashion-mnist fashion-mnist bash
```

Sources: [Dockerfile:1-19]()

## Docker Container Structure

```mermaid
flowchart TD
    A["tensorflow/tensorflow:latest-gpu-py3"] --> B["fashion-mnist Docker Container"]
    
    subgraph "Container Components"
        C["Base Packages (jq, awscli)"]
        D["Python Dependencies<br>from requirements.txt"]
        E["Fashion-MNIST Code"]
        F["Entry Point<br>python ./app.py"]
    end
    
    B --> C
    B --> D
    B --> E
    B --> F
    
    G["Local Source Code"] -.-> |Mount Option| E
```

Sources: [Dockerfile:1-19]()

## Project Structure for Development

When working with the Fashion-MNIST codebase, these are the key directories and files to be aware of:

- `utils/`: Contains utility scripts for loading the dataset
- `benchmark/`: Contains benchmarking scripts and model implementations
- `.gitignore`: Specifies intentionally untracked files that Git should ignore
- `requirements.txt`: Lists the project dependencies
- `Dockerfile`: Configuration for Docker container setup

Note that `.gitignore` already excludes common Python artifacts like `__pycache__/`, compiled files, virtual environments, and more. The project also configures Docker to ignore certain files via `.dockerignore`.

Sources: [.gitignore:1-93](), [.dockerignore:1]()

## Environment Files Configuration

The project uses standard Python project configuration files:

| File | Purpose |
|------|---------|
| `requirements.txt` | Specifies Python package dependencies |
| `.gitignore` | Prevents common temporary files from being committed to Git |
| `.dockerignore` | Specifies files to exclude from Docker build context |
| `Dockerfile` | Defines the Docker image configuration |

Sources: [requirements.txt:1-3](), [.gitignore:1-93](), [.dockerignore:1](), [Dockerfile:1-19]()

## Running the Project

Once your environment is set up, you can:

1. Load and explore the dataset using the utilities in `utils/`
2. Run benchmarks using the scripts in `benchmark/`
3. Create your own models and compare them to existing benchmarks

The Dockerfile is configured with an entrypoint that runs `app.py` with any provided arguments:

```bash
docker run fashion-mnist --argument1 value1 --argument2 value2
```

Alternatively, you can uncomment the line in the Dockerfile to run the benchmark convnet script directly.

Sources: [Dockerfile:18-19]()

## Troubleshooting Common Issues

- **GPU Support**: If using TensorFlow with GPU, ensure you have compatible CUDA and cuDNN versions installed.
- **Memory Issues**: When running resource-intensive benchmarks, you may need to adjust batch sizes or limit the number of worker processes.
- **Virtual Environment**: If you're facing dependency conflicts, always use a virtual environment to isolate your Fashion-MNIST development.
- **Docker Issues**: If encountering Docker-related problems, ensure Docker daemon is running and you have sufficient permissions.

## Next Steps

After setting up your development environment, you may be interested in:
- Understanding the dataset structure ([Dataset Structure](#2))
- Learning how to load the dataset in various frameworks ([Loading and Using the Dataset](#3))
- Running benchmarks on the dataset ([Benchmarking System](#4))

---

# Page: Project Governance and Licensing

# Project Governance and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.catwatch.yaml](.catwatch.yaml)
- [.zappr.yaml](.zappr.yaml)
- [LICENSE](LICENSE)
- [MAINTAINERS](MAINTAINERS)

</details>



This document outlines the governance structure, maintainers, and licensing details of the Fashion-MNIST project. It covers who maintains the project, how decisions are made, and the license under which the project is distributed. For information about contributing to the project, see [Development Environment Setup](#7.1).

## Project Maintainers

The Fashion-MNIST project is currently maintained by two primary individuals:

- Han Xiao (Tencent)
- Kashif Rasul (Zalando)

These maintainers are responsible for reviewing contributions, approving pull requests, and guiding the overall direction of the project.

```mermaid
flowchart TD
    A["Project Oversight"] --> B["Maintainers"]
    B --> C["Han Xiao<br>(Tencent)"]
    B --> D["Kashif Rasul<br>(Zalando)"]
    
    A --> E["Organization"]
    E --> F["Zalando"]
    F --> G["Team: deepthought"]
    G --> H["Type: tools"]
```

Sources: [MAINTAINERS](), [.zappr.yaml:9-10]()

## Governance Structure

The Fashion-MNIST project originated at Zalando Research and follows Zalando's open source governance practices. The project is categorized as a "tools" project under Zalando's "deepthought" team.

### Code Review Process

The project implements a structured code review process using Zappr, a tool that enforces approval requirements:

- All changes require a minimum of 2 approvals from Zalando organization members before being merged
- This ensures code quality and consistency across the project

```mermaid
flowchart LR
    A["Contribution Workflow"] --> B["Submit Pull Request"]
    B --> C["Code Review"]
    C --> D["Approval Process"]
    D --> E["Minimum 2 approvals<br>from Zalando org"]
    E --> F["Merge to Main Branch"]
    
    G["Zappr"] --> D
```

Sources: [.zappr.yaml:1-8]()

## Project Metadata

The project is registered in Zalando's Catwatch system, which tracks and monitors open source projects within the organization. The project is officially described as "A MNIST-like fashion product database."

Sources: [.catwatch.yaml:1-3]()

## Licensing

Fashion-MNIST is released under the MIT License, one of the most permissive open source licenses available.

### MIT License Terms

The MIT License grants the following permissions to users of the Fashion-MNIST dataset and code:

| Permission | Description |
|------------|-------------|
| Use | Use the software for any purpose |
| Copy | Make copies of the software |
| Modify | Modify the source code |
| Distribute | Distribute the software to others |
| Sublicense | Grant a sublicense to modify and distribute the software to third parties not included in the license |
| Private use | Use and modify the software without distributing it |
| Commercial use | Use the software for commercial purposes |

The only obligation for users is to include the original copyright notice and license statement when redistributing the software or substantial portions of it.

### License Details

The license includes the standard MIT License disclaimer, stating that the software is provided "as is" without any warranties, and the copyright holders are not liable for any claims or damages arising from the use of the software.

```mermaid
graph TD
    A["MIT License"] --> B["Copyright © 2017 Zalando SE"]
    A --> C["Permissions"]
    A --> D["Limitations"]
    
    C --> C1["Use"]
    C --> C2["Copy"]
    C --> C3["Modify"]
    C --> C4["Distribute"]
    C --> C5["Sublicense"]
    C --> C6["Sell"]
    
    D --> D1["Include License Notice"]
    D --> D2["No Warranty"]
    D --> D3["No Liability"]
```

Sources: [LICENSE:1-8]()

## Implications for Fashion-MNIST Users

The governance and licensing structure of Fashion-MNIST has the following practical implications:

1. **Dataset Usage**: The MIT License allows unrestricted use of the Fashion-MNIST dataset for both academic and commercial purposes.

2. **Contributions**: Contributions to the project must go through the established review process with approvals from Zalando team members.

3. **Attribution**: While not strictly required by the MIT license, it is good practice to cite the Fashion-MNIST project when using it in research or applications.

4. **Derivative Works**: Anyone can create and distribute derivative works based on Fashion-MNIST without significant restrictions.

This permissive licensing approach has contributed to the widespread adoption of Fashion-MNIST as a benchmark dataset in the machine learning community.

Sources: [LICENSE:1-8](), [MAINTAINERS](), [.zappr.yaml:1-10]()
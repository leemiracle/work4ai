<!-- source: DeepWiki mcp.deepwiki.com · repo zalandoresearch/fashion-mnist · page 3 Loading and Using the Dataset · fetched 2026-11-19 -->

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


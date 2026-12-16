<!-- source: DeepWiki mcp.deepwiki.com · repo cmusatyalab/openface · page 2 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [conversion/convert_to_pytorch.py](conversion/convert_to_pytorch.py)
- [docs/setup.md](docs/setup.md)
- [docs/usage.md](docs/usage.md)
- [opencv-dlib-torch.Dockerfile](opencv-dlib-torch.Dockerfile)

</details>



This document provides comprehensive instructions for installing and configuring OpenFace, a face recognition library. It covers three installation methods (Docker, manual, and conda) with step-by-step procedures suitable for Linux and OSX systems. For information about OpenFace's overall architecture, see [System Architecture](#1.1).

## Installation Overview

OpenFace requires several major dependencies and pre-trained models to function properly. The installation process varies depending on your preferred method, but all approaches require downloading specific models after the core components are installed.

```mermaid
flowchart TD
    subgraph "Installation Methods"
        A["Docker Installation"] --> D["Download Models"]
        B["Manual Installation"] --> D
        C["Conda Installation"] --> D
    end
    
    subgraph "Required Dependencies" 
        E["OpenCV"] 
        F["dlib"]
        G["Torch"]
        H["Python Libraries"]
    end
    
    D --> I["Test Installation"]
    
    B --> E
    B --> F
    B --> G
    B --> H
```

Sources: [docs/setup.md:1-14](), [Dockerfile:1-42]()

## Prerequisites

Before installing OpenFace, ensure your system meets the following requirements:

- **Operating System**: Linux (Ubuntu 14.04 recommended) or OSX 10.10
- **Architecture**: 64-bit x86 (see warning for other architectures)
- **Python**: Python 2.7 (required by OpenCV and dlib dependencies)
- **Git**: Required to clone the repository and submodules

> **Warning**: OpenFace has been primarily tested on 64-bit x86 systems. Other architectures may require additional configuration or may not work properly.

Sources: [docs/setup.md:11-17]()

## Installation Methods

OpenFace can be installed using one of three methods, with Docker being the strongly recommended option for most users.

### Docker Installation (Recommended)

The Docker installation is the quickest and most reliable method for setting up OpenFace, especially for users without experience building Linux software from source.

```mermaid
flowchart LR
    subgraph "Docker Installation"
        direction TB
        A["Pull Docker Image"] --> B["Run Container"]
        B --> C["Access OpenFace"]
        
        D["Build Custom Image"] --> E["Run Custom Container"]
        E --> C
    end
    
    subgraph "Container Components"
        F["OpenFace Library"]
        G["Demo Applications"]
        H["Pre-trained Models"]
        I["Web Server"]
    end
    
    C --> F
    C --> G
    C --> H
    C --> I
```

#### Pre-built Docker Image

The simplest approach is to use the pre-built Docker image:

1. Pull the OpenFace Docker image:
   ```
   docker pull bamos/openface
   ```

2. Run the container:
   ```
   docker run -p 9000:9000 -p 8000:8000 -t -i bamos/openface /bin/bash
   ```

3. Test the installation:
   ```
   cd /root/openface
   ./demos/compare.py images/examples/{lennon*,clapton*}
   ./demos/classifier.py infer models/openface/celeb-classifier.nn4.small2.v1.pkl ./images/examples/carell.jpg
   ```

4. Run the web demo (optional):
   ```
   ./demos/web/start-servers.sh
   ```

Sources: [docs/setup.md:23-44](), [Dockerfile:1-42]()

#### Building a Custom Docker Image

If you need to customize the installation or are using the latest code from the repository:

1. Clone the repository with submodules:
   ```
   git clone --recursive https://github.com/cmusatyalab/openface.git
   cd openface
   ```

2. Build the Docker image:
   ```
   docker build -t openface .
   ```

3. Run the container:
   ```
   docker run -p 9000:9000 -p 8000:8000 -t -i openface /bin/bash
   ```

4. Test the installation as described above.

Sources: [docs/setup.md:47-61](), [Dockerfile:1-42]()

#### Docker in OSX

OSX users need to follow additional steps to use Docker:

1. Install Docker for Mac following the official [Docker Mac OSX Installation Guide](https://docs.docker.com/installation/mac/).

2. Create a Docker machine with sufficient memory:
   ```
   docker-machine create --driver virtualbox --virtualbox-memory 4096 default
   eval $(docker-machine env default)
   ```

> **Note**: Allocating at least 4GB of memory is crucial to avoid out-of-memory errors during batch processing.

Sources: [docs/setup.md:63-86]()

### Manual Installation

For users who prefer to install OpenFace directly on their system without Docker:

```mermaid
flowchart TB
    A["Clone Repository"] --> B["Install System Dependencies"]
    B --> C["Install OpenCV"]
    C --> D["Install dlib"]
    D --> E["Install Torch"]
    E --> F["Install Torch Libraries"]
    F --> G["Install OpenFace"]
    G --> H["Download Models"]
    
    subgraph "Key Components"
        C
        D
        E
        G
    end
```

1. Clone the repository with submodules:
   ```
   git clone --recursive https://github.com/cmusatyalab/openface.git
   cd openface
   ```

2. Install system dependencies using your package manager.

3. Install Python dependencies:
   ```
   pip2 install numpy pandas scipy scikit-learn scikit-image
   ```

4. Install OpenCV 2.4.11:
   - Download from [GitHub](https://github.com/Itseez/opencv/archive/2.4.11.zip)
   - Follow the [build instructions](http://docs.opencv.org/doc/tutorials/introduction/linux_install/linux_install.html)

5. Install dlib v18.16:
   ```
   mkdir -p ~/src
   cd ~/src
   tar xf dlib-18.16.tar.bz2
   cd dlib-18.16/python_examples
   mkdir build
   cd build
   cmake ../../tools/python
   cmake --build . --config Release
   sudo cp dlib.so /usr/local/lib/python2.7/dist-packages
   ```

6. Install Torch:
   - Follow instructions from [torch.ch](http://torch.ch)
   - Install Torch dependencies:
     ```
     for NAME in dpnn nn optim optnet csvigo cutorch cunn fblualib torchx tds; do 
       luarocks install $NAME
     done
     ```

7. Install OpenFace:
   ```
   cd /path/to/openface
   sudo python2 setup.py install
   ```

8. Download pre-trained models:
   ```
   ./models/get-models.sh
   ```

Sources: [docs/setup.md:87-184]()

### Conda Installation

The conda installation method provides a cleaner approach using environment management:

1. Install Miniconda:
   ```
   wget https://repo.continuum.io/miniconda/Miniconda3-latest-Linux-x86_64.sh
   bash Miniconda3-latest-Linux-x86_64.sh
   ```

2. Create and activate a Python 2.7 environment:
   ```
   conda create --name openface python=2.7
   source activate openface
   ```

3. Install dependencies:
   ```
   conda config --add channels conda-forge
   conda install opencv numpy pandas scipy scikit-learn scikit-image dlib txaio twisted autobahn OpenSSL pyopenssl imagehash service_identity
   ```

4. Install Torch and its dependencies:
   ```
   git clone https://github.com/torch/distro.git ~/torch --recursive
   cd ~/torch; bash install-deps;
   ./install.sh
   for NAME in dpnn nn optim optnet csvigo cutorch cunn fblualib torchx tds; do 
     luarocks install $NAME
   done
   ```

5. Install OpenFace:
   ```
   git clone https://github.com/cmusatyalab/openface.git ~/openface
   cd ~/openface
   python setup.py install
   ```

6. Download models:
   ```
   ./models/get-models.sh
   ```

Sources: [docs/setup.md:186-214]()

## Dependency Architecture

OpenFace's dependencies form a layered structure, with each component serving specific functions in the face recognition pipeline:

```mermaid
graph TB
    subgraph "OpenFace System"
        A["OpenFace Library"]
    end
    
    subgraph "Core Dependencies"
        B["dlib"]
        C["Torch/PyTorch"]
        D["OpenCV"]
    end
    
    subgraph "Python Ecosystem"
        E["NumPy"]
        F["SciPy"]
        G["scikit-learn"]
        H["scikit-image"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    
    B -- "Face Detection and\nLandmark Detection" --> A
    C -- "Neural Network for\nFace Embeddings" --> A
    D -- "Image Processing" --> A
```

Sources: [docs/setup.md:94-98](), [Dockerfile:5-29]()

## Post-Installation Model Download

After installing OpenFace, you must download the pre-trained models:

1. Run the model download script:
   ```
   ./models/get-models.sh
   ```

This downloads:
- OpenFace neural network models trained on CASIA-WebFace and FaceScrub
- dlib's pre-trained model for face landmark detection

This requires approximately 200MB of network traffic.

Sources: [docs/setup.md:179-184](), [Dockerfile:36-40]()

## Testing the Installation

After installing OpenFace and downloading the required models, verify your installation with:

```
./demos/classifier.py infer models/openface/celeb-classifier.nn4.small2.v1.pkl ./images/examples/carell.jpg
```

A successful installation will display classification results for the test image.

For Docker installations, you can run a more comprehensive test:

```
./run-tests.sh
```

Sources: [docs/setup.md:56-61](), [docs/setup.md:213-214]()

## Converting Models Between Formats

OpenFace supports both Torch and PyTorch models. If you need to convert between these formats, use the conversion utility:

```mermaid
flowchart LR
    A["Torch Model (.t7)"] --> B["Conversion Script\n(convert_to_pytorch.py)"]
    B --> C["PyTorch Model (.pt)"]
```

The conversion process is handled by the script [conversion/convert_to_pytorch.py]().

Sources: [conversion/convert_to_pytorch.py:1-121]()

## Troubleshooting Common Issues

### Docker Memory Issues in OSX

Some users have reported errors like this when running batch-represent:

```
/root/torch/install/bin/luajit: /openface/batch-represent/dataset.lua:191: attempt to perform arithmetic on a nil value
```

This is typically caused by insufficient memory allocation. Make sure to create your Docker machine with at least 4GB of memory:

```
docker-machine create --driver virtualbox --virtualbox-memory 4096 default
```

### Python Version Issues

In OSX, you may need to change Python hashbangs from `python2` to `python` in scripts. 

### dlib Installation Issues in OSX

If you encounter `Fatal Python error: PyThreadState_Get: no current thread` in OSX, you may need to rebuild Python and boost-python as noted in GitHub issue #21.

Sources: [docs/setup.md:75-85](), [docs/setup.md:9-10](), [docs/setup.md:135-139]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/micrograd · page 6 Installation and Setup · fetched 2026-11-26 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [micrograd/__init__.py](micrograd/__init__.py)
- [setup.py](setup.py)

</details>



This page provides comprehensive instructions for installing and setting up MicroGrad, a minimal autograd engine with a PyTorch-like neural network library built on top. For an overview of what MicroGrad is and its capabilities, see [Overview](#1).

## Prerequisites

Before installing MicroGrad, ensure your system meets the following requirements:

- Python 3.6 or higher
- Git (if installing directly from the repository)

MicroGrad is designed to be lightweight with minimal dependencies, making it ideal for educational purposes.

Sources: [setup.py:21-21]()

## Installation Methods

MicroGrad can be installed using several methods, depending on your needs:

### Diagram: MicroGrad Installation Methods

```mermaid
flowchart TD
    Start["Start Installation"]
    
    subgraph "Installation Methods"
        PyPI["PyPI Installation"]
        GitHub["GitHub Installation"]
        Dev["Development Installation"]
    end
    
    Start --> PyPI
    Start --> GitHub
    Start --> Dev
    
    PyPI --> pip["pip install micrograd"]
    GitHub --> Clone["git clone https://github.com/karpathy/micrograd"]
    GitHub --> Install["pip install ."]
    Dev --> CloneDev["git clone https://github.com/karpathy/micrograd"]
    Dev --> InstallDev["pip install -e ."]
    
    pip --> Verify["Verify Installation"]
    Install --> Verify
    InstallDev --> Verify
    
    Verify --> End["Installation Complete"]
```

Sources: [setup.py:6-22]()

### Installation via PyPI

The simplest way to install MicroGrad is via pip:

```bash
pip install micrograd
```

### Installation from GitHub Repository

For the latest version or if you want to examine the code:

1. Clone the repository:
   ```bash
   git clone https://github.com/karpathy/micrograd
   ```

2. Navigate to the cloned directory:
   ```bash
   cd micrograd
   ```

3. Install the package:
   ```bash
   pip install .
   ```

### Development Installation

If you plan to modify the code or contribute to the project:

1. Clone the repository:
   ```bash
   git clone https://github.com/karpathy/micrograd
   ```

2. Navigate to the cloned directory:
   ```bash
   cd micrograd
   ```

3. Install in development mode:
   ```bash
   pip install -e .
   ```

Sources: [setup.py:6-22]()

## Package Structure

Understanding the package structure is helpful when setting up and using MicroGrad.

### Diagram: MicroGrad Package Structure

```mermaid
graph TD
    subgraph "Repository Structure"
        Root["karpathy/micrograd"]
        Setup["setup.py"]
        MicrogradPkg["micrograd/"]
        InitPy["__init__.py"]
        EnginePy["engine.py"]
        NnPy["nn.py"]
        DemosExamples["Demos & Examples"]
    end
    
    Root --> Setup
    Root --> MicrogradPkg
    Root --> DemosExamples
    MicrogradPkg --> InitPy
    MicrogradPkg --> EnginePy
    MicrogradPkg --> NnPy
    
    Setup -.->|"Defines package info"| PackageInfo["Package Information"]
    
    subgraph "Package Information"
        Name["name: micrograd"]
        Version["version: 0.1.0"]
        Author["author: Andrej Karpathy"]
        Description["description: Autograd engine with NN library"]
        URL["url: github.com/karpathy/micrograd"]
        PythonReq["python_requires: >=3.6"]
    end
```

Sources: [setup.py:6-22](), [micrograd/__init__.py:1-1]()

## Verification

After installation, you should verify that MicroGrad is working correctly.

### Basic Import Test

```python
# Test if the package can be imported
from micrograd.engine import Value
from micrograd.nn import MLP

# Create a simple Value
x = Value(2.0)
y = x + Value(3.0)
print(y.data)  # Should output 5.0

# Backward pass test
y.backward()
print(x.grad)  # Should output 1.0
```

### Component Relationships

The following diagram illustrates the relationship between the components you'll be using after installation:

```mermaid
graph TD
    subgraph "MicroGrad Components"
        Value["Value Class<br>(micrograd.engine)"]
        Module["Module Class<br>(micrograd.nn)"]
        Neuron["Neuron Class<br>(micrograd.nn)"]
        Layer["Layer Class<br>(micrograd.nn)"]
        MLP["MLP Class<br>(micrograd.nn)"]
    end
    
    subgraph "Usage Flow"
        Import["Import Components"]
        Create["Create Network"]
        Forward["Forward Pass"]
        Backward["Backward Pass"]
        Update["Update Parameters"]
    end
    
    Value -->|"Provides autograd"| Module
    Module -->|"Base for"| Neuron
    Module -->|"Base for"| Layer
    Module -->|"Base for"| MLP
    Neuron -->|"Used in"| Layer
    Layer -->|"Used in"| MLP
    
    Import -->|"From micrograd"| Create
    Create -->|"Using nn classes"| Forward
    Forward -->|"Get predictions"| Backward
    Backward -->|"Compute gradients"| Update
```

Sources: [setup.py:11-11]()

## Common Issues and Troubleshooting

### Python Version Issues

If you encounter errors during installation related to Python version, verify your Python version:

```bash
python --version
```

Remember that MicroGrad requires Python 3.6 or higher as specified in the `setup.py` file.

Sources: [setup.py:21-21]()

### Package Not Found

If you receive a "No module named 'micrograd'" error after installation:

1. Verify that the installation completed successfully
2. Check that you're using the same Python environment for installation and execution
3. Try reinstalling with `pip install --force-reinstall micrograd`

### Import Errors

If you encounter import errors for specific submodules:

1. Ensure you're using the correct import statements:
   ```python
   from micrograd.engine import Value
   from micrograd.nn import MLP, Layer, Neuron
   ```
2. Check that all files were properly installed by examining the installation directory

## Next Steps

After successfully installing MicroGrad, you may want to:

1. Understand the autograd engine - see [Autograd Engine](#2)
2. Learn about the neural network components - see [Neural Network Library](#3)
3. Try the demonstration examples - see [Demonstrations and Examples](#5)

Sources: [setup.py:6-22]()
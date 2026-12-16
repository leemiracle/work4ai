<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/dreamer · page 6 Neural Networks · fetched 2026-11-24 -->

# Neural Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dreamer/networks/__init__.py](dreamer/networks/__init__.py)

</details>



This document covers the neural network architectures used throughout the Dreamer system. The `dreamer.networks` module provides three specialized network types for different data modalities and prediction tasks: feed-forward networks for basic multi-layer perceptron functionality, convolutional networks for visual observations, and proprioceptive networks for non-visual state information. These networks serve as the interface between Dreamer's core models and probability distributions.

For information about the underlying model components that use these networks, see [Models](#5). For details about the probability distributions that these networks output, see [Probability Distributions](#7).

## Network Architecture Overview

The Dreamer system employs specialized neural network architectures to handle different types of input data and generate appropriate output distributions. Each network type is designed for specific modalities within the reinforcement learning pipeline.

### Network Module Structure

```mermaid
graph TB
    subgraph "dreamer.networks"
        INIT["__init__.py<br/>Module Entry Point"]
        BASIC["basic.py<br/>feed_forward function"]
        CONV["conv.py<br/>Convolutional Networks"]
        PROPRIO["proprio.py<br/>Proprioceptive Networks"]
    end
    
    INIT --> BASIC
    INIT --> CONV
    INIT --> PROPRIO
    
    subgraph "Network Types"
        FF["Feed-Forward Networks<br/>Basic MLP Components"]
        CN["Convolutional Networks<br/>Image Encoder/Decoder"]
        PN["Proprioceptive Networks<br/>Non-visual State Processing"]
    end
    
    BASIC --> FF
    CONV --> CN
    PROPRIO --> PN
```

**Network Module Organization**

The networks module is organized into three specialized components, each handling different data types and architectural requirements within the Dreamer system.

Sources: [dreamer/networks/__init__.py:19-21]()

### Integration with Dreamer Components

```mermaid
graph LR
    subgraph "Input Sources"
        IMAGES["Visual Observations<br/>Environment Images"]
        STATE["State Information<br/>Non-visual Data"]
        LATENT["Latent Features<br/>From RSSM"]
    end
    
    subgraph "Network Layer"
        CONV_NET["conv<br/>Convolutional Networks"]
        PROPRIO_NET["proprio<br/>Proprioceptive Networks"] 
        FEED_NET["feed_forward<br/>Basic Networks"]
    end
    
    subgraph "Output Distributions"
        ONEHOT["OneHot Distribution<br/>Discrete Actions"]
        TANHNORMAL["TanhNormal Distribution<br/>Continuous Actions"]
        GAUSSIAN["Gaussian Distribution<br/>Predictions"]
    end
    
    IMAGES --> CONV_NET
    STATE --> PROPRIO_NET
    LATENT --> FEED_NET
    
    CONV_NET --> TANHNORMAL
    CONV_NET --> GAUSSIAN
    PROPRIO_NET --> ONEHOT
    PROPRIO_NET --> TANHNORMAL
    FEED_NET --> ONEHOT
    FEED_NET --> TANHNORMAL
    FEED_NET --> GAUSSIAN
```

**Network Integration in Dreamer Pipeline**

Neural networks serve as the transformation layer between raw inputs and probability distributions, with each network type optimized for specific data modalities and output requirements.

Sources: [dreamer/networks/__init__.py:19-21]()

## Network Types and Responsibilities

The three network types in the Dreamer system each serve distinct roles in processing different kinds of data and generating appropriate outputs for the reinforcement learning pipeline.

### Network Functionality Matrix

| Network Type | Input Modality | Primary Use Cases | Output Types |
|--------------|----------------|-------------------|--------------|
| `feed_forward` | Latent features, scalars | Basic transformations, policy/value heads | All distribution types |
| `conv` | Visual observations, images | Image encoding/decoding, visual processing | Continuous distributions, reconstructions |
| `proprio` | Non-visual state, vectors | State processing, sensor data | Discrete and continuous actions |

### Data Flow Through Network Types

```mermaid
flowchart TD
    subgraph "Data Processing Pipeline"
        INPUT["Raw Inputs<br/>Images, States, Features"]
        
        subgraph "Network Selection"
            ROUTE{"Data Type<br/>Routing"}
        end
        
        subgraph "Processing Layers"
            CONV_PROC["conv Networks<br/>Convolutional Processing"]
            PROPRIO_PROC["proprio Networks<br/>Vector Processing"]
            BASIC_PROC["feed_forward Networks<br/>MLP Processing"]
        end
        
        subgraph "Output Generation"
            DISTRIBUTIONS["Probability Distributions<br/>Actions, Values, Predictions"]
        end
    end
    
    INPUT --> ROUTE
    ROUTE -->|"Visual Data"| CONV_PROC
    ROUTE -->|"State Vectors"| PROPRIO_PROC
    ROUTE -->|"Latent Features"| BASIC_PROC
    
    CONV_PROC --> DISTRIBUTIONS
    PROPRIO_PROC --> DISTRIBUTIONS
    BASIC_PROC --> DISTRIBUTIONS
```

**Network Data Processing Flow**

Each network type processes its assigned data modality through specialized architectures optimized for that data type, ultimately producing probability distributions used by the Dreamer agent.

Sources: [dreamer/networks/__init__.py:19-21]()

## Network Implementation Architecture

The networks module follows a consistent interface pattern where each network type implements specific architectural patterns optimized for its target data modality while maintaining compatibility with the broader Dreamer system.

### Code Entity Mapping

```mermaid
graph TB
    subgraph "dreamer.networks Module"
        MAIN_INIT["__init__.py<br/>from . import conv<br/>from . import proprio<br/>from .basic import feed_forward"]
        
        subgraph "Implementation Files"
            BASIC_FILE["basic.py<br/>feed_forward()"]
            CONV_FILE["conv.py<br/>Convolutional Classes"]
            PROPRIO_FILE["proprio.py<br/>Proprioceptive Classes"]
        end
        
        subgraph "Function/Class Exports"
            FF_FUNC["feed_forward<br/>Function"]
            CONV_CLASSES["conv Module<br/>Classes & Functions"]
            PROPRIO_CLASSES["proprio Module<br/>Classes & Functions"]
        end
    end
    
    MAIN_INIT --> BASIC_FILE
    MAIN_INIT --> CONV_FILE
    MAIN_INIT --> PROPRIO_FILE
    
    BASIC_FILE --> FF_FUNC
    CONV_FILE --> CONV_CLASSES
    PROPRIO_FILE --> PROPRIO_CLASSES
```

**Code Organization and Exports**

The networks module exposes three main components through its `__init__.py` file, providing access to specialized network architectures for different data processing requirements.

Sources: [dreamer/networks/__init__.py:19-21]()

The neural networks module represents a critical component in the Dreamer architecture, providing the computational backbone for transforming various input modalities into appropriate probability distributions. Each network type is specifically designed to handle its target data efficiently while maintaining consistency with the overall system design. For detailed information about each network type, see the respective subsections [Feed-Forward Networks](#6.1), [Convolutional Networks](#6.2), and [Proprioceptive Networks](#6.3).

---


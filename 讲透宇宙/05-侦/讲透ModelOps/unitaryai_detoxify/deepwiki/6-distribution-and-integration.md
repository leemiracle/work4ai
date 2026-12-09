<!-- source: DeepWiki mcp.deepwiki.com · repo unitaryai/detoxify · page 6 Distribution and Integration · fetched 2026-11-28 -->

# Distribution and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [detoxify/__init__.py](detoxify/__init__.py)
- [hubconf.py](hubconf.py)

</details>



This document covers the distribution channels and integration methods for accessing Detoxify models. It explains how users can integrate Detoxify into their applications through PyTorch Hub, Python package installation, or direct imports, and documents the underlying code structures that enable these access patterns.

For detailed usage examples of these integration methods, see [Basic Usage Examples](#3.2). For information about the command-line interface, see [Command Line Interface](#5).

## Distribution Overview

Detoxify provides multiple access patterns to accommodate different user workflows and integration requirements. The system implements a unified model loading architecture that supports both research-oriented and production deployment scenarios.

### Distribution Channels

```mermaid
graph TD
    subgraph "User Access Patterns"
        U1["Research/Jupyter Users"]
        U2["Production Applications"] 
        U3["CLI/Automation Users"]
    end
    
    subgraph "Distribution Methods"
        TH["torch.hub.load()"]
        PP["pip install detoxify"]
        CLI["run_prediction.py"]
    end
    
    subgraph "Entry Points"
        HC["hubconf.py"]
        INIT["detoxify/__init__.py"]
        SCRIPT["src/run_prediction.py"]
    end
    
    subgraph "Core Implementation"
        DC["Detoxify class"]
        MF["Model factory functions"]
    end
    
    U1 --> TH
    U2 --> PP
    U3 --> CLI
    
    TH --> HC
    PP --> INIT
    CLI --> SCRIPT
    
    HC --> MF
    INIT --> MF
    SCRIPT --> DC
    
    MF --> DC
```

**Distribution Access Methods**

| Method | Entry Point | Primary Use Case | Dependencies |
|--------|-------------|------------------|--------------|
| PyTorch Hub | `hubconf.py` | Research, experimentation | torch |
| Python Package | `detoxify/__init__.py` | Production integration | Full package |
| Command Line | `run_prediction.py` | Automation, batch processing | Full package |

Sources: [hubconf.py:1-4](), [detoxify/__init__.py:1-18]()

## PyTorch Hub Integration

The PyTorch Hub integration provides a lightweight access method for loading pre-trained models directly from the repository without installing the full package. This is implemented through the `hubconf.py` file at the repository root.

### Hub Configuration Structure

```mermaid
graph TD
    subgraph "PyTorch Hub Entry Point"
        HUB["torch.hub.load('unitaryai/detoxify')"]
    end
    
    subgraph "hubconf.py Configuration"
        DEPS["dependencies = ['torch']"]
        IMPORTS["Import factory functions"]
        FUNCS["Exported model functions"]
    end
    
    subgraph "Available Model Functions"
        TB["toxic_bert()"]
        TA["toxic_albert()"] 
        UTR["unbiased_toxic_roberta()"]
        UA["unbiased_albert()"]
        MTX["multilingual_toxic_xlm_r()"]
    end
    
    subgraph "Implementation"
        DF["detoxify.py factory functions"]
        DC["Detoxify class instances"]
    end
    
    HUB --> DEPS
    HUB --> IMPORTS
    HUB --> FUNCS
    
    FUNCS --> TB
    FUNCS --> TA
    FUNCS --> UTR
    FUNCS --> UA
    FUNCS --> MTX
    
    TB --> DF
    TA --> DF
    UTR --> DF
    UA --> DF
    MTX --> DF
    
    DF --> DC
```

The `hubconf.py` file defines the minimal interface required for PyTorch Hub integration:

- **Dependencies**: Only `torch` is required for Hub loading [hubconf.py:3]()
- **Model Functions**: Direct imports of factory functions from the detoxify module [hubconf.py:1]()
- **No Package Installation**: Users can access models without installing the full detoxify package

### Hub Model Access Pattern

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Hub as "torch.hub"
    participant HC as "hubconf.py"
    participant Det as "detoxify module"
    participant Model as "Detoxify instance"
    
    User->>Hub: load('unitaryai/detoxify', 'toxic_bert')
    Hub->>HC: Import dependencies and functions
    HC->>Det: Import toxic_bert function
    Det->>Model: Create Detoxify('original')
    Model-->>User: Return configured instance
```

**Available Hub Models**:
- `toxic_bert` - Original BERT-based model
- `toxic_albert` - Lightweight ALBERT variant  
- `unbiased_toxic_roberta` - Bias-aware RoBERTa model
- `unbiased_albert` - Lightweight bias-aware model
- `multilingual_toxic_xlm_r` - Multilingual XLM-RoBERTa model

Sources: [hubconf.py:1-4]()

## Python Package Structure

The Python package provides the full Detoxify API through a structured import system defined in `detoxify/__init__.py`. This approach supports production deployments and advanced usage patterns.

### Package API Architecture

```mermaid
graph TD
    subgraph "Package Import Structure"
        PKG["import detoxify"]
        INIT["detoxify/__init__.py"]
    end
    
    subgraph "Public API Exports"
        CLS["Detoxify class"]
        FAC["Factory functions"]
        ALL["__all__ definition"]
    end
    
    subgraph "Detoxify Class"
        MAIN["Main Detoxify class"]
        METHODS["predict() methods"]
        MODELS["Model management"]
    end
    
    subgraph "Factory Functions"
        TB2["toxic_bert()"]
        TA2["toxic_albert()"]
        UTR2["unbiased_toxic_roberta()"] 
        UA2["unbiased_albert()"]
        MTX2["multilingual_toxic_xlm_r()"]
    end
    
    PKG --> INIT
    INIT --> CLS
    INIT --> FAC
    INIT --> ALL
    
    CLS --> MAIN
    MAIN --> METHODS
    MAIN --> MODELS
    
    FAC --> TB2
    FAC --> TA2
    FAC --> UTR2
    FAC --> UA2
    FAC --> MTX2
    
    TB2 --> MAIN
    TA2 --> MAIN
    UTR2 --> MAIN
    UA2 --> MAIN
    MTX2 --> MAIN
```

### Import System Design

The package implements a controlled export system through the `__all__` list, ensuring a clean public API:

```python
# Available through: from detoxify import Detoxify
# Available through: from detoxify import toxic_bert, unbiased_toxic_roberta, etc.
```

**Public API Components**:

| Component | Type | Purpose |
|-----------|------|---------|
| `Detoxify` | Class | Main interface for model loading and prediction |
| `toxic_bert` | Function | Factory for original BERT model |
| `toxic_albert` | Function | Factory for original ALBERT model |
| `unbiased_toxic_roberta` | Function | Factory for unbiased RoBERTa model |
| `unbiased_albert` | Function | Factory for unbiased ALBERT model |
| `multilingual_toxic_xlm_r` | Function | Factory for multilingual model |

The `__all__` list explicitly controls what symbols are exported when using `from detoxify import *`, preventing internal implementation details from being exposed [detoxify/__init__.py:10-17]().

Sources: [detoxify/__init__.py:1-18]()

## Integration Patterns

The distribution system supports multiple integration patterns that cater to different development and deployment scenarios.

### Direct Class Instantiation

```mermaid
graph LR
    subgraph "Direct Usage Pattern"
        IMPORT["from detoxify import Detoxify"]
        INST["model = Detoxify('original')"]
        PRED["model.predict('text')"]
    end
    
    IMPORT --> INST
    INST --> PRED
```

### Factory Function Pattern

```mermaid
graph LR
    subgraph "Factory Function Pattern"
        IMPORT2["from detoxify import toxic_bert"]
        CALL["model = toxic_bert()"]
        PRED2["model.predict('text')"]
    end
    
    IMPORT2 --> CALL
    CALL --> PRED2
```

### Hub Loading Pattern

```mermaid
graph LR
    subgraph "Hub Loading Pattern"
        LOAD["torch.hub.load('unitaryai/detoxify', 'toxic_bert')"]
        PRED3["model.predict('text')"]
    end
    
    LOAD --> PRED3
```

**Integration Benefits**:

- **Hub Integration**: Minimal dependencies, no package installation required
- **Package Installation**: Full feature access, local caching, offline usage
- **Factory Functions**: Simplified model selection, consistent interface
- **Direct Class Usage**: Maximum flexibility, custom configuration support

All integration patterns ultimately create `Detoxify` class instances with identical prediction interfaces, ensuring consistent behavior across different access methods.

Sources: [hubconf.py:1-4](), [detoxify/__init__.py:1-18]()

---


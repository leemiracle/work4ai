<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/KB2E · page 6 Migration Guide · fetched 2026-11-19 -->

# Migration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data.zip](data.zip)

</details>



This document provides comprehensive guidance for migrating from the deprecated KB2E repository to the actively maintained OpenKE package. It covers the deprecation status, component mapping between systems, and step-by-step migration instructions to ensure a smooth transition.

For information about the specific models and their implementations in the current KB2E system, see [Knowledge Graph Embedding Models](#2) and [Path-Enhanced Models (PTransE)](#3).

## Deprecation Status

The KB2E repository is officially deprecated and no longer maintained. The deprecation affects the entire THU-OpenSK ecosystem, which includes multiple related projects.

```mermaid
graph TD
    subgraph "Deprecated THU-OpenSK Ecosystem"
        A["KB2E Repository<br/>(This Project)"]
        B["OpenNE<br/>(Network Embedding)"]
        C["OpenNRE<br/>(Neural Relation Extraction)"]
        D["TensorFlow-Transx"]
        E["Fast-TransX"]
        F["JointNRE"]
    end
    
    subgraph "Active Replacement"
        G["New OpenKE Package<br/>github.com/thunlp/OpenKE"]
    end
    
    A -.->|"Migrate to"| G
    B -.->|"Migrate to"| G
    C -.->|"Related but separate"| G
    D -.->|"Migrate to"| G
    E -.->|"Migrate to"| G
    F -.->|"Related but separate"| G
    
    style A fill:#ffcccc,stroke:#333,stroke-dasharray: 5 5
    style B fill:#ffcccc,stroke:#333,stroke-dasharray: 5 5
    style C fill:#ffcccc,stroke:#333,stroke-dasharray: 5 5
    style D fill:#ffcccc,stroke:#333,stroke-dasharray: 5 5
    style E fill:#ffcccc,stroke:#333,stroke-dasharray: 5 5
    style F fill:#ffcccc,stroke:#333,stroke-dasharray: 5 5
    style G fill:#ccffcc,stroke:#333,stroke-width:2px
```

**Migration Timeline and Support**

| Status | Timeline | Support Level |
|--------|----------|---------------|
| Current KB2E | Deprecated | No new features, critical bugs only |
| Migration Period | Ongoing | Community support available |
| New OpenKE | Active | Full maintenance and development |

Sources: [README.md:11]()

## System Architecture Comparison

The migration involves transitioning from the distributed C++ makefile-based system to a unified Python-based framework with improved APIs and additional features.

### KB2E (Legacy) Architecture
```mermaid
graph TD
    subgraph "Legacy KB2E System"
        A["TransE/makefile"]
        B["TransH/makefile"]
        C["TransR/makefile"]
        D["CTransR/makefile"]
        E["PTransE/makefile"]
        F["cluster/makefile"]
        G["PCRA.py"]
    end
    
    subgraph "Build Outputs"
        H["Train_TransE"]
        I["Test_TransE"]
        J["Train_TransH"]
        K["Test_TransH"]
        L["Train_TransR"]
        M["Test_TransR"]
        N["generate"]
    end
    
    subgraph "Data Files"
        O["entity2id.txt"]
        P["relation2id.txt"]
        Q["train.txt"]
        R["test.txt"]
        S["confidence.txt"]
    end
    
    A --> H
    A --> I
    B --> J
    B --> K
    C --> L
    C --> M
    F --> N
    
    O --> H
    P --> H
    Q --> H
    R --> I
    G --> S
    S --> E
```

### New OpenKE Architecture
```mermaid
graph TD
    subgraph "New OpenKE System"
        A["openke.config"]
        B["openke.module.model"]
        C["openke.module.loss"]
        D["openke.module.strategy"]
        E["openke.data"]
    end
    
    subgraph "Unified Models"
        F["TransE"]
        G["TransH"]
        H["TransR"]
        I["TransD"]
        J["RotatE"]
        K["Complex"]
    end
    
    subgraph "Training Framework"
        L["Trainer"]
        M["Tester"]
        N["DataLoader"]
    end
    
    A --> L
    B --> F
    B --> G
    B --> H
    B --> I
    B --> J
    B --> K
    C --> L
    D --> L
    E --> N
    F --> L
    G --> L
    H --> L
    N --> L
    L --> M
```

Sources: [README.md:1-10]()

## Component Mapping

This table maps KB2E components to their OpenKE equivalents:

| KB2E Component | OpenKE Equivalent | Migration Notes |
|----------------|-------------------|-----------------|
| `Train_TransE.cpp` | `openke.module.model.TransE` | C++ to Python, unified API |
| `Train_TransH.cpp` | `openke.module.model.TransH` | C++ to Python, unified API |
| `Train_TransR.cpp` | `openke.module.model.TransR` | C++ to Python, unified API |
| `Train_CTransR.cpp` | Not directly available | Consider TransR with clustering |
| `Train_TransE_path.cpp` | Custom implementation needed | Path features require manual integration |
| `Test_*.cpp` | `openke.module.strategy.NegativeSampling` | Unified testing framework |
| `PCRA.py` | Custom preprocessing | Manual integration required |
| `cluster/generate.cpp` | Not directly available | Use external clustering tools |

### Data Format Migration

**KB2E Data Formats:**
- `entity2id.txt`: Tab-separated entity names and IDs
- `relation2id.txt`: Tab-separated relation names and IDs  
- `train.txt`: Space-separated triplets (head, tail, relation)
- `test.txt`: Space-separated triplets (head, tail, relation)

**OpenKE Data Formats:**
- Compatible with KB2E formats
- Additional support for JSON and other formats
- Automatic data validation and preprocessing

### Configuration Migration

**KB2E Configuration (Makefile parameters):**
```makefile
# Example from legacy system
CFLAGS = -pthread -O3 -march=native
dimension = 100
learning_rate = 0.001
```

**OpenKE Configuration (Python-based):**
```python
# Equivalent in new system
config = Config()
config.set_dimension(100)
config.set_learning_rate(0.001)
config.set_work_threads(8)
```

Sources: [README.md:1-10]()

## Migration Steps

### Step 1: Environment Setup

1. **Install OpenKE Package**
   ```bash
   pip install openke-pytorch
   # or
   git clone https://github.com/thunlp/OpenKE.git
   cd OpenKE
   pip install -e .
   ```

2. **Verify Installation**
   ```python
   import openke
   print(openke.__version__)
   ```

### Step 2: Data Migration

1. **Preserve Existing Data Formats**
   - KB2E data formats are compatible with OpenKE
   - No conversion required for basic triplet files
   - Maintain directory structure: `entity2id.txt`, `relation2id.txt`, `train.txt`, `test.txt`

2. **Handle Special Data Files**
   - `confidence.txt` from `PCRA.py`: Requires custom integration
   - Cluster files from `cluster/generate.cpp`: Use external tools
   - Path files: Manual preprocessing needed

### Step 3: Model Migration

**Basic Model Migration Example:**
```python
# Replace Train_TransE.cpp functionality
from openke.config import Config
from openke.module.model import TransE
from openke.module.loss import MarginLoss
from openke.module.strategy import NegativeSampling
from openke.data import TrainDataLoader

# Configuration
config = Config()
config.set_in_path("./benchmarks/FB15K/")
config.set_out_path("./checkpoint/")
config.set_dimension(100)
config.set_learning_rate(0.001)
config.set_margin(1.0)
config.set_batch_size(1000)
config.set_epochs(500)

# Model setup
config.set_model(TransE)
config.set_loss(MarginLoss)
config.set_strategy(NegativeSampling)

# Training
config.run()
```

### Step 4: Testing Migration

**Replace Test_*.cpp functionality:**
```python
from openke.config import Config
from openke.module.model import TransE
from openke.module.strategy import NegativeSampling
from openke.data import TestDataLoader

# Load trained model
config = Config()
config.set_in_path("./benchmarks/FB15K/")
config.set_model(TransE)
config.set_strategy(NegativeSampling)
config.set_dimension(100)

# Initialize and load checkpoint
config.import_variables("./checkpoint/TransE.ckpt")

# Run evaluation
config.test()
```

### Step 5: Custom Component Migration

**PTransE Migration Considerations:**
- Path-enhanced models require custom implementation
- Use `PCRA.py` output as additional features
- Integrate with OpenKE's extensible architecture

**Clustering Migration:**
- Replace `cluster/generate.cpp` with scikit-learn or similar
- Integrate clustering results into training pipeline
- Use OpenKE's flexible model architecture

Sources: [README.md:11]()

## Migration Checklist

### Pre-Migration Assessment
- [ ] Identify all KB2E components currently in use
- [ ] Document custom modifications and configurations
- [ ] Backup existing trained models and data
- [ ] Test OpenKE installation and compatibility

### Data Migration
- [ ] Verify data format compatibility
- [ ] Migrate training/testing datasets
- [ ] Handle special data files (confidence, paths, clusters)
- [ ] Validate data integrity in new system

### Model Migration
- [ ] Replace C++ training code with Python equivalents
- [ ] Migrate hyperparameters and configurations
- [ ] Test model training convergence
- [ ] Verify evaluation metrics consistency

### Custom Component Migration
- [ ] Identify custom modifications requiring manual porting
- [ ] Implement path-enhanced features if needed
- [ ] Replace clustering components with modern alternatives
- [ ] Test integrated system functionality

### Post-Migration Validation
- [ ] Compare results between old and new systems
- [ ] Performance benchmarking
- [ ] Documentation updates
- [ ] Team training on new system

## Common Migration Issues

### Issue 1: Performance Differences
**Problem:** Training speed differences between C++ and Python implementations
**Solution:** Use OpenKE's optimized PyTorch backend and GPU acceleration

### Issue 2: Custom Path Features
**Problem:** PTransE path-enhanced features not directly available
**Solution:** Implement custom feature extraction using OpenKE's extensible architecture

### Issue 3: Clustering Integration
**Problem:** `cluster/generate.cpp` functionality not available
**Solution:** Use modern clustering libraries (scikit-learn, PyTorch) and integrate results

### Issue 4: Hyperparameter Differences
**Problem:** Optimal hyperparameters may differ between systems
**Solution:** Re-tune hyperparameters using OpenKE's grid search capabilities

Sources: [README.md:11]()

## Support and Resources

### Migration Support
- **OpenKE Documentation:** Comprehensive guides and API references
- **Community Forums:** GitHub issues and discussions
- **Example Code:** Provided in OpenKE repository
- **Migration Scripts:** Community-contributed migration utilities

### Timeline Recommendations
- **Immediate:** Begin migration planning and testing
- **Short-term (1-3 months):** Complete basic model migration
- **Medium-term (3-6 months):** Migrate custom components
- **Long-term (6+ months):** Full deprecation of KB2E usage

### Fallback Options
- **Critical Issues:** Temporary continued use of KB2E with community support
- **Custom Features:** Gradual migration of complex custom components
- **Hybrid Approach:** Run both systems in parallel during transition

Sources: [README.md:1-13]()
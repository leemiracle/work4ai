<!-- source: DeepWiki mcp.deepwiki.com · repo snap-stanford/ogb · page 6 Utilities · fetched 2026-11-19 -->

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [examples/nodeproppred/mag/cluster_gcn.py](examples/nodeproppred/mag/cluster_gcn.py)
- [examples/nodeproppred/mag/graph_saint.py](examples/nodeproppred/mag/graph_saint.py)
- [examples/nodeproppred/mag/sampler.py](examples/nodeproppred/mag/sampler.py)
- [ogb/utils/mol.py](ogb/utils/mol.py)
- [ogb/utils/url.py](ogb/utils/url.py)
- [ogb/version.py](ogb/version.py)
- [setup.py](setup.py)

</details>



The Open Graph Benchmark (OGB) provides a set of utility functions that support its data handling, processing, and management operations. These utilities form the backbone of OGB's functionality, enabling efficient dataset downloading, graph processing, and molecular data handling.

This page provides an overview of the utility modules in OGB. For more detailed information about specific components, refer to the subpages:
- [URL & Download Utilities](#6.1)
- [Graph Processing Utilities](#6.2)
- [Molecule Processing Utilities](#6.3)

## Utility System Architecture

The utilities in OGB are organized into several modules that provide specialized functionality for different aspects of graph data handling.

```mermaid
flowchart TB
    utils["OGB Utilities"]
    url["URL & Download Utilities"]
    mol["Molecule Processing Utilities"]
    ver["Version Checking Utilities"]
    
    utils --> url
    utils --> mol
    utils --> ver
    
    subgraph "URL & Download"
        decide["decide_download()"]
        download["download_url()"]
        extract["extract_zip()"]
        makedirs["makedirs()"]
    end
    
    subgraph "Molecule Processing"
        smiles2graph["smiles2graph()"]
        reorder["ReorderCanonicalRankAtoms()"]
        atom_feat["atom_to_feature_vector()"]
        bond_feat["bond_to_feature_vector()"]
    end
    
    subgraph "Version Checking"
        version["__version__"]
        check["check()"]
    end
    
    url --> decide
    url --> download
    url --> extract
    url --> makedirs
    
    mol --> smiles2graph
    mol --> reorder
    mol --> atom_feat
    mol --> bond_feat
    
    ver --> version
    ver --> check
```

Sources: [ogb/utils/url.py:1-91](), [ogb/utils/mol.py:1-69](), [ogb/version.py:1-28]()

## URL and Download Utilities

The URL and download utilities provide functionality for retrieving datasets from remote sources. These utilities handle tasks such as creating directories, downloading files with progress indicators, and extracting compressed archives.

### Key Components

```mermaid
sequenceDiagram
    participant Dataset as "Dataset Loader"
    participant URL as "URL Utilities"
    participant FS as "File System"
    
    Dataset->>URL: decide_download(url)
    URL->>Dataset: confirmation
    
    alt Download confirmed
        Dataset->>URL: download_url(url, folder)
        URL->>URL: makedirs(folder)
        URL->>FS: Open file for writing
        loop Until download complete
            URL->>URL: Read chunk
            URL->>FS: Write chunk
            URL->>Dataset: Update progress
        end
        URL->>Dataset: Return file path
        
        Dataset->>URL: extract_zip(path, folder)
        URL->>FS: Extract archive
    end
```

Sources: [ogb/utils/url.py:1-91]()

### Key Functions

- `decide_download(url)`: Checks file size and prompts for confirmation before downloading large files (>1GB)
- `makedirs(path)`: Creates directories recursively, handling existing directories
- `download_url(url, folder, log=True)`: Downloads a file from a URL to a specified folder with progress tracking
- `extract_zip(path, folder, log=True)`: Extracts a ZIP archive to a specified folder

Sources: [ogb/utils/url.py:11-89]()

## Molecule Processing Utilities

The molecule processing utilities convert molecular representations (such as SMILES strings) into graph structures that can be used by graph neural networks. These utilities are essential for working with chemical and biological datasets in OGB.

### SMILES to Graph Conversion Flow

```mermaid
flowchart TD
    smiles["SMILES String"] --> mol["RDKit Molecule"]
    mol --> atoms["Process Atoms"]
    mol --> bonds["Process Bonds"]
    
    atoms --> atom_features["Extract Atom Features"]
    bonds --> edge_index["Build Edge Index"]
    bonds --> edge_features["Extract Bond Features"]
    
    atom_features --> graph["Graph Dictionary"]
    edge_index --> graph
    edge_features --> graph
    
    subgraph "Return Values"
        graph --> node_feat["node_feat: Atom Features"]
        graph --> edge_index2["edge_index: Connectivity"]
        graph --> edge_feat["edge_feat: Bond Features"]
        graph --> num_nodes["num_nodes: Number of Atoms"]
    end
```

Sources: [ogb/utils/mol.py:12-63]()

### Key Functions

- `ReorderCanonicalRankAtoms(mol)`: Reorders atoms in a molecule based on canonical ranking
- `smiles2graph(smiles_string, removeHs=True, reorder_atoms=False)`: Converts a SMILES string to a graph dictionary containing:
  - `node_feat`: Node feature matrix with atom features
  - `edge_index`: Edge connectivity in COO format
  - `edge_feat`: Edge feature matrix with bond features
  - `num_nodes`: Number of nodes in the graph

The function uses `atom_to_feature_vector` and `bond_to_feature_vector` from the features module to convert chemical properties into feature vectors.

Sources: [ogb/utils/mol.py:7-63]()

## Version Utilities

OGB includes a version checking system that helps users stay up-to-date with the latest releases. This lightweight utility runs in a background thread to avoid interrupting the normal workflow.

### Version Checking Flow

```mermaid
flowchart LR
    import["Import OGB"] --> init["Initialize Version Module"]
    init --> thread["Create Background Thread"]
    thread --> check["check()"]
    check --> compare["Compare Current vs Latest Version"]
    
    compare -->|"If outdated"| warn["Log Warning Message"]
    compare -->|"If up-to-date or error"| silent["No Action"]
```

Sources: [ogb/version.py:1-28]()

### Implementation Details

The version checking utility:
- Stores the current version in `__version__` variable
- Uses the `outdated` package to check if the installed version is outdated
- Runs the check in a separate thread to avoid blocking the main execution
- Logs a warning message if an update is available

The version checking happens automatically when OGB is imported, running in the background to avoid impacting performance.

Sources: [ogb/version.py:5-27]()

## Integration with OGB Components

The utilities form the foundation upon which other OGB components are built. They are integrated throughout the system to support data loading, processing, and evaluation.

```mermaid
flowchart TD
    utils["OGB Utilities"]
    
    subgraph "Core OGB Components"
        datasets["Dataset System"]
        evaluators["Evaluation System"]
        examples["Example Models"]
    end
    
    utils -->|"Download & Extract"| datasets
    utils -->|"Molecular Processing"| datasets
    utils -->|"Graph Conversion"| datasets
    utils -->|"Ensure Compatibility"| evaluators
    utils -->|"Support Model Building"| examples
    
    datasets --> nodedata["Node Property\nPrediction Datasets"]
    datasets --> linkdata["Link Property\nPrediction Datasets"]
    datasets --> graphdata["Graph Property\nPrediction Datasets"]
    datasets --> lscdata["Large Scale\nChallenge Datasets"]
```

Sources: [README.md:10-32](), [setup.py:20-51]()

## Packages and Dependencies

The utilities depend on several external packages for their functionality:

| Package | Purpose | Used By |
|---------|---------|---------|
| `urllib` | URL handling and file downloading | URL Utilities |
| `tqdm` | Progress bar visualization | URL Utilities |
| `rdkit` | Molecular manipulation and processing | Molecule Utilities |
| `numpy` | Numerical operations and array handling | Molecule Utilities |
| `outdated` | Version comparison | Version Utilities |

These dependencies are automatically installed when OGB is installed through pip.

Sources: [setup.py:29-38](), [ogb/utils/url.py:1-7](), [ogb/utils/mol.py:1-4](), [ogb/version.py:7-11]()

## Usage Examples

The utility functions are primarily used internally by OGB components but can also be used directly in user code. Here are some common usage patterns:

### URL Utilities in Data Loading

The URL utilities are used by dataset classes to download and extract dataset files. This typically happens behind the scenes when a dataset is first instantiated:

```python
from ogb.graphproppred import PygGraphPropPredDataset

# This will use the URL utilities to download the dataset if needed
dataset = PygGraphPropPredDataset(name='ogbg-molhiv')
```

### Molecule Processing in Custom Applications

The molecule utilities can be used directly to process SMILES strings in custom applications:

```python
from ogb.utils.mol import smiles2graph

# Convert a SMILES string to a graph dictionary
graph = smiles2graph('CC(=O)OC1=CC=CC=C1C(=O)O')
print(graph['num_nodes'])  # Number of atoms
```

Sources: [README.md:71-84](), [ogb/utils/mol.py:66-68]()

---


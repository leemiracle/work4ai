<!-- source: DeepWiki mcp.deepwiki.com · repo harskish/ganspace · page 5 Examples and Tutorials · fetched 2026-11-28 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/Ganspace_colab.ipynb](notebooks/Ganspace_colab.ipynb)
- [notebooks/figure_teaser.ipynb](notebooks/figure_teaser.ipynb)

</details>



This section provides practical examples and step-by-step tutorials for using GANSpace to discover and manipulate interpretable directions in GAN latent spaces. The examples demonstrate real-world workflows for image editing, visualization, and analysis using different GAN architectures.

The tutorials cover hands-on usage scenarios from basic image manipulation to advanced multi-step editing sequences. For interactive notebook walkthroughs, see [Interactive Notebooks](#5.1). For cloud-based experimentation, see [Google Colab Tutorial](#5.2).

## Available Example Types

GANSpace provides several categories of examples that demonstrate different aspects of the system:

| Example Type | Purpose | Key Files |
|--------------|---------|-----------|
| Teaser Figures | Multi-step editing sequences for research demonstrations | `notebooks/figure_teaser.ipynb` |
| Interactive Demos | Real-time manipulation with visual feedback | Colab notebooks |
| Visualization Scripts | Batch processing and analysis workflows | Command-line tools |
| Research Workflows | Advanced analysis and component discovery | Various notebooks |

## Example Workflow Process

The typical GANSpace example workflow follows a consistent pattern of model setup, component loading, and iterative editing:

### Example Processing Pipeline

```mermaid
flowchart TD
    Start["User Starts Example"] --> Setup["setup_model()"]
    Setup --> ModelConfig["Configure Model Parameters"]
    ModelConfig --> LoadCache["Load PCA Components"]
    
    LoadCache --> EditLoop["Edit Sequence Loop"]
    EditLoop --> ApplyEdit["perform_edit()"]
    ApplyEdit --> CalcCoord["Calculate w_coord Position"]
    CalcCoord --> ModifyLatent["Modify Latent Vector"]
    ModifyLatent --> Generate["model.sample_np()"]
    Generate --> Visualize["Display/Save Results"]
    
    Visualize --> MoreEdits{"More Edits?"}
    MoreEdits -->|Yes| EditLoop
    MoreEdits -->|No| Complete["Complete Sequence"]
    
    subgraph "Core Components"
        PCAData["lat_comp, lat_mean, lat_std"]
        ModelWrapper["BaseModel Interface"]
        ConfigSystem["Config Parameters"]
    end
    
    LoadCache --> PCAData
    Setup --> ModelWrapper
    Setup --> ConfigSystem
```

**Sources:** [notebooks/figure_teaser.ipynb:34-49](), [notebooks/figure_teaser.ipynb:57-106]()

## Notebook Structure and Key Functions

GANSpace examples are built around a common set of utility functions and data structures that abstract the complexity of latent space manipulation:

### Core Example Functions

```mermaid
graph TB
    subgraph "Example Initialization"
        NotebookInit["notebook_init.*"]
        SetupModel["setup_model()"]
        ConfigCreation["Config() instantiation"]
    end
    
    subgraph "PCA Component Management"
        GetCompute["get_or_compute()"]
        CacheLoad["np.load() from cache"]
        ComponentData["lat_comp, lat_mean, lat_std"]
    end
    
    subgraph "Edit Operations"
        PerformEdit["perform_edit()"]
        CalcPosition["w_coord calculation"]
        ApplyDelta["delta offset application"]
        SampleModel["model.sample_np()"]
    end
    
    subgraph "Visualization & Output"
        ImageStrip["np.hstack() strip creation"]
        PlotShow["plt.imshow() display"]
        SaveImages["Image.fromarray().save()"]
    end
    
    NotebookInit --> SetupModel
    SetupModel --> ConfigCreation
    ConfigCreation --> GetCompute
    GetCompute --> CacheLoad
    CacheLoad --> ComponentData
    
    ComponentData --> PerformEdit
    PerformEdit --> CalcPosition
    CalcPosition --> ApplyDelta
    ApplyDelta --> SampleModel
    SampleModel --> ImageStrip
    ImageStrip --> PlotShow
    SampleModel --> SaveImages
```

**Sources:** [notebooks/figure_teaser.ipynb:34-49](), [notebooks/figure_teaser.ipynb:57-106]()

## Common Usage Patterns

### Model Setup Pattern

The standard model setup pattern used across examples involves three key steps:

1. **Model Instantiation**: Using `get_instrumented_model()` to create a wrapped model instance
2. **Configuration Creation**: Setting up `Config` objects with component count, sample size, and layer specifications  
3. **Component Loading**: Retrieving cached PCA components via `get_or_compute()`

**Sources:** [notebooks/figure_teaser.ipynb:34-49]()

### Edit Configuration Pattern

Examples define edit configurations as structured data that specify:

- **Component Index**: Which principal component to manipulate (`idx`)
- **Layer Range**: Start and end layers for the edit (`start`, `end`) 
- **Strength**: Magnitude of the modification (`strength`)
- **Direction**: Whether to invert the natural direction (`invert`)

**Sources:** [notebooks/figure_teaser.ipynb:114-179]()

### Sequential Editing Pattern

Multi-step editing follows a consistent pattern:

1. **Baseline Generation**: Create initial image from seed
2. **Coordinate Calculation**: Determine current position along component axis
3. **Target Calculation**: Compute desired offset based on strength and direction
4. **Latent Modification**: Apply delta to specified layer range
5. **Result Generation**: Sample modified latent vector

**Sources:** [notebooks/figure_teaser.ipynb:57-106]()

## Example Categories by Model Type

GANSpace examples are organized around different GAN architectures, each with specific configuration patterns:

| Model Family | Configuration Keys | Example Edits | Layer Strategy |
|--------------|-------------------|---------------|----------------|
| StyleGAN2 FFHQ | `'StyleGAN2', 'ffhq', 'style'` | Face attributes, expressions | W space editing |
| StyleGAN2 Cars | `'StyleGAN2', 'car', 'style'` | Color, orientation, scene | W space editing |
| BigGAN-512 | `'BigGAN-512', 'husky', 'generator.gen_z'` | Pose, zoom, background | Z space editing |

**Sources:** [notebooks/figure_teaser.ipynb:188-196](), [notebooks/figure_teaser.ipynb:205-213](), [notebooks/figure_teaser.ipynb:221-229]()

The examples demonstrate GANSpace's capability to discover meaningful semantic directions across different architectures and domains, providing a foundation for both research applications and practical image editing workflows.

---


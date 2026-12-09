<!-- source: DeepWiki mcp.deepwiki.com · repo decoderesearch/saelens · page 9 Pretrained SAE Directory · fetched 2026-11-28 -->

# Pretrained SAE Directory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/saetable.css](docs/assets/saetable.css)
- [docs/assets/saetable.js](docs/assets/saetable.js)
- [docs/generate_sae_table.py](docs/generate_sae_table.py)
- [mkdocs.yml](mkdocs.yml)
- [sae_lens/pretrained_saes.yaml](sae_lens/pretrained_saes.yaml)

</details>



The Pretrained SAE Directory is SAE Lens's centralized registry of publicly available Sparse Autoencoders. This directory provides a standardized way to discover, document, and load pretrained SAEs across different model families and research releases. The directory is maintained as a structured YAML file that powers both programmatic SAE loading and auto-generated documentation pages.

For instructions on how to load SAEs using this directory, see [Loading from Directory](#9.1). For information about specialized loading functions for specific SAE families, see [Model-Specific Loaders](#9.2). To learn how to contribute your trained SAEs to this directory, see [Uploading Your SAEs](#9.3). For basic SAE loading examples, see [Loading Pretrained SAEs](#2.2).

## Directory Structure

The pretrained SAE directory is stored in [sae_lens/pretrained_saes.yaml:1-end]() and follows a hierarchical structure organized by release, with each release containing multiple SAE variants.

```mermaid
graph TB
    YAML["pretrained_saes.yaml"]
    Release1["Release Entry<br/>(e.g., 'gemma-scope-2-4b-pt-transcoders')"]
    Release2["Release Entry<br/>(e.g., 'gpt2-small-hook-z-kk')"]
    
    Metadata["Release Metadata"]
    Model["model: string<br/>(HF model ID)"]
    RepoID["repo_id: string<br/>(HF repo with SAEs)"]
    ConvFunc["conversion_func: string<br/>(optional loader)"]
    Links["links: dict<br/>(optional URLs)"]
    
    SAEList["saes: list"]
    SAE1["SAE Entry 1"]
    SAE2["SAE Entry 2"]
    SAE3["SAE Entry N"]
    
    SAEID["id: string<br/>(unique identifier)"]
    SAEPath["path: string<br/>(path in repo)"]
    SAEL0["l0: number<br/>(sparsity metric)"]
    SAENeuronpedia["neuronpedia: string<br/>(optional dashboard ID)"]
    
    YAML --> Release1
    YAML --> Release2
    
    Release1 --> Metadata
    Release1 --> SAEList
    
    Metadata --> Model
    Metadata --> RepoID
    Metadata --> ConvFunc
    Metadata --> Links
    
    SAEList --> SAE1
    SAEList --> SAE2
    SAEList --> SAE3
    
    SAE1 --> SAEID
    SAE1 --> SAEPath
    SAE1 --> SAEL0
    SAE1 --> SAENeuronpedia
```

**Sources:** [sae_lens/pretrained_saes.yaml:1-1000]()

### Release Entry Structure

Each release in the YAML file represents a collection of SAEs trained together, typically from a single research project or paper. A release entry contains:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `model` | string | Yes | HuggingFace model identifier (e.g., `google/gemma-3-4b-pt`) |
| `repo_id` | string | Yes | HuggingFace repository containing the SAE weights |
| `conversion_func` | string | No | Name of specialized loader function (e.g., `gemma_3`) |
| `links` | dict | No | Additional URLs (papers, documentation, etc.) |
| `saes` | list | Yes | List of individual SAE configurations |

**Example release structure:**

```yaml
gemma-scope-2-4b-pt-transcoders:
  conversion_func: gemma_3
  model: google/gemma-3-4b-pt
  repo_id: google/gemma-scope-2-4b-pt
  links:
    paper: https://arxiv.org/abs/2408.05147
  saes:
    - id: layer_0_width_16k_l0_big
      path: transcoder_all/layer_0_width_16k_l0_big
      l0: 60
      neuronpedia: gemma-scope-2-4b-pt-transcoders/0-transcoder
```

**Sources:** [sae_lens/pretrained_saes.yaml:1-30]()

### SAE Entry Structure

Each SAE entry within a release describes a single trained autoencoder:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | string | Yes | Unique identifier within the release |
| `path` | string | Yes | Subdirectory path in the HuggingFace repo |
| `l0` | number | Yes | Average L0 sparsity (number of active features) |
| `neuronpedia` | string | No | Neuronpedia dashboard ID for feature visualization |

The `id` field serves as the key for programmatic loading via `SAE.from_pretrained(release, sae_id)`. The `path` field specifies where the SAE weights are stored within the HuggingFace repository.

**Sources:** [sae_lens/pretrained_saes.yaml:6-28]()

## Documentation Generation System

The directory powers an auto-generated documentation site that makes SAEs discoverable through a web interface. The generation system transforms the YAML file into interactive Markdown pages.

```mermaid
graph LR
    YAML["pretrained_saes.yaml"]
    GenScript["generate_sae_table.py"]
    Cache["Config Cache<br/>(.sae_config_cache/)"]
    HFHub["HuggingFace Hub"]
    
    Index["index.md<br/>(models list)"]
    ModelPage["model_name.md<br/>(SAE tables)"]
    
    JS["saetable.js"]
    CSS["saetable.css"]
    
    MkDocs["MkDocs Build"]
    Site["Documentation Site"]
    
    YAML --> GenScript
    GenScript --> HFHub
    HFHub --> Cache
    Cache --> GenScript
    GenScript --> Index
    GenScript --> ModelPage
    
    Index --> MkDocs
    ModelPage --> MkDocs
    JS --> MkDocs
    CSS --> MkDocs
    
    MkDocs --> Site
```

**Sources:** [docs/generate_sae_table.py:1-254](), [mkdocs.yml:76-77]()

### Generation Process

The [docs/generate_sae_table.py:213-253]() script orchestrates the documentation generation:

```mermaid
graph TB
    Start["Load pretrained_saes.yaml"]
    Group["Group releases by model"]
    
    ParallelFetch["Parallel: Load SAE configs<br/>from HuggingFace"]
    CacheCheck["Check local cache"]
    FetchHF["Fetch from HF Hub"]
    SaveCache["Save to cache"]
    
    BuildTable["Build Markdown table<br/>with SAE metadata"]
    AddModal["Add interactive modal HTML"]
    
    WriteModel["Write model page<br/>(e.g., google_gemma-3-4b-pt.md)"]
    WriteIndex["Write index page<br/>(models list)"]
    
    Start --> Group
    Group --> ParallelFetch
    ParallelFetch --> CacheCheck
    CacheCheck -->|Cache miss| FetchHF
    CacheCheck -->|Cache hit| BuildTable
    FetchHF --> SaveCache
    SaveCache --> BuildTable
    BuildTable --> AddModal
    AddModal --> WriteModel
    WriteModel --> WriteIndex
```

**Sources:** [docs/generate_sae_table.py:213-253]()

### Configuration Caching

To speed up documentation builds, SAE configurations are cached locally. The caching system is implemented in [docs/generate_sae_table.py:49-74]():

- **Cache location**: `docs/.sae_config_cache/` (configurable via `SAE_CONFIG_CACHE_DIR`)
- **Cache structure**: `{release}/{sae_id}.json`
- **Cache key**: Release name + SAE ID
- **Cache data**: Full SAEConfig dictionary from HuggingFace

The parallel fetching system uses a `ThreadPoolExecutor` with `MAX_WORKERS=4` to load multiple configurations simultaneously [docs/generate_sae_table.py:20](), [docs/generate_sae_table.py:137-150]().

**Sources:** [docs/generate_sae_table.py:30-33](), [docs/generate_sae_table.py:49-74]()

### Generated Documentation Structure

The generation script creates the following output structure:

```
docs/pretrained_saes/
├── index.md              # Model listing with SAE counts
├── google_gemma-3-4b-pt.md
├── openai_gpt2-small.md
├── meta-llama_llama-2-7b.md
└── ...                   # One file per model
```

Each model page contains:
- Model metadata and HuggingFace repository links
- Tables listing all SAEs for that model across releases
- Interactive "Load this SAE" buttons that show code snippets
- Neuronpedia dashboard links (when available)

**Sources:** [docs/generate_sae_table.py:77-87](), [docs/generate_sae_table.py:173-187]()

## Interactive Features

The documentation pages include interactive elements for easy SAE loading. These are implemented using custom JavaScript and CSS.

### Code Modal System

When users click "Load this SAE" on any SAE entry, a modal appears with ready-to-use Python code:

```mermaid
graph LR
    UserClick["User clicks<br/>'Load this SAE'"]
    ShowModal["SaeTable.showCode()<br/>called"]
    PopulateCode["Populate modal with:<br/>release + sae_id"]
    Display["Display modal overlay"]
    
    CopyButton["User clicks<br/>'Copy Code'"]
    CopyToClipboard["Copy to clipboard"]
    ShowFeedback["Show 'Copied!' feedback"]
    
    UserClick --> ShowModal
    ShowModal --> PopulateCode
    PopulateCode --> Display
    Display --> CopyButton
    CopyButton --> CopyToClipboard
    CopyToClipboard --> ShowFeedback
```

The JavaScript implementation [docs/assets/saetable.js:1-56]() provides:

- `SaeTable.showCode(release, saeId)`: Displays modal with loading code
- `SaeTable.copyCode()`: Copies code to clipboard
- `SaeTable.closeCode()`: Closes modal
- `SaeTable.selectCode(element)`: Selects code text for easy copying

The modal HTML template is injected into each page [docs/generate_sae_table.py:36-46]() and styled with [docs/assets/saetable.css:1-64]().

**Sources:** [docs/assets/saetable.js:1-56](), [docs/assets/saetable.css:1-64](), [docs/generate_sae_table.py:36-46]()

### Table Generation

SAE metadata is displayed in Markdown tables with custom styling. The table generation process [docs/generate_sae_table.py:160-168]() includes:

1. Filter to included configuration fields: `id`, `neuronpedia`, `hook_name`, `d_sae`, `normalize_activations` [docs/generate_sae_table.py:22-28]()
2. Style the `id` column with interactive HTML [docs/generate_sae_table.py:163-165]()
3. Convert to Markdown table format using pandas

Example generated table structure:

```markdown
| id | neuronpedia | hook_name | d_sae | normalize_activations |
|----|-------------|-----------|-------|----------------------|
| <div>layer_0_width_16k</div><a onclick="SaeTable.showCode(...)">Load this SAE</a> | gemma-scope/0 | blocks.0.hook_resid_pre | 16384 | true |
```

**Sources:** [docs/generate_sae_table.py:22-28](), [docs/generate_sae_table.py:160-168]()

## Directory Organization Patterns

SAE releases in the directory follow common naming and organization patterns:

### Model Family Releases

Releases are typically organized by model and layer coverage:

- **Full coverage**: All layers (e.g., `gemma-scope-2-4b-pt-transcoders-all` with layers 0-33)
- **Selective coverage**: Specific layers of interest (e.g., `gemma-scope-2-4b-pt-transcoders` with layers 9, 17, 22, 29)
- **Single layer**: Deep analysis of one layer (e.g., `gpt2-small-hook-z-layer-8`)

### Width and Sparsity Variants

Most releases include multiple SAE widths and sparsity targets:

| Variant Pattern | Description | Example |
|-----------------|-------------|---------|
| `width_{N}k` | Dictionary size | `width_16k`, `width_65k`, `width_262k` |
| `l0_small` | Low sparsity | L0 ≈ 10-20 active features |
| `l0_medium` | Medium sparsity | L0 ≈ 50-60 active features |
| `l0_big` | High sparsity | L0 ≈ 100-150 active features |
| `_affine` | With affine transforms | Includes bias/normalization |

**Sources:** [sae_lens/pretrained_saes.yaml:6-100]()

### Architecture Variants

The directory includes different SAE architectures:

- **Standard SAEs**: Basic encoder-decoder (most common)
- **Transcoders**: Map between layers [sae_lens/pretrained_saes.yaml:1-821]()
- **Gated SAEs**: Separate gating mechanism
- **TopK SAEs**: Fixed sparsity per sample
- **JumpReLU SAEs**: Learned threshold activation

The `conversion_func` field specifies which specialized loader to use for non-standard architectures [sae_lens/pretrained_saes.yaml:2]().

**Sources:** [sae_lens/pretrained_saes.yaml:1-1000]()

## Integration with Loading System

The directory integrates with SAE Lens's loading infrastructure to enable seamless SAE instantiation:

```mermaid
graph TB
    UserCode["sae = SAE.from_pretrained(release, sae_id)"]
    
    LookupYAML["Look up release in<br/>pretrained_saes.yaml"]
    GetMetadata["Extract: repo_id, path,<br/>conversion_func"]
    
    CheckConvFunc{"Has conversion_func?"}
    UseStandard["Use standard loader:<br/>load_sae_config_from_huggingface()"]
    UseCustom["Use custom loader:<br/>e.g., gemma_3()"]
    
    FetchHF["Fetch config + weights<br/>from HuggingFace"]
    BuildSAE["Instantiate SAE<br/>from config"]
    LoadWeights["Load pretrained weights"]
    
    Return["Return SAE instance"]
    
    UserCode --> LookupYAML
    LookupYAML --> GetMetadata
    GetMetadata --> CheckConvFunc
    CheckConvFunc -->|No| UseStandard
    CheckConvFunc -->|Yes| UseCustom
    UseStandard --> FetchHF
    UseCustom --> FetchHF
    FetchHF --> BuildSAE
    BuildSAE --> LoadWeights
    LoadWeights --> Return
```

**Sources:** [docs/generate_sae_table.py:16-18](), [docs/generate_sae_table.py:67-74]()

## MkDocs Integration

The documentation generation is integrated into the MkDocs build process through hooks [mkdocs.yml:76-77]():

```yaml
hooks:
  - docs/generate_sae_table.py
```

The hook system [docs/generate_sae_table.py:89-92]() runs `generate_sae_table()` during the `on_pre_build` phase, ensuring documentation is regenerated whenever the site is built.

Additional integration includes:
- Custom JavaScript assets [mkdocs.yml:40-44]()
- Custom CSS assets [mkdocs.yml:46-47]()
- Navigation entry [mkdocs.yml:57]()
- Redirects for backward compatibility [mkdocs.yml:68-70]()

**Sources:** [mkdocs.yml:40-77](), [docs/generate_sae_table.py:89-116]()

## Directory Statistics and Coverage

The index page [docs/generate_sae_table.py:190-210]() displays aggregate statistics:

- **Total models**: Number of unique model families covered
- **Total releases**: Number of distinct SAE collections
- **Total SAEs**: Sum of all individual SAE variants

These statistics are computed during generation [docs/generate_sae_table.py:229-241]() and displayed in a summary table linking to each model's detailed page.

**Sources:** [docs/generate_sae_table.py:190-241]()

---


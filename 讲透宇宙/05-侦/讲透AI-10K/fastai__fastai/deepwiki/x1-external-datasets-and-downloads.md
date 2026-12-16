<!-- source: DeepWiki mcp.deepwiki.com · repo fastai/fastai · extra page External Datasets and Downloads · fetched 2026-11-19 -->

# External Datasets and Downloads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [download_checks.py](download_checks.py)
- [fastai/data/download_checks.py](fastai/data/download_checks.py)
- [fastai/data/external.py](fastai/data/external.py)
- [nbs/04_data.external.ipynb](nbs/04_data.external.ipynb)

</details>



## Purpose and Scope
This page documents the external dataset and model download infrastructure in fastai (`fastai.data.external`), which provides standardized URL constants, local configuration path resolution, automatic downloading, extraction routines via `fastdownload`, and integrity checking utilities [nbs/04_data.external.ipynb:54-56](), [fastai/data/external.py:1-3]().

---

## Configuration and Path Management
The fastai library manages local storage directories for datasets, archives, temporary storage, and pretrained models through a centralized configuration helper [fastai/data/external.py:17-21]().

- `fastai_cfg()`: An `lru_cache`-decorated function that returns a `Config` instance [fastai/data/external.py:17-21](). It checks the `FASTAI_HOME` environment variable (defaulting to `~/.fastai`) and initializes subdirectories for `data`, `archive`, `storage` (tmp), and `model` [fastai/data/external.py:20-21]().
- `fastai_path(folder: str)`: Resolves a given folder name against the root configuration path obtained via `fastai_cfg()` [fastai/data/external.py:24-26]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    env["os.getenv('FASTAI_HOME')"] -->|Fallback to ~/.fastai| cfg["fastai_cfg()"]
    cfg -->|Config(root, 'config.ini')| sub["Subdirectories: data, archive, tmp, models"]
    sub -->|fastai_path(folder)| path["Path Object Resolved"]
```
*Figure 1: Configuration Resolution Flow from Environment Variables to Path Objects.*

Sources: `fastai/data/external.py:17-26]()`

---

## The `URLs` Registry Class
The `URLs` class acts as a global repository of dataset endpoints and pretrained model weights [fastai/data/external.py:29-117](). It defines base storage endpoints on S3, Google Cloud, and local environments, exposing category-specific constant strings [fastai/data/external.py:31-42]().

### Categories of URLs
- **Main & Sample Datasets**: `ADULT_SAMPLE`, `CIFAR`, `IMDB`, `IMAGENETTE`, `IMAGEWOOF`, `MNIST_SAMPLE`, etc. [fastai/data/external.py:45-68]()
- **Kaggle Competitions**: `DOGS` (Dogs vs Cats) [fastai/data/external.py:70-71]()
- **Image Classification**: `CALTECH_101`, `CARS`, `CIFAR_100`, `CUB_200_2011`, `FLOWERS`, `FOOD`, `MNIST`, `PETS` [fastai/data/external.py:73-81]()
- **NLP Datasets**: `AG_NEWS`, `AMAZON_REVIEWS`, `DBPEDIA`, `WIKITEXT`, `IMDB`, etc. [fastai/data/external.py:83-94]()
- **Image Localization & Audio**: `CAMVID`, `BIWI_HEAD_POSE`, `PASCAL_2007`, `MACAQUES` [fastai/data/external.py:96-106]()
- **Medical Imaging**: `SIIM_SMALL`, `TCGA_SMALL` [fastai/data/external.py:108-111]()
- **Pretrained Models**: `OPENAI_TRANSFORMER`, `WT103_FWD`, `WT103_BWD` [fastai/data/external.py:113-116]()

The `URLs.path()` class method determines the local destination path for a given URL based on its content type (`c_key`) [fastai/data/external.py:118-126]().

Sources: `fastai/data/external.py:29-126]()`

---

## Download and Extraction (`untar_data`)
The primary entry point for acquiring datasets and model weights is `untar_data` [fastai/data/external.py:129-145](). It wraps `FastDownload.get` to handle downloading, caching, archive verification, and extraction [fastai/data/external.py:137-145]().

### Parameters of `untar_data`
- `url`: The target dataset or model URL string [fastai/data/external.py:130]().
- `archive`: Optional override path for storing compressed archives [fastai/data/external.py:131]().
- `data`: Optional override path for extracting data [fastai/data/external.py:132]().
- `c_key`: The target `Config` key where files are extracted (default: `'data'`) [fastai/data/external.py:133]().
- `force_download`: Boolean flag to force re-downloading even if a local copy exists (default: `False`) [fastai/data/external.py:134]().
- `base`: Base directory configuration for `FastDownload` [fastai/data/external.py:135]().

```mermaid
graph TD
    subnlp["Natural Language Space: User Request"]
    code["untar_data(URLs.PETS)"] -->|Calls| fdown["FastDownload.get(url)"]
    fdown -->|Checks| cache["Local Archive Cache"]
    cache -->|Miss| net["Download from S3 / Cloud"]
    cache -->|Hit| verify["Validate Size & Checksum"]
    net --> verify
    verify -->|Extracts| dest["Extract to Config data Path"]
    dest -->|Returns| ret["Path to Extracted Files"]
```
*Figure 2: Execution Data Flow from User Request to Extracted Dataset Path.*

Sources: `fastai/data/external.py:129-145]()`

---

## Download Validation and Integrity Checks
Integrity validation files such as `fastai/data/download_checks.py` maintain expected file sizes and MD5 checksums for remote archives [fastai/data/download_checks.py:1-84](). During download operations, `FastDownload` utilizes these records to verify payload completeness and prevent corruption [fastai/data/external.py:129-145](), [fastai/data/download_checks.py:1-84]().

Sources: `fastai/data/download_checks.py:1-84]()`

---

## Notebook Utilities
The module includes helper utilities for scanning and prefetching datasets referenced within Jupyter notebooks:

- `nb_urls(cells)`: Inspects code cells to extract dataset constant names matching `URLs.[A-Z_0-9]+` via regular expressions [fastai/data/external.py:148-154]().
- `prefetch_data(cells)`: Iterates over datasets identified in notebook cells and triggers pre-fetching [fastai/data/external.py:157-167]().

Sources: `fastai/data/external.py:148-168]()`

---


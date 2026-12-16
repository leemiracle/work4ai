<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/RedPajama-Data · extra page Other Downloaders · fetched 2026-12-02 -->

# Other Downloaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/artifacts/downloaders/ccnet_downloader.py](app/src/artifacts/downloaders/ccnet_downloader.py)
- [app/src/prep_artifacts.py](app/src/prep_artifacts.py)

</details>



This document describes the three "secondary" downloaders in the RedPajama-Data artifact preparation pipeline: WikipediaDownloader, OpenWebTextDownloader, and BooksDownloader. These components work alongside the CCNetDownloader (documented in [CCNet Downloader](#2.1.1)) to collect and process data from various sources.

## Overview

Unlike the complex CCNetDownloader, these downloaders follow a simpler architecture but share a common interface pattern. They are responsible for downloading, processing, and preparing data from Wikipedia, OpenWebText, and Books sources in a format suitable for further processing in the pipeline.

```mermaid
classDiagram
    class Downloader {
        +String dataset_name
        +run(logger)
        +filepath
    }
    
    class WikipediaDownloader {
        +String dataset_name = "wikipedia"
        +run(logger)
        +filepath
    }
    
    class OpenWebTextDownloader {
        +String dataset_name = "openwebtext"
        +run(logger)
        +filepath
    }
    
    class BooksDownloader {
        +String dataset_name = "books"
        +run(logger)
        +filepath
    }
    
    Downloader <|-- WikipediaDownloader
    Downloader <|-- OpenWebTextDownloader
    Downloader <|-- BooksDownloader
```

Sources: [app/src/prep_artifacts.py:7-12](), [app/src/prep_artifacts.py:119-143]()

## Common Interface

All downloaders in the RedPajama-Data system follow a consistent interface pattern with these key elements:

1. A `dataset_name` attribute that identifies the source
2. A `run(logger)` method that performs the download and processing
3. A `filepath` property that returns the path to the output file

This uniform interface allows the main preparation script to handle each downloader in a consistent manner, as seen when computing hash distributions.

```mermaid
flowchart TD
    subgraph "Main Preparation Pipeline"
        A["prep_artifacts.py"]
        HD["HashDist"]
        FT["FastTextTrainer"]
    end
    
    subgraph "Downloaders"
        WD["WikipediaDownloader"]
        OWT["OpenWebTextDownloader"]
        BD["BooksDownloader"]
    end
    
    A --> |"creates and runs"|WD
    A --> |"creates and runs"|OWT
    A --> |"creates and runs"|BD
    
    WD --> |"filepath"|HD
    OWT --> |"filepath"|HD
    BD --> |"filepath"|HD
    
    WD --> |"filepath"|FT
    OWT --> |"filepath (en only)"|FT
    BD --> |"filepath (en only)"|FT
```

Sources: [app/src/prep_artifacts.py:154-161]()

## Downloader Implementations

### Wikipedia Downloader

The WikipediaDownloader is initialized with language-specific parameters and downloads Wikipedia data. It's used for all languages in the pipeline.

**Parameters:**
- `lang`: Target language code
- `out_dir`: Directory where the output file will be written
- `overwrite`: Whether to overwrite existing files
- `cache_dir`: HuggingFace cache directory
- `max_samples`: Maximum number of samples to download

**Usage:**
```python
wikipedia = WikipediaDownloader(
    lang=lang, out_dir=datasets_dir,
    overwrite=overwrite, cache_dir=cache_dir,
    max_samples=num_samples
)
wikipedia.run(logger=logger)
```

Sources: [app/src/prep_artifacts.py:119-125]()

### OpenWebText Downloader

The OpenWebTextDownloader retrieves data from the OpenWebText corpus, which consists of web content from outbound Reddit links.

**Parameters:**
- `lang`: Target language code
- `out_dir`: Directory where the output file will be written
- `overwrite`: Whether to overwrite existing files
- `cache_dir`: HuggingFace cache directory
- `max_samples`: Maximum number of samples to download

**Usage:**
```python
openwebtext = OpenWebTextDownloader(
    lang=lang, out_dir=datasets_dir,
    overwrite=overwrite, cache_dir=cache_dir,
    max_samples=num_samples
)
openwebtext.run(logger=logger)
```

Sources: [app/src/prep_artifacts.py:127-133]()

### Books Downloader

The BooksDownloader has additional parameters related to book sampling, reflecting the unique structure of book data where text needs to be sampled at multiple levels.

**Parameters:**
- `lang`: Target language code
- `out_dir`: Directory where the output file will be written
- `overwrite`: Whether to overwrite existing files
- `cache_dir`: HuggingFace cache directory
- `max_samples`: Maximum number of samples to download
- `max_paragraphs_per_sample`: Maximum number of paragraphs per book sample
- `max_samples_per_book`: Maximum number of samples to take from each book

**Usage:**
```python
books = BooksDownloader(
    lang=lang, out_dir=datasets_dir,
    overwrite=overwrite, cache_dir=cache_dir,
    max_samples=num_samples,
    max_paragraphs_per_sample=max_paragraphs_per_book_sample,
    max_samples_per_book=max_samples_per_book,
)
books.run(logger=logger)
```

Sources: [app/src/prep_artifacts.py:135-143]()

## Integration with the Pipeline

### Data Output Format

All downloaders produce output files in JSONL format (JSON Lines), with each line containing a JSON object representing a text sample. These files are saved in the specified datasets directory under language-specific subdirectories.

### Usage in Hash Distribution Computation

The outputs from all downloaders are used to compute hash distributions, which provide statistical features of the datasets:

```python
# compute hash distribution for each dataset
for obj in [wikipedia, openwebtext, books, ccnet]:
    fp = obj.filepath
    if fp is None:
        continue
    hash_dist.run(lang=lang, datafile=fp, dataset=obj.dataset_name)
```

Sources: [app/src/prep_artifacts.py:154-161]()

### Usage in FastText Training

For English language processing, the outputs of all three downloaders (Wikipedia, Books, OpenWebText) are used as target data for FastText classifier training:

```python
if lang == "en":
    # compute fasttext palm classifier
    target_name = "palm"
    target_data = [
        wikipedia.filepath, books.filepath, openwebtext.filepath
    ]
else:
    # for non english languages, we use wikipedia as target
    target_name = f"wikipedia"
    target_data = [wikipedia.filepath]
```

For non-English languages, only the Wikipedia data is used as target data.

Sources: [app/src/prep_artifacts.py:163-172]()

## Language-Specific Processing

```mermaid
flowchart TD
    DD["Data Downloaders"] --> WD["WikipediaDownloader"]
    DD --> OD["OpenWebTextDownloader"]
    DD --> BD["BooksDownloader"]
    
    subgraph "Language Decision"
        LC{"Language == en?"}
        LC -->|"Yes"| EFT["Use all three sources for FastText"]
        LC -->|"No"| NFT["Use only Wikipedia for FastText"]
    end
    
    WD --> LC
    OD --> LC
    BD --> LC
```

The system adapts its processing based on the target language:

1. **For English (`lang == "en"`):**
   - All three downloaders (Wikipedia, Books, OpenWebText) are used for FastText classifier training
   - The target name is set to "palm"

2. **For non-English languages:**
   - Only Wikipedia data is used for FastText classifier training
   - The target name is set to "wikipedia"

This language-specific approach likely reflects the availability and quality of data for different languages, with English having more diverse high-quality sources.

Sources: [app/src/prep_artifacts.py:163-172]()

## Performance Considerations

Unlike the CCNetDownloader, which implements sophisticated parallel processing, these downloaders appear to follow a simpler sequential approach to data retrieval and processing. The CCNetDownloader's complexity is warranted by the much larger volume and distributed nature of Common Crawl data.

All downloaders, however, support a `max_samples` parameter that limits the amount of data processed, making it possible to run the pipeline with reduced computational resources when needed.

Sources: [app/src/prep_artifacts.py:119-143]()

---


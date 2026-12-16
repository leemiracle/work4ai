<!-- source: DeepWiki mcp.deepwiki.com · repo adbar/trafilatura · page 3 Command Line Interface · fetched 2026-11-17 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/cli_tests.py](tests/cli_tests.py)
- [tests/downloads_tests.py](tests/downloads_tests.py)
- [trafilatura/cli.py](trafilatura/cli.py)
- [trafilatura/cli_utils.py](trafilatura/cli_utils.py)
- [trafilatura/downloads.py](trafilatura/downloads.py)

</details>



## Purpose and Scope

This document describes the command-line interface (CLI) for trafilatura, a feature-rich tool designed to enable batch web content extraction, URL discovery, and focused crawling from the terminal. The CLI unifies the core extraction engine, download management, and content discovery functionalities into a single user-friendly tool, capable of processing diverse inputs like URLs, local files, feeds, sitemaps, or crawling websites.

For details on the core extraction algorithm and pipeline, see [Core Extraction System](#2). For comprehensive URL discovery and crawling mechanisms, see [Web Crawling and URL Discovery](#5). For usage as a Python API, refer to [Overview](#1).

---

## CLI Architecture Overview

The CLI architecture cleanly separates argument parsing and workflow orchestration from the functional processing pipelines. Two principal modules implement the CLI:

- **`cli.py`** — defines argument parsing, validation, mapping, and the main entry point routing to proper processing workflows based on user options.
- **`cli_utils.py`** — implements core workflows including input loading, URL and file processing pipelines, content extraction orchestration, and output handling.

The workflows integrate comprehensive parallelization, domain-aware download throttling, and modular pipeline execution to optimize throughput and system resource utilization.

```mermaid
graph TB
    main["main() — cli.py:192"] --> parse_args["parse_args() — cli.py:174"]
    parse_args --> add_args["add_args() — cli.py:27"]
    parse_args --> map_args["map_args() — cli.py:182"]
    map_args --> process_args["process_args() — cli.py:198"]

    process_args --> cli_discovery["cli_discovery() — cli_utils.py:291"]
    process_args --> cli_crawler["cli_crawler() — cli_utils.py:351"]
    process_args --> probe_homepage["probe_homepage() — cli_utils.py:399"]
    process_args --> file_processing_pipeline["file_processing_pipeline() — cli_utils.py:466"]
    process_args --> url_processing_pipeline["url_processing_pipeline() — cli_utils.py:434"]
    process_args --> examine_write["examine() + write_result() — cli_utils.py:489"]

    cli_discovery --> url_store["UrlStore (courlan)"]
    cli_crawler --> spider_module["spider.py"]
    url_processing_pipeline --> download_queue["download_queue_processing() — cli_utils.py:268"]
    file_processing_pipeline --> file_processor["file_processing() — cli_utils.py:230"]
    download_queue --> extract["extract() — core.py"]
    file_processor --> extract
    examine_write --> extract

    extract --> write_result["write_result() — cli_utils.py:201"]

    write_result --> stdout["sys.stdout"]
    write_result --> fs["File System"]

    classDef highlight fill:#f9f9f9;
    class main,process_args,extract highlight;
```
*Diagram: High-Level CLI Architecture and Control Flow*

Sources: [trafilatura/cli.py:1-245](), [trafilatura/cli_utils.py:1-512]()

---

## Argument Structure and Groups

The CLI arguments are logically divided into five groups to streamline functionality configuration and user experience:

| Group       | Purpose                           | Representative Options                                                      |
|-------------|---------------------------------|---------------------------------------------------------------------------|
| **Input**   | Define source(s) to process      | `-i` (input file), `--input-dir`, `-u` (URL), `--parallel`, `-b` (blacklist) |
| **Output**  | Control output location and mode | `--list`, `-o` (output-dir), `--backup-dir`, `--keep-dirs`                  |
| **Navigation** | URL discovery and crawling     | `--feed`, `--sitemap`, `--crawl`, `--explore`, `--probe`, `--archived`, `--url-filter` |
| **Extraction** | Customize extraction behavior  | `-f` (fast), `--formatting`, `--links`, `--images`, `--no-comments`, `--no-tables`, `--with-metadata`, `--only-with-metadata`, `--target-language`, `--deduplicate`, `--config-file`, `--precision`, `--recall` |
| **Format**  | Output serialization options     | `--output-format`, `--csv`, `--json`, `--xml`, `--xmltei`, `--markdown`, `--validate-tei` |

Arguments are implemented using `argparse` with mutually exclusive groups (e.g., for input sources and output formats), enforcing valid user option combinations.

Sources: [trafilatura/cli.py:27-171]()

---

### Argument Mapping to Extraction Configuration

Several CLI flags serve as convenient shortcuts mapped internally to canonical parameter values. The `map_args()` function normalizes shorthand flags like `--json`, `--xmltei` to a unified `--output-format` argument to simplify downstream processing.

```mermaid
graph LR
    CSV["--csv"] --> Map["map_args() — cli.py:182"]
    JSON["--json"] --> Map
    XML["--xml"] --> Map
    XMLTEI["--xmltei"] --> Map
    HTML["--html"] --> Map
    MD["--markdown"] --> Map
    Explicit["--output-format"] --> Map

    Map --> OutFormat["args.output_format (canonical)"]

    OutFormat --> ArgsToExtractor["args_to_extractor() — settings.py:175"]
    ArgsToExtractor --> ExtractorObj["Extractor instance"]
```
*Diagram: CLI Argument Mapping to Extractor Configuration*

Sources: [trafilatura/cli.py:182-189](), [trafilatura/settings.py:175-194]()

---

## Input Source Processing Overview

The CLI can accept input from multiple sources, selecting proper processing pipelines accordingly:

| Input Type           | Example CLI Option              | Loading Function                | Processing Pipeline                |
|----------------------|--------------------------------|--------------------------------|----------------------------------|
| Single URL           | `-u https://example.org/`       | `load_input_dict()`             | `url_processing_pipeline()`       |
| URL List File        | `-i urls.txt`                   | `load_input_dict()`             | `url_processing_pipeline()`       |
| Local HTML Files     | `--input-dir ./html_files/`     | `generate_filelist()`           | `file_processing_pipeline()`      |
| RSS/Atom/JSON Feeds  | `--feed`                       | `load_input_dict()`             | `cli_discovery()`                  |
| XML Sitemaps         | `--sitemap`                   | `load_input_dict()`             | `cli_discovery()`                  |
| Focused Crawl        | `--crawl`                     | `load_input_urls()`             | `cli_crawler()`                   |
| Exploration (Combined)| `--explore`                  | `load_input_dict()`             | `cli_discovery()` + `cli_crawler()` |
| Probing Mode         | `--probe`                     | `load_input_urls()`             | `probe_homepage()`                 |
| Standard Input       | None (stdin pipe)               | None (stdin input)              | `examine()` + `write_result()`    |

```mermaid
graph TB
    URL["-u URL"] --> LoadDict["load_input_dict() — cli_utils.py:110"]
    InputFile["-i file"] --> LoadDict
    LoadDict --> URLPipeline["url_processing_pipeline()"]

    InputDir["--input-dir"] --> GenFiles["generate_filelist() — cli_utils.py:223"]
    GenFiles --> FilePipeline["file_processing_pipeline()"]

    Feed["--feed"] --> LoadDict
    Sitemap["--sitemap"] --> LoadDict
    Explore["--explore"] --> LoadDict
    LoadDict --> Discovery["cli_discovery()"]

    Crawl["--crawl"] --> LoadURLs["load_input_urls() — cli_utils.py:78"]
    LoadURLs --> Crawler["cli_crawler()"]

    Probe["--probe"] --> LoadURLs
    LoadURLs --> Probe["probe_homepage()"]

    StdIn["stdin"] --> Examine["examine() + write_result()"]
```
*Diagram: Input Sources and Processing Pipelines*

Sources: [trafilatura/cli.py:198-241](), [trafilatura/cli_utils.py:78-121]()

---

### URL Input Loading and Filtering

- **`load_input_urls()`** reads URLs from either an input file or direct CLI arguments, deduplicating them while preserving their order [cli_utils.py:72-93]().
- **`load_input_dict()`** wraps `load_input_urls()` by applying blacklist and URL filters, then organizes URLs into a `UrlStore` dictionary structure optimized for domain-aware operations [cli_utils.py:104-114]().
- Blacklist files (`-b/--blacklist`) contain unwanted URL patterns; the CLI excludes matching URLs during loading.
- URL filtering (`--url-filter`) allows inclusion only of URLs containing specified space-separated patterns.

```mermaid
graph LR
    InputURLs["Input URLs"] --> AddToDict["add_to_compressed_dict() — downloads.py:367"]
    Blacklist["Blacklist set"] --> AddToDict
    URLFilter["URL filter patterns"] --> AddToDict
    AddToDict --> UrlStore["UrlStore object"]
```
*Diagram: URL Input Filtering Process*

Sources: [trafilatura/cli_utils.py:96-114](), [trafilatura/downloads.py:367-390]()

---

## URL Processing Pipeline

The central processing route for URL batches coordinates parallel domain-aware downloads, extraction, error handling, and optional offline archive fallback.

```mermaid
graph TB
    Start["url_processing_pipeline() — cli_utils.py:434"]
    Start --> CheckList{"--list option?"}
    CheckList -->|Yes| PrintList["url_store.print_unvisited_urls()"]
    PrintList --> Exit["return False"]

    CheckList -->|No| InitOpts["args_to_extractor() — settings.py:175"]
    InitOpts --> SetCounter["Set counter to URL count"]
    SetCounter --> DownloadQueue["download_queue_processing() — cli_utils.py:268"]

    DownloadQueue --> LoadBuffer["load_download_buffer() — downloads.py:393"]
    LoadBuffer --> BufferedDL["buffered_downloads() — downloads.py:419"]
    BufferedDL --> ProcessRes["process_result() — cli_utils.py:251"]
    ProcessRes --> ArchiveHTML["archive_html() if backup_dir"]
    ArchiveHTML --> ExamineRes["examine()"]
    ExamineRes --> Extract["extract() — core.py"]
    Extract --> WriteRes["write_result() — cli_utils.py:201"]

    DownloadQueue --> Errors["Collect errors"]
    Errors --> CheckArchived{"--archived option?"}
    CheckArchived -->|Yes| ArchiveRetry["Retry fetch with web.archive.org"]
    CheckArchived -->|No| DefineExit["_define_exit_code() — cli_utils.py:422"]
    ArchiveRetry --> DefineExit
    DefineExit --> ExitCode["return exit code"]
```
*Diagram: URL Processing Pipeline Control Flow*

### Download Queue and Rate Limiting

- URLs are fed into a domain-aware "download buffer" via `load_download_buffer()`, which applies polite per-domain throttling based on crawl delay policies and configured sleep time [downloads.py:393-402]().
- `buffered_downloads()` executes downloads in parallel worker threads limited by the `--parallel` argument, chunking URLs to efficiently handle large volumes [downloads.py:419-439]().
- Each downloaded response is processed for extraction via `process_result()`, which also archives raw HTML if requested [cli_utils.py:251-288]().

This architecture ensures scaled, responsible web scraping with controlled concurrency and domain fairness.

Sources: [trafilatura/cli_utils.py:434-463](), [trafilatura/cli_utils.py:268-288](), [trafilatura/downloads.py:393-440]()

---

### Parallelization Strategy

The CLI defaults to parallelizing network-bound operations (downloads) using `ThreadPoolExecutor`. Parallelism level is configurable via `--parallel` (default: CPU count, capped at 16).

- For CPU-intensive local file extraction, `ProcessPoolExecutor` is used due to Python's GIL [cli_utils.py:466-487]().

```python
def _buffered_downloads(bufferlist, download_threads, worker, chunksize=10000):
    with ThreadPoolExecutor(max_workers=download_threads) as executor:
        for chunk in make_chunks(bufferlist, chunksize):
            future_to_url = {executor.submit(worker, url): url for url in chunk}
            for future in as_completed(future_to_url):
                yield future_to_url[future], future.result()
```

Sources: [trafilatura/downloads.py:405-439](), [trafilatura/settings.py:307]()

---

## File Processing Pipeline

For batch extraction from local HTML files, this pipeline recursively walks the input directory to generate files, then processes them in parallel batches with date constraints.

```mermaid
graph TB
    Start["file_processing_pipeline() — cli_utils.py:466"]
    Start --> GenFiles["generate_filelist() — cli_utils.py:223"]
    GenFiles --> MakeChunks["make_chunks() — utils.py"]
    MakeChunks --> ProcessPool["ProcessPoolExecutor — cli_utils.py:477"]

    ProcessPool --> FileBatch["File batch processing"]
    FileBatch --> FileProc["file_processing() — cli_utils.py:230"]
    FileProc --> OpenFile["Open & read HTML file"]
    OpenFile --> GetTS["Get file timestamps (stat)"]
    GetTS --> SetMaxDate["Set date_params['max_date']"]
    SetMaxDate --> ExamineFile["examine()"]
    ExamineFile --> Extract["extract() — core.py"]
    Extract --> WriteRes["write_result() — cli_utils.py:201"]

    ProcessPool --> IncCounter["Increment file counter & loop"]
    IncCounter --> NextBatch{"More batches?"}
    NextBatch -->|Yes| FileBatch
    NextBatch -->|No| Done["Complete"]
```
*Diagram: File Processing Pipeline*

### Details

- `generate_filelist()` recursively enumerates all files under the input directory without filtering [cli_utils.py:223-227]().
- Files are processed in batches of size `MAX_FILES_PER_DIRECTORY` (default 1000) to avoid memory overload [settings.py:311]().
- Each file's modification and creation times are fetched and passed as reference maximum dates for metadata extraction to limit future-dated content [cli_utils.py:237-248]().
- Processing runs in parallel with process pools for scalable CPU usage [cli_utils.py:466-487]().

Sources: [trafilatura/cli_utils.py:466-487](), [trafilatura/settings.py:311]()

---

## Output Handling

Output can be sent to stdout or written to files in an output directory, with optional backup of raw HTML.

```mermaid
graph TB
    write_result["write_result() — cli_utils.py:201"]
    write_result --> CheckResult{"result is None?"}
    CheckResult -->|Yes| ReturnEarly["return"]
    CheckResult -->|No| CheckOutDir{"args.output_dir?"}
    
    CheckOutDir -->|No| Stdout["Write to stdout"]
    CheckOutDir -->|Yes| DeterminePath["determine_output_path() — cli_utils.py:163"]
    
    DeterminePath --> CheckKeepDirs{"args.keep_dirs?"}
    CheckKeepDirs -->|Yes| PreserveStruc["Preserve input directory structure"]
    CheckKeepDirs -->|No| BucketDir["Use bucketed subdirectory by counter"]
    
    PathBuild --> CheckFileName{"new_filename passed?"}
    CheckFileName -->|Yes| UseNewName["Use new_filename"]
    CheckFileName -->|No| GenHashName["generate_hash_filename() — cli_utils.py:157"]
    
    UseNewName --> BuildFinalPath
    GenHashName --> BuildFinalPath
    PreserveStruc --> BuildFinalPath
    
    BuildFinalPath --> CheckDir["check_outputdir_status() — cli_utils.py:117"]
    CheckDir --> CreateDir["Create directory if needed"]
    CreateDir --> WriteFile["Write result to file"]
```
*Diagram: Output Handling Flow*

---

### File Naming and Directory Structure

Two naming strategies exist:

1. **Hash-based** (default):

   - Content is hashed using a bag-of-words SimHash function.
   - The hash is base64 URL-safe encoded for filename safety [cli_utils.py:149-156]().
   - This produces strong uniqueness with file names derived directly from content.

2. **Preserving Directory Structure** (`--keep-dirs`):

   - The original directory path relative to input directory is kept.
   - Original filename is stripped of extension; new extension matches output format [cli_utils.py:161-178]().
   - Useful for maintaining contextual organization of outputs.

To avoid too many files in one directory, outputs are stored in numbered subdirectories, each holding up to `MAX_FILES_PER_DIRECTORY` files (default 1000) [cli_utils.py:133-137](), [settings.py:311]().

---

### HTML Backup Option

If `--backup-dir` is specified, raw HTML of downloaded pages is archived using gzip compression with randomly generated unique filenames [cli_utils.py:181-191]().

This backup can be valuable for replication, debugging, or offline processing.

---

## URL Discovery Integration

The CLI provides integrated URL discovery to supplement or replace direct input.

```mermaid
graph TB
    Start["cli_discovery() — cli_utils.py:291"]
    Start --> LoadDict["load_input_dict()"]
    LoadDict --> CheckList{"--list?"}
    CheckList -->|Yes| ResetStore["url_store.reset()"]
    
    CheckList --> SetupFunc["Select discovery function (feed or sitemap)"]
    SetupFunc --> ThreadPool["ThreadPoolExecutor — max_workers=args.parallel"]
    ThreadPool --> ParallelDisc["Parallel discovery per input URL"]
    ParallelDisc --> AddURLs["url_store.add_urls()"]
    AddURLs --> CheckBuffer["Buffer threshold & --list?"]
    CheckBuffer -->|Yes| PrintList["print url_store.unvisited_urls"]
    PrintList --> ResetCaches["url_store.reset() & reset_caches()"]
    
    CheckBuffer -->|No| Continue["Continue discovery"]
    Continue --> MoreURLs{"More URLs to process?"}
    MoreURLs -->|Yes| ParallelDisc
    MoreURLs -->|No| ProcessURLs["url_processing_pipeline()"]

    ProcessURLs --> CheckExplore{"--explore?"}
    CheckExplore -->|Yes| BuildDict["build_exploration_dict() — cli_utils.py:334"]
    BuildDict --> Crawl["cli_crawler()"]
    CheckExplore -->|No| Exit["return exit code"]
    Crawl --> Exit
```
*Diagram: URL Discovery and Exploration Workflow*

### Discovery Modes Overview

| Mode           | CLI Flag     | Function             | Description                                         |
|----------------|--------------|----------------------|-----------------------------------------------------|
| **Feed discovery**    | `--feed`       | `find_feed_urls()`    | Find RSS/Atom/JSON feeds on homepages or feeds    |
| **Sitemap discovery** | `--sitemap`    | `sitemap_search()`   | Locate and parse XML sitemap files                  |
| **Exploration**       | `--explore`   | Combination           | Runs sitemap + feed discovery and focused crawl     |

Discovered URLs are merged into the URL store, providing deduplicated lists for batch extraction. The exploration mode further attempts focused crawling on domains with no returned URLs.

Sources: [trafilatura/cli_utils.py:291-331](), [trafilatura/feeds.py](), [trafilatura/sitemaps.py]()

---

### Exploration Mode Domain Differentiation

The `build_exploration_dict()` function detects input domains that yielded no results during discovery and constructs a URL list for focused crawling [cli_utils.py:334-348]():

```python
def build_exploration_dict(url_store, input_urls, args):
    input_domains = {extract_domain(u) for u in input_urls}
    found_domains = {extract_domain(u) for u in url_store.get_known_domains()}
    domains_to_crawl = input_domains - found_domains
    urls_to_crawl = [u for u in input_urls if extract_domain(u) in domains_to_crawl]
    return add_to_compressed_dict(urls_to_crawl, ...)
```

This approach improves coverage by fallbacks to crawling when discovery yields no URLs.

---

## Focused Crawler CLI

The CLI interface to the focused web crawler allows crawling a given domain with constraints, respecting robots.txt and politeness.

```mermaid
graph TB
    Start["cli_crawler() — cli_utils.py:351"]
    Start --> InitOpts["Create extractor options"]
    InitOpts --> CheckStore{"Has url_store?"}
    CheckStore -->|No| LoadURLs["spider.URL_STORE.add_urls()"]
    CheckStore -->|Yes| UseStore["Use provided url_store"]

    LoadURLs --> LoopDomains["Loop over domains"]
    UseStore --> LoopDomains

    LoopDomains --> GetStart["URL_STORE.get_url()"]
    GetStart --> InitCrawl["spider.init_crawl()"]

    InitCrawl --> CrawlLoop["While not done crawling"]
    CrawlLoop --> LoadBuffer["load_download_buffer()"]
    LoadBuffer --> BufferedResp["buffered_response_downloads()"]
    BufferedResp --> ProcessResp["spider.process_response()"]
    
    ProcessResp --> CheckCount["Crawl count >= threshold?"]
    CheckCount -->|Yes| BreakLoop["Break loop"]
    CheckCount -->|No| CrawlLoop

    BreakLoop --> DumpURLs["URL_STORE.dump_urls() — print URLs"]
    CrawlLoop --> DoneCheck["All domains done?"]
    DoneCheck -->|No| LoopDomains
    DoneCheck -->|Yes| DumpURLs
```
*Diagram: Focused Crawler Workflow*

The crawl manages state in the global `spider.URL_STORE` ([spider.py:248-272]()), applies polite rate limiting, and stops once a domain's maximum number of URLs (default 30) is reached. Extracted URLs are printed line-by-line to stdout.

Sources: [trafilatura/cli_utils.py:351-396](), [trafilatura/spider.py:228-353]()

---

## Probing Mode

The probing mode (`--probe`) performs light processing to detect whether input URLs possess sufficient extractable content. It uses a fast baseline extraction (`html2txt`) to estimate content presence before deeper extraction.

```mermaid
graph TB
    Start["probe_homepage() — cli_utils.py:399"]
    Start --> LoadURLs["load_input_urls()"]
    LoadURLs --> CreateOpts["args_to_extractor()"]
    CreateOpts --> BufferedDL["buffered_downloads()"]

    BufferedDL --> Baseline["html2txt() — baseline.py"]
    Baseline --> CheckLength["Length > min_extracted_size?"]
    CheckLength -->|No| SkipURL["Skip URL"]
    CheckLength -->|Yes| CheckAlpha["Check for alphabetic chars"]
    CheckAlpha -->|No| SkipURL
    CheckAlpha -->|Yes| CheckLang["If LANGID_FLAG & target_language, verify language"]

    CheckLang -->|No| PrintURL["Print URL"]
    CheckLang -->|Yes| LanguageCLF["language_classifier()"]
    LanguageCLF --> MatchLang{"Language matches?"}
    MatchLang -->|Yes| PrintURL
    MatchLang -->|No| SkipURL

    PrintURL --> NextURL{"More URLs?"}
    SkipURL --> NextURL
    NextURL -->|Yes| BufferedDL
    NextURL -->|No| Done["Finish"]
```
*Diagram: Probing Mode Workflow*

Useful to verify coverage of target content or quickly filter millions of URLs for promising pages without full heavy extraction.

Sources: [trafilatura/cli_utils.py:399-419](), [trafilatura/baseline.py]()

---

## Extraction Options Configuration

CLI arguments affecting extraction behavior are converted into an `Extractor` configuration object that drives the core extraction engine.

| CLI Option                | Extractor Field          | Functionality                                              |
|---------------------------|-------------------------|------------------------------------------------------------|
| `--output-format`          | `output_format`          | Output serialization format                                 |
| `-f`, `--fast`             | `fast`                   | Skip fallback extraction paths                              |
| `--formatting`             | `formatting`             | Include bold, italic, and other text formatting             |
| `--links`                 | `links`                  | Include links within content                                |
| `--images`                | `images`                 | Include image sources                                       |
| `--no-comments`           | `comments` (inverted)    | Exclude comment sections                                   |
| `--no-tables`             | `tables` (inverted)      | Exclude tables                                            |
| `--deduplicate`           | `dedup`                  | Enable deduplication filtering                             |
| `--target-language`       | `lang`                   | Language filtering by ISO 639-1 codes                      |
| `--with-metadata`         | `with_metadata`           | Extract and include metadata                               |
| `--only-with-metadata`    | `only_with_metadata`      | Output only documents with metadata                       |
| `--validate-tei`          | `tei_validation`          | Validate TEI-XML output                                  |
| `--precision`             | `focus='precision'`       | Favor precision (less noise)                             |
| `--recall`                | `focus='recall'`          | Favor recall (more text)                                 |
| `--config-file`           | `config` (config file path) | Override default configuration file                   |

The function `args_to_extractor()` performs this mapping and returns a configured Extractor instance [settings.py:175-194]().

```python
def args_to_extractor(args, url=None):
    options = Extractor(
        config=use_config(filename=args.config_file),
        output_format=args.output_format,
        formatting=args.formatting,
        precision=args.precision,
        recall=args.recall,
        comments=args.no_comments,
        tables=args.no_tables,
        dedup=args.deduplicate,
        lang=args.target_language,
        url=url,
        with_metadata=args.with_metadata,
        only_with_metadata=args.only_with_metadata,
        tei_validation=args.validate_tei,
    )
    for attr in ("fast", "images", "links"):
        setattr(options, attr, getattr(args, attr))
    return options
```

Sources: [trafilatura/settings.py:175-194](), [trafilatura/cli.py:94-133]()

---

## Exit Codes

To support automation and scripting, the CLI uses specific exit codes indicating success or failure states:

| Exit Code | Meaning                 | Condition                                             |
|-----------|-------------------------|-------------------------------------------------------|
| 0         | Success                 | All URLs processed with no or acceptable errors      |
| 1         | Partial failure         | Some URLs failed (error rate below 99%)               |
| 126       | Complete failure        | Nearly all URLs failed (error rate >= 99%)            |

The function `_define_exit_code(errors, total)` computes the error ratio and selects the appropriate exit code [cli_utils.py:422-431]():

```python
def _define_exit_code(errors, total):
    ratio = len(errors) / total if total > 0 else 0
    if ratio > 0.99:
        return 126
    if errors:
        return 1
    return 0
```

This mechanism facilitates robust integration in CI/CD pipelines or larger automated workflows.

Sources: [trafilatura/cli_utils.py:422-431](), [trafilatura/cli.py:239-240]()

---

## Usage Examples Summary

### Basic extraction

```bash
trafilatura -u "https://example.org/article"
trafilatura -i urls.txt
trafilatura --input-dir ./html_files/
cat page.html | trafilatura
```

### Output control

```bash
trafilatura -i urls.txt -o ./output/
trafilatura -i urls.txt --json -o ./output/
trafilatura --input-dir ./html_files/ --keep-dirs -o ./output/
trafilatura -i urls.txt -o ./output/ --backup-dir ./backup/
```

### URL discovery & crawling

```bash
trafilatura --sitemap "https://example.org" -o ./output/
trafilatura --feed "https://example.org" -o ./output/
trafilatura --explore "https://example.org" -o ./output/
trafilatura --sitemap "https://example.org" --list
trafilatura --crawl "https://example.org"
trafilatura --probe "https://example.org" --target-language en
trafilatura -i urls.txt --url-filter blog news -o ./output/
```

### Extraction options

```bash
trafilatura -i urls.txt -f -o ./output/            # fast mode (no fallbacks)
trafilatura -i urls.txt --formatting --links -o ./output/
trafilatura -i urls.txt --target-language en -o ./output/
trafilatura -i urls.txt --precision --deduplicate -o ./output/
trafilatura -i urls.txt --config-file custom.cfg -o ./output/
```

### Parallel processing

```bash
trafilatura -i urls.txt --parallel 8 -o ./output/
trafilatura --input-dir ./html_files/ --parallel 4 -o ./output/
```

Sources: [trafilatura/cli.py](), [tests/cli_tests.py]()

---

## Next Steps

For detailed technical descriptions of individual CLI subsystems, see the following child pages:

- [URL Processing Pipeline](#3.1) — URL download and extraction with parallel handling, domain-aware throttling, and Internet Archive fallback.
- [File Processing Pipeline](#3.2) — Local file batch processing, including directory traversal, parallel extraction, and cached HTML handling.
- [CLI Options and Parameters](#3.3) — Comprehensive reference of CLI flags, options, and usage examples.

---

# End of Command Line Interface Documentation

---


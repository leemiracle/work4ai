<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/projects · page 4 Speed Benchmarking System · fetched 2026-11-19 -->

# Speed Benchmarking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/speed.yml](.buildkite/speed.yml)
- [benchmarks/speed/.gitignore](benchmarks/speed/.gitignore)
- [benchmarks/speed/project.yml](benchmarks/speed/project.yml)
- [benchmarks/speed/requirements.txt](benchmarks/speed/requirements.txt)
- [benchmarks/speed/scripts/__init__.py](benchmarks/speed/scripts/__init__.py)
- [benchmarks/speed/scripts/data_reader.py](benchmarks/speed/scripts/data_reader.py)
- [benchmarks/speed/scripts/download_models.py](benchmarks/speed/scripts/download_models.py)
- [benchmarks/speed/scripts/logger.py](benchmarks/speed/scripts/logger.py)
- [benchmarks/speed/scripts/run_nlp.py](benchmarks/speed/scripts/run_nlp.py)

</details>



## Purpose and Scope

The Speed Benchmarking System is a comprehensive multi-library NLP performance evaluation framework that measures processing speed across different NLP libraries and models. This system provides standardized benchmarking of spaCy, Stanza, HuggingFace Transformers, Flair, and UDPipe libraries using identical text corpora and metrics.

The system measures words per second (WPS) performance for both CPU and GPU configurations, generating comparative performance data across different pretrained models. For accuracy-focused benchmarking and detailed model comparisons, see [Benchmarks](#3.1).

## System Architecture

### Core Components Overview

```mermaid
graph TB
    subgraph "weasel_framework" ["Weasel Framework Integration"]
        project_yml["project.yml<br/>Configuration"]
        workflows["Workflows<br/>setup, benchmark"]
        commands["Commands<br/>download, timing_cpu, timing_gpu"]
    end
    
    subgraph "benchmarking_engine" ["Benchmarking Engine"]
        run_nlp["run_nlp.py<br/>Core Execution"]
        data_reader["data_reader.py<br/>Text Processing"]
        logger["logger.py<br/>Results Logging"]
        download_models["download_models.py<br/>Model Management"]
    end
    
    subgraph "nlp_libraries" ["NLP Library Integrations"]
        spacy_runner["_run_spacy_model()<br/>spaCy Integration"]
        stanza_runner["_run_stanza_model()<br/>Stanza Integration"]
        hf_runner["_run_transformer_model()<br/>HuggingFace Integration"]
        flair_runner["_run_flair_model()<br/>Flair Integration"]
        udpipe_runner["_run_ud_pipe()<br/>UDPipe Integration"]
    end
    
    subgraph "data_assets" ["Data Assets"]
        reddit_corpus["reddit-100k.jsonl<br/>Benchmark Corpus"]
        results_csv["results.csv<br/>Performance Metrics"]
    end
    
    subgraph "ci_integration" ["CI/CD Integration"]
        buildkite_speed["speed.yml<br/>Buildkite Pipeline"]
    end
    
    project_yml --> run_nlp
    run_nlp --> spacy_runner
    run_nlp --> stanza_runner
    run_nlp --> hf_runner
    run_nlp --> flair_runner
    run_nlp --> udpipe_runner
    
    data_reader --> reddit_corpus
    run_nlp --> data_reader
    run_nlp --> logger
    logger --> results_csv
    
    buildkite_speed --> project_yml
    download_models --> nlp_libraries
```

**Sources:** [benchmarks/speed/project.yml:1-78](), [benchmarks/speed/scripts/run_nlp.py:1-195](), [.buildkite/speed.yml:1-26]()

### Benchmarking Execution Flow

```mermaid
graph TD
    start["main()"] --> read_data["read_data()<br/>Load reddit-100k.jsonl"]
    read_data --> get_run["_get_run()<br/>Select Library Runner"]
    
    get_run --> spacy_check{"library == 'spacy'"}
    get_run --> stanza_check{"library == 'stanza'"}
    get_run --> hf_check{"library == 'hf_trf'"}
    get_run --> flair_check{"library == 'flair'"}
    get_run --> udpipe_check{"library == 'ud_pipe'"}
    
    spacy_check -->|True| spacy_load["spacy.load(name)<br/>Load spaCy Model"]
    stanza_check -->|True| stanza_load["stanza.Pipeline()<br/>Load Stanza Model"]
    hf_check -->|True| hf_load["AutoModel.from_pretrained()<br/>Load HF Model"]
    flair_check -->|True| flair_load["MultiTagger.load()<br/>Load Flair Model"]
    udpipe_check -->|True| udpipe_load["Model.load()<br/>Load UDPipe Model"]
    
    spacy_load --> timing["timeit.default_timer()<br/>Start Timing"]
    stanza_load --> timing
    hf_load --> timing
    flair_load --> timing
    udpipe_load --> timing
    
    timing --> execution["nlp_function(data, batch_size)<br/>Process Texts"]
    execution --> end_timing["timeit.default_timer()<br/>End Timing"]
    end_timing --> log_result["log_run()<br/>Write to results.csv"]
    
    log_result --> metrics["Calculate WPS<br/>words/seconds/1000"]
```

**Sources:** [benchmarks/speed/scripts/run_nlp.py:18-58](), [benchmarks/speed/scripts/run_nlp.py:60-81](), [benchmarks/speed/scripts/logger.py:21-41]()

## Supported Libraries and Models

### Library Configuration Matrix

| Library | Model Names | GPU Support | Batch Processing | Configuration Variables |
|---------|-------------|-------------|------------------|------------------------|
| spaCy | `en_core_web_sm`, `en_core_web_lg`, `en_core_web_trf` | Yes | `nlp.pipe()` | `spacy_trf_name` |
| Stanza | `en_ewt` | Yes | Text concatenation | `stanza_name` |
| HuggingFace | `roberta-base` | Yes | `minibatch()` | `hf_trf_name` |
| Flair | `pos-fast_ner-fast`, `pos_ner` | Yes | Text concatenation | `flair_cpu_name`, `flair_gpu_name` |
| UDPipe | `english-ewt-ud-2.5-191206.udpipe` | No | Text concatenation | `ud_pipe_name` |

**Sources:** [benchmarks/speed/project.yml:8-13](), [benchmarks/speed/scripts/run_nlp.py:83-190]()

### Model Loading and Execution

```mermaid
graph LR
    subgraph "spacy_integration" ["spaCy Integration"]
        spacy_require["spacy.require_gpu(0)"]
        spacy_load["spacy.load(name)"]
        spacy_pipe["nlp.pipe(texts, batch_size)"]
    end
    
    subgraph "stanza_integration" ["Stanza Integration"]
        stanza_pipeline["stanza.Pipeline(lang, package)"]
        stanza_rebatch["rebatch_texts(texts, batch_size)"]
        stanza_process["nlp(text)"]
    end
    
    subgraph "hf_integration" ["HuggingFace Integration"]
        hf_tokenizer["AutoTokenizer.from_pretrained()"]
        hf_model["AutoModel.from_pretrained()"]
        hf_cuda["transformer.cuda()"]
        hf_forward["transformer(**batch)"]
    end
    
    subgraph "flair_integration" ["Flair Integration"]
        flair_device["flair.device = torch.device()"]
        flair_tagger["MultiTagger.load(annot_list)"]
        flair_splitter["SegtokSentenceSplitter()"]
        flair_predict["tagger.predict(sentences)"]
    end
    
    subgraph "udpipe_integration" ["UDPipe Integration"]
        udpipe_model["Model.load(name)"]
        udpipe_tokenizer["model.newTokenizer()"]
        udpipe_parse["model.tag(), model.parse()"]
    end
```

**Sources:** [benchmarks/speed/scripts/run_nlp.py:83-95](), [benchmarks/speed/scripts/run_nlp.py:122-146](), [benchmarks/speed/scripts/run_nlp.py:97-120](), [benchmarks/speed/scripts/run_nlp.py:148-169](), [benchmarks/speed/scripts/run_nlp.py:171-190]()

## Data Processing Pipeline

### Text Data Handling

The system uses the `data_reader` module to process benchmark texts with standardized preprocessing:

```mermaid
graph TD
    input_dir["txt_dir<br/>Input Directory"] --> read_data["read_data(txt_dir, limit)"]
    read_data --> file_check{"File Type Check"}
    
    file_check -->|".jsonl"| jsonl_read["srsly.read_jsonl()<br/>Extract 'text' field"]
    file_check -->|Other| text_read["file.read_text()<br/>Read entire file"]
    
    jsonl_read --> filter_texts["Filter texts<br/>len(text.split()) >= 5"]
    text_read --> filter_texts
    
    filter_texts --> limit_check{"limit > 0?"}
    limit_check -->|True| apply_limit["texts[:limit]"]
    limit_check -->|False| all_texts["Return all texts"]
    
    apply_limit --> count_stats["Calculate Statistics<br/>articles, chars, words"]
    all_texts --> count_stats
    
    count_stats --> rebatch["rebatch_texts()<br/>For Libraries Needing Concatenation"]
    rebatch --> batch_processing["minibatch(texts, batch_size)<br/>Create Processing Batches"]
```

**Sources:** [benchmarks/speed/scripts/data_reader.py:8-18](), [benchmarks/speed/scripts/data_reader.py:21-26](), [benchmarks/speed/scripts/run_nlp.py:28-35]()

### Asset Management

The benchmark corpus is automatically downloaded and managed through the Weasel asset system:

| Asset | Source | Description |
|-------|--------|-------------|
| `reddit-100k.jsonl` | GitHub Release | Primary benchmark corpus with 100k Reddit posts |

**Sources:** [benchmarks/speed/project.yml:33-37]()

## Performance Metrics and Logging

### Results Data Structure

The `logger.py` module creates structured performance logs with the following schema:

```mermaid
graph LR
    subgraph "input_metrics" ["Input Metrics"]
        library["library: str"]
        name["name: str"] 
        gpu["gpu: bool"]
        articles["articles: int"]
        characters["characters: int"]
        words["words: int"]
        seconds["seconds: float"]
    end
    
    subgraph "calculated_metrics" ["Calculated Metrics"]
        wps["wps = words/seconds/1000"]
        timestamp["timestamp = datetime.now()"]
    end
    
    subgraph "output_formats" ["Output Formats"]
        csv_row["CSV: library;name;gpu;articles;characters;words;seconds;wps;timestamp"]
        console_row["Console: Formatted table with widths"]
    end
    
    input_metrics --> calculated_metrics
    calculated_metrics --> output_formats
```

**Sources:** [benchmarks/speed/scripts/logger.py:21-41](), [benchmarks/speed/scripts/logger.py:12-15]()

### CSV Output Schema

| Column | Type | Description |
|--------|------|-------------|
| `library` | string | NLP library name (`spacy`, `stanza`, `hf_trf`, `flair`, `ud_pipe`) |
| `name` | string | Specific model name |
| `gpu` | boolean | GPU acceleration enabled |
| `articles` | integer | Number of texts processed |
| `characters` | integer | Total character count |
| `words` | integer | Total word count |
| `seconds` | float | Processing time in seconds |
| `k wps` | float | Thousands of words per second |
| `time stamp` | ISO string | Execution timestamp |

**Sources:** [benchmarks/speed/scripts/logger.py:12-15](), [benchmarks/speed/scripts/logger.py:37-39]()

## Workflow Execution

### Command Structure

The benchmarking system defines two main workflows through `project.yml`:

```mermaid
graph TD
    subgraph "setup_workflow" ["Setup Workflow"]
        download_cmd["download<br/>Install all models"]
        download_spacy["python -m spacy download models"]
        download_others["python download_models.py"]
        download_udpipe["curl UDPipe model"]
    end
    
    subgraph "benchmark_workflow" ["Benchmark Workflow"]
        timing_cpu["timing_cpu<br/>CPU Benchmarks"]
        timing_gpu["timing_gpu<br/>GPU Benchmarks"]
    end
    
    subgraph "timing_commands" ["Timing Commands"]
        cpu_spacy["run_nlp.py spacy models False"]
        cpu_others["run_nlp.py other libraries False"]
        gpu_spacy["run_nlp.py spacy models True"]
        gpu_others["run_nlp.py other libraries True"]
    end
    
    download_cmd --> download_spacy
    download_cmd --> download_others
    download_cmd --> download_udpipe
    
    timing_cpu --> cpu_spacy
    timing_cpu --> cpu_others
    timing_gpu --> gpu_spacy
    timing_gpu --> gpu_others
```

**Sources:** [benchmarks/speed/project.yml:23-28](), [benchmarks/speed/project.yml:44-77]()

### Batch Size Configuration

Different libraries use varying batch processing strategies:

| Library | Batch Strategy | Implementation | Default Size |
|---------|---------------|----------------|--------------|
| spaCy | Native `pipe()` | `nlp.pipe(texts, batch_size=batch_size)` | 256 |
| HuggingFace | `minibatch()` | `minibatch(texts, batch_size // 20)` | 256 ÷ 20 |
| Stanza | Text concatenation | `rebatch_texts(texts, batch_size)` | 256 |
| Flair | Text concatenation | `rebatch_texts(texts, batch_size)` | 256 |
| UDPipe | Text concatenation | `rebatch_texts(texts, batch_size)` | 256 |

**Sources:** [benchmarks/speed/scripts/run_nlp.py:15](), [benchmarks/speed/scripts/run_nlp.py:91-93](), [benchmarks/speed/scripts/run_nlp.py:112-117](), [benchmarks/speed/scripts/run_nlp.py:139-143](), [benchmarks/speed/scripts/run_nlp.py:161-166](), [benchmarks/speed/scripts/run_nlp.py:177-188]()

## CI/CD Integration

### Buildkite Pipeline Configuration

The speed benchmarking system integrates with Buildkite CI through a dedicated pipeline:

```mermaid
graph TD
    subgraph "buildkite_pipeline" ["Buildkite Pipeline"]
        trigger["Pipeline Trigger"]
        workspace["Setup Workspace<br/>/mnt/scratch/tmp/speed-benchmark/"]
        copy_files["Copy benchmarks/speed/*"]
        venv_setup["Python 3.8 venv creation"]
    end
    
    subgraph "dependency_install" ["Dependency Installation"]
        pip_upgrade["pip install -U setuptools wheel pip"]
        requirements["pip install -r requirements.txt"]
        pathy_install["pip install pathy[gcs]"]
    end
    
    subgraph "weasel_execution" ["Weasel Execution"]
        assets_cmd["python -m spacy project assets"]
        setup_cmd["python -m spacy project run setup"]
        benchmark_cmd["python -m spacy project run benchmark"]
    end
    
    subgraph "infrastructure" ["Infrastructure"]
        queue_config["queue: long-gpu"]
        retry_config["retry: automatic, limit: 5"]
        env_vars["WORK, TMP_DIR variables"]
    end
    
    trigger --> workspace
    workspace --> copy_files
    copy_files --> venv_setup
    venv_setup --> dependency_install
    dependency_install --> weasel_execution
    infrastructure --> buildkite_pipeline
```

**Sources:** [.buildkite/speed.yml:1-26]()

### Environment Configuration

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `WORK` | `/mnt/scratch/tmp/speed-benchmark/` | Working directory |
| `TMP_DIR` | `/mnt/scratch/tmp/speed-benchmark/` | Temporary files |
| `queue` | `long-gpu` | GPU-enabled build agents |
| Python version | `3.8` | Consistent runtime environment |

**Sources:** [.buildkite/speed.yml:18-25]()

## Dependencies and Requirements

### Library Dependencies

The system requires specific versions of NLP libraries for consistent benchmarking:

```
spacy-transformers>=1.0.5,<1.2.0
stanza>=1.3.0,<1.5.0
conllu>=4.4,<4.4.3
flair>=0.6.0,<0.12.0
ufal.udpipe
```

**Sources:** [benchmarks/speed/requirements.txt:1-6]()

### Error Handling

The benchmarking system implements comprehensive error handling to ensure continuity:

```mermaid
graph TD
    start["main() execution"] --> try_block["try: benchmark execution"]
    try_block --> success["Successful completion"]
    try_block --> exception["Exception caught"]
    
    exception --> log_error["msg.info() error details"]
    log_error --> traceback["traceback.format_exc()"]
    traceback --> continue["Continue with next library"]
    
    success --> log_results["log_run() metrics"]
    continue --> next_benchmark["Next library benchmark"]
    log_results --> next_benchmark
```

**Sources:** [benchmarks/speed/scripts/run_nlp.py:53-57]()

---


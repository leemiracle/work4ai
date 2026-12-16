<!-- source: DeepWiki mcp.deepwiki.com · repo netease-youdao/QAnything · page 9 Logging and Monitoring · fetched 2026-11-19 -->

# Logging and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qanything_kernel/utils/custom_log.py](qanything_kernel/utils/custom_log.py)

</details>



This document describes the logging and monitoring system implemented in QAnything. It covers the logging architecture, log file organization, log rotation mechanism, and best practices for monitoring the QAnything system's operation. For information about system configuration options, see [Configuration Options](#6.2).

## Logging Architecture

QAnything implements a comprehensive logging system that captures information from different components of the application. The system uses Python's native `logging` module extended with concurrent log handling capabilities to ensure thread-safe logging in a multi-process environment.

```mermaid
graph TD
    subgraph "QAnything Application Components"
        QA["QA Server"]
        Debug["Debug Messages"]
        Rerank["Rerank Server"]
        Embed["Embedding Server"]
        Insert["Insert Files Server"]
    end

    subgraph "Logger Instances"
        QALogger["qa_logger"]
        DebugLogger["debug_logger"]
        RerankLogger["rerank_logger"]
        EmbedLogger["embed_logger"]
        InsertLogger["insert_logger"]
    end

    subgraph "Log Handlers"
        QAHandler["ConcurrentRotatingFileHandler\n(qa.log)"]
        DebugHandler["ConcurrentRotatingFileHandler\n(debug.log)"]
        RerankHandler["ConcurrentRotatingFileHandler\n(rerank.log)"]
        EmbedHandler["ConcurrentRotatingFileHandler\n(embed.log)"]
        InsertHandler["ConcurrentRotatingFileHandler\n(insert.log)"]
    end

    subgraph "Log Files"
        QAFiles["./logs/qa_logs/qa.log"]
        DebugFiles["./logs/debug_logs/debug.log"]
        RerankFiles["./logs/rerank_logs/rerank.log"]
        EmbedFiles["./logs/embed_logs/embed.log"]
        InsertFiles["./logs/insert_logs/insert.log"]
    end

    QA --> QALogger
    Debug --> DebugLogger
    Rerank --> RerankLogger
    Embed --> EmbedLogger
    Insert --> InsertLogger

    QALogger --> QAHandler
    DebugLogger --> DebugHandler
    RerankLogger --> RerankHandler
    EmbedLogger --> EmbedHandler
    InsertLogger --> InsertHandler

    QAHandler --> QAFiles
    DebugHandler --> DebugFiles
    RerankHandler --> RerankFiles
    EmbedHandler --> EmbedFiles
    InsertHandler --> InsertFiles
```

Sources: [qanything_kernel/utils/custom_log.py:50-122]()

## Log Types and Categories

QAnything maintains separate logs for different system components:

| Logger Name | Purpose | File Location | Format |
|-------------|---------|---------------|--------|
| `debug_logger` | General debug information | `./logs/debug_logs/debug.log` | Detailed format with timestamp, PID, process type, function name, and log level |
| `qa_logger` | Question-answering operations | `./logs/qa_logs/qa.log` | Simple format with timestamp and message |
| `rerank_logger` | Document reranking operations | `./logs/rerank_logs/rerank.log` | Simple format with timestamp and message |
| `embed_logger` | Document embedding operations | `./logs/embed_logs/embed.log` | Simple format with timestamp and message |
| `insert_logger` | Document insertion operations | `./logs/insert_logs/insert.log` | Detailed format with timestamp, PID, process type, function name, and log level |

Sources: [qanything_kernel/utils/custom_log.py:30-36](), [qanything_kernel/utils/custom_log.py:50-55]()

## Log File Configuration

### Log Directory Structure

The logging system automatically creates the following directory structure when the application starts:

```
./logs/
├── debug_logs/
│   └── debug.log
├── qa_logs/
│   └── qa.log
├── rerank_logs/
│   └── rerank.log
├── embed_logs/
│   └── embed.log
└── insert_logs/
    └── insert.log
```

Sources: [qanything_kernel/utils/custom_log.py:30-46]()

### Log Rotation

QAnything implements a custom log rotation mechanism using the `ConcurrentRotatingFileHandler` from the `concurrent_log_handler` package. The `CustomConcurrentRotatingFileHandler` class extends this functionality by adding timestamps to rotated log files.

```mermaid
sequenceDiagram
    participant App as "QAnything Application"
    participant Logger as "Logger Instance"
    participant Handler as "CustomConcurrentRotatingFileHandler"
    participant FS as "File System"
    
    App->>Logger: Log message
    Logger->>Handler: Process log message
    
    alt Log file size > 64MB
        Handler->>Handler: Generate timestamp
        Handler->>FS: Rename current log file with timestamp
        Handler->>FS: Create new log file
    end
    
    Handler->>FS: Write log message to current log file
```

Key aspects of log rotation:

- Each log file has a maximum size of 64MB
- The system keeps up to 256 backup files for each log
- When a log file reaches its size limit, it's renamed with a timestamp (format: `YYYYMMDD_HHMMSS`)
- The rotation timestamp ensures that logs aren't overwritten and can be easily sorted chronologically

Sources: [qanything_kernel/utils/custom_log.py:7-26](), [qanything_kernel/utils/custom_log.py:63-78]()

## Log Formats

QAnything uses two different log formats depending on the logger:

1. **Detailed format** (for `debug_logger` and `insert_logger`):
   ```
   %(asctime)s - [PID: %(process)d][{process_type}] - [Function: %(funcName)s] - %(levelname)s - %(message)s
   ```
   
   Example:
   ```
   2023-05-15 14:32:45,123 - [PID: 12345][MainProcess] - [Function: process_document] - INFO - Processing document: sample.pdf
   ```

2. **Simple format** (for `qa_logger`, `rerank_logger`, and `embed_logger`):
   ```
   %(asctime)s %(message)s
   ```
   
   Example:
   ```
   2023-05-15 14:32:45,123 Query: What is QAnything?
   ```

The detailed format includes process information that helps with debugging multi-process operations, especially in the Sanic server environment where both the main process and worker processes may be writing logs simultaneously.

Sources: [qanything_kernel/utils/custom_log.py:64-69](), [qanything_kernel/utils/custom_log.py:79-82]()

## Using the Logging System

To use the logging system in QAnything code, import the appropriate logger from the `custom_log` module:

```python
from qanything_kernel.utils.custom_log import debug_logger, qa_logger, rerank_logger, embed_logger, insert_logger
```

Then use the logger according to the component you're working with:

```python
# For general debugging
debug_logger.info("Processing file: %s", filename)
debug_logger.error("Error occurred: %s", error_message)

# For QA operations
qa_logger.info("Query: %s", query_text)
qa_logger.info("Response: %s", response_text)

# For document insertion
insert_logger.info("Inserting document: %s into knowledge base: %s", doc_id, kb_id)
```

The loggers are configured at the INFO level, so messages with severity INFO and above (WARNING, ERROR, CRITICAL) will be recorded.

## Monitoring QAnything

### Log Analysis

To effectively monitor QAnything, regularly check the log files in the `./logs/` directory. Here are some monitoring strategies:

1. **System Health Monitoring**:
   - Check `debug.log` for unexpected errors or warnings
   - Monitor log rotation frequency to identify potential high-load periods

2. **QA Performance Monitoring**:
   - Analyze `qa.log` to track query patterns and response times
   - Identify common questions that might benefit from optimization

3. **Component-specific Monitoring**:
   - Monitor `embed.log` to track document embedding operations
   - Check `insert.log` for document processing issues
   - Review `rerank.log` to ensure the reranking component is functioning properly

### Common Log Patterns

| Log File | Pattern to Monitor | Potential Issue |
|----------|-------------------|-----------------|
| debug.log | ERROR or WARNING entries | System errors requiring attention |
| qa.log | Slow response times | Performance issues in the QA pipeline |
| insert.log | Failed document insertions | Document processing errors |
| embed.log | Embedding generation errors | Issues with the embedding model |
| rerank.log | Reranking failures | Problems with the reranking component |

### External Monitoring Tools

While QAnything doesn't include built-in monitoring dashboards, you can use standard log monitoring tools to analyze and visualize log data:

- Use `tail -f ./logs/debug_logs/debug.log` to watch real-time log output
- Consider tools like ELK Stack (Elasticsearch, Logstash, Kibana) for advanced log aggregation and visualization
- For production deployments, consider forwarding logs to a centralized logging system

## Best Practices

1. **Regular Log Rotation Check**: Although automatic log rotation is configured, periodically verify that rotated logs aren't consuming excessive disk space.

2. **Backup Important Logs**: For production systems, consider backing up important logs before they're rotated.

3. **Log Level Usage**:
   - Use INFO for regular operational events
   - Use WARNING for concerning but non-critical issues
   - Use ERROR for failures that impact functionality
   - Use CRITICAL for system-wide failures

4. **Log Review Schedule**: Establish a regular schedule for reviewing logs to identify patterns and issues before they become critical.

Sources: [qanything_kernel/utils/custom_log.py]()

---


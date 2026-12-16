<!-- source: DeepWiki mcp.deepwiki.com · repo huuck/Katalina · page 5 Logging and Output · fetched 2026-11-16 -->

# Logging and Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils.py](utils.py)

</details>



Katalina uses Python's standard `logging` library augmented with custom handlers and formatters to capture emulation traces, API mock activities, and analysis results. The logging architecture supports both human-readable colorized console output and structured JSON logging for automated parsing. 

This is a parent page providing a high-level overview of the logging subsystem. For comprehensive implementation details, refer to the child pages:
- [LogHandler and String Dumping](#5.1)
- [JSON Output Mode](#5.2)

```mermaid
graph TD
    subgraph "Logging Architecture"
        VM["VM Emulation / Mocks"] -->|Dispatches logs| Logger["logging.Logger"]
        Logger --> Handler["utils.py:LogHandler"]
        Logger --> Formatter["utils.py:JsonFormatter"]
    end
    subgraph "Output Formats"
        Handler -->|ANSI Colorized Stream| Stdout["Console stdout"]
        Formatter -->|JSON Serialized Dict| JsonOut["Structured JSON Stream"]
    end
```
Sources: `utils.py:1-86`

---

## 5.1 LogHandler and String Dumping

The console logging backend is driven by `LogHandler`, which extends standard stream handlers to inject dynamic ANSI colorization and specialized tracking for string allocations produced during API mocking [utils.py:71-85](). By computing an Adler-32 checksum on the logger name, distinct components receive consistent, pseudo-random terminal colors [utils.py:77]().

Log records are categorized using constants like `LOG_TYPE_STRING` and `LOG_TYPE_INFO` [utils.py:8-9](). When a mock environment creates or intercepts a significant string, it attaches fully-qualified function name (fqfn) attributes to the record, allowing `LogHandler` to prepend attribution details directly to the console output [utils.py:78-82]().

For details, see [LogHandler and String Dumping](#5.1).

Sources: `utils.py:8-9`, `utils.py:71-86`

---

## 5.2 JSON Output Mode

To facilitate automated analysis pipelines, Katalina provides `JsonFormatter`, a custom `logging.Formatter` that serializes log records into structured JSON objects [utils.py:11-70](). 

`JsonFormatter` translates log record attributes using configurable format dictionaries (`fmt_dict`), handles timestamps, stack traces, and exception info, and normalizes custom metadata types such as string allocation logs and fqfn properties [utils.py:20-69](). Command-line flags wire this formatter across the logger instances to switch output modes seamlessly.

For details, see [JSON Output Mode](#5.2).

Sources: `utils.py:11-70`

```mermaid
graph TD
    subgraph "Formatting Pipeline"
        Rec["logging.LogRecord"] --> Check{"JsonFormatter enabled?"}
        Check -->|Yes| JF["utils.py:JsonFormatter.format"]
        Check -->|No| LH["utils.py:LogHandler.emit"]
        JF --> Parse["utils.py:JsonFormatter.formatMessage"]
        Parse --> Dump["json.dumps()"]
        LH --> Color["zlib.adler32 colorize"]
    end
```
Sources: `utils.py:11-86`

---


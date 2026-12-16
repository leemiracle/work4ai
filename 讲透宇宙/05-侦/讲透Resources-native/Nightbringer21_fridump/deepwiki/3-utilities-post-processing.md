<!-- source: DeepWiki mcp.deepwiki.com · repo Nightbringer21/fridump · page 3 Utilities & Post-Processing · fetched 2026-11-16 -->

# Utilities & Post-Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils.py](utils.py)

</details>



The `utils.py` module supplies shared helper functions across `fridump`, managing terminal output updates, post-processing memory dumps for readable ASCII strings, and handling asynchronous messages emitted by the Frida runtime agent. 

```mermaid
graph TD
    TerminalProgressBar["Terminal Progress Bar"] -->|invokes| printProgress["utils.py:printProgress"]
    StringExtraction["ASCII String Extraction"] -->|invokes| strings["utils.py:strings"]
    MessageLogging["Frida Message Handler"] -->|invokes| on_message["utils.py:on_message"]
```
Sources: [utils.py:9-33]()

For specific implementation mechanics, see the child pages:
- [Strings Extraction](#3.1)
- [Progress Reporting & Logging](#3.2)

---

## 3.1 Strings Extraction

Post-processing memory dumps to isolate human-readable text is handled by the `utils.py:strings` function `[utils.py:20-30]()`. When enabled via the `-s` flag, this routine scans generated binary dump files, uses regular expressions to match printable character sequences followed by null terminators, and compiles the results into a centralized file.

For detailed information on regex patterns, minimum length thresholds, and output formats, see [Strings Extraction](#3.1).

Sources: [utils.py:20-30]()

---

## 3.2 Progress Reporting & Logging

To keep users informed during long memory dump operations, `utils.py` provides real-time terminal feedback via `utils.py:printProgress` `[utils.py:9-17]()`. This helper calculates completion percentages and renders a dynamic ASCII progress bar directly to standard output. 

Additionally, asynchronous communication from the injected Frida agent is managed by `utils.py:on_message` `[utils.py:32-33]()`, which intercepts and logs payloads received during script execution.

```mermaid
graph LR
    DumpFile["Binary Dump File"] -->|read by| stringsFunc["utils.py:strings"]
    stringsFunc -->|appends to| StringsTxt["strings.txt"]
    MemoryTask["Memory Dump Task"] -->|updates counter| progressFunc["utils.py:printProgress"]
    progressFunc -->|writes to| Terminal["Terminal Standard Output"]
```
Sources: [utils.py:9-33]()

For detailed information on logging levels, verbose configuration, and terminal progress indicators, see [Progress Reporting & Logging](#3.2).

Sources: [utils.py:9-33]()

---


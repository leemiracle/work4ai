<!-- source: DeepWiki mcp.deepwiki.com · repo PDFMathTranslate/PDFMathTranslate · page 10 Troubleshooting · fetched 2026-11-19 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/ADVANCED.md](docs/ADVANCED.md)
- [docs/APIS.md](docs/APIS.md)
- [docs/PROXY_CONFIGURATION.md](docs/PROXY_CONFIGURATION.md)
- [pdf2zh/backend.py](pdf2zh/backend.py)
- [pdf2zh/doclayout.py](pdf2zh/doclayout.py)

</details>



This document provides solutions to common issues encountered when installing, configuring, and using PDFMathTranslate. It covers installation problems, network connectivity issues, translation errors, PDF compatibility challenges, font rendering problems, and service-specific failures.

For information about configuring translation services, see [Service Configuration](#4.1). For advanced usage options, see [Advanced Configuration](#6). For API integration issues, see [Python API](#3.5) and [HTTP API](#3.4).

---

## Installation Issues

### Python Version Compatibility

PDFMathTranslate requires Python 3.11 or 3.12. Installation will fail with incompatible versions.

**Symptom:**
```bash
ERROR: Package 'pdf2zh' requires a different Python: 3.9.0 not in '>=3.11,<=3.12'
```

**Solution:**
Install a compatible Python version and use it explicitly:

```bash
# Using uv with specific Python version
pip install uv
uv tool install --python 3.12 pdf2zh

# Or use pip with correct version
pip install pdf2zh
```

**Sources:** [README.md:97-120]()

### Windows Visual C++ Runtime Missing

On Windows, the executable or ONNX runtime may fail to launch without the Visual C++ Redistributable.

**Symptom:**
- `pdf2zh.exe` does not start.
- Error dialog: "The code execution cannot proceed because VCRUNTIME140.dll was not found".
- Console error: `OSError: Microsoft Visual C++ Redistributable is not installed`.

**Solution:**
Download and install [vc_redist.x64.exe](https://aka.ms/vs/17/release/vc_redist.x64.exe), then restart the application.

**Sources:** [README.md:166-169](), [pdf2zh/doclayout.py:10-19]()

---

## Network and Model Download Issues

### AI Model Download Failures

The DocLayout-YOLO ONNX model is required for layout analysis. Network restrictions may prevent automatic downloading.

**Symptom:**
```bash
Cannot connect to Hugging Face Hub
OSError: We couldn't connect to 'https://huggingface.co' to load this model
```

**Solution 1 - Use Mirror (China Users):**
Set the `HF_ENDPOINT` environment variable before running:
```bash
# Linux/macOS
export HF_ENDPOINT=https://hf-mirror.com
# Windows CMD
set HF_ENDPOINT=https://hf-mirror.com
```

**Solution 2 - Manual Model Selection:**
If you have a local ONNX model, you can specify it via the `--onnx` flag.

**Sources:** [pdf2zh/doclayout.py:8-129](), [README.md:224-241]()

---

## Translation Service Errors

### Proxy and Custom Endpoint Issues

When using OpenAI-compatible proxies (like Grok or local Ollama), configuration errors in `config.json` or environment variables are common.

```mermaid
graph TD
    subgraph "Configuration Space"
        A["config.json (~/.config/PDFMathTranslate/)"]
        B["Environment Variables"]
        C["CLI Arguments"]
    end

    subgraph "Code Entity Space"
        D["ConfigManager [pdf2zh/config.py]"]
        E["BaseTranslator [pdf2zh/translator.py]"]
        F["OpenAIlikedTranslator [pdf2zh/translator.py]"]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    
    style F stroke-width:2px
```
**Sources:** [pdf2zh/config.py:1-50](), [pdf2zh/translator.py:1-100](), [docs/PROXY_CONFIGURATION.md:1-35]()

### Common Proxy Errors

| Error Message | Cause | Solution |
|--------------|---------|-------|
| `'str' object has no attribute 'choices'` | Proxy returns streaming format but code expects non-streaming. | Set `*_STREAM` to `"false"` in config. [docs/PROXY_CONFIGURATION.md:91-100]() |
| `Model not found` | Proxy doesn't recognize the model name. | Verify model name via `/v1/models` endpoint. [docs/PROXY_CONFIGURATION.md:79-89]() |
| `Connection error` or `404` | Incorrect Base URL. | Ensure URL ends with `/v1`. [docs/PROXY_CONFIGURATION.md:102-111]() |

---

## PDF Compatibility and Rendering

### Compatibility Mode

Some PDFs use non-standard structures that cause parsing failures in the default engine.

**Solution:** Use the `--compatible` (or `-cp`) flag to enable fallback parsing strategies.
```bash
pdf2zh document.pdf --compatible
```
**Sources:** [README.md:266](), [docs/ADVANCED.md:255-259]()

### Font Rendering (Boxes/Squares)

**Symptom:** Output PDF shows boxes (□) instead of characters.
**Cause:** The default font doesn't support the target language.

**Solution:** Specify a font that supports the character set (e.g., Source Han Serif for CJK).
```bash
export NOTO_FONT_PATH=/path/to/font.ttf
pdf2zh document.pdf -lo zh
```
**Sources:** [docs/ADVANCED.md:222-244]()

---

## Translation Cache Issues

The SQLite cache stores results to save costs and time. If translations are "stuck" on old versions, the cache may need clearing.

**Location:** `~/.cache/pdf2zh/cache.v1.db`

**Commands:**
- **Ignore for one run:** `pdf2zh document.pdf --ignore-cache`
- **Clear cache:** Delete the file in `~/.cache/pdf2zh/`

**Sources:** [docs/ADVANCED.md:16-16](), [docs/ADVANCED.md:265-274]()

---

## HTTP API and Backend Issues

The HTTP API relies on a Flask/Celery/Redis stack.

```mermaid
sequenceDiagram
    participant C as Client (curl)
    participant F as flask_app [pdf2zh/backend.py]
    participant R as Redis Broker
    participant W as celery_app [pdf2zh/backend.py]
    participant T as translate_stream [pdf2zh/__init__.py]

    C->>F: POST /v1/translate
    F->>R: Enqueue Task
    R->>W: Fetch Task
    W->>T: Execute Translation
    T-->>W: Return Bytes
    W->>R: Store Result
    C->>F: GET /v1/translate/<id>
    F->>R: Check Status
    F-->>C: Status: SUCCESS
```
**Sources:** [pdf2zh/backend.py:12-100](), [docs/APIS.md:41-94]()

**Common Backend Failures:**
1. **Redis not running:** Flask will fail to submit tasks. Ensure `redis-server` is active.
2. **Worker not started:** Tasks will stay in `PENDING` state. Run `pdf2zh --celery worker`.
3. **Task failed:** Check worker logs. Often due to missing environment variables for the selected service.

**Sources:** [docs/APIS.md:41-94](), [pdf2zh/backend.py:12-36]()

---


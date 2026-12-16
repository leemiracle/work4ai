<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/r2ai · page 11 Troubleshooting and FAQ · fetched 2026-11-16 -->

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [Makefile](Makefile)
- [README.md](README.md)
- [src/README.md](src/README.md)
- [src/apikeys.c](src/apikeys.c)
- [src/http.c](src/http.c)
- [src/http/curl.inc.c](src/http/curl.inc.c)
- [src/http/libcurl.inc.c](src/http/libcurl.inc.c)
- [src/http/pwsh.inc.c](src/http/pwsh.inc.c)
- [src/http/r2.inc.c](src/http/r2.inc.c)
- [src/llm.c](src/llm.c)
- [src/main.c](src/main.c)
- [src/r2ai.1](src/r2ai.1)
- [src/r2ai_priv.h](src/r2ai_priv.h)
- [src/wizard.c](src/wizard.c)

</details>



This page documents common problems encountered when using r2ai, their root causes, diagnostic procedures, and solutions. It covers installation failures, configuration issues, runtime errors, and platform-specific problems. For general usage instructions, see [Getting Started](#2). For configuration details, see [Configuration](#2.2). For auto mode behavior, see [Auto Mode and ReAct Agent](#3.3).

---

## Installation Problems

### Plugin Not Loading

**Symptom**: Running `r2ai` command in radare2 shows "invalid command" or no response.

**Diagnosis**:
```console
$ r2 -
[0x00000000]> r2ai -h
Invalid command 'r2ai'
```

**Common Causes**:

1. **Plugin not installed**: Check if the shared library exists. r2pm usually installs to `~/.local/share/radare2/plugins/`.
2. **Wrong radare2 version**: r2ai requires a modern version of radare2 (e.g., 6.0.4). The CI environment specifically targets version 6.0.4 [[.github/workflows/ci.yml:4-4]]().
3. **Build system issues**: If building from source, ensure radare2 development files are installed. The build expects `r_core` and other radare2 libraries [[Makefile:1-7]]().

**Solutions**:

- **Via r2pm** (recommended):
  ```console
  $ r2pm -Uci r2ai
  $ r2pm -Uci decai
  ```
  [[README.md:61-66]]()

- **Manual install after build**:
  ```console
  $ make
  $ make user-install
  ```
  [[src/README.md:9-12]]()

- **Check radare2 version**:
  ```console
  $ r2 -v
  radare2 6.0.4 ...
  ```

Sources: [[.github/workflows/ci.yml:4-4]](), [[README.md:61-66]](), [[src/README.md:9-12]]()

---

### Build Failures

**Symptom**: Compilation errors during `make` or `meson compile`.

#### Dependency Resolution Flowchart

```mermaid
graph TD
    Start["Build Attempt"] --> CheckEnv["Check R2V Environment<br/>(6.0.4)"]
    CheckEnv --> OS{"Operating System?"}
    
    OS -->|Linux| InstallDeb["Install radare2_6.0.4_amd64.deb<br/>and radare2-dev_6.0.4_amd64.deb"]
    OS -->|macOS| InstallSrc["git clone radare2<br/>sys/install.sh"]
    OS -->|Windows| InstallZip["Download radare2-6.0.4-w64.zip<br/>Expand to C:/radare2"]
    
    InstallDeb --> BuildSys{"Build System?"}
    InstallSrc --> BuildSys
    InstallZip --> BuildSys
    
    BuildSys -->|Make| RunMake["make -C src"]
    BuildSys -->|Meson| RunMeson["meson setup build<br/>-Dr2_prefix=C:/radare2"]
    
    RunMake --> Artifacts["Generate r2ai.so / r2ai.dylib"]
    RunMeson --> Artifacts
```

**Common Errors**:

1. **"r_core not found"**: Missing radare2 development files or wrong prefix. On Windows, use `-Dr2_prefix` with Meson [[.github/workflows/ci.yml:87-87]]().
2. **"undefined reference to r_core_*"**: Linker can't find radare2 libraries.
3. **CURL errors**: Build requires a C compiler and radare2 with stream HTTP APIs or fallback to system `curl` [[src/README.md:7-8]]().

**Solutions by Build System**:

**Make** [[Makefile:1-7]]():
```console
$ make clean
$ make
$ make user-install
```

**Meson** [[.github/workflows/ci.yml:74-89]]():
```console
# Unix
$ cd src
$ meson setup build
$ meson compile -C build

# Windows (PowerShell)
$ cd src
$ meson setup build --backend ninja --prefix="C:\radare2" -Dr2_prefix="C:\radare2"
$ meson compile -C build
```

Sources: [[.github/workflows/ci.yml:37-89]](), [[Makefile:1-7]](), [[src/README.md:7-8]]()

---

## Configuration Errors

### API Key Not Found

**Symptom**: Error messages about missing API keys when running queries.
```
ERROR: No API key found for the openai provider. Use r2ai -K
```

**Diagnosis**: The provider lookup attempts to find API keys in environment variables or the central configuration file `~/.config/r2ai/apikeys.txt` [[src/llm.c:87-87]]().

**API Key Resolution by Provider**:

| Provider | Environment Variable | Config Key in `apikeys.txt` |
|----------|---------------------|-----------------------------|
| OpenAI | `OPENAI_API_KEY` | `OpenAI=...` |
| Anthropic | `ANTHROPIC_API_KEY` | `Anthropic=...` |
| Gemini | `GEMINI_API_KEY` | `Gemini=...` |

**Solutions**:

```bash
# Option 1: Environment variable
export ANTHROPIC_API_KEY=sk-ant-api03-...
[[README.md:76-78]]()

# Option 2: Interactive Editor
r2ai -K
[[src/main.c:22-22]](), [[src/apikeys.c:18-35]]()
```

Sources: [[src/llm.c:87-87]](), [[README.md:76-78]](), [[src/main.c:22-22]](), [[src/apikeys.c:18-35]]()

---

### Invalid Provider or Model

**Symptom**: Error when setting provider or model.
```
ERROR: Unknown provider: gpt4
```

**Diagnosis**: The `r2ai_get_provider` function validates provider names against a static registry [[src/llm.c:26-36]]().

**Configuration Validation Flow**:

```mermaid
graph LR
    UserCmd["r2ai -p PROVIDER"] --> GetProv["r2ai_get_provider(name)"]
    GetProv --> Registry{"Registry Check<br/>(src/llm.c:7-24)"}
    Registry -->|Match| Found["Return R2AIProvider<br/>(api_type, url, req_key)"]
    Registry -->|No Match| Error["R_LOG_ERROR<br/>'Unknown provider'"]
    
    UserCmdModel["r2ai -m MODEL"] --> SetModel["r_config_set('r2ai.model')"]
    SetModel --> FetchModels["r2ai_fetch_available_models"]
    FetchModels --> API["HTTP GET /models<br/>(src/llm.c:194)"]
```

**List Valid Options**:

```console
# List all providers (see Registry):
openai, gemini, anthropic, claude, ollama, xai, groq, etc.
[[src/llm.c:7-24]]()

# Fetch models for current provider:
[0x00000000]> r2ai -m
[[src/main.c:14-14]]()
```

Sources: [[src/llm.c:7-36]](), [[src/llm.c:194-201]](), [[src/main.c:14-14]]()

---

## Runtime Errors

### HTTP Request Failures

**Symptom**: Timeouts, connection refused, or "Cannot find a valid http backend".

#### HTTP Error Handling Flow

```mermaid
graph TD
    Request["r2ai_http_request<br/>(src/http.c:184)"] --> Select["select_backend<br/>(src/http.c:144)"]
    Select -->|Unix| LibCurl["libcurl / system curl"]
    Select -->|Windows| Pwsh["powershell / r2curl"]
    Select -->|Fallback| Socket["socket_http_*"]
    
    Request --> RetryLoop["Retry Loop<br/>(max_retries)"]
    RetryLoop --> CheckInt["Check r2ai_http_interrupted<br/>(SIGALRM/SIGINT)"]
    CheckInt -->|Interrupted| Fail["Return -1"]
    
    RetryLoop --> CheckCode{"HTTP Code"}
    CheckCode -->|429/5xx| Backoff["sleep_retry<br/>(exponential backoff)"]
    Backoff --> RetryLoop
    CheckCode -->|200| Success["Return body"]
```

**Configuration Parameters** [[src/http.c:12-29]]():

| Variable | Default | Description |
|----------|---------|-------------|
| `r2ai.http.timeout` | 120 | HTTP timeout in seconds |
| `r2ai.http.max_retries` | 10 | Maximum retry attempts |
| `r2ai.http.max_backoff` | 30 | Maximum backoff time |
| `r2ai.http.backend` | auto | Backend: libcurl, system, socket, pwsh |

**Solutions**:

1. **Timeout**: Increase timeout for slow models via `r2ai -e http.timeout=300`.
2. **Rate Limiting**: The HTTP layer implements exponential backoff automatically [[src/http.c:50-56]]().
3. **Backend Issues**: On Windows, if `powershell` fails, r2ai may fallback to `r2curl` [[src/http.c:176-179]]().

Sources: [[src/http.c:12-202]]()

---

## Frequently Asked Questions

### How do I debug HTTP requests?
You can set the log level to debug to see backend selection and PowerShell commands on Windows [[src/http.c:156-156]](), [[src/http/pwsh.inc.c:94-94]]().

### How do I use a custom base URL?
Use `r2ai -b <url>` or `r2ai -e baseurl=<url>`. This is useful for local providers like LM Studio or Ollama [[src/main.c:16-16]](), [[src/llm.c:176-190]]().

### Why is my API key not being recognized?
Ensure the provider name in `apikeys.txt` matches the internal name (case-insensitive) and that there is an `=` sign separating the provider from the key [[src/apikeys.c:59-83]]().

### How do I enter the interactive setup wizard?
Run `r2ai -w` from the command line or within radare2 [[src/main.c:23-23]](), [[src/README.md:47-47]]().

Sources: [[src/main.c:16-23]](), [[src/llm.c:176-190]](), [[src/apikeys.c:59-83]](), [[src/http/pwsh.inc.c:94-94]]()

---


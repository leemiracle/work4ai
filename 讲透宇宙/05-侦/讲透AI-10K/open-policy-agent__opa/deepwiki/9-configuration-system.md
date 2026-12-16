<!-- source: DeepWiki mcp.deepwiki.com · repo open-policy-agent/opa · page 9 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config.go](config/config.go)
- [internal/config/config.go](internal/config/config.go)
- [internal/config/config_test.go](internal/config/config_test.go)
- [internal/strvals/doc.go](internal/strvals/doc.go)
- [internal/strvals/parser.go](internal/strvals/parser.go)
- [internal/strvals/parser_test.go](internal/strvals/parser_test.go)

</details>



## Purpose and Scope

The Configuration System manages how OPA loads, processes, and applies runtime configuration from various sources including files, environment variables, and command-line parameters. It handles service definitions for external communication, authentication mechanisms, and deployment-specific settings.

For information about plugin configuration and lifecycle management, see [Plugin Architecture](#7.1). For bundle configuration specifics, see [Bundle Management](#8). For server-specific settings, see [Server Architecture](#4.1).

---

## Configuration File Format

OPA accepts configuration in YAML or JSON format. Configuration files define services, plugins, decision logging, bundle sources, and other runtime behaviors.

**Basic Configuration Structure:**

```yaml
services:
  acmecorp:
    url: https://example.com/api/v1
    credentials:
      bearer:
        token: "secret-token"

bundles:
  authz:
    service: acmecorp
    resource: bundles/http/example/authz.tar.gz

decision_logs:
  service: acmecorp
  reporting:
    min_delay_seconds: 300
    max_delay_seconds: 600
```

Configuration files can be specified at runtime using the `--config` or `-c` flag when starting OPA.

Sources: [internal/config/config_test.go:312-358]()

---

## Configuration Loading Pipeline

### Load Function

The `config.Load()` function implements a three-stage loading pipeline that processes base files and applies overrides.

```mermaid
graph TB
    ConfigFile["Configuration File<br/>(YAML/JSON)"]
    EnvSub["subEnvVars()<br/>Environment Variable Substitution"]
    BaseConf["Base Configuration<br/>map[string]any"]
    OverrideArgs["--set Parameters<br/>(strvals.ParseInto)"]
    OverrideFiles["--set-file Parameters<br/>(strvals.ParseIntoFile)"]
    OverrideConf["Override Configuration<br/>map[string]any"]
    Merge["mergeValues()<br/>Recursive merge"]
    Final["Final Configuration<br/>(YAML bytes)"]
    
    ConfigFile --> EnvSub
    EnvSub --> BaseConf
    OverrideArgs --> OverrideConf
    OverrideFiles --> OverrideConf
    BaseConf --> Merge
    OverrideConf --> Merge
    Merge --> Final
```

**Stage 1: File Loading and Environment Substitution**

Configuration files are read from disk and processed through `subEnvVars()` to replace `${VARIABLE_NAME}` placeholders with environment variable values.

Sources: [internal/config/config.go:80-97]()

**Stage 2: Override Processing**

Command-line overrides are parsed using the `strvals` package and merged into an override configuration map. `--set` uses `strvals.ParseInto` for string values, while `--set-file` uses `strvals.ParseIntoFile` to read content from disk.

Sources: [internal/config/config.go:99-119](), [internal/strvals/parser.go:72-85]()

**Stage 3: Recursive Merging**

The `mergeValues()` function recursively merges the override configuration into the base configuration, preferring override values when keys conflict.

Sources: [internal/config/config.go:121-125](), [internal/config/config.go:160-184]()

### Configuration Merge Behavior

| Scenario | Base Value | Override Value | Result |
|----------|------------|----------------|--------|
| New key | (none) | `"value"` | `"value"` |
| Simple override | `"old"` | `"new"` | `"new"` |
| Nested map merge | `{a: 1, b: 2}` | `{b: 3, c: 4}` | `{a: 1, b: 3, c: 4}` |
| List replacement | `[1, 2, 3]` | `[4, 5]` | `[4, 5]` |

Sources: [internal/config/config.go:160-184](), [internal/config/config_test.go:135-309]()

---

## Environment Variable Substitution

### Substitution Syntax

Configuration files support environment variable substitution using the `${VAR_NAME}` syntax. During loading, the `subEnvVars()` function replaces these placeholders with actual environment values.

**Example Configuration:**

```yaml
services:
  - name: acmecorp
    url: ${SERVICE_URL}
    credentials:
      bearer:
        token: "${BEARER_TOKEN}"
```

### Substitution Rules

```mermaid
graph LR
    Input["Configuration String"]
    Regex["envRegex<br/>${.*}"]
    Lookup["os.LookupEnv()"]
    Found{"Variable<br/>Found?"}
    Replace["Replace with value"]
    Keep["Keep ${...} as-is"]
    Output["Processed String"]
    
    Input --> Regex
    Regex --> Lookup
    Lookup --> Found
    Found -->|Yes| Replace
    Found -->|No| Keep
    Replace --> Output
    Keep --> Output
```

**Behavior:**
- **Undefined variables:** Preserved as-is (e.g., `${UNDEFINED}` remains `${UNDEFINED}`)
- **Empty variables:** Replaced with empty string (`""`)
- **Special case:** `${}` (empty variable name) becomes `""`

Sources: [internal/config/config.go:129-157](), [internal/config/config_test.go:26-133]()

---

## Command-Line Configuration Overrides

### Strvals Format

OPA uses the "strvals" format (derived from Helm) for command-line configuration overrides. This format provides a compact syntax for setting nested configuration values.

**Basic Syntax:**

| Format | Equivalent YAML |
|--------|----------------|
| `key=value` | `key: value` |
| `outer.inner=value` | `outer:`<br/>&nbsp;&nbsp;`inner: value` |
| `list[0]=value` | `list:`<br/>&nbsp;&nbsp;`- value` |
| `key={a,b,c}` | `key: [a, b, c]` |

### Strvals Parser Architecture

```mermaid
graph TB
    Input["Strvals String<br/>key1=val1,key2=val2"]
    Scanner["bytes.Buffer<br/>Scanner"]
    Parser["parser.parse()"]
    Key["key(data)<br/>Parse key path"]
    Index{"keyIndex()<br/>Array Index?"}
    Dot{"last == '.'<br/>Nested Object?"}
    Equals{"last == '='<br/>Value Assignment?"}
    Val["val()<br/>Parse value"]
    ValList["valList()<br/>Parse {a,b,c}"]
    TypedVal["typedVal()<br/>Convert types"]
    Output["map[string]any<br/>Configuration"]
    
    Input --> Scanner
    Scanner --> Parser
    Parser --> Key
    Key --> Index
    Index -->|Yes [n]| Key
    Index -->|No| Dot
    Dot -->|Yes .| Key
    Dot -->|No| Equals
    Equals -->|Yes =| Val
    Equals -->|Yes =| ValList
    Val --> TypedVal
    ValList --> TypedVal
    TypedVal --> Output
```

Sources: [internal/strvals/parser.go:46-95](), [internal/strvals/parser.go:121-211](), [internal/strvals/doc.go:16-32]()

### Type Inference

The `typedVal()` function automatically infers types during parsing:

| Input | Type | Parsed Value |
|-------|------|--------------|
| `key=true` | boolean | `true` |
| `key=false` | boolean | `false` |
| `key=null` | empty map | `map[string]any{}` |
| `key=123` | int64 | `123` |
| `key=0123` | string | `"0123"` (leading zero) |
| `key=text` | string | `"text"` |

Sources: [internal/strvals/parser.go:112](), [internal/strvals/parser_test.go:100-181]()

---

## Service Configuration

### Service Definition Structure

Services define remote endpoints that OPA communicates with for bundles, decision logs, status updates, and discovery. The `ServiceOptions` struct encapsulates parameters for parsing these definitions.

Sources: [internal/config/config.go:26-34]()

### Service Parsing Modes

The `ParseServicesConfig()` function accepts services in two formats to accommodate different deployment tools (like Helm):

**Array Format (standard):**
```yaml
services:
  - name: acmecorp
    url: https://example.com
```

**Map Format (Helm-friendly):**
```yaml
services:
  acmecorp:
    url: https://example.com
```

Both formats utilize `rest.New` to instantiate named service clients.

Sources: [internal/config/config.go:40-75]()

### Service Client Creation

```mermaid
sequenceDiagram
    participant Caller
    participant PSC as ParseServicesConfig
    participant RN as rest.New
    participant RC as rest.Client
    
    Caller->>PSC: ServiceOptions
    PSC->>RN: config, keys, options...
    Note over RN: Configures TLS, Logger,<br/>Auth, and Tracing
    RN-->>PSC: rest.Client
    PSC-->>Caller: map[string]rest.Client
```

Sources: [internal/config/config.go:46-68]()

---

## Child Pages

For detailed documentation on specific configuration subsystems, see the following pages:

- [Configuration Loading](#9.1) — Detailed look at `config.Load`, `--set`/`--set-file` mechanics, and the `strvals` parser implementation.
- [REST Client Configuration](#9.2) — Deep dive into `rest.Client`, TLS settings, and the authentication plugin system.
- [AWS Integration](#9.3) — Technical details on AWS SigV4/SigV4a signing, KMS integration, and credential providers.
- [Deployment Patterns](#9.4) — Reference configurations for sidecars, standalone servers, and Kubernetes admission controllers.

---

## Related Systems

- **Plugin System**: See [Plugin Architecture](#7.1) for how plugins consume configuration.
- **Bundle Management**: See [Bundle Structure](#8.1) for bundle-specific configuration.
- **Server Runtime**: See [Runtime System](#4.2) for how configuration affects server initialization.
- **Discovery**: See [Discovery Plugin](#7.5) for dynamic configuration updates.

Sources: [config/config.go:12-19](), [internal/config/config.go:1-184](), [internal/strvals/parser.go:1-95]()

---


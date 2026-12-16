<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/subfinder · page 4 API Key Configuration · fetched 2026-11-19 -->

# API Key Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pkg/runner/config.go](pkg/runner/config.go)
- [pkg/runner/options.go](pkg/runner/options.go)
- [pkg/subscraping/types.go](pkg/subscraping/types.go)

</details>



## Purpose and Scope

This document describes how to configure API keys for subfinder's data sources. Many of subfinder's 46+ sources require authentication via API keys to access their services. This page covers the configuration file format, environment variable naming conventions, the key distribution mechanism, and provides a high-level overview of how keys are handled.

For information about general configuration options (resolvers, timeouts, output settings), see [Configuration System](#2.1). For details about how sources use these keys during enumeration, see [Source Implementations](#3.3).

---

## Overview

Subfinder supports two primary methods for providing API keys to sources:

1.  **`provider-config.yaml` file** - A YAML configuration file that maps source names to API key arrays.
2.  **Environment variables** - Individual environment variables following the pattern `{SOURCENAME}_API_KEY`.

The key distribution system reads from both sources and provides the keys to each data source implementation via the `subscraping.Source` interface.

Sources: [pkg/runner/config.go:1-56](), [pkg/passive/sources.go:177-184]()

---

## Configuration Architecture

The following diagram illustrates the high-level flow of API keys from configuration sources to individual source implementations within `subfinder`.

### API Key Configuration Flow
```mermaid
flowchart TD
    subgraph "Configuration Inputs"
        A[("`provider-config.yaml`")]
        B[("Environment Variables<br/>`{SOURCENAME}_API_KEY`")]
    end

    subgraph "Subfinder Core"
        C["`runner.Options.ProviderConfig`<br/>(Path to config file)"]
        D["`runner.UnmarshalFrom()`<br/>`pkg/runner/config.go:38-55`"]
        E["`passive.New()`<br/>`pkg/passive/sources.go:128-190`"]
        F["`subscraping.Source.AddApiKeys()`<br/>`pkg/subscraping/types.go:73`"]
    end

    subgraph "Source Implementations"
        G["Individual `subscraping.Source` instances<br/>(e.g., `github.Source`, `shodan.Source`)"]
        H["Internal `apiKeys []string` field"]
        I["`subscraping.PickRandom()`<br/>(Key selection for requests)"]
    end

    A -- "Path specified by -pc or env var" --> C
    C -- "Read file" --> D
    D -- "Injects keys into sources" --> F
    B -- "Read by `passive.New()`" --> E
    E -- "Injects keys into sources" --> F
    F -- "Stores keys" --> H
    H -- "Used by `Run()` method" --> I
    I -- "API Key for request" --> G
```
**Configuration Loading Flow**: The system first attempts to load keys from `provider-config.yaml` via `UnmarshalFrom()` [pkg/runner/config.go:38-55](), then supplements with environment variables in `passive.New()` [pkg/passive/sources.go:177-184](). Both methods call `AddApiKeys()` [pkg/subscraping/types.go:73]() on sources that require them.

Sources: [pkg/runner/config.go:15-55](), [pkg/passive/sources.go:177-184](), [pkg/subscraping/types.go:36-77]()

---

## Provider Configuration File

### File Location

The provider configuration file is typically located at:
-   Linux/macOS: `$HOME/.config/subfinder/provider-config.yaml`
-   Windows: `%USERPROFILE%\.config\subfinder\provider-config.yaml`

The default location is defined by `defaultProviderConfigLocation` [pkg/runner/options.go:29](). This location can be overridden using:
-   The `-pc` / `--provider-config` CLI flag [pkg/runner/options.go:94]()
-   The `SUBFINDER_PROVIDER_CONFIG` environment variable [pkg/runner/options.go:29]()

Sources: [pkg/runner/options.go:27-30]()

### File Format

The `provider-config.yaml` file uses a simple YAML structure mapping lowercase source names to arrays of API keys.

```yaml
alienvault: []
bevigil:
  - api_key_here
binaryedge: []
c99:
  - api_key_1
  - api_key_2
censys:
  - api_id:api_secret
chaos:
  - pdcp_api_key
facebook:
  - app_id:app_secret
github:
  - ghp_token1
  - ghp_token2
shodan:
  - shodan_api_key
virustotal:
  - vt_api_key
```

**Key Points**:
-   Source names must be lowercase.
-   Each source accepts an array of keys (for rotation/redundancy).
-   Empty arrays (`[]`) indicate the source requires keys but none are configured.
-   Some sources require composite credentials (e.g., `censys` uses `id:secret` format).

Sources: [pkg/runner/config.go:26-34]()

### Generating a Template

Subfinder can generate a template `provider-config.yaml` file containing all sources that require API keys. This is done by running `subfinder` with the `-lpc` flag (List Provider Config).

```bash
subfinder -lpc
```

This command creates a file with empty arrays for all sources where `KeyRequirement()` [pkg/subscraping/types.go:67]() indicates `RequiredKey` or `OptionalKey`, as implemented in `createProviderConfigYAML()` [pkg/runner/config.go:15-38]().

Sources: [pkg/runner/config.go:15-38](), [pkg/subscraping/types.go:67]()

---

## Key Loading and Distribution

### Provider Config Loading

The `UnmarshalFrom()` function [pkg/runner/config.go:38-53]() reads the `provider-config.yaml` file and distributes keys to sources.

### `UnmarshalFrom()` Key Loading Process
```mermaid
sequenceDiagram
    participant Runner as "runner.Runner"
    participant UnmarshalFrom as "UnmarshalFrom()<br/>`pkg/runner/config.go:38-53`"
    participant LoadProviderConfig as "loadProviderConfig()<br/>`pkg/runner/config.go:55-65`"
    participant FileUtil as "fileutil.SubstituteConfigFromEnvVars()<br/>`pkg/runner/config.go:56`"
    participant YAMLDecoder as "yaml.NewDecoder().Decode()"
    participant AllSources as "passive.AllSources"
    participant Source as "subscraping.Source"
    
    Runner->>UnmarshalFrom: Call `UnmarshalFrom(configFilePath)`
    UnmarshalFrom->>LoadProviderConfig: Call `loadProviderConfig(configFilePath)`
    LoadProviderConfig->>FileUtil: Read file and substitute environment variables
    FileUtil-->>LoadProviderConfig: `io.Reader` with substituted content
    LoadProviderConfig->>YAMLDecoder: Decode `io.Reader` into `sourceApiKeysMap`
    YAMLDecoder-->>LoadProviderConfig: `map[string][]string` (sourceName -> API keys)
    LoadProviderConfig-->>UnmarshalFrom: `sourceApiKeysMap`
    
    loop For each `source` in `passive.AllSources`
        UnmarshalFrom->>Source: `source.Name()`
        UnmarshalFrom->>Source: `source.AddApiKeys(apiKeys)` if keys exist for source
        Note over Source: Internal `apiKeys` field is populated
    end
```

**Environment Variable Substitution**: The `fileutil.SubstituteConfigFromEnvVars()` function [pkg/runner/config.go:56]() allows embedding environment variables in the YAML file using the syntax `${VARIABLE_NAME}`. This enables dynamic configuration of API keys within the YAML file.

Sources: [pkg/runner/config.go:38-65]()

### Environment Variable Loading

In addition to the `provider-config.yaml` file, `passive.New()` [pkg/passive/sources.go:128-190]() automatically checks for environment variables.

```go
// From pkg/passive/sources.go:177-184
for _, source := range sources {
    if source.NeedsKey() { // Deprecated: Use KeyRequirement()
        if apiKey := os.Getenv(fmt.Sprintf("%s_API_KEY", strings.ToUpper(source.Name()))); apiKey != "" {
            source.AddApiKeys([]string{apiKey})
        }
    }
}
```

**Environment Variable Format**: `{SOURCENAME}_API_KEY` where `SOURCENAME` is the uppercase source name.

Examples:
-   `GITHUB_API_KEY=ghp_token123`
-   `SHODAN_API_KEY=shodan_key456`
-   `VIRUSTOTAL_API_KEY=vt_key789`

**Priority**: Environment variables are loaded **after** `provider-config.yaml`, so they supplement (not replace) file-based configuration. If keys exist in both sources, all keys are added to the source's key pool.

Sources: [pkg/passive/sources.go:177-184]()

---

## Source-Level Key Handling

### The `Source` Interface

All sources implement the `subscraping.Source` interface [pkg/subscraping/types.go:48-77](), which defines the API key contract:

```go
// From pkg/subscraping/types.go:48-77
type Source interface {
	// ... other methods ...
	// KeyRequirement returns the API key requirement level for this source
	KeyRequirement() KeyRequirement

	// NeedsKey returns true if the source requires an API key.
	// Deprecated: Use KeyRequirement() instead for more granular control.
	NeedsKey() bool

	AddApiKeys([]string)
	// ... other methods ...
}
```

The `KeyRequirement()` method [pkg/subscraping/types.go:67]() provides granular control over whether a key is `NoKey`, `OptionalKey`, or `RequiredKey` [pkg/subscraping/types.go:39-45](). The `NeedsKey()` method [pkg/subscraping/types.go:71]() is deprecated in favor of `KeyRequirement()`. The `AddApiKeys()` method [pkg/subscraping/types.go:73]() is responsible for receiving and storing the provided API keys.

Sources: [pkg/subscraping/types.go:39-77]()

### Typical Source Implementation Pattern

Most sources follow this pattern for key handling:

### Source Key Handling
```mermaid
flowchart LR
    subgraph "Source Structure"
        A[/"`Source` struct"/]
        A -- "contains" --> B["`apiKeys []string`"]
    end

    subgraph "Interface Methods"
        C["`KeyRequirement()`<br/>(e.g., returns `RequiredKey`)"]
        D["`AddApiKeys(keys []string)`<br/>(populates `apiKeys` field)"]
    end

    subgraph "Runtime Usage"
        E["`Run()` method execution"]
        E -- "calls" --> F["`subscraping.PickRandom(s.apiKeys, s.Name())`"]
        F -- "returns" --> G{"API Key or empty string"}
        G -- "If empty" --> H["Source is skipped<br/>(e.g., `s.skipped = true`)"]
        G -- "If key exists" --> I["Use key in API request"]
    end

    C --> E
    D --> B
    B --> F
```

**Example from `robtex` source** [pkg/subscraping/sources/robtex/robtext.go:23-53]():
```go
type Source struct {
    apiKeys   []string  // Stores keys
    // ... other fields
}

func (s *Source) KeyRequirement() subscraping.KeyRequirement {
	return subscraping.RequiredKey
}

func (s *Source) AddApiKeys(keys []string) {
    s.apiKeys = keys
}

func (s *Source) Run(ctx context.Context, domain string, session *subscraping.Session) <-chan subscraping.Result {
    // ...
    randomApiKey := subscraping.PickRandom(s.apiKeys, s.Name())
    if randomApiKey == "" {
        s.skipped = true
        return results
    }
    // Use randomApiKey in API requests
}
```

**Key Rotation**: The `subscraping.PickRandom()` function randomly selects a key from the array, enabling simple round-robin distribution when multiple keys are configured.

Sources: [pkg/subscraping/sources/robtex/robtext.go:23-141](), [pkg/subscraping/sources/onyphe/onyphe.go:34-58](), [pkg/subscraping/sources/windvane/windvane.go:36-59]()

---

## Keyed vs Keyless Sources

For a detailed catalog of which sources require, optionally use, or need no API keys, referencing `KeyRequirement` labels and the authentication/no-authentication test suites, see [Keyed vs Keyless Sources](#4.2).

---

## Practical Examples

### Example 1: Basic Configuration File

```yaml
# ~/.config/subfinder/provider-config.yaml
github:
  - ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxx
shodan:
  - SHODAN_API_KEY_HERE
virustotal:
  - VT_API_KEY_HERE
censys:
  - censys_api_id:censys_api_secret
chaos:
  - pdcp_key_from_chaos_dashboard
```

Usage:
```bash
subfinder -d example.com -pc ~/.config/subfinder/provider-config.yaml
```

### Example 2: Using Environment Variables

```bash
export GITHUB_API_KEY=ghp_token123
export SHODAN_API_KEY=shodan_key456
export VIRUSTOTAL_API_KEY=vt_key789

subfinder -d example.com
# Keys are automatically loaded from environment variables
```

### Example 3: Multiple Keys for Load Distribution

```yaml
github:
  - ghp_token_account_1
  - ghp_token_account_2
  - ghp_token_account_3
shodan:
  - shodan_key_1
  - shodan_key_2
```

The `subscraping.PickRandom()` function will randomly select one key per execution, distributing load across multiple API accounts.

### Example 4: Mixed Configuration

```yaml
# provider-config.yaml with environment variable substitution
github:
  - ${GITHUB_TOKEN_1}
  - ${GITHUB_TOKEN_2}
shodan:
  - hardcoded_shodan_key
```

```bash
export GITHUB_TOKEN_1=ghp_first_token
export GITHUB_TOKEN_2=ghp_second_token

# Additional key via environment variable
export VIRUSTOTAL_API_KEY=vt_key

subfinder -d example.com -pc provider-config.yaml
# GitHub gets 2 keys from file substitution
# Shodan gets 1 key from file
# VirusTotal gets 1 key from environment variable
```

Sources: [pkg/runner/config.go:38-42](), [pkg/passive/sources.go:177-184]()

---

## Summary

The API key configuration system in subfinder provides flexible authentication management through:

1.  **Dual Configuration Sources**: YAML files and environment variables both contribute to the key pool.
2.  **Interface-Based Design**: The `subscraping.Source` interface defines `KeyRequirement()` and `AddApiKeys()` for consistent key handling.
3.  **Automatic Distribution**: Keys are automatically distributed to sources during initialization in `UnmarshalFrom()` [pkg/runner/config.go:38-53]() and `passive.New()` [pkg/passive/sources.go:177-184]().
4.  **Load Balancing**: Multiple keys per source enable simple rotation via `subscraping.PickRandom()`.
5.  **Graceful Degradation**: Sources without required keys are skipped rather than causing enumeration failure.

For more detailed information on the `provider-config.yaml` file, including its generation and environment variable substitution, see [Provider Config File](#4.1). For a comprehensive list and categorization of sources based on their API key requirements, see [Keyed vs Keyless Sources](#4.2).

---


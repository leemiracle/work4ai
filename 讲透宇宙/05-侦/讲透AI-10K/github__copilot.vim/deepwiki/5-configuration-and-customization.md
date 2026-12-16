<!-- source: DeepWiki mcp.deepwiki.com · repo github/copilot.vim · page 5 Configuration and Customization · fetched 2026-11-19 -->

# Configuration and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoload/copilot.vim](autoload/copilot.vim)
- [doc/copilot.txt](doc/copilot.txt)

</details>



This section covers all configuration variables, key mapping customization, troubleshooting tools, and platform-specific requirements for copilot.vim. The material is organized as follows:

- **[Configuration Options (5.1)](#5.1)** — Full reference for every `g:` and `b:` variable
- **[Advanced Customization (5.2)](#5.2)** — Rebinding keys, per-filetype and per-buffer control, `copilot#Accept()` fallbacks
- **[Troubleshooting (5.3)](#5.3)** — `:Copilot status`, the log buffer, `g:copilot_debug`
- **[Platform-Specific Notes (5.4)](#5.4)** — Windows, proxy, SSL, Node.js version requirements

For the architecture of how these variables are consumed at runtime, see [Core Components (2.1)](#2.1) and [Client Management (3.2)](#3.2).

---

## Configuration Variables at a Glance

### Global Variables (`g:`)

| Variable | Type | Default | Where Consumed |
|---|---|---|---|
| `g:copilot_enabled` | Number | `1` | `copilot#Enabled()` |
| `g:copilot_filetypes` | Dict | `{}` | `s:BufferDisabled()` |
| `g:copilot_node_command` | String | auto-detected | `copilot#client#New()` |
| `g:copilot_idle_delay` | Number | `45` (ms) | `copilot#Schedule()` |
| `g:copilot_tab_fallback` | String | `"\<C-N>"` or `"\t"` | `copilot#Accept()` |
| `g:copilot_no_tab_map` | Bool | unset | `plugin/copilot.vim` |
| `g:copilot_hide_during_completion` | Number | `1` | `s:HideDuringCompletion()` |
| `g:copilot_proxy` | String | unset | `copilot#client#New()` |
| `g:copilot_proxy_strict_ssl` | Bool | `v:true` | `copilot#client#New()` |
| `g:copilot_workspace_folders` | List | `[]` | `copilot#client#New()` |
| `g:copilot_version` | String/Bool | bundled pin | `copilot#client#New()` |
| `g:copilot_enterprise_uri` | String | unset | `copilot#client#New()` |
| `g:copilot_settings` | Dict | `{}` | `client.DidChangeConfiguration()` |
| `g:copilot_browser` | List | platform default | `copilot#Browser()` |
| `g:copilot_debug` | Bool | unset | `autoload/copilot/logger.vim` |
| `g:copilot_log_history` | Number | varies | `autoload/copilot/logger.vim` |

### Buffer-Local Variables (`b:`)

| Variable | Type | Purpose |
|---|---|---|
| `b:copilot_enabled` | Bool | Override filetype rules for this buffer (force-enable or force-disable) |
| `b:copilot_disabled` | Bool | Disable Copilot for this buffer |
| `b:workspace_folder` | String | Workspace root for this buffer; auto-registered with the client |

Sources: [autoload/copilot.vim:121-150](), [autoload/copilot.vim:189-191](), [autoload/copilot.vim:412-421](), [autoload/copilot.vim:483-529](), [autoload/copilot.vim:539-560](), [doc/copilot.txt:51-139]()

---

## Variable-to-Code Entity Map

The diagram below maps each configuration variable to the specific function or subsystem that reads it.

**Diagram: Configuration Variable Bindings**

```mermaid
graph LR
    subgraph gvars ["Global Variables (g:)"]
        GCE["g:copilot_enabled"]
        GCF["g:copilot_filetypes"]
        GCID["g:copilot_idle_delay"]
        GCTF["g:copilot_tab_fallback"]
        GNTM["g:copilot_no_tab_map"]
        GCS["g:copilot_settings"]
        GCNC["g:copilot_node_command"]
        GCV["g:copilot_version"]
        GCP["g:copilot_proxy"]
        GCPS["g:copilot_proxy_strict_ssl"]
        GCWF["g:copilot_workspace_folders"]
        GCEU["g:copilot_enterprise_uri"]
        GCHDC["g:copilot_hide_during_completion"]
        GCB["g:copilot_browser"]
    end

    subgraph bvars ["Buffer Variables (b:)"]
        BCE["b:copilot_enabled"]
        BCD["b:copilot_disabled"]
        BWF["b:workspace_folder"]
    end

    subgraph corevm ["autoload/copilot.vim"]
        FE["copilot#Enabled()"]
        FBD["s:BufferDisabled()"]
        FSC["copilot#Schedule()"]
        FHDC["s:HideDuringCompletion()"]
        FA["copilot#Accept()"]
        FBR["copilot#Browser()"]
    end

    subgraph clientvm ["autoload/copilot/client.vim"]
        FCN["copilot#client#New()"]
        FDCC["DidChangeConfiguration()"]
    end

    subgraph pluginvm ["plugin/copilot.vim"]
        PTAB["Tab imap"]
    end

    GCE --> FE
    GCF --> FBD
    BCE --> FBD
    BCD --> FBD
    GCID --> FSC
    GCHDC --> FHDC
    GCTF --> FA
    GCB --> FBR
    GNTM --> PTAB
    GCS --> FDCC
    GCNC --> FCN
    GCV --> FCN
    GCP --> FCN
    GCPS --> FCN
    GCWF --> FCN
    GCEU --> FCN
    BWF --> FCN
```

Sources: [autoload/copilot.vim:121-150](), [autoload/copilot.vim:412-421](), [autoload/copilot.vim:483-529](), [doc/copilot.txt:51-139]()

---

## Enable/Disable Decision Logic

Whether Copilot shows suggestions for a given buffer is determined by two cooperating functions: `copilot#Enabled()` [autoload/copilot.vim:147-150]() checks the global flag and delegates to `s:BufferDisabled()` [autoload/copilot.vim:121-145](), which walks through a priority chain.

**Diagram: s:BufferDisabled() Priority Chain**

```mermaid
flowchart TD
    Start["copilot#Enabled() called"] --> G{"g:copilot_enabled == 0?"}
    G -->|"yes"| DisGlobal["Disabled globally\n(copilot#Enabled returns 0)"]
    G -->|"no"| BD["s:BufferDisabled()"]
    BD --> BufType{"&buftype in\nhelp/prompt/quickfix/terminal?"}
    BufType -->|"yes"| R5["return 5"]
    BufType -->|"no"| BCopDis{"b:copilot_disabled set\nand non-empty?"}
    BCopDis -->|"yes"| R3["return 3"]
    BCopDis -->|"no"| BCopEn{"b:copilot_enabled set?"}
    BCopEn -->|"empty (v:false)"| R4["return 4"]
    BCopEn -->|"non-empty (v:true)"| R0A["return 0 (enabled)"]
    BCopEn -->|"not set"| GFT{"g:copilot_filetypes\nhas matching entry?"}
    GFT -->|"entry = v:false"| R1["return 1"]
    GFT -->|"entry = v:true"| R0B["return 0 (enabled)"]
    GFT -->|"check wildcard key"| Wild{"g:copilot_filetypes['*']\nset to v:false?"}
    Wild -->|"yes"| R1W["return 1"]
    Wild -->|"no"| Def{"filetype in\ns:filetype_defaults\nwith value 0?"}
    Def -->|"yes"| R2["return 2 (internal default)"]
    Def -->|"no"| R0C["return 0 (enabled)"]
```

The integer return codes feed directly into the `:Copilot status` message, making them useful for diagnosing exactly which rule is suppressing suggestions. See [5.3 Troubleshooting](#5.3) for how to read status output.

### Built-in Disabled Filetypes

`s:filetype_defaults` [autoload/copilot.vim:113-119]() holds the filetypes that are off by default:

| Filetype | Default State |
|---|---|
| `gitcommit` | disabled |
| `gitrebase` | disabled |
| `hgcommit` | disabled |
| `svn` | disabled |
| `cvs` | disabled |
| `.` (no filetype set) | disabled |

These can be individually re-enabled via `g:copilot_filetypes`:

```vim
let g:copilot_filetypes = { 'gitcommit': v:true }
```

Sources: [autoload/copilot.vim:113-119](), [autoload/copilot.vim:121-150](), [doc/copilot.txt:69-86]()

---

## Default Key Mappings

| Default Key | `<Plug>` Target | VimL Function | Action |
|---|---|---|---|
| `<Tab>` | — | `copilot#Accept()` | Accept full suggestion; falls back to `g:copilot_tab_fallback` |
| `<C-]>` | `(copilot-dismiss)` | `copilot#Dismiss()` | Dismiss current suggestion |
| `<M-]>` | `(copilot-next)` | `copilot#Next()` | Cycle to next suggestion |
| `<M-[>` | `(copilot-previous)` | `copilot#Previous()` | Cycle to previous suggestion |
| `<M-\>` | `(copilot-suggest)` | `copilot#Suggest()` | Request suggestion explicitly |
| `<M-Right>` | `(copilot-accept-word)` | `copilot#AcceptWord()` | Accept next word |
| `<M-C-Right>` | `(copilot-accept-line)` | `copilot#AcceptLine()` | Accept next line |

To replace `<Tab>` with a custom key, set `g:copilot_no_tab_map = v:true` and define your own `<expr>` mapping that calls `copilot#Accept()`. The first argument to `copilot#Accept()` is the fallback key sent when no suggestion is displayed [autoload/copilot.vim:515-528]().

See [5.2 Advanced Customization](#5.2) for complete examples and guidance on `<Plug>` targets.

Sources: [doc/copilot.txt:140-204](), [autoload/copilot.vim:483-537]()

---

## Subsection Guide

| Section | What It Covers |
|---|---|
| [5.1 Configuration Options](#5.1) | Every `g:` and `b:` variable with full semantics, types, and examples |
| [5.2 Advanced Customization](#5.2) | Custom keybindings, `g:copilot_no_tab_map`, partial-accept patterns, per-buffer control |
| [5.3 Troubleshooting](#5.3) | `:Copilot status` output, `copilot:///log` buffer, `g:copilot_debug`, common startup errors |
| [5.4 Platform-Specific Notes](#5.4) | Windows `crypt32.node`, ARM64 variants, proxy/SSL configuration, Node.js minimums |

---


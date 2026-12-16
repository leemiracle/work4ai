<!-- source: DeepWiki mcp.deepwiki.com · repo keystone-engine/keypatch · page 5 Configuration · fetched 2026-11-16 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [keypatch.py](keypatch.py)

</details>



This page documents Keypatch's persistent configuration system: where the configuration file lives, its format, which settings it stores, and the read/write lifecycle. For information about the tools that expose these settings in the UI (the Patcher and Fill Range dialogs), see [Patcher](#4.1) and [Fill Range](#4.2). For the plugin lifecycle that drives reads and writes, see [Plugin Lifecycle](#3.1).

---

## Overview

Keypatch persists two user-configurable options between IDA Pro sessions using a plain JSON file named `keypatch.cfg`. The file is managed entirely by the `Keypatch_Plugin_t` class in [keypatch.py]().

Both options correspond directly to checkbox controls visible at the bottom of the Patcher and Fill Range dialogs. Their state is captured after every patch operation and flushed to disk when IDA Pro exits.

---

## File Location

The file path is resolved once at module load time and stored in the module-level constant `KP_CFGFILE`:

[keypatch.py:123-124]()

```
KP_CFGFILE = os.path.join(idaapi.get_user_idadir(), "keypatch.cfg")
```

`idaapi.get_user_idadir()` returns the platform-specific IDA user directory, so the resolved path looks like:

| Platform | Example path |
|---|---|
| Windows | `%APPDATA%\Hex-Rays\IDA Pro\keypatch.cfg` |
| macOS | `~/Library/Application Support/IDA Pro/keypatch.cfg` |
| Linux | `~/.idapro/keypatch.cfg` |

Sources: [keypatch.py:123-124]()

---

## File Format

The file is a flat JSON object. A fully populated file looks like:

```json
{"c_opt_padding": 1, "c_opt_comment": 2, "c_opt_chk": 3}
```

The three keys are described below.

### Stored Keys

| Key | Type | Default | Description |
|---|---|---|---|
| `c_opt_padding` | int | `1` | NOP-padding checkbox: `1` = enabled, `0` = disabled |
| `c_opt_comment` | int | `2` | Save-original-as-comment checkbox: `2` = enabled, `0` = disabled |
| `c_opt_chk` | int | `3` | Combined bitmask: `c_opt_padding \| c_opt_comment`; used to initialize the `ChkGroupControl` in both dialogs |

The non-intuitive default values (`1` and `2` rather than `0` and `1`) reflect the bitmask position of each checkbox within the `c_opt_chk` group control. Bit 0 (`2^0 = 1`) corresponds to `c_opt_padding`; bit 1 (`2^1 = 2`) corresponds to `c_opt_comment`. With both enabled by default, `c_opt_chk` starts at `3`.

Sources: [keypatch.py:1661-1682]()

---

## Lifecycle

The diagram below maps the configuration lifecycle to the specific functions involved.

**Diagram: Configuration read/write flow mapped to code**

```mermaid
stateDiagram-v2
    [*] --> "Plugin loaded"
    "Plugin loaded" --> "opts populated" : "init() calls load_configuration()\n[keypatch.py:1684-1751]"
    "opts populated" --> "opts updated" : "patcher() or fill_range() completes\nf.get_opts() -> self.opts\n[keypatch.py:1853, 1908]"
    "opts updated" --> "opts updated" : "additional patch operations"
    "opts updated" --> "file written" : "term() calls json.dump()\n[keypatch.py:1753-1766]"
    "file written" --> [*]
```

Sources: [keypatch.py:1661-1682](), [keypatch.py:1753-1766](), [keypatch.py:1838-1855](), [keypatch.py:1894-1910]()

---

## Reading: `load_configuration()`

`load_configuration()` is defined on `Keypatch_Plugin_t` and called from within `init()`:

[keypatch.py:1661-1682]()

The method:

1. Initializes `self.opts` to an empty dict.
2. Attempts to open and `json.load()` `KP_CFGFILE`. If the file does not exist (`IOError`) or is malformed, it prints a warning and continues with the empty dict.
3. Applies defaults for any missing keys:
   - `c_opt_padding` defaults to `1` (NOP padding **on**).
   - `c_opt_comment` defaults to `2` (save-original comment **on**).
4. Computes and injects `c_opt_chk` as `c_opt_padding | c_opt_comment`. This value is passed directly to the `ChkGroupControl` constructor in `Keypatch_Patcher` and `Keypatch_FillRange`.

`load_configuration()` is also called lazily inside `patcher()` and `fill_range()` if `self.opts` is `None` at the time of invocation, providing a safe fallback if `init()` was somehow bypassed:

[keypatch.py:1838-1839](), [keypatch.py:1894-1895]()

---

## Writing: `term()`

`term()` is called by IDA Pro when the plugin is unloaded (typically at IDA exit):

[keypatch.py:1753-1766]()

The method:

1. Unhooks UI hooks.
2. Returns early if `self.opts is None` (config was never loaded — e.g., because no IDB was open during the session).
3. Calls `json.dump(self.opts, open(KP_CFGFILE, "wt"))` to overwrite the file with the current state of `self.opts`.
4. Prints either a success message or an exception message on failure.

Only `self.opts` as it exists at termination time is written. If the user patched something, the state at the most recent dialog interaction is what is saved.

---

## Updating `opts` at Runtime

After each successful Patcher or Fill Range operation, `self.opts` is refreshed from the dialog's current checkbox state via `Keypatch_Form.get_opts()`:

[keypatch.py:1184-1194]()

```python
# inside patcher() after a patch
self.opts = f.get_opts('c_opt_chk')

# inside fill_range() after a fill
self.opts = f.get_opts('c_opt_chk')
```

`get_opts()` reads `c_opt_chk.value` (the raw integer bitmask from the `ChkGroupControl`) and returns a dict containing each named child key plus the combined `c_opt_chk` key. This dict becomes the new `self.opts` and will be what `term()` flushes to disk.

---

## Data Flow Diagram

**Diagram: `self.opts` data flow between config file, plugin, and dialogs**

```mermaid
flowchart TD
    cfgfile["keypatch.cfg\n(KP_CFGFILE)"]
    loadcfg["load_configuration()\nKeypatch_Plugin_t"]
    selfopts["self.opts\n{c_opt_padding, c_opt_comment, c_opt_chk}"]
    patcherdlg["Keypatch_Patcher\nc_opt_chk ChkGroupControl"]
    fillrangedlg["Keypatch_FillRange\nc_opt_chk ChkGroupControl"]
    getopts["Keypatch_Form.get_opts()"]
    termsave["term()\njson.dump(self.opts, KP_CFGFILE)"]

    cfgfile -->|"json.load()"| loadcfg
    loadcfg -->|"apply defaults"| selfopts
    selfopts -->|"opts= param at construction"| patcherdlg
    selfopts -->|"opts= param at construction"| fillrangedlg
    patcherdlg -->|"user edits checkboxes"| getopts
    fillrangedlg -->|"user edits checkboxes"| getopts
    getopts -->|"self.opts ="| selfopts
    selfopts -->|"on IDA exit"| termsave
    termsave -->|"overwrites"| cfgfile
```

Sources: [keypatch.py:123-124](), [keypatch.py:1661-1682](), [keypatch.py:1753-1766](), [keypatch.py:1184-1194](), [keypatch.py:1843](), [keypatch.py:1898]()

---


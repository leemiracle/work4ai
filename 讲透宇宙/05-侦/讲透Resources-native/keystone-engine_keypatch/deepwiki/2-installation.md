<!-- source: DeepWiki mcp.deepwiki.com · repo keystone-engine/keypatch · page 2 Installation · fetched 2026-11-16 -->

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CREDITS.TXT](CREDITS.TXT)
- [README.md](README.md)
- [keypatch.py](keypatch.py)

</details>



This page covers all steps required to get Keypatch running inside IDA Pro: dependency installation, plugin file placement, and verification. It does not cover how to use the tools once installed — for that, see the [Tools Reference](#4). For background on what Keypatch is and why it exists, see the [Overview](#1).

---

## Dependencies

Keypatch has three external dependencies beyond IDA Pro itself. All must be present before IDA Pro loads `keypatch.py`.

| Dependency | Purpose | Import in `keypatch.py` |
|---|---|---|
| `keystone-engine` | Assembles text instructions to bytes | `from keystone import *` |
| `six` | Python 2/3 compatibility shim | `import six` |
| IDA Pro (host) | Binary analysis platform and SDK | `import idc`, `import idaapi`, `import ida_ida` |

Sources: [keypatch.py:53-57]()

---

## Step 1 — Install Keystone Engine

Keypatch calls into the Keystone assembler library. The Python binding must match the bitness of IDA Pro's Python interpreter.

> **Bitness note:** IDA Pro versions before 7.0 embed a 32-bit Python interpreter. IDA 7.0 and later can be either 32-bit or 64-bit. The installed `keystone-engine` wheel must match. Installing via `pip` tied to the same Python IDA uses is the safest approach.

Run the following using the `pip` that belongs to IDA Pro's Python:

```
pip install keystone-engine
```

If `pip` is unavailable or the above fails, pre-built binaries are available at the Keystone download page. The appendix section of `README.md` covers this case in detail. [README.md:106-114]()

**Windows-specific:** If IDA shows "fail to load the dynamic library" after installation, the Microsoft Visual C++ runtime may be missing. Install it from the Microsoft download page for `vcredist_x86.exe`. [README.md:47-49]()

**Linux/macOS-specific:** The same "fail to load" error on non-Windows platforms typically means the 32-bit Keystone shared library is absent. Ensure you install the correct bitness. [README.md:49-50]()

Sources: [README.md:40-50](), [README.md:106-114]()

---

## Step 2 — Install the `six` Module

`keypatch.py` uses `six` for Python 2/3 compatibility in string handling. It is required even if you are running Python 3 only.

```
pip install six
```

The functions `to_string` and `to_hexstr` in `keypatch.py` reference `six.PY3` and `six.PY2` directly. If `six` is absent, the plugin fails to import. [keypatch.py:131-144]()

Sources: [keypatch.py:57](), [keypatch.py:131-144](), [README.md:41]()

---

## Step 3 — Copy `keypatch.py` to the IDA Plugins Directory

Copy the single file `keypatch.py` into the IDA Pro plugins directory. The location varies by platform and IDA version.

| Platform | Default Plugin Directory |
|---|---|
| Windows | `C:\Program Files (x86)\IDA 6.9\plugins` |
| macOS | `/Applications/IDA Pro 6.9/idaq.app/Contents/MacOS/plugins` |
| Linux | `/opt/IDA/plugins/` |

Adjust the path for your specific IDA Pro version number. After copying, restart IDA Pro.

Sources: [README.md:42-45]()

---

## Step 4 — Verify the Installation

After restarting IDA Pro, open any binary. The following diagram maps the expected observable outcomes to the code entities responsible for them.

**Diagram: Verification Checkpoints and Corresponding Code Entities**

```mermaid
flowchart TD
    A["IDA Pro starts"] --> B["keypatch.py loaded by IDA plugin loader"]
    B --> C{"import keystone\nimport six\nimport idaapi"}
    C -->|"all succeed"| D["Keypatch_Plugin_t.init() runs"]
    C -->|"any fail"| E["ImportError in IDA output window\nplugin not available"]
    D --> F["Menu: Edit | Keypatch appears"]
    D --> G["Hotkey Ctrl-Alt-K registered"]
    D --> H["Right-click context menu: Keypatch submenu"]
    F & G & H --> I["Installation verified"]
```

Sources: [keypatch.py:53-57](), [keypatch.py:60-107]()

Check each of the following after restarting IDA Pro with a binary loaded:

1. **Menu bar** — `Edit | Keypatch` menu exists with sub-items: Patcher, Fill Range, Search, Undo last patching, Check for update, About.
2. **Hotkey** — Pressing `Ctrl-Alt-K` opens the Patcher dialog (when no range is selected).
3. **Right-click** — A "Keypatch" submenu appears in the disassembly view's context menu.
4. **IDA output window** — No `ImportError` or `ModuleNotFoundError` messages referencing `keystone` or `six`.

---

## Python 2 vs Python 3 Compatibility

Keypatch explicitly supports both Python 2 and Python 3. The `six` library bridges the two. Several places in `keypatch.py` branch on `six.PY2` / `six.PY3`:

- String conversion in `to_string()` and `to_hexstr()` [keypatch.py:131-144]()
- URL download using `urllib2` (Python 2) or `urllib.request` (Python 3) [keypatch.py:211-215]()

No changes to `keypatch.py` are needed for either Python version; the module handles both at runtime.

---

## IDA SDK Version Compatibility

Keypatch supports IDA Pro SDK v6 and v7+. At import time, the code inspects `idaapi.IDA_SDK_VERSION` and imports the correct API names:

**Diagram: Import Branching by IDA SDK Version**

```mermaid
flowchart LR
    subgraph "keypatch.py import block"
        Check["idaapi.IDA_SDK_VERSION >= 700"]
        IDA7["Import from idc / idaapi\n(IDA 7+ names)\ne.g. get_operand_type\nprint_operand\nget_item_end"]
        IDA6["Import with aliases\n(IDA 6 names)\ne.g. GetOpType as get_operand_type\nGetOpnd as print_operand\nItemEnd as get_item_end"]
    end
    Check -->|"True"| IDA7
    Check -->|"False"| IDA6
```

This branching is entirely internal to `keypatch.py`. No user action is required for either IDA version.

Sources: [keypatch.py:59-106]()

---

## Installation Flow Summary

**Diagram: End-to-End Installation Steps**

```mermaid
flowchart TD
    S1["Step 1\npip install keystone-engine\n(match IDA Pro Python bitness)"]
    S2["Step 2\npip install six"]
    S3["Step 3\nCopy keypatch.py\nto IDA plugins directory"]
    S4["Step 4\nRestart IDA Pro"]
    S5["Step 5\nVerify: Edit | Keypatch menu present\nCtrl-Alt-K opens Patcher dialog"]

    S1 --> S2 --> S3 --> S4 --> S5
```

Sources: [README.md:38-50](), [keypatch.py:53-57]()

---


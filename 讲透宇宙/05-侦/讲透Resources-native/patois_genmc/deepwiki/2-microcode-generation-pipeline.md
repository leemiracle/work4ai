<!-- source: DeepWiki mcp.deepwiki.com · repo patois/genmc · page 2 Microcode Generation Pipeline · fetched 2026-11-16 -->

# Microcode Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genmc.py](genmc.py)

</details>



The purpose of this page is to provide a high-level overview of the microcode generation and printing pipeline within `genmc`. This subsystem is responsible for querying the user for desired decompiler maturity levels, resolving instruction or function ranges, generating the microcode block array (`mba_t`), and capturing the textual representation via Hex-Rays printer interfaces.

For in-depth technical implementation details, refer to the following child pages:
- **Maturity Selection**: [Maturity Selection (MaturityForm)](#2.1)
- **Microcode Printing**: [show_microcode and printer_t](#2.2)

---

## Overview of the Pipeline

The microcode generation workflow bridges user interface selections with the Hex-Rays decompiler API. When a user requests microcode generation (via hotkey or menu), the plugin determines the target function and address range, prompts for optimization maturity flags, invokes the decompiler engine, and formats the resulting instructions into text or structured data for viewing.

```
Diagram: Microcode Generation Flow
graph TD
    A["User Trigger"] --> B["Maturity & Flags Configuration"]
    B --> C["Range & Function Resolution"]
    C --> D["Microcode Generation (mba_t)"]
    D --> E["Text Capture (printer_t)"]

    subgraph "Code Entity Space"
        B_ENT["MaturityForm"]
        D_ENT["gen_microcode()"]
        E_ENT["printer_t [genmc.py:112-124]"]
    end

    B --- B_ENT
    D --- D_ENT
    E --- E_ENT
```
Sources: [genmc.py:112-124]()

---

## 2.1. Maturity Selection (`MaturityForm`)

Before microcode can be generated, the decompiler requires a target maturity level (`mmat_t`) and various flags that control optimizations, instruction simplification, and structural analysis. The `MaturityForm` component presents a user interface dialog allowing developers to select specific maturity stages (e.g., generated, pre-optimized, optimized, SSA, structured) and configure options such as microcode flags.

For full details on maturity levels, form creation, and flag configuration, see the child page [Maturity Selection (MaturityForm)](#2.1).

Sources: [genmc.py:1-196]()

---

## 2.2. `show_microcode` and `printer_t`

Once the maturity level and operational flags are established, the plugin resolves the current cursor position or selection range into an `mba_ranges_t` structure. It then invokes the Hex-Rays decompiler API to generate the microcode block array (`mba`). 

To capture the textual output produced by the decompiler, `genmc` implements a custom printer class inheriting from `hr.vd_printer_t`. The `printer_t` class overrides the `_print` method to append each generated line into an internal string array (`self.mc`), which is subsequently passed to viewers.

```python
class printer_t(hr.vd_printer_t):
    """Converts microcode output to an array of strings."""
    def __init__(self, *args):
        hr.vd_printer_t.__init__(self)
        self.mc = []

    def get_mc(self):
        return self.mc

    def _print(self, indent, line):
        self.mc.append(line)
        return 1
```

For detailed coverage of range resolution, `gen_microcode()` invocation, and text capture mechanics, see the child page [show_microcode and printer_t](#2.2).

Sources: [genmc.py:112-124]()

---


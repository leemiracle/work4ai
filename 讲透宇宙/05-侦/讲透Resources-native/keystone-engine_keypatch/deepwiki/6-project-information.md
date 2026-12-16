<!-- source: DeepWiki mcp.deepwiki.com · repo keystone-engine/keypatch · page 6 Project Information · fetched 2026-11-16 -->

# Project Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS.TXT](AUTHORS.TXT)
- [COPYING](COPYING)
- [CREDITS.TXT](CREDITS.TXT)
- [ChangeLog](ChangeLog)

</details>



This section covers project-level metadata for Keypatch: its version history, authorship and contributors, license terms, and known limitations. It does not cover installation or usage — for those topics, see [Installation](#2) and [Tools Reference](#4).

---

## Overview

Keypatch is an IDA Pro plugin that wraps the [Keystone Engine](http://keystone-engine.org) assembler library to provide in-place binary patching from within IDA Pro's disassembly view. It is a companion project to Keystone Engine, developed and maintained by the same core team.

The single source file, `keypatch.py`, is the entirety of the plugin. All project metadata files (`AUTHORS.TXT`, `CREDITS.TXT`, `ChangeLog`, `COPYING`) are located at the repository root.

---

## Repository Structure (Project Files)

**Diagram: Project-Level Files and Their Roles**

```mermaid
graph TD
    root["keypatch (repo root)"]
    py["keypatch.py\n(plugin source — only runtime file)"]
    cl["ChangeLog\n(version history)"]
    au["AUTHORS.TXT\n(primary authors)"]
    cr["CREDITS.TXT\n(contributors and acknowledgements)"]
    cp["COPYING\n(GPL v2 full license text)"]
    cfg["keypatch.cfg\n(runtime config, generated at IDA user dir)"]
    vs["VERSION_STABLE\n(hosted on GitHub, fetched at runtime)"]

    root --> py
    root --> cl
    root --> au
    root --> cr
    root --> cp
    py -->|"reads/writes at init/term"| cfg
    py -->|"HTTP GET for version check"| vs
```

Sources: [keypatch.py:1-50](), [AUTHORS.TXT:1-2](), [CREDITS.TXT:1-11](), [ChangeLog:1-50](), [COPYING:1-10]()

---

## Authors

The primary authors of Keypatch are listed in [AUTHORS.TXT:1-2]():

| Name | Contact |
|---|---|
| Nguyen Anh Quynh | aquynh \[at\] gmail.com |
| Thanh Nguyen | rd \[at\] vnsecurity.net |

---

## Contributors

The following individuals and projects are acknowledged in [CREDITS.TXT:1-11]():

| Contributor | Contribution |
|---|---|
| Neoz | Inspiration via [`asm_ops`](https://github.com/neoz/asm_ops) |
| Joxean Koret | Tips on IDA Pro programming |
| Kaijern (Xwings) & Nguyen Van Luc | Beta testing and feedback |
| Stefan Esser | Search functionality |
| Tyler Halfpop | IDA v7 support |
| Bo Wang | IDA v7.4 and Python 3 support |

For full details, see [Credits and Authors](#6.2).

---

## Version History Summary

Keypatch has had three public releases. The table below summarizes the major changes per version.

| Version | Date | Major Changes |
|---|---|---|
| 1.0 | August 3, 2016 | Initial public release |
| 2.0 | September 14, 2016 | Config persistence, Undo, Fill Range, ARM/Thumb fixes, right-click menu, Check for Update, About |
| 2.0.1 | September 15, 2016 | Fix off-by-one bug in Fill Range |
| 2.1 | January 17, 2017 | Search tool added; standalone Assembler function removed |

**Diagram: Release Timeline and Feature Introduction**

```mermaid
timeline
    title "Keypatch Release History"
    section "v1.0 — Aug 2016"
        "Initial release" : "keypatch.py"
    section "v2.0 — Sep 2016"
        "Config (keypatch.cfg)" : "Fill Range tool"
        "Undo (patch_info list)" : "Right-click menu (Hooks class)"
        "ARM/Thumb support" : "Check for Update / About"
    section "v2.0.1 — Sep 2016"
        "Fill Range off-by-one fix" : "fill_range()"
    section "v2.1 — Jan 2017"
        "Search tool added" : "search()"
        "Assembler function removed" : "Docs improved"
```

Sources: [ChangeLog:1-50]()

For the full changelog with details, see [Changelog](#6.1).

---

## License

Keypatch is distributed under the **GNU General Public License, Version 2** (GPL v2). The complete license text is in [COPYING:1-340]().

Key terms:

- You may freely use, copy, modify, and distribute Keypatch.
- Any distributed modifications must also be released under GPL v2.
- Source code must be made available when distributing.
- The software is provided **without warranty** of any kind.

For a summary of the license terms, see [License](#6.3).

---

## Known Limitations

The primary known limitation is in the `fix_ida_syntax()` function inside `keypatch.py`. IDA Pro's disassembly output uses syntax that does not always map directly to what Keystone Engine expects. The conversion is incomplete and can cause assembly failures for certain instructions, particularly on architectures other than X86, ARM, and ARM64.

| Architecture | Test Coverage |
|---|---|
| X86 / X86-64 | Well-tested |
| ARM / Thumb | Well-tested |
| ARM64 | Well-tested |
| MIPS, PPC, Sparc, Hexagon, SystemZ | Limited coverage |

For full details on limitations, see [Known Limitations and Roadmap](#6.4).

---

## Sub-pages

| Page | Contents |
|---|---|
| [Changelog](#6.1) | Per-release change details |
| [Credits and Authors](#6.2) | Full authorship and acknowledgements |
| [License](#6.3) | GPL v2 terms and the `COPYING` file |
| [Known Limitations and Roadmap](#6.4) | `fix_ida_syntax()` gaps and architecture coverage |

---


<!-- source: DeepWiki mcp.deepwiki.com · repo SimoneAvogadro/android-reverse-engineering-skill · page 9 Appendix · fetched 2026-11-16 -->

# Appendix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [LICENSE](LICENSE)

</details>



## Purpose and Scope

This appendix provides supplementary reference information about the android-reverse-engineering-skill repository that does not fit into the main technical documentation. It covers licensing terms under which the code is distributed and repository configuration settings that ensure consistent file handling across different development environments.

For information about external tool licenses (jadx, Fernflower, etc.), see [Setup and Installation Guide](#6.1). For plugin metadata and marketplace registration, see [Claude Code Plugin Integration](#2).

---

## Licensing

The android-reverse-engineering-skill is distributed under the Apache License, Version 2.0. This license applies to all original code, scripts, documentation, and configuration files in the repository located at `https://github.com/SimoneAvogadro/android-reverse-engineering-skill`.

### License Grant Structure

The Apache 2.0 license provides several distinct grants to users:

| Grant Type | Scope | Key Permissions |
|------------|-------|-----------------|
| **Copyright License** | Perpetual, worldwide, non-exclusive | Reproduce, prepare derivative works, publicly display, publicly perform, sublicense, and distribute |
| **Patent License** | Perpetual, worldwide, non-exclusive | Make, have made, use, offer to sell, sell, import, and otherwise transfer |
| **Trademark Rights** | Not granted | Trade names, trademarks, service marks, and product names are NOT covered |

**Copyright Grant**: [LICENSE:66-71]() grants users the right to reproduce, modify, sublicense, and distribute the work in both source and object form without charge.

**Patent Grant**: [LICENSE:73-87]() provides patent protection, granting users a royalty-free patent license for any claims necessarily infringed by the work. However, this grant terminates if the user initiates patent litigation against the work.

**Trademark Restriction**: [LICENSE:138-141]() explicitly excludes trademark rights. Users cannot use "android-reverse-engineering-skill" or related marks without permission, except for describing the origin of the work.

### License Application Diagram

```mermaid
graph TB
    subgraph "Repository Root"
        LICENSE["LICENSE<br/>(Apache 2.0)"]
        Copyright["Copyright Notice<br/>Copyright 2025 Simone Avogadro"]
    end
    
    subgraph "Protected Works"
        Scripts["scripts/*.sh<br/>check-deps.sh<br/>install-dep.sh<br/>decompile.sh<br/>find-api-calls.sh"]
        Docs["Documentation<br/>SKILL.md<br/>commands/decompile.md<br/>references/*.md"]
        Config["Configuration Files<br/>plugin.json<br/>marketplace.json<br/>.gitattributes"]
    end
    
    subgraph "License Terms"
        Conditions["Conditions<br/>• Include license copy<br/>• Mark modified files<br/>• Retain attribution notices"]
        Disclaimers["Disclaimers<br/>• AS IS, no warranty<br/>• No liability for damages<br/>• No trademark rights"]
        Permissions["Permissions<br/>• Commercial use<br/>• Modification<br/>• Distribution<br/>• Private use<br/>• Sublicensing"]
    end
    
    LICENSE --> Scripts
    LICENSE --> Docs
    LICENSE --> Config
    Copyright --> Scripts
    Copyright --> Docs
    Copyright --> Config
    
    LICENSE --> Conditions
    LICENSE --> Disclaimers
    LICENSE --> Permissions
```

**Diagram: Apache 2.0 License Application to Repository Components**

Sources: [LICENSE:1-190]()

### Redistribution Requirements

When redistributing the work or derivative works, users must comply with the conditions specified in [LICENSE:89-128]():

1. **Include License Copy**: Any distribution must include a copy of the Apache 2.0 license text
2. **Mark Modifications**: Modified files must carry prominent notices stating that changes were made
3. **Retain Attribution**: All copyright, patent, trademark, and attribution notices from the original source must be preserved
4. **NOTICE File Handling**: If present, the NOTICE file contents must be included in redistributions

**Example Compliance for Modified Scripts**:

If a user modifies `scripts/decompile.sh`, they must:
- Add a comment stating the modification date and nature of changes
- Include the LICENSE file in their distribution
- Retain the copyright notice for Simone Avogadro
- Apply their own copyright statement for their modifications

### Warranty Disclaimer and Liability Limitation

The license includes strong protections for contributors:

**No Warranty**: [LICENSE:143-151]() states the work is provided "AS IS" without warranties of any kind, including warranties of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.

**No Liability**: [LICENSE:153-163]() limits contributor liability for any damages arising from use of the work, including direct, indirect, special, incidental, or consequential damages.

**User Responsibility**: Users assume all risks associated with using or redistributing the work [LICENSE:149-151]().

### Derivative Works and Contributions

**Derivative Works**: [LICENSE:40-46]() defines derivative works as works based on or derived from the original work. Users may create derivative works under the same license terms.

**Contribution Submission**: [LICENSE:130-136]() establishes that any contribution intentionally submitted for inclusion becomes subject to the Apache 2.0 license unless explicitly stated otherwise.

Sources: [LICENSE:1-190]()

---

## Repository Configuration

The repository uses Git configuration files to ensure consistent file handling across different operating systems and development environments. This is critical for a project containing shell scripts that must execute correctly on Unix-like systems.

### Line Ending Normalization

The `.gitattributes` file enforces line-feed (LF) line endings for all text files to prevent cross-platform compatibility issues, particularly for shell script execution.

#### Configuration Strategy

```mermaid
graph LR
    subgraph "File Types"
        AllText["* (All Files)<br/>Auto-detect text"]
        ShellScripts["*.sh Files<br/>Shell Scripts"]
        Markdown["*.md Files<br/>Markdown Docs"]
        JSON["*.json Files<br/>JSON Config"]
    end
    
    subgraph "Normalization Rules"
        AutoLF["text=auto eol=lf<br/>Auto-detect + force LF"]
        ExplicitLF["text eol=lf<br/>Explicit text + force LF"]
    end
    
    subgraph "Repository Storage"
        RepoLF["Repository<br/>All text stored as LF"]
    end
    
    subgraph "Working Directory"
        WorkingLF["Working Directory<br/>All files checked out as LF"]
    end
    
    AllText --> AutoLF
    ShellScripts --> ExplicitLF
    Markdown --> ExplicitLF
    JSON --> ExplicitLF
    
    AutoLF --> RepoLF
    ExplicitLF --> RepoLF
    
    RepoLF --> WorkingLF
```

**Diagram: Git Line Ending Normalization Flow**

Sources: [.gitattributes:1-10]()

#### Attribute Definitions

The `.gitattributes` file defines three categories of rules:

**Global Text File Rule**: [.gitattributes:2]()
```
* text=auto eol=lf
```
This rule applies to all files in the repository:
- `text=auto`: Git automatically detects which files are text
- `eol=lf`: All text files are normalized to LF in the repository and working directory

**Shell Script Rule**: [.gitattributes:5]()
```
*.sh text eol=lf
```
Critical for execution on Unix-like systems:
- `text`: Explicitly marks files as text (no auto-detection)
- `eol=lf`: Forces LF line endings
- Applies to: `check-deps.sh`, `install-dep.sh`, `decompile.sh`, `find-api-calls.sh`

**Documentation and Configuration Rules**: [.gitattributes:8-9]()
```
*.md text eol=lf
*.json text eol=lf
```
Ensures consistency for human-readable files:
- Markdown documentation (`SKILL.md`, `README.md`, `references/*.md`)
- JSON configuration (`plugin.json`, `marketplace.json`)

### File Type Coverage Table

| Pattern | Files Affected | Reason for LF Enforcement |
|---------|----------------|---------------------------|
| `*.sh` | `scripts/check-deps.sh`<br/>`scripts/install-dep.sh`<br/>`scripts/decompile.sh`<br/>`scripts/find-api-calls.sh` | **Critical**: Bash requires LF line endings. CRLF causes "command not found" or "syntax error" |
| `*.md` | `SKILL.md`<br/>`README.md`<br/>`commands/decompile.md`<br/>`references/*.md` | **Consistency**: Prevents diff noise between contributors on different OSes |
| `*.json` | `plugin.json`<br/>`marketplace.json` | **Compatibility**: Most JSON parsers expect LF, prevents validation issues |
| `*` (all text) | All auto-detected text files | **Default**: Establishes LF as the project standard |

### Impact on Cross-Platform Development

#### Problem Prevented

Without `.gitattributes`, developers on Windows would encounter:

1. **Script Execution Failures**: Windows Git defaults to checking out files with CRLF line endings
2. **Bash Errors**: Shell scripts with CRLF fail with errors like:
   ```
   bash: ./scripts/decompile.sh: /bin/bash^M: bad interpreter
   ```
   The `^M` represents the carriage return character that bash cannot parse

3. **Inconsistent Diffs**: Contributors on different platforms would see line-ending changes in every file

#### Solution Implemented

[.gitattributes:1-10]() implements a comprehensive normalization strategy:

```mermaid
stateDiagram-v2
    [*] --> FileCommitted
    
    state "Developer Commits File" as FileCommitted
    state "Git Normalizes to LF" as Normalize
    state "Stored in Repository" as Repo
    state "Checkout to Working Dir" as Checkout
    state "LF in Working Directory" as Working
    
    FileCommitted --> Normalize: text=auto detects<br/>or explicit text attribute
    Normalize --> Repo: eol=lf forces LF storage
    Repo --> Checkout: git checkout
    Checkout --> Working: eol=lf forces LF<br/>in working copy
    
    Working --> [*]: Scripts execute correctly<br/>Diffs are clean
    
    note right of Normalize
        Happens on commit
        Regardless of OS
    end note
    
    note right of Working
        True on all platforms
        Including Windows
    end note
```

**Diagram: Line Ending Normalization State Machine**

Sources: [.gitattributes:1-10]()

### Verification and Troubleshooting

**Verifying Line Endings**:

Users can verify that files have correct line endings using:

```bash
# Check line endings in a file
file scripts/decompile.sh
# Expected: "scripts/decompile.sh: Bourne-Again shell script, ASCII text executable"

# Detect CRLF (should return nothing)
grep -r $'\r' scripts/
```

**Fixing Existing Files**:

If files somehow have CRLF endings despite `.gitattributes`:

```bash
# Renormalize all files to match .gitattributes
git add --renormalize .
git commit -m "Normalize line endings"
```

This command forces Git to re-read all files and apply the normalization rules defined in `.gitattributes`.

### Related Configuration Files

While `.gitattributes` handles line endings, other repository configuration exists:

| File | Purpose | Location |
|------|---------|----------|
| `.gitattributes` | Line ending normalization | Repository root |
| `.gitignore` | Excluded files (not present in repo) | Would be in repository root |
| `LICENSE` | Legal terms | Repository root |
| `plugin.json` | Claude Code plugin metadata | `plugins/android-reverse-engineering/.claude-plugin/` |
| `marketplace.json` | Marketplace registration | `.claude-plugin/` |

The absence of `.gitignore` in the provided files suggests that either:
1. The repository does not currently exclude any files, or
2. The file was not included in the documentation scope

Sources: [.gitattributes:1-10]()

---

## File Location Reference

For quick reference, the files documented in this appendix are located at:

```mermaid
graph TB
    Root["Repository Root<br/>android-reverse-engineering-skill/"]
    
    LicenseFile["LICENSE<br/>Apache 2.0 full text"]
    GitAttr[".gitattributes<br/>Line ending config"]
    
    PluginDir["plugins/android-reverse-engineering/<br/>.claude-plugin/"]
    MarketDir[".claude-plugin/"]
    
    PluginJson["plugin.json<br/>Plugin definition"]
    MarketJson["marketplace.json<br/>Marketplace metadata"]
    
    Root --> LicenseFile
    Root --> GitAttr
    Root --> PluginDir
    Root --> MarketDir
    
    PluginDir --> PluginJson
    MarketDir --> MarketJson
    
    style LicenseFile fill:#f9f9f9
    style GitAttr fill:#f9f9f9
```

**Diagram: Appendix-Related Files in Repository Structure**

Sources: [LICENSE:1-190](), [.gitattributes:1-10]()

---

## Summary

This appendix documents two critical aspects of the repository infrastructure:

1. **Apache 2.0 Licensing**: Provides broad permissions for use, modification, and distribution while disclaiming warranties and limiting liability. Users must comply with attribution and notice requirements when redistributing.

2. **Line Ending Configuration**: The `.gitattributes` file enforces LF line endings across all platforms, ensuring shell scripts execute correctly and preventing cross-platform compatibility issues.

These configurations establish the legal framework and technical consistency necessary for the android-reverse-engineering-skill to function reliably in diverse development environments.

Sources: [LICENSE:1-190](), [.gitattributes:1-10]()

---


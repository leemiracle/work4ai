<!-- source: DeepWiki mcp.deepwiki.com · repo Jakeschincariol/console-skill · page 5 Build and Distribution (console-anywhere) · fetched 2026-11-16 -->

# Build and Distribution (console-anywhere)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console-anywhere/SKILL.md](console-anywhere/SKILL.md)
- [console-anywhere/targets.py](console-anywhere/targets.py)

</details>



The `console-anywhere` skill handles cross-platform compilation, toolchain diagnostics, build plan generation, and safe packaging for PS2Recomp ports across multiple target architectures (Windows, macOS, Linux, Steam Deck, Android, and PS Vita). Its core purpose is to orchestrate native execution of `ps2EntryRunner` binaries while enforcing strict legal guardrails that prevent proprietary game files (such as ISOs, ELFs, or IRX modules) from entering distribution packages [console-anywhere/SKILL.md:1-28](). 

The primary interface for this skill is the python module `console-anywhere/targets.py`, which provides subcommands including `doctor`, `plan`, `package`, `guard`, and `recomp-json` [console-anywhere/targets.py:2-15]().

Sources: [console-anywhere/SKILL.md:1-28](), [console-anywhere/targets.py:2-15]()

### Diagram: Build and Distribution Toolchain Architecture

```mermaid
graph TD
    UserCmd["User Command (CLI)"] --> TargetsPy["console-anywhere/targets.py"]
    TargetsPy --> SubDoctor["targets.py:doctor (Probe class)"]
    TargetsPy --> SubPlan["targets.py:plan"]
    TargetsPy --> SubPackage["targets.py:package"]
    TargetsPy --> SubGuard["targets.py:guard"]
    TargetsPy --> SubJson["targets.py:recomp-json"]
    
    SubDoctor --> HostProbe["platform.system() & shutil.which()"]
    SubPackage --> GuardCheck["GameData Guard Rules"]
    
    subD["Natural Language & Code Mapping"]
    style subD fill:none,stroke:none
```
Sources: [console-anywhere/SKILL.md:32-41](), [console-anywhere/targets.py:17-46]()

---

## 5.1 targets.py CLI: doctor, plan, package, recomp-json

The `targets.py` script exposes several subcommands designed to diagnose, build, and package ports [console-anywhere/targets.py:2-15](). The `doctor` subcommand utilizes the `Probe` class to inspect local build toolchains (CMake, MSVC, Ninja, Clang, Android NDK, or Vita toolchains) and outputs precise installation commands for any missing dependencies [console-anywhere/targets.py:54-124](). The `plan` subcommand extracts build steps from upstream documentation, while `package` and `guard` construct player distribution folders and validate file safety [console-anywhere/SKILL.md:5-13]().

For deep technical details on subcommand internals, Probe diagnostics, and staging pipelines, see [targets.py CLI: doctor, plan, package, recomp-json](#5.1).

Sources: [console-anywhere/SKILL.md:5-13](), [console-anywhere/targets.py:2-15](), [console-anywhere/targets.py:54-124]()

---

## 5.2 Platform Targets and Toolchains

Building a PS2Recomp port requires different toolchains depending on the host and target device. Supported targets include `windows`, `macos` (using `sse2neon` for Apple Silicon), `linux`, `steamdeck`, `android`, `vita`, and experimental `web` runners [console-anywhere/SKILL.md:19-23](). CMake flags control optional components like FFmpeg-based cutscene playback (`-DPS2X_ENABLE_FFMPEG`) [console-anywhere/targets.py:127-142]().

For comprehensive platform requirements, CMake configurations, and raylib/FFmpeg integration, see [Platform Targets and Toolchains](#5.2).

Sources: [console-anywhere/SKILL.md:19-23](), [console-anywhere/targets.py:127-142]()

---

## 5.3 Game-Data Guard and Player Packages

Distribution safety is enforced programmatically by `targets.py:package` and `targets.py:guard` [console-anywhere/SKILL.md:9-10](). The build system strictly prohibits packaging ISO images, binary disc dumps, PS2 ELFs, IRX modules, `SYSTEM.CNF`, or recompiled runner source code [console-anywhere/SKILL.md:98-101](). The generated output contains only the native runner executable (`ps2EntryRunner`), necessary runtime libraries, an empty `game/` folder for user-supplied data, launch scripts, and project descriptors like `.console-dist.json` and `PLAYERS.md` [console-anywhere/SKILL.md:52-57]().

For guard classification rules, allow-lists (`dist-allow.txt`), and template structures, see [Game-Data Guard and Player Packages](#5.3).

Sources: [console-anywhere/SKILL.md:52-57](), [console-anywhere/SKILL.md:98-101]()

### Diagram: Packaging and Game-Data Guard Pipeline

```mermaid
graph TD
    InputRunner["Built Binary (ps2EntryRunner)"] --> PackageFunc["targets.py:package"]
    PackageFunc --> GuardScan["targets.py:guard (Recursive Check)"]
    GuardScan --> SizeCheck{"File Size > MAX_FILE?"}
    SizeCheck -- Yes --> Refuse["Refuse Packaging (Exit Code 1)"]
    SizeCheck -- No --> MagicCheck{"Matches ISO/ELF/IRX Magic?"}
    MagicCheck -- Yes --> Refuse
    MagicCheck -- No --> AllowCheck{"Listed in dist-allow.txt?"}
    AllowCheck -- Yes --> Safe["Allow False Positive"]
    AllowCheck -- No --> Safe
    Safe --> OutputDist["Create console/dist/<name>/"]
    
    subD2["Guard Verification Entity Flow"]
    style subD2 fill:none,stroke:none
```
Sources: [console-anywhere/SKILL.md:94-101](), [console-anywhere/targets.py:39-45]()

---


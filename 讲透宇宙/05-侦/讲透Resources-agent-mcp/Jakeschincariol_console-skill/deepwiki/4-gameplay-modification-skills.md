<!-- source: DeepWiki mcp.deepwiki.com · repo Jakeschincariol/console-skill · page 4 Gameplay Modification Skills · fetched 2026-11-16 -->

# Gameplay Modification Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console-controller/SKILL.md](console-controller/SKILL.md)
- [console-mod/SKILL.md](console-mod/SKILL.md)
- [console-physics/SKILL.md](console-physics/SKILL.md)
- [console-saves/SKILL.md](console-saves/SKILL.md)

</details>



The gameplay modification tier of `console-skill` provides tools to alter, tune, map, and persist game behavior without modifying original distribution binaries or source ISOs [console-mod/SKILL.md:1-24](). These four skills—`console-mod`, `console-physics`, `console-controller`, and `console-saves`—bridge high-level user goals (such as adding cheats, tuning gravity, remapping a gamepad, or importing save states) directly into PS2Recomp's runtime and compilation pipeline [console-controller/SKILL.md:1-24](), [console-mod/SKILL.md:1-41](), [console-physics/SKILL.md:1-25](), [console-saves/SKILL.md:1-24]().

```mermaid
graph TD
    UserIntent["User Gameplay Modification Intent"] --> Mod["console-mod"]
    UserIntent --> Physics["console-physics"]
    UserIntent --> Controller["console-controller"]
    UserIntent --> Saves["console-saves"]
    
    Mod --> PnachPy["pnach.py & override.py"]
    Physics --> TunePy["tune.py scan/fps/patch"]
    Controller --> PadMapPy["padmap.py gen/install"]
    Saves --> MemCardPy["memcard.py export/sync"]
    
    PnachPy --> TomlOut["ps2_recomp TOML & console/patches/"]
    TunePy --> FloatPatch["Float Constants & TOML Patches"]
    PadMapPy --> PadCpp["console/ps2_pad.cpp"]
    MemCardPy --> Mc0Dir["mc0/ Folder Memory Card"]
```
*Sources: [console-controller/SKILL.md:32-38](), [console-mod/SKILL.md:34-41](), [console-physics/SKILL.md:36-39](), [console-saves/SKILL.md:33-39]()*

---

## 4.1. console-mod: Overrides and pnach

The `console-mod` skill translates plain-language cheat or mod requests into build-integrated instructions [console-mod/SKILL.md:1-24](). It parses PCSX2 `.pnach` files, categorizes memory operations into code patches or data writes, and scaffolds C++ game overrides that integrate with PS2Recomp's execution engine [console-mod/SKILL.md:1-14](). 

For complete technical documentation on patch classification, override module structures, mod layers, override APIs, and C++/CMake integration templates, see [console-mod: Overrides and pnach](#4.1).

*Sources: [console-mod/SKILL.md:1-24]*

---

## 4.2. console-physics: Constant Tuning

The `console-physics` skill searches compiled game ELFs for single-precision float constants (`float32`) that govern core physical behavior, such as maximum speeds, gravitational acceleration, collision friction, and frame-pacing timers [console-physics/SKILL.md:1-24](). It provides scanning utilities to find float references in data segments or embedded instruction sequences (`lui`, `ori`, `mtc1`) and generates corresponding PCSX2 pnach adjustments or PS2Recomp TOML instruction patches [console-physics/SKILL.md:1-14]().

For detailed float-hunting methodologies, unit conversion tricks, and constant tuning workflows, see [console-physics: Constant Tuning](#4.2).

*Sources: [console-physics/SKILL.md:1-14]*

---

## 4.3. console-controller: Input Mapping

The `console-controller` skill maps arbitrary physical controllers (DualSense, Xbox, Switch Pro, keyboards, or touch zones) to the PlayStation 2's DualShock 2 button report structure [console-controller/SKILL.md:1-13](). By processing layout presets and overrides defined in `console/controls.json`, `padmap.py` generates a drop-in C++ replacement (`console/ps2_pad.cpp`) for the runtime's default input backend [console-controller/SKILL.md:1-25]().

```mermaid
graph LR
    InputConfig["controls.json"] --> PadMapScript["padmap.py gen"]
    PadMapScript --> GeneratedCpp["console/ps2_pad.cpp"]
    GeneratedCpp --> RuntimeHook["PSPadBackend::readState"]
    RuntimeHook --> KernelStub["Kernel/Stubs/Pad.cpp"]
```
*Sources: [console-controller/SKILL.md:19-25](), [console-controller/SKILL.md:46-54]*

For full documentation regarding the `controls.json` schema, button bit mappings, input replay scripting, and menu-walk templates, see [console-controller: Input Mapping](#4.3).

*Sources: [console-controller/SKILL.md:1-14]*

---

## 4.4. console-saves: Memory Cards

The `console-saves` skill manages user progression by converting traditional PS2 memory card dumps (`.ps2`, `.mcd`, raw images, or folder cards) into the folder-based memory card format (`mc0` and `mc1`) utilized by the PS2Recomp runtime [console-saves/SKILL.md:1-24](). It handles single-save `.psu` imports/exports, creates automated timestamped zip backups, and synchronizes state securely with cloud storage providers [console-saves/SKILL.md:1-13]().

For deeper specifications on memory card block formats, folder card layouts, conflict resolution strategies, and cloud sync parameters, see [console-saves: Memory Cards](#4.4).

*Sources: [console-saves/SKILL.md:1-13]*

---


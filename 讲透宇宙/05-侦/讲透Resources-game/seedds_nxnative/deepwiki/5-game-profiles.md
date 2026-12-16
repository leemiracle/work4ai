<!-- source: DeepWiki mcp.deepwiki.com · repo seedds/nxnative · page 5 Game Profiles · fetched 2026-11-16 -->

# Game Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/games/01007EF00011E000/README.md](dm/games/01007EF00011E000/README.md)
- [dm/games/0100A83022A22000/README.md](dm/games/0100A83022A22000/README.md)
- [dm/games/0100A83022A22000/game.tsv](dm/games/0100A83022A22000/game.tsv)
- [dm/games/0100ECD018EBE000/README.md](dm/games/0100ECD018EBE000/README.md)
- [dm/games/0100ECD018EBE000/patches.py](dm/games/0100ECD018EBE000/patches.py)
- [dm/games/0100F2C0115B6000/README.md](dm/games/0100F2C0115B6000/README.md)
- [dm/games/game.py](dm/games/game.py)
- [dm/games/profile_guess.py](dm/games/profile_guess.py)
- [dm/tools/nso_code.py](dm/tools/nso_code.py)
- [dm/tools/nso_syms.py](dm/tools/nso_syms.py)
- [dm/tools/tests/test_bracketed_paths.py](dm/tools/tests/test_bracketed_paths.py)
- [dm/tools/tests/test_profile_guess.py](dm/tools/tests/test_profile_guess.py)

</details>



## Purpose and Scope

The `dm/games/` subsystem provides a data-driven, per-title configuration architecture for `nxnative` [dm/games/profile_guess.py:1-4](). Rather than hard-coding game-specific constants, adjustments, or layout parameters into the C/C++ host runtime or Python rewriting tools, each target Nintendo Switch title is isolated within its own dedicated directory named after its base title ID [dm/games/01007EF00011E000/README.md:1-3]().

This page provides a high-level overview of how per-title configuration assets are organized, consumed, and mapped across the toolchain and host runtime. For specific low-level details regarding configuration schemas, macro generation, shader table structures, manifest formats, automated profile guessing, and porting walkthroughs, refer to the child pages:
- [game.tsv Schema and game_profile.h Generation](#5.1) — Details `game.py` API/CLI, validated keys, and memory reserve macros.
- [Per-Title Shader Tables and Manifests](#5.2) — Covers shader maps, facts, pairs, conflicts, and PSO manifests.
- [Automatic Profile Guessing](#5.3) — Explains `profile_guess.py` derivation of provisional profiles from ExeFS and RomFS [dm/games/profile_guess.py:1-9]().
- [Case Studies: Notable Titles](#5.4) — Explores walkthroughs for complex titles like BOTW/TOTK, Smash, Pokémon, and Unity/Unreal ports [dm/games/01007EF00011E000/README.md:1-5](), [dm/games/0100F2C0115B6000/README.md:1-5](), [dm/games/0100A83022A22000/README.md:1-5]().

Sources: `[dm/games/profile_guess.py:1-4]()`, `[dm/games/01007EF00011E000/README.md:1-3]()`

---

## Profile Directory Structure and Consumers

Each title known to the environment maintains a folder under `dm/games/<id>/` (for example, Absolum's profile resides under `0100A83022A22000/`) [dm/games/0100A83022A22000/game.tsv:1-8](). The folder encapsulates identity constants, execution parameters, shader metadata tables, and prewarm manifests [dm/games/0100A83022A22000/game.tsv:1-47]().

The configuration system is queried by the shader toolchain, host builds, IPA packaging scripts, and the NSP extraction pipeline [dm/games/profile_guess.py:1-10](). The following diagram maps the high-level system concepts to the underlying code entities in the codebase:

```mermaid
graph TD
    Env["EnvVar DM_GAME"] --> Load["Function game.load in dm/games/game.py"]
    ProfileDir["Directory dm/games/id/game.tsv"] --> Load
    Load --> PyAPI["Class Game in dm/games/game.py"]
    PyAPI --> HeaderGen["Function game.header in dm/games/game.py"]
    HeaderGen --> GenHeader["OutputFile game_profile.h"]
    GenHeader --> HostRuntime["HostRuntime hle_svc.c"]
```
*Figure 1: Profile Loading and Header Generation Pipeline mapping system components to code entities (`game.py`, `game_profile.h`, `hle_svc.c`).*

Sources: `[dm/games/0100A83022A22000/game.tsv:1-47]`, `[dm/games/profile_guess.py:1-10]()`

---

## Profile Consumers and Code Entities

The profile data flows across multiple system boundaries, informing host compilation, asset packaging, and offline shader compilation tools without embedding conditional title checks directly into source files [dm/games/0100A83022A22000/game.tsv:1-10]().

```mermaid
graph TD
    ShaderTools["Script shader_split.py"] --> GameModule["Module game.py"]
    HostBuild["Makefile dm/host/Makefile"] --> ProfileHeader["Header game_profile.h"]
    IPAscript["Script build_ipa.sh"] --> GameModule
    GameModule --> TSV["File game.tsv"]
```
*Figure 2: Mapping System Tools to Code Entities in the Profile Subsystem (`shader_split.py`, `game.py`, `game_profile.h`, `build_ipa.sh`).*

Sources: `[dm/games/0100A83022A22000/game.tsv:1-15]`, `[dm/games/profile_guess.py:1-15]()`

---

## Child Pages

For further technical depth on specific components of the game profile subsystem, consult the following child pages:

- **[game.tsv Schema and game_profile.h Generation](#5.1)** — Details the `game.py` API and CLI interface, validated configuration keys (`present_interval`, `core_preempt`, `shared_font`, `feedback_snap`, `alpha_from_red`), memory reserve macros, build rows, and build IDs [dm/games/0100A83022A22000/game.tsv:1-47]().
- **[Per-Title Shader Tables and Manifests](#5.2)** — Covers `shader_map`, `shader_facts`, `shader_pairs`, conflict resolution tables, `bf_want`, `c1_full`, `pso_manifest`, and `dmsh_chain.h` generation and validation [dm/games/01007EF00011E000/README.md:1-10]().
- **[Automatic Profile Guessing](#5.3)** — Covers `profile_guess.py` methods (`facts_of`, `guess`, `shader_sources`) for deriving memory limits, execution backends, SDK versions, and service requirements directly from ExeFS and RomFS when no hand-made profile exists [dm/games/profile_guess.py:1-15]().
- **[Case Studies: Notable Titles](#5.4)** — Provides walkthroughs of per-title `README.md` files for complex ports such as *The Legend of Zelda*, *Paper Mario: The Thousand-Year Door*, and *Absolum*, highlighting specific patches, step pacing, and memory workarounds [dm/games/01007EF00011E000/README.md:1-30](), [dm/games/0100ECD018EBE000/README.md:1-39](), [dm/games/0100A83022A22000/README.md:1-33]().

Sources: `[dm/games/profile_guess.py:1-15]`, `[dm/games/0100A83022A22000/game.tsv:1-47]`, `[dm/games/01007EF00011E000/README.md:1-30]()`

---


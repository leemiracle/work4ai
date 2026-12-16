<!-- source: DeepWiki mcp.deepwiki.com · repo nadavshemesh/silver-reversing-sct · page 6 Auxiliary Tooling and Docs Site · fetched 2026-11-16 -->

# Auxiliary Tooling and Docs Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/catalog/sound.md](docs/catalog/sound.md)
- [docs/index.md](docs/index.md)
- [eng.exe](eng.exe)
- [eng/eng.c](eng/eng.c)

</details>



The auxiliary tooling and documentation site comprise companion utilities and structured reference catalogs that assist developers and reverse engineers in interacting with Silver's proprietary file formats and debugging environments. This includes the dialogue file transformation tool (`eng/eng.c`), instructions for activating the game's hidden debug console (`docs/console`), and the comprehensive documentation corpus (`docs/index.md`) housing asset catalogs for game variables, functions, items, and sound effects.

For deep technical specifics on sub-topics, refer to the respective child pages:
- [eng.exe Dialogue Tool](#6.1)
- [Game Console and Debugging](#6.2)

---

## eng.exe Dialogue Tool (`eng/eng.c`)

Dialogue scripts in Silver are stored in proprietary `.eng` files encrypted via an incremental XOR byte transformation. The auxiliary program `eng/eng.c` handles decoding and encoding these dialogue script assets to and from plain-text readable formats (`.dec`).

The program exposes an entry point `main` [eng/eng.c:56-77]() that accepts an operation mode (`0` for decode, `1` for encode) and an optional target file path. The core transformation logic resides in `xor_file` [eng/eng.c:10-54](), which reads the source binary, applies an initial XOR key of `0x52` incremented by `0x54` per byte, creates a file backup via `backup_file_gcc`, and outputs the processed stream.

```mermaid
graph TD
    A["main(argc, argv)"] -->|Op=0: Decode| B["xor_file(filepath, 0)"]
    A -->|Op=1: Encode| C["xor_file(filepath, 1)"]
    B --> D["backup_file_gcc(filepath)"]
    C --> D
    D --> E["Apply XOR: buff[i] ^ xor_val"]
    E --> F[".dec or .eng Output File"]

    sub: "Code Entity Space"
    click A "eng/eng.c"
    click B "eng/eng.c"
    click C "eng/eng.c"
    click D "file/fileutils.h"
    click E "eng/eng.c"
```
*Figure 1: Control flow and transformations performed by the `eng.exe` toolchain.*

For details, see [eng.exe Dialogue Tool](#6.1).

**Sources:**
- `eng/eng.c`: [eng/eng.c:1-77]()

---

## Game Console and Debugging (`docs/console`)

Silver features an in-game text console used for debugging and viewing runtime diagnostics. By altering specific configuration flags or memory addresses covered under `docs/console/console.md`, developers can activate Silver's read-only console interface. 

The console operates alongside the decompiled script corpus, allowing interactive observation of game state variables, function calls, and error tracking during level script execution.

For details, see [Game Console and Debugging](#6.2).

**Sources:**
- `docs/index.md`: [docs/index.md:14-16]()

---

## Documentation Site & Asset Catalogs (`docs/index.md`)

The documentation site (`docs/index.md`) serves as the central hub for understanding raw script arguments, numeric IDs, and string identifiers mapped to game concepts [docs/index.md:1-27](). It indexes structured markdown catalogs across several domains:

- **Items Catalog**: Maps item IDs to readable names (`docs/catalog/items.md`).
- **Enemies Catalog**: Identifies creature types and behavioral references (`docs/catalog/enemies.md`).
- **Characters Catalog**: Lists game character indices (`docs/catalog/characters.md`).
- **Levels & Zones Catalog**: Correlates map indices to internal zone/room layouts (`docs/catalog/levels.md`).
- **Sound Effects Catalog**: Tabulates sound sets and index mappings for ambient and trigger audio (`docs/catalog/sound.md`).
- **3D Effects Catalog**: References visual particle and spell FX IDs (`docs/catalog/3d_fx.md`).
- **Game Variables & Functions**: Maps memory offsets and native engine hooks (`docs/catalog/gamevars.md`, `docs/catalog/functions.md`).

```mermaid
graph TD
    A["docs/index.md"] --> B["docs/catalog/items.md"]
    A --> C["docs/catalog/enemies.md"]
    A --> D["docs/catalog/sound.md"]
    A --> E["docs/catalog/gamevars.md"]
    A --> F["docs/catalog/functions.md"]
    D --> G["Sound Set Table: sound num -> name"]

    sub: "Natural Language Space to Code Entity Space"
    click A "docs/index.md"
    click D "docs/catalog/sound.md"
    click F "docs/catalog/functions.md"
```
*Figure 2: Structure of the markdown documentation catalogs supporting asset identification.*

**Sources:**
- `docs/index.md`: [docs/index.md:1-27]()
- `docs/catalog/sound.md`: [docs/catalog/sound.md:1-324]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo SuperTux/supertux · page 10 Localization & Assets · fetched 2026-11-12 -->

# Localization & Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/AUTHORS
- data/credits.stxt
- data/levels/bonus1/messages.pot
- data/levels/misc/messages.pot
- data/levels/revenge_in_redmond/messages.pot
- data/levels/world1/messages.pot
- data/levels/world2/messages.pot
- data/levels/world3/messages.pot
- data/levels/world4/messages.pot
- data/locale/messages.pot
- data/music/antarctic/cavetheme.music
- data/music/antarctic/cavetheme.ogg
- data/music/antarctic/cavetheme_alt.music
- data/music/antarctic/cavetheme_alt.ogg
- data/music/antarctic/crystalmine_intro.music
- data/music/antarctic/crystalmine_intro.ogg
- data/music/antarctic/crystalmine_main.music
- data/music/antarctic/crystalmine_main.ogg
- data/music/antarctic/midday.music
- data/music/antarctic/midday.ogg
- data/music/antarctic/midday_alt.music
- data/music/antarctic/skylevel.music
- data/music/antarctic/skylevel.ogg
- data/music/antarctic/sunset.ogg
- data/music/antarctic/underwater.music
- data/music/antarctic/worldmap_ice.ogg

</details>



## Purpose and Scope

The Localization & Assets subsystem manages all externalized content required by SuperTux, separating translatable text strings and game data assets from hardcoded source logic. Localization relies on `gettext`-compatible standards handled through template and portable object files (`.pot`/`.po`), integrated at runtime via `tinygettext`. Game data assets—ranging from levels (`.stl`), worldmaps (`.stwm`), and sprites (`.sprite`) to music playlists (`.music`) and textual documents like credits (`.stxt`)—reside entirely within the `data/` directory tree and are parsed using custom S-expression reader stacks.

As a parent page, this document provides a high-level architectural overview of translation workflows and asset inventories. For deep implementation details, refer to the respective child pages:
- [Translation Workflow](#10.1)
- [Game Data & Asset Formats](#10.2)

Sources: `data/locale/messages.pot` [data/locale/messages.pot:1-65](), `data/credits.stxt` [data/credits.stxt:1-5]()

---

## 10.1. Translation Workflow

Localization in SuperTux permits translating user-facing strings, level dialogue, menus, and credits into multiple languages without modifying core engine binaries. String extraction tools parse source files and asset files (such as `.stxt` and level files) to generate standard `.pot` template files. Translators provide target translations via `.po` files, which are compiled or loaded at runtime using `tinygettext`. Continuous Integration (CI) pipelines automate string extraction and verification to prevent missing translation keys.

For detailed information on scripts like `makepot.sh` and `extract_strings.py`, gettext integrations, and CI localization jobs, see [Translation Workflow](#10.1).

```mermaid
title "TranslationPipeline"
graph TD
  SourceCode["C++ Files / .stxt / Levels"] --> ExtractScript["extract_strings.py / makepot.sh"]
  ExtractScript --> PotFile["data/locale/messages.pot"]
  PotFile --> PoFiles["Language .po Files"]
  PoFiles --> TinyGetText["tinygettext Engine"]
  TinyGetText --> Runtime["SuperTux Runtime UI"]
```

Sources: `data/locale/messages.pot` [data/locale/messages.pot:1-65](), `data/credits.stxt` [data/credits.stxt:1-12]()

---

## 10.2. Game Data & Asset Formats

All non-code game data resides under the `data/` directory and utilizes custom S-expression-based file formats or standard media codecs. This includes level layouts (`.stl`), worldmaps (`.stwm`), configuration text structures (`.stxt`), music descriptors (`.music`), and visual assets. For instance, credits are stored as structured text elements interpreted by the engine text renderer [data/credits.stxt:1-12](), while music tracks are paired with metadata files specifying loop points and author attributions [data/music/antarctic/skylevel.music:1-7]().

For a complete inventory of assets, custom file format grammars (`.sprite`, `.strf`, `.satc`, etc.), and licensing attribution details, see [Game Data & Asset Formats](#10.2).

```mermaid
title "AssetManagementSystem"
graph TD
  DataRoot["data/ Directory"] --> Credits["data/credits.stxt"]
  DataRoot --> MusicTracks["data/music/*.music"]
  DataRoot --> Levels["data/levels/**/*.stl"]
  Credits --> SExprParser["Reader / S-Expression Parser"]
  MusicTracks --> SExprParser
  Levels --> SExprParser
  SExprParser --> GameEngine["SuperTux Runtime Systems"]
```

Sources: `data/credits.stxt` [data/credits.stxt:1-15](), `data/music/antarctic/skylevel.music` [data/music/antarctic/skylevel.music:1-7](), `data/AUTHORS` [data/AUTHORS:1-10]()

---


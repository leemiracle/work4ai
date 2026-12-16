<!-- source: DeepWiki mcp.deepwiki.com · repo OpenCity2k/OpenCity2k · page 5 Command-Line Utilities · fetched 2026-11-16 -->

# Command-Line Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Examples & Utilities/README.md](Examples & Utilities/README.md)

</details>



The OpenCity2k repository provides a suite of command-line utilities located in the `Examples & Utilities/` directory [Examples & Utilities/README.md:1-2](). These scripts serve as both standalone tools for inspecting, editing, and converting city files, scenarios, and assets, as well as reference implementations demonstrating how to interact with the core data model and parsers.

```mermaid
graph TD
    CLI[""Command-Line Utilities""] --> Report[""city_report.py""]
    CLI --> Tools[""city_tools.py""]
    CLI --> Scenario[""scenario_tools.py""]
    CLI --> News[""make_news.py""]
    Report --> CoreParser[""sc2_iff_parse.py""]
    Tools --> Serializer[""sc2_serialize.py""]
    Scenario --> ScenarioMod[""Scenario Class""]
    News --> DataUSA[""data_usa_parse.py""]
```
*Figure 1: CLI Utilities to Code Entity Mapping*
Sources: [Examples & Utilities/README.md:1-74]()

---

## 5.1 City Inspection and Editing

City inspection and modification scripts allow developers and users to read summary metrics from `.sc2` files and perform targeted write operations such as adjusting funds, changing simulation modes, or fixing terrain offsets [Examples & Utilities/README.md:5-18, 48-56]. 

For comprehensive documentation on reporting metrics, read-modify-write workflows, and terrain correction flags, see [City Inspection and Editing](#5.1).

Sources: [Examples & Utilities/README.md:5-56]()

---

## 5.2 Scenario Tools

Scenario manipulation utilities handle the reading, exporting, and authoring of SimCity 2000 scenario files (`.sc2`/`.scn`). They manage embedded PICT graphics data, scenario descriptions, and the 17 distinct win conditions required by the game engine [Examples & Utilities/README.md:65-74].

```mermaid
graph TD
    InputSC2[""Input .sc2 File""] --> ScenarioTools[""scenario_tools.py""]
    ScenarioTools --> ExtractPICT[""Extract PICT Image (-s)""]
    ScenarioTools --> AuthorScenario[""Author New Scenario (-n -c -d -t)""]
    AuthorScenario --> OutputSCN[""Output Scenario File (-o)""]
```
*Figure 2: Scenario Tools Execution Flow*
Sources: [Examples & Utilities/README.md:65-74]()

For details on win condition arrays and image embedding, see [Scenario Tools](#5.2).

Sources: [Examples & Utilities/README.md:65-74]()

---

## 5.3 Text and Newspaper Data

Text extraction utilities parse original game assets from `TEXT_USA` and `DATA_USA` container files (`.DAT`/`.IDX`), converting proprietary text tables into structured JSON. The newspaper generation script uses these parsed records to dynamically assemble headlines, text bodies, and simulated mayor news articles [Examples & Utilities/README.md:57-64].

For full details on text parsing pipelines and news generation syntax, see [Text and Newspaper Data](#5.3).

Sources: [Examples & Utilities/README.md:57-64]()

---


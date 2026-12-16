<!-- source: DeepWiki mcp.deepwiki.com · repo brent-stone/CAN_Reverse_Engineering · page 5 R Empirical Dynamic Modeling Suite · fetched 2026-11-16 -->

# R Empirical Dynamic Modeling Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



The R Empirical Dynamic Modeling Suite provides an independent R-based analysis framework leveraging the `rEDM` package [README.md:30]() to perform Empirical Dynamic Modeling (EDM) and Convergent Cross Mapping (CCM) on vehicle time series data. While the primary pipeline relies on Python for lexical and semantic feature extraction from CAN logs, this R suite investigates non-linear causal relationships among engine RPM, brake pressure, and vehicle speed time series under different driving conditions [README.md:29-34]().

For detailed technical breakdowns, see the child pages:
- **CCM and Cross-Map Scripts** ([CCM and Cross-Map Scripts](#5.1)) — Covers `CCM_speed_brake_rpm.R`, `run_all_xmap.R`, `speed_xmap_rpm.R`, plotting scripts, and serialized state files.
- **R Data Sets and Command Lists** ([R Data Sets and Command Lists](#5.2)) — Covers CSV inputs for brake, RPM, and speed, the `city/` and `home/` driving subsets, and `commands_list*.txt` execution recipes.

```mermaid
graph TD
    A["RScriptsFolder"] --> B["DataSubsets"]
    A --> C["CrossMappingScripts"]
    A --> D["ExecutionRecipes"]
    
    B --> B1["CityDataCSV"]
    B --> B2["HomeDataCSV"]
    
    C --> C1["CCMSpeedBrakeRpm"]
    C --> C2["SpeedXMapRpm"]
    C --> C3["RunAllXMap"]
    
    D --> D1["CommandsListTxt"]
    
    C1 --> E["EDMAnalysisOutputs"]
    C2 --> E
    C3 --> E
    E --> E1["RdaStateFiles"]
    E --> E2["PdfGraphicalOutputs"]

    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
```
*Sources: [README.md:29-34]()*

## Overview of R-Based Causal Analysis

The suite processes pre-extracted time series data representing core vehicle dynamics—specifically engine revolutions per minute (RPM), vehicle speed, and brake pressure [README.md:32](). By applying state-space reconstruction methods provided by the `rEDM` library, analysts can identify causal links between variables that traditional linear correlation matrices might miss. 

The analysis directory contains structured subsets representing distinct driving profiles (such as urban commuting via `city/` and residential routing via `home/`) [README.md:32](). Execution recipes are provided via sequential command lists (`commands_list*.txt`), allowing users to reproduce the state reconstructions, cross-mapping analyses, and PDF graphical reports [README.md:30-34]().

*Sources: [README.md:29-34]()*

---


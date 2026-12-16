<!-- source: DeepWiki mcp.deepwiki.com · repo e-m-b-a/emba · page 7 Extending EMBA · fetched 2026-11-16 -->

# Extending EMBA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [check_project.sh](check_project.sh)
- [config/ai_config.env.template](config/ai_config.env.template)
- [config/bin_version_identifiers/README.md](config/bin_version_identifiers/README.md)
- [config/bin_version_identifiers/log4j-core.json](config/bin_version_identifiers/log4j-core.json)
- [config/gpt_template.json](config/gpt_template.json)
- [config/msf_cve-db.txt](config/msf_cve-db.txt)
- [emba](emba)
- [helpers/helpers_emba_helpers.sh](helpers/helpers_emba_helpers.sh)
- [helpers/helpers_emba_html_generator.sh](helpers/helpers_emba_html_generator.sh)
- [helpers/helpers_emba_parameter_parser.sh](helpers/helpers_emba_parameter_parser.sh)
- [helpers/helpers_emba_prepare.sh](helpers/helpers_emba_prepare.sh)
- [helpers/helpers_emba_print.sh](helpers/helpers_emba_print.sh)
- [modules/F05_qs_resolver.sh](modules/F05_qs_resolver.sh)
- [modules/Q03_localai_connector.sh](modules/Q03_localai_connector.sh)
- [modules/S04_windows_basic_analysis.sh](modules/S04_windows_basic_analysis.sh)
- [modules/S12_binary_protection.sh](modules/S12_binary_protection.sh)
- [modules/S20_shell_check.sh](modules/S20_shell_check.sh)
- [modules/S21_python_check.sh](modules/S21_python_check.sh)
- [modules/S22_php_check.sh](modules/S22_php_check.sh)
- [modules/S23_lua_check.sh](modules/S23_lua_check.sh)
- [modules/S27_perl_check.sh](modules/S27_perl_check.sh)
- [modules/S28_java_check.sh](modules/S28_java_check.sh)
- [modules/template_module.sh](modules/template_module.sh)
- [scan-profiles/default-scan-AI.emba](scan-profiles/default-scan-AI.emba)

</details>



This page provides a comprehensive guide for developers who want to extend EMBA (Embedded Linux Analyzer) with new modules or functionality. It covers the module system architecture, how to create new modules, the AI integration pattern, and the linting workflow for developers.

## Module System Architecture

EMBA's modular architecture allows for easy extension with new functionality. The system consists of several module types that work together in a pipeline to analyze firmware images.

### Module Types

EMBA organizes modules into five distinct categories, each with a specific role in the analysis workflow:

```mermaid
flowchart LR
    subgraph "Module Types"
        P["P-modules\n(Preparation)"]
        S["S-modules\n(Static Analysis)"]
        L["L-modules\n(Live Emulation)"]
        F["F-modules\n(Result Aggregation)"]
        Q["Q-modules\n(AI Analysis)"]
    end
    
    P --> S
    S --> L
    S --> F
    L --> F
    F --> Q

    classDef moduleType stroke:#333,stroke-width:1px;
    class P,S,L,F,Q moduleType;
```

Sources: `[emba:83-109]()`, `[helpers/helpers_emba_print.sh:54-76]()`

- **P-modules**: Prepare the environment and extract firmware for analysis.
- **S-modules**: Perform static analysis on extracted firmware.
- **L-modules**: Execute dynamic analysis through emulation.
- **F-modules**: Aggregate results from various analyses.
- **Q-modules**: Apply AI techniques to analyze results.

## Creating New Modules

### Module Template and Conventions

New modules should be based on `modules/template_module.sh`. The following conventions are mandatory:

1.  **Naming**: Files must follow the pattern `[Type][Number]_[description].sh` (e.g., `S22_php_check.sh`). The main function must match the filename `[modules/S22_php_check.sh:21-21]()`.
2.  **Lifecycle**: Modules must call `module_log_init` at the start `[modules/S22_php_check.sh:22-22]()` and `module_end_log` at the end `[modules/S22_php_check.sh:50-50]()`.
3.  **Variable Prefixes**: Local variables must be prefixed with `l` (e.g., `local lPHP_SCRIPTS_ARR=()`) `[modules/S22_php_check.sh:26-26]()`.
4.  **Logging**: Use `module_title` and `sub_module_title` to organize output `[helpers/helpers_emba_print.sh:82-117]()`.

### Data Flow for New Modules

```mermaid
flowchart TD
    Init["module_log_init()"] --> Title["module_title()"]
    Title --> Dep["Dependency Check"]
    Dep --> Sub["sub_module_title()"]
    Sub --> Core["Core Logic (grep/tool)"]
    Core --> CSV["write_csv_log()"]
    CSV --> AI["write_csv_AI_tmp() (Optional)"]
    AI --> End["module_end_log()"]
```

Sources: `[modules/S22_php_check.sh:21-51]()`, `[helpers/helpers_emba_print.sh:54-117]()`

## Binary Version Identification

If extending EMBA's SBOM capabilities, you can add new identifiers in `config/bin_version_identifiers/`. These are JSON files used to detect software versions in binaries.

**JSON Format:**
- `grep_commands`: Array of strings to find the version in the binary.
- `version_extraction`: Regex to extract the version string.
- `parsing_mode`: Defines how the extracted string is handled.

Sources: `[config/bin_version_identifiers/README.md]()`, `[config/bin_version_identifiers/log4j-core.json]()`

## AI Integration Pattern

EMBA supports AI-assisted analysis (e.g., GPT-4 or LocalAI). To extend a module with AI support:

1.  **Generate Anchor**: Use `openssl rand -hex 8` to create a unique `lAI_ANCHOR` `[modules/S20_shell_check.sh:138-138]()`.
2.  **Priority System**: Assign a priority (`lGPT_PRIO_`). Higher numbers (e.g., 5) indicate more reliable findings, while common files (e.g., busybox) should have lower priority `[modules/S22_php_check.sh:117-154]()`.
3.  **Queue for AI**: Call `write_csv_AI_tmp` to add the finding to the AI processing queue `[modules/S20_shell_check.sh:146-146]()`.
4.  **HTML Anchors**: Use `write_anchor_AI` to insert a placeholder in the logs that `F05_qs_resolver.sh` will later replace with the AI response `[modules/S20_shell_check.sh:149-149]()`.

### AI Resolver Workflow

The `F05_qs_resolver.sh` module acts as the bridge between analysis results and AI responses.

```mermaid
flowchart TD
    S_Mod["S-Module finding"] -- "write_csv_AI_tmp" --> CSV["ai_question.csv.tmp"]
    CSV -- "F05_qs_resolver" --> Q03["Q03_localai_connector"]
    Q03 -- "AI Analysis" --> Response["AI Response File"]
    Response -- "gpt_resolver_csv" --> HTML["Final HTML Report"]
```

Sources: `[modules/F05_qs_resolver.sh:19-64]()`, `[modules/Q03_localai_connector.sh]()`

## Developer Tools and Linting

Before submitting code, developers must use `check_project.sh`. This script performs several checks:

- **Shellcheck**: Validates bash syntax and common errors `[check_project.sh:165-182]()`.
- **Formatting**: Checks for correct tab usage (no tabs allowed) and trailing spaces `[check_project.sh:184-213]()`.
- **Docker**: Validates `docker-compose.yml` configurations `[check_project.sh:150-163]()`.
- **JSON**: Validates the syntax of all JSON configuration files `[check_project.sh:102-111]()`.

### Strict Mode
EMBA supports a strict mode (`-S`) which uses `helpers/helpers_emba_load_strict_settings.sh` to catch unset variables and failed commands immediately `[check_project.sh:31-39]()`.

Sources: `[check_project.sh:1-222]()`, `[helpers/helpers_emba_load_strict_settings.sh]()`

## Adding New Installers
To add a new tool dependency, create a script in `installer/` and register it. The `installer.sh` script orchestrates these sub-installers to set up the environment `[check_project.sh:128-137]()`.

Sources: `[check_project.sh:23-23]()`, `[emba:141-141]()`

---


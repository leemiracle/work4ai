<!-- source: DeepWiki mcp.deepwiki.com · repo iniwap/AIWriteX · page 5 Development · fetched 2026-11-12 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/PULL_REQUEST_TEMPLATE.md
- .gitignore
- .vscode/settings.json
- NOTICE
- main.py

</details>



This page provides an overview of development resources and guidelines for contributors who want to extend or modify AIWriteX. It covers the essential information needed to get started with development, including entry points, environment setup, and legal requirements.

For detailed technical architecture information, see [Architecture Overview](#5.1). For comprehensive development environment setup, see [Development Environment](#5.2). For legal requirements and contribution processes, see [Contributing Guidelines](#5.3).

## Entry Points and Execution Modes

AIWriteX supports multiple execution modes designed for different development and deployment scenarios. The primary entry point is `main.py`, which handles privilege management and mode selection.

### Execution Flow

```mermaid
graph TD
    main_py["main.py"] --> mode_check{"Command line args?"}
    mode_check -->|"-d flag"| dev_mode["run()"]
    mode_check -->|"Other args"| admin_mode["admin_run()"]
    mode_check -->|"No args"| admin_mode
    
    admin_mode --> admin_check{"is_admin()"}
    admin_check -->|"True"| run_func["run()"]
    admin_check -->|"False"| elevate["ShellExecuteW elevation"]
    elevate --> restart["Restart with admin"]
    
    dev_mode --> gui_start["MainGUI.gui_start()"]
    run_func --> gui_start
    
    gui_start --> maingui["src.ai_write_x.gui.MainGUI"]
```

**Development Mode**: Use `python main.py -d` to bypass privilege elevation during development.

**Software Mode**: Default execution requires administrator privileges for system-level operations.

**CLI Mode**: Alternative entry through `crew_main` for direct AI processing without GUI.

Sources: [main.py:104-112](), [main.py:86-102](), [main.py:93-94]()

### Development Environment Integration

The codebase includes VS Code configuration optimized for Python development with specific formatting and linting rules.

```mermaid
graph LR
    vscode_settings[".vscode/settings.json"] --> theme["Atom One Dark"]
    vscode_settings --> flake8_config["flake8 max-line-length=100"]
    vscode_settings --> format_on_save["formatOnSave: true"] 
    vscode_settings --> black_formatter["black-formatter line-length=100"]
    
    flake8_config --> code_quality["Code Quality"]
    black_formatter --> code_formatting["Code Formatting"]
    format_on_save --> auto_format["Automatic Formatting"]
```

Sources: [.vscode/settings.json:1-6]()

## Development Dependencies and Environment

### Runtime Dependencies

The application requires extensive Python packages for AI processing, GUI development, and web integration. Key dependency categories include:

| Category | Key Packages | Purpose |
|----------|--------------|---------|
| AI Framework | `crewai`, `crewai-tools` | Multi-agent AI orchestration |
| GUI | `PySimpleGUI` | Desktop interface |
| Web Processing | `requests`, `BeautifulSoup`, `selenium` | Content acquisition |
| Data Processing | `yaml`, `tomlkit`, `json` | Configuration management |
| Image Processing | `PIL`, `dashscope` | Image generation and manipulation |

### Output Directory Structure

```mermaid
graph TD
    project_root["/"] --> output_dir["output/"]
    output_dir --> article_dir["article/"]
    output_dir --> exe_dir["exe/"]
    
    project_root --> image_dir["image/"]
    image_dir --> preview_kept["preview/ (kept in git)"]
    image_dir --> other_ignored["* (ignored)"]
    
    project_root --> aipy_work["aipy_work/"]
    aipy_work --> aipy_ignored["* (ignored)"]
    aipy_work --> gitkeep_kept[".gitkeep (kept)"]
    
    project_root --> logs_dir["logs/"]
    logs_dir --> log_files["*.log (ignored)"]
```

Sources: [.gitignore:8-17]()

## Legal and Licensing Framework

AIWriteX operates under a dual licensing structure that developers must understand before contributing.

### License Structure

```mermaid
graph TD
    apache_license["Apache License 2.0"] --> base_rights["Base Rights"]
    notice_file["NOTICE"] --> additional_terms["Additional Terms"]
    
    base_rights --> modify["Modify Code"]
    base_rights --> personal_use["Personal Use"]
    
    additional_terms --> non_commercial["Non-commercial Use Only"]
    additional_terms --> no_distribution["No Distribution Without Authorization"]
    additional_terms --> no_saas["No Third-party Services"]
    additional_terms --> attribution_required["Attribution Required"]
    
    non_commercial --> personal_profit["Personal Profit OK"]
    no_distribution --> contact_required["Contact: iniwaper@gmail.com"]
```

### Contribution Requirements

All pull requests must satisfy specific legal and technical requirements defined in the PR template:

- Acknowledgment of `LICENSE` and `NOTICE` terms
- Confirmation of non-commercial compliance
- Preservation of license files
- Local testing validation

Sources: [NOTICE:1-48](), [.github/PULL_REQUEST_TEMPLATE.md:1-18]()

## Development Workflow Integration

### Console Output Handling

The codebase includes specialized handling for GUI mode execution where standard console output may not be available:

```python
# Console redirection for GUI mode
if sys.stdout is None or not hasattr(sys.stdout, "write"):
    sys.stdout = StringIO()
```

This prevents crashes when the AI processing components attempt to write to console output in GUI-only environments.

### AIPy Integration Fixes

The code includes specific workarounds for the `aipyapp` package integration:

```python
# Safe os.write wrapper for GUI mode
def safe_os_write(fd, data):
    try:
        return original_os_write(fd, data)  
    except OSError as e:
        if e.errno == 9 and fd == 1:  # Bad file descriptor on stdout
            return len(data)  # Simulate successful write
        raise
```

Sources: [main.py:56-77]()

## Next Steps for Developers

### Architecture Understanding
Start with [Architecture Overview](#5.1) to understand the system's technical design patterns, CrewAI integration, and component relationships.

### Environment Setup  
Follow [Development Environment](#5.2) for complete setup instructions including VS Code configuration, dependency management, and debugging setup.

### Contributing Process
Review [Contributing Guidelines](#5.3) for detailed legal requirements, coding standards, and the contribution workflow process.

### Key Development Areas

| Component | Entry Point | Purpose |
|-----------|-------------|---------|
| GUI System | `src.ai_write_x.gui.MainGUI` | User interface development |
| AI Processing | CrewAI agents and tasks | Content generation logic |  
| Configuration | YAML/TOML config files | System behavior customization |
| Publishing | WeChat API integration | Content distribution |

Sources: [main.py:83](), [main.py:48-49]()

---


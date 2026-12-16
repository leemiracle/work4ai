<!-- source: DeepWiki mcp.deepwiki.com · repo Owez/yark · page 7 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [yark/__main__.py](yark/__main__.py)
- [yark/templates/base.html](yark/templates/base.html)

</details>



This guide provides comprehensive information for developers who want to contribute to or extend the Yark YouTube archiving tool. It covers the development environment setup, project structure, workflow, and best practices. For information about using Yark as an end user, see [Command Line Interface](#3) or [Usage Examples](#6).

## Setting Up the Development Environment

Yark uses Poetry for dependency management, which simplifies the setup process for developers.

### Prerequisites

- Python 3.9 or higher
- Git
- Poetry (dependency management tool)

### Installation for Development

1. Clone the repository:
   ```bash
   git clone https://github.com/Owez/yark.git
   cd yark
   ```

2. Install dependencies using Poetry:
   ```bash
   poetry install
   ```

   This will create a virtual environment and install all dependencies, including development dependencies.

3. Activate the Poetry shell:
   ```bash
   poetry shell
   ```

Sources: [pyproject.toml:1-37]()

## Project Structure

Yark follows a modular architecture to maintain separation of concerns and ensure maintainability.

### Directory Layout Diagram

```mermaid
graph TD
    subgraph "Project Root"
        pyproject["pyproject.toml"]
        poetry["poetry.lock"]
        readme["README.md"]
        yark_dir["yark/"]
    end

    subgraph "Yark Package"
        yark_dir --> init["__init__.py"]
        yark_dir --> main["__main__.py"]
        yark_dir --> cli["cli.py"]
        yark_dir --> channel["channel.py"]
        yark_dir --> video["video.py"]
        yark_dir --> reporter["reporter.py"]
        yark_dir --> viewer["viewer.py"]
        yark_dir --> templates["templates/"]
    end

    subgraph "Templates"
        templates --> base["base.html"]
        templates --> index["index.html"]
        templates --> channel_html["channel.html"]
        templates --> video_html["video.html"]
    end

    cli --> channel
    channel --> video
    channel --> reporter
    viewer --> channel
    viewer --> templates

    classDef core fill:#eee,stroke:#333,stroke-width:1px;
    classDef config fill:#eee,stroke:#333,stroke-width:1px;
    class channel,video,reporter,viewer core;
    class pyproject,poetry,readme config;
```

Sources: [pyproject.toml:1-37](), [yark/__main__.py:1-6]()

### Core Modules Overview

| Module | Purpose |
|--------|---------|
| `cli.py` | Command-line interface and entry point for all user commands |
| `channel.py` | Handles YouTube channel metadata and archive management |
| `video.py` | Manages individual video entries, thumbnails and metadata |
| `reporter.py` | Tracks and reports on changes to archived content |
| `viewer.py` | Flask-based web interface for browsing archives |

## Development Workflow

### Core Development Flow

```mermaid
flowchart LR
    subgraph "Development Process"
        direction TB
        setup["Set Up Environment"] --> feature["Develop Feature/Fix"]
        feature --> test["Test Changes"]
        test --> pr["Create Pull Request"]
    end

    subgraph "Testing Methods"
        direction TB
        manual["Manual Testing"] 
        typechecking["Run Type Checking"]
        formatting["Code Formatting"]
    end

    test --> manual
    test --> typechecking
    test --> formatting

    classDef process fill:#eee,stroke:#333,stroke-width:1px;
    classDef testing fill:#eee,stroke:#333,stroke-width:1px;
    class setup,feature,test,pr process;
    class manual,typechecking,formatting testing;
```

Sources: [pyproject.toml:27-32]()

### Using Development Tools

Yark leverages several development tools to ensure code quality:

1. **Type Checking with mypy**:
   ```bash
   poetry run mypy yark
   ```

2. **Code Formatting with Black**:
   ```bash
   poetry run black yark
   ```

3. **Running the CLI during development**:
   ```bash
   poetry run yark [command]
   ```

Sources: [pyproject.toml:24-25](), [pyproject.toml:27-32]()

## System Architecture for Developers

Understanding Yark's architecture is essential for development. The following diagrams illustrate the key components and their interactions.

### Component Architecture Diagram

```mermaid
graph TD
    user["User"] --> cli["CLI (_cli)"]
    
    cli --> new["new_command()"]
    cli --> refresh["refresh_command()"]
    cli --> view["view_command()"]
    cli --> report["report_command()"]
    
    new --> Channel["Channel Class"]
    refresh --> Channel
    view --> Viewer["Flask Viewer"]
    report --> Reporter["Reporter Class"]
    
    Channel --> Video["Video Class"]
    Channel --> Element["Element Class"]
    Channel --> Reporter
    Video --> Thumbnail["Thumbnail Class"]
    Video --> Note["Note Class"]
    
    Viewer --> routes["Flask Routes"]
    routes --> templates["Jinja2 Templates"]
    
    Channel --> ytdlp["yt-dlp Library"]
    
    classDef userInterface fill:#eee,stroke:#333,stroke-width:1px;
    classDef coreClasses fill:#eee,stroke:#333,stroke-width:1px;
    classDef helpers fill:#eee,stroke:#333,stroke-width:1px;
    
    class cli,Viewer,routes userInterface;
    class Channel,Video,Element,Reporter,Thumbnail,Note coreClasses;
    class ytdlp,templates helpers;
```

Sources: [pyproject.toml:16-22]()

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI Interface"
    participant Channel as "Channel Manager"
    participant Video as "Video Manager"
    participant YTDLP as "yt-dlp Library"
    participant FS as "File System"
    participant Viewer as "Web Viewer"
    
    User->>CLI: Executes command
    
    alt new command
        CLI->>Channel: Create new channel
        Channel->>YTDLP: Get channel metadata
        YTDLP-->>Channel: Return metadata
        Channel->>Video: Create video objects
        Channel->>FS: Save metadata (yark.json)
    else refresh command
        CLI->>Channel: Load channel
        Channel->>YTDLP: Get updated metadata
        YTDLP-->>Channel: Return metadata
        Channel->>Video: Update video objects
        Video->>YTDLP: Download videos/thumbnails
        YTDLP-->>FS: Save videos/thumbnails
        Channel->>FS: Update metadata
    else view command
        CLI->>Viewer: Start web server
        Viewer->>FS: Load channel data
        User->>Viewer: Browse in web browser
    else report command
        CLI->>Channel: Load channel
        Channel->>CLI: Get report data
        CLI->>User: Display report
    end
```

Sources: [pyproject.toml:16-22]()

## Package Dependencies

Yark relies on several external libraries to provide its functionality.

### Runtime Dependencies

| Package | Purpose |
|---------|---------|
| `Flask` | Web interface for browsing archived content |
| `requests` | HTTP requests for metadata retrieval |
| `colorama` | Terminal output coloring |
| `yt-dlp` | Core YouTube downloading functionality |
| `progress` | Progress bar display during operations |

### Development Dependencies

| Package | Purpose |
|---------|---------|
| `mypy` | Static type checking |
| `poethepoet` | Task runner for Poetry projects |
| `types-*` | Type stubs for external packages |
| `black` | Code formatting |

Sources: [pyproject.toml:16-22](), [pyproject.toml:27-32]()

## Building and Packaging

Yark uses Poetry for packaging and distribution.

### Building the Package

To build a distribution package:

```bash
poetry build
```

This will create both a source distribution and a wheel in the `dist/` directory.

### Versioning

Version numbers are managed in the `pyproject.toml` file. When releasing a new version:

1. Update the version in `pyproject.toml`
2. Create a Git tag for the release
3. Build and publish the package

Sources: [pyproject.toml:2-3]()

## Web Viewer Development

The web viewer is a Flask application that allows browsing archived content through a web interface.

### Template Structure Diagram

```mermaid
graph TD
    base["base.html (Layout Template)"] --> index["index.html (Home Page)"]
    base --> channel["channel.html (Channel View)"]
    base --> video["video.html (Video Player)"]
    
    index --- listing["Channel Listing"]
    channel --- tabs["Content Tabs<br>(Videos/Livestreams/Shorts)"]
    video --- player["Video Player"]
    video --- metadata["Metadata History"]
    video --- notes["Notes System"]
    
    classDef template fill:#eee,stroke:#333,stroke-width:1px;
    classDef component fill:#eee,stroke:#333,stroke-width:1px;
    
    class base,index,channel,video template;
    class listing,tabs,player,metadata,notes component;
```

Sources: [yark/templates/base.html:1-182]()

### Flask Routes

When developing new functionality for the web viewer, you'll typically work with these routes:

- `/` - Index page showing all archived channels
- `/channel/<name>` - Channel overview
- `/channel/<name>/<kind>/<id>` - Individual video view
- `/archive/<name>/video/<file>` - Video file serving
- `/archive/<name>/thumbnail/<id>` - Thumbnail serving

## Contribution Guidelines

When contributing to Yark, please follow these guidelines:

1. **Code Style**: Follow PEP 8 and use Black for formatting
2. **Type Hints**: Add appropriate type hints to all new functions and classes
3. **Documentation**: Document new features with docstrings and update README if necessary
4. **Testing**: Manually test all changes and ensure type checking passes
5. **Pull Requests**: Create focused PRs with clear descriptions of changes

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Format your code with Black
5. Run type checking with mypy
6. Submit a pull request with a clear description

Sources: [pyproject.toml:27-32]()

## Extension Points

Yark is designed to be extensible. Here are the main extension points for adding new features:

### Adding New CLI Commands

To add a new command to the CLI, update the `cli.py` file with a new command function and add it to the command parser.

### Extending the Web Viewer

To add new views or features to the web interface:

1. Add new route handlers in `viewer.py`
2. Create new templates in the `templates/` directory
3. Update existing templates if necessary

### Custom Metadata Tracking

To track additional metadata for videos or channels:

1. Extend the `Element` class in `video.py` for new metadata types
2. Add new fields to the `Video` or `Channel` classes
3. Update the metadata parsing in the `update` methods

## Troubleshooting Development Issues

### Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Package dependency conflicts | Run `poetry update` to resolve dependency issues |
| Type checking errors | Review the error message and add appropriate type annotations |
| Import errors during development | Ensure you're running within the Poetry virtual environment |
| Web viewer template changes not appearing | Restart the Flask server to pick up template changes |

## Additional Resources

For more detailed information on specific components of Yark, refer to:

- [Channel Management](#4.1) - Details on how channels are managed
- [Video Management](#4.2) - Information about video handling
- [Web Viewer](#4.3) - In-depth documentation on the web interface
- [API Reference](#7.2) - Comprehensive API documentation

---


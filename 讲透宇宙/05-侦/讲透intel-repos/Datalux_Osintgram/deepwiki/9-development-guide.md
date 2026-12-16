<!-- source: DeepWiki mcp.deepwiki.com · repo Datalux/Osintgram · page 9 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [config/settings.json](config/settings.json)
- [doc/CHANGELOG.md](doc/CHANGELOG.md)
- [docker_reqs.txt](docker_reqs.txt)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This guide provides comprehensive information for developers who want to contribute to or modify the Osintgram codebase. It covers development environment setup, project structure, contribution workflow, and best practices. For general usage information, see [Overview](#1), and for deployment options, refer to [Deployment](#7).

## Development Environment Setup

### Prerequisites

Before beginning development on Osintgram, ensure you have the following:

- Python 3.6 or higher
- Git
- Basic understanding of Instagram API concepts
- Text editor or IDE (VSCode, PyCharm, etc.)

### Setting Up Local Environment

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Datalux/Osintgram.git
   cd Osintgram
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   # On Linux/macOS
   source venv/bin/activate
   # On Windows
   venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure credentials:**
   Create a `credentials.ini` file in the root directory with your Instagram credentials:
   ```ini
   [Credentials]
   username = your_username
   password = your_password
   ```

5. **Create settings file:**
   Ensure an empty `settings.json` file exists in the `config` directory.

Sources: [requirements.txt](), [.gitignore]()

## Project Architecture

### High-Level Architecture

The following diagram illustrates the high-level architecture of Osintgram:

```mermaid
graph TD
    subgraph "Core Components"
        CLI["Command Line Interface<br>main.py"]
        OsintgramCore["Osintgram Core<br>src/Osintgram.py"]
        Output["Output System"]
        Config["Configuration<br>credentials.ini<br>settings.json"]
    end
    
    User["User"] --> CLI
    CLI --> OsintgramCore
    OsintgramCore --> Instagram["Instagram API"]
    OsintgramCore --> Geolocation["Geolocation Services"]
    OsintgramCore --> Output
    
    Output --> Console["Console Output"]
    Output --> FileOutput["Text Files"]
    Output --> JsonOutput["JSON Files"]
    Output --> MediaOutput["Downloaded Media"]
    
    Config --> OsintgramCore
```

Sources: [src/Osintgram.py](), [main.py](), [config/settings.json]()

### Development Class Structure

The following diagram shows the key classes and their relationships in the Osintgram codebase:

```mermaid
classDiagram
    class Osintgram {
        -api: Client
        -target_id: str
        -is_private: bool
        -writeFile: bool
        -jsonDump: bool
        -output_dir: str
        +__init__(target, is_file, is_json, is_cli, output_dir, clear_cookies)
        +setTarget(target)
        +get_user_info()
        +get_followers()
        +get_followings()
        +various command methods()
    }
    
    class Main {
        +printlogo()
        +cmdlist()
        +signal_handler()
        +completer(text, state)
        +run()
    }
    
    class PrintColors {
        +BLACK, RED, GREEN, YELLOW, BLUE, MAGENTA, CYAN, WHITE
        +has_colours(stream)
        +printout(text, colour)
    }
    
    class Artwork {
        +ascii_art: str
    }
    
    Main --> Osintgram: creates
    Main --> PrintColors: uses
    Main --> Artwork: uses
    Osintgram --> PrintColors: uses
```

Sources: [src/Osintgram.py](), [main.py](), [src/printcolors.py](), [src/Artwork.py]()

## Key Files and Directories

Understanding the project structure is essential for effective development:

| Path | Description |
|------|-------------|
| `main.py` | Entry point, implements CLI and command handling |
| `src/Osintgram.py` | Core class implementing all Instagram data collection functions |
| `src/printcolors.py` | Utility for colored console output |
| `src/Artwork.py` | ASCII art for the application banner |
| `requirements.txt` | Python dependencies |
| `credentials.ini` | User credentials (not tracked in git) |
| `config/settings.json` | Configuration settings |
| `output/` | Directory for storing command outputs |
| `doc/` | Documentation including changelog |

Sources: [.gitignore](), [requirements.txt](), [doc/CHANGELOG.md]()

## Development Workflow

### Command Implementation Pattern

When adding new commands to Osintgram, follow this workflow pattern:

```mermaid
flowchart TD
    A["Identify New Feature Need"] --> B["Add Method to Osintgram Class"]
    B --> C["Implement API Interactions"]
    C --> D["Add Output Formatting"]
    D --> E["Register Command in main.py"]
    E --> F["Document Command in Wiki"]
    F --> G["Update CHANGELOG.md"]
```

Sources: [src/Osintgram.py](), [main.py](), [doc/CHANGELOG.md]()

### Adding a New Command

To add a new command to Osintgram, follow these steps:

1. **Add a method to the Osintgram class** in `src/Osintgram.py` that implements the functionality:
   ```python
   def get_new_feature(self):
       # Implement your feature
       # Use Instagram API through self.api
       # Format output appropriately
       # Handle the file/JSON output if needed
   ```

2. **Register the command in `main.py`** by adding it to the command list and command handler:
   ```python
   # Add to cmdlist() function
   "newfeature    Get new feature data\n"
   
   # Add to command handling in run() function
   elif cmd == "newfeature":
       osintgram.get_new_feature()
   ```

3. **Update documentation** including this wiki and `doc/CHANGELOG.md`

Sources: [src/Osintgram.py](), [main.py](), [doc/CHANGELOG.md]()

## Output System

Osintgram provides multiple output options that your development should support:

### Output Pattern Diagram

```mermaid
flowchart TD
    A["Command Execution"] --> B{"Output Settings Check"}
    B -->|"Console Only"| C["Format for Console"]
    B -->|"FILE=y"| D["Write to Text File"]
    B -->|"JSON=y"| E["Write to JSON File"]
    C --> F["Print to Console"]
    D --> F
    E --> F
```

### Implementing File Output

When implementing a new command that needs to support file output, follow this pattern in your method:

```python
def get_new_feature(self):
    # Get data from Instagram API
    data = self.api.get_something()
    
    # Process data
    results = process_data(data)
    
    # Prepare output
    if self.writeFile:
        file_name = "newfeature_" + self.target + ".txt"
        file_path = os.path.join(self.output_dir, file_name)
        with open(file_path, "w") as f:
            for item in results:
                f.write(f"{item}\n")
    
    # JSON output
    if self.jsonDump:
        json_data = {"newfeature": results}
        json_file_name = "newfeature_" + self.target + ".json"
        json_file_path = os.path.join(self.output_dir, json_file_name)
        with open(json_file_path, "w") as f:
            json.dump(json_data, f)
    
    # Console output
    for item in results:
        print(item)
```

Sources: [src/Osintgram.py]()

## Handling Instagram API

The Osintgram project uses the `instagram-private-api` library to interact with Instagram. When working with the API:

1. **Use the existing API client** available through `self.api` in the Osintgram class
2. **Handle rate limiting** by adding appropriate delays when necessary
3. **Handle authentication errors** gracefully
4. **Check for target privacy** using `self.is_private` before accessing private data

Example pattern:

```python
def get_user_data(self):
    try:
        # Check if target is private and we're not following
        if self.is_private and not self.following:
            print("Target is private and you are not following them")
            return
            
        # Make API call
        response = self.api.user_info(self.target_id)
        
        # Process and output data
        # ...
        
    except Exception as e:
        print(f"Error: {e}")
```

Sources: [src/Osintgram.py](), [requirements.txt]()

## Testing

Currently, Osintgram does not have a formal testing framework. As a best practice for development:

1. **Manually test all changes** before submitting
2. **Test with both public and private profiles**
3. **Test all output formats** (console, file, JSON)
4. **Verify Docker compatibility** if making significant changes

## Contributing to Osintgram

### Contribution Workflow

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Create Feature Branch"]
    B --> C["Implement Changes"]
    C --> D["Test Changes"]
    D --> E["Update Documentation"]
    E --> F["Submit Pull Request"]
```

### Pull Request Guidelines

1. **Create a descriptive branch name** related to your feature or fix
2. **Make focused, atomic commits** with clear messages
3. **Document all new functionality**
4. **Update the CHANGELOG.md** with your changes under an "Unreleased" section
5. **Ensure compatibility** with all deployment methods (local Python, Docker, Docker Compose)

Sources: [doc/CHANGELOG.md]()

## Version Control Practices

Osintgram follows standard Git practices:

1. **Feature branches** should be created for new features or fixes
2. **Commit messages** should be clear and descriptive
3. **Changes should be atomic** and focused on a single issue
4. **Sensitive files** like credentials are excluded via `.gitignore`

Sources: [.gitignore](), [doc/CHANGELOG.md]()

## Release Process

Based on the changelog, Osintgram follows a semantic versioning approach:

1. **Major versions** for significant changes or API breaking changes
2. **Minor versions** for new features and enhancements
3. **Patch versions** for bug fixes

When preparing for a release:

1. **Update CHANGELOG.md** with all changes since the last release
2. **Test all functionality** with different deployment options
3. **Ensure documentation** is up to date

Sources: [doc/CHANGELOG.md]()

## Docker Development

If you're developing with Docker:

1. **Use the provided Dockerfile** for testing changes
2. **Test with Docker Compose** if making significant changes
3. **Update docker_reqs.txt** if adding new dependencies

```bash
# Build and run with Docker
docker build -t osintgram .
docker run -it osintgram

# Or use Docker Compose
docker-compose up
```

Sources: [docker_reqs.txt]()

## Dependency Management

The project dependencies are listed in `requirements.txt` and `docker_reqs.txt`. When adding or updating dependencies:

1. **Add to both files** if needed for all environments
2. **Test compatibility** with existing dependencies
3. **Pin specific versions** when necessary for stability

Sources: [requirements.txt](), [docker_reqs.txt]()

## Additional Development Resources

- Instagram Private API Documentation: https://github.com/ping/instagram_private_api
- Python Requests Library: https://requests.readthedocs.io/
- ReadLine Documentation: https://docs.python.org/3/library/readline.html

## Conclusion

This development guide provides the foundation for contributing to Osintgram. By following these guidelines and patterns, you can effectively modify the codebase and add new features while maintaining compatibility with the existing architecture and deployment options.

For specific questions or assistance, create an issue on the GitHub repository or reach out to the project maintainers.
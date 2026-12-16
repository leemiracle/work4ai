<!-- source: DeepWiki mcp.deepwiki.com · repo cuckoosandbox/cuckoo · page 7 Development and Deployment · fetched 2026-11-16 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [README.rst](README.rst)
- [appveyor.yml](appveyor.yml)
- [cuckoo/apps/apps.py](cuckoo/apps/apps.py)
- [cuckoo/common/config.py](cuckoo/common/config.py)
- [cuckoo/compat/config.py](cuckoo/compat/config.py)
- [cuckoo/core/init.py](cuckoo/core/init.py)
- [cuckoo/core/startup.py](cuckoo/core/startup.py)
- [cuckoo/main.py](cuckoo/main.py)
- [cuckoo/private/cwd/conf/cuckoo.conf](cuckoo/private/cwd/conf/cuckoo.conf)
- [cuckoo/private/db_migration/versions/from_205_to_206_add_machine_rcparams.py](cuckoo/private/db_migration/versions/from_205_to_206_add_machine_rcparams.py)
- [docs/book/conf.py](docs/book/conf.py)
- [docs/book/development/code_style.rst](docs/book/development/code_style.rst)
- [docs/book/introduction/community.rst](docs/book/introduction/community.rst)
- [docs/book/introduction/index.rst](docs/book/introduction/index.rst)
- [docs/contributing.md](docs/contributing.md)
- [docs/issue_template.md](docs/issue_template.md)
- [docs/pull_request_template.md](docs/pull_request_template.md)
- [setup.py](setup.py)
- [stuff/patch_version.py](stuff/patch_version.py)
- [tests/files/conf/20c2_plain/cuckoo.conf](tests/files/conf/20c2_plain/cuckoo.conf)
- [tests/test_apps.py](tests/test_apps.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_init.py](tests/test_init.py)
- [tests/test_startup.py](tests/test_startup.py)

</details>



This section provides technical information for developers working with the Cuckoo codebase. It covers development environment setup, build processes, continuous integration setup, and deployment strategies. For information about extending Cuckoo with custom modules, see [Extending Cuckoo](#7.2).

## Setting Up a Development Environment

Cuckoo Sandbox is written primarily in Python and requires Python 2.7. Working with the codebase requires a proper development environment.

### Prerequisites

- Python 2.7 (Python 3 is not currently supported)
- Git for version control
- Virtualization software (VirtualBox, KVM, etc.)
- Required system dependencies

```bash
# Ubuntu/Debian system dependencies
sudo apt-get install python-dev python-libvirt libffi-dev libssl-dev
sudo apt-get install swig libpq-dev libmysqlclient-dev
```

Sources: [setup.py:1-16](), [.travis.yml:17-23]()

### Clone and Install for Development

```bash
# Clone the repository
git clone https://github.com/cuckoosandbox/cuckoo.git
cd cuckoo

# Install in development mode
pip install -e .
```

This will install Cuckoo in development mode, allowing you to modify the code and see changes immediately.

### Cuckoo Working Directory (CWD)

Cuckoo uses a working directory concept to separate code from configuration and analysis data. When developing, you'll want to create a dedicated CWD:

```bash
# Create a new CWD
cuckoo -d --cwd /path/to/cwd init
```

The CWD contains:
- `conf/`: Configuration files
- `storage/`: Analysis data, binaries, and baselines
- `log/`: Log files
- `yara/`: YARA rules
- `monitor/`: Monitor binaries

Sources: [cuckoo/main.py:43-92](), [tests/test_init.py:62-77]()

## Project Structure

### Core Components

Cuckoo's architecture is modular and consists of several key components:

```mermaid
graph TD
    A["Cuckoo Core"] --> B["Configuration System"]
    A --> C["Database"]
    A --> D["Scheduler"]
    A --> E["Result Server"]
    
    F["Analysis Modules"] --> G["Machinery Modules"]
    F --> H["Processing Modules"]
    F --> I["Reporting Modules"]
    F --> J["Signatures"]
    
    A --> F
    K["CLI/Web Interface"] --> A
```

Sources: [cuckoo/main.py:217-249](), [cuckoo/core/startup.py:262-290]()

### Key Python Modules

| Module | Purpose |
|--------|---------|
| `cuckoo.main` | Main entry point and CLI interface |
| `cuckoo.core` | Core functionality (scheduler, database, etc.) |
| `cuckoo.common` | Shared utilities and abstractions |
| `cuckoo.machinery` | VM management interfaces |
| `cuckoo.processing` | Analysis processing modules |
| `cuckoo.reporting` | Report generation modules |
| `cuckoo.apps` | Application components and utilities |

Sources: [cuckoo/main.py:14-39](), [cuckoo/core/startup.py:262-290]()

### Command Lifecycle

The following diagram shows the lifecycle of a Cuckoo command:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Cuckoo CLI"
    participant Init as "Initialization"
    participant Commands as "Command Handlers"
    participant Core as "Cuckoo Core"
    
    User->>CLI: Execute command
    CLI->>Init: Parse arguments
    Init->>Init: Decide CWD
    Init->>Init: Setup logging
    Init->>Commands: Invoke command handler
    opt If running main Cuckoo process
        Commands->>Init: cuckoo_init()
        Init->>Core: Initialize components
        Core->>Core: Run analysis loop
    end
```

Sources: [cuckoo/main.py:249-308](), [cuckoo/main.py:128-216]()

## Building and Testing

### Running Tests

Cuckoo uses pytest for testing. To run the test suite:

```bash
# Install test dependencies
pip install pytest pytest-cov codecov

# Run tests
pytest --cov=cuckoo
```

Sources: [.travis.yml:94-95](), [appveyor.yml:52-53]()

### Test Structure

Tests are organized in the `tests/` directory, mirroring the module structure:

```
tests/
├── test_apps.py       # Tests for cuckoo.apps
├── test_config.py     # Tests for configuration system
├── test_init.py       # Tests for initialization
├── test_startup.py    # Tests for startup routines
└── ...
```

Sources: [tests/test_apps.py:1-4](), [tests/test_config.py:1-4]()

### Building a Distribution

To build a distributable package:

```bash
# Fetch monitor components
python stuff/monitor.py

# Build the distribution
python setup.py sdist
```

The resulting package will be in the `dist/` directory.

Sources: [setup.py:105-109](), [.travis.yml:63-64]()

## Continuous Integration

Cuckoo uses both Travis CI (for Linux/macOS) and AppVeyor (for Windows) for continuous integration.

### CI Process Diagram

```mermaid
flowchart TD
    A["Code Push/PR"] --> B["Travis CI (Linux/macOS)"]
    A --> C["AppVeyor (Windows)"]
    
    B --> D["Install Dependencies"]
    C --> D
    
    D --> E["Setup Cuckoo CWD"]
    E --> F["Download Monitor Components"]
    F --> G["Run Test Suite"]
    G --> H["Submit Coverage Report"]
    
    H --> I["Success/Failure Notification"]
```

Sources: [.travis.yml:61-99](), [appveyor.yml:30-56]()

### Travis CI Configuration

Key aspects of the Travis CI configuration:
- Builds on Python 2.7 for Linux and macOS
- Installs system dependencies
- Sets up test databases (MongoDB, MySQL, PostgreSQL)
- Runs the test suite with coverage reporting

Sources: [.travis.yml:1-108]()

### AppVeyor Configuration

Key aspects of the AppVeyor configuration:
- Builds on Python 2.7 for Windows
- Sets up test databases
- Runs the test suite with coverage reporting

Sources: [appveyor.yml:1-57]()

## Deployment

### Installation Methods

Cuckoo can be installed in two primary ways:

1. **From PyPI (recommended for users):**
   ```bash
   pip install -U cuckoo
   ```

2. **From source (for developers):**
   ```bash
   python setup.py sdist
   pip install dist/Cuckoo-*.tar.gz
   ```

Sources: [setup.py:150-186](), [README.rst:26-28]()

### System Deployment Diagram

```mermaid
graph TD
    subgraph "Frontend Layer"
        A["Web Interface"] --- B["REST API"]
    end
    
    subgraph "Core Layer"
        C["Cuckoo Core"]
        D["Result Server"]
        E["Scheduler"]
    end
    
    subgraph "Analysis Layer"
        F["Virtual Machines"]
        G["Analyzer Components"]
        H["Monitor DLLs"]
    end
    
    subgraph "Utility Layer"
        I["Rooter"]
        J["Processing Workers"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    E --> F
    F --> G
    G --> H
    C --> I
    C --> J
```

Sources: [cuckoo/main.py:400-455](), [cuckoo/main.py:456-491]()

### Production Deployment Considerations

For production deployment, consider:

1. **Use a dedicated user account**: Running Cuckoo as root is not recommended.
2. **Configure a supervisor**: Use supervisord or systemd to manage Cuckoo processes.
3. **Web server proxy**: For web interface, use Nginx or Apache as a reverse proxy.
4. **Database**: Use PostgreSQL for better performance with large datasets.
5. **Distributed setup**: Consider using Cuckoo's distributed mode for scaling.

The Cuckoo CLI can generate configuration files for various deployment scenarios:

```bash
# Generate supervisor configuration
cuckoo --user cuckoo init

# Generate web server (uWSGI/Nginx) configuration
cuckoo web --uwsgi
cuckoo web --nginx

# Generate API server configuration
cuckoo api --uwsgi
cuckoo api --nginx
```

Sources: [cuckoo/main.py:482-538](), [cuckoo/main.py:539-661](), [cuckoo/core/init.py:13-37]()

## Upgrading Cuckoo

### Version Migration

Cuckoo includes migration tools for updating between versions:

```bash
# Migrate database to latest version
cuckoo migrate

# Migrate distributed database
cuckoo distributed migrate
```

The migration process handles:
- Database schema changes
- Configuration file updates
- CWD structure changes

Sources: [cuckoo/apps/apps.py:479-488](), [cuckoo/main.py:684-693](), [cuckoo/main.py:806-819]()

### CWD Migration

When updating Cuckoo, the CWD structure might need updates:

```mermaid
flowchart TD
    A["Start Cuckoo"] --> B{"CWD Version Check"}
    B -- "Outdated CWD" --> C["Run migrate_cwd()"]
    C --> D["Update CWD Files"]
    D --> E["Update CWD Version Marker"]
    B -- "Up to date" --> F["Continue Startup"]
    E --> F
```

Migrations ensure backward compatibility while allowing improvements to the CWD structure.

Sources: [cuckoo/main.py:174-179](), [cuckoo/apps/apps.py:489-505]()

## Environment Variables

Cuckoo respects several environment variables for configuration:

| Variable | Purpose |
|----------|---------|
| `CUCKOO_CWD` | Specify the Cuckoo Working Directory |
| `CUCKOO` | Legacy way to specify CWD |
| `CUCKOO_APP` | Specify which app component is running |
| `VIRTUAL_ENV` | Used to detect virtualenv paths |

Sources: [cuckoo/main.py:266-273](), [tests/test_config.py:83-92]()

## Troubleshooting Development Issues

Common development issues and their solutions:

1. **Missing dependencies**: Make sure all requirements are installed
   ```bash
   pip install -r requirements.txt
   ```

2. **Monitor binaries**: Ensure monitor binaries are downloaded
   ```bash
   python stuff/monitor.py
   ```

3. **Database migration errors**: Reset and migrate the database
   ```bash
   cuckoo clean
   cuckoo migrate
   ```

4. **Permission issues**: Check permissions on CWD and rooter socket

5. **Resource limits**: Adjust system limits for file descriptors
   ```bash
   ulimit -n 4096  # Increase file descriptor limit
   ```

Sources: [cuckoo/core/startup.py:94-220](), [cuckoo/core/startup.py:507-528]()

---


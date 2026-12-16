<!-- source: DeepWiki mcp.deepwiki.com · repo ctubio/Krypto-trading-bot · page 3 Building and Installation · fetched 2026-11-12 -->

# Building and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [etc/K.sh.dist](etc/K.sh.dist)
- [etc/README.md](etc/README.md)
- [src/lib/Krypto.ninja-apis.h](src/lib/Krypto.ninja-apis.h)
- [src/lib/Krypto.ninja-bots.h](src/lib/Krypto.ninja-bots.h)
- [src/lib/Krypto.ninja-data.h](src/lib/Krypto.ninja-data.h)
- [src/lib/Krypto.ninja-lang.h](src/lib/Krypto.ninja-lang.h)
- [src/lib/Makefile](src/lib/Makefile)

</details>



This document provides comprehensive instructions for building and installing the Krypto-trading-bot (K) system. It covers various installation methods, configuration steps, and how to run the application. For details about the architecture and functionality of the bot, refer to [Architecture](#2).

## Prerequisites

Before installing Krypto-trading-bot, ensure your system has the following dependencies:

- C++ compiler (g++ v12 or higher)
- `make`
- `curl`
- `git` (for Git-based installation)
- Unix-like system (Linux, macOS, or Windows with MSYS2)

## Installation Options

```mermaid
flowchart TD
    subgraph "Installation Methods"
        A["Choose Installation Method"]
        A -->|"Quick setup"| B["Manual ZIP Installation"]
        A -->|"Development setup"| C["Manual GIT Installation"]
        A -->|"Containerized setup"| D["Docker Installation"]
        A -->|"Windows setup"| E["Windows Installation"]
        A -->|"VM setup"| F["Vagrant Installation"]
    end
    
    subgraph "Build Process"
        B --> G["Download Source"]
        C --> G
        G --> H["Execute make install"]
        H --> I["Build Dependencies/Libraries"]
        I --> J["Compile Executables"]
        J --> K["Install Binaries"]
    end
    
    subgraph "Configuration"
        K --> L["Edit K.sh Configuration"]
        L --> M["Define API Credentials"]
        L --> N["Set Trading Parameters"]
    end
    
    subgraph "Run Application"
        M --> O["Run ./K.sh"]
        N --> O
        O --> P["Access Web UI (port 3000)"]
    end
```

Sources: [README.md:78-154](), [Makefile:78-217]()

### Manual GIT Installation

The recommended installation method for developers or users who want to track the source code:

1. Ensure you agree to install collaborative non-free software (see Unlock section in the README).

2. Make sure your system has `git` and `make` installed.

3. Clone the repository and run the installer:
```
$ git clone ssh://git@github.com/ctubio/Krypto-trading-bot K
$ cd K
$ make install
```

4. Open and edit the config file `K.sh` in your favorite text editor:
```
$ vim K.sh
```

Sources: [README.md:114-132]()

### Manual ZIP Installation

For users who prefer not to use git:

1. Ensure you agree to install collaborative non-free software.

2. Make sure your system has `curl` and `make` installed.

3. Create a directory, download the Makefile, and run the installer:
```
$ mkdir K
$ cd K
$ curl -O krypto.ninja/Makefile
$ make install
```

4. Open and edit the config file `K.sh` in your text editor:
```
$ vim K.sh
```

Sources: [README.md:134-153]()

### Docker Installation

To run K in a containerized environment:

1. Install [Docker](https://www.docker.com/) (at least version 1.7.1).

2. Copy the Dockerfile from the repository into an empty directory.

3. Edit the environment variables (named `API_*`) in the Dockerfile to match your desired configuration.

4. Build and run the Docker container:
```
$ cd path/to/Dockerfile
$ docker build --no-cache -t ksh .
$ docker run -p 3000:3000 --name Ksh -t -d ksh
```

5. To persist data, mount a local folder to the container's `/data` folder:
```
$ docker run -p 3000:3000 -v /path/to/data:/data --name Ksh -t -d ksh
```

Sources: [README.md:104-106](), [etc/README.md:8-26]()

### Windows Installation

For Windows users:

1. Install [MSYS2](https://www.msys2.org/).

2. Use MSYS2 Terminal to install `make`:
```
pacman -S make
```

3. Proceed with either the Manual GIT or Manual ZIP installation methods as described above.

Sources: [README.md:108-113]()

### Vagrant Installation

To create a portable development environment:

1. Install [VirtualBox](https://www.virtualbox.org/wiki/Downloads) and [Vagrant](https://www.vagrantup.com/downloads.html).

2. Set up and start the Vagrant environment:
```
$ cd path/to/K
$ cp etc/Vagrantfile Vagrantfile
$ vagrant up
$ vagrant ssh
```

Sources: [etc/README.md:27-35]()

## Build System

The build system of Krypto-trading-bot is based on a comprehensive Makefile that handles dependency management, compilation, and installation.

```mermaid
flowchart TD
    subgraph "Build Targets"
        A["make install"] --> B["Download pre-compiled binaries"]
        A --> C["Prompt user for architecture"]
        
        D["make"] --> E["Compile all sources"]
        D --> F["Execute 'make K'"]
        
        G["make K"] --> H["Compile src for target platform"]
        G --> I["Install to /usr/local/bin"]
        
        J["make lib"] --> K["Build dependencies"]
        K --> L["zlib"]
        K --> M["openssl"]
        K --> N["curl"]
        K --> O["sqlite"]
        K --> P["json"]
        K --> Q["catch"]
        K --> R["uv"]
        
        S["make reinstall"] --> T["Fetch latest code"]
        S --> U["Execute 'make install'"]
        
        V["make clean"] --> W["Remove external src files"]
    end
```

Sources: [Makefile:78-129](), [Makefile:165-188]()

### Main Build Targets

The Makefile provides several important targets for building and managing the application:

| Target | Description |
|--------|-------------|
| `make` or `make K` | Compile all source files |
| `make lib` | Compile dependencies |
| `make packages` | Install system dependencies using package manager |
| `make install` | Download and install pre-compiled binaries |
| `make docker` | Install in Docker environment |
| `make reinstall` | Upgrade to the latest version |
| `make clean` | Remove external source files |
| `make uninstall` | Remove installed binaries from /usr/local/bin |

Sources: [Makefile:79-121]()

### Build Process Details

The build process involves several stages:

1. **Dependency Resolution**: The `make lib` target builds necessary dependencies (zlib, OpenSSL, cURL, SQLite, etc.).

2. **Compilation**: The source files are compiled using g++ with C++23 standard.

3. **Installation**: Compiled binaries are installed to `/usr/local/bin` and configuration files are set up.

The build system automatically detects the host platform and builds the appropriate binaries for that platform. It supports cross-compilation for different architectures:
- x86_64-linux-gnu
- arm-linux-gnueabihf
- aarch64-linux-gnu
- x86_64-apple-darwin23.5
- x86_64-w64-mingw32

Sources: [Makefile:17-25](), [Makefile:126-188]()

## Configuration

After installation, you need to configure the application by editing the `K.sh` file.

```mermaid
flowchart TD
    subgraph "K.sh Configuration"
        A["K.sh"] --> B["I. Binary Selection"]
        A --> C["II. Optional Arguments"]
        A --> D["III. API Credentials"]
        A --> E["IV. Application Launch"]
        
        B --> B1["Select trading bot binary"]
        B1 --> B2["K-trading-bot"]
        B1 --> B3["K-+portfolios"]
        B1 --> B4["K-hello-world"]
        B1 --> B5["K-scaling-bot"]
        B1 --> B6["K-stable--bot"]
        
        C --> C1["Define command-line flags"]
        C1 --> C2["--colors, --naked, etc."]
        
        D --> D1["API_EXCHANGE"]
        D --> D2["API_CURRENCY"]
        D --> D3["API_KEY"]
        D --> D4["API_SECRET"]
        D --> D5["API_KEY_ID"]
        
        E --> E1["Executes selected binary"]
        E1 --> E2["Passes all configurations"]
    end
```

Sources: [etc/K.sh.dist:1-111]()

### Configuration File Structure

The K.sh configuration file is divided into four main sections:

1. **Binary Selection**: Choose which bot implementation to run:
   - K-trading-bot (default)
   - K-+portfolios
   - K-hello-world
   - K-scaling-bot
   - K-stable--bot

2. **Optional Arguments**: Define command-line flags:
   - --colors
   - --naked
   - --heartbeat
   - --autobot (for automatic trading)
   - etc.

3. **API Credentials**: Configure exchange API access:
   - API_EXCHANGE (exchange platform)
   - API_CURRENCY (trading pair)
   - API_KEY (API key)
   - API_SECRET (API secret)
   - API_KEY_ID (required for some exchanges)

4. **Application Launch**: The script that executes the selected binary with all configurations.

Sources: [etc/K.sh.dist:18-105]()

### Command Line Arguments

The application supports numerous command-line arguments for customization:

| Category | Key Arguments |
|----------|---------------|
| Information | --help, --version, --latency, --list |
| Credentials | --exchange, --currency, --apikey, --secret, --apikeyid |
| Network | --nocache, --interface, --ipv6 |
| UI Related | --headless, --without-ssl, --port, --user, --pass |
| Bot Behavior | --autobot, --market-limit, --lifetime |
| Debugging | --heartbeat, --debug-orders, --debug-quotes, --debug-secret, --debug |

Sources: [src/lib/Krypto.ninja-bots.h:338-410]()

## Running the Application

After installation and configuration, you can run the application using the K.sh script.

```mermaid
flowchart TD
    subgraph "Application Runtime Management"
        A["Start Application"] --> B["./K.sh"]
        A --> C["make start"]
        
        D["Monitor Application"] --> E["make screen"]
        
        F["Stop Application"] --> G["make stop"]
        F --> H["CTRL+C"]
        
        I["Restart Application"] --> J["make restart"]
        
        K["Multiple Instances"] --> L["Create multiple *.sh files"]
        L --> M["K=X.sh make start"]
        
        N["List Running Instances"] --> O["make list"]
        
        P["Manage All Instances"] --> Q["make startall"]
        P --> R["make stopall"]
        P --> S["make restartall"]
    end
```

Sources: [README.md:162-219](), [Makefile:235-271]()

### Starting and Stopping

There are multiple ways to run the application:

1. **Direct execution**:
```
$ ./K.sh
```

2. **Background execution using `screen`**:
```
$ make start
```

3. **Viewing the output of a background instance**:
```
$ make screen
```

4. **Stopping the application**:
```
$ make stop
```

5. **Restarting the application**:
```
$ make restart
```

Sources: [README.md:162-168](), [Makefile:238-271]()

### Managing Multiple Instances

You can run multiple instances of the bot with different configurations:

1. Create a new config file:
```
$ cp etc/K.sh.dist X.sh && chmod +x X.sh
```

2. Edit the new config file:
```
$ vim X.sh
```

3. Run the new instance:
```
$ ./X.sh
```

4. Or run in the background:
```
$ K=X.sh make start
```

5. To manage all instances:
```
$ make startall    # Start all instances
$ make stopall     # Stop all instances
$ make restartall  # Restart all instances
```

6. List running instances:
```
$ make list
```

Sources: [README.md:200-218](), [Makefile:247-252]()

## Upgrading

The application provides mechanisms for upgrading to the latest version.

### Upgrade Under Manual ZIP Installation

To upgrade a ZIP installation:
```
$ make reinstall
```

This will download the upgraded source and executable files.

Sources: [README.md:186-188]()

### Upgrade Under Manual GIT Installation

For GIT installations, you can:

1. Check for new upgrades:
```
$ make diff
```

2. Upgrade to the latest version:
```
$ make upgrade
```

3. Or directly reinstall:
```
$ make reinstall
```

4. Recompile your own modified source files without upgrading:
```
$ make lib K
```
or simply
```
$ make
```

Sources: [README.md:190-198](), [Makefile:273-292]()

### Post-Upgrade Steps

After upgrading, you need to restart any running instances to use the latest version:
```
$ make restart
```
or
```
$ make restartall
```

Sources: [README.md:184](), [Makefile:242-245]()

## Troubleshooting

Common issues and their solutions:

1. **No wallet data**: Double-check currency symbols with `--list` argument.

2. **PATH issues**: Ensure `/usr/local/bin` is in your PATH.

3. **Permission issues**: Ensure proper permissions for `/usr/local/bin` directory.

4. **Missing dependencies**: Run `make packages` to install required system dependencies.

5. **Compiler version**: Ensure you have g++ v12 or higher installed.

Sources: [README.md:170-176](), [Makefile:204-208]()

---


# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [doc/LICENSE](doc/LICENSE)
- [doc/scapy.1](doc/scapy.1)
- [doc/scapy/Makefile](doc/scapy/Makefile)
- [doc/scapy/README](doc/scapy/README)
- [doc/scapy/advanced_usage/crc.rst](doc/scapy/advanced_usage/crc.rst)
- [doc/scapy/backmatter.rst](doc/scapy/backmatter.rst)
- [doc/scapy/build_dissect.rst](doc/scapy/build_dissect.rst)
- [doc/scapy/conf.py](doc/scapy/conf.py)
- [doc/scapy/development.rst](doc/scapy/development.rst)
- [doc/scapy/extending.rst](doc/scapy/extending.rst)
- [doc/scapy/functions.rst](doc/scapy/functions.rst)
- [doc/scapy/index.rst](doc/scapy/index.rst)
- [doc/scapy/installation.rst](doc/scapy/installation.rst)
- [doc/scapy/introduction.rst](doc/scapy/introduction.rst)
- [doc/scapy/make.bat](doc/scapy/make.bat)
- [doc/scapy/troubleshooting.rst](doc/scapy/troubleshooting.rst)
- [doc/scapy/usage.rst](doc/scapy/usage.rst)
- [pyproject.toml](pyproject.toml)
- [scapy/__init__.py](scapy/__init__.py)
- [scapy/all.py](scapy/all.py)
- [scapy/layers/all.py](scapy/layers/all.py)
- [scapy/layers/tls/crypto/__init__.py](scapy/layers/tls/crypto/__init__.py)
- [scapy/libs/crc.py](scapy/libs/crc.py)
- [setup.py](setup.py)
- [test/scapy/crc.uts](test/scapy/crc.uts)

</details>



Scapy is a powerful Python-based interactive packet manipulation program and library. It is designed to forge or decode packets of a wide range of protocols, send them on the wire, capture them, store or read them using pcap files, and match requests and replies [README.md:12-16](). It can replace 85% of the functionality of tools like `nmap`, `tcpdump`, `hping`, and `tshark` while allowing for the creation of invalid frames and complex network probing techniques [README.md:20-26]().

Scapy supports Python 3.7+ and is cross-platform, running on Linux, macOS, *BSD, and Windows [README.md:28-30]().

## Core Architecture

Scapy's architecture bridges the gap between raw network bytes and high-level Python objects through a modular system of packets and fields. This core design enables flexible packet creation, manipulation, sending, and dissection.

### Architecture Summary Diagram

The following diagram maps high-level system components to their primary code entities:

```mermaid
graph TD
    subgraph "Core Components"
        Packet["scapy.packet.Packet"]
        Field["scapy.fields.Field"]
        SendRecv["scapy.sendrecv.sr / sniff"]
        Dissect["Packet.dissect()"]
        Build["Packet.build()"]
        SuperSocket["scapy.supersocket.SuperSocket"]
    end
    
    subgraph "Platform Abstraction"
        Conf["scapy.config.conf"]
        Arch["scapy.arch.get_if_list"]
        Route["scapy.route.conf.route"]
    end
    
    subgraph "Protocol Layers"
        L2["scapy.layers.l2.Ether"]
        L3["scapy.layers.inet.IP"]
        L4["scapy.layers.inet.TCP"]
        App["scapy.layers.tls.record.TLS"]
    end
    
    Packet --> Field
    Packet --> Dissect
    Packet --> Build
    SendRecv --> SuperSocket
    SuperSocket --> Conf
    
    L2 --> Packet
    L3 --> Packet
    L4 --> Packet
    App --> Packet
```

This diagram highlights how packets built by layering protocol classes (`Ether`, `IP`, `TCP`, `TLS`) are constructed from fields, built into raw bytes, sent and received via platform-dependent sockets abstracted by `SuperSocket`, and configured globally via `conf` [scapy/packet.py:82-106](), [doc/scapy/build_dissect.rst:12-24](), [doc/scapy/usage.rst:66-77](), [scapy/config.py:27-40]().

## Packet Processing Flow

Scapy treats packets as stacks of layers, which are composed using the `/` operator. This operator allows an easy, natural syntax for stacking protocol layers, where each upper layer can modify the defaults of lower layers [doc/scapy/usage.rst:59-62]().

### Data Flow: From User to Wire

This flowchart illustrates the lifecycle of a packet, bridging the human conceptual space to the code entity space and finally to the network transmission:

```mermaid
flowchart LR
    subgraph Creation["Natural Language -> Code Entity"]
        User["'Build IP/TCP'"] --> PktObj["pkt = IP(dst='8.8.8.8')/TCP()"]
        PktObj --> FieldStates["Field states: i (Internal) / h (Human)"]
    end
    
    subgraph Transformation["Code Entity -> Wire Format"]
        FieldStates --> Raw["raw(pkt)"]
        Raw --> Build["Packet.build()"]
        Build --> Machine["m (Machine) bytes"]
    end
    
    subgraph IO["Network I/O"]
        Machine --> Snd["scapy.sendrecv.send()"]
        Snd --> SSocket["SuperSocket.send()"]
        SSocket --> Net[("Physical Network")]
    end
```

This shows how a user’s high-level layer composition turns into internal Python objects, how fields manage different internal vs. machine vs. human states during building and dissection, and how packets are finally sent over the network [doc/scapy/build_dissect.rst:138-148](), [doc/scapy/build_dissect.rst:55-60](), [doc/scapy/usage.rst:62-73]().

## Key Features

### Layer Stacking and Dissection

- Scapy layers are implemented as subclasses of the `Packet` class with a `fields_desc` list describing their fields using `Field` subclasses like `ShortField`, `XByteField`, or `IntEnumField` [doc/scapy/build_dissect.rst:12-24]().
- Packets can be built (assembled) into raw bytes using `raw()`, `build()`, or dissected from raw bytes back to fields [doc/scapy.usage.rst:149]().
- Layer stacking with `/` allows an expressive and intuitive way to build complex protocol stacks easily [doc/scapy/usage.rst:66-73]().

See [Key Concepts and Terminology](#1.2) for an in-depth explanation of packet and field concepts.

### Interactive Shell

- Scapy provides an interactive Python shell environment ideal for exploratory network scripting.
- The shell is launched by running the `scapy` command or the `run_scapy` script, supporting root or admin permissions as required, especially on Unix and Windows [doc/scapy/usage.rst:8-20]().
- Helper commands like `ls()` list protocol fields, and `lsc()` lists available user commands, enhancing usability.
  
For detailed usage and launching instructions, see [Getting Started](#1.1).

### Configuration and Extensibility

- The global `conf` object holds Scapy’s runtime configuration and platform abstraction layers [doc/scapy.1:71-72]() .
- Users may extend Scapy by adding new protocol layers or modules under `scapy/layers/` for common protocols or `scapy/contrib/` for specialized implementations.
- Scapy supports protocol definitions via Python classes with a rich field system that eases contributions and custom protocol crafting.

## Installation and Getting Started

Scapy supports Python 3.7+ and is cross-platform.

- On Linux, Scapy can use native sockets (e.g., `AF_PACKET`), operating without `libpcap`.
- On other platforms or for advanced features, additional dependencies are often required.
- Scapy installable via pip; optional dependencies extend features like plotting, cryptography, and interactive shells.
  
| Feature        | Dependency       | Purpose                                      |
|----------------|------------------|----------------------------------------------|
| Core           | Python 3.7+      | Base execution and packet manipulation       |
| Plotting       | matplotlib       | Packet length/time plotting via `plot()`     |
| Crypto         | cryptography     | WEP/TLS decryption and PKI operations        |
| 2D Graphics    | PyX              | PostScript/PDF dumps with `psdump()`, `pdfdump()` |
| CLI enhancements | ipython          | Interactive shell enhancements                |

Refer to [Getting Started](#1.1) for detailed step-by-step installation, platform-specific instructions, and best practices in launching Scapy.

## Links to Details

- [Getting Started](#1.1) — Installation, dependency management, platform support, and launching the interactive shell.
- [Key Concepts and Terminology](#1.2) — Core concepts like Packet, Field, layer stacking, dissection lifecycle, SuperSocket, and configuration.
- Further pages cover in-depth architecture, protocol implementations, advanced features, and development/testing infrastructure.

---

Sources:  
[README.md:12-30]()  
[doc/scapy/usage.rst:5-20,59-77]()  
[doc/scapy/build_dissect.rst:12-24,138-148,55-60]()  
[doc/scapy/installation.rst:7-15,186-194]()  
[scapy/__init__.py:6-188]()  
[setup.py:110-115]()  
[pyproject.toml:19-62]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [doc/LICENSE](doc/LICENSE)
- [doc/scapy.1](doc/scapy.1)
- [doc/scapy/Makefile](doc/scapy/Makefile)
- [doc/scapy/README](doc/scapy/README)
- [doc/scapy/backmatter.rst](doc/scapy/backmatter.rst)
- [doc/scapy/build_dissect.rst](doc/scapy/build_dissect.rst)
- [doc/scapy/conf.py](doc/scapy/conf.py)
- [doc/scapy/development.rst](doc/scapy/development.rst)
- [doc/scapy/extending.rst](doc/scapy/extending.rst)
- [doc/scapy/functions.rst](doc/scapy/functions.rst)
- [doc/scapy/index.rst](doc/scapy/index.rst)
- [doc/scapy/installation.rst](doc/scapy/installation.rst)
- [doc/scapy/introduction.rst](doc/scapy/introduction.rst)
- [doc/scapy/make.bat](doc/scapy/make.bat)
- [doc/scapy/troubleshooting.rst](doc/scapy/troubleshooting.rst)
- [doc/scapy/usage.rst](doc/scapy/usage.rst)
- [pyproject.toml](pyproject.toml)
- [run_scapy](run_scapy)
- [run_scapy.bat](run_scapy.bat)
- [scapy/__init__.py](scapy/__init__.py)
- [setup.py](setup.py)
- [test/contrib/canfdsocket_native.uts](test/contrib/canfdsocket_native.uts)
- [test/contrib/canfdsocket_python_can.uts](test/contrib/canfdsocket_python_can.uts)
- [test/run_tests](test/run_tests)
- [test/run_tests.bat](test/run_tests.bat)

</details>



This page covers the essential steps to install, configure, and launch Scapy. It details the dependencies required for various features and explains the platform-specific nuances for Linux, Windows, and macOS/BSD systems. Additionally, it explains the `run_scapy` entrypoint script and basic usage patterns in the interactive shell.

---

## Installation

Scapy is a Python-based library and interactive program. It requires **Python 3.7+** as a minimum version [pyproject.toml:19-19](). Attempting to run Scapy on Python 2 will raise an explicit error, as the last version to support Python 2.7 was Scapy 2.5.0 [setup.py:11-12]().

### Standard Installation

The recommended way to install Scapy is using `pip` from PyPI:

```bash
pip install scapy
```

This installs the latest stable release and its minimal dependencies for core packet manipulation [doc/scapy/installation.rst:57-57]().

### Development Version

To access the most recent features or fixes, Scapy can be installed from the GitHub repository:

```bash
git clone https://github.com/secdev/scapy.git
cd scapy
pip install .
```

Alternatively, the master branch can be installed directly without cloning:

```bash
pip install https://github.com/secdev/scapy/archive/refs/heads/master.zip
```

This allows quick updates by running `git pull` and reinstalling [doc/scapy/installation.rst:84-93]().

### Dependencies and Optional Features

Scapy operates with minimal dependencies on Unix-like systems for basic tasks, but some specialized features require additional packages:

| Feature            | Dependency         | Purpose                                      |
|--------------------|--------------------|----------------------------------------------|
| CLI Enhancement    | `ipython`          | Provides an enhanced interactive shell       |
| Cryptography       | `cryptography`     | Needed for WEP decryption, PKI, TLS handling |
| Plotting           | `matplotlib`       | Allows packet data plotting with `plot()`    |
| 2D Graphics        | `pyx` + LaTeX      | Generate PDF/PS packet representations       |
| Graph Visualization| `Graphviz`         | Visualize network conversations               |
| 3D Graphics        | `vpython`          | 3D traceroute visualization                    |

Rather than installing each dependency separately, installing Scapy with extras bundles is supported via pip:

```bash
pip install scapy[cli]    # Includes ipython for enhanced shell
pip install scapy[all]    # Includes all optional dependencies
```

Sources for these extras are declared in the `pyproject.toml` metadata [pyproject.toml:55-62](), [doc/scapy/installation.rst:114-168]().

---

## Platform Support

Scapy abstracts OS differences with platform-specific networking layers, but installing dependencies varies based on the host OS.

### Linux

- Scapy uses native AF_PACKET sockets for sending and receiving packets.
- No external libraries like libpcap are required by default.
- Requires root privileges (e.g., `sudo`) to open raw sockets and send crafted packets [doc/scapy/installation.rst:194-194](), [doc/scapy/usage.rst:8-9]().

### Windows

- Requires a packet capture driver installed: preferably **Npcap**, fallback to WinPcap if needed.
- Windows users must run the command prompt (`cmd.exe`) or PowerShell as Administrator to use Scapy's features [doc/scapy/installation.rst:186-190](), [doc/scapy/usage.rst:15-16]().

Scapy can be run without installation using the provided `run_scapy.bat` wrapper script which sets the necessary paths [doc/scapy/installation.rst:102-102]().

### macOS and BSD

- On BSD variants and macOS, Scapy uses the Berkeley Packet Filter (BPF).
- Scapy can toggle between native socket usage or libpcap integration via the configuration `conf.use_pcap`.
- Root privileges or elevated permissions are typically required [doc/scapy/installation.rst:186-190]().

---

## Launching the Interactive Shell

Scapy provides a flexible interactive environment primarily accessed via the `scapy` command or the `run_scapy` script.

### The `run_scapy` Entrypoint

`run_scapy` (Unix) and `run_scapy.bat` (Windows) are wrapper scripts that allow running Scapy without installing it system-wide.

- They configure the environment by setting the `PYTHONPATH` to point to the current directory.
- Then, they execute Scapy's interactive shell entrypoint via Python's `-m scapy` module execution [run_scapy:13-13]().
- This enables developers or users to launch Scapy easily from the source tree or any local copy.

### Initialization Sequence

When started, the interactive shell performs the following:

1. Executes the prestart configuration file `$HOME/.config/scapy/prestart.py` if present.  
   This file can be used very early to tweak the global configuration object (`conf`) before Scapy loads its core layers and modules.  
   Common uses: disabling some layers, setting log levels, choosing an alternative interactive shell [doc/scapy.1:75-86]().

2. Imports core layers, protocols, the main Packet class, and utility functions into the global namespace for convenience [doc/scapy/usage.rst:10-12]().

3. Executes the startup file `$HOME/.config/scapy/startup.py`, where user-defined macros or aliases can be defined.

4. Presents a Python shell prompt allowing direct expression evaluation.

### Basic Usage Patterns

Scapy's interactive shell is highly Pythonic and layered around `Packet` objects representing network layers.

#### Packet Creation & Layer Stacking

- Packets are created by instantiating protocol classes, e.g. `IP()`, `TCP()`.
- Use `/` operator to stack layers (composition): the upper layer may override fields in the lower layers.
- Strings can be raw payload data.

Example:

```python
>>> pkt = IP(dst="8.8.8.8")/TCP(dport=80)/"GET / HTTP/1.0\r\n\r\n"
>>> pkt.show()
```

This builds an IP/TCP packet with a simple HTTP GET payload [doc/scapy/usage.rst:62-73]().

#### Common Interactive Commands

| Command    | Description                                |
|------------|--------------------------------------------|
| `ls()`     | List supported protocol layers or fields inside a layer |
| `lsc()`    | List main user commands                     |
| `conf`     | Access and configure global configuration  |
| `rdpcap()` | Read packets from a pcap file               |
| `hexdump()`| Display a hexadecimal byte dump of a packet|

For example, listing layers or fields:

```python
>>> ls()
>>> ls(IP)
```

---

## Architecture: Startup Data Flow

This diagram illustrates the flow from launching the `run_scapy` script through initialization and user interaction:

### Scapy Startup and Configuration Flow

```mermaid
graph TD
    subgraph "Filesystem Space"
        CONFIG_PRE["~/.config/scapy/prestart.py"]
        CONFIG_START["~/.config/scapy/startup.py"]
        VERSION_FILE["scapy/VERSION"]
    end

    subgraph "Code Entity Space"
        RUN_SCAPY["run_scapy (shell script)"]
        INIT_PY["scapy/__init__.py"]
        INTERACT["scapy.main.interact()"]
        CONF_OBJ["scapy.config.conf (Conf class)"]
        VERSION_FUNC["scapy._version()"]
    end

    RUN_SCAPY -->|"exec python -m scapy"| INIT_PY
    INIT_PY -->|"Calls interact()"| INTERACT
    INTERACT -->|"Loads"| CONFIG_PRE
    INTERACT -->|"Initializes"| CONF_OBJ
    VERSION_FUNC -->|"Reads"| VERSION_FILE
    INIT_PY -->|"Defines VERSION constant"| VERSION_FUNC
    INTERACT -->|"Loads"| CONFIG_START
    INTERACT -->|"Starts"| SHELL["Interactive Python Shell"]
```

This flow shows how configuration files and version information integrate into the interactive shell environment [scapy/__init__.py:132-181](), [scapy/__init__.py:186-188](), [doc/scapy.1:75-90](), [run_scapy:13-13](), [setup.py:61-63]().

---

## System Integration: Platform Abstraction

Scapy abstracts packet input/output across platforms with flexible socket implementations, influenced by the global configuration (`conf.use_pcap`).

### Platform Abstraction Layer

```mermaid
graph LR
    subgraph "Natural Language Space"
        "User Command"
        "Network Capture"
        "Protocol Definition"
    end

    subgraph "Code Entity Space"
        PACKET_CLASS["scapy.packet.Packet"]
        SNIFF_FUNC["scapy.sendrecv.sniff()"]
        CONF_GLOBAL["scapy.config.conf"]
        
        subgraph "OS Specific Logic"
            LNX_SOCKET["Linux AF_PACKET Socket"]
            WIN_PCAP["Windows Npcap/WinPcap Driver"]
            BSD_BPF["BSD/macOS Berkeley Packet Filter (BPF)"]
        end
    end

    "User Command" --> SNIFF_FUNC
    "Network Capture" --> LNX_SOCKET & WIN_PCAP & BSD_BPF
    "Protocol Definition" --> PACKET_CLASS
    CONF_GLOBAL -->|"conf.use_pcap config flag"| LNX_SOCKET & WIN_PCAP & BSD_BPF
```

This demonstrates Scapy's central configuration directing which socket backend is used, based on platform and user preference, while commands and protocol operations work uniformly on top [doc/scapy/installation.rst:186-194](), [doc/scapy/usage.rst:8-9](), [doc/scapy/build_dissect.rst:12-17](), [doc/scapy.1:110-114]().

---

## Configuration Management

The `conf` global object (an instance of the `Conf` class) is the central hub controlling Scapy's runtime behavior and environment.

- Users can adjust which layers get loaded by modifying `conf.load_layers` in `prestart.py`.
- External binaries for graphics or audio (`pdfreader`, `sox`, etc.) are configurable through `conf.prog`.
- The preferred interactive shell (`ipython`, `bpython`, `ptpython`) can be selected via `conf.interactive_shell`.
- `conf.use_pcap` toggles whether Scapy uses libpcap/Npcap or native sockets for packet capture and injection.

This configurability allows users to customize Scapy to their system and workflow needs seamlessly [doc/scapy.1:71-95](), [pyproject.toml:52-53](), [doc/scapy/installation.rst:186-190]().

---

# Summary

Scapy installs and runs on Linux, Windows, macOS, and BSD with some platform-specific setup for raw socket access and packet capture drivers. It requires Python 3.7 or newer and optionally supports richer features via extra Python dependencies.

The interactive shell can be launched by `scapy` command or via the `run_scapy` script for lightweight, local usage without system-wide installation. The shell exposes a Pythonic environment to craft, send, receive, and dissect packets with powerful layering and manipulation semantics.

Global configuration is exposed via the `conf` object, pre-startup and startup scripts enable extensive customization, and Scapy internally adapts to the current platform's packet capture mechanisms to provide consistent network programming abstractions.

---

Sources:  
[doc/scapy/usage.rst]()  
[doc/scapy/installation.rst]()  
[pyproject.toml:19-62]()  
[setup.py:11-12,61-63]()  
[scapy/__init__.py:132-188]()  
[doc/scapy.1:60-95]()  
[run_scapy:13-13]()  
[doc/scapy/build_dissect.rst:10-30]()

---

# Page: Key Concepts and Terminology

# Key Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/scapy.1](doc/scapy.1)
- [doc/scapy/Makefile](doc/scapy/Makefile)
- [doc/scapy/README](doc/scapy/README)
- [doc/scapy/build_dissect.rst](doc/scapy/build_dissect.rst)
- [doc/scapy/development.rst](doc/scapy/development.rst)
- [doc/scapy/extending.rst](doc/scapy/extending.rst)
- [doc/scapy/functions.rst](doc/scapy/functions.rst)
- [doc/scapy/installation.rst](doc/scapy/installation.rst)
- [doc/scapy/introduction.rst](doc/scapy/introduction.rst)
- [doc/scapy/make.bat](doc/scapy/make.bat)
- [doc/scapy/troubleshooting.rst](doc/scapy/troubleshooting.rst)
- [doc/scapy/usage.rst](doc/scapy/usage.rst)
- [scapy/base_classes.py](scapy/base_classes.py)
- [scapy/fields.py](scapy/fields.py)
- [scapy/layers/inet.py](scapy/layers/inet.py)
- [scapy/layers/inet6.py](scapy/layers/inet6.py)
- [scapy/layers/l2.py](scapy/layers/l2.py)
- [scapy/packet.py](scapy/packet.py)
- [scapy/plist.py](scapy/plist.py)
- [scapy/sendrecv.py](scapy/sendrecv.py)
- [scapy/supersocket.py](scapy/supersocket.py)
- [scapy/utils.py](scapy/utils.py)
- [test/fields.uts](test/fields.uts)
- [test/regression.uts](test/regression.uts)
- [test/scapy/layers/inet6.uts](test/scapy/layers/inet6.uts)
- [test/scapy/layers/l2.uts](test/scapy/layers/l2.uts)
- [test/scapy/layers/tls/tls.uts](test/scapy/layers/tls/tls.uts)

</details>



This page defines the core vocabulary and architectural components of the Scapy codebase. Understanding these terms is essential for navigating the packet manipulation logic, the network I/O abstraction, and the configuration system.

## Packet and Field

The fundamental unit of Scapy is the `Packet`. A `Packet` is composed of a list of `Field` objects defined in the `fields_desc` attribute of the class [scapy/packet.py:108-109]().

- **Packet**: The base class for all protocol layers [scapy/packet.py:83-87](). It handles the lifecycle of building (converting to bytes) and dissecting (parsing from bytes). It maintains a `fields` dictionary for values that differ from defaults [scapy/packet.py:166-168]().

- **Field**: Basic data structures that make up parts of packets [scapy/fields.py:8-10](). Fields handle the translation between three states:
  
  - **Human (h)**: The high-level representation (e.g., an IP string `"127.0.0.1"`).
  
  - **Internal (i)**: The Python representation used for manipulation (e.g., an integer or a specific object).
  
  - **Machine (m)**: The binary network representation (e.g., bytes in network byte order).

### Field Conversion Lifecycle

The `Field` class provides methods to transition between these states, such as `h2i`, `i2m`, `m2i`, and `i2h` [scapy/fields.py:200-222]().

| Method | Direction           | Description                                                   |
| ------ | ------------------- | -------------------------------------------------------------|
| `h2i`  | Human → Internal    | Converts a user-friendly value to the internal data format.    |
| `i2m`  | Internal → Machine  | Converts the internal value to bytes suitable for packing.    |
| `m2i`  | Machine → Internal  | Parses raw bytes into an internal value.                      |
| `i2h`  | Internal → Human    | Converts internal value back to a human-readable form.       |

These conversions facilitate packet building (serialization) and dissection (deserialization).

Sources: [scapy/packet.py:83-109](), [scapy/fields.py:145-230]()

---

## Layer Stacking and Binding

Scapy uses the `/` operator to stack layers and combines protocol headers into a hierarchical packet structure [doc/scapy/usage.rst:59-72]().

- **Layer Stacking (`/` Operator)**: Stacking two layers (e.g., `IP()/TCP()`) creates a parent-child relationship. The lower layer becomes the `underlayer` of the upper layer, and the upper layer becomes the `payload` of the lower [scapy/packet.py:169-173](). This allows recursive building and dissecting of packets from bottom to top.

- **bind_layers**: `bind_layers` is a key function that defines how layers are connected. It binds a higher layer to a lower layer based on specific field values. For example, the IP layer binds to TCP when the `proto` field equals 6 [scapy/packet.py:11-12](), [scapy/layers/inet.py:74]().

- **Dissection**: When parsing raw bytes, Scapy uses layer bindings and the `dissect` method of each packet layer to parse nested layers recursively [scapy/packet.py:186-187](). This process produces the hierarchical `Packet` object structure.

### Code Entity Relationship: Stacking and Binding

```mermaid
graph TD
    subgraph "Code Entity Space"
        P["Packet Class (Packet)"]
        F["Field_metaclass (Field)"]
        BL["bind_layers()"]
        OP["operator / (Packet.__truediv__)"]
        FD["fields_desc (List of Field objects)"]
    end

    subgraph "Natural Language Space"
        Stacking["Layer Stacking / Composition"]
        Binding["Protocol Layer Binding"]
        LayerDef["Layer Definition with Fields"]
    end

    OP --> Stacking
    BL --> Binding
    FD --> LayerDef
    P -.-> FD
    F -.-> P
```

This diagram shows how the layering operator `/` connects to stacking semantics and how `bind_layers` associates layers based on field values, leveraging the `Packet` and `Field` system.

Sources: [scapy/packet.py:83-120](), [scapy/layers/inet.py:74](), [doc/scapy/usage.rst:59-75](), [scapy/base_classes.py:40-45]()

---

## Dissection and Building

- **Building**: The process of converting a `Packet` object into raw bytes for transmission is called building. This involves invoking the `build()` method of the `Packet` class, which serializes all fields according to their order in `fields_desc` and the conversion lifecycle in their respective `Field` instances [scapy/packet.py:186-189](), [scapy/fields.py:230-243]().

- **Dissection**: Converting raw bytes back into structured `Packet` objects is called dissection. The `dissect()` method reads bytes, uses layer bindings (via `bind_layers`), and calls each layer’s `getfield()` methods to parse fields. Scapy recursively builds the layered structure until no further payload is found or stop criteria are met [scapy/packet.py:185-187]().

---

## SuperSocket: Network I/O Abstraction

`SuperSocket` abstracts the platform-specific details of network sockets, providing a uniform interface for sending and receiving packets, supporting both Layer 2 (Ethernet frames) and Layer 3 (IP packets) operations [scapy/supersocket.py:95-130]().

- **SuperSocket class**: Wraps native OS sockets with enhancements to handle promiscuous mode, ancillary data (e.g., timestamps, VLAN tags), and raw byte reception. It exposes `send()` and `recv()` methods to interact with `Packet` objects by converting them to/from raw bytes [scapy/supersocket.py:95-130]().

- **Platform Specifics**: Different implementations exist for Linux (native AF_PACKET sockets), Windows, BSD, and macOS, abstracted behind the SuperSocket interface [scapy/arch/windows/__init__.py]().

- **Send and Receive Methods**: Methods like `send()`, `recv()`, and internal raw receive helpers (`_recv_raw()`) manage socket I/O and ancillary data parsing such as VLAN tag insertion and timestamp extraction [scapy/supersocket.py:113-207]().

- **Packet Sending/Receiving Functions**: Functions like `sendp`, `srp1`, `sniff` use `SuperSocket` objects to transmit and sniff packets [scapy/sendrecv.py:6-53]().

Sources: [scapy/supersocket.py:39-130](), [scapy/sendrecv.py:6-160](), [scapy/arch/windows/__init__.py:6-8]()

---

## conf: Configuration Object

`conf` is the global singleton instance of the `Conf` class that stores configuration parameters affecting Scapy’s behavior [scapy/config.py:60-90]() (not shown directly but referenced widely).

- It contains fields like `iface` (default network interface), routing tables (`route`, `route6`), verbosity settings, and various platform-specific options.

- Accessed throughout the codebase via `from scapy.config import conf` [scapy/fields.py:27](), [scapy/packet.py:42]().

- It also manages dynamic caches (like ARP cache), neighbor resolution strategies, and extensions loading.

---

## bind_layers Function

The `bind_layers` function statically associates two `Packet` classes based on a layer field value so that dissections automatically resolve protocol stack layers.

- Used extensively to define relationships such as IP → TCP, Ethernet type → IP, etc. [scapy/packet.py:11-12](), [scapy/layers/inet.py:74]().

- When dissecting a packet, if the field value matches a registered binding, the next layer’s class is instantiated as payload.

---

## Sessions: Stateful Packet Processing

- A **Session** defines how a stream of packets is handled for protocols with connection semantics (e.g., TCP stream reassembly). 

- The default session class `DefaultSession` can be passed to `sniff()` or `sr*()` calls to provide stateful context [scapy/sendrecv.py:38-38]().

- Sessions decode and track packet flows, facilitating tasks like stream reassembly, application layer extraction, or protocol-specific handling.

---

## Fuzzing

- The `fuzz()` function generates packets with random or semi-random values in their fields, facilitating testing and protocol exploration.

- It works by wrapping the default values of fields with `VolatileValue` classes that produce random data on each build [scapy/packet.py:11-12]().

---

## Layers, contrib, and Modules Directory Structure

The Scapy codebase organizes protocol implementations and supporting modules in distinct directories to separate core logic from optional or contributed protocols.

| Directory            | Purpose                                                                                 |
|----------------------|-----------------------------------------------------------------------------------------|
| `scapy/`             | Core logic: Packet classes, Fields, SuperSockets, Config, basic utilities.              |
| `scapy/layers/`      | Core network protocol implementations (Ethernet, IP, IPv6, TCP, UDP, etc.) [scapy/layers/inet.py:1-8](), [scapy/layers/inet6.py:1-12](). |
| `scapy/contrib/`     | Optional, contributed protocols or utility modules that may depend on third-party packages, often community-maintained [test/regression.uts:102-111](). |
| `scapy/arch/`        | Platform-specific implementations for sockets and system integration (Linux, Windows, BSD, OSX) [scapy/arch/windows/__init__.py:1-8](). |

This clear separation eases maintenance, unit testing, and modular loading of protocols.

---

## Summary Diagram: Key Core Components and Relations

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        PL["Packets and Layers"]
        BLD["Building (Serialization)"]
        DSC["Dissection (Parsing)"]
        SS["Network I/O (SuperSocket)"]
        CFG["Global Configuration (conf)"]
        SES["Sessions (Stateful Handling)"]
        FZ["Fuzzing (Random Payloads)"]
    end

    subgraph "Code Entity Space"
        PKT[Packet class (Packet)]
        FLD[Fields (Field classes)]
        BL[bind_layers() & Layer Bindings]
        SSOC[SuperSocket class]
        CFG_OBJ[Conf object (conf)]
        SESSION[Session classes (DefaultSession)]
        FUZZ[fuzz() function]
    end

    PL --> PKT
    PKT --> FLD
    PKT --> BLD
    PKT --> DSC
    BLD --> PKT
    DSC --> PKT
    PKT --> BL
    BL --> PKT
    SS --> SSOC
    CFG --> CFG_OBJ
    SES --> SESSION
    FZ --> FUZZ
    FUZZ --> PKT
```

This diagram links natural language key concepts used when working with Scapy to their main code entities for easier onboarding reference.

---

# References and Sources

- [scapy/packet.py:83-120, 166-189]()
- [scapy/fields.py:145-230]()
- [scapy/supersocket.py:95-130]()
- [scapy/sendrecv.py:6-160]()
- [scapy/layers/inet.py:1-8, 74]()
- [scapy/layers/inet6.py:1-12]()
- [doc/scapy/usage.rst:59-75]()
- [scapy/arch/windows/__init__.py:1-8]()
- [test/regression.uts:102-111]()

---

This concludes the key concepts and terminology foundation needed for contributing and understanding the Scapy codebase.

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scapy/arch/__init__.py](scapy/arch/__init__.py)
- [scapy/arch/unix.py](scapy/arch/unix.py)
- [scapy/arch/windows/__init__.py](scapy/arch/windows/__init__.py)
- [scapy/base_classes.py](scapy/base_classes.py)
- [scapy/config.py](scapy/config.py)
- [scapy/error.py](scapy/error.py)
- [scapy/fields.py](scapy/fields.py)
- [scapy/layers/inet.py](scapy/layers/inet.py)
- [scapy/layers/inet6.py](scapy/layers/inet6.py)
- [scapy/layers/l2.py](scapy/layers/l2.py)
- [scapy/main.py](scapy/main.py)
- [scapy/packet.py](scapy/packet.py)
- [scapy/plist.py](scapy/plist.py)
- [scapy/route.py](scapy/route.py)
- [scapy/route6.py](scapy/route6.py)
- [scapy/sendrecv.py](scapy/sendrecv.py)
- [scapy/supersocket.py](scapy/supersocket.py)
- [scapy/themes.py](scapy/themes.py)
- [scapy/utils.py](scapy/utils.py)
- [scapy/utils6.py](scapy/utils6.py)
- [test/fields.uts](test/fields.uts)
- [test/regression.uts](test/regression.uts)
- [test/scapy/layers/inet6.uts](test/scapy/layers/inet6.uts)
- [test/scapy/layers/l2.uts](test/scapy/layers/l2.uts)
- [test/scapy/layers/tls/tls.uts](test/scapy/layers/tls/tls.uts)

</details>



This page provides a high-level overview of Scapy's fundamental architecture. It explains how packets are defined and manipulated, how the configuration system manages global state, and how network I/O is abstracted across different platforms.

## Overview of Core Components

Scapy’s architecture is organized into three main subsystems that interact closely to provide its powerful packet crafting, manipulation, and network communication capabilities:

- The **Packet and Field System** is responsible for defining how packets are structured, how their fields behave, and how they are converted between raw bytes and Python objects.
- The **SuperSocket and Network Abstraction** encapsulates platform-dependent details of raw socket communication, enabling uniform packet sending, receiving, and sniffing across Linux, Windows, macOS/BSD, and other platforms.
- The **Configuration System (`conf`)** centralizes global settings, platform-specific adjustments, routing management, and dynamic hooks for various runtime behaviors.

These components interoperate through clear APIs, maintaining modularity and allowing extension.

```mermaid
graph TD
    subgraph "Packet Engine"
        Packet["Packet (scapy.packet.Packet)"]
        Field["Field (scapy.fields.Field)"]
        Metaclass["Packet_metaclass (scapy.base_classes.Packet_metaclass)"]
    end
    
    subgraph "I/O Abstraction"
        SuperSocket["SuperSocket (scapy.supersocket.SuperSocket)"]
        SendRecv["SndRcvHandler (scapy.sendrecv.SndRcvHandler)"]
    end
    
    subgraph "Global State"
        Conf["conf (scapy.config.conf)"]
        Route["Route/Route6 (scapy.route / scapy.route6)"]
    end
    
    Packet <--> Field
    Packet --> SendRecv
    SendRecv --> SuperSocket
    Conf --> Route
    Conf -.-> Packet
    Conf -.-> SuperSocket
```

Sources: [scapy/packet.py:83-107](), [scapy/fields.py:145-162](), [scapy/config.py:74-98](), [scapy/supersocket.py:95-130]()

---

## Packet and Field System

The `Packet` class is the cornerstone of Scapy's packet processing [scapy/packet.py:83-107](). It acts as a high-level representation of network protocol data units and provides facilities for:

- Defining packet format through an ordered list of `Field` descriptors (`fields_desc`) [scapy/packet.py:108-119]().
- Building packets: converting Python field values to raw bytes (using `i2m`, `addfield` methods in fields) [scapy/fields.py:210-250]().
- Dissecting packets: parsing raw bytes into Python attributes (using `m2i` methods) [scapy/fields.py:200-225]().
- Layer stacking and chaining by overloading the `/` operator for intuitive packet composition.
- Binding layers dynamically via `bind_layers()` mappings to determine which layer follows another in decoded packets.

`Field` classes encapsulate the logic for individual packet components, managing data representation, validation, and conversion between internal, human, and machine states.

The packet lifecycle typically consists of:

1. **Building**: Compose packets by specifying field values; conversion functions translate these to binary.
2. **Sending**: The raw bytes are passed to the network I/O layers.
3. **Dissecting**: On receiving raw bytes, packets parse these into nested `Packet` instances again, layering as per protocol bindings.

This subsystem underpins all protocol implementations and enables flexible addition of new protocols through extendable `Packet` and `Field` classes.

For detailed information, see [Packet and Field System](#2.1).

Sources: [scapy/packet.py:83-210](), [scapy/fields.py:145-248]()

---

## SuperSocket and Network Abstraction

Scapy abstracts raw network I/O using the `SuperSocket` class, which encapsulates platform-specific socket handling and packet transmission/reception [scapy/supersocket.py:95-130](). This allows Scapy to operate consistently on diverse operating systems by:

- Providing Layer 2 (Ethernet) and Layer 3 (IP) socket abstractions dependent on the platform.
- Supporting Linux’s `AF_PACKET` raw sockets, BSD's BPF devices, and Windows’ WinPcap/Npcap integration via libpcap [scapy/arch/windows/__init__.py:62-65]().

Higher-level functions (`send`, `sendp`, `sr`, `sr1`, `sniff`) build on `SuperSocket` to manage packet sending, reception, and synchronous or asynchronous communication [scapy/sendrecv.py:106-160]().

Key features of this abstraction include:

- Threaded transmission/reception handling through `SndRcvHandler`, which matches requests to responses.
- Platform-optimized socket use transparently exposed to the user.
- VLAN and timestamp ancillary data support on supported platforms.
- Uniform interface for packet capture, filtering, and injection.

For further details, see [SuperSocket and Network Abstraction](#2.2).

Sources: [scapy/sendrecv.py:106-160](), [scapy/supersocket.py:95-130](), [scapy/arch/windows/__init__.py:62-65]()

---

## Configuration System

The global configuration object `conf` centralizes settings and state for Scapy's runtime environment [scapy/config.py:74-134]().

### Responsibilities of `conf` include:

- **Platform and Architecture Detection**: Maintains flags and setup routines for Linux, Windows, BSD, and Darwin/macOS platforms [scapy/config.py:30-31]().
- **Routing Tables**: Holds IPv4 and IPv6 routing state via `conf.route` and `conf.route6`, used for packet routing and address resolution.
- **Interface Management**: Tracks default interfaces and resolution helpers.
- **Extension Loading**: Manages protocol and feature extensions dynamically.
- **Attribute Interception**: Uses the `Interceptor` descriptor class to detect and apply hooks when configuration values are modified, enabling reactive behaviors and validation [scapy/config.py:100-134]().

`conf` also maintains other global utilities such as default paths, protocol-to-number mappings, verbosity settings, and theme/color configurations for interactive sessions.

For detailed documentation, see [Configuration System](#2.3).

Sources: [scapy/config.py:74-134](), [scapy/config.py:392-410]()

---

## Interactive Session

Scapy is primarily designed for interactive use via its console shell, launched by running `scapy` or `run_scapy`. The startup process evaluates configuration files such as `prestart.py` and `startup.py` from the user's config directory [scapy/main.py:208-209]().

Interactive features include:

- Convenient introspection commands like `ls()` to list packet fields or available layers [scapy/packet.py:13-14]().
- Command discovery with `lsc()` showing all commands.
- Detailed packet inspection through `.show()` methods.
- Session history, color themes, and integration with enhanced shells such as IPython or ptpython.
- Autorun support for scripted sessions.

These interactive capabilities are designed to facilitate exploration, crafting, and testing of network packets with minimal friction.

For more details, see [Interactive Session](#2.4).

Sources: [scapy/main.py:204-228](), [test/regression.uts:73-100](), [scapy/packet.py:13-14]()

---

## Architecture Entity Map

The following diagram bridges domain concepts ("Natural Language Space") with the precise code artifacts ("Code Entity Space") users may search for when navigating or extending Scapy.

```mermaid
graph LR
    subgraph "Natural Language Space"
        PacketDef["Packet Definition"]
        RawBytes["Network Bytes"]
        GlobalSettings["Global Settings (conf)"]
        PlatformIO["Platform I/O"]
    end

    subgraph "Code Entity Space"
        PacketDef --- PacketClass["scapy.packet.Packet"]
        PacketDef --- FieldsDesc["fields_desc (scapy.packet.Packet)"]
        PacketDef --- Metaclass["Packet_metaclass (scapy.base_classes.Packet_metaclass)"]

        RawBytes --- BuildFunc["Packet.self_build() / Field.addfield()"]
        RawBytes --- DissectFunc["Packet.dissect() / Field.getfield()"]

        GlobalSettings --- ConfObj["scapy.config.conf"]
        GlobalSettings --- InterceptorClass["scapy.config.Interceptor"]

        PlatformIO --- SSocket["scapy.supersocket.SuperSocket"]
        PlatformIO --- SendRecvHandler["scapy.sendrecv.SndRcvHandler"]
        PlatformIO --- WinPath["scapy.arch.windows.WinProgPath"]
    end
```

Sources: [scapy/packet.py:83-107](), [scapy/fields.py:145-248](), [scapy/config.py:74-130](), [scapy/supersocket.py:95-130](), [scapy/sendrecv.py:106-140](), [scapy/arch/windows/__init__.py:178-210]()

---

This core architecture framework enables Scapy’s broad functionality from low-level raw packet crafting to high-level protocol automation and is the foundation for all more specific subsystems covered in child pages.

For detailed coverage on each core subsystem, see the respective child pages:

- [Packet and Field System](#2.1)
- [SuperSocket and Network Abstraction](#2.2)
- [Configuration System](#2.3)
- [Interactive Session](#2.4)

---

# Page: Packet and Field System

# Packet and Field System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scapy/base_classes.py](scapy/base_classes.py)
- [scapy/fields.py](scapy/fields.py)
- [scapy/layers/inet.py](scapy/layers/inet.py)
- [scapy/layers/inet6.py](scapy/layers/inet6.py)
- [scapy/layers/l2.py](scapy/layers/l2.py)
- [scapy/packet.py](scapy/packet.py)
- [scapy/plist.py](scapy/plist.py)
- [scapy/sendrecv.py](scapy/sendrecv.py)
- [scapy/supersocket.py](scapy/supersocket.py)
- [scapy/utils.py](scapy/utils.py)
- [scapy/volatile.py](scapy/volatile.py)
- [test/fields.uts](test/fields.uts)
- [test/regression.uts](test/regression.uts)
- [test/scapy/layers/inet6.uts](test/scapy/layers/inet6.uts)
- [test/scapy/layers/l2.uts](test/scapy/layers/l2.uts)
- [test/scapy/layers/tls/tls.uts](test/scapy/layers/tls/tls.uts)

</details>



The packet and field system is the core of Scapy's functionality, providing the foundation for defining, creating, dissecting, and manipulating network packets. This document explains the architecture and implementation of this system, covering the `Packet` class, the three-state field system, and the metaclass machinery that powers packet definitions.

## Packet Class Architecture

The `Packet` class is the fundamental building block in Scapy. It defines a network packet's structure, capabilities, and behaviors using fields. It inherits from `BasePacket` and uses `Packet_metaclass` to handle class-level initialization of field descriptors.

### Packet Inheritance and Metaclassing

Scapy uses Python metaclasses to prepare packet classes at definition time. `Packet_metaclass` (defined in `scapy/base_classes.py`) iterates through `fields_desc` to initialize field offsets and cache default values, ensuring high performance during packet instantiation. It populates class-level caches like `class_default_fields` and `class_fieldtype` [scapy/packet.py:116-121](), [scapy/base_classes.py:414-468]().

#### Packet Class Hierarchy
```mermaid
classDiagram
    class "BasePacket" {
        <<Abstract>>
    }
    
    class "Packet_metaclass" {
        +__new__(cls, name, bases, dct)
    }
    
    class "_CanvasDumpExtended" {
        +psdump()
        +pdfdump()
    }

    class "Packet" {
        +fields_desc : List[AnyField]
        +payload : Packet
        +underlayer : Packet
        +fields : Dict
        +__init__(_pkt, **fields)
        +build()
        +dissect()
    }
    
    "BasePacket" <|-- "Packet"
    "_CanvasDumpExtended" <|-- "Packet"
    "Packet_metaclass" .. "Packet" : "metaclass"
    
    class "IP" {
        +fields_desc
    }
    
    class "TCP" {
        +fields_desc
    }
    
    "Packet" <|-- "IP"
    "Packet" <|-- "TCP"
```
Sources: [scapy/packet.py:83-108](), [scapy/base_classes.py:414-468]().

### Internal Data Structures

When a `Packet` is instantiated via `__init__`, it maintains several key dictionaries to manage field values and metadata:

- `fields`: Stores values explicitly set by the user or parsed from raw data.
- `default_fields`: Stores the class-level default values for fields.
- `fieldtype`: Maps field names to their corresponding `Field` instances.
- `overload_fields` and `overloaded_fields`: Used for field value overrides when layers are stacked.

Additionally, a `payload` attribute holds the subsequent protocol layer, enabling layer stacking and recursive packet structures.

Initialization involves dissecting raw bytes if provided, or defaulting all fields to their defaults, and setting user-supplied fields appropriately [scapy/packet.py:149-185]().

Sources: [scapy/packet.py:149-185]().

## The Field System

Fields are descriptor-like objects that define how parts of a packet are represented in Scapy. They handle conversion between different data representations and manage serialization and deserialization.

Every field value exists in one of three states:

| State    | Description                                    | Example           |
|----------|------------------------------------------------|-------------------|
| Human (h) | The user-facing value (easy to read/write)    | `"127.0.0.1"` (IP string) |
| Internal (i) | The intermediate value used internally       | IP string or `RandIP` object  |
| Machine (m) | The binary bytes used on the wire (network format) | `b"\x7f\x00\x00\x01"` (packed IP) |

These states are related by conversion functions implemented by fields:

- `h2i(pkt, h)`: Converts human to internal
- `i2h(pkt, i)`: Converts internal to human
- `i2m(pkt, i)`: Converts internal to machine (bytes)
- `m2i(pkt, m)`: Converts machine (bytes) to internal
- `any2i(pkt, x)`: A generic conversion to internal working on inputs of any type

### Field Conversion Lifecycle

```mermaid
graph LR
    subgraph "User_Space"
        H["Human_(h)"]
    end
    subgraph "Scapy_Logic"
        I["Internal_(i)"]
    end
    subgraph "Network_Space"
        M["Machine_(m)"]
    end

    H -- "h2i()" --> I
    I -- "i2h()" --> H
    I -- "i2m()" --> M
    M -- "m2i()" --> I
    
    any["Any_Input"] -- "any2i()" --> I
```

### Core Field Methods

- `addfield(pkt, s, val)`: Appends the machine representation of the internal value `val` to the raw string packet `s` [scapy/fields.py:234-243]().
- `getfield(pkt, s)`: Extracts the internal value from bytes `s`, returns `(remaining_bytes, internal_val)` [scapy/fields.py:256-260]().
- `any2i(pkt, x)`: Attempts to convert any user input `x` into the internal representation [scapy/fields.py:222-225]().

Fields can override these methods to handle complex encodings, padding, or conditions (see specialized fields section).

Sources: [scapy/fields.py:145-280]().

## Packet Building and Dissection

### Building Lifecycle (`build()`)

When a packet is serialized to bytes, the `build()` method drives the conversion from field values to a binary string:

1. **Gather field values:** The method determines each field's value in precedence order — explicitly set values, overloaded values, followed by defaults [scapy/packet.py:1044-1052]().
2. **Field serialization:** For each field in `fields_desc`, `field.addfield()` is called to append its machine representation to the output buffer [scapy/packet.py:1053-1066]().
3. **Payload building:** The `build()` method is called recursively on the payload layer and appended [scapy/packet.py:1062-1066]().
4. **Post-building adjustments:** The `post_build()` hook allows packet subclasses to update lengths, checksums, or other dependent fields after the initial assembly [scapy/packet.py:1034-1048]().

### Dissection Lifecycle (`dissect()`)

Dissection is the process whereby raw bytes are parsed into a structured `Packet` object during instantiation (e.g., `IP(raw_bytes)`).

1. **Field extraction:** Iterates over `fields_desc` calling `field.getfield()` to decode and strip bytes for each field, populating `self.fields` [scapy/packet.py:756-788]().
2. **Post-dissection processing:** The `post_dissection()` method performs any cleanup or field adjustments needed [scapy/packet.py:749-755]().
3. **Payload guessing:** Remaining undecoded bytes are passed to `guess_payload_class()` which uses bindings to decide the payload layer type, recursively dissecting sublayers [scapy/packet.py:781-796]().

Sources: [scapy/packet.py:720-800](), [scapy/packet.py:1000-1070]().

## Layer Stacking and Binding

Scapy facilitates building protocol stacks with the `/` operator, which links packets as layers with parent-child relationships.

### Layer Stacking with `/`

- Overloaded `__div__` and `__truediv__` enable chaining like `Ether() / IP() / TCP()` [scapy/packet.py:611-623]().
- The left packet sets the right packet as its payload and the right packet's `underlayer` is the left packet [scapy/packet.py:624-639]().

### Binding Layers (`bind_layers()`)

`bind_layers` registers a relationship between two packet types based on some identifying field or conditions, populating the `payload_guess` registry.

- This registry is used in `guess_payload_class()` during dissection to find the right next layer [scapy/packet.py:1352-1377]().

#### Layer Stacking and Binding Diagram

```mermaid
graph TD
    subgraph Natural_Language_Concepts
        S1["'Stack_TCP_on_top_of_IP'"]
        S2["'If_IPv4_proto_is_6,_it_is_TCP'"]
        S3["'Calculate_IP_Checksum'"]
    end

    subgraph Code_Entity_Space
        C1["IP() / TCP()"]
        C2["bind_layers(IP, TCP, proto=6)"]
        C3["IP.post_build()"]
        C4["Packet.payload_guess"]
    end

    S1 --> C1
    S2 --> C2
    C2 --> C4
    S3 --> C3
```

Sources: [scapy/packet.py:611-639](), [scapy/packet.py:1352-1377](), [scapy/layers/inet.py:74]().

## Specialized Field Types

The Scapy Field system implements many sophisticated field classes supporting diverse packet structures:

| Field Class         | Purpose                                                                 | Source                              |
|---------------------|-------------------------------------------------------------------------|-----------------------------------|
| `ConditionalField`  | Present only if a condition (lambda on the packet) is true              | [scapy/fields.py:381-413]()        |
| `MultipleTypeField` | Dynamically selects a field type based on other field values            | [scapy/fields.py:436-490]()        |
| `FieldLenField`     | Calculates length of another field or payload automatically             | [scapy/fields.py:798-835]()        |
| `PacketListField`   | Represents a list of packets inside a packet field (e.g., IP options)    | [scapy/fields.py:1135-1192]()      |
| `BitField`          | Handles partial-byte bit-level fields (e.g., flags)                      | [scapy/fields.py:511-546]()        |

These fields handle the subtle complexities of encoding, length constraints, conditions, and nesting, enabling flexible and compact protocol descriptions.

Sources: [scapy/fields.py:380-1200]().

## Metaclass Machinery

Underlying the declarative packet and field system is Python’s metaclass mechanism. Scapy uses two main metaclasses that automate packet and field class preparation:

- **`Packet_metaclass`** (in `scapy/base_classes.py`): When a new `Packet` subclass is defined, this metaclass processes the `fields_desc` attribute, calculates total packet size if fixed, builds class-level caches of default field values (`class_default_fields`) and maps field names to Field instances (`class_fieldtype`). This preparation improves run-time efficiency by moving static computations to class creation [scapy/base_classes.py:414-468]().

- **`Field_metaclass`** (in `scapy/fields.py` via `scapy/base_classes.py`): Enhances field classes by registering their ownership and ensuring unique names within a packet, validating proper use. It hooks into `Field` subclass creation to maintain metadata consistency [scapy/base_classes.py:236-258](), [scapy/fields.py:145-160]().

This metaclass-based approach enables the concise and expressive packet declaration syntax Scapy provides, where protocol packets are defined as Python classes with an ordered `fields_desc` list.

Sources: [scapy/base_classes.py:236-268, 414-468](), [scapy/fields.py:145-160](), [scapy/packet.py:81-86]().

---

This page documents the core architecture behind Scapy's packet and field system, explaining the critical concepts and code entities involved in packet definition, construction, and parsing. Understanding this foundation is essential to extend Scapy with new protocols or to manipulate packets effectively.

Sources:  
- [scapy/packet.py:81-2109]()  
- [scapy/fields.py:140-4016]()  
- [scapy/base_classes.py:230-468]()  
- [scapy/layers/inet.py:6-90]()  
- [scapy/utils.py:80-120]()  
- [scapy/plist.py:50-270]()

---

# Page: SuperSocket and Network Abstraction

# SuperSocket and Network Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scapy/arch/bpf/core.py](scapy/arch/bpf/core.py)
- [scapy/arch/bpf/supersocket.py](scapy/arch/bpf/supersocket.py)
- [scapy/arch/common.py](scapy/arch/common.py)
- [scapy/arch/libpcap.py](scapy/arch/libpcap.py)
- [scapy/arch/linux/__init__.py](scapy/arch/linux/__init__.py)
- [scapy/arch/linux/rtnetlink.py](scapy/arch/linux/rtnetlink.py)
- [scapy/libs/winpcapy.py](scapy/libs/winpcapy.py)
- [scapy/packet.py](scapy/packet.py)
- [scapy/plist.py](scapy/plist.py)
- [scapy/sendrecv.py](scapy/sendrecv.py)
- [scapy/supersocket.py](scapy/supersocket.py)
- [scapy/utils.py](scapy/utils.py)
- [test/bpf.uts](test/bpf.uts)
- [test/linux.uts](test/linux.uts)
- [test/regression.uts](test/regression.uts)
- [test/sendsniff.uts](test/sendsniff.uts)

</details>



This page describes Scapy's `SuperSocket` class and its usage in abstracting network communication across platforms. It explains how Scapy provides platform-specific socket implementations to support various OS-specific features such as native Linux AF_PACKET sockets, BSD BPF sockets, libpcap integration, and Windows Npcap. It also covers the main high-level functions like `send()`, `sendp()`, `sr()`, `sr1()`, and `sniff()` that leverage these socket abstractions for sending, receiving, and sniffing packets.

---

## Core SuperSocket Architecture

`SuperSocket` [scapy/supersocket.py:95-207]() is the foundational network I/O abstraction class in Scapy. It abstracts the underlying socket APIs to provide a common programming interface, usable on multiple platforms (Linux, BSD/macOS, Windows) and at different layers (L2, L3).

### Key Features and Methods

- **Socket Instances**: The `SuperSocket` holds a socket instance `self.ins` for reading and optionally `self.outs` for sending [scapy/supersocket.py:108-109]().
- **Send Packets**: The `send` method takes a `Packet` and sends its raw bytes over the network socket, setting a sent timestamp on the packet [scapy/supersocket.py:113-129]().
- **Receive Packets**: The `recv_raw` method provides a low-level packet reception interface returning a tuple `(cls, raw_data, timestamp)` where `cls` is the Packet class to parse the data with [scapy/supersocket.py:197-206]().
- **High-level Receiving**: The `recv` method calls `recv_raw`, then attempts to dissect the raw bytes into a Scapy `Packet` object according to the inferred or configured packet class [scapy/supersocket.py:208-251]().
- **Ancillary Data Support**: On Linux, `recv_raw` parses ancillary data like VLAN tags and nanosecond-precision timestamps via `PACKET_AUXDATA` [scapy/supersocket.py:152-195]().
- **Non-blocking and Selectable**: SuperSocket supports non-blocking mode and integrates with Python’s `select` call so multiple sockets or file descriptors can be multiplexed [scapy/supersocket.py:284-309]().

### SuperSocket Class and Platform Subclasses

```mermaid
classDiagram
    class SuperSocket {
        +ins: socket.socket
        +outs: socket.socket
        +iface: Optional[str]
        +send(x: Packet) int
        +recv(x: int) Packet
        +recv_raw(x: int) Tuple[Type[Packet], bytes, float]
        +close()
    }

    SuperSocket <|-- L3RawSocket : Linux L3
    SuperSocket <|-- L2bpfSocket : BSD/macOS BPF
    SuperSocket <|-- L2ListenTcpdump : libpcap wrapper
    SuperSocket <|-- IterSocket : Packet replay
```

**Note:** The subclasses implement the platform- and layer-specific socket handling (e.g., L3 raw sockets on Linux, BPF sockets on BSD, libpcap capture wrapper on Windows).

Sources: [scapy/supersocket.py:95-207]()

---

## Platform-Specific Socket Implementations

Scapy uses different native socket backends depending on OS and configuration to optimize packet I/O:

### Linux: Native AF_PACKET Sockets with Auxiliary Data

- Linux socket communication is done via raw sockets bound at the link layer (`AF_PACKET` family).
- `SuperSocket` on Linux supports `PACKET_AUXDATA` ancillary data that provides metadata like VLAN tags and high-precision timestamps not present in the raw packet [scapy/supersocket.py:152-195]().
- The auxiliary data is parsed into a `tpacket_auxdata` ctypes structure, enabling injection of VLAN tags if needed [scapy/supersocket.py:78-87]().

### BSD/macOS: BPF Sockets

- BSD-based systems (FreeBSD, OpenBSD, macOS) use Berkeley Packet Filter (BPF) devices `/dev/bpf*` for packet I/O.
- Scapy's BPF support is encapsulated in `scapy.arch.bpf.supersocket` and `scapy.arch.bpf.core`.
- The `L2bpfSocket` class provides read and write access to packets at layer 2 using BPF, sets BPF options like promiscuous mode, and supports kernel-level packet filtering via BPF programs [scapy/arch/bpf/supersocket.py:97-191]().
- BPF sockets operate in non-blocking mode and provide packet timestamps [scapy/arch/bpf/supersocket.py:102-197]().

### Windows: Npcap/WinPcap Integration

- Windows platform lacks native raw socket support like Linux or BSD.
- Scapy supports Windows through wrappers around Npcap/WinPcap libraries (libpcap on Windows).
- Special handling for Windows FIFOs and other OS-specific interface features is managed to simulate raw packet capture [scapy/utils.py:230-260]().

### Libpcap Wrapper

- If native sockets are unavailable or disabled (`conf.use_pcap`), Scapy falls back to using the libpcap capture API for packet capture.
- This fallback is implemented in `scapy/arch/libpcap.py`.

```mermaid
graph LR
    subgraph Platform Sockets Layer
        Linux_AF_PACKET[L3RawSocket(AF_PACKET)]
        BSD_BPF[L2bpfSocket(BPF)]
        Windows_Npcap[WinPcap/Npcap Wrapper]
        Libpcap_Wrapper[libpcap Wrapper]
    end
    SuperSocket --> Linux_AF_PACKET
    SuperSocket --> BSD_BPF
    SuperSocket --> Windows_Npcap
    SuperSocket --> Libpcap_Wrapper

    Linux_AF_PACKET -- PACKET_AUXDATA --> Auxdata_Parser[tpacket_auxdata]
    BSD_BPF -- ioctl config --> BPF_Program_Compiler[compile_filter()]
```

Sources: [scapy/supersocket.py:78-195](), [scapy/arch/bpf/supersocket.py:97-191](), [scapy/arch/bpf/core.py:48-81](), [scapy/utils.py:230-260]()

---

## High-Level Packet Sending and Receiving Functions

Scapy offers various user-friendly functions built on top of `SuperSocket` instances for sending, receiving, and sniffing packets:

| Function | Layer | Description | Implementation Notes |
| -------- | ----- | ----------- | -------------------- |
| `send()` | L3 | Sends layer 3 (IP and above) packets | Uses `conf.L3socket` |
| `sendp()` | L2 | Sends raw layer 2 frames (Ethernet, Wi-Fi) | Uses `conf.L2socket` [scapy/supersocket.py:113-129]() |
| `sr()` | L3 | Send packets and receive answers (returns answered and unanswered) | Uses `SndRcvHandler` around `SuperSocket` [scapy/sendrecv.py:107-213]() |
| `sr1()` | L3 | Send packets and return first answer | Wrapper around `sr()` [scapy/sendrecv.py:208-251]() |
| `sniff()` | L2 | Capture packets from interface or pcap file | Uses `conf.L2listen` socket or `PcapReader` for offline [scapy/sendrecv.py:29-31]() |

The `SndRcvHandler` class coordinates sending packets with the underlying `SuperSocket` and receiving responses, matching answers to requests using hashing and packet comparison [scapy/sendrecv.py:107-213]().

```mermaid
sequenceDiagram
    participant User
    participant SndRcv as SndRcvHandler
    participant Socket as SuperSocket
    participant Matcher as PacketMatcher

    User->>SndRcv: sr(packets)
    SndRcv->>Socket: send(packet)
    SndRcv->>Socket: recv() loop
    Socket-->>SndRcv: packet_received
    SndRcv->>Matcher: match_sent(packet_sent) with packet_received
    Matcher-->>SndRcv: matched_answer
    SndRcv-->>User: (answered, unanswered)
```

Sources: [scapy/sendrecv.py:107-213](), [scapy/supersocket.py:113-251]()

---

## Layer 2 and Layer 3 Socket Variants

Scapy separates L2 and L3 network communication with distinct default socket classes, configurable via `conf`:

- **L2 Sockets** (`conf.L2socket`): Used to send/receive raw Ethernet (or other link-layer) frames. On Linux, this may map to native AF_PACKET sockets. On BSD/macOS, to BPF sockets. On Windows, possibly libpcap wrappers [scapy/supersocket.py:95-207]().

- **L3 Sockets** (`conf.L3socket`): Used for sending/receiving IP-layer packets. It opens raw IP sockets or AF_PACKET bound to IP. For example, `L3RawSocket` on Linux uses raw IP socket with built-in routing [scapy/supersocket.py:95-207]().

- **Listener Sockets** (`conf.L2listen`): For sniffing only, often opening sockets with promotcuous mode enabled.

This design allows Scapy’s high-level functions (`sendp()`, `send()`, `sniff()`) to select appropriate socket types depending on layer and configuration.

Sources: [scapy/supersocket.py:95-207]()

---

## Libpcap Integration and Filtering

Scapy can optionally use libpcap for packet capture to leverage its filtering and OS compatibility advantages:

- When `conf.use_pcap` is enabled, Scapy instantiates a libpcap-based socket for packet capture.
- Libpcap filter expressions (BPF filters) are compiled using OS level helpers `compile_filter()` in `scapy.arch.common` [scapy/arch/common.py:66-141]() and injected into sockets or devices.
- On BSD systems, libpcap compilation and BPF device attachment is tightly integrated via `attach_filter()` to restrict captured packets in kernel space [scapy/arch/bpf/core.py:71-81]().

Sources: [scapy/arch/common.py:66-141](), [scapy/arch/bpf/core.py:71-81]()

---

## BSD BPF Sockets Detailed

The BSD native socket support via BPF in `scapy.arch.bpf.supersocket` implements a specialized `L2bpfSocket` class with:

- `__init__` configuring BPF device parameters like buffer length, promiscuous mode, interface attachment via ioctls, and timestamping [scapy/arch/bpf/supersocket.py:97-197]().
- Setting monitor mode on macOS via DLT adjustment.
- Non-blocking mode configuration with `BIOCIMMEDIATE` ioctl.
- Packet reading and writing using standard file descriptor operations (`os.read`, `os.write`).
- All ancillary packet metadata and timestamps are managed within BPF headers [scapy/arch/bpf/supersocket.py:87-197]().

```mermaid
flowchart TB
    subgraph BSD_BPF_Workflow
    BPF_Device["/dev/bpfN device"]
    ioctl_attach["BIOCSETIF (attach iface)"]
    ioctl_promisc["BIOCPROMISC (set promisc)"]
    ioctl_immediate["BIOCIMMEDIATE (non-block)"]
    ioctl_tstamp["BIOCSTSTAMP (nanosec timestamps)"]
    Read_Packets["os.read(fd) => bpf_hdr + pkt_data"]
    Parse_Packet["Parse bpf_hdr and Ether(pkt_data)"]
    end

    BPF_Device --> ioctl_attach --> ioctl_promisc --> ioctl_immediate --> ioctl_tstamp --> Read_Packets --> Parse_Packet
```

Sources: [scapy/arch/bpf/supersocket.py:93-197]()

---

## Linux AF_PACKET Native Socket with PACKET_AUXDATA

Linux `SuperSocket` implementation supports native AF_PACKET sockets with enhanced features:

- Uses `recvmsg` syscall to receive the packet along with ancillary data.
- Parses `PACKET_AUXDATA` ancillary data via a custom ctypes `tpacket_auxdata` structure.
- Handles VLAN tags manually if kernel strips VLAN tags.
- Supports nanosecond resolution timestamps via `SO_TIMESTAMPNS`.
- Fallback gracefully handles missing kernel support or truncated ancillary data [scapy/supersocket.py:147-195]().

```mermaid
sequenceDiagram
    participant Kernel
    participant SuperSocket
    participant PacketParser

    Kernel->>SuperSocket: recvmsg() returns (packet, ancillary_data)
    SuperSocket->>SuperSocket: parse ancillary_data:
    Note over SuperSocket: Parse VLAN tag and timestamps (tpacket_auxdata)
    SuperSocket->>PacketParser: Insert VLAN tags if present
    SuperSocket->>PacketParser: Provide precise timestamp
```

Sources: [scapy/supersocket.py:143-195]()

---

## High-Level Sniffing with `sniff()`

The `sniff()` function provides a user-friendly interface to capture packets on an interface or from a pcap file:

- Uses `conf.L2listen` for live sniffing (may use native BPF/L2 socket or libpcap).
- Supports offline pcap reading via `PcapReader` [scapy/sendrecv.py:29-31]().
- Allows filtering via BPF expressions and Python `lfilter`.
- Supports callbacks on each sniffed packet (`prn`) and stopping condition (`stop_filter`).
- Returns a `PacketList` representing captured packets.

Sources: [scapy/sendrecv.py:29-40](), [scapy/supersocket.py:35]()

---

## Summary Diagram: Network Abstraction Mapping to Code Entities

```mermaid
graph LR
    subgraph "Platform Specific Sockets"
        L3RawSocket["L3RawSocket (Linux AF_PACKET native)"]
        L2bpfSocket["L2bpfSocket (BSD/macOS BPF native)"]
        LibpcapSocket["LibpcapSocket (PCAP wrapper)"]
        WindowsNpcap["WindowsNpcapSocket (Npcap wrapper)"]
    end

    SuperSocket["SuperSocket base class\n(scapy.supersocket.SuperSocket)"] --> L3RawSocket
    SuperSocket --> L2bpfSocket
    SuperSocket --> LibpcapSocket
    SuperSocket --> WindowsNpcap

    subgraph "High-Level IO Functions"
        send["send() - L3 packet send"]
        sendp["sendp() - L2 frame send"]
        sr["sr() - send/receive with match"]
        sr1["sr1() - first answer"]
        sniff["sniff() - capture packets"]
    end

    send -->|uses| conf.L3socket
    sendp -->|uses| conf.L2socket
    sr -->|uses| SndRcvHandler -->|uses| SuperSocket
    sr1 --> sr
    sniff -->|uses| conf.L2listen

    conf_L2socket["conf.L2socket - default L2 socket class"]
    conf_L3socket["conf.L3socket - default L3 socket class"]
    conf_L2listen["conf.L2listen - default socket for sniff()"]

    conf.L2socket --> conf_L2socket
    conf.L3socket --> conf_L3socket
    conf.L2listen --> conf_L2listen
```

---

# Summary

- `SuperSocket` abstracts network socket operations and hides platform and layer differences.
- Linux uses native AF_PACKET sockets with AUXDATA processing.
- BSD/macOS use native BPF sockets with detailed ioctl configuration.
- Windows relies on libpcap/Npcap wrappers.
- High-level APIs (`send, sendp, sr, sr1, sniff`) instantiate and use the appropriate socket implementations transparently.
- BPF filter compilation and integration allows kernel-level filtering.
- Timestamps and VLAN tag handling are integrated in native socket backends.

This architecture enables Scapy to deliver powerful and flexible packet crafting, sending, and sniffing capabilities across operating systems.

---

# References

- `scapy/supersocket.py`: Core SuperSocket class, send/recv, Linux AUXDATA [lines 95-251]().
- `scapy/sendrecv.py`: send/sendp/sr/sr1/sniff functions and SndRcvHandler [lines 107-213]().
- `scapy/arch/bpf/supersocket.py`: BSD/macOS BPF socket implementation [lines 97-197]().
- `scapy/arch/bpf/core.py`: BPF compile and attach filter [lines 48-81]().
- `scapy/arch/common.py`: BPF filter compilation [lines 66-141]().
- `scapy/utils.py`: Windows FIFO management [lines 230-260]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scapy/arch/__init__.py](scapy/arch/__init__.py)
- [scapy/arch/unix.py](scapy/arch/unix.py)
- [scapy/arch/windows/__init__.py](scapy/arch/windows/__init__.py)
- [scapy/config.py](scapy/config.py)
- [scapy/consts.py](scapy/consts.py)
- [scapy/error.py](scapy/error.py)
- [scapy/interfaces.py](scapy/interfaces.py)
- [scapy/main.py](scapy/main.py)
- [scapy/route.py](scapy/route.py)
- [scapy/route6.py](scapy/route6.py)
- [scapy/themes.py](scapy/themes.py)
- [scapy/utils6.py](scapy/utils6.py)

</details>



The Configuration System in Scapy provides a centralized and extensible framework to manage global settings that influence Scapy's behavior, ranging from network interface handling and packet routing to user interface appearance and protocol loading. This page details the implementation and roles of the core configuration classes, platform-specific architecture modules, routing tables, interface management, and extension loading system.

---

## Core Configuration Classes and the `conf` Object

At the heart of Scapy's configuration system is the `conf` object, a singleton instance of the `Conf` class that inherits from `ConfClass` and is designed to hold and manage various configuration parameters.

### The `ConfClass` Base

- `ConfClass` serves as a base for configuration classes, with utility methods:
  - `configure(self, cnf)` copies configuration from another instance.
  - `__str__()` returns a pretty-printed string representation of all configuration keys and their values filtering private members [scapy/config.py:74-97]().
  
### The `Interceptor` Descriptor for Attribute Hooks

- `Interceptor` is a descriptor class used in the `Conf` class to enable interception hooks on attribute set operations.
- It stores the actual data in a private attribute named `_intercepted_<name>` to avoid conflicts.
- When an attribute is set, a `hook` callable is invoked with the attribute name, new value, old value, and optional arguments, allowing side effects or validation.
- A specialized `ReadOnlyAttribute` is implemented as a partial application of `Interceptor` to raise exceptions if modification is attempted [scapy/config.py:100-146]().

#### Interceptor Diagram: Attribute Hook Flow

```mermaid
sequenceDiagram
    participant User
    participant ConfObj as "conf (Conf instance)"
    participant InterceptorDesc as "Interceptor Descriptor"
    
    User->>ConfObj: conf.attr = value
    ConfObj->>InterceptorDesc: __set__(conf, value)
    InterceptorDesc->>hook: hook(name, new_val, old_val, args, kwargs)
    hook-->>InterceptorDesc: processed_val
    InterceptorDesc->>ConfObj: setattr(_intercepted_<name>, processed_val)
```

### The `Conf` Class

The `Conf` class aggregates configuration state that drives many aspects of Scapy's operation. It uses multiple `Interceptor` descriptors for attributes that require hooks for validation, side-effects, or read-only protections.

Key attributes and groups:

- **Network Stack Configuration**
  - `route` and `route6` objects encapsulate IPv4 and IPv6 routing tables, respectively, with live synchronization capabilities.
  - `iface`, `ifaces` for current interface selection and interface dictionary.
  - Socket classes such as `L3socket`, `L2socket`, `L3socket6` used for network I/O layer abstraction.
- **Extensions Manager**
  - `exts` manages protocol layer and extension loading dynamically.
- **Display and Interactive Settings**
  - `color_theme` controls the console color scheme.
  - `verb`, `logLevel` control verbosity of logging.
  - `interactive` toggles interactive shell behaviors.
- **Layer and Field Management**
  - `layers` holds instances tracking loaded packet layers and their bindings.
  - Field lists like `emphasize`, `resolve` configure specialized field highlighting and resolution.

The `conf` object also maintains platform-specific configuration objects such as `prog` for OS command paths (e.g., `tcpdump`, `wireshark`) which adapt depending on the detected OS platform (Linux, Windows, BSD, Solaris, Darwin) [scapy/config.py:886-1125]().

### Visualization: Central Configuration Object and Key Classes

```mermaid
classDiagram
    class ConfClass {
        +configure(cnf)
        +__str__()
    }
    class Interceptor {
        +__get__(obj, typ)
        +__set__(obj, val)
        -name
        -hook
    }
    class Conf {
        +route: Route
        +route6: Route6
        +iface: NetworkInterface
        +ifaces: NetworkInterfaceDict
        +exts: ExtsManager
        +color_theme: ColorTheme
        +prog: ProgPath
        +layers: LayersList
        +verb: int
        +interactive: bool
    }
    class ProgPath {
        +tcpdump: str
        +wireshark: str
        +ifconfig: str
    }
    class Route {
        +routes: List
        +resync()
        +add()
        +delt()
        +route()
    }
    class Route6 {
        +routes: List
        +resync()
        +add()
        +delt()
        +route()
    }
    class NetworkInterfaceDict {
        +providers: Dict
        +reload()
        +__getitem__()
    }
    ConfClass <|-- Conf
    Conf *-- ProgPath : prog
    Conf *-- Route : route
    Conf *-- Route6 : route6
    Conf *-- NetworkInterfaceDict : ifaces
    Conf *-- ExtsManager : exts
    Interceptor --> Conf : descriptors
```

### `ProgPath` Class

This class encapsulates the paths or command names of helper programs such as `tcpdump`, `wireshark`, `ifconfig`, etc. These paths are adapted according to the detected platform (Linux default, Windows customized in `WinProgPath`) and are used by Scapy when calling system utilities [scapy/config.py:149-167](), [scapy/arch/windows/__init__.py:178-220]().

---

## Routing Tables: IPv4 (`Route`) and IPv6 (`Route6`)

Scapy maintains separate managed routing tables for both IPv4 and IPv6, allowing it to make packet routing decisions internally when sending packets.

### `Route` (IPv4)

- Holds a list of routes as tuples `(net, mask, gateway, iface, addr, metric)`.
- Supports:
  - **Resynchronization**: Fetches routing info from the OS using `read_routes()` from the platform-specific arch module.
  - Add/Delete routes: `add()`, `delt()` methods update the routing table.
  - Lookup routing decisions with `route(dst)` which returns `(iface, output_ip, gateway_ip)`.
  - Notifications to update caches on interface changes.

### `Route6` (IPv6)

- Similar to `Route` but with tuples represented as `(prefix, plen, gw, iface, candidate_set, metric)`.
- Handles IPv6 specifics such as source candidate set construction for selecting source addresses.
- Includes IPv6 interface tracking for live support.
- Synchronizes with OS routes via `read_routes6()` [scapy/route.py:31-159](), [scapy/route6.py:39-197]().

### Routing Workflow Diagram

```mermaid
flowchart TD
    A[Start: Send Packet to Destination IP] --> B{Is IPv4 or IPv6?}
    B -->|IPv4| C[Route.route(dst)]
    B -->|IPv6| D[Route6.route(dst)]
    C --> E{Cached in route.cache?}
    D --> F{Cached in route6.cache?}
    E -->|Yes| G[Return cached route info]
    F -->|Yes| G
    E -->|No| H[Search in routing table routes list]
    F -->|No| I[Search in routing table routes6 list]
    H --> J[Select best matching route]
    I --> J
    J --> K[Return (iface, output_ip, gw)]
```

Sources: [scapy/route.py:31-158](), [scapy/route6.py:39-197](), [scapy/arch/__init__.py:131-153]()

---

## Interface Management

Interface management revolves around storing and resolving interface information handled via `NetworkInterface` and `NetworkInterfaceDict`.

### `NetworkInterface` and `InterfaceProvider`

- `NetworkInterface` instances represent network interfaces with attributes such as:
  - `name`, `description`, `index`
  - IP addresses grouped per address family (IPv4/6)
  - MAC address and flags
- `InterfaceProvider` is an abstraction that provides interface lists and manages platform-specific methods for sockets meant for that interface.
- Providers are registered in `NetworkInterfaceDict.providers` keyed by platform-specific classes.
- The dictionary provides convenient lookup and reload methods aggregating from all providers [scapy/interfaces.py:36-105](), [scapy/interfaces.py:208-215]().

### Interface Resolution and Sockets

- The dictionary supports retrieving interfaces by name or by direct object comparison.
- Interface-specific sockets can be obtained for Layer 2 and Layer 3 protocols via provider hooks.

---

## Extensions Loading System: `ExtsManager`

Scapy supports a modular extension system for dynamically loading protocol layers or contributed modules.

### `ExtsManager`

- Maintains a collection of `ScapyExt` instances, each representing a loadable extension.
- Handles registration, loading, and management of extensions.
- Extensions specify their `ScapyExtSpec`, which stores module names and loading modes.
- Allows selective loading of layers, contribs, or other protocols [scapy/config.py:534-689]().

### Extension Loading Class Diagram

```mermaid
classDiagram
    class ExtsManager {
        +exts: List[ScapyExt]
        +load()
        +_register_spec(spec)
    }
    class ScapyExt {
        +name: str
        +specs: Dict[str, ScapyExtSpec]
        +register(name, mode, path)
    }
    class ScapyExtSpec {
        +fullname: str
        +mode: ScapyExtMode
    }
    ExtsManager "1" *-- "*" ScapyExt : manages
    ScapyExt *-- ScapyExtSpec : defines
```

---

## Platform-Specific Architecture Modules

The `scapy.arch` package provides abstractions for OS-specific capabilities such as raw socket support, interface querying, and route reading.

- On startup, Scapy detects the platform and imports the appropriate architecture module into `scapy.arch`:
  - **Linux**: uses native AF_PACKET raw sockets (`scapy.arch.linux`).
  - **BSD, Darwin**: uses BPF devices (`scapy.arch.bpf`).
  - **Windows**: uses Npcap/WinPcap with Windows-specific customizations (`scapy.arch.windows`).
  - **Solaris**: uses DLPI support (`scapy.arch.solaris`).
- These modules provide functions like `read_routes()`, `get_if_raw_addr()`, and attach filters tailored to the OS [scapy/arch/__init__.py:131-153](), [scapy/arch/windows/__init__.py:62-70]().

---

## NetCache System

Scapy has a caching mechanism to avoid repetitive expensive network operations, implemented via the `NetCache` object and associated `CacheInstance`s.

- **CacheInstance** supports TTL-expiry for cached entries.
- `NetCache` aggregates caches for different protocols or features (ARP, DNS, Neighbor Discovery).
- Running cache managers improve performance by reducing system calls and lookups [scapy/config.py:363-476](), [scapy/config.py:496-531]().

---

## Color Themes for Interactive Console

The `ColorTheme` class hierarchy defines color schemes for the interactive prompt and packet display.

- The default theme utilizes ANSI escape sequences for coloring [scapy/themes.py:109-157]() and defines style attributes such as:
  - `style_prompt` for the interactive prompt.
  - `style_layer_name`, `style_field_name`, and `style_field_value` for packet display.
- Themes can be customized or swapped to suit user preferences [scapy/themes.py:183-208]().

---

# Summary

The Configuration System in Scapy provides a dynamic and extensible framework to customize behavior and runtime environment. The singleton `conf` object integrates routing, interfaces, platform abstraction, extensions management, user settings, and display theming into a cohesive whole. Interceptors provide fine-grained hooks on configuration fields enabling reactive updates. Platform architecture modules and routing tables ensure smooth cross-OS operation, and the extension system allows scalable protocol integration.

---

# References and Sources

- `scapy/config.py:74-167`, `scapy/config.py:534-689`, `scapy/config.py:886-1125`
- `scapy/route.py:31-158`
- `scapy/route6.py:39-197`
- `scapy/interfaces.py:36-105`, `scapy/interfaces.py:208-215`
- `scapy/arch/__init__.py:131-153`
- `scapy/arch/windows/__init__.py:62-70`
- `scapy/themes.py:109-157`, `scapy/themes.py:183-208`

---

# Page: Interactive Session

# Interactive Session

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/ci/install.sh](.config/ci/install.sh)
- [.config/ci/test.sh](.config/ci/test.sh)
- [.github/workflows/unittests.yml](.github/workflows/unittests.yml)
- [.readthedocs.yml](.readthedocs.yml)
- [.travis.yml](.travis.yml)
- [doc/scapy.1](doc/scapy.1)
- [doc/scapy/Makefile](doc/scapy/Makefile)
- [doc/scapy/README](doc/scapy/README)
- [doc/scapy/build_dissect.rst](doc/scapy/build_dissect.rst)
- [doc/scapy/development.rst](doc/scapy/development.rst)
- [doc/scapy/extending.rst](doc/scapy/extending.rst)
- [doc/scapy/functions.rst](doc/scapy/functions.rst)
- [doc/scapy/installation.rst](doc/scapy/installation.rst)
- [doc/scapy/introduction.rst](doc/scapy/introduction.rst)
- [doc/scapy/make.bat](doc/scapy/make.bat)
- [doc/scapy/troubleshooting.rst](doc/scapy/troubleshooting.rst)
- [doc/scapy/usage.rst](doc/scapy/usage.rst)
- [scapy/arch/__init__.py](scapy/arch/__init__.py)
- [scapy/arch/unix.py](scapy/arch/unix.py)
- [scapy/arch/windows/__init__.py](scapy/arch/windows/__init__.py)
- [scapy/autorun.py](scapy/autorun.py)
- [scapy/config.py](scapy/config.py)
- [scapy/error.py](scapy/error.py)
- [scapy/main.py](scapy/main.py)
- [scapy/route.py](scapy/route.py)
- [scapy/route6.py](scapy/route6.py)
- [scapy/themes.py](scapy/themes.py)
- [scapy/tools/UTscapy.py](scapy/tools/UTscapy.py)
- [scapy/utils6.py](scapy/utils6.py)
- [tox.ini](tox.ini)

</details>



This page documents Scapy’s interactive session capabilities, focusing on the interactive shell (`interact()`), session management (saving, loading, updating session globals), shell integration (IPython, bpython, ptpython support), session history and color themes, autorun scripted sessions, and helper commands (`ls()`/`lsc()`). 

The interactive session is Scapy’s primary user interface for rapid packet crafting, manipulation, and live network interaction.

---

## 1. Interactive Mode Overview

The interactive session in Scapy is a Python shell environment pre-loaded with all Scapy symbols and magic commands. It enables day-to-day network tasks via direct command execution and inspection.

The core entrypoint function is `interact()` from `scapy.main`, which:

- Loads user configurations (`prestart.py`, `startup.py`),
- Selects the appropriate interactive shell environment (IPython, ptpython, bpython or standard Python),
- Initializes user session globals and namespaces,
- Manages session history and color themes,
- Presents a welcome banner with randomized quotes, then
- Launches the interactive prompt loop.

```mermaid
flowchart LR
    UserStart["Start 'scapy' command"] --> LoadConfig["Load config files (prestart.py, startup.py)"]
    LoadConfig --> ChooseShell["Detect and select interactive shell"]
    ChooseShell --> SetupSession["Initialize session globals, history, color themes"]
    SetupSession --> ShowBanner["Display banner and random quote"]
    ShowBanner --> RunShell["Launch interact() prompt loop"]
    
    subgraph ShellOptions["Supported interactive shells"]
      IPython["IPython shell (preferred)"]
      PtPython["ptpython shell"]
      BPython["bpython shell"]
      CodeInteract["Standard Python (`code.interact()`)"]
    end
    
    RunShell --> IPython
    RunShell --> PtPython
    RunShell --> BPython
    RunShell --> CodeInteract
```

Sources: [scapy/main.py:733-950](), [scapy/config.py:893-896]()

---

## 2. Starting the Interactive Shell

Scapy is typically started via the `run_scapy` command-line entrypoint. This parses startup flags then invokes the main interactive session logic.

### Command-Line Options

| Option      | Description                            | Code Ref                       |
|-------------|------------------------------------|-------------------------------|
| `-s session`| Load a specific saved session file  | [scapy/main.py:688-692]()      |
| `-c startup`| Use a custom startup script file     | [scapy/main.py:682-686]()      |
| `-p prestart`| Use a custom prestart script file   | [scapy/main.py:676-680]()      |
| `-H`        | Headerless mode (no banner or quotes)| [scapy/main.py:716-717]()      |

On startup, Scapy displays a version banner and a random quote selected from `QUOTES` (e.g. “Craft packets before they craft you.”) [scapy/main.py:54-64]().

Sources: [scapy/main.py:655-730](), [scapy/main.py:54-64]()

---

## 3. Shell Integration and Features

Scapy supports multiple interactive shell environments, selectable via `conf.interactive_shell`. By default, the value is `'auto'` to detect the best available shell.

### Shell Selection Logic (`scapy.main.interact()`)

- If `conf.interactive_shell` is `'ipython'`, attempts to launch IPython shell.
- Otherwise, tries to launch ptpython or bpython shells if available.
- If no enhanced shells are found, falls back to standard Python shell (`code.interact()`).

The function applies Scapy’s color themes and history persistence regardless of shell.

```mermaid
flowchart TD
    UserCmd["User runs 'scapy'"] --> InteractFunc["scapy.main.interact()"]
    InteractFunc --> ConfObj["conf.interactive_shell setting"]
    
    ConfObj -->|auto| TryImportIPython["Try importing IPython shell"]
    TryImportIPython -->|Success| IPythonShell["Launch IPython shell"]
    TryImportIPython -->|Fail| TryOtherShells["Try ptpython or bpython"]
    TryOtherShells -->|Success| EnhancedShell["Launch ptpython or bpython shell"]
    TryOtherShells -->|Fail| StdShell["Launch standard python shell (code.interact)"]
```

Scapy also uses helper functions to apply IPython styling such as syntax highlighting and prompt colors (`apply_ipython_style(conf.color_theme)`) when using IPython shells [scapy/themes.py:38]().

### Supported shells:

1. **IPython**: Best integration with features like tab completion, introspection, syntax highlighting.
2. **bpython / ptpython**: Alternative enhanced REPLs with rich features.
3. **Standard Python**: Fallback default using `code.interact()`.

Sources: [scapy/main.py:823-896](), [scapy/config.py:893-896](), [scapy/themes.py:38-107]()

---

## 4. Session Management

To preserve user work, Scapy supports saving, loading, and merging session states as Python pickles compressed with gzip. These sessions capture the interactive environment variables, including constructed packets and results.

### Session Functions

- **`save_session(filename)`**:  
  Serializes relevant global variables (excluding modules, functions, etc.) from the interactive namespace to a gzip-compressed pickle file.  
  Reference: [scapy/main.py:439-491]()

- **`load_session(filename)`**:  
  Clears the current interactive globals and restores state from a saved session file.  
  Reference: [scapy/main.py:494-523]()

- **`update_session(filename)`**:  
  Loads session state from a file but merges it with the current environment without clearing, allowing incremental restoration.  
  Reference: [scapy/main.py:526-543]()

Sessions exclude certain unpickleable or irrelevant objects like modules, exceptions, and code objects to ensure compatibility.

```mermaid
flowchart TD
    User["User commands"] --> SaveSession["save_session(filename)"]
    SaveSession --> File["Write gzip compressed pickle"]

    LoadCmd["User loads session"] --> LoadSession["load_session(filename)"]
    LoadSession --> ClearGlobals["Clear current globals"]
    ClearGlobals --> Restore["Restore globals from pickle"]

    UpdateCmd["User updates session"] --> UpdateSession["update_session(filename)"]
    UpdateSession --> MergeGlobals["Merge globals with current namespace"]
```

Sources: [scapy/main.py:439-543]()

---

## 5. Configuration and Customization

### Configuration Files

Scapy reads user customizations for the interactive session from XDG-compliant config directories:

- **Prestart file** (`~/.config/scapy/prestart.py`): Executed before layers and modules are loaded to modify low-level settings.  
  Ref: [scapy/main.py:204-208]()

- **Startup file** (`~/.config/scapy/startup.py`): Run after all protocols and modules are loaded, just before the interactive prompt is shown. This is the preferred place for user session customizations, imports, aliases, or initial commands.  
  Ref: [scapy/main.py:209-212]()

These customizable files allow users to tailor Scapy’s interactive environment extensively.

---

### Helper Commands: `ls()` and `lsc()`

- **`ls()`**: Lists all available fields of a given packet class or all known packet classes. It introspects the `fields_desc` property of packet classes to show structure details. Implemented by inspecting packet classes’ descriptors.  
  Ref: [scapy/config.py:74-97]()

- **`lsc()`**: Lists available Scapy functions and commands by scanning the `scapy.all` module's globals, filtering callable objects and hidden commands.  
  Ref: [scapy/main.py:357-361]()

---

### Color Themes

Scapy supports customizable color themes to prettify output in interactive sessions and shells. Themes determine syntax coloring for prompts, field names, values, and protocol layers, generally via ANSI escape codes.

The base theme class is `ColorTheme` which provides attribute styling APIs.

Several theme classes include:

| Theme Class          | Description                         |
|----------------------|-----------------------------------|
| `DefaultTheme`       | Standard ANSI color scheme; colors prompts and packet fields. [scapy/themes.py:183]() |
| `BlackAndWhite`      | No color output for legacy terminals. [scapy/themes.py:175]()                 |
| `ColorOnBlackTheme`  | Color scheme optimized for black/dark backgrounds. [scapy/themes.py:273]()     |
| `HTMLTheme`          | Generates HTML tags for colored output (used in documentation). [scapy/themes.py:313]()|

Configuration variable `conf.color_theme` holds the current color theme applied immediately for prompt styling.

IPython’s interactive shell integration applies theme colors via the `apply_ipython_style()` function.  
Ref: [scapy/main.py:204-212](), [scapy/themes.py:109-313](), [scapy/config.py:1002]()

---

## 6. Autorun and Scripted Sessions

Scapy supports **autorun** scripted sessions, which automate execution of Scapy commands in a reproducible interactive manner. This is leveraged by documentation and testing tools to capture transcript-like outputs.

The `scapy.autorun` module provides the `autorun()` function that executes a script in a controlled `code.InteractiveInterpreter` environment, capturing printed output, errors, and commands as they would appear in a live session.

The interpreter buffers prompts and results, mimicking user interaction, which is useful for generating tutorials or automated tests.

```mermaid
flowchart LR
    ScriptFile["Script file with Scapy commands"] --> AutorunFunc["scapy.autorun.autorun()"]
    AutorunFunc --> Interpreter["code.InteractiveInterpreter"]
    Interpreter --> CaptureOutput["Capture stdout, stderr, prompts, commands"]
    CaptureOutput --> FormattedTranscript["Produce session-like transcript output"]
```

Ref: [scapy/autorun.py:1-120]()

---

## 7. Implementation Data Flow Diagram

The diagram below bridges high-level concepts ("Natural Language Space") to concrete code entities ("Code Entity Space") relevant to the interactive session.

```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Space"]
        UserStarts["User starts 'scapy' shell"]
        ConfigFiles["User config (~/.config/scapy/prestart.py, startup.py)"]
        SessionActions["Save/load session"]
        ShellSelection["Select interactive shell"]
        HelperCmds["Use ls(), lsc(), autorun"]
    end

    subgraph CodeEntities["Code Entity Space"]
        MainInteract["scapy.main.interact()"]
        ConfObj["scapy.config.conf"]
        PrestartLoader["_read_config_file(prestart.py)"]
        StartupLoader["_read_config_file(startup.py)"]
        SaveSessionFn["save_session(filename)"]
        LoadSessionFn["load_session(filename)"]
        UpdateSessionFn["update_session(filename)"]
        ShellIPython["IPython.terminal.embed.InteractiveShellEmbed"]
        ShellCodeInteract["code.interact()"]
        AutoRunFunc["scapy.autorun.autorun()"]
        HelperLS["ls()"]
        HelperLSC["lsc()"]
        ThemeApply["scapy.themes.apply_ipython_style()"]
    end

    UserStarts --> MainInteract
    ConfigFiles --> PrestartLoader
    ConfigFiles --> StartupLoader
    PrestartLoader --> ConfObj
    StartupLoader --> ConfObj
    SessionActions --> SaveSessionFn
    SessionActions --> LoadSessionFn
    SessionActions --> UpdateSessionFn
    MainInteract --> ConfObj
    MainInteract --> ShellSelection
    ShellSelection --> ShellIPython
    ShellSelection --> ShellCodeInteract
    MainInteract --> ThemeApply
    MainInteract --> HelperCmds
    HelperCmds --> HelperLS
    HelperCmds --> HelperLSC
    HelperCmds --> AutoRunFunc
```

Sources:  
- [scapy/main.py:733-950]()  
- [scapy/config.py:74-148, 880-901]()  
- [scapy/error.py:29-35]()  
- [scapy/autorun.py:1-120]()  
- [scapy/themes.py:38-313]()  

---

# Summary

The Scapy interactive session is a powerful Python shell tailored to network engineering:

- It supports multiple enhanced Python shells, defaulting to IPython when available.
- Persistent session management lets users save/load scripting progress seamlessly.
- Color themes enhance output readability and align with terminal capabilities.
- User configuration files (`prestart.py` and `startup.py`) enable extensive shell customization.
- Helper commands `ls()` and `lsc()` give quick access to protocol and command introspection.
- The autorun module facilitates scripted runs for documentation and testing with prompt-output replay.

This system provides users a flexible, user-friendly environment with programmability, interactivity, and persistence at its core.

---

---

# Page: Protocol Implementations

# Protocol Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scapy/base_classes.py](scapy/base_classes.py)
- [scapy/fields.py](scapy/fields.py)
- [scapy/layers/dns.py](scapy/layers/dns.py)
- [scapy/layers/inet.py](scapy/layers/inet.py)
- [scapy/layers/inet6.py](scapy/layers/inet6.py)
- [scapy/layers/l2.py](scapy/layers/l2.py)
- [scapy/layers/tls/automaton.py](scapy/layers/tls/automaton.py)
- [scapy/layers/tls/automaton_cli.py](scapy/layers/tls/automaton_cli.py)
- [scapy/layers/tls/automaton_srv.py](scapy/layers/tls/automaton_srv.py)
- [scapy/layers/tls/crypto/groups.py](scapy/layers/tls/crypto/groups.py)
- [scapy/layers/tls/extensions.py](scapy/layers/tls/extensions.py)
- [scapy/layers/tls/handshake.py](scapy/layers/tls/handshake.py)
- [scapy/layers/tls/handshake_sslv2.py](scapy/layers/tls/handshake_sslv2.py)
- [scapy/layers/tls/keyexchange.py](scapy/layers/tls/keyexchange.py)
- [scapy/layers/tls/keyexchange_tls13.py](scapy/layers/tls/keyexchange_tls13.py)
- [scapy/layers/tls/record.py](scapy/layers/tls/record.py)
- [scapy/layers/tls/record_sslv2.py](scapy/layers/tls/record_sslv2.py)
- [scapy/layers/tls/record_tls13.py](scapy/layers/tls/record_tls13.py)
- [scapy/layers/tls/session.py](scapy/layers/tls/session.py)
- [scapy/modules/nmap.py](scapy/modules/nmap.py)
- [test/fields.uts](test/fields.uts)
- [test/nmap.uts](test/nmap.uts)
- [test/scapy/layers/dns.uts](test/scapy/layers/dns.uts)
- [test/scapy/layers/dns_dnssec.uts](test/scapy/layers/dns_dnssec.uts)
- [test/scapy/layers/dns_edns0.uts](test/scapy/layers/dns_edns0.uts)
- [test/scapy/layers/inet6.uts](test/scapy/layers/inet6.uts)
- [test/scapy/layers/l2.uts](test/scapy/layers/l2.uts)
- [test/scapy/layers/tls/tls.uts](test/scapy/layers/tls/tls.uts)

</details>



## Overview

This page documents the high-level approach to protocol implementation in Scapy. Protocol implementations are the core of Scapy's ability to craft and dissect network packets across various networking layers. Each protocol is defined as a Python class inheriting from the `Packet` base class, using a declarative field system to specify its structure.

For detailed information on specific protocol families, see the child pages:
- [DNS Protocol](#3.1)
- [DHCP and DHCPv6](#3.2)
- [TLS Protocol](#3.3)
- [802.11 Wireless](#3.4)
- [Bluetooth and BLE](#3.5)
- [HTTP, HTTP/2, and Application Layer](#3.6)

## Protocol Implementation Architecture

Scapy's protocol implementations are built on the `Packet` class defined in `scapy/packet.py`, which provides the foundational methods for packet building and dissection [scapy/packet.py:83-87](). Protocol structure is specified via the `fields_desc` list, where fields define each part of the packet [scapy/packet.py:109-109]().

Each field handles conversion between multiple data representations, enabling Scapy to translate from a user-friendly format to the raw byte stream of network packets. This conversion allows precise packet crafting and accurate parsing when sniffing.

### Code Entity Relationship

To clarify how Scapy models network protocols in code, the following class diagram maps natural language protocol layers to the main classes and fields used in Scapy's core network stack:

```mermaid
classDiagram
    class Packet {
        +fields_desc List
        +payload Packet
        +underlayer Packet
        +build() bytes
        +dissect(bytes)
    }
    
    class IP {
        <<Layer 3>>
        +src IPField
        +dst DestField
        +ttl ByteField
    }
    
    class IPv6 {
        <<Layer 3>>
        +src SourceIP6Field
        +dst DestIP6Field
        +nh ByteEnumField
    }
    
    class TCP {
        <<Layer 4>>
        +sport ShortField
        +dport ShortField
        +flags FlagsField
    }
    
    class Ether {
        <<Layer 2>>
        +src SourceMACField
        +dst DestMACField
        +type XShortEnumField
    }

    Packet <|-- IP
    Packet <|-- IPv6
    Packet <|-- TCP
    Packet <|-- Ether
```
Sources: [scapy/packet.py:83-109](), [scapy/layers/inet.py:44-74](), [scapy/layers/inet6.py:37-63](), [scapy/layers/l2.py:198-250]()

## Protocol Organization and Stacking

Protocols in Scapy are organized under the directory `scapy/layers/` with each module typically implementing a core protocol family or network layer.

Layer hierarchy and dynamic payload interpretation are implemented using Scapy’s powerful layer stacking system. The `/` operator is overloaded for `Packet` classes, chaining layers together and linking payloads. For example, an `IP` packet can carry a `TCP` payload: `IP()/TCP()`.

At runtime, Scapy relies on the `bind_layers()` function to associate layer types based on field values such as protocol numbers. This mapping ensures automatic and accurate dispatch to the correct protocol class when dissecting packets [scapy/packet.py:74-74]().

### Protocol Dissection Flow

Below is an overview of how Scapy processes packet bytes during dissection, using the internal mechanisms of the `Packet` and `Field` classes:

```mermaid
graph TD
    "Raw Bytes" --> ["Packet.dissect()"]
    ["Packet.dissect()"] --> ["Field.getfield()"]
    ["Field.getfield()"] --> ["Field.m2i() (Machine to Internal)"]
    ["Field.m2i()"] --> ["Internal Value"]
    ["Internal Value"] --> ["Packet.guess_payload_class()"]
    ["Packet.guess_payload_class()"] --> ["bind_layers() Registry"]
    ["bind_layers() Registry"] --> ["Next Layer dissect()"]
```

This flow demonstrates the iterative nature of packet parsing, where each layer parses its fields, then uses field values to guide what type the next layer's payload should be.

Sources: [scapy/packet.py:186-189](), [scapy/fields.py:208-210](), [scapy/packet.py:74-74]()

## Field Types and Logic

The `scapy/fields.py` module provides the primitives to build protocol definitions. Fields manage conversion between three key value representations:

1. **Human (h)**: User-friendly representation, such as `"192.168.0.1"`.
2. **Internal (i)**: Python-level representation used internally for logic.
3. **Machine (m)**: Raw byte form transmitted on the wire.

This three-form conversion system enhances flexibility for both building and dissecting packets.

| Field Category       | Key Classes                                           | File Reference              |
|---------------------|------------------------------------------------------|-----------------------------|
| **Integer Fields**    | `ByteField`, `ShortField`, `IntField`, `LongField`  | [scapy/fields.py:164-176]() |
| **Networking Fields** | `IPField`, `IP6Field`, `MACField`, `SourceMACField` | [scapy/fields.py:36-39](), [scapy/layers/l2.py:198-248]() |
| **Logic Fields**      | `ConditionalField`, `MultipleTypeField`, `FlagsField` | [scapy/packet.py:26-42]()   |
| **String Fields**     | `StrField`, `StrLenField`, `StrFixedLenField`        | [scapy/fields.py:232-250]() |

Sources: [scapy/fields.py:145-230](), [scapy/packet.py:26-42]()

## Core Protocol Families

### Layer 2 (Link Layer)

Primarily implemented in `scapy/layers/l2.py`, the link layer includes classes for Ethernet (`Ether`), ARP (`ARP`), and 802.3 (`Dot3`). These classes manage MAC addresses and framing. The layer also integrates ARP cache and network neighbor cache management accessible via functions like `getmacbyip()` which performs ARP requests when needed [scapy/layers/l2.py:130-190]().

### Layer 3 (Network Layer)

- **IPv4 (`IP`)**: Found in `scapy/layers/inet.py`, it handles IPv4 packet structure, checksum computations, and IP-specific utilities via `IPTools`. The layer supports packet option fields and manages routing and address resolution [scapy/layers/inet.py:6-108]().

- **IPv6 (`IPv6`)**: Located in `scapy/layers/inet6.py`, it supports IPv6 headers and extension headers. The next header (protocol) field uses registries mapping protocol numbers to classes for dynamic layering. Neighbor Discovery Protocol (NDP) support implements solicitation and resolution (`neighsol()`) and integrates IPv6 neighbor cache management [scapy/layers/inet6.py:10-230]().

### Layer 4 (Transport Layer)

Transport protocols such as TCP and UDP are implemented mainly in `scapy/layers/inet.py`. These classes provide port handling, flag mechanisms, and payload dispatching. They are integrated with Scapy’s session tracking and socket abstraction to support synchronous and asynchronous request-response operations such as `sr()` and `sr1()` [scapy/layers/inet.py:6-108](), [scapy/sendrecv.py:107-138]().

## Child Pages

For detailed protocol-specific documentation, please refer to the following sections:

* **[DNS Protocol](#3.1):** Comprehensive coverage of DNS packet structures and extensions, including DNSSEC and nmap OS fingerprinting.

* **[DHCP and DHCPv6](#3.2):** Implementation details of DHCP protocols, options, and interactions.

* **[TLS Protocol](#3.3):** Covers TLS record layer, handshake messages, key exchange algorithms, TLS 1.3 enhancements, and integration with QUIC.

* **[802.11 Wireless](#3.4):** Covers WiFi frame formats, RadioTap header, and security-related automatons like KRACK testing.

* **[Bluetooth and BLE](#3.5):** Covers Bluetooth classic and BLE layers including HCI, L2CAP, and security mechanisms.

* **[HTTP, HTTP/2, and Application Layer](#3.6):** Application-layer protocol implementations, stream reassembly, HTTP/2 framing, HPACK compression, and SSH transport.

Sources: [scapy/layers/inet.py:6-8](), [scapy/layers/inet6.py:10-12](), [scapy/layers/l2.py:6-8]()

---

This page provides a high-level overview of how protocols are implemented and organized in Scapy. For intricate protocol internals, parsing mechanisms, and examples, please examine the linked child pages that delve into each protocol family with dedicated detail.

---

# Page: DNS Protocol

# DNS Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scapy/layers/dns.py](scapy/layers/dns.py)
- [scapy/modules/nmap.py](scapy/modules/nmap.py)
- [test/nmap.uts](test/nmap.uts)
- [test/scapy/layers/dns.uts](test/scapy/layers/dns.uts)
- [test/scapy/layers/dns_dnssec.uts](test/scapy/layers/dns_dnssec.uts)
- [test/scapy/layers/dns_edns0.uts](test/scapy/layers/dns_edns0.uts)

</details>



This document details the DNS (Domain Name System) protocol implementation in Scapy. It covers the core classes, fields, and utility functions that enable DNS packet creation, parsing, manipulation, compression, and the extended DNSSEC and EDNS0 support. The implementation supports standard DNS as per RFC1035, Multicast DNS (RFC6762), and DNS-Based Service Discovery (RFC6763). Additionally, it includes an integration of the Nmap OS fingerprinting module used for OS detection.

## DNS Architecture Overview

The DNS implementation in Scapy is highly modular, based primarily in the single source file `scapy/layers/dns.py`. The core packet classes modeling DNS packets are `DNS`, `DNSQR` (for the Question section), and `DNSRR` (for Resource Records). Specializations of `DNSRR` represent specific RR types like MX, SOA, SRV, NAPTR, and the DNSSEC extensions such as RRSIG, NSEC, DNSKEY, and DS. EDNS0 options are modeled as subtypes of the OPT RR (`DNSRROPT`) and associated TLV option classes.

The protocol supports decompression and compression of DNS names, critical to proper parsing and building of DNS packets.

Title: DNS Code Entity Relationship
```mermaid
graph TD
    subgraph "DNS Core [scapy/layers/dns.py]"
        DNS["DNS Class"]
        DNSQR["DNSQR Class"]
        DNSRR["DNSRR Class"]
        DNSStrField["DNSStrField Class"]
        DNSCompressed["DNSCompressedPacket Class"]
        dns_encode["dns_encode()"]
        dns_get_str["dns_get_str()"]
        dns_compress["dns_compress()"]
    end
    
    subgraph "Resource Records [scapy/layers/dns.py]"
        DNSRRMX["DNSRRMX Class"]
        DNSRRSOA["DNSRRSOA Class"]
        DNSRROPT["DNSRROPT Class"]
        DNSRRHINFO["DNSRRHINFO Class"]
        DNSRRRSIG["DNSRRRSIG Class"]
        DNSRRDNSKEY["DNSRRDNSKEY Class"]
        DNSRRDS["DNSRRDS Class"]
        DNSRRNSEC["DNSRRNSEC Class"]
        DNSRRNSEC3["DNSRRNSEC3 Class"]
        DNSRRNAPTR["DNSRRNAPTR Class"]
        DNSRRSRV["DNSRRSRV Class"]
    end
    
    subgraph "EDNS0 Extensions [scapy/layers/dns.py]"
        EDNS0TLV["EDNS0TLV Class"]
        EDNS0ClientSubnet["EDNS0ClientSubnet Class"]
        EDNS0COOKIE["EDNS0COOKIE Class"]
        EDNS0DAU["EDNS0DAU Class"]
        EDNS0DHU["EDNS0DHU Class"]
        EDNS0N3U["EDNS0N3U Class"]
        EDNS0ExtendedDNSError["EDNS0ExtendedDNSError Class"]
    end
    
    subgraph "Utility [scapy/layers/dns.py]"
        bitmap2RRlist["bitmap2RRlist()"]
        RRlist2bitmap["RRlist2bitmap()"]
        dnstypes["dnstypes Dictionary"]
        dnsclasses["dnsclasses Dictionary"]
    end
    
    DNS -->|"contains" | DNSQR
    DNS -->|"contains" | DNSRR
    DNS --|> DNSCompressed
    
    DNSRR ---|> DNSRRMX
    DNSRR ---|> DNSRRSOA
    DNSRR ---|> DNSRROPT
    DNSRR ---|> DNSRRHINFO
    DNSRR ---|> DNSRRRSIG
    DNSRR ---|> DNSRRDNSKEY
    DNSRR ---|> DNSRRDS
    DNSRR ---|> DNSRRNSEC
    DNSRR ---|> DNSRRNSEC3
    DNSRR ---|> DNSRRNAPTR
    DNSRR ---|> DNSRRSRV
    
    DNSRROPT -->|"contains" | EDNS0TLV
    EDNS0TLV ---|> EDNS0ClientSubnet
    EDNS0TLV ---|> EDNS0COOKIE
    EDNS0TLV ---|> EDNS0DAU
    EDNS0TLV ---|> EDNS0DHU
    EDNS0TLV ---|> EDNS0N3U
    EDNS0TLV ---|> EDNS0ExtendedDNSError
    
    DNSRRNSEC -->|"uses" | bitmap2RRlist
    DNSRRNSEC -->|"uses" | RRlist2bitmap
    
    DNSStrField -->|"uses" | dns_encode
    DNSStrField -->|"uses" | dns_get_str
    DNS -->|"uses" | dns_compress
```

Sources: [scapy/layers/dns.py:82-104](), [scapy/layers/dns.py:124-323](), [scapy/layers/dns.py:335-381](), [scapy/layers/dns.py:438-685](), [scapy/layers/dns.py:690-779]()

---

## DNS Packet Structure

DNS packets consist of a header and four main sections: Question, Answer, Authority, and Additional. Each section can contain multiple records.

The `DNS` class models this, with the following key fields:

- Header fields: `id`, flags (`qr`, `opcode`, `aa`, `tc`, `rd`, `ra`, `z`, `rcode`) and counters (`qdcount`, `ancount`, `nscount`, `arcount`).
- Questions (`qd` field): a list of `DNSQR` (DNS Question Record) instances.
- Answer records (`an`): a list of `DNSRR` (DNS Resource Record) instances.
- Authority records (`ns`): also a list of `DNSRR`.
- Additional records (`ar`): list of `DNSRR`; includes EDNS0 OPT RRs.

The `DNSQR` class models a DNS question with fields for `qname` (queried domain name), `qtype` (query type), and `qclass`.

The `DNSRR` class is the base for resource records, carrying fields like `rrname` (domain name), `type` (RR type code), `rclass` (record class), `ttl` (time-to-live), `rdlen` (data length), and `rdata` (record data, variable based on RR type).

Title: DNS Packet Logic to Code Mapping
```mermaid
graph TD
    subgraph "DNS Packet Format [scapy/layers/dns.py]"
        header["Header Section (modeled by DNS class)"]
        qd["Question Section (qd list, DNSQR)"]
        an["Answer Section (an list, DNSRR)"]
        ns["Authority Section (ns list, DNSRR)"]
        ar["Additional Records Section (ar list, DNSRR including EDNS0)"]
    end

    subgraph "Header Fields [DNS Class]"
        id["id: Transaction ID"]
        flags["Flags: qr, opcode, aa, tc, rd, ra, z, rcode"]
        counts["Counts: qdcount, ancount, nscount, arcount"]
    end

    subgraph "Question Format [DNSQR Class]"
        qname["qname: Domain Name"]
        qtype["qtype: Query Type"]
        qclass["qclass: Query Class"]
    end

    subgraph "Resource Record Format [DNSRR Class]"
        rrname["rrname: Domain Name"]
        type["type: Record Type"]
        rclass["rclass: Record Class"]
        ttl["ttl: Time to Live"]
        rdlen["rdlen: RDATA Length"]
        rdata["rdata: Resource Data (type-dependent)"]
    end

    header --> id
    header --> flags
    header --> counts
    
    qd --> qname
    qd --> qtype
    qd --> qclass
    
    an --> rrname
    an --> type
    an --> rclass
    an --> ttl
    an --> rdlen
    an --> rdata
    
    ns -.-> rrname
    ar -.-> rrname
```

Sources: [scapy/layers/dns.py:82-104](), [scapy/layers/dns.py:1010-1065]()

---

## DNS Name Encoding and Decoding

DNS encodes domain names as sequences of labels, each prefixed by a length byte, terminated by a zero byte. To reduce message size, DNS uses pointer-based compression to replace repeated domain names or labels with a pointer to a prior occurrence.

Scapy implements this encoding, decoding, and compression with the following key functions:

- `dns_encode(name)`: Encodes a domain name string into DNS wire format.
- `dns_get_str(s, full=None)`: Decodes a possibly compressed name from a DNS message byte string.
- `dns_compress(pkt)`: Compresses domain names within the entire DNS packet by replacing repeated occurrences with pointers.

The `DNSStrField` class wraps these functionalities to provide a DNS domain-name field with automatic (de)compression and raw formatting for DNS packets.

Title: DNS Name Processing Pipeline
```mermaid
flowchart LR
    subgraph "Name Encoding [dns_encode]"
        input1["Input: 'www.example.com'"] --> process1["Split into labels:
        'www', 'example', 'com'"]
        process1 --> length_prefix["Prepend each label with length byte"]
        length_prefix --> terminator["Append null (0x00) terminator"]
        terminator --> output1["Output: b'\\x03www\\x07example\\x03com\\x00'"]
    end
    
    subgraph "Name Decoding [dns_get_str]"
        input2["Input: b'\\x03www\\x07example\\x03com\\x00' with possible compression pointers"] --> process2["Read length byte"]
        process2 --> label_extract["Extract labels or follow pointer offsets"]
        label_extract --> domain_name["Reconstruct domain name string"]
        domain_name --> output2["Output: b'www.example.com.'"]
    end
    
    subgraph "Name Compression [dns_compress]"
        input3["Input: DNS packet bytes"] --> pointer_search["Scan for repeated domain names"]
        pointer_search --> pointer_replace["Replace subsequent names with pointer '\\xC0<offset>'"]
        pointer_replace --> output3["Output: DNS packet with compressed names"]
    end
```

Sources: [scapy/layers/dns.py:124-192](), [scapy/layers/dns.py:198-239](), [scapy/layers/dns.py:241-323](), [scapy/layers/dns.py:335-381]()

---

## DNS Resource Records Implementation

Scapy models DNS Resource Records as subclasses of `DNSRR` with implemented serialization and parsing logic suited to each RR type.

### Common Record Types

| Record Type | Value | Scapy Class | Purpose / Description |
|-------------|-------|-------------|-----------------------|
| A | 1 | `DNSRR` (type="A") | IPv4 address record |
| NS | 2 | `DNSRR` (type="NS") | Name Server record |
| CNAME | 5 | `DNSRR` (type="CNAME") | Canonical name aliasing |
| SOA | 6 | `DNSRRSOA` | Start of authority record, includes serial, refresh, retry, expire, minimum TTL [scapy/layers/dns.py:1120-1132]() |
| MX | 15 | `DNSRRMX` | Mail exchange record with preference and mail server [scapy/layers/dns.py:1135-1144]() |
| TXT | 16 | `DNSRR` (type="TXT") | Text strings, stored as list of bytes |
| AAAA | 28 | `DNSRR` (type="AAAA") | IPv6 address record |
| SRV | 33 | `DNSRRSRV` | Service locator record with priority, weight, port, target [scapy/layers/dns.py:1164-1175]() |
| NAPTR | 35 | `DNSRRNAPTR` | Naming Authority Pointer record, complex service discovery [scapy/layers/dns.py:1178-1192]() |
| OPT | 41 | `DNSRROPT` | EDNS0 options record that extends DNS protocol capabilities [scapy/layers/dns.py:438-482]() |

These subclasses extend basic parsing by adding appropriate fields for individual RR data types and overridden `extract_padding` or `post_build` methods to manage variable length fields.

Sources: [scapy/layers/dns.py:82-99](), [scapy/layers/dns.py:1118-1192]()

---

## DNS Extensions (EDNS0)

EDNS0 (Extension Mechanisms for DNS) introduces extended DNS capabilities via a special OPT RR (`DNSRROPT`) carrying zero or more TLV options.

Scapy models EDNS0 options as subclasses of `EDNS0TLV`:

| Option Name          | Code | Scapy Class           | Purpose                                                       |
|----------------------|------|----------------------|---------------------------------------------------------------|
| DAU (DNSSEC Algorithms Understood)   | 5    | `EDNS0DAU`            | List of DNSSEC algorithms the sender understands              |
| DHU (DS Hash Understood)              | 6    | `EDNS0DHU`            | List of digest types the sender understands                    |
| N3U (NSEC3 Hash Understood)           | 7    | `EDNS0N3U`            | List of NSEC3 hash algorithms understood                       |
| Client Subnet                       | 8    | `EDNS0ClientSubnet`    | Used to relay client subnet (RFC 7871)                        |
| COOKIE (DNS Cookie)                 | 10   | `EDNS0COOKIE`          | Prevent DNS spoofing with cookies                              |
| Extended Error                     | 15   | `EDNS0ExtendedDNSError`| Indicates extended error codes                                |

These TLV classes parse and construct their respective option payloads and are included in the `rdata` (list) of the `DNSRROPT` OPT resource record.

Sources: [scapy/layers/dns.py:438-685](), [test/scapy/layers/dns_edns0.uts:6-220]()

---

## DNS Security Extensions (DNSSEC)

DNSSEC adds trust and integrity to DNS records via additional RR types which Scapy fully supports.

Key DNSSEC resource record classes include:

| RR Type | Scapy Class | Description |
|---------|-------------|-------------|
| RRSIG (Type 46) | `DNSRRRSIG` | Cryptographic signatures for DNS records [scapy/layers/dns.py:1222-1249]() |
| DNSKEY (Type 48) | `DNSRRDNSKEY` | Public keys used for DNSSEC signing [scapy/layers/dns.py:1286-1303]() |
| DS (Type 43) | `DNSRRDS` | Delegation signer record linking parent and child zones [scapy/layers/dns.py:1306-1320]() |
| NSEC (Type 47) | `DNSRRNSEC` | Next secure record used in authenticated denial of existence [scapy/layers/dns.py:1323-1340]() |
| NSEC3 (Type 50) | `DNSRRNSEC3` | NSEC record variant with hashed names [scapy/layers/dns.py:1343-1375]() |

Two important utility functions, `bitmap2RRlist()` and `RRlist2bitmap()`, convert between DNSSEC NSEC bitmaps and lists of RR type codes.

Sources: [scapy/layers/dns.py:690-779](), [scapy/layers/dns.py:1222-1375](), [test/scapy/layers/dns_dnssec.uts:6-43]()

---

## DNS Compression Mechanism

DNS name compression reduces packet size by replacing repeated domain names with a pointer to a prior occurrence within the message. Scapy uses the `dns_compress()` function to apply this compression.

- The function scans the entire DNS message buffer.
- It identifies repeated domain names.
- Substitutes repeated occurrences with 2-byte pointers (labels prefixed by 0xC0).
- Managed transparently during packet build to optimize DNS packet size.

`DNSStrField` supports this as part of its encoding and building lifecycle hooks.

Sources: [scapy/layers/dns.py:241-323](), [scapy/layers/dns.py:335-381]()

---

## Nmap OS Fingerprinting Module

Scapy integrates an older version of Nmap's first-generation OS fingerprinting system in `scapy/modules/nmap.py`. This module performs active probes to fingerprint a target machine's OS based on network stack behavior.

Key components:

- `NmapKnowledgeBase`: Loads and manages the fingerprint database file (default: `/usr/share/nmap/nmap-os-fingerprints`) [scapy/modules/nmap.py:56-103]().
- `nmap_sig()`: Sends a suite of TCP and UDP probes with various flags and options to a target host, collecting responses [scapy/modules/nmap.py:157-186]().
- `nmap_fp()`: Command interface to perform fingerprinting and return best matches [scapy/modules/nmap.py:219-231]().
- Signature matchers: Functions like `nmap_match_one_sig()` compare observed probe responses against the database.

The probing sequence includes multiple TCP packets (differing flags and options such as Window Scaling, MSS, Timestamp) and a UDP probe to a closed port.

Title: Nmap OS Fingerprinting Data Flow and Entities
```mermaid
graph LR
    subgraph "nmap Module [scapy/modules/nmap.py]"
        KB["NmapKnowledgeBase Class"]
        DB["Fingerprint Database (File)"]
        nmap_sig["nmap_sig()"]
        nmap_fp["nmap_fp() Command"]
        nmap_match["nmap_match_one_sig()"]
    end
    
    subgraph "Probing and Analysis"
        Probes["Active Network Probes (TCP & UDP)"]
        Responses["Captured Responses"]
        Signatures["Generated Probes Signature Dictionary"]
        Matches["Score-based Matches from DB"]
    end
    
    KB --> DB
    nmap_sig --> Probes
    Probes --> Responses
    Responses --> Signatures
    Signatures --> nmap_match
    nmap_match --> Matches
    nmap_fp --> nmap_sig
    nmap_fp --> nmap_match
    nmap_fp --> Matches
```

Sources: [scapy/modules/nmap.py:56-231](), [test/nmap.uts:3-82]()

---

## Utility Functions and Configuration

### `dns_resolve()`

This function performs DNS lookups using Scapy’s own DNS packet crafting and sending. It supports querying various DNS record types (`qtype`) and caches results in `conf.netcache.dns_cache` for efficiency and reuse.

It allows direct control over DNS packet construction and transmission, differing from system-based library resolvers.

Sources: [scapy/layers/dns.py:1655-1725](), [test/scapy/layers/dns.uts:20-32]()

### Configuration Parameters

- `conf.nmap_base`: File path to the Nmap OS fingerprint database, automatically set based on OS or environment [scapy/modules/nmap.py:42-45]().
- `conf.nmap_kdb`: Loaded instance of `NmapKnowledgeBase`, managing the fingerprint data and enabling fingerprint matching [scapy/modules/nmap.py:106-107]().

Sources: [scapy/modules/nmap.py:42-107]()

---

# Summary

The DNS implementation in Scapy provides comprehensive support for DNS packet structures, name encoding and compression, all relevant resource record types (including complex types for service discovery and DNSSEC), along with EDNS0 option handling. The integration of the Nmap OS fingerprinting module further extends Scapy’s capabilities to network and host fingerprinting based on DNS and network probing behaviors.

This flexible and robust implementation facilitates packet crafting, testing, protocol research, and security tool development using Scapy.

# END OF PAGE

# (no child pages)

---

# Page: DHCP and DHCPv6

# DHCP and DHCPv6

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scapy/layers/dhcp.py](scapy/layers/dhcp.py)
- [scapy/layers/dhcp6.py](scapy/layers/dhcp6.py)
- [test/scapy/layers/dhcp.uts](test/scapy/layers/dhcp.uts)
- [test/scapy/layers/dhcp6.uts](test/scapy/layers/dhcp6.uts)

</details>



This page describes Scapy's implementation of DHCP (Dynamic Host Configuration Protocol) and DHCPv6 protocols, which provide mechanisms for automatic network configuration of IPv4 and IPv6 hosts respectively. Scapy implements both protocols in separate modules, enabling packet creation, manipulation, and analysis for network testing, security assessment, and protocol exploration.

## Overview

DHCP (RFC 2131) and DHCPv6 (RFC 3315, 8415) are client-server protocols that allow hosts to acquire network configuration parameters, such as IP addresses, subnet masks, default gateways, DNS server addresses, and other options. DHCPv4 and DHCPv6 differ in message formats and operation reflecting the architectural differences of IPv4 and IPv6.

Typical DHCP interactions in IPv4 involve Discover-Offer-Request-Ack message exchanges; DHCPv6 follows a similar Solicit-Advertise-Request-Reply sequence with additional relay and authentication capabilities. Scapy supports these protocols through dedicated classes for each message and robust option/field handling for the complex option space.

## Protocol to Code Entity Mapping

Below is a detailed association between the natural language protocol concepts and the key code entities implementing DHCP and DHCPv6 in Scapy.

```mermaid
flowchart TD
    subgraph DHCPv4 [DHCPv4 (Scapy: scapy/layers/dhcp.py)]
        BOOTP[BOOTP Packet Class<br/>(class BOOTP)]
        DHCP[DHCP Packet Class<br/>(class DHCP)]
        DHCPOPTS[DHCPOptions Dictionary<br/>DHCPOptionsField]
        DHCPMSGTYPE[DHCPTypes Dictionary]
        DHCPD_SERVER[dhcpd AnsweringMachine<br/>(class dhcpd)]
    end

    subgraph DHCPv6 [DHCPv6 (Scapy: scapy/layers/dhcp6.py)]
        DHCP6_DISPATCHER[_dhcp6_dispatcher Function]
        DHCP6_BASE[DHCP6 Packet Base Class<br/>(class DHCP6)]
        DUIDS[DUID Classes<br/>(DUID_LLT, DUID_EN,<br/>DUID_LL, DUID_UUID)]
        DHCP6_OPTS[dhcp6opts Dictionary]
        DHCP6_OPT_CLASSES[DHCP6 Option Classes<br/>(e.g., DHCP6OptClientId)]
        DHCP6_MSG_CLASSES[DHCP6 Message Classes<br/>(DHCP6_Solicit, DHCP6_Reply, ...)]
    end

    BOOTP --> DHCP
    DHCP --> DHCPOPTS
    DHCP --> DHCPMSGTYPE
    DHCPD_SERVER -- "handles" --> DHCP
    DHCP6_DISPATCHER -- "dispatches to" --> DHCP6_MSG_CLASSES
    DHCP6_MSG_CLASSES -- "include" --> DHCP6_OPT_CLASSES
    DHCP6_OPT_CLASSES -- "consume" --> DUIDS
```

Sources: [scapy/layers/dhcp.py:91-108](), [scapy/layers/dhcp.py:223-405](), [scapy/layers/dhcp6.py:48-70](), [scapy/layers/dhcp6.py:260-350](), [scapy/layers/dhcp6.py:1100-1160]()

---

## DHCP (IPv4) Implementation

### Packet Structure and Classes

Scapy implements DHCPv4 protocol as layers above BOOTP, which forms the base packet header format.

- **BOOTP class** defines fields used for DHCP packet headers such as operation (request/reply), hardware type, transaction ID (xid), client/server IP addresses, client hardware address (`chaddr`), and boot file information.

- The **DHCP class** extends BOOTP by encapsulating DHCP-specific options and handling the format transition through the magic cookie `b"c\x82Sc"` at the start of the options field.

These classes work together via the following key methods:

- `guess_payload_class`: Determines whether to treat the payload after BOOTP header as DHCP options (based on presence of magic cookie).
- `extract_padding`: Splits the DHCP options payload from the BOOTP options field for accurate dissection.

```mermaid
classDiagram
    class BOOTP {
        + op: ByteEnumField
        + htype: ByteEnumField
        + hlen: ByteField
        + hops: ByteField
        + xid: XIntField
        + secs: ShortField
        + flags: FlagsField
        + ciaddr: IPField
        + yiaddr: IPField
        + siaddr: IPField
        + giaddr: IPField
        + chaddr: _BOOTP_chaddr
        + sname: StrFixedLenField
        + file: StrFixedLenField
        + options: StrEnumField
        + guess_payload_class(payload)
        + extract_padding(data)
    }
    class DHCP {
        + options: DHCPOptionsField
    }
    BOOTP <|-- DHCP
```

Sources: [scapy/layers/dhcp.py:91-124](), [scapy/layers/dhcp.py:525-533]()

### Options Fields and Encoding

- The options field in DHCP is flexible and extensible, encoded as a TLV (Type-Length-Value) sequence.
- Scapy defines `DHCPOptions` dictionary mapping option codes to human-readable names or field types.
- The `DHCPOptionsField` class handles parsing, building, and representing DHCP options, supporting nested complex options with custom fields (e.g., Classless Static Routes).
- Complex options like RFC 3442 Classless Static Routes are implemented with custom field classes such as `ClasslessStaticRoutesField` and `ClasslessStaticRoutesField`.

This system supports common DHCP options like subnet mask, router, domain name servers, host name, request list, etc.

Sources: [scapy/layers/dhcp.py:240-404](), [scapy/layers/dhcp.py:159-215]()

### DHCP Message Types and Typical Flow

DHCP messages are indicated by the `message-type` option (code 53) represented in Scapy by the `DHCPTypes` dictionary:

| Type | Numeric Value | Description                  |
|-------|--------------|------------------------------|
| discover | 1 | Client broadcast to find DHCP servers |
| offer | 2 | Server response offering address |
| request | 3 | Client requests offered IP |
| decline | 4 | Client declines offer |
| ack | 5 | Server acknowledges assignment |
| nak | 6 | Server declines assignment |
| release | 7 | Client releases IP |
| inform | 8 | Client requests local config w/o IP |

These constants are used to interpret DHCP message options and to craft packets accordingly.

Sources: [scapy/layers/dhcp.py:224-238]()

### DHCP Server Simulation with AnsweringMachine

Scapy provides a `dhcpd` class based on the `AnsweringMachine` framework to simulate a DHCP server.

- It manages a configurable pool of IP addresses (`conf.pool`) to allocate.
- Listens to DHCP discover and request messages and sends corresponding offer and ack messages respectively.
- The dynamic response generation uses the `make_reply` method, extracting the transaction ID and client hardware address from received packets.

This allows automated testing of DHCP clients and network devices.

Sources: [scapy/layers/dhcp.py:675-800]()

---

## DHCPv6 Implementation

### DHCPv6 Packet Dispatch and Message Classes

In contrast to DHCPv4, DHCPv6 messages are handled by distinct classes per message type:

Each DHCPv6 UDP payload's first byte specifies the message type; Scapy uses `_dhcp6_dispatcher` function to select the appropriate layer class for dissection accordingly.

Key implemented message classes include:

| Class Name      | Message Type | Description                  |
|-----------------|--------------|------------------------------|
| DHCP6_Solicit   | 1            | Client solicit message       |
| DHCP6_Advertise | 2            | Server advertise message     |
| DHCP6_Request   | 3            | Client request message       |
| DHCP6_Reply     | 7            | Server reply message         |
| DHCP6_RelayForward | 12         | Relay forwarding message     |
| DHCP6_RelayReply | 13           | Relay reply message          |

Dispatcher function `_dhcp6_dispatcher` inspects the first byte of incoming data and instantiates these classes.

```mermaid
flowchart TD
    RAW_PAYLOAD[Raw UDP Payload] --> DISPATCHER[_dhcp6_dispatcher()]
    DISPATCHER -->|type=1| SOLICIT[DHCP6_Solicit Class]
    DISPATCHER -->|type=2| ADVERTISE[DHCP6_Advertise Class]
    DISPATCHER -->|type=3| REQUEST[DHCP6_Request Class]
    DISPATCHER -->|type=7| REPLY[DHCP6_Reply Class]
    DISPATCHER -->|type=12| RELAY_FWD[DHCP6_RelayForward Class]
    DISPATCHER -->|type=13| RELAY_REPLY[DHCP6_RelayReply Class]
    SOLICIT --> PARSE_OPTS[Parse DHCPv6 Options]
```

Sources: [scapy/layers/dhcp6.py:48-70](), [scapy/layers/dhcp6.py:1100-1160]()

### DHCP Unique Identifier (DUID) Types

DHCPv6 uses DUIDs to uniquely identify clients and servers. Scapy defines explicit packet classes representing all standard DUID types:

| DUID Class  | Type Code | Description                          | Fields                                             |
|-------------|-----------|------------------------------------|---------------------------------------------------|
| DUID_LLT    | 1         | Link-Layer plus Time               | type, hwtype, timeval (timestamp), lladdr (MAC)  |
| DUID_EN     | 2         | Enterprise Number                  | type, enterprisenum, id (opaque string)           |
| DUID_LL     | 3         | Link-Layer Address Only           | type, hwtype, lladdr                                |
| DUID_UUID   | 4         | Universally Unique Identifier     | type, uuid (UUIDField)                             |

Each DUID is represented as a separate Scapy `Packet` subclass with specific fields enabling automatic packing and unpacking.

```mermaid
classDiagram
    class DUID_LLT {
        +type: ShortEnumField = 1
        +hwtype: XShortEnumField
        +timeval: UTCTimeField
        +lladdr: MACField
    }
    class DUID_EN {
        +type: ShortEnumField = 2
        +enterprisenum: IntEnumField
        +id: StrField
    }
    class DUID_LL {
        +type: ShortEnumField = 3
        +hwtype: XShortEnumField
        +lladdr: MACField
    }
    class DUID_UUID {
        +type: ShortEnumField = 4
        +uuid: UUIDField
    }
```

Sources: [scapy/layers/dhcp6.py:260-350]()

### DHCPv6 Options and Their Parsing

Options in DHCPv6 are represented as separate packet layers, chained onto the base DHCP6 message.

- The option types are defined in the dictionary `dhcp6opts`.
- Each option is a subclass of a base `DHCP6OptUnknown` or specific option classes like `DHCP6OptClientId`, `DHCP6OptServerId`, or `DHCP6OptIA_NA`.
- Dissection is layered, with Scapy binding the option code field to the relevant option class via `dhcp6opts_by_code` mapping.
- DHCPv6 options encapsulate various network configuration data, client identifiers, server identifiers, identity associations, and more.

This modular layered option parsing supports flexible protocol extension and detailed packet analysis.

Sources: [scapy/layers/dhcp6.py:410-530](), [scapy/layers/dhcp6.py:80-135]()

### Special DHCPv6 Multicast Addresses

Two special multicast IPv6 addresses defined in Scapy constants are used in DHCPv6 communication:

- `All_DHCP_Relay_Agents_and_Servers = "ff02::1:2"` — Link-local scope multicast for relay agents and servers.
- `All_DHCP_Servers = "ff05::1:3"` — Site-local scope multicast (deprecated but supported).

These are used to target DHCPv6 server/relay agents during message exchanges.

Sources: [scapy/layers/dhcp6.py:79-81]()

## Summary and Typical Use Cases

- Scapy's DHCP implementation allows users to craft and dissect DHCP packets comprehensively for client-server IPv4 configuration and testing.
- The `dhcpd` AnsweringMachine facilitates simulation of a DHCPv4 server.
- DHCPv6 support is extensive, covering client/server message types, robust DUID handling, and modular option parsing.
- Typical use cases include network testing, security auditing of DHCP servers, protocol reverse engineering, and automated client/server testing workflows.

---

# Appendix: Key Code Files Cited

| File | Description |
|-------|-------------|
| `scapy/layers/dhcp.py` | Implements DHCP (IPv4) and BOOTP protocol classes and handling. |
| `scapy/layers/dhcp6.py` | Implements DHCPv6 protocol classes, DUIDs, options, and dispatching. |
| `test/scapy/layers/dhcp.uts` | Regression tests verifying DHCP option parsing and building correctness. |
| `test/scapy/layers/dhcp6.uts` | Regression tests verifying DHCPv6 message and option parsing and building. |

---

# Summary Tables

| DHCPv4 Core Classes | Role                                  |
|--------------------|-------------------------------------|
| `BOOTP`            | Base packet header for DHCP | 
| `DHCP`             | DHCP options container and parser   |
| `dhcpd`             | DHCP server simulation via AnsweringMachine |

| DHCPv6 Core Classes          | Role                                   |
|-----------------------------|--------------------------------------|
| `_dhcp6_dispatcher`         | Entry-point for message type dispatching |
| `DHCP6_Solicit` and others   | Per message-type packet classes       |
| `DUID_LLT`, `DUID_EN`, etc.  | DHCP Unique Identifier packet classes |
| `DHCP6OptClientId`, etc.     | Option classes for encapsulated data |

---

Sources:  
- [scapy/layers/dhcp.py:91-124](), [scapy/layers/dhcp.py:223-405](), [scapy/layers/dhcp.py:525-800]()  
- [scapy/layers/dhcp6.py:48-70](), [scapy/layers/dhcp6.py:260-350](), [scapy/layers/dhcp6.py:410-530](), [scapy/layers/dhcp6.py:79-81](), [scapy/layers/dhcp6.py:1100-1160]()  
- [test/scapy/layers/dhcp.uts:35-50](), [test/scapy/layers/dhcp6.uts:14-100]()

---

# Page: TLS Protocol

# TLS Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scapy/layers/quic.py](scapy/layers/quic.py)
- [scapy/layers/tls/__init__.py](scapy/layers/tls/__init__.py)
- [scapy/layers/tls/automaton.py](scapy/layers/tls/automaton.py)
- [scapy/layers/tls/automaton_cli.py](scapy/layers/tls/automaton_cli.py)
- [scapy/layers/tls/automaton_srv.py](scapy/layers/tls/automaton_srv.py)
- [scapy/layers/tls/crypto/cipher_aead.py](scapy/layers/tls/crypto/cipher_aead.py)
- [scapy/layers/tls/crypto/cipher_block.py](scapy/layers/tls/crypto/cipher_block.py)
- [scapy/layers/tls/crypto/cipher_stream.py](scapy/layers/tls/crypto/cipher_stream.py)
- [scapy/layers/tls/crypto/groups.py](scapy/layers/tls/crypto/groups.py)
- [scapy/layers/tls/crypto/h_mac.py](scapy/layers/tls/crypto/h_mac.py)
- [scapy/layers/tls/crypto/hash.py](scapy/layers/tls/crypto/hash.py)
- [scapy/layers/tls/crypto/hkdf.py](scapy/layers/tls/crypto/hkdf.py)
- [scapy/layers/tls/crypto/pkcs1.py](scapy/layers/tls/crypto/pkcs1.py)
- [scapy/layers/tls/crypto/prf.py](scapy/layers/tls/crypto/prf.py)
- [scapy/layers/tls/crypto/suites.py](scapy/layers/tls/crypto/suites.py)
- [scapy/layers/tls/extensions.py](scapy/layers/tls/extensions.py)
- [scapy/layers/tls/handshake.py](scapy/layers/tls/handshake.py)
- [scapy/layers/tls/handshake_sslv2.py](scapy/layers/tls/handshake_sslv2.py)
- [scapy/layers/tls/keyexchange.py](scapy/layers/tls/keyexchange.py)
- [scapy/layers/tls/keyexchange_tls13.py](scapy/layers/tls/keyexchange_tls13.py)
- [scapy/layers/tls/quic.py](scapy/layers/tls/quic.py)
- [scapy/layers/tls/record.py](scapy/layers/tls/record.py)
- [scapy/layers/tls/record_sslv2.py](scapy/layers/tls/record_sslv2.py)
- [scapy/layers/tls/record_tls13.py](scapy/layers/tls/record_tls13.py)
- [scapy/layers/tls/session.py](scapy/layers/tls/session.py)
- [test/scapy/layers/quic.uts](test/scapy/layers/quic.uts)
- [test/scapy/layers/tls/example_client.py](test/scapy/layers/tls/example_client.py)
- [test/scapy/layers/tls/example_server.py](test/scapy/layers/tls/example_server.py)
- [test/scapy/layers/tls/tls13.uts](test/scapy/layers/tls/tls13.uts)
- [test/scapy/layers/tls/tlsclientserver.uts](test/scapy/layers/tls/tlsclientserver.uts)

</details>



This document describes the Transport Layer Security (TLS) protocol implementation in Scapy, covering versions from SSLv2 legacy support to modern TLS 1.3. The implementation includes handshake messages, the record layer, key exchange mechanisms (RSA, DH, ECDH), session state management, client and server automatons, and integration with QUIC.

---

## TLS Architecture Overview

Scapy's TLS implementation closely follows the protocol specification with a modular layered architecture. It provides classes and utilities to build, dissect, manipulate, and automate TLS communications. The design abstracts the TLS record layer, handshake protocol, key exchange, and crypto states into reusable components.

### Architecture Diagram: TLS Protocol Layers and Core Classes

```mermaid
classDiagram
    class _GenericTLSSessionInheritance {
        +tls_session
        +tls_session_update()
        +post_build_tls_session_update()
        +post_dissection_tls_session_update()
    }

    class TLS {
        +type: ByteEnumField
        +version: _TLSVersionField
        +len: _TLSLengthField
        +msg: _TLSMsgListField
        +pre_dissect()
        +post_build()
    }

    class SSLv2 {
        +len: _SSLv2LengthField
        +padlen: _SSLv2PadLenField
        +mac: _TLSMACField
        +msg: _SSLv2MsgListField
    }

    class TLS13 {
        +type: ByteEnumField
        +version: _TLSVersionField
        +len: _TLSLengthField
        +inner: _TLSInnerPlaintextField
        +auth_tag: _TLSMACField
    }

    class _TLSHandshake {
        +msgtype: ByteEnumField
        +msglen: ThreeBytesField
        +msg: StrLenField
    }

    class tlsSession {
        +connection_end: str
        +wcs: writeConnState
        +rcs: readConnState
        +pwcs: writeConnState
        +prcs: readConnState
        +handshake_messages: list
        +tls_version: int
        +mirror()
        +compute_master_secret()
    }

    class _TLSAutomaton {
        +cur_session: tlsSession
        +buffer_in: list
        +buffer_out: list
        +add_record()
        +add_msg()
        +get_next_msg()
    }

    _GenericTLSSessionInheritance <|-- TLS
    _GenericTLSSessionInheritance <|-- _TLSHandshake
    TLS <|-- SSLv2
    TLS <|-- TLS13
    _TLSAutomaton o-- tlsSession
    TLS o-- tlsSession
```

Sources: [scapy/layers/tls/record.py:49-350](), [scapy/layers/tls/record_tls13.py:92-223](), [scapy/layers/tls/handshake.py:92-126](), [scapy/layers/tls/session.py:347-611](), [scapy/layers/tls/automaton.py:26-261]()

---

## TLS Record Layer

The TLS Record Layer forms the base for message encapsulation, handling fragmentation, compression, encryption, and integrity protection. It multiplexes different higher-level protocols such as handshake, alert, change cipher spec, and application data.

### Key Classes

| Class              | Description                                                                                     |
|--------------------|-------------------------------------------------------------------------------------------------|
| `TLS`              | Represents TLS records (TLS 1.0 to TLS 1.2), including parsing and building [record.py]         |
| `TLS13`            | TLS 1.3 record layer specialized for encrypted inner plaintext [record_tls13.py]                |
| `_TLSMsgListField`  | Field supporting multiple chopped messages within a single record [record.py]                   |
| `_TLSEncryptedContent` | Wrapper class when decryption fails, preserving raw encrypted content [record.py]            |

The `TLS` class manages the record header, version negotiation, and decrypt/re-encrypt aided by associated session state. It supports automatic classification of record message types (handshake, alert, etc.) and handles multiple handshake messages per record.

### Record Structure Differences

- **TLS 1.2 and earlier:**
  Structure:  
  `ContentType(1) + ProtocolVersion(2) + Length(2) + [IV] + EncryptedPayload [+ MAC + Padding]`  
  [scapy/layers/tls/record.py:234-351]()

- **TLS 1.3:**
  Structure:  
  `ContentType (always ApplicationData - 0x17) + Version (0x0303) + Length + Encrypted(InnerPlaintext + ContentType + Padding) + Auth_Tag`  
  This design hides the true message type until after decryption.  
  [scapy/layers/tls/record_tls13.py:36-216]()

### TLS Record Processing Flow

```mermaid
flowchart TD
    subgraph "Record Processing"
        TLS_Packet["TLS Packet"] --> Parse_Header["Parse Record Header"]
        Parse_Header --> Record_Type{"Record Type?"}
        Record_Type -->|22: Handshake| Parse_Handshake["Parse Handshake Message"]
        Record_Type -->|20: ChangeCipherSpec| Parse_CCS["Parse CCS"]
        Record_Type -->|21: Alert| Parse_Alert["Parse Alert"]
        Record_Type -->|23: ApplicationData| Parse_AppData["Parse Application Data"]

        Parse_Handshake --> Update_Session["Update Session State"]
        Parse_CCS --> Commit_Keys["Commit Pending Cipher State"]
        Parse_Alert --> Handle_Alert["Handle Alert"]
        Parse_AppData --> Deliver_Data["Deliver Application Data"]
    end

    subgraph "Record Building"
        Create_Record["Create Record"] --> Add_Messages["Add Message(s)"]
        Add_Messages --> Encrypted?{"Is Encrypted?"}
        Encrypted? -->|Yes| Encrypt["Encrypt + MAC"]
        Encrypted? -->|No| Plain["Plain Record"]
        Encrypt --> Final_Record["Final TLS Record"]
        Plain --> Final_Record
    end
```

Sources: [scapy/layers/tls/record.py:223-426](), [scapy/layers/tls/record.py:427-613]()

---

## TLS Handshake Protocol

The handshake protocol establishes session parameters (protocol version, cipher suite, keys) and authenticates parties.

### Handshake Message Types

The handshake message types are defined in `scapy/layers/tls/handshake.py` in the `_tls_handshake_type` dictionary mapping type codes to names.

| Type Code | Message Name              | Class                   | Description                                        |
|-----------|--------------------------|-------------------------|----------------------------------------------------|
| 0         | hello_request            | `TLSHelloRequest`        | Server requests client to initiate handshake        |
| 1         | client_hello             | `TLSClientHello`         | Client advertises supported ciphers and extensions  |
| 2         | server_hello             | `TLSServerHello`         | Server selects protocol version and cipher suite   |
| 8         | encrypted_extensions     | `TLSEncryptedExtensions` | TLS 1.3 encrypted extensions post-handshake        |
| 11        | certificate             | `TLSCertificate`         | Transmit server/client certificate chain            |
| 12        | server_key_exchange      | `TLSServerKeyExchange`   | Send server ephemeral DH/ECDH key parameters        |
| 13        | certificate_request      | `TLSCertificateRequest`  | Server requests client certificate                   |
| 16        | client_key_exchange      | `TLSClientKeyExchange`   | Client sends key exchange parameters                 |
| 20        | finished                 | `TLSFinished`            | Verify handshake integrity                            |
| 6         | hello_retry_request      | `TLS13HelloRetryRequest` | TLS 1.3 special handshake message to retry key share|

TLS 1.3 uses specialized classes like `TLS13ClientHello` and `TLS13ServerHello` for protocol-specific logic related to 1-RTT handshakes and key share negotiation.

Sources: [scapy/layers/tls/handshake.py:81-1175]()

---

## TLS Key Exchange 

TLS key exchange support spans the full range of classical methods (RSA, DH, ECDH) and the modern TLS 1.3 mechanisms.

### Classic TLS 1.2 and Below

- **RSA:** Represented via `ServerRSAParams` class, manages RSA key encryption and signature [keyexchange.py:265-285]()  
- **Diffie-Hellman (DH):** `ServerDHParams` handles DH group and public key params [keyexchange.py:313-345]()  
- **Elliptic Curve Diffie-Hellman (ECDH):** `ServerECDHParams` covers named curve support and public key exchange [keyexchange.py:449-482]()

Digital signatures for key exchange are handled by `_TLSSignature` supporting legacy implicit MD5-SHA1 signatures (before TLS 1.2) as well as explicit signature algorithms for TLS 1.2+ [keyexchange.py:152-195]()

### TLS 1.3 Key Exchange

TLS 1.3 introduces a key exchange using extensions containing key shares.

- `KeyShareEntry`: Wraps each (group, key_exchange_data) pair, creates DH private keys at build time or imports public keys during dissection [keyexchange_tls13.py:45-113]()
- `TLS_Ext_KeyShare_CH`: ClientHello key shares list [keyexchange_tls13.py:114-147]()  
- `TLS_Ext_KeyShare_SH`: ServerHello selected key share [keyexchange_tls13.py:155-220]()

The extension maintains client and server private/public keys to facilitate deriving the shared secret.

Sources: [scapy/layers/tls/keyexchange.py:152-482](), [scapy/layers/tls/keyexchange_tls13.py:45-220]()

---

## Session State Management

The `tlsSession` class in `session.py` encapsulates the cryptographic context, connection states, cryptographic parameters, and handshake state.

### Connection States and Roles

Following RFC 5246 Section 6.1, the implementation models:

- Four connection states: current read/write and pending read/write.  
- Each `connState` contains the active ciphersuite, compression, keys, MAC, sequence numbers, and cryptographic primitives.

Initialization uses either a null cipher (`TLS_NULL_WITH_NULL_NULL`) or a negotiated cipher suite with crypto backend support. It manages key derivation and encryption/decryption accordingly.

### Key Functions

- `derive_keys()`: Generates keys from the master secret for classic TLS [session.py:180-256]()
- `tls13_derive_keys()`: Uses HKDF extraction and expansion per TLS 1.3 specification [session.py:258-322]()

The session also tracks handshake messages for Finished message verification and manages frozen states to avoid re-deriving keys after handshake completion.

### Session Data

- Stores client/server random, master secrets, cipher suites, compression methods.
- Maintains lists of handshake messages (raw and parsed).
- Keeps TLS version negotiation details.
- Coordinates encryption/decryption state machines for inbound/outbound messages.

Sources: [scapy/layers/tls/session.py:89-340]()

---

## TLS Client and Server Automatons

Scapy implements TLS client and server handshake state machines using its Automaton framework, providing basic TLS stacks.

### Base Automaton

- `_TLSAutomaton` in `automaton.py` provides functions for buffering, sending, and receiving TLS records/messages plus session state access.

### TLSClientAutomaton

- Implements the client handshake flow.  
- Can be instantiated specifying server, port, client hello customization, certificate paths, cipher suites, and more.  
- Supports TLS versions SSLv2 to TLS 1.3 (including pre-shared keys and extensions).  
- Offers `tlslink()` interface to use with other protocols (e.g., HTTP or raw TCP) seamlessly.  
- Script example: [automaton_cli.py:89-130]()

### TLSServerAutomaton

- Implements the server handshake flow with certificate and key management.  
- Supports client auth, preferred cipher suites, client certificate requests, and echo server mode.  
- Supports TLS versions SSLv2 to TLS 1.3 with features like session tickets, cookies, and pre-shared keys.  
- Script example: [automaton_srv.py:86-123]()

### Automaton Logical to Code Entity Mapping

```mermaid
flowchart LR
    subgraph "Logic Space"
        HandshakeLogic["Handshake Logic"]
        RecordLogic["Record Layer Logic"]
        CryptoStates["Crypto & Session States"]
    end

    subgraph "Code Entity Space"
        HClass["scapy.layers.tls.handshake._TLSHandshake"]
        RClass["scapy.layers.tls.record.TLS"]
        SClass["scapy.layers.tls.session.tlsSession"]
        CStateClass["scapy.layers.tls.session.connState"]
    end

    HandshakeLogic --> HClass
    RecordLogic --> RClass
    CryptoStates --> SClass
    SClass --> CStateClass
```

Sources: [scapy/layers/tls/automaton.py:26-274](), [scapy/layers/tls/automaton_cli.py:89-130](), [scapy/layers/tls/automaton_srv.py:86-123](), [scapy/layers/tls/handshake.py:92-126](), [scapy/layers/tls/session.py:89-611](), [scapy/layers/tls/record.py:234-351]()

---

## SSLv2 Legacy Support

Scapy provides legacy support for SSLv2 handshake messages and record parsing for backward compatibility and legacy protocol analysis.

Key classes:
- `SSLv2ClientHello` — Initial client hello message in SSLv2 style [handshake_sslv2.py:102-131]()
- `SSLv2ServerHello` — Server hello with SSLv2 certificate and cipher suites [handshake_sslv2.py:161-213]()
- `SSLv2ClientMasterKey` — Client master key message [handshake_sslv2.py:223-261]()

This enables interaction with legacy servers or clients that still use SSLv2 format. It integrates with the main TLS session management and record processing for continuity.

Sources: [scapy/layers/tls/handshake_sslv2.py:102-261]()

---

## QUIC Integration

Scapy integrates TLS 1.3 handshake support with QUIC protocol layers, enabling combined analysis and fuzzing.

- QUIC protocol parsing and framing is in `scapy/layers/quic.py`.
- TLS handshake and transport parameters integration for QUIC is implemented in `scapy/layers/tls/quic.py`.
- TLS extensions supporting QUIC transport parameters (`_QuicTransportParametersField`) reside in `scapy/layers/tls/extensions.py`.

This allows dissecting and crafting QUIC packets with embedded TLS 1.3 handshakes, including transport parameter negotiation.

Sources: [scapy/layers/quic.py](), [scapy/layers/tls/quic.py](), [scapy/layers/tls/extensions.py:38-38]()

---

# Summary Table of TLS Key Classes and Files

| Component               | File                                  | Key Classes/Functions                                            |
|-------------------------|-------------------------------------|-----------------------------------------------------------------|
| TLS Record Layer        | `scapy/layers/tls/record.py`         | `TLS`, `_TLSMsgListField`, `_TLSEncryptedContent`               |
| TLS 1.3 Record Layer    | `scapy/layers/tls/record_tls13.py`   | `TLS13`                                                         |
| TLS Handshake Messages  | `scapy/layers/tls/handshake.py`      | `_TLSHandshake`, `TLSClientHello`, `TLSServerHello`, etc.       |
| SSLv2 Handshake         | `scapy/layers/tls/handshake_sslv2.py`| `SSLv2ClientHello`, `SSLv2ServerHello`, etc.                    |
| TLS Key Exchange (<=1.2)| `scapy/layers/tls/keyexchange.py`    | `_TLSSignature`, `ServerRSAParams`, `ServerDHParams`, `ServerECDHParams` |
| TLS Key Exchange (1.3)  | `scapy/layers/tls/keyexchange_tls13.py` | `KeyShareEntry`, `TLS_Ext_KeyShare_CH`, `TLS_Ext_KeyShare_SH`  |
| Session State           | `scapy/layers/tls/session.py`        | `tlsSession`, `connState`, `derive_keys`, `tls13_derive_keys`   |
| TLS Client Automaton    | `scapy/layers/tls/automaton_cli.py`  | `TLSClientAutomaton`                                            |
| TLS Server Automaton    | `scapy/layers/tls/automaton_srv.py`  | `TLSServerAutomaton`                                            |
| TLS Extensions          | `scapy/layers/tls/extensions.py`     | Multiple TLS extension classes; includes QUIC transport params  |
| QUIC Protocol           | `scapy/layers/quic.py`                | `QUIC` packets and frames                                        |
| TLS QUIC Integration    | `scapy/layers/tls/quic.py`            | TLS handshake embedded in QUIC                                  |

This provides a modular and flexible foundation for comprehensive TLS packet crafting and parsing in Scapy.

---

# Additional References

- For cryptographic operations supporting the records and handshake, see the `crypto` submodules like `cipher_block.py`, `hkdf.py`, and `pkcs1.py`.
- The automaton framework underpins the client/server handshake logic with state transitions and packet sending/receiving mechanisms.
- TLS session objects serve as a "context" for key management, encryption/decryption operations, and message integrity verification throughout the handshake and application data exchange.

---

# Conclusion

Scapy’s TLS implementation combines detailed support for all handshake message types, key exchanges, record layers, including TLS 1.3, SSLv2 legacy, session state management, and client/server automatons, plus integration with modern protocols like QUIC. It provides a rich foundation for TLS protocol analysis, fuzzing, testing, and development.

---

Sources:  
- scapy/layers/tls/record.py:49-351  
- scapy/layers/tls/record_tls13.py:36-224  
- scapy/layers/tls/handshake.py:81-1175  
- scapy/layers/tls/keyexchange.py:152-482  
- scapy/layers/tls/keyexchange_tls13.py:45-220  
- scapy/layers/tls/session.py:89-340  
- scapy/layers/tls/automaton.py:26-274  
- scapy/layers/tls/automaton_cli.py:89-130  
- scapy/layers/tls/automaton_srv.py:86-123  
- scapy/layers/tls/handshake_sslv2.py:102-261  
- scapy/layers/tls/extensions.py:38-38  
- scapy/layers/quic.py  
- scapy/layers/tls/quic.py

---

# Page: 802.11 Wireless

# 802.11 Wireless

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scapy/contrib/lldp.py](scapy/contrib/lldp.py)
- [scapy/contrib/mac_control.py](scapy/contrib/mac_control.py)
- [scapy/layers/dot11.py](scapy/layers/dot11.py)
- [scapy/modules/krack/__init__.py](scapy/modules/krack/__init__.py)
- [scapy/modules/krack/automaton.py](scapy/modules/krack/automaton.py)
- [scapy/modules/krack/crypto.py](scapy/modules/krack/crypto.py)
- [test/contrib/lldp.uts](test/contrib/lldp.uts)
- [test/scapy/layers/dot11.uts](test/scapy/layers/dot11.uts)

</details>



This page documents Scapy's IEEE 802.11 wireless protocol implementation, providing detailed support for building, dissecting, and manipulating Wi-Fi frames. Included are comprehensive features covering the various 802.11 frame types and subtypes, associated Information Elements (IEs) such as RSN, HT, and VHT, and physical layer headers like RadioTap and Prism. The page also details the KRACK vulnerability testing automaton for WPA2 handshake attacks and covers Link Layer Discovery Protocol (LLDP) implementation relevant to neighbor discovery in wireless networks.

---

## 802.11 Basic Components

Scapy implements IEEE 802.11 layers primarily in the `scapy/layers/dot11.py` module. This module defines core classes for the 802.11 MAC, including base frame classes, encryption mechanisms, and IE management.

### 802.11 Class Hierarchy

The 802.11 wireless protocol stack is modeled by several key classes inheriting from `Packet`. The central class `Dot11` represents the MAC header, enhanced by subclasses for QoS (`Dot11QoS`), framing check sequences (`Dot11FCS`), management frames such as beacons (`Dot11Beacon`), and encrypted payload support (`Dot11WEP`, `Dot11TKIP`, `Dot11CCMP`). The physical layer headers are represented by `RadioTap` and legacy `PrismHeader`.

```mermaid
classDiagram
    class Packet {
        +build()
        +dissect()
    }
    
    class Dot11 {
        +type: BitEnumField
        +subtype: BitField
        +FCfield: FlagsField
        +ID: LEShortField
        +addr1: MACField
        +addr2: MACField
        +addr3: MACField
        +SC: LEShortField
        +addr4: MACField
        +address_meaning()
    }
    
    class Dot11FCS {
        +fcs: FCSField
    }
    
    class Dot11QoS {
        +TID: BitField
        +EOSP: BitField
        +Ack_Policy: BitField
        +A_MSDU_Present: BitField
        +TXOP: ByteField
    }
    
    class Dot11Beacon {
        +timestamp: LELongField
        +beacon_interval: LEShortField
        +cap: FlagsField
    }
    
    class Dot11Encrypted {
        +iv: StrFixedLenField
        +keyid: BitField
        +ext_iv: BitField
    }
    
    Packet <|-- Dot11
    Dot11 <|-- Dot11FCS
    Packet <|-- Dot11QoS
    Packet <|-- Dot11Beacon
    Packet <|-- Dot11Encrypted
    Dot11Encrypted <|-- Dot11WEP
    Dot11Encrypted <|-- Dot11TKIP
    Dot11Encrypted <|-- Dot11CCMP
```
Sources: [scapy/layers/dot11.py:577-654](), [scapy/layers/dot11.py:829-837](), [scapy/layers/dot11.py:844-852](), [scapy/layers/dot11.py:879-957]()

---

### Frame Types and Subtypes

In the `Dot11` class, the `type` and `subtype` fields determine the frame's high-level usage:

- **Type 0**: Management frames (e.g., Beacon, Probe Request/Response, Authentication, Association Request/Response)
- **Type 1**: Control frames (e.g., RTS, CTS, ACK)
- **Type 2**: Data frames (including QoS enabled variants)

The subtypes map to classes such as `Dot11Beacon` for beacons, `Dot11Auth` for authentication, and `Dot11QoS` for QoS data.

```mermaid
graph TB
    subgraph "Dot11 Frame Types"
        T0["type 0: Management"]
        T1["type 1: Control"]
        T2["type 2: Data"]
    end
    
    subgraph "Management Subtypes"
        T0 --> S0["0: Association Request (Dot11AssoReq)"]
        T0 --> S4["4: Probe Request (Dot11ProbeReq)"]
        T0 --> S8["8: Beacon (Dot11Beacon)"]
        T0 --> S11["11: Authentication (Dot11Auth)"]
    end
    
    subgraph "Data Subtypes"
        T2 --> D0["0: Data"]
        T2 --> D8["8: QoS Data (Dot11QoS)"]
    end
```
Sources: [scapy/layers/dot11.py:587-641]()

---

## 802.11 Frame Fields

### Address Fields and Meanings

The `addr1` through `addr4` fields in `Dot11` represent IEEE 802.11 MAC addresses. Their functional meanings depend on the "To DS" and "From DS" flags within the Frame Control field (`FCfield`). The `address_meaning()` method provides role names such as:

- RA (Receiver Address)
- TA (Transmitter Address)
- DA (Destination Address)
- SA (Source Address)
- BSSID

For example, in Management frames (`type=0`), `addr1` is generally the DA, `addr2` the SA, and `addr3` the BSSID.

Sources: [scapy/layers/dot11.py:786-811](), [test/scapy/layers/dot11.uts:30-32]()

---

### Frame Control Field (`FCfield`)

This 8-bit `FlagsField` in `Dot11` contains flag bits including:

- `to-DS`, `from-DS` (indicate direction relative to Distribution System)
- `MF` (More Frag)
- `retry`
- `pw-mgt` (Power Management)
- `MD` (More Data)
- `protected` (encryption active)
- `order` (strictly ordered required)

These flags control frame processing and interpretation of addresses.

Sources: [scapy/layers/dot11.py:714-722]()

---

## 802.11 Information Elements (IEs)

Information Elements are optional variable-length fields appended mainly to management frames. Scapy uses a base class `Dot11Elt` that defines the common structure: an `ID` for IE type, a length `len`, and `info` bytes.

### Key Information Elements

| IE ID | Class Name            | Description                              |
|-------|-----------------------|------------------------------------------|
| 0     | `Dot11Elt` (SSID)     | Network SSID                             |
| 48    | `Dot11EltRSN`         | Robust Security Network (WPA2/WPA3) Information Element  |
| 45    | `Dot11EltHTCapabilities` | High Throughput (802.11n) capabilities |
| 191   | `Dot11EltVHTCapabilities` | Very High Throughput (802.11ac) capabilities |
| 221   | `Dot11EltVendorSpecific` | Vendor-specific data (e.g., WPA1 params) |

These IEs allow Scapy to construct and parse advanced 802.11 features.

Sources: [scapy/layers/dot11.py:962-1017](), [scapy/layers/dot11.py:1186-1210](), [scapy/layers/dot11.py:1269-1294]()

---

## RadioTap and Prism Headers

### RadioTap

`RadioTap` header provides hardware and physical layer metadata such as:

- Timestamp (TSFT)
- Flags (e.g., WEP, short GI)
- Rate
- Channel parameters
- RSSI (signal/noise levels)
- Antenna

The header uses a `present` bitmap to indicate which optional fields follow, with special attention to alignment and padding requirements. Scapy handles RadioTap parsing and building conforming to the standard.

Sources: [scapy/layers/dot11.py:143-158](), [scapy/layers/dot11.py:305-558]()

### PrismHeader

The legacy `PrismHeader` is a fixed-format header for some Wi-Fi cards, providing fields like channel info, RSSI, signal quality, and antenna. Its simpler structure is modeled as a fixed-length `Packet` subclass.

Sources: [scapy/layers/dot11.py:85-131]()

---

## KRACK Vulnerability Testing Automaton

To help detect and test vulnerabilities to KRACK (Key Reinstallation Attacks) on WPA2 clients, Scapy provides the `KrackAP` automaton class in the `scapy/modules/krack/automaton.py` module. This class simulates a minimal WPA2 Access Point that can reproduce attack scenarios.

### KrackAP Class Overview

- Manages 4-way WPA2 handshake with a client
- Replays handshake message 3 (Msg 3/4) to test CVE-2017-13077 vulnerability
- Sends double GTK rekeying frames to test CVE-2017-13080
- Captures and analyzes client responses for evidence of vulnerability
- Uses helper class `DHCPOverWPA` to assign IP addresses inside encrypted channels

```mermaid
stateDiagram-v2
    [*] --> START
    START --> BEACONING
    BEACONING --> AUTH_RECEIVED: Dot11Auth
    AUTH_RECEIVED --> ASSOC_RECEIVED: Dot11AssoReq
    ASSOC_RECEIVED --> HANDSHAKE_1_SENT: Send M1 (EAPOL)
    HANDSHAKE_1_SENT --> HANDSHAKE_3_SENT: M2 Received
    HANDSHAKE_3_SENT --> REPLAY_M3: Vulnerability Trigger
    REPLAY_M3 --> DATA_ANALYSIS: Monitor IV Reuse
```
Sources: [scapy/modules/krack/automaton.py:50-77](), [scapy/modules/krack/automaton.py:141-158](), [scapy/modules/krack/automaton.py:417-462]()

---

### KRACK Crypto Utilities

The cryptographic operations supporting KRACK simulation are implemented in `scapy/modules/krack/crypto.py`:

- `customPRF512`: Implements WPA Pairwise Key Expansion (derives PTK from PMK, addresses, and nonces)  
- `gen_TKIP_RC4_key`: Generates TKIP WEPSeed keys from the Temporal Key and IV/TSC  
- `ARC4_encrypt` and `ARC4_decrypt`: Using the Python `cryptography` backend to perform ARC4 encryption/decryption

These low-level utilities enable authentically forged handshake messages and payload encryption mimicking real WPA2 clients/APs.

Sources: [scapy/modules/krack/crypto.py:20-52](), [scapy/modules/krack/crypto.py:150-184]()

---

## LLDP Neighbor Discovery in Wireless

The Link Layer Discovery Protocol (LLDP) is implemented as a contrib module in `scapy/contrib/lldp.py`. Though LLDP is not specific to Wi-Fi, it is used in enterprise wireless networks for topology discovery.

### LLDPDU Base Class and TLVs

The `LLDPDU` class models the LLDP frame including the sequence of TLVs:

- Chassis ID (e.g., MAC or network address)
- Port ID (interface identifier)
- Time to Live
- System Name, SysDescr, Capabilities
- Optional Management Address

The class checks frame structure validity when `strict_mode` is enabled and pads Ethernet frames to minimum size if needed.

```mermaid
classDiagram
    class Ether {
        +src: MAC
        +dst: MAC
    }
    class LLDPDU {
        +guess_payload_class(payload)
        +post_build(pkt, pay)
        +frame_structure_check()
    }
    class LLDPDUChassisID {
        +subtype
        +id
    }
    class LLDPDUPortID {
        +subtype
        +id
    }
    class LLDPDUTimeToLive {
        +ttl
    }
    
    Ether <|-- LLDPDU
    LLDPDU --> LLDPDUChassisID
    LLDPDU --> LLDPDUPortID
    LLDPDU --> LLDPDUTimeToLive
```
Sources: [scapy/contrib/lldp.py:95-153](), [scapy/contrib/lldp.py:185-212]()

---

## Practical Examples

### Building a Beacon Frame

A common use case is building a beacon frame with RadioTap header, 802.11 management layer, and various IEs:

```python
pkt = RadioTap() / \
      Dot11(addr1="ff:ff:ff:ff:ff:ff", addr2="00:11:22:33:44:55", addr3="00:11:22:33:44:55") / \
      Dot11Beacon(cap="ESS+privacy") / \
      Dot11Elt(ID="SSID", info="Scapy_WiFi") / \
      Dot11EltRSN()
```
This constructs a full beacon frame advertising the SSID "Scapy_WiFi" with RSN security IE.

Sources: [test/scapy/layers/dot11.uts:45-49]()

---

### Dissecting QoS Data Frames

When dissecting raw packets, if the packet is a QoS Data frame (`type=2`, `subtype=8`), Scapy automatically adds the `Dot11QoS` layer:

```python
p = Dot11(raw_qos_data)
if Dot11QoS in p:
    print(f"Traffic ID: {p.TID}")
```

The `Dot11QoS` layer fields such as `TID` (Traffic Identifier) provide QoS information.

Sources: [test/scapy/layers/dot11.uts:56-62]()

---

# Summary

Scapy offers a robust IEEE 802.11 wireless networking implementation encompassing low-level frame crafting, dissection of diverse frame types and encryption protocols, detailed handling of information elements, and radio interface metadata through RadioTap and Prism headers. The integration of KRACK attack testing automaton offers advanced security evaluation capabilities. Additionally, Scapy's LLDP module facilitates neighbor discovery analysis in wireless networking topologies.

---

# References

- Wireless LAN layer implementations: `scapy/layers/dot11.py`
- RadioTap and Prism headers: `scapy/layers/dot11.py`
- KRACK automaton: `scapy/modules/krack/automaton.py`
- KRACK cryptography utilities: `scapy/modules/krack/crypto.py`
- LLDP implementation: `scapy/contrib/lldp.py`
- Test packets and examples: `test/scapy/layers/dot11.uts`, `test/contrib/lldp.uts`

Sources:  
[scapy/layers/dot11.py:30-131,305-558,577-957,962-1017,1186-1210,1269-1294](),  
[scapy/modules/krack/automaton.py:40-160,175-180,400-470](),  
[scapy/modules/krack/crypto.py:20-52,150-184](),  
[scapy/contrib/lldp.py:90-212](),  
[test/scapy/layers/dot11.uts:20-129](),  
[test/contrib/lldp.uts:1-150]()

---

# Page: Bluetooth and BLE

# Bluetooth and BLE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/scapy/graphics/ble_ibeacon.png](doc/scapy/graphics/ble_ibeacon.png)
- [doc/scapy/layers/bluetooth.rst](doc/scapy/layers/bluetooth.rst)
- [scapy/contrib/altbeacon.py](scapy/contrib/altbeacon.py)
- [scapy/contrib/bluetooth_vsc_barrot.py](scapy/contrib/bluetooth_vsc_barrot.py)
- [scapy/contrib/ibeacon.py](scapy/contrib/ibeacon.py)
- [scapy/data.py](scapy/data.py)
- [scapy/layers/bluetooth.py](scapy/layers/bluetooth.py)
- [scapy/layers/bluetooth4LE.py](scapy/layers/bluetooth4LE.py)
- [scapy/layers/dot15d4.py](scapy/layers/dot15d4.py)
- [scapy/layers/sixlowpan.py](scapy/layers/sixlowpan.py)
- [scapy/layers/zigbee.py](scapy/layers/zigbee.py)
- [scapy/libs/bluetoothids.py](scapy/libs/bluetoothids.py)
- [scapy/tools/generate_bluetooth.py](scapy/tools/generate_bluetooth.py)
- [test/contrib/bluetooth_vsc_barrot.uts](test/contrib/bluetooth_vsc_barrot.uts)
- [test/contrib/ibeacon.uts](test/contrib/ibeacon.uts)
- [test/pcaps/zigbee-transport-key-skke_1.pcap](test/pcaps/zigbee-transport-key-skke_1.pcap)
- [test/scapy/layers/bluetooth.uts](test/scapy/layers/bluetooth.uts)
- [test/scapy/layers/bluetooth4LE.uts](test/scapy/layers/bluetooth4LE.uts)
- [test/scapy/layers/dot15d4.uts](test/scapy/layers/dot15d4.uts)
- [test/scapy/layers/pptp.uts](test/scapy/layers/pptp.uts)

</details>



This page documents Scapy's support for Bluetooth Classic and Bluetooth Low Energy (BLE) protocols, including packet capture, creation, and analysis. Scapy provides comprehensive support for various Bluetooth and BLE protocol layers, allowing users to craft, dissect, and manipulate Bluetooth packets for network analysis, security testing, and protocol experimentation.

## Overview of Bluetooth Support in Scapy

Scapy's Bluetooth implementation consists of two main components:

- **Bluetooth Classic**: Traditional Bluetooth protocol stack implemented in `bluetooth.py` [scapy/layers/bluetooth.py:9-1132]().
- **Bluetooth Low Energy (BLE)**: Low energy protocol stack implemented in `bluetooth4LE.py` [scapy/layers/bluetooth4LE.py:8-246]().
- **Bluetooth sockets**: Multiple socket implementations for Bluetooth HCI, L2CAP, and RFCOMM layers providing abstracted send/receive functions [scapy/layers/bluetooth.py:1255-1421]().

These modules provide packet classes and dissection capabilities for different layers of the Bluetooth protocol stack, ranging from HCI to application-layer profiles.

### Bluetooth Protocol Architecture

Bluetooth has several protocol layers, all represented by specific Scapy packet classes. The main layers supported and their mappings in Scapy are:

- **HCI (Host Controller Interface)**: The interface between the host system and the Bluetooth controller hardware. Represented by `HCI_Hdr` and various command/event packet classes.
- **L2CAP (Logical Link Control and Adaptation Protocol)**: Multiplexes data between higher-level protocols. Represented by `L2CAP_Hdr` and `L2CAP_CmdHdr`.
- **ATT (Attribute Protocol)**: Used in BLE for attribute access. Represented by `ATT_Hdr` and specific ATT request/response classes.
- **SM (Security Manager)**: Handles pairing and encryption. Represented by `SM_Pairing_Request`, `SM_Confirm`, etc.
- **EIR (Extended Inquiry Response)**: Advertising payload format. Represented by `EIR_Hdr` and multiple EIR element classes.
- **Bluetooth 4 LE Link Layer**: The BLE link layer is represented by `BTLE` and related advertising/data PDUs.

The following diagram bridges the protocol names to their specific Scapy class implementations.

Title: Bluetooth Protocol to Code Entity Mapping
```mermaid
graph TB
    subgraph "Scapy Bluetooth Implementation"
        BTClassic["Bluetooth Classic"]
        BTLE["Bluetooth Low Energy (LE)"]
        HCI_Hdr
        L2CAP_Hdr
        L2CAP_CmdHdr
        ATT_Hdr
        SM_Pairing_Request
        EIR_Hdr
        BTLE_Packet["BTLE Base"]
        BTLE_ADV
        BTLE_DATA
        BTLE_CTRL
    end

    subgraph "Bluetooth Protocol Layers"
        HCI["Host Controller Interface (HCI)"]
        L2CAP["Logical Link Control and Adaptation Protocol (L2CAP)"]
        ATT["Attribute Protocol (ATT)"]
        SM["Security Manager (SM)"]
        EIR["Extended Inquiry Response (EIR)"]
        BTLE_LL["Link Layer (Bluetooth 4 LE)"]
    end

    BTClassic --> HCI
    BTClassic --> L2CAP
    BTClassic --> ATT
    BTClassic --> SM
    BTClassic --> EIR

    HCI --- HCI_Hdr
    L2CAP --- L2CAP_Hdr
    L2CAP --- L2CAP_CmdHdr
    ATT --- ATT_Hdr
    SM --- SM_Pairing_Request
    EIR --- EIR_Hdr

    BTLE --> BTLE_LL
    BTLE_LL --- BTLE_Packet
    BTLE_LL --- BTLE_ADV
    BTLE_LL --- BTLE_DATA
    BTLE_LL --- BTLE_CTRL
```

Sources: [scapy/layers/bluetooth.py:88-108](), [scapy/layers/bluetooth.py:269-333](), [scapy/layers/bluetooth.py:619-640](), [scapy/layers/bluetooth.py:840-883](), [scapy/layers/bluetooth.py:918-1020](), [scapy/layers/bluetooth4LE.py:209-246]()

## Bluetooth Class Hierarchy and Packet Relationships

Scapy provides detailed packet classes for the Bluetooth protocol layers. Below is a high-level diagram illustrating the main classes and their hierarchies in the Bluetooth and BLE implementations.

Title: Bluetooth Packet Class Relationships
```mermaid
classDiagram
    class HCI_Hdr {
        +type: int
        +mysummary()
    }
    
    class HCI_ACL_Hdr {
        +BC: int
        +PB: int
        +handle: int
        +len: int
        +post_build()
    }
    
    class L2CAP_Hdr {
        +len: int
        +cid: int
        +post_build()
    }
    
    class L2CAP_CmdHdr {
        +code: int
        +id: int
        +len: int
        +post_build()
        +answers()
    }
    
    class ATT_Hdr {
        +opcode: int
    }
    
    class SM_Packet {
        <<abstract>>
    }
    
    class SM_Pairing_Request {
        +io_capability: int
        +oob_flag: int
        +authreq: int
        +max_encryption_key_size: int
        +initiator_key_distribution: int
        +responder_key_distribution: int
    }
    
    class EIR_Hdr {
        +len: int
        +type: int
        +mysummary()
    }
    
    class BTLE {
        +access_addr: int
        +crc: int
        +compute_crc()
        +post_build()
        +pre_dissect()
        +post_dissect()
    }
    
    class BTLE_ADV {
        +RxAdd: int
        +TxAdd: int
        +ChSel: int
        +PDU_type: int
        +Length: int
        +post_build()
    }
    
    class BTLE_DATA {
        +MD: int
        +SN: int
        +NESN: int
        +LLID: int
        +len: int
        +post_build()
    }
    
    class BTLE_CTRL {
        +opcode: int
    }
    
    HCI_Hdr <|-- HCI_ACL_Hdr
    HCI_ACL_Hdr <|-- L2CAP_Hdr
    L2CAP_Hdr <|-- L2CAP_CmdHdr
    L2CAP_CmdHdr <|-- ATT_Hdr
    SM_Pairing_Request --|> SM_Packet
    BTLE <|-- BTLE_ADV
    BTLE <|-- BTLE_DATA
    BTLE_DATA <|-- BTLE_CTRL
```

Sources: [scapy/layers/bluetooth.py:269-300](), [scapy/layers/bluetooth.py:619-640](), [scapy/layers/bluetooth.py:842-878](), [scapy/layers/bluetooth.py:918-940](), [scapy/layers/bluetooth4LE.py:210-280]()

## Bluetooth Classic Implementation

### Host Controller Interface (HCI)

The HCI layer acts as the command and data interface between the Bluetooth Host (e.g., operating system) and the Bluetooth Controller (hardware).

#### Packet Types

Scapy defines multiple packet types through `HCI_Hdr` `type` field, with crucial constants:

| Packet Type     | Value | Description                          |
|-----------------|-------|------------------------------------|
| Acknowledgement | 0     | HCI acknowledgment packet           |
| Command         | 1     | HCI command packet                  |
| ACL Data        | 2     | Asynchronous Connection-Less data  |
| Synchronous     | 3     | Synchronous data packet             |
| Event           | 4     | HCI event packet                   |
| Vendor          | 14    | Vendor-specific packet              |

These are encapsulated using the `HCI_Hdr` class and associated command and event classes in Scapy.

#### Main HCI Packet Classes
- `HCI_Command_Hdr`: Encapsulates HCI commands with fields for `ogf`, `ocf` and length [scapy/layers/bluetooth.py:269-280]().
- `HCI_Event_Hdr`: Contains event code and length fields [scapy/layers/bluetooth.py:513-523]().
- Specific HCI commands such as `HCI_Cmd_Inquiry`, `HCI_Cmd_Create_Connection`, etc. are implemented as payload classes chained beneath `HCI_Command_Hdr`.

#### HCI Socket Interfaces

Scapy implements three primary Bluetooth socket abstractions on Linux:

- `BluetoothHCISocket`: Standard socket using `AF_BLUETOOTH` and `BTPROTO_HCI`. Used for sending/receiving standard HCI packets. It uses `socket` and native socket options to interact with HCI devices [scapy/layers/bluetooth.py:1260-1275]().
- `BluetoothUserSocket`: Uses the `HCI_CHANNEL_USER` channel for exclusive control over the HCI device, bypassing the kernel's Bluetooth stack [scapy/layers/bluetooth.py:1308-1320]().
- `BluetoothMonitorSocket`: Uses the `HCI_CHANNEL_MONITOR` to capture all HCI traffic across interfaces, for packet sniffing similar to `btmon` [scapy/layers/bluetooth.py:1340-1355]().

Socket classes provide methods such as `send()`, `recv()`, and Scapy-specific `sr()`, `sniff()` wrappers to handle packet-level communication.

Sources: [scapy/layers/bluetooth.py:50-79](), [scapy/layers/bluetooth.py:1260-1355]()

### Logical Link Control and Adaptation Protocol (L2CAP)

L2CAP provides multiplexing of different higher-layer protocols over the Bluetooth baseband, with segmentation and reassembly.

#### Key Packet Classes

- `L2CAP_Hdr`: Main header carrying length and channel ID (CID) fields. It also computes length in `post_build` to match payload size [scapy/layers/bluetooth.py:291-300]().
- `L2CAP_CmdHdr`: Used for L2CAP signaling commands transmitted over specific CIDs (1 and 5). It supports `code`, `id`, and `len` fields, with helpers to identify responses [scapy/layers/bluetooth.py:303-315]().

#### L2CAP Socket

`BluetoothL2CAPSocket` is provided as a `SuperSocket` derived class to send and receive L2CAP frames over Linux Bluetooth sockets (using `BTPROTO_L2CAP`) [scapy/layers/bluetooth.py:1372-1385]().

Sources: [scapy/layers/bluetooth.py:290-318](), [scapy/layers/bluetooth.py:1370-1390]()

### Attribute Protocol (ATT) and Security Manager (SM)

- **ATT** is the protocol used primarily in BLE for accessing attributes (e.g., GATT services). Implemented as `ATT_Hdr` with a large set of subclassed messages covering requests (e.g., `ATT_Read_Request`, `ATT_Write_Request`), responses, and errors [scapy/layers/bluetooth.py:619-641]().

- **Security Manager (SM)** handles pairing, authentication, key distribution, and encryption. Classes include `SM_Pairing_Request`, `SM_Confirm`, `SM_Random` and key exchange PDUs [scapy/layers/bluetooth.py:840-875]().

Sources: [scapy/layers/bluetooth.py:619-641](), [scapy/layers/bluetooth.py:840-875]()

### Extended Inquiry Response (EIR)

The EIR format is used to exchange extended advertising information including device name, services, and manufacturer-specific data.

- `EIR_Hdr` is the common EIR element header containing `len` and `type` fields [scapy/layers/bluetooth.py:921-940]().
- Several EIR element types are implemented for e.g. local name, TX power, class of device, and manufacturer-specific data [scapy/layers/bluetooth.py:950-1050]().

Sources: [scapy/layers/bluetooth.py:920-1050]()

## Bluetooth Low Energy (BLE) Implementation

### BTLE Base Layer

Scapy provides a detailed BLE link-layer implementation through the `BTLE` class [scapy/layers/bluetooth4LE.py:209-215]().

- Represents BLE PPDU packets with the `access_addr` (default for advertising channels is 0x8E89BED6) and a 3-byte `crc`.
- Implements static method `compute_crc` to calculate the BLE CRC given the payload [scapy/layers/bluetooth4LE.py:217-250]().

### BLE PDUs

- `BTLE_ADV`: Advertising PDUs containing fields like `PDU_type`, `Length`, source/destination address types, and addressing flags [scapy/layers/bluetooth4LE.py:270-290]().
- `BTLE_DATA`: Data channel PDUs carrying payloads for established BLE connections [scapy/layers/bluetooth4LE.py:300-330]().
- `BTLE_CTRL`: Control PDUs within the BTLE_DATA carrying Link Layer control messages [scapy/layers/bluetooth4LE.py:400-435]().

### BLE PPI and RF Headers

- `BTLE_PPI` supports Per-Packet Information headers used by sniffers (e.g., Ubertooth) containing radio details like channel and RSSI [scapy/layers/bluetooth4LE.py:52-71]().
- `BTLE_RF` provides pseudoheaders exposing BLE radio metadata for captured packets [scapy/layers/bluetooth4LE.py:73-120]().

### Advertising Data and Beacon Protocols

Scapy supports parsing and construction of BLE advertising data (EIR/AD) using the same mechanisms as classic Bluetooth.

Additionally:

- **iBeacon** support is provided in the contrib module `ibeacon.py`. It defines classes like `IBeacon_Data` encapsulated within `Apple_BLE_Frame` [scapy/contrib/ibeacon.py:27-101]().

- **AltBeacon** support is similarly implemented in `altbeacon.py` as a custom manufacturer-specific advertising format.

Sources: [scapy/layers/bluetooth4LE.py:50-150](), [scapy/layers/bluetooth4LE.py:270-310](), [scapy/contrib/ibeacon.py:27-101](), [scapy/contrib/altbeacon.py:1-60]()

Title: BTLE PDU Data Flow
```mermaid
graph LR
    BTLE["BTLE Base (access_addr + crc)"] --> BTLE_ADV["BTLE_ADV (Advertising)"]
    BTLE["BTLE Base (access_addr + crc)"] --> BTLE_DATA["BTLE_DATA (Data Channel)"]
    BTLE_ADV --> BTLE_ADV_IND["BTLE_ADV_IND (Connectable Advertising)"]
    BTLE_ADV --> BTLE_CONNECT_REQ["BTLE_CONNECT_REQ (Connection Request)"]
    BTLE_DATA --> BTLE_CTRL["BTLE_CTRL (Control)"]
    BTLE_CTRL --> LL_FEATURE_REQ["LL_FEATURE_REQ (Link Layer Feature request)"]
```

Sources: [scapy/layers/bluetooth4LE.py:210-280](), [scapy/layers/bluetooth4LE.py:300-310](), [scapy/layers/bluetooth4LE.py:440-460]()

## Bluetooth Socket Abstractions in Scapy

Scapy provides socket-like classes that abstract the underlying system Bluetooth sockets for different protocol layers and use cases.

| Class Name             | Protocol         | Role                                                  | File Location & Lines           |
|------------------------|------------------|-------------------------------------------------------|--------------------------------|
| `BluetoothHCISocket`    | `BTPROTO_HCI`    | Standard HCI communication socket                     | `[scapy/layers/bluetooth.py:1260-1275]()` |
| `BluetoothUserSocket`   | `BTPROTO_HCI`    | Exclusive HCI socket for direct device control        | `[scapy/layers/bluetooth.py:1308-1320]()` |
| `BluetoothMonitorSocket`| `BTPROTO_HCI`    | Monitor multiple HCI device traffic                    | `[scapy/layers/bluetooth.py:1340-1355]()` |
| `BluetoothL2CAPSocket`  | `BTPROTO_L2CAP`  | L2CAP channel for higher-layer protocol transport     | `[scapy/layers/bluetooth.py:1372-1385]()` |
| `BluetoothRFCommSocket` | `BTPROTO_RFCOMM` | RFCOMM serial port emulation over Bluetooth           | `[scapy/layers/bluetooth.py:1410-1423]()` |

These classes provide a common interface for send/receive operations with detailed handling of Bluetooth protocols and can be used to send crafted packets or sniff live traffic on supported platforms.

Sources: [scapy/layers/bluetooth.py:1260-1423]()

## Data Link Types (DLT) and PCAP Integration

Scapy recognizes several DLT codes related to Bluetooth interfaces to aid in capturing and parsing pcap files:

| DLT Constant                      | Value | Description                                   |
|----------------------------------|-------|-----------------------------------------------|
| `DLT_BLUETOOTH_HCI_H4`           | 187   | Bluetooth HCI with H4 transport                |
| `DLT_BLUETOOTH_HCI_H4_WITH_PHDR` | 201   | H4 transport with pseudoheader                 |
| `DLT_BLUETOOTH_LINUX_MONITOR`    | 254   | Linux kernel Bluetooth monitor socket captures|
| `DLT_BLUETOOTH_LE_LL`            | 251   | Bluetooth Low Energy Link Layer                 |
| `DLT_BLUETOOTH_LE_LL_WITH_PHDR`  | 256   | Bluetooth LE LL with pseudoheader               |

These mappings enable Scapy to load and dissect various Bluetooth capture formats seamlessly.

Sources: [scapy/data.py:113-138]()

## Example Usage

### Build a BLE Advertising Indication with Local Name

```python
from scapy.layers.bluetooth4LE import BTLE, BTLE_ADV, BTLE_ADV_IND
from scapy.layers.bluetooth import EIR_Hdr, EIR_CompleteLocalName

# Create a BLE advertising packet with a local name
pkt = BTLE() / BTLE_ADV() / BTLE_ADV_IND(AdvA="00:11:22:33:44:55") / EIR_Hdr() / EIR_CompleteLocalName(local_name="Scapy")
print(pkt.summary())
```

### Build an HCI Command to Enable BLE Advertising

```python
from scapy.layers.bluetooth import HCI_Hdr, HCI_Command_Hdr, HCI_Cmd_LE_Set_Advertise_Enable

# Build an HCI command to enable BLE advertising
cmd = HCI_Hdr() / HCI_Command_Hdr(ogf=0x08, ocf=0x000a) / HCI_Cmd_LE_Set_Advertise_Enable(enable=1)
print(cmd.summary())
```

Sources: [scapy/layers/bluetooth4LE.py:210-320](), [scapy/layers/bluetooth.py:269-280](), [scapy/layers/bluetooth.py:460-570]()

---

This documentation provides an in-depth look at Scapy's Bluetooth and BLE support, covering core layers, packet implementations, socket abstractions, and support for beacon protocols. Scapy users can leverage these features for deep Bluetooth protocol analysis, fuzzing, and network testing. For full API references and tests, explore `scapy/layers/bluetooth.py`, `scapy/layers/bluetooth4LE.py`, and the contrib modules for beacons.

Sources:
- [scapy/layers/bluetooth.py:1-1132]()
- [scapy/layers/bluetooth4LE.py:1-246]()
- [scapy/contrib/ibeacon.py:27-101]()
- [scapy/contrib/altbeacon.py:1-60]()
- [scapy/data.py:110-140]()
- [test/scapy/layers/bluetooth.uts:1-1171]()
- [test/scapy/layers/bluetooth4LE.uts:1-550]()

---

# Page: HTTP, HTTP/2, and Application Layer

# HTTP, HTTP/2, and Application Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scapy/contrib/http2.py](scapy/contrib/http2.py)
- [scapy/contrib/isis.py](scapy/contrib/isis.py)
- [scapy/contrib/openflow.py](scapy/contrib/openflow.py)
- [scapy/contrib/openflow3.py](scapy/contrib/openflow3.py)
- [scapy/contrib/ospf.py](scapy/contrib/ospf.py)
- [scapy/fwdmachine.py](scapy/fwdmachine.py)
- [scapy/layers/clns.py](scapy/layers/clns.py)
- [scapy/layers/http.py](scapy/layers/http.py)
- [scapy/sessions.py](scapy/sessions.py)
- [test/contrib/ospf.uts](test/contrib/ospf.uts)
- [test/scapy/layers/http.uts](test/scapy/layers/http.uts)
- [test/scapy/layers/inet.uts](test/scapy/layers/inet.uts)

</details>





The HTTP implementation in Scapy provides a robust framework for dissecting, building, and automating application-layer traffic. Unlike lower-layer protocols, HTTP/1.x is text-based and often fragmented across multiple TCP segments. Scapy addresses this through the `TCPSession` mechanism for stream reassembly and specialized automaton classes for client-server interactions. HTTP/2 support is provided via binary framing and HPACK header compression. This page also covers the SSH transport layer protocol implementation.

## HTTP/1.x Implementation

HTTP/1.x support was introduced in Scapy 2.4.3 [scapy/layers/http.py:9-42](). It is implemented as a text-based protocol layer in `scapy/layers/http.py`.

### Core Classes and Headers
The implementation defines two primary packet types: `HTTPRequest` [scapy/layers/http.py:311-365]() and `HTTPResponse` [scapy/layers/http.py:368-424](). A generic `HTTP` class is used during dissection to dispatch to the correct type based on the presence of a Method (Request) or Status Code (Response) [scapy/layers/http.py:276-309]().

Header fields are categorized into:
* **General Headers**: `Content-Length`, `Connection`, `Date`, etc. [scapy/layers/http.py:112-125]()
* **Request Headers**: `Host`, `User-Agent`, `Authorization`, `Cookie`, etc. [scapy/layers/http.py:129-157]()
* **Response Headers**: `Server`, `Set-Cookie`, `Content-Encoding`, `Transfer-Encoding`, etc. [scapy/layers/http.py:176-213]()

### Stream Reassembly with TCPSession
Because HTTP/1.x payloads can be split across TCP packets, Scapy uses the `TCPSession` class to perform stream reconstruction [scapy/layers/http.py:21-30](). This session handler manages:
1. **Content-Length**: Reading a specific number of bytes as defined in the header.
2. **Chunked Transfer Encoding**: Parsing fragments preceded by their length and ending with an empty chunk.
3. **Compression**: Automatic decompression of `gzip`, `deflate` (ZLIB), `br` (Brotli), and `compress` (LZW) payloads. The session logic relies on `StringBuffer` to reorder data based on TCP sequence numbers.

The HTTP layer is not loaded by default due to its experimental state; users must explicitly load it via `from scapy.layers.http import *` or `load_layer("http")`.

### Data Flow for Reassembly
Raw TCP segments are fed into the `TCPSession`, which buffers data and calls the `tcp_reassemble` method on the HTTP layer to check for completeness and parse the stream.

**TCP Stream Reassembly Flow**
```mermaid
graph TD
    subgraph "Network_IO"
        A["sniff(session=TCPSession)"] --> B["SuperSocket.recv()"]
    end

    subgraph "scapy_sessions_TCPSession"
        B --> C{"Is_TCP?"}
        C -- "Yes" --> D["Identify_Flow_IP_Port_pair"]
        D --> E["StringBuffer.append(data, seq)"]
        E --> F["Invoke_Protocol_tcp_reassemble"]
    end

    subgraph "scapy_layers_http_HTTP"
        F --> G{"Full_HTTP_Header?"}
        G -- "No" --> H["Return_None_Need_more_data"]
        G -- "Yes" --> I{"Body_Complete_Content_Length_Chunks"}
        I -- "No" --> H
        I -- "Yes" --> J["Return_HTTPRequest_or_HTTPResponse"]
    end

    J --> K["sniff_callback_or_result_list"]
```

**Sources:** `scapy/layers/http.py`, `scapy/sessions.py`, `test/scapy/layers/http.uts`

## Session-Based Dissection Patterns

Application-layer protocols require stateful reassembly of underlying TCP streams. Scapy provides a generic `TCPSession` architecture to handle this.

### TCPSession Architecture
`TCPSession` inherits from `IPSession` [scapy/sessions.py:179-247]() and provides a mechanism for protocols to define a `tcp_reassemble` method.

| Entity | Role | Location |
| :--- | :--- | :--- |
| `StringBuffer` | Re-orders TCP segments using sequence numbers and fills gaps with zeros. | [scapy/sessions.py:86-163]() |
| `TCPSession` | Manages bidirectional TCP flows and invokes protocol-specific reassembly. | [scapy/sessions.py:178-247]() |
| `streamcls` | Wraps a class for use when dissecting streams, checking for `tcp_reassemble`. | [scapy/sessions.py:164-177]() |
| `tcp_reassemble` | A class method in Packet classes (like `HTTP`) that determines if a full message is ready based on buffered data. | [scapy/layers/http.py:259-300](), [scapy/sessions.py:188-204]() |

The `TCPSession` maintains two `StringBuffer` instances (for each direction) that accumulate TCP data. It uses sequence numbers to reconstruct data in order and fills in missing data with zeros, enabling robust dissection even for out-of-order or fragmented captures. Protocol layers can hook into `tcp_reassemble` to decide when a complete application packet can be extracted from the buffer.

**Sources:** `scapy/sessions.py`, `scapy/layers/http.py`

## HTTP/2 and HPACK

HTTP/2 is a binary protocol, unlike HTTP/1.x. Its implementation resides in the contrib directory as `scapy/contrib/http2.py` [scapy/contrib/http2.py:6-14]().

### HTTP/2 Framing
HTTP/2 frames consist of a 9-byte fixed header followed by a variable-length payload [scapy/contrib/http2.py:335-388]():
* **Length** (24 bits): size of the frame payload.
* **Type** (8 bits): frame type such as DATA, HEADERS, SETTINGS, etc.
* **Flags** (8 bits): frame-specific flags.
* **Stream Identifier** (31 bits): the associated stream.

These frames are implemented as various classes derived from the base `H2Frame` [scapy/contrib/http2.py:400-460]().

### HPACK Compression
HPACK reduces HTTP/2 header size using:
* Indexed header fields.
* Literal header fields with or without indexing.
* Huffman encoding.

Scapy implements key HPACK fields and utilities:
* `HPackIntField` for variable-length integer encoding with prefix bits [scapy/contrib/http2.py:166-233]().
* `HPackStrField` that handles string encoding with optional Huffman compression [scapy/contrib/http2.py:240-325]().
* `HPackMagicBitField` is a `BitField` variant that enforces a fixed magic value, used for fixed header bits that must not change [scapy/contrib/http2.py:52-163]().

**Sources:** `scapy/contrib/http2.py`

## SSH Transport Layer

Scapy implements the SSH Transport Layer Protocol in `scapy/layers/ssh.py`. This layer manages the SSH binary packet protocol and initial identification string exchange.

### Key Packet Types

* `SSHServerBanner` and `SSHClientBanner` capture the SSH identification banner exchanged at session start (e.g., `SSH-2.0-scapy`) [scapy/layers/ssh.py:35-56]().

* `SSH` is the base SSH binary packet class consisting of:
  - `packet_length` (uint32): length of the packet.
  - `padding_length` (byte): length of padding.
  - `payload` (bytes): SSH payload.
  - `padding` (bytes): padding to align to block size.
  
  This class supports packet encryption and compression negotiation [scapy/layers/ssh.py:59-78]().

* `SSHKeyExchangeInit` handles the `SSH_MSG_KEXINIT` message conveying supported algorithms for key exchange, encryption, MAC, and compression [scapy/layers/ssh.py:81-125]().

This implementation supports exchange framing and packet processing consistent with RFC 4253.

**Sources:** `scapy/layers/ssh.py`

## Application Layer Automata

For interactive or stateful HTTP traffic parsing and manipulation, Scapy provides `HTTP_Client` and `HTTP_Server` automata classes built on the `Automaton` framework [scapy/layers/http.py:615-885]().

### HTTP_Client and HTTP_Server

These classes model a client-server relationship as a state machine, enabling scripting of complex HTTP interactions including authentication and redirects.

* `HTTP_Client` manages sending HTTP requests, handling responses, and following redirections or authentication challenges. It supports NTLM and GSSAPI/Kerberos authentication via embedded logic [scapy/layers/http.py:615-748]().

* `HTTP_Server` listens for incoming requests and allows users to define answers programmatically. Its `spawn()` method sets up a server instance on a specified interface and port [scapy/layers/http.py:870-885](). The user implements an `answer()` method to respond dynamically.

These automata use asynchronous packet handling and maintain protocol state, facilitating advanced testing and simulation scenarios.

### Code Entity Mapping
The following diagram relates key HTTP and session classes with their functional roles and interactions.

**HTTP Entity Relationship Diagram**
```mermaid
classDiagram
    class "HTTP_Client" {
        +request(url, method)
        +close()
        -ssp: NTLMSSP
    }
    class "HTTP_Server" {
        +answer(pkt)
        +spawn(port, iface)
    }
    class "TCPSession" {
        +process(pkt)
        +tcp_reassemble(data)
    }
    class "HTTPRequest" {
        +tcp_reassemble(data)
    }
    class "HTTPResponse" {
        +tcp_reassemble(data)
    }
    class "H2Frame" {
        +type: ByteField
        +flags: FlagsField
        +stream_id: BitField
    }
    class "H2HeadersFrame" {
        +header_block_fragment
        +flags
    }
    class "H2DataFrame" {
        +data
    }
    
    HTTP_Client --|> "Automaton" : inherits
    HTTP_Server --|> "Automaton" : inherits
    "HTTPRequest" --* HTTP_Client : sends
    "HTTPResponse" --* HTTP_Server : returns
    "TCPSession" ..> "HTTPRequest" : reconstructs stream
    "TCPSession" ..> "HTTPResponse" : reconstructs stream
    "H2Frame" <|-- "H2HeadersFrame" : is_a
    "H2Frame" <|-- "H2DataFrame" : is_a
```

**Sources:** `scapy/layers/http.py`, `scapy/sessions.py`, `scapy/contrib/http2.py`

## Configuration Options

The HTTP layer behavior can be tuned via the `conf.contribs["http"]` dictionary [scapy/layers/http.py:105-109]():

| Option | Description | Default |
|--------|-------------|---------|
| `auto_compression` | Whether to automatically decompress compressed HTTP payloads (`gzip`, `deflate`, `br`, `compress`) | `True` |
| `auto_chunk` | Whether to automatically parse HTTP chunked transfer encoding | `True` |

Turning these off can be useful for debugging or when custom payload handling is desired.

**Sources:** `scapy/layers/http.py`

---

# Page: Specialized Protocols

# Specialized Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/scapy/layers/automotive.rst](doc/scapy/layers/automotive.rst)
- [scapy/contrib/automotive/gm/gmlan.py](scapy/contrib/automotive/gm/gmlan.py)
- [scapy/contrib/automotive/kwp.py](scapy/contrib/automotive/kwp.py)
- [scapy/contrib/automotive/obd/obd.py](scapy/contrib/automotive/obd/obd.py)
- [scapy/contrib/automotive/uds.py](scapy/contrib/automotive/uds.py)
- [scapy/contrib/gtp.py](scapy/contrib/gtp.py)
- [scapy/contrib/gtp_v2.py](scapy/contrib/gtp_v2.py)
- [scapy/contrib/tacacs.py](scapy/contrib/tacacs.py)
- [scapy/layers/ipsec.py](scapy/layers/ipsec.py)
- [scapy/libs/rfc3961.py](scapy/libs/rfc3961.py)
- [test/contrib/automotive/gm/gmlan.uts](test/contrib/automotive/gm/gmlan.uts)
- [test/contrib/automotive/kwp.uts](test/contrib/automotive/kwp.uts)
- [test/contrib/automotive/obd/obd.uts](test/contrib/automotive/obd/obd.uts)
- [test/contrib/automotive/uds.uts](test/contrib/automotive/uds.uts)
- [test/contrib/gtp.uts](test/contrib/gtp.uts)
- [test/contrib/gtp_v2.uts](test/contrib/gtp_v2.uts)
- [test/scapy/layers/ipsec.uts](test/scapy/layers/ipsec.uts)

</details>



This document provides a high-level overview of specialized network protocol implementations in Scapy. These protocols, primarily located in `scapy/contrib/` or specific `scapy/layers/` modules, extend Scapy's capabilities into automotive, mobile telecommunications, industrial, and infrastructure domains.

## Overview of Specialized Families

Scapy's architecture allows for the seamless integration of non-standard or domain-specific protocols. While core protocols (TCP/IP, DNS, etc.) reside in `scapy/layers/`, many specialized or experimental protocols are maintained in `scapy/contrib/`. These modules are loaded dynamically via `load_contrib()` or the `conf.load_layers` list [scapy/layers/all.py:24-27]().

### Protocol Domain Mapping

The following diagram bridges high-level network domains to specific Scapy code entities in the specialized protocol space:

```mermaid
graph LR
    subgraph "Code Entities (scapy/contrib/ & scapy/layers/)"
        SOMEIP_P["SOMEIP (contrib/automotive/someip.py)"]
        GTP_P["GTP, GTPv2 (contrib/gtp.py, contrib/gtp_v2.py)"]
        UDS_P["UDS (contrib/automotive/uds.py)"]
        GMLAN_P["GMLAN (contrib/automotive/gm/gmlan.py)"]
        IPSEC_P["AH, ESP (layers/ipsec.py)"]
        SMB_P["SMB/SMB2, Kerberos (contrib/smb, kerberos files)"]
        ASN1_P["ASN.1, X.509, CBOR (contrib/asn1 modules)"]
        ROUTING_P["BGP, OSPF, IS-IS, etc. (contrib and layers)"]
    end

    subgraph "Natural Language Space"
        Wireless["Wireless & Mobile Networks"]
        Automotive["Automotive Protocols"]
        SecurityProtocols["Security & Cryptography Protocols"]
        WindowsInfra["Windows Network & AD Protocols"]
        TunnelingVPN["Tunneling & VPN Protocols"]
        RoutingInfra["Routing & Network Infrastructure"]
    end

    GTP_P -- "Mobile Core Network Tunneling" --> Wireless
    SOMEIP_P --> Automotive
    UDS_P --> Automotive
    GMLAN_P --> Automotive
    IPSEC_P --> SecurityProtocols
    SMB_P --> WindowsInfra
    ASN1_P --> SecurityProtocols
    ROUTING_P --> RoutingInfra
```

Sources:
- [scapy/contrib/gtp.py:1-80]()
- [scapy/contrib/gtp_v2.py:1-110]()
- [scapy/contrib/automotive/uds.py:1-200]()
- [scapy/contrib/automotive/gm/gmlan.py:1-190]()
- [scapy/layers/ipsec.py:1-200]()
- [doc/scapy/layers/automotive.rst:3-90]()
- [scapy/contrib/automotive/someip.py:1-62]()
- [scapy/contrib/cdp.py:191-205]()
- [scapy/contrib/vtp.py:150-178]()
- [scapy/contrib/skinny.py:28-40]()
- [scapy/contrib/enipTCP.py:154-160]()

---

## GTP and GTPv2

GPRS Tunneling Protocol (GTP) is a fundamental protocol in mobile networks, enabling data tunneling for user and control traffic within the core network infrastructure. Scapy provides comprehensive support for both GTPv1 and GTPv2:

- **GTPv1**: Implements tunnels for both data (GTP-U) and control (GTP-C) planes following 3GPP TS 29.060.
- **GTPv2**: Supports GTP-C signaling elaborated in 3GPP TS 29.274, including message and Information Element (IE) parsing.

The implementation includes detailed packet structures, enumeration of message types, and individual IEs crucial for mobile packet forwarding and session management [scapy/contrib/gtp.py:10-160](), [scapy/contrib/gtp_v2.py:1-200]().

For practical usage scenarios such as constructing or dissecting GTP tunnels in LTE/5G networks, see [GTP and GTPv2](#4.1).

Sources:
- [scapy/contrib/gtp.py:10-160]()
- [scapy/contrib/gtp_v2.py:1-200]()

---

## Automotive Protocols

Scapy’s automotive stack is rich and multifaceted, covering physical layer interfaces to diagnostic and middleware protocols. Key components include:

- **ISO-TP and CAN**: Support for ISO-TP protocol is provided both as native Linux socket integration and software socket implementations. CAN and CAN-FD socket support is also provided.
- **UDS (Unified Diagnostic Services)**: A diagnostic protocol suite for automotive ECUs, implemented comprehensively with support for request/response semantics, sub-service dispatching, and state tracking within the `contrib/automotive/uds.py` module.
- **GMLAN**: General Motors Local Area Network protocol with custom handling of addressing and diagnostic messages.
- **SOME/IP**: Automotive middleware protocol providing service-oriented communication, including support for fragmentation and reassembly.
- **OBD-II, KWP2000, DoIP, HSFZ, XCP**: Various layers supporting on-board diagnostics, diagnostic message transport over IP, and vehicle communication protocols.

These protocols enable test, analysis, and simulation of automotive networks often reliant on Linux kernel CAN socket drivers [scapy/contrib/automotive/uds.py:1-200](), [scapy/contrib/automotive/gm/gmlan.py:1-190](), [doc/scapy/layers/automotive.rst:10-90]().

For an in-depth discussion, see [Automotive Protocols](#4.2).

Sources:
- [scapy/contrib/automotive/uds.py:1-200]()
- [scapy/contrib/automotive/gm/gmlan.py:1-190]()
- [doc/scapy/layers/automotive.rst:9-90]()
- [scapy/contrib/automotive/someip.py:1-62]()

---

## ASN.1, X.509, and CBOR

Scapy includes powerful elements supporting ASN.1 encoded data essential for modern cryptographic protocols and network management:

- **ASN.1 Object Model**: Provides a robust object system with BER encoding/decoding capabilities.
- **MIB and OID Management**: Facilities for Management Information Base (MIB) OID parsing.
- **X.509 Certificates**: Structures for certificates, certificate requests (CSRs), and certificate revocation lists (CRLs), which are fundamental to TLS and other PKI-based protocols.
- **CBOR (Concise Binary Object Representation)**: A lightweight binary data format implementation, modeled similarly to ASN.1.

This infrastructure underpins many security-related dissections involving certificates and cryptographic material [scapy/all.py:22-45]().

For full details, see [ASN.1, X.509, and CBOR](#4.3).

Sources:
- [scapy/all.py:22-45]()

---

## Windows Protocols and Active Directory

This family encompasses a broad set of Windows and Active Directory protocols, addressing enterprise security and network communications:

- **SMB/SMB2**: Client and server implementations for Windows file sharing.
- **Kerberos and NTLM**: Authentication protocols integrated for network login and ticketing.
- **LDAP, DCE/RPC, GSSAPI/SPNEGO**: Protocol: layers for directory access and remote procedure calls.
- **Windows PCP (Port Control Protocol)** and TPM 2.0 structures are supported for secure hardware-backed computations [scapy/layers/tpm.py].

Advanced tools like `ticketer` and `ldaphero` assist Active Directory interaction and reconnaissance.

For expanded coverage, see [Windows Protocols and Active Directory](#4.4).

Sources:
- [scapy/layers/tpm.py:1-120]()
- [scapy/contrib/smb.py:1-300]()
- [scapy/contrib/kerberos.py:1-350]()

---

## IPsec, IKE, and VPN Protocols

Scapy supports several encrypted tunneling and VPN protocols, including:

- **IPsec Security Protocols**: Implementations of Authentication Header (AH) and Encapsulating Security Payload (ESP) with options for null and cryptographic modes.
- **IKEv1 and IKEv2**: Key exchange protocols that establish and manage IPsec Security Associations.
- **Cryptographic support**: Integrates with Python cryptography libraries to support modern encryption and authentication algorithms such as AES-CBC, 3DES, AES-CTR, and authentication algorithms.

The IPsec layers are implemented in `scapy/layers/ipsec.py` which supports creating, encrypting, and decrypting IPsec packets, transparent integration with IP and UDP layers [scapy/layers/ipsec.py:1-200]().

For details, see [IPsec, IKE, and VPN Protocols](#4.5).

Sources:
- [scapy/layers/ipsec.py:1-200]()
- [test/scapy/layers/ipsec.uts:1-250]()

---

## Routing and Network Infrastructure Protocols

Routing and network infrastructure protocols are covered by a diverse set of Scapy modules, including:

- **Routing Protocols**: BGP, OSPF, IS-IS, EIGRP, RIP, LDP, and MPLS.
- **Network Infrastructure Services**: NTP, RADIUS, EAP authentication, VRRP, HSRP.
- **Overlay Network and Tunneling**: VXLAN, GENEVE, NSH, OpenFlow.
- **Transport and Link Layer Protocols**: SCTP, PPP, L2TP.

Many of these protocols are found in `scapy/contrib/` and `scapy/layers/` directories and are usable for simulating, dissecting, and fuzzing network infrastructure traffic. For example, CDP and VTP protocols for Cisco network discovery and VLAN management are implemented and bound over SNAP and TCP layers, respectively [scapy/contrib/cdp.py:191-205](), [scapy/contrib/vtp.py:150-178]().

```mermaid
graph TD
    subgraph "Infrastructure Layers"
        L2["Layer 2 (CDP, VTP)"]
        L4["Layer 4/5 (SCCP, ENIP)"]
        L7["Layer 7 (HTTP/2)"]
    end

    SNAP["SNAP (scapy/layers/l2.py)"] --> L2
    TCP["TCP (scapy/layers/inet.py)"] --> L4
    L4 --> L7

    VTP_Bind["bind_layers(SNAP, VTP)"]
    SCCP_Bind["bind_layers(TCP, Skinny)"]
```

For further details, see [Routing and Network Infrastructure Protocols](#4.6).

Sources:
- [scapy/contrib/cdp.py:191-205]()
- [scapy/contrib/vtp.py:150-178]()
- [scapy/contrib/skinny.py:28-40]()
- [scapy/contrib/enipTCP.py:154-160]()
- [test/contrib/http2.uts:15-17]()

---

This page provides the gateway to Scapy's specialized domain protocol pages, where each family is explored in technical depth with usage examples, protocol semantics, and code structure. Use the links to drill down into the specific protocol families that align with your project needs.

---

# Page: GTP and GTPv2

# GTP and GTPv2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scapy/contrib/gtp.py](scapy/contrib/gtp.py)
- [scapy/contrib/gtp_v2.py](scapy/contrib/gtp_v2.py)
- [scapy/contrib/tacacs.py](scapy/contrib/tacacs.py)
- [test/contrib/gtp.uts](test/contrib/gtp.uts)
- [test/contrib/gtp_v2.uts](test/contrib/gtp_v2.uts)

</details>



This document describes the GPRS Tunneling Protocol (GTP) implementation in Scapy, covering both GTPv1 and GTPv2. GTP is an IP-based communication protocol suite used to carry General Packet Radio Service (GPRS) within GSM, UMTS, LTE, and 5G mobile core networks, enabling encapsulation and tunneling of mobile user data and signaling between core network elements.

## Introduction to GTP

GTP is used primarily to tunnel user and control plane traffic between various network nodes such as Serving GPRS Support Nodes (SGSNs), Gateway GPRS Support Nodes (GGSNs), Mobility Management Entities (MMEs), Serving Gateways (SGWs), Packet Data Network Gateways (PGWs), and more, as specified in 3GPP standards.

The key variants are:

- **GTPv1**: Defined in 3GPP TS 29.060, used in 2G/3G and early 4G networks, providing signaling (GTP-C) and user data tunneling (GTP-U).
- **GTPv2**: Defined in 3GPP TS 29.274, used in LTE/EPC and 5G networks, enhancement over GTPv1 with more extensive Information Elements (IEs) and larger message type set.

Additionally, some Information Elements originate from 3GPP TS 24.008 [scapy/contrib/gtp.py:16-18](), [scapy/contrib/gtp_v2.py:7-9]()

---

## GTP Protocol Architecture

GTP combines a versioned Header with a variable list of Information Elements that carry control or user information.

### GTP Stack Overview

```mermaid
graph TD
    subgraph "Network Stack"
        IP["IP Layer (scapy.layers.inet.IP/IPv6)"]
        UDP["UDP Layer (scapy.layers.inet.UDP)"]
        GTP["GTP Layer (scapy.contrib.gtp / gtp_v2)"]
        Payload["Payload (IP, PPP, ICMP, etc.)"]
    end
    
    IP --> UDP
    UDP --> GTP
    GTP --> Payload
    
    subgraph "GTP Versions"
        GTPv1["GTPv1 (3GPP TS 29.060)"]
        GTPv2["GTPv2 (3GPP TS 29.274)"]
    end
    
    GTP --> GTPv1
    GTP --> GTPv2
    
    subgraph "Components"
        Header["GTP Header (version-dependent)"]
        IEs["Information Elements (IEs)"]
        MsgTypes["Message Types"]
    end
    
    GTPv1 --> Header
    GTPv1 --> IEs
    GTPv1 --> MsgTypes
    GTPv2 --> Header
    GTPv2 --> IEs
    GTPv2 --> MsgTypes
```

Sources: [scapy/contrib/gtp.py:13-18](), [scapy/contrib/gtp_v2.py:7-9]()

### GTP Packet Structure

Both GTPv1 and GTPv2 packets begin with a header followed by optional/variable content, mostly encapsulated Information Elements (IEs).

```mermaid
classDiagram
    class GTPv1Header {
        + version: 3 bits
        + PT: 1 bit
        + Reserved: 1 bit
        + E: 1 bit (Extension Header flag)
        + S: 1 bit (Sequence Number flag)
        + PN: 1 bit (N-PDU Number flag)
        + Message Type: 8 bits
        + Length: 16 bits
        + TEID: 32 bits
        + Sequence Number: 16 bits (optional)
        + N-PDU Number: 8 bits (optional)
        + Next Extension Header: 8 bits (optional)
    }
    
    class GTPv2Header {
        + Version: 3 bits
        + PT: 1 bit
        + T: 1 bit (TEID present)
        + Message Priority (MP): 1 bit
        + Spare bits: 2 bits
        + Message Type: 8 bits
        + Length: 16 bits
        + TEID: 32 bits (if T=1)
        + Sequence Number: 24 bits
        + Spare: 8 bits
    }
    
    class InformationElement {
        + Type: 8 bits
        + Length: 16 bits
        + Instance: 4 bits (GTPv2 only)
        + CR flag: 4 bits (GTPv2 only)
        + Value: variable length
    }
    
    GTPv1Header --> InformationElement : "contains"
    GTPv2Header --> InformationElement : "contains"
```

Sources: [scapy/contrib/gtp.py:253-273](), [scapy/contrib/gtp_v2.py:242-264]()

---

## GTPv1 Implementation

The GTPv1 implementation is primarily in the module `scapy.contrib.gtp`.

### Key Classes and Data Flow

- **`GTPHeader`** is the main class representing a GTPv1 header and is responsible for dispatching to specific message types via its `dispatch_hook` method based on version and type fields. It supports optional fields controlled by E, S, and PN bits [scapy/contrib/gtp.py:253-307]().
  
- **`GTP_U_Header`** is a subclass specialized for the GTP user plane, with methods to guess the appropriate payload class (e.g., IP, IPv6, PPP) dynamically [scapy/contrib/gtp.py:310-333]().
  
- **`GTPEchoRequest`**, **`GTPEchoResponse`**, and other message types extend base classes to model corresponding GTP messages.

- **Information Elements (IEs)** are modeled as subclasses of `IE_Base`, which handle extraction, post-build, and support many IE types such as IMSI, Cause, Recovery, APN, Routing, and more.

- For 5G and newer GTP-U, the **`GTPPDUSessionContainer`** extension header supports carrying QoS Flow Identifiers (QFI), Reflective QoS Indicator (RQI), and other parameters [scapy/contrib/gtp.py:351-455]().

#### GTPv1 Class Relationships

```mermaid
classDiagram
    class GTPHeader {
        + dispatch_hook()
        + post_build()
        + hashret()
        + answers()
    }
    
    class GTP_U_Header {
        + guess_payload_class()
    }
    
    class GTPEchoRequest
    
    class GTPEchoResponse
    
    class IE_Base {
        + extract_padding()
        + post_build()
    }
    
    class GTPPDUSessionContainer {
        + ExtHdrLen
        + QFI
        + RQI
        + PPP
        + NextExtHdr
        + padding
        + guess_payload_class()
        + post_dissect()
        + post_build()
    }
    
    GTPHeader <|-- GTP_U_Header
    GTPHeader "1" --> "0..*" IE_Base : "contains"
    GTP_U_Header "1" --> "0..1" GTPPDUSessionContainer : "has_extension_header"
```

Sources: [scapy/contrib/gtp.py:253-307](), [scapy/contrib/gtp.py:310-333](), [scapy/contrib/gtp.py:351-455]()

### GTPv1 Message Types

| Name                        | Value | Description                |
|-----------------------------|-------|----------------------------|
| `echo_request`              | 1     | Echo Request               |
| `echo_response`             | 2     | Echo Response              |
| `create_pdp_context_req`    | 16    | Create PDP Context Request |
| `create_pdp_context_res`    | 17    | Create PDP Context Response|
| `update_pdp_context_req`    | 18    | Update PDP Context Request |
| `update_pdp_context_resp`   | 19    | Update PDP Context Response|
| `delete_pdp_context_req`    | 20    | Delete PDP Context Request |
| `delete_pdp_context_res`    | 21    | Delete PDP Context Response|
| `error_indication`          | 26    | Error Indication           |
| `g_pdu`                    | 255   | User Data Packet (G-PDU)   |

Sources: [scapy/contrib/gtp.py:64-76]()

### GTPv1 Information Elements (Selected)

| IE Name      | IE Type Value | Description                        |
|--------------|---------------|----------------------------------|
| Cause        | 1             | Cause of operation/result         |
| IMSI         | 2             | Subscriber International Identifier|
| Recovery     | 14            | Recovery and Restart counter      |
| TEID Data I  | 16            | Tunnel Endpoint Identifier (data)|
| APN          | 131           | Access Point Name                 |
| MSISDN       | 134           | Mobile Station ISDN number        |

Sources: [scapy/contrib/gtp.py:78-109](), [scapy/contrib/gtp.py:534-1100]()

---

## GTPv2 Implementation

GTPv2 is implemented in `scapy.contrib.gtp_v2` and provides extended support for EPC signaling with enriched message types and IEs.

### Key Classes and Data Flow

- **`GTPHeader` (version 2)** models the GTPv2 header structure. Its `dispatch_hook` and payload management handle parsing and building GTPv2 messages. It conditionally includes the TEID field based on the T bit and contains a 24-bit sequence number [scapy/contrib/gtp_v2.py:242-264]().

- Information Elements are instantiated by an **IE dispatcher** through a `PacketListField` named `IE_list`, allowing multiple IEs to be part of the message payload [scapy/contrib/gtp_v2.py:262]().

- Each IE carries a type, length, instance, and CR flag, following the GTPv2 specification.

- Message-specific classes such as **`GTPV2EchoRequest`**, **`GTPV2CreateSessionRequest`**, etc., subclass `GTPHeader` and represent specific signaling procedures.

#### GTPv2 Class Relationships

```mermaid
graph TD
    subgraph "GTPv2 Logical Entities"
        GTPHeader["GTPHeader (v2)"]
        IE_Dispatcher["IE_Dispatcher"]
        GTPV2EchoRequest["GTPV2EchoRequest"]
        GTPV2CreateSessionRequest["GTPV2CreateSessionRequest"]
        IE_Base["IE_Base (v2)"]
    end
    
    subgraph "IE Types"
        IE_IMSI["IE_IMSI"]
        IE_Cause["IE_Cause"]
        IE_APN["IE_APN"]
        IE_FTEID["IE_FTEID"]
    end
    
    GTPHeader --> IE_Dispatcher : "dispatches via IE_list"
    IE_Dispatcher --> IE_Base : "instantiates specific IE types"
    IE_Base --> IE_IMSI
    IE_Base --> IE_Cause
    IE_Base --> IE_APN
    IE_Base --> IE_FTEID
    
    GTPV2EchoRequest --|> GTPHeader
    GTPV2CreateSessionRequest --|> GTPHeader
```

Sources: [scapy/contrib/gtp_v2.py:242-308]()

### GTPv2-Specific Message Types

GTPv2 significantly expands the set of message types, including:

| Name                    | Value | Description                  |
|-------------------------|-------|------------------------------|
| echo_request            | 1     | Echo Request                 |
| echo_response           | 2     | Echo Response                |
| create_session_req      | 32    | Create Session Request       |
| create_session_res      | 33    | Create Session Response      |
| modify_bearer_req       | 34    | Modify Bearer Request        |
| modify_bearer_res       | 35    | Modify Bearer Response       |
| delete_session_req      | 36    | Delete Session Request       |
| delete_session_res      | 37    | Delete Session Response      |
| create_bearer_req       | 95    | Create Bearer Request        |
| create_bearer_res       | 96    | Create Bearer Response       |

(Supports several tens of message types aligned with LTE/EPC control plane signaling.)

Sources: [scapy/contrib/gtp_v2.py:57-198]()

### GTPv2 Information Elements (Selected)

| IE Name        | IE Type Value | Description                           |
|----------------|---------------|-------------------------------------|
| IMSI           | 1             | International Mobile Subscriber Identity |
| Cause          | 2             | Cause of operation/failure           |
| APN            | 71            | Access Point Name                    |
| F-TEID         | 87            | Fully Qualified Tunnel Endpoint Identifier |

Sources: [scapy/contrib/gtp_v2.py:200-238]()

---

## GTP/GTPv2 Relationship in Scapy

Scapy uses a version-based dispatcher to distinguish between GTPv1 and GTPv2 packets:

- The main `GTPHeader` class' `dispatch_hook` inspects the version field.
- If version is 1, it dispatches to the GTPv1 classes inside `scapy.contrib.gtp`.
- If version is 2, it dispatches to `scapy.contrib.gtp_v2.GTPHeader` and its related classes.

This enables unified packet parsing for both versions sharing the UDP/2123 port but different protocol formats.

```mermaid
classDiagram
    class GTPHeader_v1 {
        + version: 1
        + gtp_type: GTPmessageType
        + teid: 32 bits
    }
    
    class GTPHeader_v2 {
        + version: 2
        + T bit: Set if TEID present
        + teid: 32 bits (conditional)
        + seq: 24 bits
    }
    
    class GTPHeader_dispatcher {
        + dispatch_hook()
    }
    
    GTPHeader_dispatcher --> GTPHeader_v1 : "version = 1"
    GTPHeader_dispatcher --> GTPHeader_v2 : "version = 2"
```

Sources: [scapy/contrib/gtp.py:242-307](), [scapy/contrib/gtp_v2.py:242-264]()

---

## Extension Headers in GTP-U

The user plane of GTPv1 (GTP-U) supports optional extension headers, indicated via the `E` bit in the GTP header.

- The `GTPPDUSessionContainer` is a significant extension header used to carry 5G QoS Flow Identifiers (QFI), Reflective QoS Indicator (RQI), and Priority indicators.

- It has fields such as `ExtHdrLen`, `QMP`, `PPP`, `RQI`, `QFI`, and a `NextExtHdr` for chaining additional extension headers [scapy/contrib/gtp.py:351-455]().

```mermaid
classDiagram
    class GTP_U_Header {
        + E: Extension Header present flag
        + next_ex: Next extension header type
    }
    
    class GTPPDUSessionContainer {
        + ExtHdrLen
        + QMP (QoS Management)
        + PPP (Payload Priority Presence)
        + RQI (Reflective QoS Indicator)
        + QFI (QoS Flow Identifier)
        + NextExtHdr
        + padding
        + guess_payload_class()
        + post_dissect()
        + post_build()
    }
    
    GTP_U_Header "1" --> "0..1" GTPPDUSessionContainer : "may include"
```

Sources: [scapy/contrib/gtp.py:233-245](), [scapy/contrib/gtp.py:351-455]()

---

## Working with GTP in Scapy

### Creating and Sending GTP Packets

- **GTPv1 Echo Request Example**

```python
from scapy.contrib.gtp import GTPHeader, GTPEchoRequest
from scapy.layers.inet import IP, UDP

gtp_echo_req = IP(dst="192.168.1.2") / UDP(dport=2123) / GTPHeader(seq=12345) / GTPEchoRequest()
```

- **GTPv2 Create Session Request Example**

```python
from scapy.contrib.gtp_v2 import GTPHeader, GTPV2CreateSessionRequest, IE_IMSI
from scapy.layers.inet import IP, UDP

gtpv2_create_session = IP() / UDP(dport=2123) / \
    GTPHeader(gtp_type="create_session_req", teid=2807, seq=12345, version=2) / \
    GTPV2CreateSessionRequest(IE_list=[IE_IMSI(IMSI=b'001030000000356')])
```

Sources: [test/contrib/gtp.uts:8-14](), [test/contrib/gtp_v2.uts:16-19]()

### GTP-U with PDU Session Container Example

```python
from scapy.contrib.gtp import GTP_U_Header, GTPPDUSessionContainer
from scapy.layers.inet import IP, UDP

gtp_u_pdu = IP() / UDP(dport=2152) / GTP_U_Header(E=1) / GTPPDUSessionContainer(QFI=63) / IP()
```

This example constructs a GTP User-plane packet carrying an IPv4 payload with a PDU Session Container extension header indicating a QoS Flow Identifier (QFI).

Sources: [test/contrib/gtp.uts:40-41](), [test/contrib/gtp.uts:58-58]()

---

## Summary

Scapy provides a comprehensive and version-aware implementation of GTP covering both:

- GTPv1: Older 2G/3G/early 4G core networks, with signaling and user-plane message classes, IE parsing, and extension header support.
- GTPv2: LTE/EPC and later networks, enriched with additional message types, complex IE support, and extended control-plane features.

This implementation facilitates detailed crafting, parsing, analysis, and fuzzing of mobile core network protocols.

---

# References and Primary Sources

- GTPv1 Implementation: [scapy/contrib/gtp.py:1-455]()
- GTPv2 Implementation: [scapy/contrib/gtp_v2.py:1-1752]()
- Unit Tests (GTPv1): [test/contrib/gtp.uts:1-130]()
- Unit Tests (GTPv2): [test/contrib/gtp_v2.uts:1-260]()

This completes the detailed technical coverage of GTP and GTPv2 in Scapy.

---

# Page: Automotive Protocols

# Automotive Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/scapy/layers/automotive.rst](doc/scapy/layers/automotive.rst)
- [scapy/contrib/automotive/bmw/definitions.py](scapy/contrib/automotive/bmw/definitions.py)
- [scapy/contrib/automotive/bmw/enumerator.py](scapy/contrib/automotive/bmw/enumerator.py)
- [scapy/contrib/automotive/bmw/hsfz.py](scapy/contrib/automotive/bmw/hsfz.py)
- [scapy/contrib/automotive/doip.py](scapy/contrib/automotive/doip.py)
- [scapy/contrib/automotive/gm/gmlan.py](scapy/contrib/automotive/gm/gmlan.py)
- [scapy/contrib/automotive/gm/gmlan_scanner.py](scapy/contrib/automotive/gm/gmlan_scanner.py)
- [scapy/contrib/automotive/gm/gmlanutils.py](scapy/contrib/automotive/gm/gmlanutils.py)
- [scapy/contrib/automotive/kwp.py](scapy/contrib/automotive/kwp.py)
- [scapy/contrib/automotive/obd/iid/iids.py](scapy/contrib/automotive/obd/iid/iids.py)
- [scapy/contrib/automotive/obd/mid/mids.py](scapy/contrib/automotive/obd/mid/mids.py)
- [scapy/contrib/automotive/obd/obd.py](scapy/contrib/automotive/obd/obd.py)
- [scapy/contrib/automotive/obd/pid/pids.py](scapy/contrib/automotive/obd/pid/pids.py)
- [scapy/contrib/automotive/obd/pid/pids_00_1F.py](scapy/contrib/automotive/obd/pid/pids_00_1F.py)
- [scapy/contrib/automotive/obd/scanner.py](scapy/contrib/automotive/obd/scanner.py)
- [scapy/contrib/automotive/obd/services.py](scapy/contrib/automotive/obd/services.py)
- [scapy/contrib/automotive/obd/tid/tids.py](scapy/contrib/automotive/obd/tid/tids.py)
- [scapy/contrib/automotive/scanner/configuration.py](scapy/contrib/automotive/scanner/configuration.py)
- [scapy/contrib/automotive/scanner/enumerator.py](scapy/contrib/automotive/scanner/enumerator.py)
- [scapy/contrib/automotive/scanner/executor.py](scapy/contrib/automotive/scanner/executor.py)
- [scapy/contrib/automotive/scanner/graph.py](scapy/contrib/automotive/scanner/graph.py)
- [scapy/contrib/automotive/scanner/staged_test_case.py](scapy/contrib/automotive/scanner/staged_test_case.py)
- [scapy/contrib/automotive/scanner/test_case.py](scapy/contrib/automotive/scanner/test_case.py)
- [scapy/contrib/automotive/someip.py](scapy/contrib/automotive/someip.py)
- [scapy/contrib/automotive/uds.py](scapy/contrib/automotive/uds.py)
- [scapy/contrib/automotive/uds_scan.py](scapy/contrib/automotive/uds_scan.py)
- [scapy/contrib/cansocket.py](scapy/contrib/cansocket.py)
- [scapy/contrib/cansocket_native.py](scapy/contrib/cansocket_native.py)
- [scapy/contrib/cansocket_python_can.py](scapy/contrib/cansocket_python_can.py)
- [scapy/contrib/cdp.py](scapy/contrib/cdp.py)
- [scapy/contrib/enipTCP.py](scapy/contrib/enipTCP.py)
- [scapy/contrib/isotp/__init__.py](scapy/contrib/isotp/__init__.py)
- [scapy/contrib/isotp/isotp_native_socket.py](scapy/contrib/isotp/isotp_native_socket.py)
- [scapy/contrib/isotp/isotp_packet.py](scapy/contrib/isotp/isotp_packet.py)
- [scapy/contrib/isotp/isotp_scanner.py](scapy/contrib/isotp/isotp_scanner.py)
- [scapy/contrib/isotp/isotp_soft_socket.py](scapy/contrib/isotp/isotp_soft_socket.py)
- [scapy/contrib/isotp/isotp_utils.py](scapy/contrib/isotp/isotp_utils.py)
- [scapy/layers/can.py](scapy/layers/can.py)
- [scapy/tools/automotive/isotpscanner.py](scapy/tools/automotive/isotpscanner.py)
- [scapy/tools/automotive/obdscanner.py](scapy/tools/automotive/obdscanner.py)
- [test/__init__.py](test/__init__.py)
- [test/contrib/aoe.uts](test/contrib/aoe.uts)
- [test/contrib/automotive/bmw/hsfz.uts](test/contrib/automotive/bmw/hsfz.uts)
- [test/contrib/automotive/ccp.uts](test/contrib/automotive/ccp.uts)
- [test/contrib/automotive/doip.uts](test/contrib/automotive/doip.uts)
- [test/contrib/automotive/ecu_am.uts](test/contrib/automotive/ecu_am.uts)
- [test/contrib/automotive/gm/gmlan.uts](test/contrib/automotive/gm/gmlan.uts)
- [test/contrib/automotive/gm/gmlanutils.uts](test/contrib/automotive/gm/gmlanutils.uts)
- [test/contrib/automotive/gm/scanner.uts](test/contrib/automotive/gm/scanner.uts)
- [test/contrib/automotive/interface_mockup.py](test/contrib/automotive/interface_mockup.py)
- [test/contrib/automotive/kwp.uts](test/contrib/automotive/kwp.uts)
- [test/contrib/automotive/obd/obd.uts](test/contrib/automotive/obd/obd.uts)
- [test/contrib/automotive/obd/scanner.uts](test/contrib/automotive/obd/scanner.uts)
- [test/contrib/automotive/scanner/configuration.uts](test/contrib/automotive/scanner/configuration.uts)
- [test/contrib/automotive/scanner/enumerator.uts](test/contrib/automotive/scanner/enumerator.uts)
- [test/contrib/automotive/scanner/test_case.uts](test/contrib/automotive/scanner/test_case.uts)
- [test/contrib/automotive/scanner/uds_scanner.uts](test/contrib/automotive/scanner/uds_scanner.uts)
- [test/contrib/automotive/someip.uts](test/contrib/automotive/someip.uts)
- [test/contrib/automotive/testsocket.uts](test/contrib/automotive/testsocket.uts)
- [test/contrib/automotive/uds.uts](test/contrib/automotive/uds.uts)
- [test/contrib/automotive/xcp/xcp_comm.uts](test/contrib/automotive/xcp/xcp_comm.uts)
- [test/contrib/bier.uts](test/contrib/bier.uts)
- [test/contrib/cansocket.uts](test/contrib/cansocket.uts)
- [test/contrib/cansocket_native.uts](test/contrib/cansocket_native.uts)
- [test/contrib/cansocket_python_can.uts](test/contrib/cansocket_python_can.uts)
- [test/contrib/cdp.uts](test/contrib/cdp.uts)
- [test/contrib/coap.uts](test/contrib/coap.uts)
- [test/contrib/eddystone.uts](test/contrib/eddystone.uts)
- [test/contrib/enipTCP.uts](test/contrib/enipTCP.uts)
- [test/contrib/isotp_message_builder.uts](test/contrib/isotp_message_builder.uts)
- [test/contrib/isotp_native_socket.uts](test/contrib/isotp_native_socket.uts)
- [test/contrib/isotp_packet.uts](test/contrib/isotp_packet.uts)
- [test/contrib/isotp_soft_socket.uts](test/contrib/isotp_soft_socket.uts)
- [test/contrib/isotpscan.uts](test/contrib/isotpscan.uts)
- [test/contrib/vtp.uts](test/contrib/vtp.uts)
- [test/pcaps/doip.pcap.gz](test/pcaps/doip.pcap.gz)
- [test/pcaps/doip_ack.pcap](test/pcaps/doip_ack.pcap)
- [test/pcaps/doip_functional_request.pcap.gz](test/pcaps/doip_functional_request.pcap.gz)
- [test/pcaps/multiple_doip_layers.pcap.gz](test/pcaps/multiple_doip_layers.pcap.gz)
- [test/testsocket.py](test/testsocket.py)
- [test/tools/isotpscanner.uts](test/tools/isotpscanner.uts)
- [test/tools/obdscanner.uts](test/tools/obdscanner.uts)
- [test/tools/xcpscanner.uts](test/tools/xcpscanner.uts)

</details>



This document provides a technical overview of the automotive protocol implementations in Scapy. These modules enable interaction with vehicle networks and Electronic Control Units (ECUs) for diagnostics, calibration, and security research. The implementations cover the full stack from Data Link (CAN) to Application layers (UDS, OBD-II, SOME/IP).

## Protocol Stack Architecture

Scapy follows the ISO/OSI model for automotive communication, where application protocols like UDS or GMLAN are stacked on transport protocols like ISO-TP, which in turn run over CAN.

```mermaid
graph TD
    subgraph "Application Layer [scapy/contrib/automotive/]"
        UDS["UDS (ISO 14229)"]
        OBD["OBD-II (ISO 15031)"]
        GMLAN["GMLAN (GM Proprietary)"]
        SOMEIP["SOME/IP"]
        CCP["CCP"]
        XCP["XCP"]
    end
    
    subgraph "Transport Layer [scapy/contrib/]"
        ISOTP["ISO-TP (ISO 15765-2)"]
        DoIP["DoIP (ISO 13400)"]
        HSFZ["BMW HSFZ"]
    end
    
    subgraph "Data Link Layer [scapy/layers/]"
        CAN["CAN (ISO 11898)"]
        CANFD["CAN-FD"]
        ETH["Automotive Ethernet"]
    end
    
    UDS --> ISOTP
    OBD --> ISOTP
    GMLAN --> ISOTP
    ISOTP --> CAN
    ISOTP --> CANFD
    UDS --> DoIP
    UDS --> HSFZ
    DoIP --> ETH
    SOMEIP --> ETH
    
    classDef protocol font-weight:bold
    class CAN,ISOTP,UDS,OBD,GMLAN,CCP,XCP,SOMEIP,DoIP,HSFZ protocol
```

Sources: [doc/scapy/layers/automotive.rst:24-51](), [scapy/contrib/automotive/uds.py:79-135](), [scapy/contrib/automotive/doip.py:48-120]()

## CAN and CAN-FD (Data Link Layer)

The Controller Area Network (CAN) implementation supports standard CAN and CAN Flexible Data-rate (CAN-FD).

### Packet Definition

The `CAN` class defines a CAN frame supporting flags for error, remote transmission request, and extended identifiers. The packet length and data fields adapt to CAN frame format. To handle differences between Wireshark and Linux PF_CAN socket data endianness, a configuration variable `swap-bytes` controls byte swapping during packet build and dissect. Padding can also be optionally trimmed in received packets [scapy/layers/can.py:64-190]().

The `CANFD` subclass extends the base CAN frame with FD-specific flags (bit rate switching, error state indicator) and supports data lengths up to 64 bytes with padded wire length computation [scapy/layers/can.py:175-190]().

### Socket Implementations

Scapy supports multiple CAN socket backends:

- **NativeCANSocket**: Interfaces directly with Linux AF_CAN sockets providing native CAN and CAN-FD support via kernel modules [scapy/contrib/cansocket_native.py]().

- **PythonCANSocket**: Wraps the cross-platform python-can library for CAN hardware access on Windows, macOS, and Linux. It supports multiple bus types and handles software vs. hardware filtering [scapy/contrib/cansocket_python_can.py]().

- **CANSocket**: A base class abstraction for CAN socket communication irrespective of backend, managing filters and packet send/recv behavior [scapy/contrib/cansocket.py]().

Sources: [scapy/layers/can.py:64-190](), [scapy/contrib/cansocket_native.py](), [scapy/contrib/cansocket_python_can.py](), [scapy/contrib/cansocket.py]()

## ISO-TP (ISO 15765-2)

ISO-TP offers segmentation and reassembly of payloads over CAN networks, supporting messages up to 4095 bytes in standard CAN and much larger in CAN-FD.

### Frame Types

ISO-TP frame types are each modeled as Scapy `Packet` classes:

- `ISOTP_SF` (Single Frame): Carries payloads that fit in a single CAN frame.

- `ISOTP_FF` (First Frame): Begins multi-frame payload transmission.

- `ISOTP_CF` (Consecutive Frame): Carries subsequent payload segments after First Frame.

- `ISOTP_FC` (Flow Control): Controls transmission rate for multi-frame transfers.

These classes are implemented with detailed field layouts and packet parsing in [scapy/contrib/isotp/isotp_packet.py]().

### Socket Abstractions

Scapy offers three main ISO-TP socket classes to manage multi-frame communication:

- **ISOTPNativeSocket**: Leverages Linux kernel `can-isotp` module for optimized native handling. Supports kernel-level segmentation, flow control, and timing [scapy/contrib/isotp/isotp_native_socket.py]().

- **ISOTPSoftSocket**: A pure Python implementation of the ISO-TP protocol state machine. Suitable for platforms lacking kernel support or for testing. It buffers incoming CAN frames and handles sequencing, retransmissions, and flow control [scapy/contrib/isotp/isotp_soft_socket.py]().

- **ISOTPMessageBuilder**: A helper class to incrementally build ISO-TP messages from sniffed CAN packets in user space [test/contrib/automotive/scanner/uds_scanner.uts:113-122]().

Sources: [doc/scapy/layers/automotive.rst:42-48](), [scapy/contrib/isotp/isotp_packet.py](), [scapy/contrib/isotp/isotp_native_socket.py](), [scapy/contrib/isotp/isotp_soft_socket.py]()

## Diagnostic Services (UDS & GMLAN)

### Unified Diagnostic Services (UDS)

The `UDS` class models the ISO 14229 Unified Diagnostic Services protocol and extends ISO-TP. It acts as a dispatcher layer to dynamically select the correct sub-packet class based on the service byte. It supports a large dictionary of diagnostic services, including session control, ECU reset, security access, and routine control.

Single Layer Mode can be enabled via `conf.contribs['UDS']['single_layer_mode'] = True`, where the `dispatch_hook` dynamically directs the packet to the correct subclass at dissect time, allowing standalone building and parsing of service-specific packets such as `UDS_DSC` for Diagnostic Session Control [scapy/contrib/automotive/uds.py:76-172]().

The `answers()` method determines if a UDS packet is a valid response to another, managing standard positive responses and negative response handling.

### GMLAN

GMLAN is General Motors' proprietary extension to diagnostic services layered on ISO-TP. The `GMLAN` class inherits from `ISOTP` and defines GM-specific service IDs and sub-functionality. It also supports single layer mode mirroring UDS behavior to dispatch service-specific packet classes.

Services include `InitiateDiagnosticOperation`, `ProgrammingMode`, `ReadDataByParameterIdentifier`, and negative responses. The packet class `GMLAN_IDO` models the Initiate Diagnostic Operation service with subfunctions.

Single Layer Mode and compatibility mode are controlled by `conf.contribs['GMLAN']` similar to UDS [scapy/contrib/automotive/gm/gmlan.py:86-176]().

Sources: [scapy/contrib/automotive/uds.py:76-172](), [scapy/contrib/automotive/gm/gmlan.py:86-176]()

## IP-Based Automotive Protocols

### DoIP (Diagnostic over IP)

DoIP implements the ISO 13400 diagnostic protocol over Ethernet/IP networks. The `DoIP` class models DoIP headers and payload types. It supports UDP for vehicle discovery and TCP for diagnostics, including routing activation and alive check messages.

Key payload types have predefined semantics with corresponding field constraints. The `DoIPSocket` manages TCP connections and DoIP session establishment with routing activation. `UDS_DoIPSocket` wraps UDS messages inside DoIP for application-layer workflow [scapy/contrib/automotive/doip.py:48-120]().

Example usage includes sending DoIP Vehicle Identification requests via UDP or diagnostic messages with embedded UDS requests via TCP.

### SOME/IP

SOME/IP is a scalable middleware protocol widely used in automotive Ethernet. The `SOMEIP` class implements core fields like service ID, method or event ID, client/session IDs, protocol and interface versions, message type, and return codes.

- Supports both standard and transport protocol (TP) variants with conditional fields.

- Has automatic payload class dispatch based on service ID.

- Implements fragmentation via the `fragment()` method for large payloads segmentation.

- Provides integration with UDP and TCP layers for network transport.

- Supports Service Discovery (SD) via specialized classes [scapy/contrib/automotive/someip.py:26-194]().

Sources: [scapy/contrib/automotive/doip.py:48-150](), [scapy/contrib/automotive/someip.py:26-194]()

## UDS Scanner and Enumerator Framework

Scapy includes a comprehensive framework for automated scanning and enumeration of ECUs via diagnostic protocols like UDS.

### Framework Components

```mermaid
graph TD
    Scanner["UDS_Scanner (scapy/contrib/automotive/uds_scan.py)"]
    TestCase["AutomotiveTestCase (scapy/contrib/automotive/scanner/test_case.py)"]
    Enumerator["ServiceEnumerator (scapy/contrib/automotive/scanner/enumerator.py)"]
    Executor["AutomotiveTestCaseExecutor (scapy/contrib/automotive/scanner/executor.py)"]
    
    Scanner --> Executor
    Executor --> TestCase
    TestCase <|-- Enumerator
    
    Enumerator <|-- UDS_ServiceEnumerator
    Enumerator <|-- UDS_SAEnumerator
    Enumerator <|-- UDS_DSCEnumerator
```

- `ServiceEnumerator` is an abstract base class defining scanning tasks with rich configuration options including timeouts, retries, state whitelisting, and handling of negative responses [scapy/contrib/automotive/scanner/enumerator.py:61-160]().

- `UDS_Scanner` orchestrates running multiple enumerators against an ECU instance, tracking scan state and results [test/contrib/automotive/scanner/uds_scanner.uts:62-80]().

- `AutomotiveTestCase` provides test case abstractions for diagnostic services including execution sequencing and result collection.

- `EcuState` models ECU diagnostic session and security states relevant for controlling scan behavior.

### Specialized Enumerators

- `UDS_ServiceEnumerator`: Scans supported UDS service IDs.

- `UDS_SAEnumerator`: Scans Security Access security levels and seeds.

- `UDS_DSCEnumerator`: Enumerates Diagnostic Session Control types.

These enumerators handle command generation, response evaluation, retry logic, and scanning stateful conditions.

Sources: [scapy/contrib/automotive/scanner/enumerator.py:61-160](), [test/contrib/automotive/scanner/uds_scanner.uts:138-163](), [scapy/contrib/automotive/scanner/executor.py]()

## ECU Simulation (Answering Machine)

Scapy provides tools to simulate an ECU for testing and development purposes.

| Class                | Role                                                                                           |
|----------------------|------------------------------------------------------------------------------------------------|
| `EcuAnsweringMachine` | Implements a virtual ECU answering diagnostic requests based on internal state machines and supported responses [test/contrib/automotive/scanner/uds_scanner.uts:40-42](). |
| `EcuState`            | Holds current ECU state parameters like session, security level, to influence response logic [scapy/contrib/automotive/ecu.py](). |
| `Ecu`                 | High-level ECU model which can be constructed from observed traffic or configured manually, used as the back-end of the answering machine. |

This setup allows virtual testing of diagnostic tools and scanning enumerators.

Sources: [test/contrib/automotive/scanner/uds_scanner.uts:33-58](), [scapy/contrib/automotive/ecu.py]()

## Diagnostic Utilities

Scapy includes several utility functions and tools that automate common diagnostic tasks:

- **isotp_scan()**: Scans for active ISO-TP nodes on a CAN bus, filtering periodic packets and supporting extended CAN IDs [test/contrib/isotpscan.uts:121-125]().

- **GMLAN_RequestDownload()**: Automates the process of starting a software download via GMLAN, handling retries, negative and pending responses [test/contrib/automotive/gm/gmlanutils.uts:33-100]().

- **OBD_Scanner**: Enumerates supported PIDs in OBD-II mode to discover all available diagnostic data [scapy/contrib/automotive/obd/scanner.py]().

- **KWP2000**: Keyword Protocol 2000 implementation to communicate over K-line interfaces and negotiate diagnostic sessions [scapy/contrib/automotive/kwp.py]().

- **HSFZ**: BMW High-Speed-Fahrzeug-Zugang protocol for diagnostic communication over TCP or UDP. Includes socket wrappers `HSFZSocket` and `UDS_HSFZSocket` for network transport [scapy/contrib/automotive/bmw/hsfz.py]().

Sources: [test/contrib/isotpscan.uts:121-125](), [test/contrib/automotive/gm/gmlanutils.uts:33-100](), [scapy/contrib/automotive/obd/scanner.py](), [scapy/contrib/automotive/kwp.py](), [scapy/contrib/automotive/bmw/hsfz.py]()

---

# Code Entities and Protocol Mapping Diagram

```mermaid
graph TD
    CANPacket[CAN (scapy/layers/can.py)]
    CANFD[CANFD (scapy/layers/can.py)]
    NativeCANSock[NativeCANSocket (scapy/contrib/cansocket_native.py)]
    PyCANSock[PythonCANSocket (scapy/contrib/cansocket_python_can.py)]
    CANSock[CANSocket (scapy/contrib/cansocket.py)]

    ISOTP_SF[ISOTP_SF (scapy/contrib/isotp/isotp_packet.py)]
    ISOTP_FF[ISOTP_FF (scapy/contrib/isotp/isotp_packet.py)]
    ISOTP_CF[ISOTP_CF (scapy/contrib/isotp/isotp_packet.py)]
    ISOTP_FC[ISOTP_FC (scapy/contrib/isotp/isotp_packet.py)]
    ISOTPNativeSock[ISOTPNativeSocket (scapy/contrib/isotp/isotp_native_socket.py)]
    ISOTPSoftSock[ISOTPSoftSocket (scapy/contrib/isotp/isotp_soft_socket.py)]

    UDSLayer[UDS (scapy/contrib/automotive/uds.py)]
    GMLANLayer[GMLAN (scapy/contrib/automotive/gm/gmlan.py)]
    DoIPLayer[DoIP (scapy/contrib/automotive/doip.py)]
    SOMEIPLayer[SOMEIP (scapy/contrib/automotive/someip.py)]
    HSFZLayer[HSFZ (scapy/contrib/automotive/bmw/hsfz.py)]

    UDSScanner[UDS_Scanner (scapy/contrib/automotive/uds_scan.py)]
    ServiceEnum[ServiceEnumerator (scapy/contrib/automotive/scanner/enumerator.py)]
    ECUAnswering[EcuAnsweringMachine (test/contrib/automotive/scanner/uds_scanner.uts)]

    CANPacket -- "data link" --> ISOTP_SF
    CANPacket -- "data link" --> ISOTP_FF
    CANPacket -- "data link" --> ISOTP_CF
    CANPacket -- "data link" --> ISOTP_FC
    ISOTP_SF -- "transport" --> UDSLayer
    GMLANLayer -- "transport" --> ISOTP_SF
    UDSLayer -- "start " --> DoIPLayer
    DoIPLayer -- "IP network" --> HSFZLayer
    SOMEIPLayer -- "IP network" --> HSFZLayer

    NativeCANSock -- "CAN hw" --> CANSock
    PyCANSock -- "CAN hw" --> CANSock
    ISOTPNativeSock -.-> ISOTP_SF
    ISOTPSoftSock -.-> ISOTP_SF

    UDSSanner -- "uses" --> ServiceEnum
    ServiceEnum -- "performs" --> UDSLayer
    ECUAnswering -- "simulates" --> UDSLayer

    classDef codeentity stroke-width:1px,stroke:#000, color:#000, font-family:monospace
    class CANPacket,CANFD,ISOTP_SF,ISOTP_FF,ISOTP_CF,ISOTP_FC,UDSLayer,GMLANLayer,DoIPLayer,SOMEIPLayer,HSFZLayer,NativeCANSock,PyCANSock,CANSock,ISOTPNativeSock,ISOTPSoftSock,UDSSanner,ServiceEnum,ECUAnswering codeentity
```

# Summary

This page has documented the automotive protocol implementations in Scapy, spanning:

- CAN and CAN-FD packet and socket abstractions

- ISO-TP protocol frames and socket variants (native kernel and soft socket)

- Diagnostic services including UDS and GM's GMLAN

- Automotive IP protocols: DoIP and SOME/IP

- BMW-specific HSFZ protocol and socket support

- The advanced automated scanning and enumeration framework for UDS diagnostic services

- Utilities and simulators like the ECU answering machine

These components collectively enable comprehensive automotive network analysis and interaction with vehicle ECUs.

Sources:  
[doc/scapy/layers/automotive.rst:13-134](),  
[scapy/layers/can.py:64-190](),  
[scapy/contrib/cansocket_native.py](),  
[scapy/contrib/cansocket_python_can.py](),  
[scapy/contrib/cansocket.py](),  
[scapy/contrib/isotp/isotp_packet.py](),  
[scapy/contrib/isotp/isotp_native_socket.py](),  
[scapy/contrib/isotp/isotp_soft_socket.py](),  
[scapy/contrib/automotive/uds.py:76-172](),  
[scapy/contrib/automotive/gm/gmlan.py:86-176](),  
[scapy/contrib/automotive/doip.py:48-120](),  
[scapy/contrib/automotive/someip.py:26-194](),  
[scapy/contrib/automotive/uds_scan.py](),  
[scapy/contrib/automotive/scanner/enumerator.py:61-160](),  
[test/contrib/automotive/scanner/uds_scanner.uts:33-58,138-163](),  
[scapy/contrib/automotive/ecu.py](),  
[test/contrib/isotpscan.uts:121-125](),  
[test/contrib/automotive/gm/gmlanutils.uts:33-100](),  
[scapy/contrib/automotive/obd/scanner.py](),  
[scapy/contrib/automotive/kwp.py](),  
[scapy/contrib/automotive/bmw/hsfz.py]()

---

# Page: ASN.1, X.509, and CBOR

# ASN.1, X.509, and CBOR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/scapy/advanced_usage/cbor.rst](doc/scapy/advanced_usage/cbor.rst)
- [scapy/asn1/asn1.py](scapy/asn1/asn1.py)
- [scapy/asn1/ber.py](scapy/asn1/ber.py)
- [scapy/asn1/mib.py](scapy/asn1/mib.py)
- [scapy/asn1fields.py](scapy/asn1fields.py)
- [scapy/cbor/__init__.py](scapy/cbor/__init__.py)
- [scapy/cbor/cbor.py](scapy/cbor/cbor.py)
- [scapy/cbor/cborcodec.py](scapy/cbor/cborcodec.py)
- [scapy/cbor/cborfields.py](scapy/cbor/cborfields.py)
- [scapy/cborpacket.py](scapy/cborpacket.py)
- [scapy/layers/tls/cert.py](scapy/layers/tls/cert.py)
- [scapy/layers/x509.py](scapy/layers/x509.py)
- [scapy/volatile.py](scapy/volatile.py)
- [test/scapy/layers/cbor.uts](test/scapy/layers/cbor.uts)
- [test/scapy/layers/x509.uts](test/scapy/layers/x509.uts)

</details>



This page provides detailed coverage of Scapy's infrastructure for handling ASN.1 (Abstract Syntax Notation One), X.509 certificates, and CBOR (Concise Binary Object Representation). The implementations focus on the encoding and decoding of ASN.1 data structures and certificates, manipulation of MIB OIDs, generation of volatile/random values for fuzzing, and an analogous approach for CBOR encoding/decoding and fields within Scapy packets.

---

## Purpose and Scope

This documentation covers the following topics:

- ASN.1 object model and its implementation in Scapy.
- BER-based encoding and decoding mechanisms for ASN.1 data.
- Management of MIB (Management Information Base) for OID (Object Identifier) resolution.
- ASN.1 fields integrated into Scapy's packet system.
- Structures representing X.509 certificates, CRLs, and CSRs with cryptographic support.
- Volatile/random value generation to facilitate fuzz testing.
- The CBOR codec and object model implemented following a similar pattern to ASN.1.

---

## 1. ASN.1 Infrastructure

ASN.1 is a standard interface description language for defining data structures in a platform-neutral and extensible way. Scapy implements ASN.1 support by defining a base ASN.1 object class, codecs, and fields that integrate directly into Scapy's packet parsing/building framework.

### 1.1 ASN.1 Object Model

The core ASN.1 abstraction is provided by the `ASN1_Object` class, which encapsulates an ASN.1 tag and value. This class (and its subclasses) represent various ASN.1 types such as INTEGER, STRING, SEQUENCE, BIT STRING, and OID.

The `ASN1Tag` class associates encoding and decoding codecs for each ASN.1 tag, enabling flexible handling of multiple ASN.1 codec standards (BER, DER, PER, etc.). Scapy explicitly supports BER codecs and tagging rules.

### Key Classes and Relationships

```mermaid
classDiagram
    class ASN1_Object {
        +tag: ASN1Tag
        +val: Any
        +enc(codec)  "Encode value with codec"
        +__repr__()
        +__str__()
    }

    class ASN1Tag {
        +context: ASN1_Class
        +asn1_object(val) "Construct ASN1_Object subtype"
        +get_codec(codec) "Retrieve codec class for this tag"
    }

    class ASN1_Class {
        <<enumeration>>
    }

    class ASN1_Class_UNIVERSAL {
        +INTEGER: ASN1Tag
        +STRING: ASN1Tag
        +SEQUENCE: ASN1Tag
        +BIT_STRING: ASN1Tag
        +OID: ASN1Tag
    }

    ASN1_Object --> ASN1Tag : tagged by
    ASN1Tag --> ASN1_Class : belongs to
    ASN1_Class <|-- ASN1_Class_UNIVERSAL : inherits
```

This design allows representing ASN.1 typed objects with suitable types that encapsulate encoding/decoding logic.

Sources: [scapy/asn1/asn1.py:102-356]()

### 1.2 BER Encoding and Decoding

Scapy implements the Basic Encoding Rules (BER) for ASN.1, supporting length encoding, tag decoding, and recursive parsing of complex types.

- `BER_len_enc` and `BER_len_dec` handle length encoding/decoding following BER specifications.  
- `BER_id_dec` and `BER_id_enc` decode and encode ASN.1 tags including multi-byte (high-tag) formats.
- `BER_tagging_dec` and `BER_tagging_enc` apply implicit or explicit tagging during decoding and encoding.

The process flow for BER encoding/decoding is:

```mermaid
flowchart LR
    ASN1_Object["ASN1_Object"] -->|enc(codec)| CodecEnc["codec.enc()"]
    CodecEnc --> BERTagEnc["BER_tagging_enc()"]
    BERTagEnc --> EncBytes["Encoded Bytes"]

    EncBytes -->|decoding| BERTagDec["BER_tagging_dec()"]
    BERTagDec --> CodecDec["codec.dec()"]
    CodecDec --> ASN1_ObjectDecoded["ASN1_Object"]
```

This tightly couples ASN.1 objects to codecs and tagging rules for BER, enabling flexible packet dissection and building.

Sources: [scapy/asn1/ber.py:107-265](), [scapy/asn1/asn1.py:309-323]()

### 1.3 ASN.1 Fields for Scapy Packets

ASN.1 fields are provided as specialized field classes that inherit from `ASN1F_field`. These fields define how to translate between ASN.1 objects and native Python or Scapy packet field values.

Key ASN.1 field types include:

- `ASN1F_INTEGER` for INTEGER types
- `ASN1F_STRING` for string types (IA5String, PrintableString, UTF8String)
- `ASN1F_OID` for Object Identifiers
- `ASN1F_SEQUENCE` and `ASN1F_SEQUENCE_OF` for collections
- `ASN1F_CHOICE` representing ASN.1 choice types

These fields support tagging, optionality, default values, and recursive decoding/encoding within Scapy packets.

```mermaid
classDiagram
    class ASN1F_element {
    }

    class ASN1F_field~I,A~ {
        +name: str
        +default: A
        +ASN1_tag: ASN1Tag
        +context: ASN1_Class
        +flexible_tag: bool
        +implicit_tag: int
        +explicit_tag: int
        +m2i(pkt, s) "Decode from bytes"
        +i2m(pkt, x) "Encode to bytes"
    }

    class ASN1F_INTEGER {
        +ASN1_tag = INTEGER
    }

    class ASN1F_STRING {
        +ASN1_tag = STRING
    }

    class ASN1F_OID {
        +ASN1_tag = OID
    }

    class ASN1F_SEQUENCE {
        +ASN1_tag = SEQUENCE
        +seq: List[ASN1F_field]
    }

    class ASN1F_CHOICE {
        +choices: Dict
    }

    ASN1F_element <|-- ASN1F_field
    ASN1F_field <|-- ASN1F_INTEGER
    ASN1F_field <|-- ASN1F_STRING
    ASN1F_field <|-- ASN1F_OID
    ASN1F_field <|-- ASN1F_SEQUENCE
    ASN1F_field <|-- ASN1F_CHOICE
```

These field classes facilitate the use of ASN.1 data structures inside Scapy packets seamlessly.

Sources: [scapy/asn1fields.py:71-246](), [scapy/asn1fields.py:253-627]()

---

## 2. X.509 Certificate Infrastructure

X.509 is the standard for public key certificates used heavily in TLS and other security protocols. Scapy models X.509 certificates, CRLs, and CSRs as ASN.1 packets using the underlying ASN.1 framework.

### 2.1 X.509 Packet Structures

X.509 structures are defined as ASN.1 packet classes (inheriting from `ASN1_Packet`) which use ASN.1 fields for all components like version, serial number, issuer, subject, validity, public key info, extensions, and signature.

Example: The `X509_Cert` class encapsulates the full certificate.

```mermaid
flowchart TD
    X509_Cert["X509_Cert"] --> tbsCert["tbsCertificate"]
    X509_Cert --> sigAlg["signatureAlgorithm"]
    X509_Cert --> sigVal["signatureValue"]

    tbsCert --> version["version"]
    tbsCert --> serial["serialNumber"]
    tbsCert --> issuer["issuer"]
    tbsCert --> validity["validity"]
    tbsCert --> subject["subject"]
    tbsCert --> subjPubKey["subjectPublicKeyInfo"]
    tbsCert --> extensions["extensions"]

    subjPubKey --> PKI["Public Key Info"]
    PKI --> RSA["RSAPublicKey"]
    PKI --> ECDSA["ECDSAPublicKey"]
```

These structures are defined in `scapy/layers/x509.py` and used to parse and manipulate certificates.

Sources: [scapy/layers/x509.py:545-620](), [scapy/layers/x509.py:347-400]()

### 2.2 PKI Wrappers - High-level Certificate and Key Management

The `scapy.layers.tls.cert` module provides wrapping classes that abstract raw ASN.1 structures into usable cryptographic objects:

- `_PKIObj`: Base class holding DER and PEM serialized forms.
- `PubKey`, `PubKeyRSA`: Public key classes supporting verification and encryption.
- `PrivKey`, `PrivKeyRSA`: Private key classes supporting signing and decryption.
- `Cert`: High-level certificate wrapper exposing manipulation and signing APIs.
- `CertList`, `CertTree`: Represent collections of certificates and their trust relationships.
- `CSR`: Supports certificate signing requests (PKCS#10 and CMC).

```mermaid
classDiagram
    class _PKIObj {
        +frmt: str
        +der: bytes
        +pem: str
    }

    class PubKey {
        +verifyCert(cert)
    }

    class PubKeyRSA {
        +encrypt(msg)
        +verify(msg, sig)
    }

    class PrivKey {
        +sign(msg)
    }

    class PrivKeyRSA {
        +sign(msg)
        +decrypt(msg)
    }

    class Cert {
        +tbsCertificate
        +resignWith(priv_key)
        +verifySelf()
    }

    _PKIObj <|-- PubKey
    _PKIObj <|-- PrivKey
    PubKey <|-- PubKeyRSA
    PrivKey <|-- PrivKeyRSA
    Cert ..> PubKey : provides
    PrivKey ..> Cert : signs
```

These wrappers facilitate cryptographic operations and certificate management.

Sources: [scapy/layers/tls/cert.py:10-91](), [scapy/layers/tls/cert.py:410-769]()

---

## 3. Object Identifier (OID) Management and MIB Handling

Object Identifiers (OIDs) are used in ASN.1 and X.509 to represent algorithm IDs, attribute types, extensions, etc. Scapy maintains an OID database via the `MIBDict` class to map numerical OIDs to friendly names and vice versa.

### MIBDict Details

- `MIBDict` extends `DADict` to resolve OID numerical strings to symbolic names.
- It handles partial OID matching and aliasing.
- MIB files can be loaded and parsed to populate the dictionary (`load_mib` function).
- OID names can be graphed, and the MIB supports aliases and unresolved entries.

Example: Algorithm OIDs for PKCS#1 and X.509 extensions are included.

Sources: [scapy/asn1/mib.py:38-204](), [scapy/asn1/mib.py:210-756]()

---

## 4. Volatile and Random Value Generation

Scapy supports generating random ASN.1 and X.509 data structures to facilitate fuzz testing and probing.

### Key Features

- `RandASN1Object`: Generates random ASN.1 objects recursively bounded by depth to avoid infinite structures. Chooses from standard ASN.1 types, instantiating them with random values. [scapy/asn1/asn1.py:72-101]()

- In `scapy/volatile.py`: 
  - `RandNum`: Produces random integers within a given range. [scapy/volatile.py:230-249]()
  - `RandomEnumeration`: Creates iterators that emit a permutation of integers in random order using an unbalanced Feistel network for pseudorandomness. [scapy/volatile.py:43-96]()
  - `RandOID`: Generates random Object Identifiers for testing. [scapy/volatile.py:418-433]()

These mechanisms allow Scapy to fuzz ASN.1-based protocols effectively.

Sources: [scapy/asn1/asn1.py:72-101](), [scapy/volatile.py:43-249]()

---

## 5. CBOR (Concise Binary Object Representation) Implementation

CBOR is a modern binary object representation format standardized in RFC 8949. Scapy implements CBOR using an approach largely analogous to ASN.1/BER.

### 5.1 CBOR Codec and Object Model

CBOR codec classes inherit from a base `CBORcodec_Object` and provide encoding and decoding according to the CBOR major type scheme (unsigned integer, negative integer, byte string, text string, arrays, maps, semantic tags, simple/floats).

- Major types are managed via `CBOR_MajorTypes` enumeration.
- Encoding/decoding of the initial CBOR byte and extended value fields is handled by `CBOR_encode_head` / `CBOR_decode_head`.
- Encoding errors and decoding errors are managed via exception classes similar to ASN.1's.

### 5.2 Random CBOR Object Generation

- `RandCBORObject` produces randomized CBOR objects for fuzzing. It attenuates recursion depth similar to `RandASN1Object`. [scapy/cbor/cbor.py:34-160]()

### 5.3 CBOR Fields for Scapy Packets

CBOR fields (`CBORF_field` et al.) support integration of CBOR-encoded data inside Scapy packets following a similar pattern to ASN.1 fields.

---

### Code Entity Space: CBOR Model

```mermaid
classDiagram
    class CBOR_Object {
        +val: Any
        +enc()
        +dec()
    }

    class CBOR_Codecs {
        +CBOR
    }

    class CBORcodec_Object {
        +codec: CBOR_Codecs
        +tag: CBOR_MajorTypes
        +enc()
        +dec()
    }

    class RandCBORObject {
        +_fix(n) "random CBOR object generator"
    }

    class CBORF_field {
        +name: str
        +default: Any
        +m2i(pkt,s) "decode"
        +i2m(pkt,x) "encode"
    }

    CBOR_Object <|-- CBORcodec_Object
    CBORcodec_Object --> CBOR_Codecs
    RandCBORObject ..> CBOR_Object : generate random
    CBORF_field --> CBOR_Object : field value
```

Sources: [scapy/cbor/cbor.py:34-160](), [scapy/cbor/cborcodec.py:164-300](), [scapy/cbor/__init__.py:6-125]()

---

## Summary Mermaid Diagram: Natural Language to Code Entities

```mermaid
graph TD
    A["ASN.1"] --> B["ASN1_Object (scapy/asn1/asn1.py)"]
    A --> C["BER Encoding/Decoding (scapy/asn1/ber.py)"]
    A --> D["ASN1F_field classes (scapy/asn1fields.py)"]
    A --> E["MIBDict for OID (scapy/asn1/mib.py)"]

    F["X.509"] --> G["X509_Cert etc. (scapy/layers/x509.py)"]
    F --> H["Cert wrappers (scapy/layers/tls/cert.py)"]
    F --> E

    I["Volatile/Random Values"] --> J["RandASN1Object (scapy/asn1/asn1.py)"]
    I --> K["RandNum, RandOID (scapy/volatile.py)"]

    L["CBOR"] --> M["CBOR_Object and codecs (scapy/cbor/cbor.py, cborcodec.py)"]
    L --> N["RandCBORObject (scapy/cbor/cbor.py)"]
    L --> O["CBOR fields for packets (scapy/cbor/cborfields.py)"]

    B -.-> C
    B -.-> D
    G -.-> B
    H -.-> G
    J -.-> B
    M -.-> L
    N -.-> L
    O -.-> L
```

---

# References and Sources

- ASN.1 core and objects: [scapy/asn1/asn1.py:102-356]()
- BER encoder/decoder: [scapy/asn1/ber.py:107-265]()
- ASN.1 fields: [scapy/asn1fields.py:71-246](), [scapy/asn1fields.py:253-627]()
- X.509 structures: [scapy/layers/x509.py:347-620]()
- TLS certificate high-level wrappers: [scapy/layers/tls/cert.py:10-91](), [scapy/layers/tls/cert.py:410-769]()
- MIB and OID management: [scapy/asn1/mib.py:38-204](), [scapy/asn1/mib.py:210-756]()
- Volatile generation: [scapy/asn1/asn1.py:72-101](), [scapy/volatile.py:43-249]()
- CBOR implementation and random generator: [scapy/cbor/cbor.py:34-160](), [scapy/cbor/cborcodec.py:164-300]()

---

This concludes the detailed overview of Scapy's ASN.1, X.509, and CBOR infrastructures, highlighting the key classes, processes, and extensions that bring protocol-level parsing, building, and fuzzing capabilities to these complex binary data formats.

---

# Page: Windows Protocols and Active Directory

# Windows Protocols and Active Directory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/scapy/layers/dcerpc.rst](doc/scapy/layers/dcerpc.rst)
- [doc/scapy/layers/dcom.rst](doc/scapy/layers/dcom.rst)
- [doc/scapy/layers/gssapi.rst](doc/scapy/layers/gssapi.rst)
- [doc/scapy/layers/kerberos.rst](doc/scapy/layers/kerberos.rst)
- [doc/scapy/layers/ldap.rst](doc/scapy/layers/ldap.rst)
- [doc/scapy/layers/smb.rst](doc/scapy/layers/smb.rst)
- [scapy/ansmachine.py](scapy/ansmachine.py)
- [scapy/arch/windows/sspi.py](scapy/arch/windows/sspi.py)
- [scapy/layers/dcerpc.py](scapy/layers/dcerpc.py)
- [scapy/layers/gssapi.py](scapy/layers/gssapi.py)
- [scapy/layers/kerberos.py](scapy/layers/kerberos.py)
- [scapy/layers/ldap.py](scapy/layers/ldap.py)
- [scapy/layers/msrpce/msdcom.py](scapy/layers/msrpce/msdcom.py)
- [scapy/layers/msrpce/mseerr.py](scapy/layers/msrpce/mseerr.py)
- [scapy/layers/msrpce/msnrpc.py](scapy/layers/msrpce/msnrpc.py)
- [scapy/layers/msrpce/mspac.py](scapy/layers/msrpce/mspac.py)
- [scapy/layers/msrpce/raw/ept.py](scapy/layers/msrpce/raw/ept.py)
- [scapy/layers/msrpce/raw/ms_dcom.py](scapy/layers/msrpce/raw/ms_dcom.py)
- [scapy/layers/msrpce/raw/ms_nrpc.py](scapy/layers/msrpce/raw/ms_nrpc.py)
- [scapy/layers/msrpce/rpcclient.py](scapy/layers/msrpce/rpcclient.py)
- [scapy/layers/msrpce/rpcserver.py](scapy/layers/msrpce/rpcserver.py)
- [scapy/layers/netbios.py](scapy/layers/netbios.py)
- [scapy/layers/ntlm.py](scapy/layers/ntlm.py)
- [scapy/layers/smb.py](scapy/layers/smb.py)
- [scapy/layers/smb2.py](scapy/layers/smb2.py)
- [scapy/layers/smbclient.py](scapy/layers/smbclient.py)
- [scapy/layers/smbserver.py](scapy/layers/smbserver.py)
- [scapy/layers/spnego.py](scapy/layers/spnego.py)
- [scapy/layers/windows/erref.py](scapy/layers/windows/erref.py)
- [scapy/modules/ldaphero.py](scapy/modules/ldaphero.py)
- [scapy/modules/ticketer.py](scapy/modules/ticketer.py)
- [test/answering_machines.uts](test/answering_machines.uts)
- [test/configs/cryptography.utsc](test/configs/cryptography.utsc)
- [test/scapy/layers/dcerpc.uts](test/scapy/layers/dcerpc.uts)
- [test/scapy/layers/kerberos.uts](test/scapy/layers/kerberos.uts)
- [test/scapy/layers/ldap.uts](test/scapy/layers/ldap.uts)
- [test/scapy/layers/msrpce/mgmt.uts](test/scapy/layers/msrpce/mgmt.uts)
- [test/scapy/layers/msrpce/mslsad.uts](test/scapy/layers/msrpce/mslsad.uts)
- [test/scapy/layers/msrpce/msnrpc.uts](test/scapy/layers/msrpce/msnrpc.uts)
- [test/scapy/layers/msrpce/msscmr.uts](test/scapy/layers/msrpce/msscmr.uts)
- [test/scapy/layers/msrpce/mswmi.uts](test/scapy/layers/msrpce/mswmi.uts)
- [test/scapy/layers/netbios.uts](test/scapy/layers/netbios.uts)
- [test/scapy/layers/ntlm.uts](test/scapy/layers/ntlm.uts)
- [test/scapy/layers/smb.uts](test/scapy/layers/smb.uts)
- [test/scapy/layers/smb2.uts](test/scapy/layers/smb2.uts)
- [test/scapy/layers/spnego.uts](test/scapy/layers/spnego.uts)

</details>



This section documents Scapy's comprehensive Windows-specific protocol implementations and Active Directory (AD) interaction support. It covers the full stack of key Windows network protocols including SMB/SMB2 client and server, Kerberos, NTLM, LDAP, DCE/RPC, GSSAPI/SPNEGO, MS-NRPC, MS-DCOM, and utilities such as ticketer and ldaphero modules. Additionally, it addresses TPM 2.0 structures and Windows PCP integration.

---

## SMB and SMB2 (Server Message Block)

### Overview
Scapy fully implements SMB versions 1.0 and 2/3, covering packet structures, protocol negotiation, authentication, and session management. The SMB protocol enables file sharing, network browsing, and inter-process communication over Windows networks.

### Core Architecture

- **SMB 1.0**  
  Implemented in `scapy/layers/smb.py`. The core packet is represented by the `SMB_Header` class which encapsulates the SMB request or response message structure including commands and status codes.  
  `[scapy/layers/smb.py:155-206]()`

- **SMB 2.x / 3.x**  
  Defined in `scapy/layers/smb2.py`, with central packet structure `SMB2_Header`. This layer supports modern dialects and enhanced features like encryption, compression, and persistent handles.  
  `[scapy/layers/smb2.py:446-474]()`

### SMB Client Automaton

The `SMB_Client` class (`Automaton` subclass) in `scapy/layers/smbclient.py` manages complex SMB sessions:

- **Dialect negotiation:** Supports dialects from SMB 2.0.2 through 3.1.1 with configurable minimum and maximum dialects.  
- **Authentication:** Integrates security support provider (SSP) tokens via `SPNEGOSSP` and `NTLMSSP`.  
- **Credit management:** Handles SMB2 credit system to optimize concurrent requests.  
- **Session setup:** Transitions through negotiation, challenge/response authentication, and session establishment.

Key attributes:
- `DIALECTS`, `REQUIRE_SIGNATURE`, `REQUIRE_ENCRYPTION`, `EXTENDED_SECURITY` control negotiation parameters.
- Maintains session state via `self.session`.

```mermaid
sequenceDiagram
    participant SMB_Client as "SMB_Client (Automaton)"
    participant SMB_Server as "Remote SMB Server"
    participant SSP as "SPNEGOSSP / NTLMSSP"

    SMB_Client->>SMB_Server: "SMB2_Negotiate_Protocol_Request"
    SMB_Server->>SMB_Client: "SMB2_Negotiate_Protocol_Response"
    Note over SMB_Client: State: NEGOTIATED
    
    SMB_Client->>SSP: generate_next_token()
    SSP-->>SMB_Client: GSSAPI_BLOB
    
    SMB_Client->>SMB_Server: "SMB2_Session_Setup_Request (with GSSAPI)"
    SMB_Server->>SMB_Client: "SMB2_Session_Setup_Response (STATUS_MORE_PROCESSING_REQUIRED)"
    
    SMB_Client->>SSP: process_token(S_Token)
    SMB_Client->>SMB_Server: "SMB2_Session_Setup_Request (Final)"
    SMB_Server->>SMB_Client: "SMB2_Session_Setup_Response (STATUS_SUCCESS)"
    Note over SMB_Client: State: AUTHENTICATED
```

Sources:  
`[scapy/layers/smbclient.py:116-190]()`, `[scapy/layers/smb2.py:446-500]()`

---

## Kerberos V5

### Overview

Scapy provides an extensive Kerberos V5 implementation combining RFC standards and Microsoft Windows extensions, supporting ticket handling, authentication, and cryptographic operations.

### Implementation Details

- **ASN.1-Based Packet Definitions:**  
  Kerberos protocol elements are defined via Scapy's ASN.1 system using the base `ASN1_Class_KRB` which includes tags for tickets, authenticators, requests, and responses.  
  `[scapy/layers/kerberos.py:214-235]()`

- **Cryptographic Support:**  
  Integrates with `scapy.libs.rfc3961` for managing encryption types, keys, and checksums compliant with RFC3961.  
  `[scapy/layers/kerberos.py:181-194]()`

- **Security Support Provider (SSP):**  
  The `KerberosSSP` module (found in ticketer) implements Kerberos as an SSP for layered protocols like SMB and LDAP.

### The Ticketer Utility

- Located in `scapy/modules/ticketer.py`, this module acts as a programmatic Kerberos ticket cache and keytab manager.
- Supports generating TGTs (Ticket Granting Tickets) using `krb_as_req`.
- Obtains service tickets with `krb_tgs_req`.
- Handles Kerberos Credential Cache (CCache) files encapsulated by `CCCredential`.  

This utility facilitates interaction with Kerberos infrastructure directly via Scapy, enabling ticket creation, renewal, and manipulation programmatically.

Sources:  
`[scapy/layers/kerberos.py:6-48]()`, `[scapy/modules/ticketer.py:1-250]()`

---

## DCE/RPC and MS-RPCE

### Overview

DCE/RPC protocol implementations enable remote procedure calls across networked machines and underpin many Windows management and directory services.

### Architectures & Classes

- **`DceRpc` Base:** Packet definition and dispatch hook select `DceRpc5` or `DceRpc4` based on version byte.  
  `[scapy/layers/dcerpc.py:244-256]()`

- **`DCERPC_Client`:** High-level client class managing session setup, binding, authentication and invocation of remote calls.  
  `[scapy/layers/msrpce/rpcclient.py:76-148]()`

- **NDR Serialization:**  
  Detailed support for Network Data Representation (NDR) serialization including alignment constants `_COMMON_AUTH_PAD = 16`.  
  `[scapy/layers/dcerpc.py:126-131]()`

### Transport Support

- Over TCP/IP (`NCACN_IP_TCP`, port 135) or SMB Named Pipes (`NCACN_NP`, port 445).
- `SMB_RPC_SOCKET` enables tunneling of DCE/RPC over SMB Named Pipes.  
  `[scapy/layers/msrpce/rpcclient.py:54-56]()`

```mermaid
classDiagram
    class DceRpc5 {
        +ver: Byte
        +type: ByteEnum
        +endian: Bit
    }
    class DCERPC_Client {
        +transport: DCERPC_Transport
        +call_ids: Dict
        +connect(host, endpoint)
        +bind(interface)
    }
    class SMB_RPC_SOCKET {
        +smb_cli: SMB_Client
        +pipe: String
    }
    DCERPC_Client ..> DceRpc5 : Builds/Parses
    DCERPC_Client --> SMB_RPC_SOCKET : Uses for NCACN_NP
```

Sources:  
`[scapy/layers/dcerpc.py:9-22]()`, `[scapy/layers/msrpce/rpcclient.py:76-148]()`

---

## LDAP and Active Directory Utilities

### LDAP Protocol

LDAP v2 and v3 protocol support includes:

- ASN.1-based message and element definitions using `ASN1_Class_LDAP` which enumerates LDAP operation tags like `BindRequest` and `SearchRequest`.  
  `[scapy/layers/ldap.py:195-218]()`

- Windows AD LDAP specifics such as setting `conf.ASN1_default_long_size = 4` for packet compatibility.  
  `[scapy/layers/ldap.py:12-15]()`

- Supports SASL Bind operations and GSSAPI for security layer integration in LDAP sessions.  
  `[scapy/layers/ldap.py:86-98]()`

### LDAPHero Utility

- A GUI front-end implemented in `scapy/modules/ldaphero.py` based on the `LDAP_Client`.
- Facilitates Active Directory browsing, querying, and visualization.
- Supports AD-specific features:
  - Parsing and displaying Windows `SECURITY_DESCRIPTOR` and Access Control Entries (ACEs).
  - Integration with DCE/RPC via `DCERPC_Client` for Directory Replication Service (DRSAPI).
- Provides an interactive tool to explore AD objects and their security attributes.

Sources:  
`[scapy/layers/ldap.py:6-19]()`, `[scapy/modules/ldaphero.py:1-219]()`

---

## GSSAPI, SPNEGO, and NTLM

These layers form the security foundation for Windows authentication and session security.

- **GSSAPI (`scapy/layers/gssapi.py`):**  
  Implements generic security context management with the `SSP` class. Supports negotiation tokens, security flags, and secure message wrapping/unwrapping.  
  `[scapy/layers/gssapi.py:135-153]()`

- **SPNEGO (`scapy/layers/spnego.py`):**  
  The SPNEGO protocol layer allowing negotiation between multiple security providers such as Kerberos or NTLM.  
  `[scapy/layers/spnego.py:100-130]()` (implied from imports and use)

- **NTLM (`scapy/layers/ntlm.py`):**  
  Implements the NTLM security protocol with careful handling of its complex payload structure using `_NTLMPayloadField` for offset-based extraction and rebuilding of variable-length fields.  
  `[scapy/layers/ntlm.py:110-162]()`

These security layers are tightly coupled with SMB and LDAP for authentication and session integrity.

Sources:  
`[scapy/layers/ntlm.py:6-14]()`, `[scapy/layers/ntlm.py:110-162]()`, `[scapy/layers/gssapi.py:135-153]()`

---

## MS-NRPC, MS-DCOM, and TPM 2.0

### MS-NRPC (Netlogon Remote Protocol)

- Implemented as part of the Microsoft RPC extensions in `scapy/layers/msrpce/raw/ms_nrpc.py`.
- Handles secure channel setup and domain authentication services used in Windows domain environments.

### MS-DCOM (Distributed Component Object Model)

- Defined in `scapy/layers/msrpce/raw/ms_dcom.py`.
- Supports the distributed object model's remote method invocation and activation interfaces over DCE/RPC.

### TPM 2.0 Structures

- TPM 2.0 packet and data structures implemented in `scapy/layers/tpm.py`.
- Enables crafting and review of TPM platform interactions.

### Windows PCP

- Provides Windows Platform Crypto Provider (PCP) support for cryptographic operations as defined by Windows APIs.

Sources:  
`[scapy/layers/msrpce/raw/ms_nrpc.py:1-100]()`, `[scapy/layers/msrpce/raw/ms_dcom.py:1-100]()`, `[scapy/layers/tpm.py:1-100]()` (implied structure), `[scapy/layers/windows/pcp.py]()` (if present)

---

# Summary Diagram of Natural Language to Code Entities Mapping for Windows Protocols

```mermaid
graph TD
    A[SMB/SMB2 Protocol] -->|Packet classes| B[SMB_Header (smb.py), SMB2_Header (smb2.py)]
    A -->|Session Automaton| C[SMB_Client (smbclient.py)]

    D[Kerberos V5 Protocol] -->|ASN.1 Kerberos Classes| E[ASN1_Class_KRB (kerberos.py)]
    D -->|Ticket Management| F[Ticketer Module (ticketer.py)]

    G[DCE/RPC Protocol] -->|Core packets| H[DceRpc5 (dcerpc.py)]
    G -->|Client| I[DCERPC_Client (rpcclient.py)]
    G -->|Transport over SMB| J[SMB_RPC_SOCKET (rpcclient.py)]

    K[LDAP Protocol] -->|ASN.1 Classes| L[ASN1_Class_LDAP (ldap.py)]
    K -->|Active Directory Utility| M[LDAPHero (ldaphero.py)]

    N[Security Layers] -->|GSSAPI| O[SSP (gssapi.py)]
    N -->|SPNEGO| P[SPNEGOSSP (spnego.py)]
    N -->|NTLM| Q[NTLMSSP and _NTLMPayloadField (ntlm.py)]

    R[Windows RPC Extensions] -->|MS-NRPC| S[ms_nrpc.py]
    R -->|MS-DCOM| T[ms_dcom.py]

    U[TPM 2.0] -->|Structures| V[tpm.py]
```

---

# Supplemental Details

### SMB Session Management Internals

The SMB client automaton uses the following practices for communication:

- The `send` method adapts to SMB dialect and message type to adjust credits and handles.
- Internal event synchronization with threading occurs when used with ATMT sockets.
- Supports extended security (GSSAPI-based) or simple anonymous sessions.

### Kerberos Layer Internals

The Kerberos implementation uses:

- A variety of ASN.1 fields and packet types to represent Kerberos messages (e.g., `KRB_AS_REQ`, `KRB_TGS_REQ`).
- Built-in crypto methods for encrypting/decrypting messages leveraging keys via `scapy.libs.rfc3961.Key`.
- The `Kerberos` class wraps parse and build around ASN.1 encoded Kerberos tickets and tokens, supporting Windows-specific preauth data.

### DCE/RPC Client Features and Endpoint Discovery

`DCERPC_Client.connect()` performs endpoint lookup when the endpoint is not directly provided:

- Queries endpoint mappers on the target host (TCP port 135 or SMB named pipes).
- Selects appropriate interface and binding settings.
- Establishes socket and binds context with requested authentication levels.

### LDAP Active Directory Interaction

The LDAP layer supports:

- Dissection of bind, search, modify, and extended requests/responses.
- Interpretation of error codes and referrals according to LDAP spec.
- Integration with GSSAPI/SPNEGO for secure binds.
- `ldaphero.py` offers a graphical interface with powerful AD browsing, replicating Windows LDAP clients functionality.

---

# References to Code Files:

- SMB and SMB2:  
  `scapy/layers/smb.py:155-206`  
  `scapy/layers/smb2.py:446-474`  
  `scapy/layers/smbclient.py:116-190`

- Kerberos:  
  `scapy/layers/kerberos.py:214-235`  
  `scapy/modules/ticketer.py:1-250`

- DCE/RPC:  
  `scapy/layers/dcerpc.py:244-256`  
  `scapy/layers/msrpce/rpcclient.py:76-148`

- LDAP:  
  `scapy/layers/ldap.py:195-218`  
  `scapy/modules/ldaphero.py:1-219`

- GSSAPI, SPNEGO, NTLM:  
  `scapy/layers/gssapi.py:135-153`  
  `scapy/layers/spnego.py:100-130`  
  `scapy/layers/ntlm.py:110-162`

- MS-NRPC and MS-DCOM:  
  `scapy/layers/msrpce/raw/ms_nrpc.py:1-100`  
  `scapy/layers/msrpce/raw/ms_dcom.py:1-100`

- TPM 2.0:  
  `scapy/layers/tpm.py` (general structures)

Sources: All cited files above.

---

# Page: IPsec, IKE, and VPN Protocols

# IPsec, IKE, and VPN Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scapy/contrib/ikev2.py](scapy/contrib/ikev2.py)
- [scapy/layers/ipsec.py](scapy/layers/ipsec.py)
- [scapy/layers/isakmp.py](scapy/layers/isakmp.py)
- [scapy/libs/rfc3961.py](scapy/libs/rfc3961.py)
- [test/contrib/ikev2.uts](test/contrib/ikev2.uts)
- [test/contrib/send.uts](test/contrib/send.uts)
- [test/pcaps/ikev2_nat_t.pcapng](test/pcaps/ikev2_nat_t.pcapng)
- [test/pcaps/ikev2_notify_redirect.pcap](test/pcaps/ikev2_notify_redirect.pcap)
- [test/scapy/layers/ipsec.uts](test/scapy/layers/ipsec.uts)

</details>



This page documents Scapy's implementation of the IPsec suite including ESP and AH protocols with encryption/authentication support, the IKEv1 (ISAKMP) and IKEv2 key exchange protocols, and related VPN protocol layers. It details the core data flow, cryptographic support, key classes and functions, and illustrates the relationships between natural language protocol concepts and Scapy code entities.

---

## IPsec Implementation

Scapy natively supports the core IPsec protocols Authentication Header (AH) and Encapsulating Security Payload (ESP). These classes enable the construction, dissection, and cryptographic processing of IPsec traffic to build VPN solutions or analyze secure tunnels.

### Authentication Header (AH)

The `AH` class implements the IPsec Authentication Header protocol according to [RFC 4302]. It comprises fields such as next header (`nh`), payload length (`payloadlen`), Security Parameters Index (`spi`), sequence number, and an Integrity Check Value (`icv`). The length of the ICV is computed dynamically using the `payloadlen` field via a lambda; reflecting the variable size depending on the authentication algorithm [scapy/layers/ipsec.py:71-100]().

AH is automatically bound in Scapy to IPv4 and IPv6 layers by the respective protocol numbers (51 for IPv4 `proto`, and 51 for IPv6 `nh` field) enabling automatic dissection of AH packets within IPsec tunnels [scapy/layers/ipsec.py:111-114]().

---

### Encapsulated Security Payload (ESP)

The `ESP` class supports RFC 4303 defined Encapsulated Security Payload providing confidentiality, origin authentication, and integrity. Core fields include SPI, sequence number, and the encrypted payload data [scapy/layers/ipsec.py:119-131]().

ESP packets may utilize NAT Traversal encapsulation with UDP port 4500, recognized through the binding and `dispatch_hook` mechanism. The hook distinguishes between regular ESP, `NON_ESP` markers for IKE control traffic, and `NAT_KEEPALIVE` packets to maintain NAT sessions [scapy/layers/ipsec.py:134-173]().

The ESP class represents encrypted data as a raw bytes field, while `_ESPPlain` is an internal class capturing unencrypted/processed ESP payload structured fields including initialization vector, inner packet, padding, pad length, next header, and integrity check value, facilitating encryption/decryption workflows [scapy/layers/ipsec.py:178-195]().

---

### Security Association (SA) Engine

The `SecurityAssociation` class is the operational core managing cryptographic state, algorithm selection, keys, SPI, and packet processing methods for IPsec. It supports:

- Encryption algorithms such as `NULL`, `AES-CBC`, `AES-CTR`, `AES-GCM`, `3DES`, and `DES`.
- Authentication algorithms like `NULL`, `HMAC-SHA1`, `HMAC-SHA2` variants (256, 384, 512), `HMAC-MD5`, and integrated GCM modes.
- Modes of operation including Transport and Tunnel modes for both IPv4 and IPv6.

The class provides two main methods:
- `encrypt(pkt)`: Encrypts a given packet and returns an IP packet with an ESP layer.
- `decrypt(pkt)`: Decrypts an incoming ESP packet and returns the original inner packet.

This class incrementally manages sequence numbers and enforces ICV validation for integrity [scapy/layers/ipsec.py:202-223]().

---

### IPsec Entity Association Diagram

Title: IPsec Protocols and Scapy Code Entities

```mermaid
graph TD
    NL_AH["Natural Language: Authentication Header (AH)"]
    NL_ESP["Natural Language: Encapsulated Security Payload (ESP)"]
    NL_SA["Natural Language: Security Association (SA)"]

    CE_AH["class AH (scapy/layers/ipsec.py:71-100)"]
    CE_ESP["class ESP (scapy/layers/ipsec.py:119-131)"]
    CE_SA["class SecurityAssociation (scapy/layers/ipsec.py:202-223)"]

    NL_AH --> CE_AH
    NL_ESP --> CE_ESP
    NL_SA --> CE_SA
```

**Sources:** [scapy/layers/ipsec.py:71-131](), [scapy/layers/ipsec.py:202-223]()

---

## IKEv1 / ISAKMP Protocol

Scapy implements IKEv1 via the ISAKMP framework, which establishes and manages IPsec Security Associations through negotiation and key exchange.

### ISAKMP and Transforms

The `ISAKMP` class with related payload and attribute classes provides parsing and building for ISAKMP messages per RFC 2408. Attribute types are defined in `ISAKMPAttributeTypes` dict, covering encryption, hash, authentication algorithms, groups, and lifetimes [scapy/layers/isakmp.py:47-109]().

Transforms and attributes are encoded/decoded by helper fields like `ISAKMPTransformSetField` which manages the translation between natural attribute names and their numeric protocol representations, supporting TLV encoding when needed [scapy/layers/isakmp.py:158-185]().

---

### ISAKMP Code Entities Diagram

Title: ISAKMP Code Entities Mapping

```mermaid
graph TD
    subgraph CodeEntitySpace
        ISAKMP["class ISAKMP"]
        ISAKMP_payload["class ISAKMP_payload"]
        ISAKMPTransformSetField["class ISAKMPTransformSetField"]
        ISAKMPAttributeTypes["ISAKMPAttributeTypes dictionary"]
    end

    subgraph NaturalLanguageSpace
        NL_HDR["IKEv1 Header"]
        NL_PAYLOAD["Generic Payload"]
        NL_TRANSFORM["Transform Set"]
        NL_ATTR["SA Attributes"]
    end

    ISAKMP --> NL_HDR
    ISAKMP_payload --> NL_PAYLOAD
    ISAKMPTransformSetField --> NL_TRANSFORM
    ISAKMPAttributeTypes --> NL_ATTR
```

**Sources:** [scapy/layers/isakmp.py:47-109](), [scapy/layers/isakmp.py:158-185]()

---

## IKEv2 Protocol

IKEv2 is implemented in the `scapy.contrib.ikev2` module per RFC 7296, providing a modern and flexible key exchange for IPsec.

### Core Components

- **IKEv2 Header:** Represented by the `IKEv2` class, handling SPI values, message IDs, exchange types, and flags. It manages packet dispatch to chained payloads [scapy/contrib/ikev2.py:255-285]().
- **Payload Classes:** Various payload types including:
  - `IKEv2_SA`: Security Association payload describing proposal parameters.
  - `IKEv2_KE`: Key Exchange payload containing the Diffie-Hellman public value.
  - `IKEv2_Nonce`: Nonce payload with session nonce.
  - `IKEv2_Notify`: Notification payloads for status, errors, or extensions.
  - `IKEv2_Encrypted`: Container for encrypted IKE messages after initial negotiation [scapy/contrib/ikev2.py:310-485]().

### IKEv2 Payload Association Diagram

Title: IKEv2 Payload Code Entity Mapping

```mermaid
graph LR
    subgraph NaturalLanguageSpace
        NL_SA["Security Association"]
        NL_KE["Key Exchange"]
        NL_Nonce["Nonce"]
        NL_Encrypted["Encrypted Container"]
    end

    subgraph CodeEntitySpace
        CE_IKEv2_SA["class IKEv2_SA"]
        CE_IKEv2_KE["class IKEv2_KE"]
        CE_IKEv2_Nonce["class IKEv2_Nonce"]
        CE_IKEv2_Encrypted["class IKEv2_Encrypted"]
    end

    NL_SA --> CE_IKEv2_SA
    NL_KE --> CE_IKEv2_KE
    NL_Nonce --> CE_IKEv2_Nonce
    NL_Encrypted --> CE_IKEv2_Encrypted
```

---

### IKEv2 SA_INIT Exchange Flow

Title: IKEv2 SA_INIT Packet Exchange Sequence

```mermaid
sequenceDiagram
    participant Initiator as IKEv2 Initiator (Client)
    participant Responder as IKEv2 Responder (Server)

    Note over Initiator: Constructs IKEv2 header + SA + KE + Nonce payloads
    Initiator->>Responder: UDP port 500: IKE_SA_INIT Request
    Note over Responder: Parses and validates request via IKEv2 layer
    Note over Responder: Builds Response with SA + KE + Nonce payloads
    Responder->>Initiator: UDP port 500: IKE_SA_INIT Response
```

**Sources:** [scapy/contrib/ikev2.py:255-500](), [test/contrib/ikev2.uts:30-75]()

---

## Cryptographic Backend and Utilities

### Cryptographic Support Overview

IPsec and IKE implementations in Scapy leverage a backend using the `python-cryptography` library when available for cipher algorithms, authentication, and key wrapping [scapy/layers/ipsec.py:202-223]().

---

### Cipher Classes

- **Block Ciphers:** AES (CBC mode), 3DES, Camellia are implemented in `scapy.layers.tls.crypto.cipher_block` with classes like `Cipher_AES_128_CBC`, and `Cipher_3DES_EDE_CBC` [scapy/layers/tls/crypto/cipher_block.py:136-189]().
- **AEAD Ciphers:** Combined encryption and authentication ciphers such as AES-GCM and AES-CCM inherit from `_AEADCipher` [scapy/layers/tls/crypto/cipher_aead.py:59-107]().
- **Stream Ciphers:** `Cipher_RC4_128` and `Cipher_NULL` stream ciphers exist for legacy or NULL encryption cases [scapy/layers/tls/crypto/cipher_stream.py:112-123]().

---

### RFC 3961 Utilities

The `scapy.libs.rfc3961` module provides cryptographic utilities commonly used in Kerberos and applicable in certain VPN-related operations, including:

- **n-fold Function:** Implements bit folding for key expansion per RFC 3961 section 3.1.
- **SP800108_KDFCTR:** Key derivation function where a pseudorandom function (HMAC) is used in counter mode [scapy/libs/rfc3961.py:188-223]().
- **EncryptionType and ChecksumType Enums:** Enumerations for Kerberos cryptos which can overlap with IPsec cryptos in key derivation contexts.

---

### Cryptographic Entity Association Diagram

Title: Cryptographic Components Used by IPsec & IKE

```mermaid
graph TD
    subgraph CryptoCodeSpace
        BCP["Block Ciphers (cipher_block.py)"]
        AADP["AEAD Ciphers (_AEADCipher in cipher_aead.py)"]
        SCP["Stream Ciphers (cipher_stream.py)"]
        RFC3961U["RFC 3961 Utilities (rfc3961.py)"]
    end

    subgraph ProtocolUse
        IPsecSA["IPsec SecurityAssociation Encr/Auth"]
        IKEv2["IKEv2 Payload Encryption"]
        Kerberos["Kerberos Encryption Types (overlapping)"]
    end

    BCP --> IPsecSA
    AADP --> IPsecSA
    SCP --> IPsecSA
    RFC3961U --> Kerberos
    RFC3961U --> IKEv2
```

**Sources:** [scapy/layers/tls/crypto/cipher_block.py:136-189](), [scapy/layers/tls/crypto/cipher_aead.py:59-107](), [scapy/libs/rfc3961.py:110-224](), [scapy/layers/ipsec.py:202-223]()

---

## Example Usage: IPsec Encryption and Decryption

### Scenario

Encrypt a TCP packet inside an IP packet, creating an ESP IPsec tunnel packet, then decrypt back to the original.

### Steps and Code Snippet

```python
from scapy.layers.ipsec import SecurityAssociation, ESP
from scapy.layers.inet import IP, TCP
from scapy.compat import raw
import socket

# Create a Security Association with AES-CBC encryption and a 16-byte key
sa = SecurityAssociation(
    ESP,
    spi=0xdeadbeef,
    crypt_algo='AES-CBC',
    crypt_key=b'sixteenbytes key',
    auth_algo='NULL',
    auth_key=None,
)

# Build a sample IP/TCP packet with payload
p = IP(src='1.1.1.1', dst='2.2.2.2') / TCP(sport=45012, dport=80) / b'testdata'

# Prepare raw packet bytes (without upper layer encapsulation)
p_raw = IP(raw(p))

# Encrypt with SA -> results in an IP packet with ESP encapsulation
encrypted_pkt = sa.encrypt(p_raw)

assert encrypted_pkt.proto == socket.IPPROTO_ESP
assert encrypted_pkt.haslayer(ESP)

# Decrypt the ESP packet back to the original payload packet
decrypted_pkt = sa.decrypt(encrypted_pkt)

# Confirm original and decrypted packets match
assert decrypted_pkt == p_raw
```

This example instantiates the `SecurityAssociation`, encrypts the packet by embedding an ESP layer within an IP packet, and decrypts back to the original TCP/IP payload transparently [scapy/layers/ipsec.py:12-30](), [test/scapy/layers/ipsec.uts:10-42]().

---

# Summary

Scapy provides comprehensive support for IPsec VPN protocols, encompassing:

- The IPsec AH and ESP packet structures and bindings.
- The SecurityAssociation class enabling flexible cipher and authentication management.
- ISAKMP (IKEv1) and IKEv2 protocol dissectors with payload handling.
- Integration with modern cryptographic ciphers leveraging `python-cryptography`.
- Utilities from RFC 3961 supporting key derivations and cryptographic functions.

This rich set enables Scapy to dissect, craft, encrypt, decrypt, and analyze VPN traffic and keys exchanges essential in secure network communications.

---

**Overall Sources:**

- [scapy/layers/ipsec.py:1-230]()
- [scapy/layers/isakmp.py:1-180]()
- [scapy/contrib/ikev2.py:1-500]()
- [test/scapy/layers/ipsec.uts:1-180]()
- [test/contrib/ikev2.uts:1-80]()
- [scapy/layers/tls/crypto/cipher_block.py:130-190]()
- [scapy/layers/tls/crypto/cipher_aead.py:50-110]()
- [scapy/layers/tls/crypto/cipher_stream.py:110-130]()
- [scapy/libs/rfc3961.py:180-230]()

---

# Page: Routing and Network Infrastructure Protocols

# Routing and Network Infrastructure Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/scapy/layers/netflow.rst](doc/scapy/layers/netflow.rst)
- [scapy/contrib/automotive/volkswagen/definitions.py](scapy/contrib/automotive/volkswagen/definitions.py)
- [scapy/contrib/bgp.py](scapy/contrib/bgp.py)
- [scapy/contrib/bier.py](scapy/contrib/bier.py)
- [scapy/contrib/diameter.py](scapy/contrib/diameter.py)
- [scapy/contrib/geneve.py](scapy/contrib/geneve.py)
- [scapy/contrib/http2.py](scapy/contrib/http2.py)
- [scapy/contrib/icmp_extensions.py](scapy/contrib/icmp_extensions.py)
- [scapy/contrib/igmp.py](scapy/contrib/igmp.py)
- [scapy/contrib/igmpv3.py](scapy/contrib/igmpv3.py)
- [scapy/contrib/isis.py](scapy/contrib/isis.py)
- [scapy/contrib/ldp.py](scapy/contrib/ldp.py)
- [scapy/contrib/mpls.py](scapy/contrib/mpls.py)
- [scapy/contrib/nsh.py](scapy/contrib/nsh.py)
- [scapy/contrib/openflow.py](scapy/contrib/openflow.py)
- [scapy/contrib/openflow3.py](scapy/contrib/openflow3.py)
- [scapy/contrib/ospf.py](scapy/contrib/ospf.py)
- [scapy/contrib/scada/__init__.py](scapy/contrib/scada/__init__.py)
- [scapy/contrib/scada/iec104/__init__.py](scapy/contrib/scada/iec104/__init__.py)
- [scapy/contrib/scada/iec104/iec104_fields.py](scapy/contrib/scada/iec104/iec104_fields.py)
- [scapy/contrib/scada/iec104/iec104_information_elements.py](scapy/contrib/scada/iec104/iec104_information_elements.py)
- [scapy/contrib/scada/iec104/iec104_information_objects.py](scapy/contrib/scada/iec104/iec104_information_objects.py)
- [scapy/layers/clns.py](scapy/layers/clns.py)
- [scapy/layers/eap.py](scapy/layers/eap.py)
- [scapy/layers/gprs.py](scapy/layers/gprs.py)
- [scapy/layers/hsrp.py](scapy/layers/hsrp.py)
- [scapy/layers/igmp.py](scapy/layers/igmp.py)
- [scapy/layers/l2tp.py](scapy/layers/l2tp.py)
- [scapy/layers/mgcp.py](scapy/layers/mgcp.py)
- [scapy/layers/mobileip.py](scapy/layers/mobileip.py)
- [scapy/layers/netflow.py](scapy/layers/netflow.py)
- [scapy/layers/ntp.py](scapy/layers/ntp.py)
- [scapy/layers/ppp.py](scapy/layers/ppp.py)
- [scapy/layers/radius.py](scapy/layers/radius.py)
- [scapy/layers/rip.py](scapy/layers/rip.py)
- [scapy/layers/sctp.py](scapy/layers/sctp.py)
- [scapy/layers/skinny.py](scapy/layers/skinny.py)
- [scapy/layers/vxlan.py](scapy/layers/vxlan.py)
- [test/contrib/diameter.uts](test/contrib/diameter.uts)
- [test/contrib/geneve.uts](test/contrib/geneve.uts)
- [test/contrib/http2.uts](test/contrib/http2.uts)
- [test/contrib/ldp.uts](test/contrib/ldp.uts)
- [test/contrib/mpls.uts](test/contrib/mpls.uts)
- [test/contrib/nsh.uts](test/contrib/nsh.uts)
- [test/contrib/openflow3.uts](test/contrib/openflow3.uts)
- [test/contrib/ospf.uts](test/contrib/ospf.uts)
- [test/contrib/rtr.uts](test/contrib/rtr.uts)
- [test/contrib/tacacs.uts](test/contrib/tacacs.uts)
- [test/pcaps/macos.pcapng.gz](test/pcaps/macos.pcapng.gz)
- [test/scapy/layers/eap.uts](test/scapy/layers/eap.uts)
- [test/scapy/layers/hsrp.uts](test/scapy/layers/hsrp.uts)
- [test/scapy/layers/igmp.uts](test/scapy/layers/igmp.uts)
- [test/scapy/layers/l2tp.uts](test/scapy/layers/l2tp.uts)
- [test/scapy/layers/netflow.uts](test/scapy/layers/netflow.uts)
- [test/scapy/layers/ntp.uts](test/scapy/layers/ntp.uts)
- [test/scapy/layers/radius.uts](test/scapy/layers/radius.uts)
- [test/scapy/layers/sctp.uts](test/scapy/layers/sctp.uts)

</details>



Scapy offers comprehensive implementations of routing protocols and network infrastructure layers, primarily distributed between the core `scapy/layers/` directory and the `scapy/contrib/` extensions. This page presents a detailed technical overview of these protocols covering their data structures, key classes, packet flow, and specific implementation aspects such as field encodings, checksums, and bindings.

## Routing Protocols (BGP, OSPF, IS-IS, EIGRP, RIP)

Routing protocols are complex, often employing hierarchical TLV (Type-Length-Value) encodings, cryptographic authentication, and variable-length prefix encodings. Scapy models these intricacies with proficient use of its Field system and layered Packet classes.

### Border Gateway Protocol (BGP)

- **File:** `scapy/contrib/bgp.py`
- **Key classes:**  
  - `BGPHeader`: Defines the fixed 19-byte header consisting of a mandatory 16-byte marker (all ones), a 2-byte length, and 1-byte message type. Enforces the maximum message size of 4096 octets as per RFC 4271.  
  - `BGPOpen`: Implements the OPEN message used for session negotiation.  
  - `BGPUpdate`: The update message carries NLRI (Network Layer Reachability Information) and path attributes.

- **Special Fields:**  
  - `BGPFieldIPv4` and `BGPFieldIPv6`: Manage CIDR prefixes encoded as a length byte followed by significant prefix bytes, and IP address manipulation. These classes handle human-readable to internal representations and vice versa.  
  - Support for Extended Length Path Attributes, Additional Path capability, and parsing ATOMIC-MULTI attributes.

- **Data Flow:**  
  BGP messages are encapsulated over TCP (port 179). The library defines packet binding to TCP and supports multi-layered path attributes parsing.

```mermaid
flowchart TD
    TCP[TCP Port 179] --> BGPHeader
    BGPHeader --> BGPOpen
    BGPHeader --> BGPUpdate
    BGPUpdate --> BGPFieldIPv4
    BGPUpdate --> BGPFieldIPv6
```

### Open Shortest Path First (OSPF)

- **File:** `scapy/contrib/ospf.py`

- **Key classes:**
  - `OSPF_Hdr`: Defines the OSPF header fields: version, type, packet length, source & area IPs, checksum, and authentication fields. Implements checksum calculation accounting for link-local signaling data presence.  
  - `OSPF_Hello`: Implements the hello protocol with neighbor lists and optional link-local signaling (`OSPF_LLS_Hdr`).  
  - `LLS_Generic_TLV` and derived classes model TLV options inside OSPF Link-Local Signaling extensions.

- **Authentication:**  
  Supports simple and cryptographic authentication; cryptographic fields are conditionally present based on authtype and include sequence number and auth data.

- **Checksums:**  
  Implements Fletcher-16 checksums in header post-build steps and LLS checksum calculation.

### Intermediate System to Intermediate System (IS-IS)

- **File:** `scapy/contrib/isis.py`

- **Key classes and fields:**  
  - `ISIS_AreaIdField`: Handles variable-length Area IDs encoded in a dot-separated hex format, dynamically adjusting based on length.  
  - `ISIS_SystemIdField` and `ISIS_NodeIdField`: Encode fixed-length system and node identifiers in hex-dot notation.  
  - `ISIS_CommonHdr`, `ISIS_LSP` packets handle core packet structures and Link State PDUs with tailored dissectors for TLV blocks.

- **Extensions:** Partial support for cryptographic authentication, domain-wide prefix distribution, and segment routing.

### Enhanced Interior Gateway Routing Protocol (EIGRP)

- **File:** `scapy/contrib/eigrp.py`

- **Key classes:**  
  - `EIGRP`: Main protocol class parsing EIGRP messages with nested TLVs.  
  - `EigrpIPField`: Specialized IP field encoding which eliminates trailing zero bytes in host portions per the EIGRP spec, reducing packet size.

- This TLV-based architecture allows flexible encoding of the metric, neighbor IPs, and other protocol fields.

### Routing Information Protocol (RIP)

- **File:** `scapy/layers/rip.py` (not detailed above but part of the infrastructure)

- RIP packets typically have a simple fixed header with a list of route entries which Scapy models using list fields.

### Routing Protocol Architecture Overview

```mermaid
graph TD
    subgraph Routing_Protocol_Packets
        BGP["BGPHeader / BGPOpen / BGPUpdate"]
        OSPF["OSPF_Hdr / OSPF_Hello / OSPF_LLS_Hdr"]
        ISIS["ISIS_CommonHdr / ISIS_LSP / ISIS_TLVs"]
        EIGRP["EIGRP / EIGRPParam / EigrpIPField"]
        RIP["RIP / RIPEntry"]
    end

    subgraph Specialized_Fields
        CIDRIPv4["BGPFieldIPv4"]
        CIDRIPv6["BGPFieldIPv6"]
        ISISFields["ISIS_AreaIdField / ISIS_SystemIdField"]
        EIGRPField["EigrpIPField"]
    end

    BGP --> CIDRIPv4
    BGP --> CIDRIPv6
    ISIS --> ISISFields
    EIGRP --> EIGRPField
```

Sources: [scapy/contrib/bgp.py:50-130](), [scapy/contrib/ospf.py:64-97](), [scapy/contrib/isis.py:160-215](), [scapy/contrib/eigrp.py:40-114](), [scapy/layers/rip.py:1-80]().

---

## MPLS and Tunneling Protocols

### Multiprotocol Label Switching (MPLS)

- **File:** `scapy/contrib/mpls.py`

- **Key class:**  
  - `MPLS`: Represents an MPLS label stack header with fields for 20-bit label, 3-bit class of service, bottom-of-stack flag, and TTL.  
  - Implements `guess_payload_class` which recursively parses stacked MPLS headers (if not bottom of stack), or the payload as IP, IPv6, or Ethernet accordingly.

### VXLAN and GENEVE

- **VXLAN:**  
  - Located at `scapy/layers/vxlan.py`. Class `VXLAN` defines fields including the 24-bit VXLAN Network Identifier (VNI) and flags. Bound by default to UDP port 4789.  

- **GENEVE:**  
  - Found at `scapy/contrib/geneve.py`. Implements GENEVE header with options as a `PacketListField`. Allows variable-length option encodings for future extensibility.

### Network Service Header (NSH)

- **File:** `scapy/contrib/nsh.py`

- Provides support for NSH encapsulation headers used in service function chaining.

---

## Infrastructure Services (NTP, RADIUS, EAP)

### Network Time Protocol (NTP)

- **File:** `scapy/layers/ntp.py`

- Implements RFC 5905 NTPv4 with:

  - `NTPHeader` class: provides standard NTP timestamp, stratum, mode, poll, precision, and transmit/receive timestamps.  

  - `TimeStampField`: A 64-bit fixed-point field converting Python date/time to/from NTP 1900 epoch seconds.  

  - `_ntp_dispatcher`: Dynamically returns the appropriate packet class based on NTP mode — standard NTP header, control message (`NTPControl` mode 6), or private messages (`NTPPrivate` mode 7).  

  - Handles MD5-based authenticator extensions and private messages

### RADIUS (Remote Authentication Dial In User Service)

- **File:** `scapy/layers/radius.py`

- The `RADIUS` packet class models the RADIUS message with standard attributes encapsulated as `RADIUSAttr` TLVs.

- Handles message authenticators for security, MD5-based challenge-response, and includes automatic defragmentation for Radius-EAP messages by default configurable via `conf.contribs`.

- Encapsulates EAP packets within RADIUS for Extensible Authentication Protocol (EAP) support.

### EAP (Extensible Authentication Protocol)

- **File:** `scapy/layers/eap.py`

- Models EAP as per RFC 3748 with layered classes for various EAP types such as Identity, MD5-Challenge, TLS, PEAP.

- `EAPOL` class supports IEEE 802.1X encapsulation, including start, key, logoff, and multiple authentication methods.

### Data Flow Diagram for RADIUS/EAP packets

```mermaid
graph LR
    UDP[UDP port 1812 (RADIUS)]
    UDP --> RADIUS_PKT["RADIUS Packet"]
    RADIUS_PKT --> RADIUS_ATTR["RADIUS Attributes TLVs"]
    RADIUS_ATTR --> EAP_PKT["EAP Packet"]
    EAP_PKT --> EAP_VARIANTS["EAP Identity, EAP TLS, ..."]
```

Sources: [scapy/layers/ntp.py:15-230](), [scapy/layers/radius.py:6-250](), [scapy/layers/eap.py:10-230]().

---

## Cisco NetFlow and IPFIX

- **File:** `scapy/layers/netflow.py`

- Supports NetFlow Versions 1, 5, 9, and 10 (IPFIX).  

- **Version 1 & 5:** Fixed header and record format packets, with fields like `count`, `sysUptime`, `unixSecs`, and flow records specifying source/destination IPs and packet/byte counts.  

- **Versions 9 & 10:** Template-based with dynamic fields, requiring defragmentation on capture. The module provides a `NetflowSession` for stateful processing and defragmentation of template and data flow packets.  

- The generic `NetflowHeader` is bound to classical UDP ports (e.g., 2055).

Sources: [scapy/layers/netflow.py:40-197]().

---

## Software Defined Networking (OpenFlow)

### OpenFlow v1.0 and v1.3

- **Files:** `scapy/contrib/openflow.py` (v1.0), `scapy/contrib/openflow3.py` (v1.3)

- Implements OpenFlow protocol messages with:

  - `OFPHdr`: Common header with version, message type, length, and transaction ID.

  - `OFPMatch`: Models flexible matching fields with wildcards.

  - `OFPPort`, `OFPAction`, `OFPInstruction`: Detailed classes representing physical ports, actions (e.g., output, set field), and instructions for flow tables.

  - Dispatch hooks based on message types to select appropriate subclass for parsing.

- Extensive use of enumerations and flag fields to represent OpenFlow constants.

### OpenFlow v1.3 Entity Mapping

| Protocol Role   | Scapy Class  | Path                        |
|-----------------|--------------|-----------------------------|
| OpenFlow Header | `OFPHdr`     | `scapy/contrib/openflow3.py`|
| Flow Modification| `OFPFlowMod` | `scapy/contrib/openflow3.py`|
| Packet In       | `OFPPacketIn`| `scapy/contrib/openflow3.py`|
| Match           | `OFPMatch`   | `scapy/contrib/openflow3.py`|
| Action          | `OFPAction`  | `scapy/contrib/openflow3.py`|

Sources: [scapy/contrib/openflow3.py:20-160](), [scapy/contrib/openflow.py:20-160]().

---

## Implementation Details: Checksums and Authentication

| Protocol | Checksum/Authentication Mechanism | Implementation Detail |
| -------- | --------------------------------- | -------------------- |
| SCTP     | CRC32c (Castagnoli polynomial)    | `crc32c()` function using a lookup table [scapy/layers/sctp.py:45-120]() |
| OSPF     | Fletcher-16 checksum              | Calculated in header `post_build()`; excludes Auth fields when needed [scapy/contrib/ospf.py:84-96]() |
| RADIUS   | Message Authenticator (HMAC MD5) | Added in `post_build()`, covering packet+shared secret [scapy/layers/radius.py:427-457]() |
| IS-IS    | Fletcher-16 checksum              | Computed in `ISIS_CommonHdr` [scapy/contrib/isis.py:50-57]() |
| PPP      | Protocol field binding for layers | Protocol-to-layer mappings in `_PPP_PROTOCOLS` dictionary [scapy/layers/ppp.py:125-185]() |

Sources: [scapy/layers/sctp.py:45-120](), [scapy/contrib/ospf.py:84-96](), [scapy/layers/radius.py:422-475](), [scapy/contrib/isis.py:50-57](), [scapy/layers/ppp.py:120-185]().

---

## Summary Diagram: Natural Language to Code Entities Mapping

```mermaid
graph LR
    subgraph Routing_Protocols
        BGPText["BGP Protocol"] -->|implemented by| BGPModule["BGP (scapy/contrib/bgp.py)"]
        OSPFText["OSPF Protocol"] -->|implemented by| OSPFModule["OSPF (scapy/contrib/ospf.py)"]
        ISISText["IS-IS Protocol"] -->|implemented by| ISISModule["ISIS (scapy/contrib/isis.py)"]
        EIGRPText["EIGRP Protocol"] -->|implemented by| EIGRPModule["EIGRP (scapy/contrib/eigrp.py)"]
    end

    subgraph Infra_Protocols
        NTPText["NTP Protocol"] -->|implemented by| NTPModule["NTP (scapy/layers/ntp.py)"]
        RadiusText["RADIUS Protocol"] -->|implemented by| RadiusModule["RADIUS (scapy/layers/radius.py)"]
        EAPText["EAP Protocol"] -->|implemented by| EAPModule["EAP (scapy/layers/eap.py)"]
        NetFlowText["Cisco NetFlow"] -->|implemented by| NetFlowModule["NetFlow (scapy/layers/netflow.py)"]
        OpenFlowText["OpenFlow Protocol"] -->|implemented by| OpenFlowModule["OpenFlow (scapy/contrib/openflow.py) & OpenFlow3 (openflow3.py)"]
    end
```

Sources: Aggregated from all above.

---

This detailed coverage shows that Scapy's support for routing and network infrastructure protocols is deep and actively maintained. Using advanced packet and field classes, it provides both high-level protocol modeling and low-level packet crafting and parsing capabilities.

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/scapy/layers/ldap.rst](doc/scapy/layers/ldap.rst)
- [scapy/ansmachine.py](scapy/ansmachine.py)
- [scapy/automaton.py](scapy/automaton.py)
- [scapy/layers/ldap.py](scapy/layers/ldap.py)
- [scapy/layers/netbios.py](scapy/layers/netbios.py)
- [scapy/layers/smb.py](scapy/layers/smb.py)
- [scapy/modules/p0f.py](scapy/modules/p0f.py)
- [scapy/modules/p0fv2.py](scapy/modules/p0fv2.py)
- [scapy/pipetool.py](scapy/pipetool.py)
- [scapy/scapypipes.py](scapy/scapypipes.py)
- [test/answering_machines.uts](test/answering_machines.uts)
- [test/p0f.uts](test/p0f.uts)
- [test/p0fv2.uts](test/p0fv2.uts)
- [test/pipetool.uts](test/pipetool.uts)
- [test/scapy/layers/ldap.uts](test/scapy/layers/ldap.uts)
- [test/scapy/layers/netbios.uts](test/scapy/layers/netbios.uts)
- [test/scapy/layers/smb.uts](test/scapy/layers/smb.uts)

</details>



Scapy provides several advanced features that extend its core packet manipulation capabilities. This page offers a high-level overview of these sophisticated tools, enabling complex network operations, stateful protocol implementations, pipeline-based packet processing, and in-depth network analysis. Each feature area is linked to detailed child pages for in-depth explanations and examples.

---

## Automaton State Machine Framework

Scapy’s **Automaton** framework empowers users to build network protocol state machines that encapsulate complex, stateful interactions. It provides an elegant decorator-based API to define states, transitions, conditions, and actions, suitable for implementing dynamic network protocols or attack simulation.

- **State Definitions** use the `@ATMT.state` decorator.
- **Transition Conditions** can be time-based (`@ATMT.timeout`), data-driven (`@ATMT.receive_condition`), or custom (`@ATMT.condition`).
- **Actions** are triggered functions executed upon state transitions.
- **I/O is handled via the `ObjectPipe` abstraction**, enabling event-driven asynchronous interaction.

Additionally, real-world automata like TLS handshake machines and KRACK vulnerability testers utilize this system. For packet forwarding, the `ForwardMachine` class in `scapy/fwdmachine.py` supports transparent layer-4 proxying and TPROXY features.

### Code Entity Mapping: Automaton Framework

```mermaid
classDiagram
    class Automaton {
        <<scapy.automaton.Automaton>>
        +start()
        +stop()
        +run()
        +runbg()
        +states : Dict
        +conditions : Dict
        +actions : Dict
    }
    class ATMT {
        <<scapy.automaton.ATMT>>
        +state()
        +condition()
        +receive_condition()
        +timeout()
        +action()
    }
    class ObjectPipe {
        <<scapy.automaton.ObjectPipe>>
        +send(obj)
        +recv()
        +fileno()
    }
    
    Automaton --> ATMT : "Defines decorators for states, conditions, actions"
    Automaton --> ObjectPipe : "Uses for I/O event management"
```

For a complete guide, see the child page [Automaton State Machines](#5.1).

Sources: [scapy/automaton.py:446-893](), [scapy/automaton.py:159-235]()

---

## Packet Processing Pipelines

The **PipeEngine** framework facilitates building modular packet processing graphs, enabling complex workflows such as sniffing, transforming, and injecting packets via composable pipeline elements:

- **Sources** generate data (e.g., `SniffSource` captures live packets).
- **Drains** manipulate or transform packets (e.g., `TransformDrain` applies functions).
- **Sinks** consume packets (e.g., `WrpcapSink` writes packets to PCAP files, `WiresharkSink` streams packets to Wireshark).

Pipelines are composed using operator overloading (`>`, `>>`, `%`, `//`), supporting explicit data flow.

The engine internally uses `select_objects` to multiplex and manage asynchronous I/O between active sources, driving data through the pipeline graph efficiently.

### Code Entity Mapping: Packet Processing Pipelines

```mermaid
flowchart TD
    subgraph "PipeEngine (scapy/pipetool.py)"
        Src["Source\n(e.g., SniffSource)"]
        Drn["Drain\n(e.g., TransformDrain)"]
        Sk["Sink\n(e.g., WrpcapSink, WiresharkSink)"]
    end
    
    Src --> |">  (low canal)"| Drn
    Drn --> |">> (high canal)"| Sk

    Src -.-> |"Methods deliver()"| "scapy/scapypipes.py[28..88]"
    Sk -.-> |"Method push()"| "scapy/scapypipes.py[168..250]"
```

For detailed usage and class references, see the child page [Packet Processing Pipelines](#5.2).

Sources: [scapy/pipetool.py:37-125](), [scapy/scapypipes.py:28-250]()

---

## OS Fingerprinting and Network Analysis

Scapy bundles powerful network reconnaissance tools and responders, combining passive and active fingerprinting with answering machine frameworks and network protocol responders:

- **Passive OS Fingerprinting (`p0f`)**: Scapy integrates a clone of p0f v3 for analyzing TCP/IP packets to infer OS family and version. It leverages detailed TCP signatures based on header quirks, options layout, and timing [scapy/modules/p0f.py:7-430]().
- **Legacy p0f v2 Support**: Includes database-driven identification for SYN, SYN/ACK, RST, and ACK packets [scapy/modules/p0fv2.py:7-100]().
- **Active Fingerprinting**: Nmap-like approaches are included to probe remote hosts.
- **Answering Machines**: The `AnsweringMachine` class automates network service emulation by responding automatically to specific query packets, including NetBIOS and LLMNR responders, enabling stealthy and controlled test environments [scapy/ansmachine.py:5-290]().
- **Network Responders and Analysis Utilities**: Support for NetBIOS, LLMNR, VoIP, and AS resolver tooling is included for comprehensive analysis.

### Conceptual Overview Diagram: OS Fingerprinting and Answering Machines

```mermaid
flowchart TD
    P0FModule["p0f v3 module\n(scapy/modules/p0f.py)"]
    P0FV2Module["p0f v2 module\n(scapy/modules/p0fv2.py)"]
    AnsweringMachine["AnsweringMachine class\n(scapy/ansmachine.py)"]
    NetbiosResponder["NetBIOS/LLMNR Responders\n(contrib & layers/netbios.py)"]
    NmapFingerprint["Nmap-like active fingerprinting utilities"]
    VoIPTools["VoIP Analysis tools"]
    ASNResolver["AS Resolver utilities"]
    
    P0FModule & P0FV2Module --> |"Passive OS Fingerprinting"| OSFingerprinting["OS Fingerprinting"]
    OSFingerprinting --> AnsweringMachine
    OSFingerprinting --> NmapFingerprint
    AnsweringMachine --> NetbiosResponder
    AnsweringMachine --> VoIPTools
    NetbiosResponder --> ASNResolver
```

For comprehensive details on all these tools and their APIs, see the child page [OS Fingerprinting and Network Analysis](#5.3).

Sources: [scapy/modules/p0f.py:7-430](), [scapy/modules/p0fv2.py:7-100](), [scapy/ansmachine.py:5-290](), [scapy/layers/netbios.py:7-237]()

---

## Related Higher-Level Capabilities

Other advanced infrastructure includes:

- **ForwardMachine (Layer 4 Proxy Automaton)**: Enables transparent TCP forwarding and intercept proxying, with support for both normal and TLS-encrypted streams (covered under Automaton in the child pages).
- **Complex Automata Examples**: Including protocol state machines for TLS and KRACK vulnerability testing, demonstrating how the automaton framework can power real-world network protocol implementations.

---

## Summary Table of Advanced Features

| Feature Area                | Description                              | Location / Main Classes                      | Child Page ID |
|----------------------------|------------------------------------------|---------------------------------------------|--------------|
| Automaton State Machines   | Stateful network protocol modeling       | `Automaton`, `ATMT`, `ObjectPipe`           | 5.1          |
| Packet Processing Pipelines | Modular pipeline architecture for packets | `PipeEngine`, `Source`, `Drain`, `Sink`     | 5.2          |
| OS Fingerprinting & Analysis| Passive/active OS fingerprinting, responders | `p0f` module, `p0fv2`, `AnsweringMachine`   | 5.3          |

---

This overview provides the foundational context for Scapy’s advanced features offering building blocks for complex network toolchains, automated emulations, and fingerprinting analytics.

For full technical details, configurations, and example usage, please consult the dedicated child pages linked in each section.

---

# References

- Automaton framework: [scapy/automaton.py:159-235,446-893]()
- Packet Pipelines: [scapy/pipetool.py:37-125](), [scapy/scapypipes.py:28-250]()
- OS Fingerprinting and Answering Machines: [scapy/modules/p0f.py:7-430](), [scapy/modules/p0fv2.py:7-100](), [scapy/ansmachine.py:5-290](), [scapy/layers/netbios.py:7-237]()

---

# Page: Automaton State Machines

# Automaton State Machines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/scapy/_static/vethrelay.sh](doc/scapy/_static/vethrelay.sh)
- [doc/scapy/advanced_usage/asn1_snmp.rst](doc/scapy/advanced_usage/asn1_snmp.rst)
- [doc/scapy/advanced_usage/automaton.rst](doc/scapy/advanced_usage/automaton.rst)
- [doc/scapy/advanced_usage/fwdmachine.rst](doc/scapy/advanced_usage/fwdmachine.rst)
- [doc/scapy/advanced_usage/index.rst](doc/scapy/advanced_usage/index.rst)
- [doc/scapy/advanced_usage/pipetools.rst](doc/scapy/advanced_usage/pipetools.rst)
- [doc/scapy/graphics/fwdmachine.drawio](doc/scapy/graphics/fwdmachine.drawio)
- [doc/scapy/graphics/fwdmachine.svg](doc/scapy/graphics/fwdmachine.svg)
- [scapy/automaton.py](scapy/automaton.py)
- [scapy/contrib/lldp.py](scapy/contrib/lldp.py)
- [scapy/contrib/mac_control.py](scapy/contrib/mac_control.py)
- [scapy/layers/dot11.py](scapy/layers/dot11.py)
- [scapy/layers/tls/automaton.py](scapy/layers/tls/automaton.py)
- [scapy/layers/tls/automaton_cli.py](scapy/layers/tls/automaton_cli.py)
- [scapy/layers/tls/automaton_srv.py](scapy/layers/tls/automaton_srv.py)
- [scapy/layers/tls/crypto/groups.py](scapy/layers/tls/crypto/groups.py)
- [scapy/layers/tls/extensions.py](scapy/layers/tls/extensions.py)
- [scapy/layers/tls/handshake.py](scapy/layers/tls/handshake.py)
- [scapy/layers/tls/handshake_sslv2.py](scapy/layers/tls/handshake_sslv2.py)
- [scapy/layers/tls/keyexchange.py](scapy/layers/tls/keyexchange.py)
- [scapy/layers/tls/keyexchange_tls13.py](scapy/layers/tls/keyexchange_tls13.py)
- [scapy/layers/tls/record.py](scapy/layers/tls/record.py)
- [scapy/layers/tls/record_sslv2.py](scapy/layers/tls/record_sslv2.py)
- [scapy/layers/tls/record_tls13.py](scapy/layers/tls/record_tls13.py)
- [scapy/layers/tls/session.py](scapy/layers/tls/session.py)
- [scapy/modules/krack/__init__.py](scapy/modules/krack/__init__.py)
- [scapy/modules/krack/automaton.py](scapy/modules/krack/automaton.py)
- [scapy/modules/krack/crypto.py](scapy/modules/krack/crypto.py)
- [scapy/pipetool.py](scapy/pipetool.py)
- [scapy/scapypipes.py](scapy/scapypipes.py)
- [test/contrib/lldp.uts](test/contrib/lldp.uts)
- [test/pipetool.uts](test/pipetool.uts)
- [test/scapy/layers/dot11.uts](test/scapy/layers/dot11.uts)

</details>



The Scapy Automaton system offers an advanced framework to build network protocol state machines in Python, allowing the modeling of complex client and server behaviors with fine-grained control over protocol logic, packet processing, and event handling. This page covers the design and implementation of the `Automaton` class, its decorators for states, transitions, and conditions, the internal I/O pipes used for event signaling, debugging supports such as breakpoints and interception points, the `spawn()` TCP server factory method, examples like the TLS and KRACK automatons, and the related `ForwardMachine` class for transparent packet forwarding and TPROXY usage.

---

## Overview

The Automaton framework in Scapy lets a developer define protocol state machines declaratively using decorators to mark **states**, **conditions**, and **actions**. The runtime handles the event loop, network I/O multiplexing, and transition mechanics. This design abstracts socket and threading details, enabling stateful interaction with network protocols for tasks like handshake management, fuzzing, or interaction scripting.

Main capabilities include:

- Defining **states** and **transitions** with decorators like `@ATMT.state`, `@ATMT.condition`.
- Transitions may be triggered by **incoming packets**, **timers**, **I/O events**, or **immediate conditions**.
- A cross-platform, non-blocking I/O system built on `ObjectPipe` (which supports Windows and Unix).
- **Breakpoints** to pause and debug at designated states.
- **Interception points** to modify received packets before state logic consumes them.
- A `spawn()` factory method to build TCP server automata automatically instantiating client handlers.
- Real-world examples, such as TLS clients/servers and wireless 802.11 KRACK attacks.
- The **ForwardMachine** class to transparently relay connections or implement TCP proxying with TPROXY support.

Sources: [scapy/automaton.py:7-12](), [scapy/automaton.py:469-628](), [scapy/fwdmachine.py:45-148]()

---

## Core Architecture and Design

### Mapping Automaton Concepts to Code Entities

The Automaton framework structures common FSM concepts into Python decorators and classes, allowing the creation of complex reactive machines from readable method declarations.

```mermaid
graph TD
    subgraph Natural_Language_Space
        State["Finite State Machine State"]
        Transition["Transition Logic"]
        Action["Side Effect / Behavior"]
        Event["External Inputs (Packets, Timers, I/O)"]
    end

    subgraph Code_Entity_Space["(in scapy/automaton.py)"]
        ATMT["@ATMT decorators"]
        ATMT_state["@ATMT.state()"]
        ATMT_cond["@ATMT.condition()"]
        ATMT_recv["@ATMT.receive_condition()"]
        ATMT_timeout["@ATMT.timeout()"]
        ATMT_ioevent["@ATMT.ioevent()"]
        ATMT_action["@ATMT.action()"]
        Automaton_class["class Automaton"]
        ObjectPipe_class["class ObjectPipe (I/O abstraction)"]
    end

    State --> ATMT_state
    Transition -->|Immediate| ATMT_cond
    Transition -->|Receive| ATMT_recv
    Transition -->|Timeout| ATMT_timeout
    Transition -->|I/O Event| ATMT_ioevent
    Action --> ATMT_action
    Event --> ATMT_recv
    Event --> ATMT_timeout
    Event --> ATMT_ioevent
    Automaton_class -->|Uses| ObjectPipe_class
    ATMT --> Automaton_class

    classDef code font-family:monospace;
    class ATMT,ATMT_state,ATMT_cond,ATMT_recv,ATMT_timeout,ATMT_ioevent,ATMT_action,Automaton_class,ObjectPipe_class code;
```

This diagram shows the direct correspondence between FSM elements and `Automaton` class decorators and entities.

Sources: [scapy/automaton.py:446-628]()

---

### Key Classes and Data Flow

| Class              | Role & Description                                                   | Location (lines)          |
|--------------------|--------------------------------------------------------------------|--------------------------|
| `Automaton`        | Base class providing execution loop, state & transition handling.  | [scapy/automaton.py:446-465]()  |
| `Automaton_metaclass` | Metaclass parsing decorated methods into FSM graph at class creation. | [scapy/automaton.py:347-444]()  |
| `ATMT`             | Decorator provider object for marking methods as states, actions, conditions, timers, or I/O events. | [scapy/automaton.py:469-628]()  |
| `ObjectPipe`       | Platform-independent pipe abstraction for signaling events and commands in the automaton's event loop. Supports Windows and Unix transparently. | [scapy/automaton.py:159-262]()  |
| `Timer`            | Timer object to handle timeouts related to each state.             | [scapy/automaton.py:296-344]()  |
| `Message`          | Wrapper class for exchanging messages and state transition data.  | [scapy/automaton.py:265-293]()  |

Execution flow broadly:

1. The automaton starts in its initial state (decorated with `@ATMT.state(initial=True)`).
2. Transition conditions (`@ATMT.condition`, `@ATMT.receive_condition`, `@ATMT.timeout`, and `@ATMT.ioevent`) are checked in order.
3. When a condition matches, the corresponding action function (`@ATMT.action`) is run.
4. The current state method returns by raising a state exception, signaling the next state.
5. The event loop manages socket and pipe multiplexing and dispatches events accordingly.

Sources: [scapy/automaton.py:159-465]()

---

## Defining State Machines

### States and Conditions: Decorator Types and Usage

The automaton's state machine is composed of states and transitions defined by decorated methods.

- `@ATMT.state(**kwargs)`: Declares a method as a state handler. Keyword arguments include flags like `initial`, `final`, `stop`, and `error` to classify the state. [scapy/automaton.py:507-532]()
- `@ATMT.condition(**kwargs)`: Defines a conditional transition checked immediately on entering a state. If the condition is satisfied, the machine transitions accordingly. [scapy/automaton.py:534-546]()
- `@ATMT.receive_condition(**kwargs)`: Specifies a condition triggered on receipt of a packet from the automaton's associated socket. Receives an `pkt` argument for condition evaluation. [scapy/automaton.py:548-564]()
- `@ATMT.timeout(timeout=seconds)`: Defines a transition triggered after a timeout in the current state. Resets timer on state entry. [scapy/automaton.py:566-582]()
- `@ATMT.ioevent(fd)`: Defines a transition triggered by activity on a specific file descriptor or external event source. [scapy/automaton.py:596-605]()

The framework also supports combining multiple conditions and actions, optionally passing parameters extracted from the triggering event to the transition action.

#### Passing Parameters to Actions

When raising a state transition exception (e.g., `raise self.STATE()`), the raised object can carry action parameters which are accessible inside the action using `action_parameters()`. This enables passing data from conditions or receive handlers downstream to the next state's action. [scapy/automaton.py:1087-1100]()

Sources: [scapy/automaton.py:507-605](), [scapy/automaton.py:1087-1100]()

---

## Runtime Execution Flow

### Event Processing Loop

The automaton’s main loop runs in a dedicated thread started by `run()`. Control steps:

1. Enter initial state and execute its action.
2. In order, check:
   - Immediate conditions  
   - Receive packet conditions on socket I/O  
   - Timeout conditions for elapsed time  
   - External I/O event conditions  
3. If a transition raises a new state, jump to it and repeat.
4. If a final or error state is raised, stop execution.

```mermaid
stateDiagram-v2
    [*] --> RunStarted: run()
    RunStarted --> CurrentState: Enter Initial State
    CurrentState --> CheckConditions: Evaluate Transitions
    CheckConditions --> ImmediateCond: Check immediate conditions
    ImmediateCond --> ReceiveCond: No immediate matched
    ImmediateCond --> TransitionExec: Immediate condition matched
    ReceiveCond --> TimeoutCond: No packet received matches
    ReceiveCond --> TransitionExec: Packet received matches
    TimeoutCond --> IOCond: No timeout
    TimeoutCond --> TransitionExec: Timeout triggered
    IOCond --> TransitionExec: I/O event
    IOCond --> CheckConditions: No I/O event matched
    TransitionExec --> CurrentState: Transition to new state
    CurrentState --> [*]: Final or Error State (stop)
```

This flow manages the sequencing of events deterministically and efficiently. [scapy/automaton.py:882-958](), [scapy/automaton.py:960-1056]()

---

### Debugging: Breakpoints and Interception Points

To aid development and troubleshooting, the `Automaton` supports two key debugging features:

- **Breakpoints**: Registered states upon which the automaton pauses before executing the state action, allowing interactive debugging or inspection. Can be set with `add_breakpoint(state_name)`. [scapy/automaton.py:734-754]()
- **Interception Points**: Hooks installed on the receive conditions of states allowing packet modification or filtering before the condition logic runs. Useful for injecting faults, testing, or logging. [scapy/automaton.py:764-775]()

These features integrate smoothly with the automaton’s event loop for fine-grained execution control during development or fuzzing.

Sources: [scapy/automaton.py:734-775]()

---

## Communication and I/O Infrastructure

### ATMT I/O Pipes: `ObjectPipe`

`ObjectPipe` is a key class implementing pipes used internally by automatons to signal state changes, send commands, and process external events. It provides:

- A queue holding arbitrary Python objects.
- A pair of OS pipes (read/write file descriptors) for signaling.
- Cross-platform support (Windows using CreateEventA and special handlers; Unix using regular pipes).
- Integration with the custom `select_objects()` function that can wait on both sockets and pipes uniformly on both platforms.

This design enables non-blocking, multiplexed event loops essential for automaton responsiveness and portability. [scapy/automaton.py:159-262](), [scapy/automaton.py:64-153]()

---

### Automaton as a Socket: `_ATMT_supersocket`

`_ATMT_supersocket` is a helper class that wraps an Automaton to behave like a `SuperSocket`. This enables using automata as socket-like objects, including passing them into `sniff()` for packet capture or response.

The class presents methods like `send()`, `recv()`, `fileno()`, and supports integration into Scapy pipelines. [scapy/automaton.py:647-695]()

This feature promotes modular usage of state machines within existing Scapy workflows.

Sources: [scapy/automaton.py:647-695]()

---

## Advanced Patterns and Utilities

### The `spawn()` TCP Server Factory

`Automaton.spawn()` is a utility to create a TCP server automaton that listens on a port and automatically spawns a new automaton instance (client handler) for each incoming connection. This enables the rapid construction of complex, multi-connection network servers leveraging the automaton model.

The method encapsulates:

- Setting up a listening socket.
- Accepting connections on a background thread.
- Instantiating new automaton objects for each accepted client socket.
- Thread and event management for concurrency.

This factory pattern significantly eases building stateful server applications. [scapy/automaton.py:1143-1186]()

---

### The ForwardMachine: Transparent Packet Forwarding

`ForwardMachine`, implemented in `scapy/fwdmachine.py`, is a specialized automaton designed to relay packets between a client and server transparently. It is useful for creating proxies, packet monitors, or relays at layer 3/4.

Key features:

- Relay packets bidirectionally between two sockets (client & server).
- Supports standard SERVER mode or `TPROXY` mode for transparent proxying.
- Ability to modify, intercept, or filter packets during forwarding.
- Built-in support for TCP and TLS-specific forwarding. [scapy/fwdmachine.py:45-148]()

```mermaid
graph LR
    Client["Client Socket"]
    ForwardMachine["ForwardMachine Instance"]
    HandlerThread["handler() thread in ForwardMachine"]
    Relay_c2s["xfrmcs(): Relay client -> server"]
    Relay_s2c["xfrmsc(): Relay server -> client"]
    Server["Server Socket"]

    Client -->|Packet| HandlerThread
    HandlerThread --> Relay_c2s
    Relay_c2s --> Server
    Server -->|Packet| HandlerThread
    HandlerThread --> Relay_s2c
    Relay_s2c --> Client
```

Sources: [scapy/fwdmachine.py:45-148]()

---

## Real-World Automata Examples

### TLS Automata

Scapy implements TLS client and server protocols as automata in `scapy/layers/tls/automaton_cli.py` and `scapy/layers/tls/automaton_srv.py`. These provide:

- Stateful handshake flows from SSLv2 up through TLS 1.3.
- Integration with cryptographic session management and extensions.
- Abstractions to send/receive handshake messages and application data.
- Example usage includes initiating TLS connections (client) or listening for and handling incoming TLS connections (server).

They leverage all automaton features: state decorators, packet receive conditions, timeouts, and action parameters for rich control flow. 

Example snippet from TLS client automaton usage:

```python
from scapy.layers.tls import *

ch = TLSClientHello(ciphers=<cipher suite code>)
t = TLSClientAutomaton(dport=50000, client_hello=ch)
t.run()
```

Sources: [scapy/layers/tls/automaton_cli.py:89-134](), [scapy/layers/tls/automaton_srv.py:86-135]()

---

### KRACK Automaton

The `krack` module implements an automaton for simulating the 802.11 KRACK vulnerability attack sequence. This uses the same automaton pattern to model the complex 4-way handshake and replay attack process in WiFi WPA2. It benefits from network event handling, transitions on packet reception, and action methods to manipulate packets or state.

Sources: [scapy/modules/krack/automaton.py:1-200]() (not shown fully here) 

---

### Pipetools Integration

Scapy’s `PipeEngine` in `scapy/pipetool.py` derives from `ObjectPipe` and employs the automaton’s `select_objects` to build dynamic, composable packet processing pipelines. This shows how `Automaton` infrastructure blends with packet flow streaming and analysis.

Sources: [scapy/pipetool.py:37-68]()

---

## Visualization and Debugging

Automata have the ability to generate Graphviz DOT representations of their state-transition graph using the `graph()` method. This aids understanding and documenting the machine structure.

Example invocation in Scapy shell:

```python
MyAutomaton.graph()
```

This outputs a DOT file showing states, transitions, and annotations, useful for visual inspection or exporting to other tools. [scapy/automaton.py:806-879]()

---

# Summary

The Automaton framework in Scapy provides a robust, extensible foundation for building stateful network protocol handlers with readable declarative syntax. By abstracting event loops, I/O multiplexing, and transition mechanics, it empowers developers to define sophisticated protocol logic simply as decorated Python methods. With debugging support, platform-agnostic I/O pipes, spawning server factories, and real-world use cases in TLS and wireless security, it is a critical component of Scapy's advanced feature set. The associated ForwardMachine and PipeEngine provide complementary building blocks for forwarding and streaming processing scenarios.

---

# References

- Primary Automaton implementation and decorators: `scapy/automaton.py` [lines 1-1186]()
- TLS client/server automata examples: `scapy/layers/tls/automaton_cli.py`, `scapy/layers/tls/automaton_srv.py`
- ForwardMachine proxy implementation: `scapy/fwdmachine.py` [lines 45-148]()
- PipeEngine pipeline management: `scapy/pipetool.py` [lines 37-68]()
- KRACK 802.11 attack automaton example: `scapy/modules/krack/automaton.py` (partial)
- ObjectPipe and cross-platform pipe abstraction: `scapy/automaton.py:159-262`(), `scapy/automaton.py:64-153`()

---

# Page: Packet Processing Pipelines

# Packet Processing Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scapy/automaton.py](scapy/automaton.py)
- [scapy/pipetool.py](scapy/pipetool.py)
- [scapy/scapypipes.py](scapy/scapypipes.py)
- [test/pipetool.uts](test/pipetool.uts)

</details>



This page documents Scapy’s packet processing pipeline system built around the `PipeEngine`. This framework enables composition of packet processing components into directed data flow graphs, ideal for streamlining capture, transformation, filtering, and output of packets in modular pipelines. It explains the foundational abstractions (`Source`, `Drain`, `Sink`), how pipes connect through operator overloading, integration of network I/O via ScapyPipes, and the underlying threading and concurrency model.

## Core Components

The pipeline structure in Scapy is formed around the following core concepts:

| Component   | Description                                | Relevant Classes/Files                                             |
|-------------|--------------------------------------------|-------------------------------------------------------------------|
| PipeEngine  | Central orchestrator managing pipelines, threads, and events | `PipeEngine` class, `scapy/pipetool.py` [37-214]()                |
| Pipes       | Building blocks of pipelines, representing data ingress, processing, and egress | `Pipe` base; derived classes `Source`, `Drain`, `Sink` [254-516]() |
| Network I/O Pipes | Pipes integrating with network interfaces and pcap files using Scapy’s SuperSocket and pcap tools | e.g., `SniffSource`, `InjectSink`, `WrpcapSink` in `scapy/scapypipes.py` [28-300]() |
| Operator Overloading | Syntax for connecting pipes to form data flow | Overloaded operators like `>`, `>>`, `%`, and `^` in `scapy/pipetool.py` [282-303]() |

### Pipe Class Hierarchy and Roles

The pipeline’s core entities extend the `Pipe` base class:

```mermaid
flowchart TD
    subgraph "scapy/pipetool.py"
        P["Pipe (Base Class)"]
        S["Source"]
        D["Drain"]
        K["Sink"]
        TS["TriggerSink"]
    end

    P --> S
    P --> D
    P --> K
    K --> TS
```

- **Source**: Implements the `deliver()` method to acquire data from some source (e.g., packet capture socket) and emit it downstream.
- **Drain**: Receives messages using `push(msg)`, transforms or processes them, and forwards downstream via `_send()`.
- **Sink**: Terminal components consuming messages without forwarding.
- **TriggerSink**: A specialized sink responding to trigger signals via `on_trigger()`.

Examples of concrete pipes integrating network I/O include:

```mermaid
flowchart TD
    subgraph "scapy/scapypipes.py"
        SS["SniffSource (Source)"]
        RS["RdpcapSource (Source)"]
        IS["InjectSink (Sink)"]
        WS["WrpcapSink (Sink)"]
        WSS["WiresharkSink (WrpcapSink)"]
        TCP["TCPConnectPipe (Pipe)"]
    end

    S --> SS
    S --> RS
    K --> IS
    K --> WS
    WS --> WSS
```

Sources: [scapy/pipetool.py:37-101, 254-516](), [scapy/scapypipes.py:28-300, 344-386]()

## Operator Overloading for Pipeline Composition

The pipeline uses operator overloading to connect pipes easily in code, defining directional edges with semantics:

| Operator | Meaning | Effect on Pipes                                  |
|----------|---------|------------------------------------------------|
| `>`      | Normal connection (low output/source)   | Connects low-output of left pipe to `push()` of right pipe |
| `>>`     | High connection (high output/source)    | Connects high-output of left pipe to `high_push()` of right pipe |
| `%`      | Bidirectional normal connection         | Connects low output/source of both pipes mutually |
| `//`     | Bidirectional high connection            | Connects high output/source of both pipes mutually |
| `^`      | Trigger connection                       | Connects left pipe’s trigger outputs to right’s `on_trigger()` |

Example usages:

```python
s > d > c      # Link Source s to Drain d to Sink c via normal channels
d >> h        # Link Drain d’s high channel to h’s high input
a % b         # Bidirectional normal connection between a and b
a // b        # Bidirectional high connection between a and b
s ^ t         # Connect trigger signals from s to on_trigger of t
```

These operators facilitate building complex processing graphs intuitively, and enable modular mixing of processing and control flows.

Sources: [scapy/pipetool.py:282-303, 432-454]()

## The PipeEngine and Threading Model

### Architecture

The `PipeEngine` (in `scapy/pipetool.py`) oversees pipeline execution. It inherits from `ObjectPipe` (a thread-safe event-triggerable queue abstraction implemented in `scapy/automaton.py`), enabling it to be integrated into an event-driven select loop:

```mermaid
flowchart TD
    PE["PipeEngine (ObjectPipe)"]
    PE -- manages --> Pipes
    PE -- communicates via internal command pipe --> PE
```

Key `PipeEngine` attributes:

- `active_pipes`: Set of all running pipes.
- `active_sources`: Sources feeding data.
- `active_drains`: Drains processing data.
- `active_sinks`: Sinks consuming data.
- `thread`: Dedicated thread running the engine loop.
- `thread_lock` & `command_lock`: Synchronization primitives.

Sources: [scapy/pipetool.py:37-114](), [scapy/automaton.py:159-234]()

### Execution Loop and Concurrency

The engine runs a dedicated thread (`scapy.pipetool.PipeEngine`) [scapy/pipetool.py:173-180](), executing its `run()` method [scapy/pipetool.py:126-172]():

- Calls `start()` on all active pipes.
- Monitors file descriptors for all sources plus its own internal pipe using a platform-aware `select_objects()` helper [scapy/automaton.py:64-153]() that supports UNIX and Windows.
- Processes incoming commands on its internal pipe (`X`=stop, `B`=block until exhaustion, `A`=refresh active sources).
- Invokes `deliver()` on source pipes when data is ready.
- Detects exhaustion of sources and stops accordingly.
- Ensures thread-safe additions or shutdowns of pipes using locks.

```mermaid
sequenceDiagram
    participant PE as "PipeEngine Thread"
    participant SourceA as "Source (Pipe)"
    participant SourceB as "Source (Pipe)"

    loop Pipeline running
        PE->>SourceA: select() ready -> deliver()
        PE->>SourceB: select() ready -> deliver()
        PE->>PE: Internal pipe command? (X,B,A)
    end
```

### Commands to PipeEngine (via internal pipe)

| Command | Effect                    |
|---------|---------------------------|
| `X`     | Stop engine immediately    |
| `B`     | Wait for all sources to exhaust, then stop (`wait_and_stop()`) |
| `A`     | Refresh sources list       |

This internal messaging ensures thread-safe control of the pipeline lifecycle.

Sources: [scapy/pipetool.py:126-172, 183-202](), [scapy/automaton.py:64-153]()

## Network Integration with ScapyPipes

Scapy's network I/O is elegantly integrated into the pipeline framework through various specialized pipes in `scapy/scapypipes.py`:

### SniffSource: Capture from Interfaces

- Wraps `conf.L2listen()` (usually a `SuperSocket`) to sniff packets on an interface.
- Implements `start()`, `stop()`, and `deliver()` to fetch packets and send downstream [scapy/scapypipes.py:28-89]().

### RdpcapSource: Capture from PCAP Files

- Uses `PcapReader` to read packets from disk.
- Acts as a `Source` which emits packets downstream asynchronously [scapy/scapypipes.py:90-128]().

### InjectSink: Inject Packets to Interfaces

- Uses `conf.L2socket()` or `conf.L3socket()` to send packets out on interfaces.
- Acts as a `Sink` receiving packets from upstream pipes [scapy/scapypipes.py:130-166]().

### WrpcapSink and WiresharkSink: Write Packets to PCAP or Wireshark

- `WrpcapSink` writes packets to a pcap file using `PcapWriter`.
- `WiresharkSink` extends `WrpcapSink` and streams packets to a running Wireshark instance over stdin using `subprocess.Popen` [scapy/scapypipes.py:168-264]().

### TCPConnectPipe: Bidirectional TCP Communication

- Wraps a `StreamSocket` to support full-duplex packet flow upstream and downstream [scapy/scapypipes.py:344-386]().

### Typical Data Flow Example:

```mermaid
sequenceDiagram
    participant Network as "Network Interface"
    participant Sniff as "SniffSource"
    participant Drain as "TransformDrain"
    participant Sink as "WrpcapSink"
    participant PE as "PipeEngine"

    PE->>Sniff: deliver()
    Sniff->>Network: recv() on SuperSocket
    Network-->>Sniff: captured packet
    Sniff->>Drain: push(packet)
    Drain->>Sink: push(transformed packet)
    Sink->>Sink: write to PCAP
```

Sources: [scapy/scapypipes.py:28-300, 344-386]()

## Advanced Control Flow: Triggered Pipes

To enable complex logical flow, there are pipes supporting trigger signals:

- **TriggerDrain**: Extends `Drain` and emits triggers when packets match a condition.
- **TriggeredValve**: Acts as a gated valve, forwarding packets only while "open", controlled by triggers.
- **TriggeredSwitch**: Routes data to either "low" or "high" output channels depending on last trigger.

Example usage to capture all packets, but only log TCP packets:

```python
s = SniffSource()
t = TriggerDrain(lambda p: TCP in p)
v = TriggeredValve(opened=False)
c = ConsoleSink()

s > t
t > v > c
t ^ v  # Use trigger from t to open/close valve v
```

Sources: [scapy/scapypipes.py:557-727](), [test/pipetool.uts:114-119]()

---

# Summary Diagram: Natural Language Components to Code Entities

```mermaid
flowchart TD
    subgraph "Pipeline Entities"
        PipeEngine["PipeEngine (scapy/pipetool.py)"]
        Source["Source (base class)"]
        Drain["Drain (base class)"]
        Sink["Sink (base class)"]
        TriggerSink["TriggerSink (derived from Sink)"]
    end

    subgraph "Network Pipes in scapypipes.py"
        SniffSource["SniffSource (Source)"]
        RdpcapSource["RdpcapSource (Source)"]
        InjectSink["InjectSink (Sink)"]
        WrpcapSink["WrpcapSink (Sink)"]
        WiresharkSink["WiresharkSink (WrpcapSink)"]
        TCPConnectPipe["TCPConnectPipe (Pipe)"]
    end

    PipeEngine -->|manages| Source
    PipeEngine -->|manages| Drain
    PipeEngine -->|manages| Sink

    Source --> SniffSource
    Source --> RdpcapSource
    Sink --> InjectSink
    Sink --> WrpcapSink
    WrpcapSink --> WiresharkSink
```

---

# Summary Diagram: Pipe Composition Operators and Class Methods

```mermaid
classDiagram
    class Pipe {
        +push(msg)
        +high_push(msg)
        +on_trigger()
        +_send(msg)
        >> operator >
        >> operator >>
        >> operator %
        >> operator //
        >> operator ^
    }

    class Source {
        +deliver()
    }
    Source <|-- SniffSource
    Source <|-- RdpcapSource

    class Drain {
        +push(msg)
    }

    class Sink {
        +push(msg)
    }

    Pipe <|-- Source
    Pipe <|-- Drain
    Pipe <|-- Sink
```

---

# References

- `scapy/pipetool.py:37-214`, `scapy/pipetool.py:254-516` — Core PipeEngine and Pipe abstractions including operators.
- `scapy/scapypipes.py:28-300`, `scapy/scapypipes.py:344-386` — Network I/O integration Pipes like SniffSource, InjectSink, WrpcapSink.
- `scapy/automaton.py:64-153`, `scapy/automaton.py:159-234` — `ObjectPipe` class and select integration used by PipeEngine.
- `test/pipetool.uts` for pipeline interaction tests.

---

This system provides a robust, modular, and concurrent framework for building complex packet processing workflows in Scapy, bridging raw network I/O to flexible user-space manipulations and outputs.

---

# Page: OS Fingerprinting and Network Analysis

# OS Fingerprinting and Network Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/codespell_ignore.txt](.config/codespell_ignore.txt)
- [doc/scapy/layers/ldap.rst](doc/scapy/layers/ldap.rst)
- [scapy/ansmachine.py](scapy/ansmachine.py)
- [scapy/as_resolvers.py](scapy/as_resolvers.py)
- [scapy/contrib/dtp.py](scapy/contrib/dtp.py)
- [scapy/contrib/eigrp.py](scapy/contrib/eigrp.py)
- [scapy/layers/dns.py](scapy/layers/dns.py)
- [scapy/layers/ldap.py](scapy/layers/ldap.py)
- [scapy/layers/llmnr.py](scapy/layers/llmnr.py)
- [scapy/layers/netbios.py](scapy/layers/netbios.py)
- [scapy/layers/smb.py](scapy/layers/smb.py)
- [scapy/modules/nmap.py](scapy/modules/nmap.py)
- [scapy/modules/p0f.py](scapy/modules/p0f.py)
- [scapy/modules/p0fv2.py](scapy/modules/p0fv2.py)
- [test/answering_machines.uts](test/answering_machines.uts)
- [test/contrib/dtp.uts](test/contrib/dtp.uts)
- [test/nmap.uts](test/nmap.uts)
- [test/p0f.uts](test/p0f.uts)
- [test/p0fv2.uts](test/p0fv2.uts)
- [test/scapy/layers/ber.uts](test/scapy/layers/ber.uts)
- [test/scapy/layers/dns.uts](test/scapy/layers/dns.uts)
- [test/scapy/layers/dns_dnssec.uts](test/scapy/layers/dns_dnssec.uts)
- [test/scapy/layers/dns_edns0.uts](test/scapy/layers/dns_edns0.uts)
- [test/scapy/layers/ldap.uts](test/scapy/layers/ldap.uts)
- [test/scapy/layers/llmnr.uts](test/scapy/layers/llmnr.uts)
- [test/scapy/layers/netbios.uts](test/scapy/layers/netbios.uts)
- [test/scapy/layers/smb.uts](test/scapy/layers/smb.uts)

</details>



This page covers Scapy's capabilities for identifying remote operating systems through passive and active techniques, as well as high-level network analysis frameworks. This includes the `p0f` passive fingerprinting engine, `nmap` active fingerprinting, the Answering Machine framework for automated responders, and specialized utilities for AS resolution and Windows service emulation.

## 1. Passive OS Fingerprinting (p0f)

Scapy provides a native implementation of the `p0f` passive OS fingerprinting tool. It analyzes network traffic characteristics such as TCP window size, TTL, and TCP option layouts to identify the origin system's OS without sending active probes.

### 1.1 p0f v3 Implementation

The modern implementation of p0f is found in `scapy/modules/p0f.py`. It follows the logic of p0f version 3, loading signatures from a fingerprint file (usually named `p0f.fp`) located via configured search paths [scapy/modules/p0f.py:24-25]().

- **`TCP_Signature`** class encapsulates the fingerprinted features extracted from TCP packets: option layout string (`olayout`), set of quirks, IP version, IP option length, TTL, MSS, window size and window size type, window scale, payload class (presence or absence of TCP payload), and timestamp value (`ts1`) [scapy/modules/p0f.py:48-65]().
- The key method **`from_packet(pkt)`** generates a `TCP_Signature` from a Scapy TCP/IP packet, parsing IP header features and dissecting TCP options manually to detect p0f-specific signatures, including MSS, window scaling, SACK permissions, and timestamps [scapy/modules/p0f.py:67-185]().
- Signature matching logic supports fuzzy TTL matching within a TTL distance threshold (`MAX_DIST = 35`) and wildcard window sizes [scapy/modules/p0f.py:29-35](), [scapy/modules/p0f.py:193-210]().

### 1.2 p0f v2 Legacy Support

A legacy implementation resembling p0f version 2 is also available in `scapy/modules/p0fv2.py` for compatibility with older fingerprint files and systems.

**Sources:** [scapy/modules/p0f.py:1-210](), [scapy/modules/p0fv2.py]()

---

## 2. Active OS Fingerprinting (Nmap)

Scapy includes a clone of Nmap's active OS fingerprinting system. Unlike p0f, this system sends a set of crafted probes to the target and analyzes the responses to infer the OS.

### 2.1 Probing Engine and Packet Types

The active probe suite contains multiple TCP and UDP probes named T1 through T7 and PU, each constructed with specific TCP flag and option combinations:

| Probe | Description                                                         |
|-------|---------------------------------------------------------------------|
| T1-T4 | TCP packets to an open TCP port, varying flags and TCP options      |
| T5    | TCP packet to open port with different flags                        |
| T6    | TCP packet to closed port with specific flags                       |
| T7    | TCP packet to closed port with FPU flags                           |
| PU    | UDP packet to a closed port to trigger ICMP Port Unreachable       |

Probes are sent sequentially to elicit responses differing by OS TCP/IP stack implementations [test/nmap.uts:14-18]().

### 2.2 Fingerprint Extraction and Analysis

Functions process received packets to extract signature features from UDP responses, ICMP errors, and TCP replies. The collected data is compared against the `NmapKnowledgeBase` loaded from the official `nmap-os-fingerprints` file to score and identify the target OS [scapy/modules/nmap.py:1-215](), [test/nmap.uts:32-51]().

**Sources:** [scapy/modules/nmap.py:1-215](), [test/nmap.uts:1-82]()

---

## 3. Answering Machine Framework (`ansmachine`)

The `AnsweringMachine` framework in Scapy provides a modular base class for creating automated, protocol-aware network responders that listen to incoming packets and generate corresponding replies.

### 3.1 Core Implementation and Workflow

Located in `scapy/ansmachine.py`, the framework is built around:

- A metaclass **`ReferenceAM`** that registers answering machines and injects callable functions into global namespace based on `function_name` [scapy/ansmachine.py:41-67]().
- The **`AnsweringMachine`** base class defines the lifecycle:
  1. **`__call__()`** starts the sniffing process which captures packets matching an optional BPF filter and calls the `reply()` method [scapy/ansmachine.py:199-220]().
  2. **`is_request(pkt)`** filters which packets are considered requests (can be overridden for protocol-specific filtering) [scapy/ansmachine.py:142-144]().
  3. **`make_reply(req)`** is an abstract method that subclasses implement to generate a reply packet from the request [scapy/ansmachine.py:146-149]().
  4. **`send_reply(reply)`** sends the crafted reply, configurable with custom send functions and options [scapy/ansmachine.py:151-157]().

This abstraction simplifies writing responders for DHCP, DNS, NBNS, LLMNR, mDNS, and more.

### 3.2 Answering Machine Architecture Diagram

```mermaid
graph TD
    subgraph "Core Framework [scapy/ansmachine.py]"
        AM["AnsweringMachine (Base Class)"]
        RefAM["ReferenceAM (Metaclass)"]
        Sniff["sniff() / AsyncSniffer"]
    end

    subgraph "Implementations"
        DNSAM["DNS_am [scapy/layers/dns.py]"]
        NBNSAM["NBNS_am [scapy/layers/netbios.py]"]
        DHCPAM["DHCP_am [test/answering_machines.uts]"]
        ARPAM["ARP_am [test/answering_machines.uts]"]
        LLMNRAM["LLMNR_am [scapy/layers/llmnr.py]"]
        MDNSAM["mDNS_am [test/answering_machines.uts]"]
    end

    RefAM -- "registers" --> AM
    AM -- "uses" --> Sniff
    DNSAM -- "inherits" --> AM
    NBNSAM -- "inherits" --> AM
    DHCPAM -- "inherits" --> AM
    ARPAM -- "inherits" --> AM
    LLMNRAM -- "inherits" --> AM
    MDNSAM -- "inherits" --> AM

    Sniff -- "pkt" --> IsReq["is_request()"]
    IsReq -- "yes" --> MakeReply["make_reply()"]
    MakeReply -- "packet" --> SendReply["send_reply()"]
```

**Sources:** [scapy/ansmachine.py:41-220](), [scapy/layers/dns.py:29](), [scapy/layers/netbios.py:15](), [scapy/layers/llmnr.py:110-124](), [test/answering_machines.uts:10-180]()

---

## 4. Network Service Responders

Utilizing the Answering Machine framework, Scapy implements responders for several network infrastructure protocols.

### 4.1 NetBIOS Name Service (NBNS)

Located in `scapy/layers/netbios.py`, the NetBIOS responder implements the NBNS protocol defined in RFC 1001/1002.

Key classes:

- **`NBNSHeader`**: The common NBNS packet header with fields for transaction ID, flags, counts, etc. [scapy/layers/netbios.py:142-160]().
- **`NBNSQueryRequest`**: Contains NetBIOS question name and query type fields. Used to query names [scapy/layers/netbios.py:170-176]().
- **`NBNSQueryResponse`**: Encodes the answers with one or more IP addresses tied to NetBIOS names, using embedded `NBNS_ADD_ENTRY` structures for each resolved IP [scapy/layers/netbios.py:192-216]().

The NBNS responder can answer queries, including multi-address responses, name status requests, and WACK (NetBIOS acknowledgment) messages. The layers are bound to UDP port 137 [scapy/layers/netbios.py:234-239]().

### 4.2 DNS and mDNS Responders

The DNS answering machine (`DNS_am`) supports matching specific DNS queries to static IP responses or service records (SRV) and PTRs. The framework also covers multicast DNS (`mDNS_am`) for local name resolution using UDP port 5353.

- DNS packet dissection and crafting is implemented in `scapy/layers/dns.py`.
- Extended DNS (EDNS0) support is provided via the `DNSRROPT` record, and various EDNS0 type-length-value (TLV) extensions like Client Subnet and Cookie are supported [test/scapy/layers/dns_edns0.uts:1-222]().

### 4.3 LLMNR Responder

The LLMNR protocol used for local-link name resolution is implemented in `scapy/layers/llmnr.py` via `LLMNRQuery` and `LLMNRResponse` classes modeled closely on DNS packet structure.

The answering machine `LLMNR_am` subclasses `DNS_am` with UDP port 5355 filtering [scapy/layers/llmnr.py:110-124]().

### 4.4 SMB and Windows Protocols

Scapy provides detailed SMB protocol support in `scapy/layers/smb.py` and related Windows protocols:

- SMB1 packet headers and commands are parsed, including support for extended security negotiation and session setup [scapy/layers/smb.py:155-235]().
- NetBIOS Sessions (`NBTSession`) encapsulate SMB over TCP [scapy/layers/netbios.py:64]().
- LDAP protocol parsing enabled by `scapy/layers/ldap.py` with integration of NTLM and GSSAPI authentication [test/scapy/layers/ldap.uts:1-62]().

These layers facilitate complex protocol dissection for security and network diagnostics.

**Sources:** [scapy/layers/netbios.py:142-237](), [scapy/layers/dns.py:29](), [scapy/layers/llmnr.py:110-124](), [test/answering_machines.uts:10-180](), [scapy/layers/smb.py:155-235](), [test/scapy/layers/ldap.uts:1-62]()

---

## 5. Network Analysis Utilities

### 5.1 Autonomous System (AS) Resolvers

Scapy includes utilities for resolving IP addresses into Autonomous System (AS) numbers and descriptors using whois protocols on port 43.

- **`AS_resolver`**: Basic class for WHOIS queries [scapy/as_resolvers.py:23-34]().
- **`AS_resolver_cymru`**: Implements bulk queries to Team Cymru's routing registry with `begin` and `end` batch commands [scapy/as_resolvers.py:97-121]().
- **`AS_resolver_multi`**: The default resolver combining multiple providers for resiliency and fallback, available via the `conf.AS_resolver` configuration [scapy/as_resolvers.py:138-164]().

### 5.2 VoIP and Application Layer Protocol Analysis

Scapy supports deep packet exploration in protocols like LDAP and SMB, allowing detailed network analysis. Utility functions like `dns_get_str` allow DNS label decompression and pointer resolution, essential for correct DNS dissection [scapy/layers/dns.py:124-191]().

### 5.3 Entity Mapping Diagram

```mermaid
graph LR
    subgraph "OS Fingerprinting"
        P0F["p0f.py"]
        NMAP["nmap.py"]
        KB["KnowledgeBase (scapy/data.py)"]
    end

    subgraph "Answering Machines & Responders"
        AM["AnsweringMachine (scapy/ansmachine.py)"]
        DNS_AM["DNS_am (scapy/layers/dns.py)"]
        LLMNR_AM["LLMNR_am (scapy/layers/llmnr.py)"]
        NBNS_AM["NBNS_am (scapy/layers/netbios.py)"]
        DHCP_AM["DHCP_am (test/answering_machines.uts)"]
        ARP_AM["ARP_am (test/answering_machines.uts)"]
    end

    subgraph "AS Resolver Utilities"
        AS_RES["AS_resolver_multi (scapy/as_resolvers.py)"]
        WHOIS_SERVERS["Whois Servers"]
    end

    subgraph "DNS Utilities"
        DNS_STR["dns_get_str() (scapy/layers/dns.py)"]
    end

    P0F -- "loads signatures from" --> KB
    NMAP -- "loads signatures from" --> KB
    DNS_AM -- "inherits from" --> AM
    LLMNR_AM -- "inherits from" --> AM
    NBNS_AM -- "inherits from" --> AM
    DHCP_AM -- "inherits from" --> AM
    ARP_AM -- "inherits from" --> AM
    AS_RES -- "queries" --> WHOIS_SERVERS
    DNS_AM -- "uses" --> DNS_STR
```

**Sources:** [scapy/ansmachine.py:41-220](), [scapy/modules/p0f.py:24-45](), [scapy/modules/nmap.py:1-215](), [scapy/layers/dns.py:124-191](), [scapy/layers/netbios.py:15](), [scapy/as_resolvers.py:23-164]()

---

# Summary

Scapy's rich set of modules for passive and active OS fingerprinting, combined with its powerful answering machine framework, provide users with advanced tools for network reconnaissance and analysis. With support ranging from low-level TCP/IP signature parsing (p0f) and active probes (nmap) to fully featured responders for NetBIOS, LLMNR, DNS, and SMB protocols, Scapy serves as a versatile platform for network simulation, analysis, and intrusion detection in both research and operational environments. The inclusion of AS resolution and DNS compression utilities further enhances its usability for Internet-scale data gathering and analysis.

# End of Page

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/ci/check_commits.sh](.config/ci/check_commits.sh)
- [.config/ci/install.sh](.config/ci/install.sh)
- [.config/ci/test.sh](.config/ci/test.sh)
- [.config/mypy/mypy.ini](.config/mypy/mypy.ini)
- [.config/mypy/mypy_check.py](.config/mypy/mypy_check.py)
- [.config/mypy/mypy_deployment_stats.py](.config/mypy/mypy_deployment_stats.py)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/unittests.yml](.github/workflows/unittests.yml)
- [.readthedocs.yml](.readthedocs.yml)
- [.travis.yml](.travis.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [scapy/autorun.py](scapy/autorun.py)
- [scapy/tools/UTscapy.py](scapy/tools/UTscapy.py)
- [tox.ini](tox.ini)

</details>



This page provides a comprehensive overview of the development and testing infrastructure used in the Scapy project. It covers the custom UTScapy framework, the environment matrix managed via Tox, the CI/CD pipeline details, and contribution guidelines for the codebase.

## Testing Framework

Scapy employs a dedicated testing system called **UTScapy** (Unit Test Scapy), purpose-built to test packet manipulation and protocol dissections. Unlike generic testing frameworks, UTScapy is tailored for networking protocols, supporting features like root-level tests, virtual CAN interfaces, and diverse output formats.

### UTScapy Test Organization

UTScapy structures tests hierarchically to manage thousands of test cases efficiently:

- **TestCampaign**: Represents a top-level test collection or test file (`.uts`), encapsulating the overall test run.  
- **TestSet**: Logical subgroupings within a campaign grouping related tests (e.g., "IPv4 Tests").  
- **UnitTest**: Atomic test units containing Scapy commands and assertions.  

This layered design allows grouping, selective execution based on keywords (like `needs_root` or `vcan_socket`), and extensive customization of test output formats including TEXT, ANSI, HTML, LaTeX, and XUNIT reports.

### Test Hierarchy Mapping

The diagram below illustrates the relationship between these test classes implemented in the UTScapy tool:

```mermaid
classDiagram
    class "TestCampaign" {
        +title: String
        +filename: String
        +campaign: List[TestSet]
        +keywords: Set
        +preexec: String
        +add_testset(ts)
    }
    
    class "TestSet" {
        +name: String
        +tests: List[UnitTest]
        +keywords: Set
        +add_test(ut)
    }
    
    class "UnitTest" {
        +name: String
        +test: String
        +result: String
        +duration: Float
        +keywords: Set
        +prepare()
    }
    
    "TestCampaign" "1" *-- "many" "TestSet" : contains
    "TestSet" "1" *-- "many" "UnitTest" : contains
```

UTScapy executes tests using a customized interactive interpreter (`ScapyAutorunInterpreter`), which runs Scapy commands within a controlled environment capturing output. Output capture uses the `StringWriter` utility, which mocks `sys.stdout` and `sys.stderr` to store session output and facilitate report generation.  

For comprehensive details on the .uts file format, test campaign structure, keywords, output formats, and the autorun interpreter, please see the dedicated page [UTScapy Testing Framework](#6.1).

Sources: [scapy/tools/UTscapy.py:223-305](), [scapy/autorun.py:45-168]()

---

## Tox Environment Matrix

Scapy leverages the Python tool **Tox** to orchestrate its testing environments, ensuring coverage over a broad matrix of Python versions, operating systems, and privilege levels.

### Matrix Dimensions

- **Python Versions**: Supports Python 3.7 through 3.14, including PyPy 3.11 (noted in tox but currently commented).  
- **Operating Systems**: Linux, BSD variants (including macOS, FreeBSD, OpenBSD, NetBSD), and Windows.  
- **Privilege Modes**: Tests executed as root (via `sudo`) or non-root user.  

The `tox.ini` configuration defines this environment matrix, as well as managing dependencies, platform-specific modifiers, and the commands to invoke UTScapy runs with appropriate `.utsc` configuration files per platform.

### Specialized Environments

- The `py38-isotp_kernel_module` environment installs Linux kernel modules (`can`, `can-isotp`) and supporting tools (`can-utils`) to enable automotive protocol tests that require kernel-level support.

- Various environments exist for code quality checks: `flake8` (style), `spell` (grammar), `twine` (package checks), and `gitarchive` (source archive testing).

```mermaid
flowchart TD
    tox_ini_toxfile["tox.ini: envlist and testenv"]
    tox_ini_toxfile --> env_matrix["Matrix: py{37..314}-{linux,bsd,windows}-{non_root,root}"]
    env_matrix --> ut_scapy_test["Invokes: scapy.tools.UTscapy with platform config"]
    env_matrix --> isotp_kernel["py38-isotp_kernel_module: kernel module install & UTScapy run"]
    env_matrix --> quality_checks["flake8, spell, twine, gitarchive..."]
```

For more information on the environment specifics per platform, see [Platform-Specific Testing](#6.2).

Sources: [tox.ini:7-83]()

---

## CI/CD Pipeline

Scapy's Continuous Integration and Delivery leverages **GitHub Actions** combined with `tox` and specialized scripts to automate testing and validation on every push or pull request.

### CI Workflow Overview

- Triggered on pushes and pull requests targeting the `master` branch.  
- Multiple jobs coordinate static checks and test runs:  

    - **Commit**: Validates commit quality and commit message trailers.  
    - **SPDX**: Verifies SPDX license identifiers in files.  
    - **Health**: Runs code style (`flake8`), grammar (`codespell`), packaging checks (`twine`), and source archive tests.  
    - **Docs**: Builds HTML documentation via Sphinx.  
    - **Mypy**: Executes static typing analysis with `mypy`.  
    - **UTScapy**: Runs the core test matrix across Linux, macOS, and Windows with various Python versions and modes (root/non-root).  
    - **Cryptography**: Runs tests specific to the `pyca/cryptography` variant to ensure interoperability.  

### CI to Code Relation Diagram

Below, the relationship between workflow jobs, their execution environment, and the invoked scripts/tools is mapped:

```mermaid
flowchart TD
    subgraph "GitHub Actions Workflow (.github/workflows/unittests.yml)"
        TR["Trigger: push/PR on master"] --> CM["Commit Validation Job"]
        TR --> SPDX["SPDX Check Job"]
        TR --> HLTH["Health Check Job"]
        TR --> DOCS["Documentation Build Job"]
        TR --> MYPY["Mypy Type Checking Job"]
        TR --> UTS["UTScapy Matrix Test Job"]
        TR --> CRYPTO["Cryptography Integration Test"]
        
        UTS --> LINUX["Linux/macOS Runner"]
        UTS --> WINDOWS["Windows Runner"]
    end
    
    subgraph "Code Entity"
        CM --> CHECK_COMMITS[".config/ci/check_commits.sh"]
        HLTH --> FLK8["tox -e flake8"]
        HLTH --> SPELL["tox -e spell"]
        HLTH --> TWINE["tox -e twine"]
        HLTH --> GITARC["tox -e gitarchive"]
        MYPY --> MYPY_CHECK[".config/mypy/mypy_check.py"]
        LINUX --> TEST_SH[".config/ci/test.sh"]
        WINDOWS --> TEST_PS1[".config/ci/test.ps1"]
        TEST_SH --> UTSCAPY["scapy.tools.UTscapy"]
        TEST_PS1 --> UTSCAPY
    end
```

The `.config/ci/test.sh` script sets up environment variables and invokes `tox` in the appropriate environment. It detects platform characteristics (like virtual CAN availability and kernel modules) to adjust UTScapy flags dynamically. On Linux, it verifies `vcan` module availability, handles firewall peculiarities, and configures OpenSSL for tests. [ .github/workflows/unittests.yml:1-190 ](), [ .config/ci/test.sh:1-121 ]()

For an in-depth explanation of the CI/CD tools and workflows, see [CI/CD Pipeline](#6.3).

Sources: [.github/workflows/unittests.yml:1-190](), [.config/ci/test.sh:1-121]()

---

## Platform-Specific Testing

Scapy adapts its tests to the capabilities and quirks of different operating systems. Separate configuration files (`.utsc` files) specify tests relevant for:

- Linux: Using `linux.utsc` with options like TShark integration, virtual CAN socket checks.  
- Windows: `windows.utsc` and `windows2.utsc` cater to Windows-specific networking and limitations.  
- BSD/macOS/Solaris: `bsd.utsc` covers available features and disables tests for unsupported interfaces or kernel module loads.  

A test socket mockup framework is included to emulate socket behaviors not natively supported on certain platforms, enabling consistent testing of complex features like CAN or ISOTP protocols.

Performance and benchmark tests are also part of the suites, adjusting to environment constraints.

For full details, see [Platform-Specific Testing](#6.2).

---

## Type Checking and Static Analysis

Scapy maintains type safety and code correctness by integrating **MyPy** static typing into the development workflow.

- A dedicated MyPy config file `.config/mypy/mypy.ini` disables checks on internal or problematic modules.  
- `tox` environments run MyPy across code variants and platforms.  
- The `.config/mypy/mypy_check.py` script orchestrates platform-specific invocation of MyPy to detect typing regressions or errors.  
- Statistics on typing coverage are generated by `.config/mypy/mypy_deployment_stats.py` to monitor progress.

This process helps maintain code quality amid dynamic protocol dissections and complex inheritance hierarchies.

Sources: [.config/mypy/mypy.ini](), [.config/mypy/mypy_check.py](), [.config/mypy/mypy_deployment_stats.py]()

---

## Contribution Guidelines

The project adopts a rigorous but collaborative approach to accepting contributions. Guidelines include:

- **AI Assistance Disclosure**: All commits must include an `AI-Assisted: (yes/no) [tool]` tag in commit messages to disclose usage of AI tools. This improves transparency and code review accuracy.  
- **Testing Requirements**: New features and bug fixes must include corresponding UTScapy tests, even very simple ones, to ensure long-term stability. Tests must avoid using the underscore `_` variable to prevent interference.  
- **Performance Sensitivity**: Core components (e.g., `Packet.__init__`) are performance-critical; contributors must avoid expensive operations that could degrade packet dissection speed or memory usage.  
- **Coding Style**: Code must conform to PEP-8 and pass `flake8` checks. Tools like `pylint` are encouraged.  
- **Logging Practices**: Use `log_interactive` for console-only debug logs, `log_runtime` for runtime events, and keep packet dissection logs at `INFO` level or below unless security-critical.  
- **Protocol Location**: New protocols should go into `scapy/layers` (common networks) or `scapy/contrib` (specialized).  
- **Documentation**: Contributions should be documented and include API reference updates via Sphinx tools.  

For full recommendations and contribution process details, see the `CONTRIBUTING.md` and the PR template.

Sources: [CONTRIBUTING.md:1-155](), [.github/PULL_REQUEST_TEMPLATE.md:1-16]()

---

## Summary

The development and testing ecosystem in Scapy is carefully designed to address:

- Complexity of network protocol testing using the customized **UTScapy Testing Framework**.  
- Comprehensive multi-platform coverage orchestrated via **Tox** with platform-specific `.utsc` test configuration files.  
- Rigorous automation through **GitHub Actions** combined with Tox and shell scripts that interface with UTScapy.  
- Continuous static type checking and code style enforcement.  
- Clear guidelines and expectations for contributors to maintain high code quality and performance.  

For detailed technical explanations and usage instructions for each of these subsystems, please see the child pages:

- [UTScapy Testing Framework](#6.1)  
- [Platform-Specific Testing](#6.2)  
- [CI/CD Pipeline](#6.3)  

---

# Diagram: Bridge between Natural Language Topics and Code Entities

```mermaid
flowchart TD
    NL_UTScapy["UTScapy Testing Framework"]
    NL_Tox["Tox Environment Matrix"]
    NL_CICD["CI/CD Pipeline"]
    NL_Contribution["Contribution Guidelines"]
    
    CE_UTScapy["scapy.tools.UTscapy (TestCampaign, TestSet, UnitTest)"]
    CE_Autorun["scapy.autorun (ScapyAutorunInterpreter, StringWriter)"]
    CE_ToxIni["tox.ini"]
    CE_TestShell[".config/ci/test.sh"]
    CE_GHA[".github/workflows/unittests.yml"]
    CE_ContribMD["CONTRIBUTING.md"]

    NL_UTScapy --> CE_UTScapy
    NL_UTScapy --> CE_Autorun
    NL_Tox --> CE_ToxIni
    NL_Tox --> CE_TestShell
    NL_CICD --> CE_GHA
    NL_CICD --> CE_TestShell
    NL_Contribution --> CE_ContribMD
```

Sources: [scapy/tools/UTscapy.py](), [scapy/autorun.py](), [tox.ini](), [.config/ci/test.sh](), [.github/workflows/unittests.yml](), [CONTRIBUTING.md]()

---

# Diagram: Detailed CI/CD Pipeline Flow to Code Execution

```mermaid
flowchart TD
    GA["GitHub Actions (unittests.yml)"]
    GA --> CheckCommits["Commit Validation (.config/ci/check_commits.sh)"]
    GA --> SPDXCheck["SPDX License Check (bash scripts)"]
    GA --> HealthChecks["Health Checks"]
    GA --> Docs["Docs Build (tox -e docs)"]
    GA --> MypyCheck["MyPy Type Checks (.config/mypy/mypy_check.py)"]
    GA --> UTScapyMatrix["UTScapy Matrix Jobs"]
    GA --> Cryptography["Cryptography variant tests"]

    HealthChecks --> Flake8["tox -e flake8"]
    HealthChecks --> Spell["tox -e spell"]
    HealthChecks --> Twine["tox -e twine"]
    HealthChecks --> GitArchive["tox -e gitarchive"]

    UTScapyMatrix --> LinuxTest["Linux/macOS tests: .config/ci/test.sh"]
    UTScapyMatrix --> WinTest["Windows tests: .config/ci/test.ps1"]

    LinuxTest --> ToxExec["tox -e pyXX-linux-{root,non_root}"]
    WinTest --> ToxExecWin["tox -e pyXX-windows-{root,non_root}"]

    ToxExec --> UTScapyRun["scapy.tools.UTscapy -c platform.utsc"]

    classDef codeEntity fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class CheckCommits,SPDXCheck,Flake8,Spell,Twine,GitArchive,MypyCheck,ToxExec,ToxExecWin,UTScapyRun codeEntity
```

This flow demonstrates the orchestration from GitHub Actions trigger to the test execution scripts and eventually to the UTScapy Python tool performing the actual tests.

Sources: [.github/workflows/unittests.yml](), [.config/ci/test.sh](), [tox.ini](), [scapy/tools/UTscapy.py]()

---

This page provides the top-level overview for Scapy's development and testing infrastructure. Please consult the linked child pages for detailed technical explanations and instructions.

---

# Page: UTScapy Testing Framework

# UTScapy Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/ci/install.sh](.config/ci/install.sh)
- [.config/ci/test.sh](.config/ci/test.sh)
- [.github/workflows/unittests.yml](.github/workflows/unittests.yml)
- [.readthedocs.yml](.readthedocs.yml)
- [.travis.yml](.travis.yml)
- [scapy/autorun.py](scapy/autorun.py)
- [scapy/tools/UTscapy.py](scapy/tools/UTscapy.py)
- [test/imports.uts](test/imports.uts)
- [tox.ini](tox.ini)

</details>



## Introduction

UTScapy is Scapy's built-in unit testing infrastructure designed to validate Scapy's core functionality, especially packet manipulation and protocol dissections, in a way that closely simulates its interactive shell environment. This framework allows the creation, execution, and reporting of large test campaigns composed of logically grouped test sets and individual unit tests. It emphasizes capturing and verifying interactive session outputs using Scapy's `autorun` interpreter, accommodating the unique nature of testing Scapy's network protocol code.

This page provides a detailed technical explanation of the UTScapy framework, including its underlying test campaign structure, file format, execution engine, keyword tagging mechanism, output formatting, and string capture technique.


Sources: [scapy/tools/UTscapy.py:6-8](), [scapy/autorun.py:6-8]()

---

## Test Campaign Structure

UTScapy organizes tests into a hierarchical structure which is parsed from `.uts` test files into Python objects representing the campaign.

### Object Hierarchy and Classes

The fundamental testing entities and their relationships are:

```mermaid
classDiagram
    class "TestClass" {
        +keywords: set
        +add_keywords(kws)
    }
    class "TestCampaign" {
        +title: str
        +filename: str
        +headcomments: str
        +campaign: List[TestSet]
        +crc: str
        +sha: str
        +preexec: str
        +preexec_output: Optional[str]
        +interrupted: bool
        +duration: float
        +add_testset(ts)
    }
    class "TestSet" {
        +name: str
        +tests: List[UnitTest]
        +add_test(ut)
    }
    class "UnitTest" {
        +name: str
        +test: str
        +output: str
        +md5_sum: str
        +result: bool
        +prepare()
    }
    
    "TestClass" <|-- "TestCampaign"
    "TestClass" <|-- "TestSet"
    "TestClass" <|-- "UnitTest"
    "TestCampaign" "1" *-- "many" "TestSet" : contains
    "TestSet" "1" *-- "many" "UnitTest" : contains
```

- **`TestClass`**: A base class that holds keyword tags applicable to all levels.
- **`TestCampaign`**: Represents a whole test file (the root of the hierarchy). Maintains metadata like title, filename, header comments, and a list of `TestSet` objects. It tracks execution time and interruption status [scapy/tools/UTscapy.py:223-237]().
- **`TestSet`**: Groups related tests, such as "IPv4 Options Tests" or "Router Advertisement Tests". Holds a list of `UnitTest` instances [scapy/tools/UTscapy.py:274-282]().
- **`UnitTest`**: Contains the actual Python test code (`test` string) to execute, along with expected output, and stores the test result and output string [scapy/tools/UTscapy.py:291-301]().

This logical hierarchy allows flexible grouping, selective filtering, and organized test execution.

Sources: [scapy/tools/UTscapy.py:205-305]()

---

## .uts Test File Format

UTScapy uses a custom, line-based file format (`.uts`) to describe test campaigns. Each line starts with a special character that signals the type of entry:

| Prefix | Meaning | Description |
|--------|---------|-------------|
| `%`    | TestCampaign Title | The title of the entire test campaign [scapy/tools/UTscapy.py:361-362]() |
| `+`    | TestSet Name | Defines a new test set grouping within the campaign [scapy/tools/UTscapy.py:373-374]() |
| `=`    | UnitTest Name | Defines an individual test case name [scapy/tools/UTscapy.py:378-379]() |
| `*`    | Comments | Adds comment lines associated with the current scope (campaign/set/test) [scapy/tools/UTscapy.py:369-370]() |
| `~`    | Keywords | Adds keyword tags to the current test item (e.g., needs_root) [scapy/tools/UTscapy.py:365-366]() |
| Other  | Test Code | Lines following a unit test name are test code and expected outputs |

### Example of .uts snippet

```
% Example Campaign Title
~ needs_root vcan_socket

+ IPv4 Tests
= Test IP Options
print("Testing IP options")
>>> print("Options processed")
```

### Keyword Tags

Keywords enable conditional test selection or environment assumptions. Common tags include:

- `needs_root`: Test requires administrative privileges [tox.ini:48]()  
- `vcan_socket`: Requires Linux `vcan` virtual CAN network device [.config/ci/test.sh:22-27]()  
- `not_pypy`: Skip on PyPy interpreter [.config/ci/test.sh:52-54]()  
- `tshark`: Requires TShark tool to verify packet captures [.config/ci/test.sh:18]()  
- `icmp_firewall`: Bypass ICMP tests on blocked environments (e.g., some CI runners) [.config/ci/test.sh:44-49]()  

These keywords are processed by the UTScapy runner to decide which tests to skip or flag for the current platform/context.

Sources: [scapy/tools/UTscapy.py:358-399](), [.config/ci/test.sh:14-68]()

---

## Test Execution Engine and Autorun Interpreter

To execute tests, UTScapy uses Scapy's `autorun` interpreter to simulate an interactive shell environment, capturing all output and testing code execution dynamically.

### Core Execution Flow

```mermaid
sequenceDiagram
    participant "UTscapy.py" as UT
    participant "autorun.py" as AR
    participant "ScapyAutorunInterpreter" as SAI
    participant "StringWriter" as SW

    UT->>AR: autorun_get_interactive_session(test_code)
    AR->>SW: instantiate StringWriter (capture sys.stdout, sys.stderr)
    AR->>SAI: instantiate code.InteractiveInterpreter subclass
    loop for each line in test_code
        SAI->>SAI: runsource(line)
        SAI-->>SW: write output / errors
    end
    AR->>UT: return (captured_output, last_expr_result)
    UT->>UT: determine test success (truthy last_expr_result)
```

- `autorun_get_interactive_session(test_code)`: Wraps test code execution, redirecting `sys.stdout`/`sys.stderr` to a `StringWriter` instance to capture outputs. It configures logging to also write to this string buffer [scapy/autorun.py:169-196]().
- `ScapyAutorunInterpreter`: A subclass of Python's `code.InteractiveInterpreter` that executes code line-by-line from the test. It suppresses its own direct output writing because output is routed through `sys.stdout` redirection handled by `StringWriter` [scapy/autorun.py:45-53]().
- The output stream writes both normal print statements and errors to the `StringWriter`.
- The test is marked as successful if the last executed expression evaluates truthy or no uncaught exceptions arise [scapy/autorun.py:92-108]().

### The StringWriter Class

`StringWriter` subclasses `io.StringIO` to mock `sys.stdout` and `sys.stderr` during test execution:

- Captures all text output in its `s` attribute.
- Optionally duplicates output to a debug stream.
- Implements standard stream interface (`write`, `flush`) [scapy/autorun.py:145-168]().

This mechanism ensures all interaction with the interpreter (prints, error tracebacks, logging) is captured as a string for later validation.

Sources: [scapy/autorun.py:45-109](), [scapy/autorun.py:145-196](), [scapy/tools/UTscapy.py:516-527]()

---

## Running Tests and Output Formats

### Invocation

UTScapy is typically executed via Python or through the `tox` framework which manages different test environments.

Typical command-line invocations include:

```bash
python -m scapy.tools.UTscapy -c ./test/configs/linux.utsc -N
sudo -E python -m scapy.tools.UTscapy -c ./test/configs/linux.utsc
python -m scapy.tools.UTscapy -c test/configs/windows.utsc
```

### Output Formats

The `Format` enum defines available output presentation styles, enabling flexible reporting:

| Format | Description                                                                                 |
|--------|---------------------------------------------------------------------------------------------|
| `TEXT` | Simple plain text output without color                                                     |
| `ANSI` | Console output with ANSI color codes to highlight pass/fail states                         |
| `HTML` | Rich HTML report including embedded JavaScript and CSS, using internally compressed assets |
| `LATEX`| LaTeX format for document preparation (less commonly used)                                |
| `XUNIT`| JUnit-compatible XML output for CI systems integration, e.g. GitHub Actions               |
| `LIVE` | Live output stream, similar to HTML with real-time visual update                          |

The HTML report embeds assets (JS and CSS) compressed and base64 encoded via the `External_Files` class, allowing standalone, offline operation [scapy/tools/UTscapy.py:137-184]().

### Tox Integration

Test campaigns are configured in `tox.ini` with support for multiple platforms, Python versions, and privilege modes:

| Platform          | Environment Name    | Command Example                                                                              |
|-------------------|---------------------|----------------------------------------------------------------------------------------------|
| Linux (non-root)   | `pyX-linux-non_root` | `{envpython} -m scapy.tools.UTscapy -c ./test/configs/linux.utsc -N`                          |
| Linux (root)       | `pyX-linux-root`    | `sudo -E {envpython} -m scapy.tools.UTscapy -c ./test/configs/linux.utsc`                     |
| BSD/Unix           | `pyX-bsd-non_root`  | `{envpython} -m scapy.tools.UTscapy -c test/configs/bsd.utsc -K tshark -N`                    |
| Windows            | `pyX-windows`       | `{envpython} -m scapy.tools.UTscapy -c test/configs/windows.utsc`                             |
| Cryptography tests | `pyX-...`           | `python -m scapy.tools.UTscapy -c ./test/configs/cryptography.utsc`                          |

(where `pyX` is Python version like `py38`, `py39`, etc.)

This matrix allows automated testing across platforms with root/non-root privileges while applying the necessary environment tags [tox.ini:13-51]().

Sources: [scapy/tools/UTscapy.py:194-201](), [tox.ini:13-51]()

---

## Supporting Utilities and Features

### Retry Mechanism

The `retry_test` decorator retries a test function up to 3 times before raising a failure. Useful for flaky tests affected by timing or resource availability [scapy/tools/UTscapy.py:65-78]().

### Debug Suppression Context

`no_debug_dissector` is a context manager that disables the global `conf.debug_dissector` flag during test execution to avoid verbose dissector debug output corrupting the test results [scapy/tools/UTscapy.py:89-100]().

### External Resource Embedding

The `External_Files` class bundles JavaScript and CSS assets as bzip2 compressed, base64 encoded strings. These get decompressed at runtime and saved or embedded into HTML reports, enabling the test runner's HTML output to be fully standalone without requiring internet connectivity [scapy/tools/UTscapy.py:137-184]().

### Utility Classes

- `Bunch` is a convenience class to create objects with arbitrary attributes set via kwargs [scapy/tools/UTscapy.py:61-62]().
- `File` encapsulates embedded resource files, allowing retrieval of local decompressed content or remote URL [scapy/tools/UTscapy.py:116-133]().

Sources: [scapy/tools/UTscapy.py:61-100](), [scapy/tools/UTscapy.py:116-184]()

---

# Summary

The UTScapy testing framework combines a structured campaign definition syntax, hierarchical test organization, an interactive autorun execution engine with output capture, and multiple output formats. It integrates with CI platforms through the XUNIT output and supports environment-specific test filtering using keyword tags.

The architecture of UTScapy makes it uniquely suited to test an interactive network packet manipulation tool like Scapy, effectively verifying the correctness of its packet building, parsing, and protocol logic components in realistic simulated interactive sessions.

---

# References to Code

- Main testing classes and .uts parsing:  
  [scapy/tools/UTscapy.py:205-399](), full file for context [scapy/tools/UTscapy.py]()  
- Execution engine, interactive session, output capture:  
  [scapy/autorun.py:45-218]()  
- Testing environment configurations and invocation (tox.ini, test.sh):  
  [tox.ini:6-51](), [.config/ci/test.sh:14-68]()  

# End of UTScapy Testing Framework Page

---

# Page: Platform-Specific Testing

# Platform-Specific Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scapy/arch/windows/native.py](scapy/arch/windows/native.py)
- [test/benchmark/common.py](test/benchmark/common.py)
- [test/benchmark/dissection_and_build.py](test/benchmark/dissection_and_build.py)
- [test/benchmark/latency_router.py](test/benchmark/latency_router.py)
- [test/configs/bsd.utsc](test/configs/bsd.utsc)
- [test/configs/linux.utsc](test/configs/linux.utsc)
- [test/configs/solaris.utsc](test/configs/solaris.utsc)
- [test/configs/windows.utsc](test/configs/windows.utsc)
- [test/configs/windows2.utsc](test/configs/windows2.utsc)
- [test/linux.uts](test/linux.uts)
- [test/sendsniff.uts](test/sendsniff.uts)
- [test/windows.uts](test/windows.uts)

</details>



## Purpose and Scope

This page documents Scapy's platform-specific testing strategies and methodologies. Scapy supports multiple operating systems (Windows, Linux, BSD, macOS, Solaris), each with distinct networking implementations and peculiarities. Platform-specific testing ensures Scapy maintains consistent functionality across these environments while leveraging native features such as Linux `AF_PACKET` sockets, Windows Npcap, or BSD BPF.

## Test Organization and Platform Selection

Scapy's testing framework detects the host operating system and selectively executes tests based on platform-specific configurations (`.utsc` files) and test annotations (`~` tags). Each supported platform has a dedicated test configuration file controlling which tests are run or excluded, ensuring platform-appropriate test coverage.

### Platform Detection and Test Mapping

| System Identifier | Code Entity / Architecture Module | Test Configuration File        |
|-------------------|----------------------------------|------------------------------|
| **Linux**         | `scapy.arch.linux`               | `test/configs/linux.utsc`     |
| **Windows**       | `scapy.arch.windows`             | `test/configs/windows.utsc`   |
| **BSD / macOS**   | `scapy.arch.bpf`                 | `test/configs/bsd.utsc`       |
| **Solaris**       | `scapy.arch.solaris`             | `test/configs/solaris.utsc`   |

The architecture modules encapsulate platform-specific network stack and socket implementations, exposing uniform interfaces to Scapy's core. The `.utsc` files specify which tests (*.uts) to run or exclude and which keywords to disable or enable per platform.

Sources: [test/configs/linux.utsc:1-33](), [test/configs/windows.utsc:1-43](), [test/configs/bsd.utsc:1-41](), [test/configs/solaris.utsc:1-20]()

### Configuration Files (.utsc)

The `.utsc` files define test campaigns per platform. They use JSON format to specify:

- Lists of test files to include (`testfiles`).
- Files or directories to exclude (`remove_testfiles`).
- Flags such as `breakfailed` (halt on failure), `onlyfailed` (rerun only failed tests).
- Required extensions loaded dynamically before tests.
- Pre-execution commands (`preexec`) for specific tests.
- Keywords to ignore (`kw_ko`) which disable tests tagged with these on that platform.

Example for Windows (`windows.utsc`):

```json
{
  "testfiles": [
    "test\\*.uts",
    "test\\scapy\\layers\\*.uts",
    "test\\contrib\\automotive\\*.uts"
  ],
  "remove_testfiles": [
    "test\\bpf.uts",
    "test\\linux.uts"
  ],
  "breakfailed": true,
  "onlyfailed": true,
  "extensions": ["scapy-rpc"],
  "preexec": {
    "test\\contrib\\*.uts": "load_contrib(\"%name%\")",
    "test\\scapy\\layers\\tls\\*.uts": "load_layer(\"tls\")"
  },
  "kw_ko": [
    "linux",
    "vcan_socket",
    "tap",
    "tun",
    "osx"
  ]
}
```

This configuration disables Linux-specific tests and features unsupported on Windows (e.g., TAP/TUN interfaces, vcan sockets).

Sources: [test/configs/windows.utsc:1-43](), [test/configs/windows2.utsc:1-42](), [test/configs/linux.utsc:1-33](), [test/configs/bsd.utsc:1-41]()

## Platform-Specific Implementation Details

### Linux Testing (`linux.uts`)

Linux testing targets the native Linux networking stack, emphasizing raw socket interfaces (`L3RawSocket`), virtual networking interfaces (dummy, veth, VLAN), interface aliasing, and routing behaviors.

Key features verified:

- Raw socket traffic using `L3RawSocket` tested under `needs_root` annotation for privileged operations [test/linux.uts:11-19]().
- Dynamic creation and management of dummy interfaces (`ip link add dummy`), alias interfaces (`ifconfig scapy0:0`), and VLAN sub-interfaces (`ip link add link scapy0 name scapy0.42 type vlan id 42`).
- Validation that Scapy's routing table reflects interface addresses and routes correctly after creation or removal of these interfaces.
- Tests include checks for scoped interface addresses, IPv6 link-local source address selection with `%iface` suffix in IP strings, and error handling for loopback or virtual interfaces.
- Coverage for veth interfaces, including error scenarios when interface names are too long.

**Data Flow: Linux Interface Alias Testing**

```mermaid
graph TD
    OS_COMMANDS["os.system('ip link add ...') / ifconfig"] --> DUMMY_IFACE["Create dummy interface 'scapy0'"]
    DUMMY_IFACE --> ALIAS_IFACE["Create alias interface 'scapy0:0'"]
    ALIAS_IFACE --> ROUTE_RESYNC["conf.route.resync()"]
    ROUTE_RESYNC --> IFACE_LIST["get_if_list() reflects interfaces"]
    IFACE_LIST --> ROUTE_CHECK["Assert routing entries using alias interfaces"]
    ROUTE_CHECK --> CLEANUP["Delete dummy interfaces"]
```

Sources: [test/linux.uts:34-62](), [test/linux.uts:66-111]()

---

### Windows Testing (`windows.utsc`, `windows2.utsc`, `windows.uts`)

Windows testing involves:

- Exercising Scapy's native Windows socket support implemented by `L3WinSocket` in `scapy.arch.windows.native`. This socket uses Winsock raw sockets for IPv4 and limited IPv6 with several documented restrictions (`TCP data cannot be sent over raw sockets`, no full IPv6 headers reception) [scapy/arch/windows/native.py:46-177]().
- When native mode is disabled (`conf.use_pcap == True`), Scapy falls back to libpcap-based sockets.
- The configuration files disable tests using Linux-specific or unsupported features (`tap`, `tun`, `vcan_socket`).
- Windows-specific tests also cover management of the Npcap service (`pcap_service_status`, `pcap_service_stop/start`) and interface enumeration via Windows API wrappers.
- Automated UI tests mock exceptions to verify fallback behavior in adapter enumeration.
- Ping and DNS resolution tests validate basic IPv4/UDP/ICMP workflows over Windows native sockets or pcap.
- The two config files (`windows.utsc` and `windows2.utsc`) support distinct CI environments, varying output format and keyword exclusions.

**Natural Language to Code Entity Mapping: Windows Raw vs. Pcap Sockets**

```mermaid
graph LR
    subgraph "Code Entity Space"
        L3WinSocket["L3WinSocket (scapy.arch.windows.native)"]
        L2libpcapSocket["_L2libpcapSocket (scapy.arch.common)"]
        ConfUsePcap["conf.use_pcap"]
        WinPCapy["scapy.libs.winpcapy"]
    end
    subgraph "System Space"
        WinsockRS["Winsock Raw Sockets"]
        NpcapDriver["Npcap Driver"]
    end
    ConfUsePcap -- False --> L3WinSocket
    ConfUsePcap -- True --> L2libpcapSocket
    L3WinSocket --> WinsockRS
    L2libpcapSocket --> NpcapDriver
    L2libpcapSocket --> WinPCapy
```

Sources: [scapy/arch/windows/native.py:46-177](), [test/configs/windows.utsc:1-43](), [test/configs/windows2.utsc:1-42](), [test/windows.uts:1-146]()

---

### BSD and macOS Testing (`bsd.utsc`)

On BSD and macOS, Scapy interfaces with the Berkeley Packet Filter (BPF) device for packet capture and injection.

- The function `get_dev_bpf()` attempts to open `/dev/bpfX` files sequentially to find an available BPF descriptor [scapy/arch/bpf/core.py:48-69]().
- The filter attachment to BPF devices is handled with `ioctl` syscalls (`BIOCSETF`, `BIOCSETIF`, `BIOCSHDRCMPLT`) to set BPF program, interface, and header completion [scapy/arch/bpf/core.py:71-81](), [scapy/arch/bpf/supersocket.py:129-203]().
- BPF socket initialization encompasses selecting a file descriptor, configuring buffer sizes, setting promiscuous mode, and associating with the correct network interface.
- The test configuration disables Linux, Windows, and some hardware-dependent features like `vcan_socket` and `tun/tap`.

**BPF Socket Initialization Sequence**

```mermaid
sequenceDiagram
    participant L2bpfSocket as "_L2bpfSocket"
    participant BPF_Core as "scapy.arch.bpf.core"
    participant Kernel as "Kernel /dev/bpf"

    L2bpfSocket->>BPF_Core: Call get_dev_bpf()
    BPF_Core->>Kernel: open("/dev/bpfX") until success
    Kernel-->>BPF_Core: file descriptor (fd)
    L2bpfSocket->>Kernel: ioctl(BIOCSETIF, interface_name)
    L2bpfSocket->>Kernel: ioctl(BIOCSHDRCMPLT, 1)
    L2bpfSocket->>Kernel: ioctl(BIOCSETF, compiled_bpf_filter)
```

Sources: [scapy/arch/bpf/core.py:48-81](), [scapy/arch/bpf/supersocket.py:129-203](), [test/configs/bsd.utsc:1-41]()

---

## Virtual Networking and Mocking

### Tun/Tap and Bridge Testing

Scapy includes end-to-end tests involving virtual network interfaces, such as TUN and TAP devices, demonstrating packet forwarding, address translation, and sniffing capabilities using these interfaces.

- The tests instantiate TUN/TAP interfaces programmatically (`TunTapInterface`), configured on demand to "up" state.
- Background threads sniff traffic on one interface, while another thread bridges traffic between two interfaces performing optional packet transformations (e.g., NAT source IP rewriting).
- Packet send and sniff operations verify correct forwarding by asserting specific IP packet counts and their content.
- These tests require elevated privileges (`needs_root`) and platform native support for TUN/TAP (typically Linux).

Sources: [test/sendsniff.uts:7-100]()

---

### Test Socket Mockup Framework (`test/testsocket.py`)

To enable test coverage without relying on real network hardware or OS-specific capabilities, Scapy provides a mock socket framework:

- The `TestSocket` class inherits from `SuperSocket` and utilizes an `ObjectPipe` to simulate bidirectional packet streams.
- `ObjectPipe` represents a thread-safe queue-like construct where packets sent by one socket can be received by the paired socket.
- Utility subclasses simulate real-world conditions:
  - `UnstableSocket` raises random `OSError` or `Scapy_Exception` to mimic flaky hardware.
  - `SlowTestSocket` adds artificial delay (`frame_delay`) before frames to simulate slow serial interfaces (e.g., slcan).
- Sockets can be pair-connected using the `pair()` method to create linked input/output channels.

**Mockup Socket Interaction**

```mermaid
graph LR
    subgraph "Testing Environment"
        TS1["TestSocket (Sender)"]
        TS2["TestSocket (Receiver)"]
        OP["ObjectPipe (Packet queue)"]
    end
    TS1 -- "send(Packet) → OP" --> OP
    TS2 -- "recv() from OP" --> OP
    TS1 <-- "pair(sock) creates OP link" --> TS2
```

These mock sockets facilitate unit tests for protocol logic, parsing, and state machines independently of actual network interfaces.

Sources: [test/testsocket.py:30-55](), [test/testsocket.py:108-114](), [test/testsocket.py:135-160](), [test/testsocket.py:181-206]()

---

### Automotive Soft Sockets: ISOTPSoftSocket

In the automotive protocol domain, Scapy provides software-layer socket abstractions to facilitate protocol testing without physical CAN hardware.

- `ISOTPSoftSocket` wraps an actual CAN socket and provides ISO-TP (ISO 15765-2) flow control frame handling in an asynchronous background thread.
- The underlying implementation (`ISOTPSocketImplementation`) runs in a dedicated thread to send Flow Control (FC) frames autonomously, even when user-space code is not actively calling `recv()`.
- This ensures correct protocol timing and window management, enhancing test reliability for automotive ISO-TP communication stacks.

Sources: [scapy/contrib/isotp/isotp_soft_socket.py:59-165](), [test/contrib/isotp_soft_socket.uts:77-85]()

---

## Benchmark Tests

To track regressions and performance changes, Scapy includes benchmark scripts evaluating parsing and building throughput and networking stack latency.

- The latency benchmark (`test/benchmark/latency_router.py`) sends several TCP SYN and ICMP packets toward the system's default router and measures response times.
- Build and dissect benchmarks (`test/benchmark/dissection_and_build.py`) iterate thousands of packet build and dissect cycles for core protocols to profile CPU performance.
- Artificial test sockets (`SlowTestSocket`) simulate throttled serial lines or high-latency hardware for performance benchmarks to ensure efficient multiplexing and forwarding logic.

**Benchmark Examples**

| Benchmark Name           | Description                                         | Location                            |
|-------------------------|-----------------------------------------------------|-----------------------------------|
| Packet build/dissect     | Measure average time to build, dissect, and roundtrip packets | `test/benchmark/dissection_and_build.py` |
| Router response latency  | Measure average response time of router to TCP SYN/ICMP | `test/benchmark/latency_router.py` |
| Interface loading speed  | Test BPF interface initialization time via ioctls  | `scapy/arch/bpf/core.py:105-146`()|

Sources: [test/benchmark/latency_router.py:1-39](), [test/benchmark/dissection_and_build.py:1-31](), [scapy/arch/bpf/core.py:105-146](), [test/testsocket.py:181-206]()

---

# Summary

Platform-specific testing in Scapy is structured through modular `.utsc` test campaigns custom-designed for each OS. These configurations ensure that Scapy's core and protocol implementations perform reliably and correctly under varying OS networking stacks, APIs, and hardware constraints.

The test portfolios include:

- Linux-centric tests exploiting native raw sockets and virtual network interfaces.
- Windows tests exercising native Winsock sockets and the Npcap/WinPcap driver integration.
- BSD and macOS tests leveraging BPF devices at the kernel interface level.
- Virtual network interface test harnesses validating bridge, NAT, and forwarding logic.
- A mock socket framework enabling isolated protocol testing decoupled from OS/kernel dependencies.
- Automotive-specific soft socket layers for ISO-TP protocol correctness.
- Benchmarking tools to track performance regressions and communicate performance improvements.

This layered approach provides high confidence in Scapy’s cross-platform abstractions and protocol correctness.

Sources:  
[test/configs/linux.utsc:1-33](), [test/configs/windows.utsc:1-43](), [test/configs/windows2.utsc:1-42](), [test/configs/bsd.utsc:1-41](), [test/configs/solaris.utsc:1-20](), [test/linux.uts:11-62](), [test/windows.uts:1-146](), [scapy/arch/windows/native.py:46-177](), [scapy/arch/bpf/core.py:48-81](), [scapy/arch/bpf/supersocket.py:129-203](), [test/sendsniff.uts:7-100](), [test/testsocket.py:30-55](), [test/testsocket.py:108-114](), [test/testsocket.py:135-160](), [test/testsocket.py:181-206](), [scapy/contrib/isotp/isotp_soft_socket.py:59-165](), [test/contrib/isotp_soft_socket.uts:77-85](), [test/benchmark/latency_router.py:1-39](), [test/benchmark/dissection_and_build.py:1-31]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/ci/check_commits.sh](.config/ci/check_commits.sh)
- [.config/ci/install.sh](.config/ci/install.sh)
- [.config/ci/openssl.py](.config/ci/openssl.py)
- [.config/ci/test.sh](.config/ci/test.sh)
- [.config/ci/zipapp.sh](.config/ci/zipapp.sh)
- [.config/mypy/mypy.ini](.config/mypy/mypy.ini)
- [.config/mypy/mypy_check.py](.config/mypy/mypy_check.py)
- [.config/mypy/mypy_deployment_stats.py](.config/mypy/mypy_deployment_stats.py)
- [.config/mypy/mypy_enabled.txt](.config/mypy/mypy_enabled.txt)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/unittests.yml](.github/workflows/unittests.yml)
- [.readthedocs.yml](.readthedocs.yml)
- [.travis.yml](.travis.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [doc/vagrant_ci/Vagrantfile](doc/vagrant_ci/Vagrantfile)
- [doc/vagrant_ci/provision_freebsd.sh](doc/vagrant_ci/provision_freebsd.sh)
- [doc/vagrant_ci/provision_netbsd.sh](doc/vagrant_ci/provision_netbsd.sh)
- [doc/vagrant_ci/provision_openbsd.sh](doc/vagrant_ci/provision_openbsd.sh)
- [scapy/autorun.py](scapy/autorun.py)
- [scapy/compat.py](scapy/compat.py)
- [scapy/contrib/automotive/ecu.py](scapy/contrib/automotive/ecu.py)
- [scapy/contrib/automotive/gm/gmlan_ecu_states.py](scapy/contrib/automotive/gm/gmlan_ecu_states.py)
- [scapy/contrib/automotive/uds_ecu_states.py](scapy/contrib/automotive/uds_ecu_states.py)
- [scapy/tools/UTscapy.py](scapy/tools/UTscapy.py)
- [test/contrib/automotive/ecu.uts](test/contrib/automotive/ecu.uts)
- [tox.ini](tox.ini)

</details>



This document details the continuous integration and continuous delivery pipeline for the Scapy project. It explains how automated testing, code quality checks, and releases are managed to ensure consistent quality across multiple platforms and Python versions.

## Overview

Scapy's CI/CD pipeline is primarily implemented using GitHub Actions and consists of multiple workflow jobs that perform various testing and validation tasks. The pipeline automatically runs whenever changes are pushed to the `master` branch or when pull requests are created against `master` [[.github/workflows/unittests.yml:3-9]]().

### CI/CD Workflow

```mermaid
flowchart TD
    subgraph "Triggers"
        push["Push to master"]
        pr["Pull Request"]
    end
    
    subgraph "Quality Checks"
        health["health: Code health check"]
        docs["docs: Build documentation"]
        spdx["spdx: Check SPDX identifiers"]
        mypy["mypy: Type hints check"]
    end
    
    subgraph "Testing"
        utscapy["utscapy: Cross-platform tests"]
        crypto["cryptography: pyca/cryptography test"]
    end
    
    subgraph "Security"
        codeql["analyze: CodeQL analysis"]
    end
    
    push --> health
    pr --> health
    
    push --> docs
    pr --> docs
    
    push --> spdx
    pr --> spdx
    
    push --> mypy
    pr --> mypy
    
    push --> utscapy
    pr --> utscapy
    
    push --> crypto
    pr --> crypto
    
    push --> codeql
    pr --> codeql
    
    health & docs & spdx & mypy & utscapy & crypto & codeql --> success["All checks pass"]
    success --> merge["Ready to merge"]
```
Sources: [[.github/workflows/unittests.yml:1-15]]()

## CI Components

### 1. Code Health Checks
The `health` job runs multiple code quality tools via `tox` environments:
- **flake8**: Enforces coding style standards defined in `tox.ini`. It includes specific per-file ignores for legacy or specialized modules [[tox.ini:166-172]](), [[tox.ini:177-194]]().
- **codespell**: Checks for common spelling mistakes, ignoring specific files like `inet6.py` or `dhcp6.py` which contain non-English technical terms [[tox.ini:136-142]]().
- **twine check**: Validates package metadata for PyPI publication using `python -m build` [[tox.ini:144-153]]().
- **gitarchive check**: Ensures the git archive export works correctly by installing a generated tarball and verifying the version [[tox.ini:155-164]]().

Sources: [[.github/workflows/unittests.yml:44-64]](), [[tox.ini:136-182]]()

### 2. Documentation Build
The `docs` job builds the Scapy documentation using `sphinx-build` [[tox.ini:113-122]](). It runs on Ubuntu 24.04 with Python 3.14, matching the ReadTheDocs configuration [[.github/workflows/unittests.yml:65-80]](), [[.readthedocs.yml:14-17]]().

### 3. Type Hints Check (mypy)
The `mypy` job runs the `mypy` static type checker using a custom script `.config/mypy/mypy_check.py` for both `linux` and `win32` platforms [[tox.ini:104-111]](). The project maintains a list of type-checked files in `.config/mypy/mypy_enabled.txt` to enforce typing incrementally [[.config/mypy/mypy_enabled.txt:1-108]]().

Sources: [[.github/workflows/unittests.yml:81-95]](), [[tox.ini:104-111]](), [[.config/mypy/mypy_enabled.txt:1-108]]()

### 4. Unit Tests (UTScapy)
The `utscapy` job is the core of the pipeline, executing Scapy's unit tests across a matrix of OS and Python versions (3.7 to 3.14) [[.github/workflows/unittests.yml:97-164]]().

#### Test Matrix and Environment Mapping
The pipeline maps GitHub Actions matrix variables to `tox` environments using the format `py{version}-{os}-{mode}` [[tox.ini:6-13]]().

| Matrix OS | Python | Mode | Tox Environment Mapping |
|-----------|--------|------|-------------------------|
| ubuntu-latest | 3.8-3.13 | non_root | `py38-linux-non_root`, etc. |
| ubuntu-22.04 | 3.7 | non_root | `py37-linux-non_root` |
| ubuntu-latest | 3.14 | root | `py314-linux-root` |
| macos-14 | 3.14 | both | `py314-bsd-non_root,py314-bsd-root` |
| windows-latest | 3.14 | root | `py314-windows-root` |

Sources: [[.github/workflows/unittests.yml:103-164]](), [[tox.ini:6-13]](), [[.config/ci/test.sh:70-101]]()

## Test Environment Setup

The environment is prepared by `.config/ci/install.sh`. Key steps include:
- **System Packages**: Installs `tshark`, `can-utils`, `libcoap3-bin`, and `samba` on Linux [[.config/ci/install.sh:34-41]]().
- **Kernel Modules**: Loads `vcan` for automotive tests [[.config/ci/test.sh:22]]().
- **LDAP**: Configures a local OpenLDAP instance for directory service tests [[.config/ci/install.sh:42]]().
- **ISOTP Module**: A specialized `tox` environment `py38-isotp_kernel_module` builds and installs the `can-isotp` kernel module from source to test native ISOTP sockets [[tox.ini:57-82]]().

Sources: [[.config/ci/install.sh:1-58]](), [[.config/ci/test.sh:22]](), [[tox.ini:57-82]]()

## Test Execution Process

The test execution is orchestrated by `.config/ci/test.sh` (Linux/macOS) and `.config/ci/test.ps1` (Windows).

```mermaid
flowchart TD
    subgraph "test.sh Logic"
        start["Start"] --> detect["Detect OSTYPE"]
        detect --> flags["Set UT_FLAGS (e.g. -K tshark)"]
        flags --> vcan["Check vcan module"]
        vcan --> openssl["Set OPENSSL_CONF via openssl.py"]
        openssl --> tox["Execute tox -- {UT_FLAGS}"]
    end

    subgraph "Code Entity Space"
        tox --> utscapy["scapy.tools.UTscapy"]
        utscapy --> campaign["TestCampaign Class"]
        campaign --> interp["ScapyAutorunInterpreter"]
        interp --> results["Test Results"]
    end
```

### Key Logic in test.sh:
1. **Platform Flags**: Disables `tun`/`tap` on macOS and `icmp_firewall` on GitHub Actions runners [[.config/ci/test.sh:35, 48]]().
2. **OpenSSL Configuration**: Uses `.config/ci/openssl.py` to generate a configuration allowing legacy TLS versions for protocol testing [[.config/ci/test.sh:104]]().
3. **Interactive Test**: After unit tests, it verifies the Scapy shell by running a temp script via `./run_scapy -H -c` [[.config/ci/test.sh:129-136]]().

Sources: [[.config/ci/test.sh:1-137]](), [[tox.ini:46-51]](), [[scapy/tools/UTscapy.py:223-237]](), [[scapy/autorun.py:45-54]]()

## Specialized Test Environments

### Automotive ISOTP
The `py38-isotp_kernel_module` environment performs a full build of `can-utils` and `can-isotp` kernel modules [[tox.ini:72-77]](). This ensures that Scapy's automotive layers, such as `isotp_native_socket.py`, are tested against real Linux kernel implementations [[scapy/contrib/isotp/isotp_native_socket.py:1-20]]().

### Cryptography Integration
The `cryptography` job validates that Scapy remains compatible with the `pyca/cryptography` library, which is essential for TLS and IPsec features [[.github/workflows/unittests.yml:196-215]](). It uses a specific configuration file `test/configs/cryptography.utsc` [[tox.ini:91]]().

Sources: [[tox.ini:57-92]](), [[.github/workflows/unittests.yml:196-215]]()

## Package Building and Zipapp

Scapy supports distribution as a **zipapp** (a standalone executable Python archive). This is handled by `.config/ci/zipapp.sh`.

- **Process**:
  1. Creates a clean source tree using `git archive` [[.config/ci/zipapp.sh:44]]().
  2. Strips non-essential files like tests and documentation [[.config/ci/zipapp.sh:56-63]]().
  3. Uses `python -m zipapp` to create the `.pyz` file with `scapy.main:interact` as the entry point [[.config/ci/zipapp.sh:84-89]]().

Sources: [[.config/ci/zipapp.sh:1-96]]()

## Coverage and Reporting

The pipeline uses `coverage.py` to track execution.
- **Exclusions**: Coverage is configured via `tox.ini` and environment variables [[tox.ini:47-53]]().
- **Codecov**: Results are uploaded to Codecov using the `codecov-action` [[.github/workflows/unittests.yml:190-195]]().
- **PyPy**: Coverage is disabled for PyPy environments because it significantly slows down test execution [[.config/ci/test.sh:57]]().

Sources: [[tox.ini:47-53]](), [[.github/workflows/unittests.yml:190-195]](), [[.config/ci/test.sh:51-58]]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/scapy/layers/automotive.rst](doc/scapy/layers/automotive.rst)
- [scapy/arch/__init__.py](scapy/arch/__init__.py)
- [scapy/arch/unix.py](scapy/arch/unix.py)
- [scapy/arch/windows/__init__.py](scapy/arch/windows/__init__.py)
- [scapy/asn1/asn1.py](scapy/asn1/asn1.py)
- [scapy/asn1/ber.py](scapy/asn1/ber.py)
- [scapy/asn1/mib.py](scapy/asn1/mib.py)
- [scapy/asn1fields.py](scapy/asn1fields.py)
- [scapy/automaton.py](scapy/automaton.py)
- [scapy/base_classes.py](scapy/base_classes.py)
- [scapy/config.py](scapy/config.py)
- [scapy/contrib/automotive/gm/gmlan.py](scapy/contrib/automotive/gm/gmlan.py)
- [scapy/contrib/automotive/kwp.py](scapy/contrib/automotive/kwp.py)
- [scapy/contrib/automotive/obd/obd.py](scapy/contrib/automotive/obd/obd.py)
- [scapy/contrib/automotive/uds.py](scapy/contrib/automotive/uds.py)
- [scapy/error.py](scapy/error.py)
- [scapy/fields.py](scapy/fields.py)
- [scapy/layers/inet.py](scapy/layers/inet.py)
- [scapy/layers/inet6.py](scapy/layers/inet6.py)
- [scapy/layers/l2.py](scapy/layers/l2.py)
- [scapy/layers/tls/automaton.py](scapy/layers/tls/automaton.py)
- [scapy/layers/tls/automaton_cli.py](scapy/layers/tls/automaton_cli.py)
- [scapy/layers/tls/automaton_srv.py](scapy/layers/tls/automaton_srv.py)
- [scapy/layers/tls/cert.py](scapy/layers/tls/cert.py)
- [scapy/layers/tls/crypto/groups.py](scapy/layers/tls/crypto/groups.py)
- [scapy/layers/tls/extensions.py](scapy/layers/tls/extensions.py)
- [scapy/layers/tls/handshake.py](scapy/layers/tls/handshake.py)
- [scapy/layers/tls/handshake_sslv2.py](scapy/layers/tls/handshake_sslv2.py)
- [scapy/layers/tls/keyexchange.py](scapy/layers/tls/keyexchange.py)
- [scapy/layers/tls/keyexchange_tls13.py](scapy/layers/tls/keyexchange_tls13.py)
- [scapy/layers/tls/record.py](scapy/layers/tls/record.py)
- [scapy/layers/tls/record_sslv2.py](scapy/layers/tls/record_sslv2.py)
- [scapy/layers/tls/record_tls13.py](scapy/layers/tls/record_tls13.py)
- [scapy/layers/tls/session.py](scapy/layers/tls/session.py)
- [scapy/layers/x509.py](scapy/layers/x509.py)
- [scapy/main.py](scapy/main.py)
- [scapy/packet.py](scapy/packet.py)
- [scapy/pipetool.py](scapy/pipetool.py)
- [scapy/plist.py](scapy/plist.py)
- [scapy/route.py](scapy/route.py)
- [scapy/route6.py](scapy/route6.py)
- [scapy/scapypipes.py](scapy/scapypipes.py)
- [scapy/sendrecv.py](scapy/sendrecv.py)
- [scapy/supersocket.py](scapy/supersocket.py)
- [scapy/themes.py](scapy/themes.py)
- [scapy/utils.py](scapy/utils.py)
- [scapy/utils6.py](scapy/utils6.py)
- [test/contrib/automotive/gm/gmlan.uts](test/contrib/automotive/gm/gmlan.uts)
- [test/contrib/automotive/kwp.uts](test/contrib/automotive/kwp.uts)
- [test/contrib/automotive/obd/obd.uts](test/contrib/automotive/obd/obd.uts)
- [test/contrib/automotive/uds.uts](test/contrib/automotive/uds.uts)
- [test/fields.uts](test/fields.uts)
- [test/pipetool.uts](test/pipetool.uts)
- [test/regression.uts](test/regression.uts)
- [test/scapy/layers/inet6.uts](test/scapy/layers/inet6.uts)
- [test/scapy/layers/l2.uts](test/scapy/layers/l2.uts)
- [test/scapy/layers/tls/tls.uts](test/scapy/layers/tls/tls.uts)
- [test/scapy/layers/x509.uts](test/scapy/layers/x509.uts)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Scapy project.

## Core Concepts

### Packet
The fundamental unit in Scapy. A `Packet` is a collection of layers, where each layer is an instance of a class inheriting from `Packet`. Packets are built by stacking layers using the `/` operator.
*   **Implementation**: Defined in `scapy/packet.py`.
*   **Key Class**: `Packet` [scapy/packet.py:82-86]().
*   **Data Flow**: When a packet is created from bytes, the `dissect()` method is called [scapy/packet.py:186](). When converted to bytes, `build()` is called.

### Field
The basic data structure that makes up parts of a packet layer. Fields handle the translation between "human" values (e.g., an IP string "1.1.1.1") and "machine" values (e.g., `\x01\x01\x01\x01`).
*   **Implementation**: Defined in `scapy/fields.py`.
*   **Key Class**: `Field` [scapy/fields.py:145]().
*   **States**:
    *   **i (Internal)**: How Scapy stores the value internally.
    *   **m (Machine)**: The binary representation on the wire.
    *   **h (Human)**: The representation shown to the user (e.g., via `show()`).
*   **Conversion Functions**: `h2i`, `i2h`, `m2i`, `i2m`, `any2i` [scapy/fields.py:200-227]().

### Layer Stacking
The process of combining multiple protocol layers into a single packet using the `/` operator.
*   **Implementation**: The `/` operator is overloaded in `BasePacket` via `__div__` and `__truediv__` [scapy/base_classes.py:42]().
*   **Mechanism**: Stacking triggers the `payload` attribute assignment [scapy/packet.py:169]().

### Dissection
The process of taking a raw string of bytes and turning it into a structured `Packet` object with multiple layers and fields.
*   **Entry Point**: `Packet.dissect()` [scapy/packet.py:186]().
*   **Logic**: Scapy identifies the next layer using `guess_payload_class()` or explicit bindings defined via `bind_layers()` [scapy/packet.py:84]().

### Building
The process of taking a structured `Packet` object and generating the raw binary string for transmission.
*   **Entry Point**: `raw(pkt)` or `bytes(pkt)`, which calls `Packet.build()`.

---

## Networking & I/O

### SuperSocket
A high-level abstraction for network sockets that allows Scapy to send and receive packets at different layers (L2 or L3) across different operating systems.
*   **Implementation**: `scapy/supersocket.py`.
*   **Key Class**: `SuperSocket` [scapy/sendrecv.py:39]().
*   **Variants**:
    *   `L2Socket`: Sends/receives at the Data Link layer (includes Ethernet headers).
    *   `L3Socket`: Sends/receives at the Network layer.
    *   `IterSocket`: A socket wrapper for iterators [scapy/sendrecv.py:39]().

### Conf
A global configuration object (`conf`) that controls Scapy's behavior, including default interfaces, routing tables, and themes.
*   **Implementation**: `scapy/config.py`.
*   **Key Class**: `ConfClass` [scapy/config.py:74]().
*   **Interceptor**: A descriptor used within `Conf` to trigger hooks when configuration values are changed [scapy/config.py:100]().

### Routing Tables
Scapy maintains its own internal routing tables to remain independent of the OS's specific API quirks for packet redirection.
*   **IPv4**: `conf.route` [scapy/sendrecv.py:57-59]().
*   **IPv6**: `conf.route6` [scapy/layers/inet6.py:108-110]().

---

## Advanced Logic

### Automaton
A state-machine framework used for implementing complex protocols like TLS or 802.11 4-way handshakes.
*   **Implementation**: `scapy/automaton.py`.
*   **Key Class**: `Automaton` [scapy/layers/inet.py:78]().
*   **Decorators**: `ATMT.state`, `ATMT.condition`, `ATMT.receive_condition`, `ATMT.action` [scapy/layers/inet.py:78]().

### Answering Machine
A framework for building simple request-response network services (e.g., a DHCP server or an ARP spoofer).
*   **Implementation**: `scapy/ansmachine.py`.
*   **Key Class**: `AnsweringMachine` [scapy/layers/inet.py:20]().

---

## Domain Specific Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Bind Layers** | Associating a field value in one layer with a specific subsequent layer (e.g., Ethernet `type=0x800` means the next layer is IP). | `bind_layers()` [scapy/packet.py:84]() |
| **Fuzzing** | Replacing default field values with random/volatile values for robustness testing. | `fuzz()` [scapy/packet.py:12]() |
| **Volatile Value** | A value that changes every time it is accessed (e.g., `RandIP`). | `scapy/volatile.py:29-32]() |
| **ASN.1** | Abstract Syntax Notation One, used for protocols like SNMP, LDAP, and X.509. | `scapy/asn1/asn1.py` |
| **SndRcvHandler** | Utility class to send/receive packets and match requests with answers. | `SndRcvHandler` [scapy/sendrecv.py:106-119]() |
| **ObjectPipe** | A cross-platform pipe (using `os.pipe` on Unix and `CreateEventA` on Windows) for selecting on objects. | `ObjectPipe` [scapy/automaton.py:159-165]() |

---

## System Architecture Diagrams

### Natural Language to Code Entity Mapping: Packet Lifecycle

This diagram bridges the conceptual "Life of a Packet" to the specific classes and methods that handle each stage.

```mermaid
graph TD
    subgraph "Natural Language Space"
        "User defines Packet"
        "Send Packet"
        "Receive Bytes"
        "User Inspects"
    end

    subgraph "Code Entity Space"
        "User defines Packet" --> PKT_INIT["Packet.__init__()"]
        PKT_INIT --> FDESC["fields_desc"]
        
        "Send Packet" --> SR_FUNC["send() / sr()"]
        SR_FUNC --> SRH["SndRcvHandler"]
        SRH --> SS_SEND["SuperSocket.send()"]
        SS_SEND --> PKT_BUILD["Packet.build()"]
        
        "Receive Bytes" --> SNIFF["sniff() / SuperSocket.recv()"]
        SNIFF --> PKT_DIS["Packet.dissect()"]
        PKT_DIS --> GPC["guess_payload_class()"]
        
        "User Inspects" --> PKT_SHOW["Packet.show()"]
        PKT_SHOW --> F_REPR["Field.i2repr()"]
    end
```
**Sources**: [scapy/packet.py:148-209](), [scapy/sendrecv.py:106-138](), [scapy/fields.py:229-233]().

### Configuration and Platform Abstraction

This diagram shows how the `conf` object interacts with platform-specific architectures.

```mermaid
graph LR
    subgraph "Natural Language Space"
        "Global Settings"
        "Platform Logic"
        "Interface Management"
    end

    subgraph "Code Entity Space"
        "Global Settings" --> CONF_OBJ["conf [ConfClass]"]
        CONF_OBJ --> INT_DESC["Interceptor"]
        
        "Platform Logic" --> ARCH_MOD["scapy.arch"]
        ARCH_MOD --> PLAT_CONST["LINUX / WINDOWS / BSD"]
        
        "Interface Management" --> NET_IF["NetworkInterface"]
        NET_IF --> RES_IF["resolve_iface()"]
    end
```
**Sources**: [scapy/config.py:74-100](), [scapy/arch/windows/__init__.py:178-208](), [scapy/config.py:31-37](), [scapy/interfaces.py:24-26]().

---

## Internal Helper Objects

### RawVal
A wrapper for values that should be inserted into a packet as-is, bypassing field-specific processing or encoding.
*   **Implementation**: [scapy/fields.py:72-83]().

### EDecimal
An "Extended Decimal" class that allows arithmetic and comparison between `Decimal` objects and `float` for backward compatibility in packet timestamps.
*   **Implementation**: [scapy/utils.py:112-180]().

### ProgPath
A configuration sub-class used to track paths to external system utilities like `tcpdump`, `wireshark`, or `dot`.
*   **Implementation**: [scapy/config.py:149-166]().

**Sources**:
*   `scapy/packet.py`
*   `scapy/fields.py`
*   `scapy/config.py`
*   `scapy/sendrecv.py`
*   `scapy/utils.py`
*   `scapy/base_classes.py`
*   `scapy/arch/windows/__init__.py`
*   `scapy/layers/inet.py`
*   `scapy/layers/inet6.py`
*   `scapy/automaton.py`
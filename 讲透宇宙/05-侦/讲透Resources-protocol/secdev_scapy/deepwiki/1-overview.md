<!-- source: DeepWiki mcp.deepwiki.com · repo secdev/scapy · page 1 Overview · fetched 2026-11-16 -->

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


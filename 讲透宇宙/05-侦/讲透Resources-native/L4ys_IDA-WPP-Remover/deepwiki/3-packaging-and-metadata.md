<!-- source: DeepWiki mcp.deepwiki.com · repo L4ys/IDA-WPP-Remover · page 3 Packaging and Metadata · fetched 2026-11-16 -->

# Packaging and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [ida-plugin.json](ida-plugin.json)

</details>



The "Packaging and Metadata" section outlines the distribution mechanics, ecosystem integration standards, and licensing terms governing `IDA-WPP-Remover`. Proper packaging enables automated installation utilities (such as `hcli`) to parse plugin capabilities, target platforms, and entry points, while licensing ensures compliance with open-source distribution models. 

For detailed technical specifications, refer to the child pages:
- [ida-plugin.json Manifest](#3.1) — Fields of the IDA metadata descriptor: `entryPoint`, `platforms`, `categories`, `urls`, and `version`.
- [Licensing (GPL-3.0)](#3.2) — GPLv3 copyleft terms relevant to users and contributors of the plugin.

Sources: [ida-plugin.json:1-33](), [LICENSE:1-138]()

---

## Distribution Overview

The plugin is structured for seamless integration into the IDA Pro environment through standard directory layouts or package managers. Distribution relies on two primary root files: `ida-plugin.json`, which defines machine-readable metadata for package management [ida-plugin.json:1-33](), and `LICENSE`, which establishes legal permissions under the GNU General Public License [LICENSE:1-138]().

```mermaid
graph TD
    Root["IDA-WPP-Remover Repository"] --> Manifest["ida-plugin.json"]
    Root --> License["LICENSE"]
    Root --> Code["wpp_remover.py"]

    Manifest --> Meta["Defines version, entryPoint, platforms, and categories"]
    License --> Terms["Defines GPL-3.0 copyleft terms and user freedoms"]

    subgraph "Metadata & Distribution Space"
    Manifest
    License
    end

    subgraph "Code Entity Space"
    Code
    end
```
*Diagram 1: Mapping distribution components from the repository structure to ecosystem roles.*

Sources: [ida-plugin.json:1-33](), [LICENSE:1-138]()

---

## 3.1 ida-plugin.json Manifest

The `ida-plugin.json` file serves as the IDA metadata descriptor, allowing tools and plugin registries to identify the plugin's properties without parsing Python code directly. It specifies configuration properties such as the metadata format version (`IDAMetadataDescriptorVersion`), the primary script entry point (`entryPoint`), supported operating systems and architectures (`platforms`), and classification categories [ida-plugin.json:1-33]().

```mermaid
graph LR
    Json["ida-plugin.json"] --> Ver["IDAMetadataDescriptorVersion: 1"]
    Json --> Plugin["plugin object"]
    
    Plugin --> Name["name: wpp-remover"]
    Plugin --> Entry["entryPoint: wpp_remover.py"]
    Plugin --> Lic["license: GPL-3.0"]
    Plugin --> Plats["platforms: windows, linux, macos"]
    Plugin --> Cats["categories: decompilation, vulnerability-research"]

    subgraph "Manifest Configuration Space"
    Json
    Ver
    Plugin
    end
```
*Diagram 2: Overview of metadata fields defined within the manifest.*

For a comprehensive breakdown of each schema field, expected data types, and registry requirements, see [ida-plugin.json Manifest](#3.1).

Sources: [ida-plugin.json:1-33]()

---

## 3.2 Licensing (GPL-3.0)

`IDA-WPP-Remover` is licensed under the GNU General Public License Version 3.0 (GPLv3). This license grants users the legal freedom to copy, modify, and distribute the software, provided that derivative works retain the same freedoms and make source code available [LICENSE:1-138]().

For detailed legal terms, obligations regarding modified distributions, and developer protections, see [Licensing (GPL-3.0)](#3.2).

Sources: [LICENSE:1-138]()

---


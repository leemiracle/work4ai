<!-- source: DeepWiki mcp.deepwiki.com · repo 0xCAFEDECAF/VanBus · page 4 Build, CI and Developer Tooling · fetched 2026-11-16 -->

# Build, CI and Developer Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/compile.yml](.github/workflows/compile.yml)
- [LICENSE](LICENSE)
- [examples/LiveWebPage/Wifi.ino](examples/LiveWebPage/Wifi.ino)
- [library.json](library.json)
- [library.properties](library.properties)

</details>



## Purpose and Scope

This page provides a high-level overview of the packaging manifests, continuous integration (CI) pipelines, and developer tooling utilized in the `VanBus` repository. These systems ensure cross-platform compatibility across Espressif ESP8266 and ESP32 hardware architectures, automate compilation checks for example sketches, and facilitate distribution through the Arduino Library Manager and PlatformIO registries.

For detailed technical breakdowns, refer to the following child pages:
- [Continuous Integration Workflows](#4.1) — Automated testing matrix (`compile.yml`) and library linting (`arduino-lint.yml`).
- [IDE Environment Scripts and extras/](#4.2) — Environment setup scripts (`ArduinoIdeEnv.(sh|bat)`), board launchers, schematics, and configuration assets.
- [Library Packaging and Distribution](#4.3) — Dual manifests (`library.json`, `library.properties`), versioning policies, and license configuration.

Sources: [.github/workflows/compile.yml:1-81](), [library.json:1-24](), [library.properties:1-9]()

---

## 4.1. Continuous Integration Workflows

To maintain reliability across multiple hardware platforms and core versions, the repository employs automated GitHub Actions workflows. The primary workflow file, [.github/workflows/compile.yml](), defines a build matrix that targets both ESP8266 (`esp8266:esp8266`) and various ESP32 core versions (`esp32:esp32@1.0.6`, `esp32:esp32@2.0.17`, and latest `esp32:esp32`) using the `arduino/setup-arduino-cli` action [.github/workflows/compile.yml:1-72]().

```mermaid
graph TD
    sub:Workflow["GitHub Actions CI"]
    sub:Matrix["Matrix Build Configuration"]
    sub:ESP8266["esp8266:esp8266 (d1_mini)"]
    sub:ESP32_Old["esp32:esp32@1.0.6"]
    sub:ESP32_Mid["esp32:esp32@2.0.17"]
    sub:ESP32_Latest["esp32:esp32"]
    sub:Compile["arduino-cli compile"]

    sub:Workflow --> sub:Matrix
    sub:Matrix --> sub:ESP8266
    sub:Matrix --> sub:ESP32_Old
    sub:Matrix --> sub:ESP32_Mid
    sub:Matrix --> sub:ESP32_Latest
    
    sub:ESP8266 --> sub:Compile
    sub:ESP32_Old --> sub:Compile
    sub:ESP32_Mid --> sub:Compile
    sub:ESP32_Latest --> sub:Compile

    classDef default stroke:#000,fill:#fff;
```
*Figure 4.1: CI Build Matrix and Compilation Pipeline*

For details on the matrix configuration, board options, dependency management (such as `websockets-library-version`), and linting rules, see [Continuous Integration Workflows](#4.1).

Sources: [.github/workflows/compile.yml:1-81]()

---

## 4.2. IDE Environment Scripts and `extras/`

The `extras/` directory houses developer resources, schematics, board setting screenshots, and helper launch scripts designed to streamline local setup in the Arduino IDE. Scripts such as `extras/Scripts/ArduinoIdeEnv.sh` and `extras/Scripts/ArduinoIdeEnv.bat` help configure portable or pre-configured IDE environments tailored for VAN bus development. Per-example launchers (`ESP32_IDE` / `ESP8266_IDE`) ensure correct compilation flags and board parameters are applied out-of-the-box.

```mermaid
graph TD
    sub:Extras["extras/ Directory"]
    sub:Scripts["extras/Scripts/ArduinoIdeEnv.(sh|bat)"]
    sub:Launchers["Per-Example Launchers (ESP32_IDE / ESP8266_IDE)"]
    sub:Assets["Schematics and Board Screenshots"]

    sub:Extras --> sub:Scripts
    sub:Extras --> sub:Launchers
    sub:Extras --> sub:Assets

    classDef default stroke:#000,fill:#fff;
```
*Figure 4.2: Developer Tooling and IDE Layout in extras/*

For detailed instructions on configuring local development tools, setting up board parameters, and reviewing hardware schematics, see [IDE Environment Scripts and extras/](#4.2).

Sources: [library.json:1-24]()

---

## 4.3. Library Packaging and Distribution

`VanBus` supports dual packaging manifests to integrate seamlessly with both the Arduino IDE and PlatformIO ecosystems:
- `library.properties`: The standard manifest consumed by the Arduino IDE and Arduino Library Manager, defining metadata, categories, compatible architectures (`architectures=esp8266,esp32`), and versioning (`version=0.5.1`) [library.properties:1-9]().
- `library.json`: The Package Manager manifest used by PlatformIO, specifying repository URLs, authors, framework bindings (`frameworks=arduino`), platform targets (`espressif8266`, `espressif32`), and file exclusion rules (`exclude: "tests"`) [library.json:1-24]().

Additionally, the library is distributed under the terms of the MIT License, protecting open-source contributions [LICENSE:1-21]().

```mermaid
graph TD
    sub:Package["VanBus Distribution"]
    sub:Prop["library.properties (Arduino IDE)"]
    sub:Json["library.json (PlatformIO)"]
    sub:License["LICENSE (MIT)"]

    sub:Package --> sub:Prop
    sub:Package --> sub:Json
    sub:Package --> sub:License

    classDef default stroke:#000,fill:#fff;
```
*Figure 4.3: Package Manifests and Distribution Assets*

For detailed information regarding versioning policies, manifest schemas, and registry publication steps, see [Library Packaging and Distribution](#4.3).

Sources: [library.json:1-24](), [library.properties:1-9](), [LICENSE:1-21]()

---


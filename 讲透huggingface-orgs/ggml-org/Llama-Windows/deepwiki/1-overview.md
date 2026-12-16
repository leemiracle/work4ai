<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/Llama-Windows · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [App.xaml.cs](App.xaml.cs)
- [LlamaApp.HuggingFace/Catalog.cs](LlamaApp.HuggingFace/Catalog.cs)
- [LlamaApp.LlamaCpp/LlamaManager.cs](LlamaApp.LlamaCpp/LlamaManager.cs)
- [LlamaApp.Tests/CatalogTests.cs](LlamaApp.Tests/CatalogTests.cs)
- [README.md](README.md)
- [Views/MainWindow.xaml](Views/MainWindow.xaml)
- [Views/MainWindow.xaml.cs](Views/MainWindow.xaml.cs)

</details>



## Purpose and Scope
Llama for Windows is a tray-only WinUI 3 desktop application that wraps and supervises a local `llama.cpp` inference server (`llama.exe`) [README.md:3-20](). It provides zero-setup binary discovery via `LlamaManager`, model browsing and downloading from the Hugging Face Hub via `Catalog`, context-length and quantization management via GGUF headers, and a spotlight chat overlay (`Alt+Space`) backed by a WebView2 chat interface [README.md:3-20](), [LlamaApp.LlamaCpp/LlamaManager.cs:11-38](), [LlamaApp.HuggingFace/Catalog.cs:8-16](). 

This parent page summarizes the overarching architecture and points to dedicated child pages for detailed exploration of the codebase.

Sources: [README.md:3-20](), [LlamaApp.LlamaCpp/LlamaManager.cs:11-38](), [LlamaApp.HuggingFace/Catalog.cs:8-16]()

---

## System Architecture Overview

The system is split into a modular .NET 10 solution containing the main WinUI 3 shell (`MainWindow`), a protocol/runtime supervisor (`LlamaManager`), a catalog/hub client (`Catalog`), and bootstrap/lifecycle management (`App`) [README.md:5-20](), [LlamaApp.LlamaCpp/LlamaManager.cs:39-40](), [Views/MainWindow.xaml.cs:24-25](), [App.xaml.cs:6-12]().

### Diagram: System Component Architecture to Code Entities
```mermaid
graph TD
    UI["WinUI 3 Shell (Views/MainWindow.xaml.cs)"] --> Manager["Server Supervisor (LlamaApp.Llama/LlamaManager.cs)"]
    Manager --> Process["Local llama.cpp Server (llama.exe)"]
    UI --> Hub["Catalog & Hub Client (LlamaApp.HuggingFace/Catalog.cs)"]
    Hub --> HF["Hugging Face Hub API"]
    Manager --> AppBootstrap["Application Bootstrap (App.xaml.cs)"]
```
Sources: [README.md:5-20](), [LlamaApp.LlamaCpp/LlamaManager.cs:39-40](), [Views/MainWindow.xaml.cs:24-25](), [App.xaml.cs:6-12]()

---

## Application Activation & Control Flow

The entry point delegates initialization to `App.OnLaunched` in `App.xaml.cs`, handling single-instance detection, handoff payloads, and activating the tray flyout shell (`MainWindow`).

### Diagram: Activation and Bootstrap Flow
```mermaid
graph TD
    Entry["Process Launch (App.xaml.cs)"] --> SingleInstance["Single-Instance Check (AppInstance.FindOrRegisterForKey)"]
    SingleInstance -->|Secondary Instance| Handoff["Instance Handoff (InstanceHandoff.Signal)"]
    SingleInstance -->|Primary Instance| Init["Bootstrap Logging & Dispatcher (App.OnLaunched)"]
    Init --> Shell["Tray Shell Startup (MainWindow.xaml.cs)"]
    Shell --> Supervisor["Runtime Supervision (LlamaManager.EnsureLlamaOrDownloadAsync)"]
```
Sources: [App.xaml.cs:33-130](), [Views/MainWindow.xaml.cs:24-25](), [LlamaApp.LlamaCpp/LlamaManager.cs:25-30]()

---

## 1.1. Solution Layout and Getting Started

The codebase is organized into multiple projects targeting .NET 10 under a Windows-only MSIX packaging structure [README.md:44-58](). The solution relies on specific platform configurations (`x86`, `x64`, `ARM64`) rather than `Any CPU` for executable projects due to WinUI 3 and MSIX apphost requirements [README.md:46-54](). 

For full details on project responsibilities (`LlamaApp`, `LlamaApp.Common`, `LlamaApp.LlamaCpp`, `LlamaApp.HuggingFace`, and test suites), build instructions, and local development setup, see [Solution Layout and Getting Started](#1.1).

Sources: [README.md:44-89]()

---

## 1.2. Application Lifecycle and Activation

The application starts via bootstrap logic in `App.xaml.cs`, ensuring single-instance execution, managing protocol deep links (`llama://`), handling file associations (`.gguf` Open With handlers), registering global hotkeys (`Alt+Space` for the spotlight overlay), and managing startup registration and localized logging [README.md:15-24](), [App.xaml.cs:75-130]().

For detailed information on instance handoff, shell integration, and activation flows, see [Application Lifecycle and Activation](#1.2).

Sources: [README.md:15-24](), [App.xaml.cs:75-130]()

---


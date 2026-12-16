<!-- source: DeepWiki mcp.deepwiki.com · repo supertone-oss-archive/supertonic · page 5 Repository Tooling and Conventions · fetched 2026-11-19 -->

# Repository Tooling and Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [LICENSE](LICENSE)
- [cpp/CMakeLists.txt](cpp/CMakeLists.txt)
- [csharp/.gitignore](csharp/.gitignore)
- [test_all.sh](test_all.sh)

</details>



## Purpose and Scope

This page covers cross-cutting repository mechanics and conventions for the Supertonic codebase. It addresses unified multi-port testing infrastructure, Git version control configurations (including Git LFS and platform ignores), asset management strategies, and documentation media structure. 

As a parent page, this section provides a high-level summary of repository tooling and directs readers to specialized child pages for granular technical details. For multi-port verification mechanics, see [Cross-Language Test Script](#5.1). For asset symlinking, LFS tracking, and ignore conventions, see [Assets, Ignore Rules, and Media](#5.2).

Sources:
- `test_all.sh` [test_all.sh:1-189]()
- `.gitattributes` [.gitattributes:1-3]()
- `csharp/.gitignore` [csharp/.gitignore:1-41]()

---

## 5.1 Cross-Language Test Script

The Supertonic repository maintains parity across multiple language ports (Python, C++, Rust, Go, Java, C#, Node.js, and Swift) using a centralized orchestration script: `test_all.sh` [test_all.sh:1-189](). This script standardizes verification by feeding identical test inputs, voice styles, and parameters into each runtime environment, then gathering metrics and comparing outputs.

Users can select from multiple execution modes within the script, including default inference, batch processing, and long-form multi-chunk text generation [test_all.sh:22-63](). The script automates cleanup of result artifacts [test_all.sh:78-106]() and computes aggregate statistics on generated audio files (such as total size and average file size) [test_all.sh:142-170]().

```mermaid
graph TD
    UserSelection["User Test Mode Choice"] --> Script[test_all.sh]
    Script --> Clean["Clean results/ Folders"]
    Clean --> RunPython["Run Python Port py/example_onnx.py"]
    Clean --> RunCPP["Run C++ Port cpp/build/example_onnx"]
    Clean --> RunRust["Run Rust Port rust/src/example_onnx.rs"]
    Clean --> RunGo["Run Go Port go/example_onnx.go"]
    Clean --> RunCSharp["Run C# Port csharp/ExampleONNX.cs"]
    Clean --> RunJava["Run Java Port java/ExampleONNX.java"]
    Clean --> RunNode["Run Node.js Port nodejs/example_onnx.js"]
    Clean --> RunSwift["Run Swift Port swift/Sources/ExampleONNX.swift"]
    RunPython --> Stats["show_stats() Metric Aggregation"]
    RunCPP --> Stats
    RunRust --> Stats
    RunGo --> Stats
    RunCSharp --> Stats
    RunJava --> Stats
    RunNode --> Stats
    RunSwift --> Stats
```
*Figure 1: Orchestration of multi-port verification via `test_all.sh`.*

For full details on test suites, parameter passing, and port output validation, refer to [Cross-Language Test Script](#5.1).

Sources:
- `test_all.sh` [test_all.sh:1-189]()

---

## 5.2 Assets, Ignore Rules, and Media

Managing binary weights, build artifacts, and documentation visuals across multiple language ecosystems requires strict repository conventions. Large ONNX model weights (`assets/onnx/*.onnx`) are tracked using Git LFS, configured explicitly in `.gitattributes` [.gitattributes:1-3](). 

Platform-specific and build-generated files are excluded from source control using granular `.gitignore` files tailored to each language framework (such as `csharp/.gitignore` [csharp/.gitignore:1-41](), which targets `bin/`, `obj/`, visual studio metadata, and output WAV files).

```mermaid
graph TD
    RepoRoot["Repository Root"] --> GitAttrs[".gitattributes"]
    RepoRoot --> IgnoreFiles["Per-Directory .gitignore"]
    RepoRoot --> AssetsDir["assets/"]
    
    GitAttrs --> LFSFilter["Filter LFS for assets/onnx/*.onnx"]
    GitAttrs --> LinguistIgnore["Ignore web/ and ios/ via linguist"]
    
    IgnoreFiles --> CSharpIgnore["csharp/.gitignore excludes bin/ and results/wav"]
    
    AssetsDir --> OnnxModels["assets/onnx/"]
    AssetsDir --> VoiceStyles["assets/voice_styles/"]
```
*Figure 2: Repository-wide asset control and ignore rule hierarchy.*

For details on setting up per-language asset symlinks, Git LFS hooks, and documentation media storage, refer to [Assets, Ignore Rules, and Media](#5.2).

Sources:
- `.gitattributes` [.gitattributes:1-3]()
- `csharp/.gitignore` [csharp/.gitignore:1-41]()

---


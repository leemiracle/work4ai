<!-- source: DeepWiki mcp.deepwiki.com · repo openctp/openctp · page 3 Language Bindings · fetched 2026-11-12 -->

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ctpapi-python/readme.md](ctpapi-python/readme.md)
- [ctpopt-python/readme.md](ctpopt-python/readme.md)
- [readme.md](readme.md)

</details>



## Purpose and Scope

This section provides an overview of how openctp extends the CTPAPI standard interface beyond C++ to support multiple programming languages. The language bindings allow developers to use the CTPAPI in Python, Java, Go, Rust, C#, and C, making the trading platform accessible to diverse developer communities without requiring C++ expertise.

For detailed Python implementation specifics, see [Python Bindings](#3.1). For information about the SWIG-based build system and compilation process, see [Build System and Compilation](#3.2). For other language implementations, see [Other Language Bindings](#3.3). For the underlying CTPAPI interface that these bindings wrap, see [CTPAPI Standard Interface](#2.1).

---

## Language Bindings Architecture

The language bindings layer sits between the native CTPAPI C++ interface and user applications, providing language-specific wrappers that maintain the same API structure across all supported languages. This approach ensures consistency while leveraging language-specific idioms and features.

```mermaid
graph TB
    subgraph "Native CTPAPI Layer"
        TRADER_H["ThostFtdcTraderApi.h<br/>CThostFtdcTraderApi<br/>CThostFtdcTraderSpi"]
        MD_H["ThostFtdcMdApi.h<br/>CThostFtdcMdApi<br/>CThostFtdcMdSpi"]
        TRADER_LIB["thosttraderapi.dll/so"]
        MD_LIB["thostmduserapi.dll/so"]
    end
    
    subgraph "Wrapper Generation Layer"
        SWIG["SWIG Interface Generator"]
        BOOST["Boost.Locale<br/>Character Encoding"]
        CMAKE["CMake Build System"]
    end
    
    subgraph "Language-Specific Bindings"
        PY_PKG["Python Packages<br/>openctp-ctp<br/>openctp-ctpopt"]
        JAVA_PKG["Java Package<br/>ctpapi-java"]
        GO_PKG["Go Package<br/>ctpapi-go"]
        RUST_PKG["Rust Package<br/>ctpapi-rust"]
        CS_PKG["C# Package<br/>ctpapi-csharp"]
        C_PKG["C Package<br/>ctpapi-c"]
    end
    
    subgraph "User Applications"
        PY_APP["Python Trading Apps"]
        JAVA_APP["Java Trading Apps"]
        GO_APP["Go Trading Apps"]
        OTHER_APP["Rust/C#/C Apps"]
    end
    
    TRADER_H --> SWIG
    MD_H --> SWIG
    CMAKE --> SWIG
    BOOST --> SWIG
    
    SWIG --> PY_PKG
    SWIG -.-> JAVA_PKG
    SWIG -.-> GO_PKG
    SWIG -.-> RUST_PKG
    SWIG -.-> CS_PKG
    SWIG -.-> C_PKG
    
    TRADER_LIB --> PY_PKG
    MD_LIB --> PY_PKG
    TRADER_LIB -.-> JAVA_PKG
    TRADER_LIB -.-> GO_PKG
    
    PY_PKG --> PY_APP
    JAVA_PKG --> JAVA_APP
    GO_PKG --> GO_APP
    RUST_PKG --> OTHER_APP
    CS_PKG --> OTHER_APP
    C_PKG --> OTHER_APP
```

**Architecture Overview**: Language bindings are generated from the native C++ CTPAPI headers using SWIG (Simplified Wrapper and Interface Generator). The wrapper generation layer handles three critical tasks:

1. **Interface Translation**: SWIG parses C++ headers and generates language-specific wrapper code that exposes C++ classes, methods, and callbacks in the target language
2. **Character Encoding**: Boost.Locale handles conversion between C++ narrow strings (GB2312/GBK) and language-specific string types (UTF-8 for Python, UTF-16 for Java/C#)
3. **Build Orchestration**: CMake configures the compilation process for different platforms (Windows/Linux) and architectures (32-bit/64-bit)

The generated bindings link against the native CTPAPI libraries (`thosttraderapi.dll/so` and `thostmduserapi.dll/so`) at runtime, meaning the same DLL swapping mechanism that enables multi-broker support works transparently through the language bindings.

**Sources:** [readme.md:46-58](), [ctpapi-python/readme.md:1-108](), [ctpopt-python/readme.md:1-114]()

---

## Available Language Bindings

The following table summarizes the language bindings available in the openctp ecosystem:

| Language | Package Name | Repository | Distribution Method | Primary Use Cases |
|----------|-------------|------------|---------------------|-------------------|
| Python | `openctp-ctp`<br/>`openctp-ctpopt` | [ctpapi-python](https://github.com/openctp/openctp-ctp-python)<br/>[ctpopt-python](https://github.com/openctp/openctp-ctpopt-python) | PyPI, Direct Download | Strategy development, rapid prototyping, data analysis |
| Java | `ctpapi-java` | ctpapi-java/ | Direct Download | Enterprise applications, Android trading apps |
| Go | `ctpapi-go` | ctpapi-go/ | Direct Download | High-performance services, microservices architecture |
| Rust | `ctpapi-rust` | ctpapi-rust/ | Direct Download | Systems programming, performance-critical applications |
| C# | `ctpapi-csharp` | ctpapi-csharp/ | Direct Download | Windows desktop applications, .NET ecosystem |
| C | `ctpapi-c` | ctpapi-c/ | Direct Download | Legacy system integration, embedded systems |

**Version Support:**
- **CTPAPI Python bindings** support versions 6.3.15 through 6.7.2
- **CTPOPT Python bindings** support versions 3.5.8 through 3.7.0
- Other language bindings follow similar version compatibility

**Sources:** [readme.md:46-58](), [ctpapi-python/readme.md:5-15](), [ctpopt-python/readme.md:5-15]()

---

## Python Bindings: Primary Distribution Channel

Python bindings are the most mature and widely used language interface in the openctp ecosystem, available through two distinct packages:

### Package Structure

```mermaid
graph LR
    subgraph "openctp-ctp Package"
        CTP_PY["thosttraderapi.py<br/>thostmduserapi.py"]
        CTP_EXT["_thosttraderapi.pyd/so<br/>_thostmduserapi.pyd/so"]
        CTP_DLL["thosttraderapi.dll/so<br/>thostmduserapi.dll/so"]
    end
    
    subgraph "openctp-ctpopt Package"
        OPT_PY["soptthosttraderapi.py<br/>soptthostmduserapi.py"]
        OPT_EXT["_soptthosttraderapi.pyd/so<br/>_soptthostmduserapi.pyd/so"]
        OPT_DLL["soptthosttraderapi.dll/so<br/>soptthostmduserapi.dll/so"]
    end
    
    subgraph "User Python Code"
        USER["import thosttraderapi<br/>import thostmduserapi<br/>import soptthosttraderapi"]
    end
    
    USER --> CTP_PY
    USER --> OPT_PY
    CTP_PY --> CTP_EXT
    CTP_EXT --> CTP_DLL
    OPT_PY --> OPT_EXT
    OPT_EXT --> OPT_DLL
```

**Package Components**:

1. **Python Interface Modules** (`.py` files): Auto-generated by SWIG, these provide Pythonic class definitions and method signatures. For example, `CThostFtdcTraderApi` and `CThostFtdcTraderSpi` classes with all their methods.

2. **Native Extension Modules** (`.pyd` on Windows, `.so` on Linux): Compiled C++ code that bridges Python and the native CTPAPI. These are prefixed with underscore (e.g., `_thosttraderapi.pyd`).

3. **Native CTPAPI Libraries**: The underlying DLLs/SOs that implement the actual trading protocol. These can be swapped to connect to different brokers while keeping Python code unchanged.

**Installation Methods**:

```bash
# Install CTPAPI Python bindings via pip
pip install openctp-ctp==6.3.15.* -i https://pypi.tuna.tsinghua.edu.cn/simple

# Install CTP Stock Options Python bindings via pip
pip install openctp-ctpopt==3.7.0.* -i https://pypi.tuna.tsinghua.edu.cn/simple
```

Alternatively, pre-built packages are available for direct download at [http://openctp.cn/CTPAPI-Python.html](http://openctp.cn/CTPAPI-Python.html).

**Sources:** [ctpapi-python/readme.md:1-16](), [ctpopt-python/readme.md:1-16](), [readme.md:46-48]()

---

## Build System Architecture

All language bindings share a common build architecture based on SWIG and CMake. The build process transforms C++ headers into language-specific wrapper code, compiles it with the necessary dependencies, and produces distributable packages.

```mermaid
graph TB
    subgraph "Input Artifacts"
        HEADERS["CTPAPI Headers<br/>ThostFtdcTraderApi.h<br/>ThostFtdcMdApi.h<br/>ThostFtdcUserApiStruct.h"]
        SWIG_I["SWIG Interface Files<br/>thosttraderapi.i<br/>thostmduserapi.i"]
    end
    
    subgraph "Build Configuration"
        CMAKE_LISTS["CMakeLists.txt"]
        ENV_VARS["Environment Variables<br/>BOOST_INCLUDE<br/>BOOST_LIB<br/>PYTHON_INCLUDE<br/>PYTHON_LIB"]
    end
    
    subgraph "Generation Phase"
        SWIG_GEN["swig -python -c++"]
        WRAPPER_CXX["Generated Wrapper<br/>thosttraderapi_wrap.cxx<br/>thostmduserapi_wrap.cxx"]
        INTERFACE_PY["Generated Python<br/>thosttraderapi.py<br/>thostmduserapi.py"]
    end
    
    subgraph "Compilation Phase"
        CPP_COMPILE["C++ Compiler<br/>MSVC/GCC/Clang"]
        BOOST_LINK["Link Boost.Locale<br/>Character Encoding"]
        CTPAPI_LINK["Link CTPAPI<br/>thosttraderapi.dll/so"]
    end
    
    subgraph "Output Artifacts"
        EXTENSION["Native Extension<br/>_thosttraderapi.pyd/so<br/>_thostmduserapi.pyd/so"]
        PACKAGE["Python Package<br/>openctp-ctp<br/>openctp-ctpopt"]
    end
    
    HEADERS --> SWIG_I
    SWIG_I --> SWIG_GEN
    CMAKE_LISTS --> SWIG_GEN
    ENV_VARS --> CMAKE_LISTS
    
    SWIG_GEN --> WRAPPER_CXX
    SWIG_GEN --> INTERFACE_PY
    
    WRAPPER_CXX --> CPP_COMPILE
    BOOST_LINK --> CPP_COMPILE
    CTPAPI_LINK --> CPP_COMPILE
    
    CPP_COMPILE --> EXTENSION
    EXTENSION --> PACKAGE
    INTERFACE_PY --> PACKAGE
```

**Build Dependencies**:

The build system requires several components to be installed and configured:

1. **SWIG** (3.0+): Parses C++ headers and generates wrapper code
2. **Boost Libraries**: Specifically `boost::locale` for GB2312/GBK to UTF-8 conversion (critical for Chinese market data)
3. **CMake** (3.0+): Cross-platform build configuration
4. **C++ Compiler**: Visual Studio (Windows), GCC/Clang (Linux)
5. **Target Language SDK**: Python development headers, Java JDK, Go toolchain, etc.

**Environment Setup**: The build process relies on environment variables to locate dependencies:

- `BOOST_INCLUDE`: Path to Boost headers (e.g., `E:\boost_1_73_0`)
- `BOOST_LIB`: Path to Boost libraries (e.g., `E:\boost_1_73_0\stage\lib`)
- `PYTHON_INCLUDE`: Path to Python headers (e.g., `C:\Program Files\Python312\include`)
- `PYTHON_LIB`: Path to Python libraries (e.g., `C:\Program Files\Python312\libs`)

**Sources:** [ctpapi-python/readme.md:19-27](), [ctpopt-python/readme.md:19-27]()

---

## Character Encoding Handling

A critical function of the language bindings is handling character encoding conversions. CTPAPI uses GB2312/GBK encoding for Chinese text (contract names, error messages, etc.), while modern programming languages typically use UTF-8 (Python 3, Go) or UTF-16 (Java, C#). The Boost.Locale library performs these conversions transparently within the wrapper layer.

```mermaid
graph LR
    subgraph "CTPAPI Native"
        CTP_STR["GB2312/GBK Strings<br/>合约名称: rb2501<br/>错误信息"]
    end
    
    subgraph "Wrapper Layer"
        BOOST["Boost.Locale<br/>Character Conversion"]
    end
    
    subgraph "Language Runtime"
        PY_STR["Python UTF-8<br/>str objects"]
        JAVA_STR["Java UTF-16<br/>String objects"]
        GO_STR["Go UTF-8<br/>string type"]
    end
    
    CTP_STR --> BOOST
    BOOST --> PY_STR
    BOOST --> JAVA_STR
    BOOST --> GO_STR
    
    PY_STR --> BOOST
    JAVA_STR --> BOOST
    GO_STR --> BOOST
    BOOST --> CTP_STR
```

**Encoding Flow**:
- **Inbound**: CTPAPI callbacks deliver GB2312/GBK → Boost converts to UTF-8/UTF-16 → Language-specific strings
- **Outbound**: Language strings → Boost converts to GB2312/GBK → CTPAPI request fields

This automatic conversion ensures that Python/Java/Go developers can work with native string types without manual encoding/decoding logic, while maintaining compatibility with the Chinese financial market infrastructure.

**Sources:** [ctpapi-python/readme.md:25](), [ctpopt-python/readme.md:25]()

---

## Distribution and Deployment

Language bindings are distributed through multiple channels to accommodate different user preferences and network environments:

### Distribution Channels

| Channel | Languages | Advantages | Use Cases |
|---------|-----------|------------|-----------|
| **PyPI** | Python | Standard Python packaging, dependency management | Production deployments, automated builds |
| **Direct Download** | All languages | No firewall issues, specific version control | Corporate environments, air-gapped systems |
| **Source Build** | All languages | Customization, debugging, latest features | Development, troubleshooting |

### Deployment Models

**Model 1: Package Installation (Python)**
```
User System
├── Python Interpreter
├── openctp-ctp package (from pip)
│   ├── thosttraderapi.py
│   ├── _thosttraderapi.pyd/so
│   └── thosttraderapi.dll/so (production CTP)
└── user_strategy.py
```

**Model 2: DLL Swapping for Multi-Broker Support**
```
User System
├── Python Interpreter
├── openctp-ctp package
│   ├── thosttraderapi.py
│   ├── _thosttraderapi.pyd/so
│   └── thosttraderapi_se.dll/so (TTS simulation) ← Swapped DLL
└── user_strategy.py (unchanged code)
```

The key architectural feature is that the Python code (`user_strategy.py`) remains identical when switching between brokers—only the underlying native library (`thosttraderapi.dll/so`) is replaced. This is possible because all broker adapters implement the same CTPAPI interface.

**Sources:** [ctpapi-python/readme.md:5-15](), [readme.md:5]()

---

## Cross-Language API Consistency

All language bindings maintain consistent API structure and naming conventions, enabling knowledge transfer between languages:

| C++ Class/Method | Python | Java | Go | Notes |
|------------------|--------|------|-----|-------|
| `CThostFtdcTraderApi` | `CThostFtdcTraderApi` | `CThostFtdcTraderApi` | `CThostFtdcTraderApi` | Trading API class |
| `CThostFtdcTraderSpi` | `CThostFtdcTraderSpi` | `CThostFtdcTraderSpi` | `CThostFtdcTraderSpi` | Callback interface |
| `ReqUserLogin()` | `ReqUserLogin()` | `ReqUserLogin()` | `ReqUserLogin()` | Login method |
| `OnRspUserLogin()` | `OnRspUserLogin()` | `OnRspUserLogin()` | `OnRspUserLogin()` | Login callback |
| `CThostFtdcInputOrderField` | `CThostFtdcInputOrderField` | `CThostFtdcInputOrderField` | `CThostFtdcInputOrderField` | Order input structure |

This consistency means:
- **Documentation is portable**: CTPAPI documentation written for C++ applies to all languages
- **Code translation is straightforward**: Examples can be translated between languages with minimal changes
- **Developer mobility**: Developers can switch languages without relearning the API

**Sources:** [ctpapi-python/readme.md:1-2](), [ctpopt-python/readme.md:1-2]()

---

## Relationship to Other Components

The language bindings integrate with other openctp components:

- **Client Applications** ([TickTrader](#4.1), [ViTrader](#4.2)): Python bindings power the GUI and CLI clients
- **Development Tools** ([ctpcommand](#5.1), [prices](#5.2)): Built using the Python bindings
- **Broker Adapters** ([Broker Adapters and Compatibility Layer](#2.2)): Language bindings provide access to all 13+ broker adapters through the same code interface
- **Build System** ([Build System and Compilation](#3.2)): Detailed build instructions for self-compilation

For specific implementation details of the Python bindings, including code examples and usage patterns, see [Python Bindings](#3.1). For information about building bindings from source, including environment setup and compilation commands, see [Build System and Compilation](#3.2). For brief overviews of Java, Go, Rust, C#, and C bindings, see [Other Language Bindings](#3.3).

**Sources:** [readme.md:1-110]()

---


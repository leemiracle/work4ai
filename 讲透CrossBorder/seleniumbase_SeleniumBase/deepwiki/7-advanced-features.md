<!-- source: DeepWiki mcp.deepwiki.com · repo seleniumbase/SeleniumBase · page 7 Advanced Features · fetched 2026-11-17 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [_config.yml](_config.yml)
- [examples/ReadMe.md](examples/ReadMe.md)
- [examples/behave_bdd/ReadMe.md](examples/behave_bdd/ReadMe.md)
- [examples/capabilities/ReadMe.md](examples/capabilities/ReadMe.md)
- [examples/example_logs/ReadMe.md](examples/example_logs/ReadMe.md)
- [examples/master_qa/ReadMe.md](examples/master_qa/ReadMe.md)
- [help_docs/ReadMe.md](help_docs/ReadMe.md)
- [help_docs/customizing_test_runs.md](help_docs/customizing_test_runs.md)
- [help_docs/desired_capabilities.md](help_docs/desired_capabilities.md)
- [help_docs/features_list.md](help_docs/features_list.md)
- [help_docs/happy_customers.md](help_docs/happy_customers.md)
- [help_docs/recorder_mode.md](help_docs/recorder_mode.md)
- [integrations/behave/ReadMe.md](integrations/behave/ReadMe.md)
- [mkdocs.yml](mkdocs.yml)
- [mkdocs_build/prepare.py](mkdocs_build/prepare.py)
- [seleniumbase/masterqa/ReadMe.md](seleniumbase/masterqa/ReadMe.md)
- [seleniumbase/utilities/selenium_grid/ReadMe.md](seleniumbase/utilities/selenium_grid/ReadMe.md)

</details>



## Purpose and Scope

This document covers specialized SeleniumBase features that extend beyond standard browser automation and test execution. These advanced capabilities include hybrid manual-automated testing via MasterQA, distributed test execution using Selenium Grid, automated test recording and code generation, interactive website tours and slide presentations, visual regression testing with baseline comparisons, mobile device emulation, an MCP server for AI agent integration, and environment integrations such as Docker, Linux Xvfb, and cloud CI/CD.

This is a parent page providing high-level overviews. For detailed instructions, refer to the child pages:
- [MasterQA Hybrid Testing](#7.1)
- [Selenium Grid Integration](#7.2)
- [Recorder Mode and Test Generation](#7.3)
- [Website Tours and Presentations](#7.4)
- [Visual Testing and Baseline Comparison](#7.5)
- [Mobile Testing and Device Emulation](#7.6)
- [MCP Server for AI Agents](#7.7)
- [Other Integrations (Node.js, Brython, Linux, Cloud)](#7.8)

For basic test authoring, see [Test Syntax Patterns and Formats](#5.2). For standard browser automation modes, see [Browser Control and Automation](#4).

---

## 7.1. MasterQA Hybrid Testing

MasterQA combines automated browser actions with manual human verification checkpoints. The `MasterQA` class extends `BaseCase` and pauses automation at designated verification points to display interactive dialogs asking the tester to visually confirm correctness [seleniumbase/masterqa/master_qa.py:19-517]().

### Architecture Overview

Diagram: MasterQA Architecture and Code Entities
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        TestScript["UserTestScript"]
        HumanVerifier["HumanTester"]
    end

    subgraph "CodeEntitySpace"
        MasterQAClass["MasterQA (seleniumbase/masterqa/master_qa.py)"]
        VerifyMethod["self.verify() (seleniumbase/masterqa/master_qa.py)"]
        BaseCaseClass["BaseCase (seleniumbase/core/base_case.py)"]
        JqueryConfirm["JqueryConfirm Dialog"]
    end

    TestScript -->|inherits| MasterQAClass
    MasterQAClass -->|extends| BaseCaseClass
    TestScript -->|invokes| VerifyMethod
    VerifyMethod -->|triggers| JqueryConfirm
    JqueryConfirm -->|prompts| HumanVerifier
    HumanVerifier -->|returns response| MasterQAClass
```
Sources: [seleniumbase/masterqa/master_qa.py:19-517](), [seleniumbase/masterqa/ReadMe.md:1-61]()

The `MasterQA` class handles verification pop-ups and collects test results into CSV summaries [seleniumbase/masterqa/master_qa.py:170-294](). For details, see [MasterQA Hybrid Testing](#7.1).

Sources: [seleniumbase/masterqa/master_qa.py:1-517](), [seleniumbase/masterqa/ReadMe.md:1-61]()

---

## 7.2. Selenium Grid Integration

SeleniumBase supports distributed test execution through Selenium Grid for running tests across multiple machines and browser configurations simultaneously [examples/capabilities/ReadMe.md:1-118]().

### Grid Connection Configuration

Grid connection is configured via command-line options such as `--server=SERVER`, `--port=PORT`, `--protocol=PROTOCOL`, and `--cap_file=CAP_FILE.py` or `--cap-string` [examples/capabilities/ReadMe.md:10-17](). Users can also initialize a local Grid using `sbase grid-hub start` and `sbase grid-node start` [examples/capabilities/ReadMe.md:113-116]().

For details, see [Selenium Grid Integration](#7.2).

Sources: [examples/capabilities/ReadMe.md:1-118](), [seleniumbase/utilities/selenium_grid/ReadMe.md:1-50]()

---

## 7.3. Recorder Mode and Test Generation

The SeleniumBase Recorder captures browser interactions and generates test code in multiple formats through a browser extension and CLI commands like `sbase mkrec` [help_docs/recorder_mode.md:8-20]().

### Recorder Workflow

The Recorder injects `recorder_js.py` into the page, evaluates robust selectors via `getBestSelector()`, saves actions to the browser's `sessionStorage`, and processes them via `recorder_helper.py` to output generated test files [help_docs/recorder_mode.md:111-115]().

For details, see [Recorder Mode and Test Generation](#7.3).

Sources: [help_docs/recorder_mode.md:1-115](), [seleniumbase/fixtures/js_utils.py:1-100]()

---

## 7.4. Website Tours and Presentations

SeleniumBase provides systems for creating interactive web content: **Tours** for walkthroughs on existing websites, and **Presenter** for generating standalone HTML presentations [help_docs/ReadMe.md:79-80]().

### Tour Libraries and Presenter System
- **Tours**: Utilize five distinct JavaScript libraries: **IntroJS**, **Bootstrap Tour**, **DriverJS**, **Shepherd**, and **Hopscotch** [help_docs/ReadMe.md:79](). Managed via `self.create_tour()`, `self.add_tour_step()`, and `self.play_tour()` [examples/tour_examples/ReadMe.md:46-95]().
- **Presenter**: Allows creating Reveal.js based slide decks using Python commands like `create_presentation()`, `add_slide()`, and `begin_presentation()` [help_docs/ReadMe.md:80]().

For details, see [Website Tours and Presentations](#7.4).

Sources: [examples/tour_examples/ReadMe.md:1-100](), [examples/presenter/ReadMe.md:1-100]()

---

## 7.5. Visual Testing and Baseline Comparison

Visual testing compares the current page layout against a saved baseline using `self.check_window()` [examples/visual_testing/ReadMe.md:1-70](). 

### Comparison Levels
- **Level 0**: Dry Run (prints differences without failing) [examples/visual_testing/ReadMe.md:34-35]()
- **Level 1**: Tags Only (compares HTML tag names) [examples/visual_testing/ReadMe.md:36-37]()
- **Level 2**: Tags + Attribute Names [examples/visual_testing/ReadMe.md:38-39]()
- **Level 3**: Full Strict (compares tags, attributes, and values) [examples/visual_testing/ReadMe.md:40-41]()

Baselines are managed using `visual_helper.py` and the `--visual_baseline` flag [examples/visual_testing/ReadMe.md:1-70](). For details, see [Visual Testing and Baseline Comparison](#7.5).

Sources: [examples/visual_testing/ReadMe.md:1-70](), [seleniumbase/core/visual_helper.py:1-110]()

---

## 7.6. Mobile Testing and Device Emulation

SeleniumBase supports mobile device emulation through Chrome's mobile metrics and user agent strings [help_docs/mobile_testing.md:1-50](). This is activated via the `--mobile` flag, `--metrics`, `--agent`, or through `Driver(mobile=True)` [help_docs/customizing_test_runs.md:93-98]()

Default device emulation configurations are defined in `constants.py` [seleniumbase/fixtures/constants.py:360-371](). For details, see [Mobile Testing and Device Emulation](#7.6).

Sources: [help_docs/mobile_testing.md:1-50](), [seleniumbase/fixtures/constants.py:360-371]()

---

## 7.7. MCP Server for AI Agents

The `seleniumbase-mcp` server located in `mcp_servers/` exposes Pure CDP Mode capabilities as Model Context Protocol (MCP) tools [README.md:46](). 

### MCP Architecture and Tools

Diagram: MCP Server and CDP Integration
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AIAgent["AIModelAgent"]
        UserPrompt["NaturalLanguagePrompt"]
    end

    subgraph "CodeEntitySpace"
        MCPServer["seleniumbase-mcp (mcp_servers/)"]
        CDPClient["sb_cdp.Chrome (seleniumbase/fixtures/cdp_driver/)"]
        CDPProtocol["ChromeDevToolsProtocol"]
    end

    UserPrompt -->|sent to| AIAgent
    AIAgent -->|invokes tool via MCP| MCPServer
    MCPServer -->|drives session via| CDPClient
    CDPClient -->|executes commands via| CDPProtocol
```
Sources: [README.md:46](), [mcp_servers/README.md:1-50]()

The server handles tool catalogs, session lifecycles, and error reporting for AI harnesses [README.md:46](). For details, see [MCP Server for AI Agents](#7.7).

Sources: [README.md:46](), [mcp_servers/README.md:1-50]()

---

## 7.8. Other Integrations (Node.js, Brython, Linux, Cloud)

SeleniumBase includes a variety of auxiliary integrations located in the `integrations/` directory [mkdocs.yml:120-132]().

### Integration Modules
- **Node.js**: Demo servers and test runners (`integrations/node_js`) [mkdocs.yml:132]()
- **Brython**: In-browser Python execution support.
- **Linux & Cloud**: Xvfb virtual frame buffer scripts, Jenkins configuration scripts for Google Cloud and Azure, and GitHub Actions workflow templates (`integrations/github/workflows`) [mkdocs.yml:122-130]()
- **Docker**: Containerization definitions (`integrations/docker/ReadMe.md`) [mkdocs.yml:120]()

For details, see [Other Integrations (Node.js, Brython, Linux, Cloud)](#7.8).

Sources: [mkdocs.yml:120-132](), [integrations/docker/ReadMe.md:1-50]()

---


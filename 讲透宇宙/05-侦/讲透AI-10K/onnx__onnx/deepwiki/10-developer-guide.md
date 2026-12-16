<!-- source: DeepWiki mcp.deepwiki.com · repo onnx/onnx · page 10 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [INSTALL.md](INSTALL.md)
- [docs/AddNewOp.md](docs/AddNewOp.md)
- [docs/DimensionDenotation.md](docs/DimensionDenotation.md)
- [docs/ManagingExperimentalOps.md](docs/ManagingExperimentalOps.md)
- [docs/MetadataProps.md](docs/MetadataProps.md)
- [docs/ShapeInference.md](docs/ShapeInference.md)
- [docs/TypeDenotation.md](docs/TypeDenotation.md)

</details>



This developer guide serves as a high-level entry point for contributors to the ONNX project, providing an overview of contribution workflows, operator creation processes, documentation generation, and automation guidelines. As an open standard format for machine learning models [CLAUDE.md:7-9](), ONNX requires deliberate and standardized contributions. 

For comprehensive, step-by-step instructions on defining new operators, see [Adding New Operators](#10.1). For details on generating operator reference documentation, see [Operator Documentation Generation](#10.2). For complete guidelines on the contribution process and development workflows, see [Contributing Guidelines and Development Workflow](#10.3). For information on automated contributor tooling and agent instructions, see [AI Agent Skills and Instructions](#10.4).

Sources: [CLAUDE.md:7-9](), [CONTRIBUTING.md:7-38]()

## Adding New Operators

Adding a new operator or updating an existing operator version involves defining its schema, implementing type and shape inference functions, writing reference implementations, and adding backend tests [docs/AddNewOp.md:36-60](). Operators must balance generality and implementation complexity, adhering to established framework semantics (such as NumPy) where applicable [docs/AddNewOp.md:51-60](). Contributors must modify specific C++ and Python source files, such as registering the schema under `onnx/defs/<domain>/defs.cc` and providing a reference implementation in `onnx/reference/ops/op_<lowercase_name>.py` [docs/AddNewOp.md:65-76]().

For detailed step-by-step instructions, schema definition rules, inference functions, and test requirements, see [Adding New Operators](#10.1).

**Diagram: Operator Addition and Implementation Architecture**
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Prop["Operator Proposal & Model Motivation"]
        Spec["Framework Semantics & Design"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        SchemaDef[""onnx/defs/<domain>/defs.cc"" -->|"Register via"| OpReg[""ONNX_OPERATOR_SET_SCHEMA""]
        InfFunc[""TypeAndShapeInferenceFunction"""]
        RefImpl[""onnx/reference/ops/op_<lowercase_name>.py"" -->|"Implements"| OpRun[""OpRun base class""]
        Tests[""onnx/backend/test/case/node/<lowercase_name>.py"""]
    end

    Prop --> SchemaDef
    Spec --> InfFunc
    SchemaDef --> RefImpl
    RefImpl --> Tests
```
Sources: [docs/AddNewOp.md:36-79](), [CONTRIBUTING.md:39-44]()

## Operator Documentation Generation

ONNX maintains synchronization between core C++ operator schemas and its markdown documentation through automated generation pipelines [CONTRIBUTING.md:119-136](). The build and documentation systems extract operator metadata, type constraints, attribute descriptions, and code examples directly from `OpSchema` definitions to produce comprehensive references like `docs/Operators.md` and `docs/Changelog.md` [CLAUDE.md:68-76](). Contributors must never edit these markdown files manually; instead, they update the underlying C++ sources and invoke the generation scripts [CLAUDE.md:68-76]().

For details on `gen_doc.py`, documentation update scripts, and automatic Markdown generation from schemas, see [Operator Documentation Generation](#10.2).

**Diagram: Documentation Generation Pipeline**
```mermaid
flowchart LR
    subgraph CodeEntitySpace ["Code Entity Space"]
        Defs[""onnx/defs/""] -->|"OpSchema Registry"| GenDoc[""onnx/defs/gen_doc.py""]
        Snippets[""onnx/backend/test/""] -->|"Code Snippets"| GenDoc
    end

    subgraph OutputSpace ["Generated Documentation"]
        GenDoc --> OpMD[""docs/Operators.md""]
        GenDoc --> ChangeMD[""docs/Changelog.md""]
        GenDoc --> CovMD[""docs/TestCoverage.md""]
    end
```
Sources: [CONTRIBUTING.md:119-136](), [CLAUDE.md:68-76]()

## Contributing Guidelines and Development Workflow

Contributing code to ONNX involves following established community standards, code quality checks, and pull request workflows [CONTRIBUTING.md:50-81](). The project provides a reproducible development environment via the cross-platform [Pixi package manager](https://prefix.dev/) (`pixi.toml`), which manages editable package installations, C++ building, and test suite executions [INSTALL.md:39-60](), [CONTRIBUTING.md:54-81](). Code quality is strictly enforced using `lintrunner`, which orchestrates linters like `ruff`, `mypy`, and `clang-format` to ensure zero-error states prior to pull request submission [CLAUDE.md:51-60]().

For comprehensive details on the contribution process, PR templates, issue tracking, and testing requirements, see [Contributing Guidelines and Development Workflow](#10.3).

**Diagram: Development and Quality Assurance Workflow**
```mermaid
flowchart TD
    subgraph CodeEntitySpace ["Code Entity Space"]
        PixiEnv[""pixi run install"""] --> Build[""Editable Build (.setuptools-cmake-build/)""]
        Build --> EditFiles["Modify C++ / Python Files"]
        EditFiles --> Lint[""lintrunner (ruff, mypy, clang-format)""]
        Lint --> Tests[""pixi run gtest & pixi run pytest""]
    end

    subgraph GitWorkflow ["Version Control"]
        Tests --> Commit["""git commit -s" (DCO Sign-off)"""]
        Commit --> PR["Submit Pull Request using .github/pull_request_template.md"]
    end
```
Sources: [INSTALL.md:39-60](), [CONTRIBUTING.md:54-81](), [CLAUDE.md:51-66]()

## AI Agent Skills and Instructions

To assist automated contributors and AI agents interacting with the codebase, ONNX provides specialized instruction files and task definitions under `.agents/skills`, `.claude/instructions`, `CLAUDE.md`, `AGENTS.md`, and GitHub Copilot configuration files [CLAUDE.md:1-12](), [AGENTS.md:1-12](). These configuration artifacts establish strict norms regarding vendor neutrality, backward compatibility preservation, commit message formatting (Conventional Commits), and step-by-step automated routines for tasks such as adding operators, shape inference functions, and function bodies [.github/copilot-instructions.md:1-18]().

For detailed documentation on agent capabilities, specific skill files, and automated task execution boundaries, see [AI Agent Skills and Instructions](#10.4).

**Diagram: AI Agent Guidance and Instruction Architecture**
```mermaid
flowchart TD
    subgraph InstructionFiles ["Instruction & Agent Spaces"]
        ClaudeMd[""CLAUDE.md""]
        AgentsMd[""AGENTS.md""]
        CopilotInst["".github/copilot-instructions.md""]
        AgentSkills["".agents/skills/ & .claude/instructions/"""]
    end

    subgraph AgentTasks ["Automated Execution"]
        InstructionFiles --> AddOp["Add Operator Task"]
        InstructionFiles --> ShapeInf["Add Shape Inference Task"]
        InstructionFiles --> FuncBody["Add Function Body Task"]
    end

    subgraph QualityGates ["Validation & PR Standards"]
        AddOp --> ConvCommit["Conventional Commits Title Format"]
        ShapeInf --> LintCheck[""lintrunner" Validation"]
        FuncBody --> DCO["DCO Sign-off & PR Template"]
    end
```
Sources: [CLAUDE.md:1-25](), [AGENTS.md:1-25](), [.github/copilot-instructions.md:1-18]()

---


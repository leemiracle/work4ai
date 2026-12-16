<!-- source: DeepWiki mcp.deepwiki.com · repo Deng-m1/MaliangAINovalWriter · page 3 Development Workflow · fetched 2026-11-12 -->

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .cursor/rules/documentation_links.mdc
- .cursor/rules/project_overview.mdc

</details>



This document describes the development workflow, project organization, and collaboration practices for the MaliangAINovalWriter platform. It covers the project structure, documentation system, development methodology, and quality assurance processes used to coordinate frontend and backend development.

For information about setting up the development environment, see [Development Environment Setup](#3.1). For coding standards and guidelines, see [Code Style and Quality Guidelines](#3.2). For details about the documentation organization, see [Documentation System](#3.3).

## Project Structure and Organization

The MaliangAINovalWriter project follows a structured approach with clear separation between frontend and backend components, comprehensive documentation, and organized development artifacts.

### Project Directory Layout

```mermaid
graph TD
    ROOT["MaliangAINovalWriter/"]
    
    subgraph "Core Applications"
        FRONTEND["AINoval/<br/>Flutter Frontend"]
        BACKEND["AINovalServer/<br/>Spring Boot Backend"]
    end
    
    subgraph "Documentation System"
        DOC_LINKS[".cursor/rules/documentation_links.mdc<br/>Central Documentation Index"]
        PROJ_OVERVIEW[".cursor/rules/project_overview.mdc<br/>Project Entry Points"]
        ARCH_DOC["项目架构说明.md<br/>Architecture Documentation"]
        VERSION_DOC["版本控制功能说明.md<br/>Version Control Guide"]
    end
    
    subgraph "Development Documentation"
        REQUIREMENTS["需求文档/<br/>Requirements Documentation"]
        PROTOTYPES["原型图/<br/>UI/UX Prototypes"]
        TESTING["测试计划与文档/<br/>Testing Plans"]
        BACKEND_DEV["后端开发文档/<br/>Backend Development Docs"]
        FRONTEND_ITER["前端产品敏捷迭代计划/<br/>Frontend Agile Iteration"]
    end
    
    subgraph "API Testing"
        POSTMAN_ROOT["postman/<br/>API Collections"]
    end
    
    ROOT --> FRONTEND
    ROOT --> BACKEND
    ROOT --> DOC_LINKS
    ROOT --> PROJ_OVERVIEW
    ROOT --> ARCH_DOC
    ROOT --> VERSION_DOC
    ROOT --> REQUIREMENTS
    ROOT --> PROTOTYPES
    ROOT --> TESTING
    ROOT --> BACKEND_DEV
    ROOT --> FRONTEND_ITER
    ROOT --> POSTMAN_ROOT
```

**Sources:** [.cursor/rules/documentation_links.mdc:6-24](), [.cursor/rules/project_overview.mdc:8-15]()

### Development Methodology

The project follows an agile development approach with iterative development cycles and collaborative practices between frontend and backend teams. The frontend and backend maintain their own specific entry points and README files to guide developers.

```mermaid
graph TB
    subgraph "Development Process"
        REQUIREMENTS_PHASE["Requirements Analysis<br/>需求文档/ directory"]
        DESIGN_PHASE["UI/UX Design<br/>原型图/ directory"]
        DEVELOPMENT_PHASE["Parallel Development"]
        TESTING_PHASE["Testing & QA<br/>测试计划与文档/ directory"]
    end
    
    subgraph "Frontend Development"
        FE_PLAN["前端产品敏捷迭代计划/<br/>Frontend Agile Planning"]
        FE_ENTRY["AINoval/lib/main.dart<br/>Frontend Entry"]
        FE_README["AINoval/README.md<br/>Frontend Guide"]
    end
    
    subgraph "Backend Development"
        BE_PLAN["后端开发文档/<br/>Backend Development Docs"]
        BE_ENTRY["AiNovelServerApplication.java<br/>Backend Entry"]
        BE_README["AINovalServer/README.md<br/>Backend Guide"]
    end
    
    subgraph "Integration & Deployment"
        API_TESTING["postman/ API Testing"]
        PERF_TESTING["PERFORMANCE_TESTING.md<br/>Performance Validation"]
    end
    
    REQUIREMENTS_PHASE --> DESIGN_PHASE
    DESIGN_PHASE --> DEVELOPMENT_PHASE
    DEVELOPMENT_PHASE --> FE_PLAN
    DEVELOPMENT_PHASE --> BE_PLAN
    FE_PLAN --> FE_ENTRY
    FE_ENTRY --> FE_README
    BE_PLAN --> BE_ENTRY
    BE_ENTRY --> BE_README
    FE_README --> TESTING_PHASE
    BE_README --> TESTING_PHASE
    TESTING_PHASE --> API_TESTING
    API_TESTING --> PERF_TESTING
```

**Sources:** [.cursor/rules/project_overview.mdc:10-14](), [.cursor/rules/documentation_links.mdc:10-24]()

## Documentation Workflow

The project maintains a comprehensive documentation system organized into specialized directories with clear ownership and update responsibilities, managed primarily through Cursor Rules (`.mdc` files).

### Documentation Organization Structure

| Documentation Type | File/Directory | Purpose | Target Audience |
|-------------------|-----------|---------|----------------|
| Central Index | `.cursor/rules/documentation_links.mdc` | Master list of all documentation resources | All developers |
| Project Entry | `.cursor/rules/project_overview.mdc` | High-level entry points for FE and BE | New developers |
| Architecture | `项目架构说明.md` | System architecture overview | Technical leads, architects |
| Backend Performance | `AINovalServer/PERFORMANCE_TESTING.md` | Guidelines for load and stress testing | Backend developers, QA |
| Version Control | `版本控制功能说明.md` | Git workflow and versioning logic | All developers |
| API Collections | `postman/` | API testing and documentation | All developers |

### Documentation Maintenance Process

```mermaid
graph LR
    subgraph "Central Documentation Hub"
        DOC_LINKS_MDC[".cursor/rules/documentation_links.mdc<br/>Central Index"]
        PROJ_OVERVIEW_MDC[".cursor/rules/project_overview.mdc<br/>Project Entry Points"]
    end
    
    subgraph "Feature Documentation"
        REQUIREMENTS_DIR["需求文档/<br/>Product Requirements"]
        PROTOTYPES_DIR["原型图/<br/>UI/UX Mockups"]
        TESTING_DIR["测试计划与文档/<br/>Test Plans"]
    end
    
    subgraph "Technical Documentation"
        BACKEND_DOCS["后端开发文档/<br/>BE Design Docs"]
        FRONTEND_DOCS["前端产品敏捷迭代计划/<br/>FE Agile Planning"]
        ARCH_MD["项目架构说明.md<br/>System Architecture"]
    end
    
    DOC_LINKS_MDC --> REQUIREMENTS_DIR
    DOC_LINKS_MDC --> PROTOTYPES_DIR
    DOC_LINKS_MDC --> TESTING_DIR
    DOC_LINKS_MDC --> BACKEND_DOCS
    DOC_LINKS_MDC --> FRONTEND_DOCS
    DOC_LINKS_MDC --> ARCH_MD
    
    PROJ_OVERVIEW_MDC --> ARCH_MD
```

**Sources:** [.cursor/rules/documentation_links.mdc:6-24](), [.cursor/rules/project_overview.mdc:10-15]()

## Development Process and Team Collaboration

The development workflow emphasizes parallel development with clear integration points and comprehensive testing at multiple levels.

### Core Entry Points

The project defines specific entry points for starting the development environment:

- **Backend**: `com.ainovel.server.AiNovelServerApplication` [AINovalServer/src/main/java/com/ainovel/server/AiNovelServerApplication.java:11-11]()
- **Frontend**: `AINoval/lib/main.dart` [AINoval/lib/main.dart:10-10]()

### Sprint and Iteration Management

The team coordinates through specialized documentation directories:

1.  **Requirement Validation**: Handled within the `需求文档/` directory.
2.  **Agile Planning**: Frontend tasks are tracked in `前端产品敏捷迭代计划/`.
3.  **Backend Design**: Technical implementation details are stored in `后端开发文档/`.
4.  **Performance Verification**: Guided by `AINovalServer/PERFORMANCE_TESTING.md`.

**Sources:** [.cursor/rules/documentation_links.mdc:14-22](), [.cursor/rules/project_overview.mdc:10-11]()

## Testing and Quality Assurance Workflow

The project implements a multi-layered testing approach covering manual UI testing, API validation via Postman, and backend performance testing.

### Testing Infrastructure

```mermaid
graph TB
    subgraph "API & Performance"
        POSTMAN_ROOT["postman/<br/>Global API Collections"]
        PERF_MD["AINovalServer/PERFORMANCE_TESTING.md<br/>Performance Guide"]
    end
    
    subgraph "Quality Assurance"
        TEST_PLANS["测试计划与文档/<br/>Test Strategies"]
        BACKEND_README["AINovalServer/README.md<br/>Testing Procedures"]
    end
    
    POSTMAN_ROOT --> TEST_PLANS
    PERF_MD --> BACKEND_README
```

**Sources:** [.cursor/rules/documentation_links.mdc:14-23](), [.cursor/rules/project_overview.mdc:14-14]()

## Project Governance and Standards

The development workflow enforces consistent project standards through global configuration and documentation guidelines.

### Version Control and Collaboration

The project uses Git for version control with structured branching and documentation practices as outlined in `版本控制功能说明.md`. The development team coordinates through:

1.  **Centralized Indexing**: All developers refer to `.cursor/rules/documentation_links.mdc` to find relevant specifications.
2.  **API Coordination**: Through Postman collections and `AINovalServer/README.md`.
3.  **Performance Monitoring**: Via automated performance testing and reporting documented in `PERFORMANCE_TESTING.md`.

**Sources:** [.cursor/rules/documentation_links.mdc:11-14](), [.cursor/rules/project_overview.mdc:12-15]()

---


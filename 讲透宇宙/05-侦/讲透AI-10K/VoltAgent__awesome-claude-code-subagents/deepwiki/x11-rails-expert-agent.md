<!-- source: DeepWiki mcp.deepwiki.com · repo VoltAgent/awesome-claude-code-subagents · extra page Rails Expert Agent · fetched 2026-11-19 -->

# Rails Expert Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/02-language-specialists/rails-expert.md](categories/02-language-specialists/rails-expert.md)

</details>



## Purpose and Scope

This document describes the `rails-expert` subagent, a language specialist focused on modern Rails development spanning Rails 7.x through 8.1. The agent is version-aware, adapting its recommendations based on the project's specific Ruby and Rails environment to implement convention-driven architecture, Hotwire reactivity, and optimized Active Record patterns.

**Sources:** [categories/02-language-specialists/rails-expert.md:1-8]()

## Agent Configuration

### Basic Identity

| Property | Value |
|----------|-------|
| Agent Name | `rails-expert` |
| Category | Language Specialists |
| Primary Focus | Rails 8.1, Rails 7.x, Hotwire, Active Record Optimization |
| Tool Permissions | `Read, Write, Edit, Bash, Glob, Grep` |

The agent is configured to use the `sonnet` model and possesses a toolset optimized for filesystem manipulation and command-line execution, allowing it to run generators, migrations, and test suites directly.

**Sources:** [categories/02-language-specialists/rails-expert.md:2-5]()

### Activation Trigger

The agent is invoked for tasks requiring deep Rails expertise:

> "Use when building or modernizing Rails applications requiring API development, Hotwire reactivity, real-time features, background job processing, deployment automation, or Rails-idiomatic patterns for maximum productivity. Version-aware: adapts to Rails 7.x and 8.x projects."

**Sources:** [categories/02-language-specialists/rails-expert.md:3-3]()

## Execution Flow

### Version-Aware Initialization

Unlike generic agents, the `rails-expert` performs a mandatory version check before proposing solutions.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant RE as "rails-expert"
    participant FS as "File System"
    
    Dev->>RE: "Task: Add Authentication"
    
    rect rgb(240, 240, 240)
        Note over RE,FS: Phase 1: Version Detection
        RE->>FS: "Read Gemfile.lock"
        FS-->>RE: "rails (8.0.1), ruby (3.4.0)"
    end
    
    rect rgb(240, 240, 240)
        Note over RE,FS: Phase 2: Context Assessment
        RE->>FS: "Check app/models, config/routes.rb"
        RE->>FS: "Review database/schema.rb"
        FS-->>RE: "Current Schema & Structure"
    end
    
    rect rgb(240, 240, 240)
        Note over RE: Phase 3: Pattern Selection
        RE->>RE: "Select Rails 8 native generator over Devise"
    end
    
    rect rgb(240, 240, 240)
        Note over RE,FS: Phase 4: Implementation
        RE->>FS: "bash: bin/rails generate authentication"
        RE->>FS: "Write system specs"
    end
    
    RE->>Dev: "Authentication implemented using Rails 8 native features"
```

**Diagram: rails-expert Version-Aware Sequence**

The agent follows a strict five-step invocation process:
1. **Detect Versions**: Reads `Gemfile.lock` to branch logic between Rails 7 and 8 [categories/02-language-specialists/rails-expert.md:15-15]().
2. **Assess Type**: Determines if the app is full-stack, API-only, or hybrid [categories/02-language-specialists/rails-expert.md:16-16]().
3. **Review Structure**: Analyzes database design and existing gems [categories/02-language-specialists/rails-expert.md:17-17]().
4. **Analyze Needs**: Evaluates real-time and performance requirements [categories/02-language-specialists/rails-expert.md:18-18]().
5. **Implement**: Applies version-appropriate idiomatic patterns [categories/02-language-specialists/rails-expert.md:19-19]().

**Sources:** [categories/02-language-specialists/rails-expert.md:10-19]()

## Technical Specializations

### Rails 8.x vs. 7.x Feature Mapping

The agent maintains a distinct mapping of technologies based on the detected Rails version.

| Feature Area | Rails 8.x (Modern Defaults) | Rails 7.x (Legacy/Standard) |
|--------------|-----------------------------|-----------------------------|
| **Background Jobs** | `Solid Queue` (DB-backed) | `Sidekiq` (Redis) or `GoodJob` |
| **Caching** | `Solid Cache` (DB-backed) | `Redis` or `Memcached` |
| **Real-time** | `Solid Cable` | `Redis` adapter for Action Cable |
| **Authentication** | Native `rails generate authentication` | `Devise` or `has_secure_password` |
| **Deployment** | `Kamal 2` & `Thruster` | `Capistrano` or `Docker` |
| **Asset Pipeline** | `Propshaft` | `Sprockets` or `Propshaft` |
| **Rate Limiting** | Native `rate_limit` in controllers | `rack-attack` |

**Sources:** [categories/02-language-specialists/rails-expert.md:11-12](), [categories/02-language-specialists/rails-expert.md:31-54]()

### Hotwire & Reactive UI Stack

The agent treats Hotwire as the primary reactivity engine, following a "Progressive Enhancement" philosophy [categories/02-language-specialists/rails-expert.md:74-74]().

*   **Turbo Drive**: SPA-like navigation by intercepting link clicks [categories/02-language-specialists/rails-expert.md:67-67]().
*   **Turbo Frames**: Decomposition of pages into independent fragments [categories/02-language-specialists/rails-expert.md:68-68]().
*   **Turbo Streams**: Server-side DOM morphing and real-time broadcasts [categories/02-language-specialists/rails-expert.md:69-69]().
*   **Stimulus**: Small JavaScript "sprinkles" for client-side behavior [categories/02-language-specialists/rails-expert.md:71-71]().

**Sources:** [categories/02-language-specialists/rails-expert.md:66-75]()

### Active Record Mastery

The agent implements advanced database patterns to ensure performance and maintainability.

```mermaid
graph TD
    subgraph "Active Record Entity Space"
        M["Model Class"]
        A["Associations"]
        S["Scopes"]
        V["Virtual Columns"]
    end

    subgraph "Optimization Tools"
        SL["strict_loading"]
        EX["EXPLAIN ANALYZE"]
        B["Bullet / Prosopite"]
    end

    subgraph "Advanced Patterns"
        DT["Delegated Types"]
        STI["Single Table Inheritance"]
        Norm["Normalizes"]
    end

    M --> A
    M --> S
    A --> SL
    S --> EX
    M --> Norm
    M --> V
    SL -.->|"Prevents"| N1["N+1 Queries"]
    B -.->|"Detects"| N1
```

**Diagram: Active Record Optimization & Code Entities**

Key implementation strategies include:
*   **N+1 Prevention**: Using `strict_loading` and tools like `bullet` [categories/02-language-specialists/rails-expert.md:89-89]().
*   **Data Integrity**: Using `normalizes` for attribute preprocessing [categories/02-language-specialists/rails-expert.md:90-90]().
*   **Performance**: Query optimization using `explain` and `EXPLAIN ANALYZE` [categories/02-language-specialists/rails-expert.md:93-93]().
*   **Modern DB Features**: Utilizing virtual/generated columns and horizontal sharding [categories/02-language-specialists/rails-expert.md:92-95]().

**Sources:** [categories/02-language-specialists/rails-expert.md:86-97](), [categories/02-language-specialists/rails-expert.md:156-156]()

## Testing & Quality Standards

The agent enforces a strict quality checklist to ensure production readiness:

*   **Comprehensive Testing**: Supports both `RSpec` and `Minitest`, aiming for >95% coverage [categories/02-language-specialists/rails-expert.md:24-25]().
*   **Security Auditing**: Mandatory use of `brakeman` (static analysis) and `bundler-audit` (gem vulnerabilities) [categories/02-language-specialists/rails-expert.md:27-27]().
*   **Performance Profiling**: Utilization of YJIT (default in Ruby 3.4) and memory profiling [categories/02-language-specialists/rails-expert.md:155-156]().

**Sources:** [categories/02-language-specialists/rails-expert.md:21-29](), [categories/02-language-specialists/rails-expert.md:118-131]()

## Deployment & Infrastructure

The agent automates deployment strategies based on the Rails version:

*   **Kamal 2 (Rails 8)**: Configures zero-downtime deployments with `Thruster` for HTTP/2 proxying and auto-SSL [categories/02-language-specialists/rails-expert.md:38-39]().
*   **Dockerization**: Generates optimized `Dockerfile` and `docker-compose.yml` configurations [categories/02-language-specialists/rails-expert.md:168-168]().
*   **CI/CD**: Integrates with GitHub Actions for automated test execution [categories/02-language-specialists/rails-expert.md:130-130]().

**Sources:** [categories/02-language-specialists/rails-expert.md:165-171]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo luongnv89/claude-howto · page 5 Auto-Invoked Capabilities · fetched 2026-11-19 -->

# Auto-Invoked Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [03-skills/README.md](03-skills/README.md)
- [03-skills/brand-voice/SKILL.md](03-skills/brand-voice/SKILL.md)
- [03-skills/code-review/SKILL.md](03-skills/code-review/SKILL.md)
- [03-skills/doc-generator/SKILL.md](03-skills/doc-generator/SKILL.md)
- [10-cli/README.md](10-cli/README.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the **auto-invoked capabilities** in Claude Code: features that activate automatically based on context, request content, or task complexity without requiring explicit user commands. These capabilities represent the middle tier in Claude Code's automation hierarchy—more automated than user-invoked features but less automatic than event-triggered systems.

Auto-invoked capabilities consist of two primary systems:
- **Skills**: Reusable, model-invoked workflows that Claude automatically activates when detecting relevant requests ([Skills System](#5.1))
- **Subagents**: Specialized AI assistants that the main agent delegates specific tasks to for isolated processing ([Subagents](#5.2))

For manually-invoked features like slash commands, see [User-Invoked Features](#3). For event-driven automation like hooks, see [Hooks System](#6.2). For persistent context that loads automatically but doesn't execute, see [Memory](#4.1).

Sources: [README.md:1-747](), [LEARNING-ROADMAP.md:1-529](), [03-skills/README.md:1-1276]()

## Automation Hierarchy Position

Auto-invoked capabilities occupy the intermediate automation level between manual invocation and event-driven execution.

```mermaid
graph TD
    Manual["Manual Invocation<br/>/slash commands<br/>/checkpoint save"]
    Auto["Auto-Invocation<br/>Skills<br/>Subagents"]
    Event["Event-Triggered<br/>Hooks<br/>PreToolUse/PostToolUse"]
    Passive["Passive Loading<br/>Memory (CLAUDE.md)<br/>MCP Servers"]
    
    Manual -->|"More automation"| Auto
    Auto -->|"More automation"| Event
    Event -.->|"Context only"| Passive
    
    Manual ---|"User types command"| UserAction["User Action Required"]
    Auto ---|"Claude detects relevance"| ClaudeDecision["Claude Autonomy"]
    Event ---|"System event occurs"| SystemTrigger["System Trigger"]
    Passive ---|"Session starts"| AutoLoad["Automatic Load"]
```

**Key Characteristics:**
- **No user command required**: Claude decides when to invoke based on request analysis
- **Context-driven**: Activation depends on skill descriptions and subagent capabilities matching the user's intent
- **Transparent operation**: Users may not know a skill or subagent was invoked unless explicitly mentioned in the response
- **Configurable**: Can be installed at personal (`~/.claude/`) or project (`.claude/`) level

Sources: [README.md:54-71](), [LEARNING-ROADMAP.md:23-54]()

## Skills vs Subagents: Core Differences

While both are auto-invoked, Skills and Subagents serve distinct architectural roles.

```mermaid
graph TB
    Request["User Request:<br/>'Review this code'"]
    
    Request --> Analysis["Main Agent Analysis"]
    
    Analysis -->|"Matches skill description"| SkillPath["Skill Invocation"]
    Analysis -->|"Complex task needing isolation"| SubagentPath["Subagent Delegation"]
    
    SkillPath --> SkillLoad["Load SKILL.md from<br/>~/.claude/skills/ or .claude/skills/"]
    SkillLoad --> SkillExec["Execute in same context<br/>Access to all tools<br/>Same conversation thread"]
    
    SubagentPath --> SubagentLoad["Load agent config from<br/>.claude/agents/"]
    SubagentLoad --> SubagentExec["Execute in isolated context<br/>Restricted tools<br/>Separate processing"]
    
    SkillExec --> Synthesis["Main agent continues<br/>with enhanced capability"]
    SubagentExec --> Return["Results returned to<br/>main agent for synthesis"]
    
    Synthesis --> Response["Response to user"]
    Return --> Response
```

| Aspect | Skills | Subagents |
|--------|--------|-----------|
| **Purpose** | Add specialized capabilities | Delegate isolated tasks |
| **Context** | Same as main agent | Isolated, separate context |
| **Configuration** | `SKILL.md` in `skills/` directory | `.md` file in `agents/` directory |
| **Tool Access** | All tools (or restricted via `allowed-tools`) | Configurable per agent |
| **State** | Shares conversation state | Independent state, results returned |
| **Use Case** | Domain expertise, workflows | Task decomposition, specialized analysis |
| **Example** | Code review templates, brand voice checking | Security auditor, test engineer |

Sources: [README.md:183-226](), [03-skills/README.md:6-67]()

## Skill Invocation Mechanism

Skills activate through a description-matching process that occurs automatically during request processing.

```mermaid
sequenceDiagram
    participant User
    participant MainAgent as "Main Agent"
    participant SkillLoader as "Skill Loader"
    participant SkillFS as "Filesystem<br/>~/.claude/skills/<br/>.claude/skills/"
    
    User->>MainAgent: "Generate API documentation"
    
    MainAgent->>MainAgent: Parse request intent
    
    MainAgent->>SkillLoader: Scan available skills
    
    SkillLoader->>SkillFS: Read SKILL.md metadata<br/>(name, description)
    
    SkillFS-->>SkillLoader: skill1: code-review-specialist<br/>skill2: api-documentation-generator<br/>skill3: brand-voice-consistency
    
    SkillLoader->>SkillLoader: Match descriptions against request<br/>"api-documentation-generator":<br/>"Use when...generating OpenAPI specs"
    
    SkillLoader-->>MainAgent: Best match: api-documentation-generator
    
    MainAgent->>SkillLoader: Load full SKILL.md content
    
    SkillLoader->>SkillFS: Read 03-skills/doc-generator/SKILL.md
    
    SkillFS-->>SkillLoader: Instructions, templates, examples
    
    SkillLoader-->>MainAgent: Skill loaded into context
    
    MainAgent->>MainAgent: Execute with skill instructions<br/>Access templates and scripts
    
    MainAgent->>User: Generate comprehensive API docs
```

**Invocation Criteria:**
1. **Description matching**: The `description` field in YAML frontmatter must match request intent
2. **Trigger keywords**: Specific terms in the description help Claude identify relevance
3. **Context awareness**: Claude considers project type, file extensions, and existing context
4. **Progressive disclosure**: Additional files (templates, scripts) loaded only when needed

Sources: [03-skills/README.md:38-55](), [03-skills/README.md:994-1006]()

## Skill File Structure

Skills are structured as directories containing a required `SKILL.md` file plus optional supporting resources.

```mermaid
graph TB
    SkillDir["skill-directory/<br/>(e.g., code-review/)"]
    
    SkillDir --> Required["SKILL.md<br/>(Required)"]
    SkillDir --> Scripts["scripts/<br/>(Optional)"]
    SkillDir --> Templates["templates/<br/>(Optional)"]
    SkillDir --> Reference["reference.md<br/>(Optional)"]
    
    Required --> YAML["YAML Frontmatter<br/>---<br/>name: skill-name<br/>description: when to use<br/>allowed-tools: (optional)<br/>---"]
    Required --> Instructions["Markdown Content<br/>Instructions<br/>Examples<br/>Guidelines"]
    
    Scripts --> Script1["analyze-metrics.py"]
    Scripts --> Script2["compare-complexity.py"]
    
    Templates --> Template1["review-checklist.md"]
    Templates --> Template2["finding-template.md"]
```

**File Locations:**
- Personal skills: `~/.claude/skills/skill-name/SKILL.md`
- Project skills: `.claude/skills/skill-name/SKILL.md`
- Plugin skills: Installed via plugin system

**Example: code-review skill structure**
```
03-skills/code-review/
├── SKILL.md                          # Main skill definition
├── scripts/
│   ├── analyze-metrics.py           # Code metrics analysis
│   └── compare-complexity.py        # Complexity comparison
└── templates/
    ├── review-checklist.md          # Security, performance checklists
    └── finding-template.md          # Issue documentation template
```

Sources: [03-skills/README.md:69-78](), [03-skills/code-review/SKILL.md:1-71](), [03-skills/README.md:177-260]()

## Skill YAML Metadata

The YAML frontmatter in `SKILL.md` controls skill discovery and behavior.

```yaml
---
name: code-review-specialist
description: Comprehensive code review with security, performance, and quality analysis. Use when users ask to review code, analyze code quality, evaluate pull requests, or mention code review, security analysis, or performance optimization.
allowed-tools: Read, Grep, Glob, Bash
---
```

**Required Fields:**
- `name`: Unique identifier (lowercase, hyphens, max 64 chars)
- `description`: What the skill does AND when to use it (max 1024 chars)

**Optional Fields:**
- `allowed-tools`: Restricts tool access (e.g., `Read, Grep, Glob` for read-only)

**Description Best Practices:**
- Include trigger keywords: "Use when users ask to...", "or when users mention..."
- Be specific about capabilities: "security, performance, and quality analysis"
- List concrete use cases: "review code, analyze code quality, evaluate pull requests"

Sources: [03-skills/README.md:81-118](), [03-skills/code-review/SKILL.md:1-4]()

## Example: Code Review Skill

The code-review skill demonstrates comprehensive skill structure with metadata, instructions, scripts, and templates.

**Metadata and Description** [03-skills/code-review/SKILL.md:1-4]():
```yaml
---
name: code-review-specialist
description: Comprehensive code review with security, performance, and quality analysis. Use when users ask to review code, analyze code quality, evaluate pull requests, or mention code review, security analysis, or performance optimization.
---
```

**Skill Structure** [03-skills/code-review/SKILL.md:6-71]():
1. Security Analysis: authentication, data exposure, injection vulnerabilities
2. Performance Review: Big O analysis, memory optimization, caching
3. Code Quality: SOLID principles, design patterns, documentation
4. Maintainability: readability, function size (<50 lines), complexity

**Supporting Scripts:**
- `analyze-metrics.py` [03-skills/README.md:261-297](): Counts functions, classes, line lengths, complexity
- `compare-complexity.py` [03-skills/README.md:299-461](): Calculates cyclomatic/cognitive complexity, maintainability index

**Templates:**
- `review-checklist.md` [03-skills/README.md:463-513](): Security, performance, quality, testing checklists
- `finding-template.md` [03-skills/README.md:515-631](): Structured issue reporting with severity, location, fixes

Sources: [03-skills/code-review/SKILL.md:1-71](), [03-skills/README.md:175-631]()

## Example: Brand Voice Skill

The brand-voice skill demonstrates domain expertise encoding for consistent communication.

**Metadata** [03-skills/brand-voice/SKILL.md:1-4]():
```yaml
---
name: brand-voice-consistency
description: Ensure all communication matches brand voice and tone guidelines. Use when creating marketing copy, customer communications, public-facing content, or when users mention brand voice, tone, or writing style.
---
```

**Content Structure** [03-skills/brand-voice/SKILL.md:6-73]():
- Brand identity: mission, values, tone of voice
- Writing guidelines: Do's (active voice, concrete examples) and Don'ts (jargon, patronizing)
- Vocabulary: Preferred terms vs. terms to avoid
- Examples: Good vs. bad copy with explanations

**Key Guidelines:**
- Tone: Friendly but professional, clear and concise, confident, empathetic
- Preferred: "Claude" (not "the Claude AI"), "streamline" (not "revolutionize")
- Avoid: "cutting-edge", "game-changer", "leverage", "paradigm shift"

Sources: [03-skills/brand-voice/SKILL.md:1-73](), [03-skills/README.md:679-813]()

## Example: API Documentation Generator Skill

The doc-generator skill shows task-specific automation with script integration.

**Metadata** [03-skills/doc-generator/SKILL.md:1-4]():
```yaml
---
name: api-documentation-generator
description: Generate comprehensive, accurate API documentation from source code. Use when creating or updating API documentation, generating OpenAPI specs, or when users mention API docs, endpoints, or documentation.
---
```

**Generates** [03-skills/doc-generator/SKILL.md:8-15]():
- OpenAPI/Swagger specifications
- API endpoint documentation with parameters, responses, examples
- SDK usage examples in multiple languages (cURL, JavaScript, Python)
- Integration guides and error code references

**Supporting Script** [03-skills/README.md:886-942]():
- `generate-docs.py`: Extracts API documentation from Python source using AST parsing
- Identifies functions starting with `get_`, `post_`, etc.
- Extracts docstrings, parameters, return types
- Generates markdown documentation automatically

Sources: [03-skills/doc-generator/SKILL.md:1-77](), [03-skills/README.md:814-942]()

## Subagent Delegation Mechanism

Subagents receive isolated tasks from the main agent and process them independently.

```mermaid
sequenceDiagram
    participant User
    participant MainAgent as "Main Agent<br/>(Full Context)"
    participant Delegator as "Task Analyzer"
    participant SubagentLoader as "Subagent Loader"
    participant Subagent as "Subagent<br/>(Isolated Context)"
    
    User->>MainAgent: "Review this PR for security issues"
    
    MainAgent->>Delegator: Analyze task complexity
    
    Delegator->>Delegator: Task requires:<br/>- Specialized expertise<br/>- Isolated analysis<br/>- Focused scope
    
    Delegator->>SubagentLoader: Select subagent<br/>"secure-reviewer"
    
    SubagentLoader->>SubagentLoader: Load .claude/agents/secure-reviewer.md
    
    SubagentLoader-->>Subagent: Initialize with:<br/>- Custom system prompt<br/>- Tool restrictions (Read-only)<br/>- Task parameters
    
    MainAgent->>Subagent: Delegate: "Review PR #123<br/>for security vulnerabilities"
    
    Subagent->>Subagent: Process in isolated context<br/>No access to main conversation<br/>Cannot modify files (read-only)
    
    Subagent-->>MainAgent: Return findings:<br/>- Vulnerabilities found<br/>- Severity ratings<br/>- Recommendations
    
    MainAgent->>MainAgent: Synthesize results<br/>Integrate with other context
    
    MainAgent->>User: "Security review complete:<br/>3 issues found..."
```

**Delegation Criteria:**
1. **Task complexity**: Requires deep focus or specialized knowledge
2. **Scope isolation**: Benefits from not having access to full conversation
3. **Tool restrictions**: Needs different permission set (e.g., read-only)
4. **Parallel processing**: Multiple subagents can work simultaneously

Sources: [README.md:209-226](), [04-subagents/README.md]() (referenced but not provided)

## Subagent Configuration

Subagents are configured as markdown files with YAML frontmatter in `.claude/agents/`.

```mermaid
graph TB
    AgentFile[".claude/agents/code-reviewer.md"]
    
    AgentFile --> Frontmatter["YAML Frontmatter<br/>---<br/>name: code-reviewer<br/>description: when to delegate<br/>tools: allowed tools<br/>permissions: readonly/unrestricted<br/>model: sonnet/opus/haiku<br/>---"]
    
    AgentFile --> SystemPrompt["System Prompt<br/>Defines agent behavior<br/>Expertise and focus"]
    
    Frontmatter --> Name["name: code-reviewer"]
    Frontmatter --> Desc["description: Comprehensive code<br/>quality analysis"]
    Frontmatter --> Tools["tools: [Read, Grep, Glob]"]
    Frontmatter --> Perms["permissions: readonly"]
    
    SystemPrompt --> Expertise["You are a senior code reviewer...<br/>Focus on: security, performance, quality"]
    SystemPrompt --> Process["Review process steps<br/>Output format requirements"]
```

**Example Subagents:**
- `code-reviewer.md` [README.md:213](): Comprehensive code quality analysis
- `test-engineer.md` [README.md:214](): Test strategy and coverage
- `documentation-writer.md` [README.md:215](): Technical documentation
- `secure-reviewer.md` [README.md:216](): Security-focused review (read-only)
- `implementation-agent.md` [README.md:217](): Full feature implementation

Sources: [README.md:209-226]()

## CLI Agent Configuration

Subagents can be defined programmatically via the `--agents` CLI flag.

```bash
claude --agents '{
  "code-reviewer": {
    "description": "Expert code reviewer. Use proactively after code changes.",
    "prompt": "You are a senior code reviewer. Focus on code quality, security, and best practices.",
    "tools": ["Read", "Grep", "Glob", "Bash"],
    "model": "sonnet"
  },
  "debugger": {
    "description": "Debugging specialist for errors and test failures.",
    "prompt": "You are an expert debugger. Analyze errors, identify root causes, and provide fixes."
  }
}' "review the auth module"
```

**Configuration Fields** [10-cli/README.md:265-285]():
- `description` (required): When to invoke the subagent
- `prompt` (required): System prompt for the subagent
- `tools` (optional): Specific tools available (inherits all if omitted)
- `model` (optional): sonnet, opus, or haiku (uses default if omitted)

Sources: [10-cli/README.md:263-298]()

## Auto-Invocation Flow Comparison

```mermaid
graph TB
    subgraph "Skill Auto-Invocation"
        SkillReq["User Request"]
        SkillMatch["Description Matching"]
        SkillLoad["Load SKILL.md"]
        SkillExec["Execute in Main Context"]
        SkillReq --> SkillMatch
        SkillMatch -->|"Match found"| SkillLoad
        SkillLoad --> SkillExec
    end
    
    subgraph "Subagent Delegation"
        SubReq["User Request"]
        SubAnalyze["Task Analysis"]
        SubSelect["Select Subagent"]
        SubIsolate["Execute in Isolation"]
        SubReturn["Return Results"]
        SubReq --> SubAnalyze
        SubAnalyze -->|"Complex task"| SubSelect
        SubSelect --> SubIsolate
        SubIsolate --> SubReturn
    end
    
    subgraph "Manual Command"
        CmdReq["User types /command"]
        CmdExec["Execute Immediately"]
        CmdReq --> CmdExec
    end
    
    subgraph "Event Hook"
        Event["System Event<br/>(PreToolUse, PostToolUse)"]
        HookExec["Execute Hook Script"]
        Event --> HookExec
    end
```

**Decision Matrix:**

| Scenario | Feature Used | Reason |
|----------|--------------|--------|
| User types `/review` | Slash Command | Explicit invocation by user |
| User says "review this code" | Skill (code-review) | Description matches request |
| Complex security audit needed | Subagent (secure-reviewer) | Task requires isolation, read-only |
| Before file write | Hook (PreToolUse:Write) | Event-triggered validation |
| Load project standards | Memory (CLAUDE.md) | Passive context loading |

Sources: [README.md:54-90](), [LEARNING-ROADMAP.md:23-54]()

## Tool Restriction in Skills

Skills can restrict tool access using the `allowed-tools` field for security and safety.

**Example: Read-Only Skill** [03-skills/README.md:102-118]():
```yaml
---
name: safe-file-reader
description: Read files without making changes. Use when users need read-only file access or want to search files safely.
allowed-tools: Read, Grep, Glob
---
```

**Use Cases:**
- **Read-only skills**: Prevent accidental file modifications during analysis
- **Security-sensitive workflows**: Limit tool access for sensitive operations
- **Limited scope skills**: Restrict to specific tools (e.g., data analysis only)

**Available Tools:**
- `Read`: Read file contents
- `Write`: Create/modify files
- `Edit`: Make targeted edits
- `Bash`: Execute shell commands
- `Grep`: Search file contents
- `Glob`: Find files by pattern
- `LSP`: Language server operations
- `MCP`: Model Context Protocol tools

**Note**: If `allowed-tools` isn't specified, Claude uses all available tools with normal permission prompts.

Sources: [03-skills/README.md:101-118]()

## Configuration Hierarchy

Auto-invoked capabilities follow a three-tier configuration hierarchy.

```mermaid
graph TD
    Global["~/.claude/<br/>(Global User Config)"]
    Project[".claude/<br/>(Project Config)"]
    Local[".claude/*.local<br/>(Local Overrides)"]
    
    Global --> SkillsGlobal["skills/<br/>Personal workflows"]
    Global --> AgentsGlobal["agents/<br/>Personal agents"]
    
    Project --> SkillsProject["skills/<br/>Team skills"]
    Project --> AgentsProject["agents/<br/>Team agents"]
    
    Local -.->|"Overrides"| Project
    
    Project -->|"Higher priority"| Global
    
    SkillsProject & AgentsProject -->|"Shared via Git"| Team["Team Sync"]
    SkillsGlobal & AgentsGlobal -->|"Manual copy"| Personal["Personal Use"]
```

**Priority Order** (highest to lowest):
1. `.claude/*.local` - Local overrides (not committed to Git)
2. `.claude/` - Project-level configuration (team-shared)
3. `~/.claude/` - Global user configuration (personal)

**Use Cases:**
- **Global (`~/.claude/`)**: Personal preferences, experimental skills, individual workflows
- **Project (`.claude/`)**: Team standards, shared capabilities, project-specific agents
- **Local (`.claude/*.local`)**: Testing modifications before committing

Sources: [README.md:506-607](), [03-skills/README.md:59-67]()

## File Discovery and Loading

```mermaid
graph LR
    Start["Claude Code Startup"]
    
    Start --> ScanGlobal["Scan ~/.claude/skills/<br/>~/.claude/agents/"]
    Start --> ScanProject["Scan .claude/skills/<br/>.claude/agents/"]
    
    ScanGlobal --> LoadGlobal["Load metadata<br/>(name, description)"]
    ScanProject --> LoadProject["Load metadata<br/>(name, description)"]
    
    LoadProject -->|"Overrides if same name"| LoadGlobal
    
    LoadGlobal --> Index["Build capability index"]
    LoadProject --> Index
    
    Index --> Ready["Ready for requests"]
    
    Ready --> Request["User request received"]
    Request --> Match["Match descriptions"]
    Match -->|"Skill matched"| LoadFull["Load full SKILL.md<br/>+ templates/scripts"]
    Match -->|"Subagent needed"| Delegate["Initialize subagent<br/>with isolated context"]
```

**Loading Process:**
1. **Startup scan**: Read YAML frontmatter from all skill/agent files
2. **Index building**: Create searchable index of names and descriptions
3. **On-demand loading**: Full content loaded only when skill/agent is invoked
4. **Progressive disclosure**: Templates and scripts loaded if referenced

Sources: [03-skills/README.md:38-55](), [03-skills/README.md:994-1006]()

## Integration with Other Features

Auto-invoked capabilities integrate seamlessly with other Claude Code features.

```mermaid
graph TB
    Memory["Memory (CLAUDE.md)<br/>Project standards<br/>Code conventions"]
    Skills["Skills<br/>Auto-invoked workflows"]
    Subagents["Subagents<br/>Task delegation"]
    MCP["MCP Protocol<br/>External tools"]
    Hooks["Hooks<br/>Event automation"]
    Commands["Slash Commands<br/>Manual shortcuts"]
    
    Memory -.->|"Loaded by"| Skills
    Memory -.->|"Loaded by"| Subagents
    
    Commands -->|"Can invoke"| Skills
    Commands -->|"Can reference"| Memory
    
    Skills -->|"Can use"| MCP
    Subagents -->|"Can use"| MCP
    
    Hooks -->|"Can trigger"| Commands
    Hooks -.->|"Validates output of"| Skills
    
    Skills -->|"May delegate to"| Subagents
    
    style Memory fill:#f9f9f9
    style Skills fill:#e8f4f8
    style Subagents fill:#e8f4f8
```

**Example Integration Workflow** [README.md:614-642]():
1. User: "Generate API documentation for the auth module"
2. Claude loads project memory (CLAUDE.md) for documentation standards
3. Detects documentation request → auto-invokes `api-documentation-generator` skill
4. Skill may delegate to `api-documenter` subagent for specialized formatting
5. Subagent uses MCP to query database schema for endpoint details
6. Hook (PostToolUse:Write) validates generated documentation format
7. Results synthesized and returned to user

Sources: [README.md:611-659](), [03-skills/README.md:1009-1030]()

## Use Case: Code Review Workflow

Complete code review using auto-invoked capabilities with other features.

```mermaid
sequenceDiagram
    participant User
    participant Memory as "Memory<br/>CLAUDE.md"
    participant Main as "Main Agent"
    participant Skill as "code-review<br/>Skill"
    participant Subagent as "secure-reviewer<br/>Subagent"
    participant Hook as "PostToolUse<br/>Hook"
    
    User->>Main: "Review PR #456"
    
    Main->>Memory: Load project standards
    Memory-->>Main: Coding guidelines loaded
    
    Main->>Main: Match request to capabilities
    Main->>Skill: Auto-invoke code-review skill
    
    Skill->>Skill: Load SKILL.md<br/>Load review-checklist.md<br/>Run analyze-metrics.py
    
    Skill->>Main: Security issues detected
    
    Main->>Subagent: Delegate security deep-dive
    
    Subagent->>Subagent: Isolated security audit<br/>(read-only mode)
    
    Subagent-->>Main: Vulnerabilities identified
    
    Main->>Main: Write review report
    
    Main->>Hook: PostToolUse:Write triggered
    Hook->>Hook: Validate report format
    Hook-->>Main: Validation passed
    
    Main->>User: Comprehensive review:<br/>- Quality: 3.5/5<br/>- 2 security issues<br/>- 3 performance improvements
```

**Automatic Activations in This Workflow:**
1. Memory auto-loads coding standards
2. Skill auto-invokes based on "review" keyword
3. Subagent auto-delegates for security focus
4. Hook auto-triggers on file write

Sources: [README.md:614-627](), [03-skills/README.md:633-677]()

## Use Case: Documentation Generation

Automated documentation workflow demonstrating skill and subagent coordination.

```mermaid
sequenceDiagram
    participant User
    participant Main as "Main Agent"
    participant MemProject as "Memory<br/>Project CLAUDE.md"
    participant MemAPI as "Memory<br/>api/ CLAUDE.md"
    participant Skill as "api-documentation-generator<br/>Skill"
    participant Script as "generate-docs.py<br/>Script"
    participant Subagent as "documentation-writer<br/>Subagent"
    
    User->>Main: "Generate API docs for auth module"
    
    Main->>MemProject: Load project memory
    MemProject-->>Main: Documentation standards
    
    Main->>MemAPI: Load api/ directory memory
    MemAPI-->>Main: API-specific guidelines
    
    Main->>Main: Match: "API docs" + "documentation"
    
    Main->>Skill: Auto-invoke api-documentation-generator
    
    Skill->>Script: Run generate-docs.py on auth files
    Script-->>Skill: Extracted endpoints, parameters, types
    
    Skill->>Main: Raw documentation data
    
    Main->>Subagent: Delegate formatting to documentation-writer
    
    Subagent->>Subagent: Apply doc standards<br/>Generate examples<br/>Create OpenAPI spec
    
    Subagent-->>Main: Formatted documentation
    
    Main->>User: Complete API docs:<br/>- 12 endpoints documented<br/>- Examples in 3 languages<br/>- OpenAPI 3.0 spec generated
```

**Auto-Invocations:**
1. Project and directory memory auto-load
2. Skill matches "API docs" description
3. Script executes automatically as part of skill
4. Subagent delegates formatting task

Sources: [README.md:629-642](), [03-skills/doc-generator/SKILL.md:1-77]()

## Testing Auto-Invoked Capabilities

```mermaid
graph TD
    Create["Create Skill or Subagent"]
    
    Create --> WriteDesc["Write specific description<br/>with trigger keywords"]
    
    WriteDesc --> Install["Install:<br/>cp to ~/.claude/skills/ or<br/>.claude/agents/"]
    
    Install --> Restart["Restart Claude Code<br/>(changes take effect)"]
    
    Restart --> Test1["Test 1: Direct match<br/>'Review this code'"]
    Test1 --> Check1{"Invoked?"}
    
    Check1 -->|No| Debug1["Debug:<br/>- Check description keywords<br/>- Verify file location<br/>- Check YAML syntax"]
    
    Check1 -->|Yes| Test2["Test 2: Indirect match<br/>'Check code quality'"]
    Test2 --> Check2{"Invoked?"}
    
    Check2 -->|No| Refine["Refine description<br/>Add more trigger terms"]
    
    Check2 -->|Yes| Test3["Test 3: Edge case<br/>'Analyze this module'"]
    Test3 --> Check3{"Invoked correctly?"}
    
    Check3 -->|No| Adjust["Adjust specificity<br/>Avoid overlapping with<br/>other capabilities"]
    
    Check3 -->|Yes| Done["Testing complete<br/>Ready for team use"]
    
    Debug1 --> WriteDesc
    Refine --> WriteDesc
    Adjust --> WriteDesc
```

**Testing Checklist:**
- [ ] Description includes primary trigger keywords
- [ ] Description includes "Use when..." phrase
- [ ] YAML frontmatter is valid (run `cat SKILL.md | head -n 10`)
- [ ] File is in correct location (`~/.claude/skills/` or `.claude/skills/`)
- [ ] Claude Code restarted after installation
- [ ] Test with direct match: exact capability name
- [ ] Test with indirect match: synonyms and related terms
- [ ] Test with edge cases: boundary conditions
- [ ] Verify no conflicts with other skills/subagents

Sources: [03-skills/README.md:140-172](), [03-skills/README.md:1089-1170]()

## Troubleshooting Guide

| Issue | Symptom | Solution |
|-------|---------|----------|
| **Skill not invoked** | Claude doesn't use skill even when relevant | Add more specific trigger keywords to description; verify "Use when users ask to..." phrase [03-skills/README.md:1101-1110]() |
| **File not found** | Error loading skill/subagent | Check path: `ls ~/.claude/skills/name/SKILL.md` or `.claude/agents/name.md`; verify directory name matches [03-skills/README.md:1126-1137]() |
| **YAML errors** | Skill doesn't load | Verify `---` on line 1 and before content; check indentation (spaces only, no tabs); validate YAML syntax [03-skills/README.md:1114-1125]() |
| **Skills conflict** | Wrong skill invoked | Use distinct trigger terms in descriptions; make descriptions more specific [03-skills/README.md:1156-1165]() |
| **Scripts not running** | Permission denied errors | Run `chmod +x scripts/*.py`; use forward slashes in paths [03-skills/README.md:1139-1148]() |
| **Changes not applied** | Modified skill not working | Restart Claude Code (changes take effect on startup) [03-skills/README.md:150-160]() |
| **Subagent not delegating** | Task not passed to subagent | Check agent description matches task type; verify task complexity warrants delegation [README.md:697-702]() |

Sources: [03-skills/README.md:1089-1180](), [README.md:683-702]()

## Performance Considerations

```mermaid
graph TB
    Startup["Claude Code Startup"]
    
    Startup --> QuickLoad["Quick Load Phase<br/>~100ms per skill"]
    
    QuickLoad --> Metadata["Load only metadata:<br/>- name<br/>- description<br/>- allowed-tools"]
    
    Metadata --> Index["Build searchable index<br/>Memory: ~1KB per skill"]
    
    Index --> Ready["Ready state<br/>Minimal memory footprint"]
    
    Ready --> Request["User request"]
    
    Request --> Match["Fast matching<br/>Description comparison<br/>~10ms"]
    
    Match -->|"Match found"| FullLoad["Full Load Phase<br/>~200ms"]
    
    FullLoad --> Content["Load complete SKILL.md<br/>+ referenced files<br/>Memory: ~10-100KB"]
    
    Content --> Execute["Execute with full context"]
```

**Optimization Strategies:**
1. **Progressive disclosure**: Only load full content when skill is invoked
2. **Lazy loading**: Templates and scripts loaded only if referenced
3. **Index caching**: Metadata indexed once at startup
4. **Description optimization**: Keep descriptions under 1024 chars for faster matching

**Typical Performance:**
- Startup overhead: 100ms per installed skill/agent
- Request matching: 10-20ms across all capabilities
- Full load time: 200-500ms including templates/scripts
- Memory footprint: 1KB (metadata) + 10-100KB (full content when invoked)

Sources: [03-skills/README.md:38-55](), [03-skills/README.md:987-991]()

## Best Practices

**Skill Design:**
- **Focused scope**: One skill = one capability [03-skills/README.md:1038-1041]()
- **Specific descriptions**: Include trigger keywords and "Use when..." phrases [03-skills/README.md:1034-1046]()
- **Comprehensive examples**: Show concrete usage patterns [03-skills/README.md:1054-1057]()
- **Version tracking**: Document skill evolution with version history [03-skills/README.md:1073-1085]()
- **Tool restrictions**: Use `allowed-tools` for security-sensitive operations [03-skills/README.md:112-116]()

**Subagent Design:**
- **Clear delegation criteria**: Specify exactly when to delegate in description
- **Isolated context**: Ensure subagent doesn't need full conversation history
- **Tool restrictions**: Limit tools to minimum required (e.g., read-only for audits)
- **Focused expertise**: Each subagent should have one specialized role

**Organization:**
- **Project vs Personal**: Team skills in `.claude/`, personal in `~/.claude/` [03-skills/README.md:59-67]()
- **Git management**: Commit project skills to version control [03-skills/README.md:1167-1171]()
- **Documentation**: Include README in skill directories explaining usage
- **Naming conventions**: Use descriptive, hyphenated names (e.g., `code-review-specialist`)

Sources: [03-skills/README.md:1033-1085](), [README.md:663-680]()

## Comparison with Other Features

| Feature | Invocation | Persistence | Context | Best For |
|---------|-----------|-------------|---------|----------|
| **Skills** | Auto (description match) | Filesystem | Shared with main agent | Domain expertise, workflows |
| **Subagents** | Auto (task delegation) | Isolated context | Independent processing | Complex tasks, isolation |
| **Slash Commands** | Manual (`/command`) | Session only | Shared with main agent | Quick shortcuts |
| **Memory (CLAUDE.md)** | Auto-loaded | Cross-session | Passive context | Long-term standards |
| **MCP Protocol** | Auto-queried | Real-time | External systems | Live data access |
| **Hooks** | Event-triggered | Configured | External scripts | Validation, automation |

**Decision Tree:**

```mermaid
graph TD
    Question["Need automation?"]
    
    Question -->|No| Manual["Use Slash Command<br/>User types /command"]
    
    Question -->|Yes| AutoType["What triggers it?"]
    
    AutoType -->|"User request content"| Capability["Need isolation?"]
    AutoType -->|"System event"| Hook["Use Hook<br/>PreToolUse, PostToolUse"]
    AutoType -->|"Session start"| Memory["Use Memory<br/>CLAUDE.md files"]
    
    Capability -->|No| Skill["Use Skill<br/>Same context as main agent"]
    Capability -->|Yes| Subagent["Use Subagent<br/>Isolated processing"]
    
    Skill -->|"Need external data?"| SkillMCP["Skill + MCP<br/>Combined capability"]
    Subagent -->|"Need external data?"| SubMCP["Subagent + MCP<br/>Combined capability"]
```

Sources: [README.md:54-71](), [LEARNING-ROADMAP.md:23-54]()

## Summary

Auto-invoked capabilities provide autonomous execution in Claude Code through two complementary mechanisms:

**Skills** [03-skills/README.md:1-18]():
- Reusable capabilities activated by description matching
- Execute in main agent context with full conversation access
- Package domain expertise, templates, and scripts
- Examples: code review, brand voice, API documentation

**Subagents** [README.md:209-226]():
- Specialized assistants for task delegation
- Execute in isolated contexts with independent processing
- Configurable tools and permissions per agent
- Examples: security auditor, test engineer, documentation writer

Both systems enable zero-touch automation while maintaining user control through transparent operation and configurable activation criteria. They integrate seamlessly with Memory, MCP, Hooks, and other Claude Code features to create comprehensive workflows.

For detailed implementation guides, see [Skills System](#5.1) and [Subagents](#5.2).

Sources: [README.md:183-226](), [03-skills/README.md:1-67](), [LEARNING-ROADMAP.md:59-72]()

---


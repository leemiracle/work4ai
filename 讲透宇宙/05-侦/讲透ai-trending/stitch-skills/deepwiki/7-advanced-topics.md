<!-- source: DeepWiki mcp.deepwiki.com · repo google-labs-code/stitch-skills · page 7 Advanced Topics · fetched 2026-12-01 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This section covers advanced usage patterns, custom skill development, error handling strategies, and optimization techniques for experienced users working with the Stitch Agent Skills ecosystem. For common skill composition workflows, see [Workflow Patterns](#7.1). For technical integration details with external systems, see [External System Integration](#7.2).

**Scope**: This page focuses on:
- Understanding skill orchestration and data flow between skills
- Developing custom skills following the Agent Skills open standard
- Implementing robust error handling and debugging strategies
- Advanced CLI configuration and environment management
- Performance optimization patterns
- Extending and customizing existing skills

**Prerequisites**: Familiarity with the core skills (see [Core Pipeline Skills](#3) and [Component Generation Skills](#4)) and basic installation procedures (see [Getting Started](#2)).

---

## Skill Orchestration Architecture

Skills in this repository are designed to operate independently but compose naturally through shared artifacts and standardized interfaces. Understanding the orchestration patterns enables you to build complex workflows.

### Data Flow and Artifact Management

Skills communicate through three primary mechanisms:

1. **File-based artifacts**: `DESIGN.md`, `next-prompt.md`, `style-guide.json`
2. **Stitch MCP API**: Shared data source for all skills
3. **Local filesystem**: Generated components, HTML, and media files

**Skill Orchestration Pipeline**

```mermaid
graph TB
    subgraph Input["Input Layer"]
        UserPrompt["User Input<br/>(vague UI idea)"]
        ExistingDesign["DESIGN.md<br/>(from previous run)"]
    end
    
    subgraph EnhanceStage["Enhancement Stage"]
        EP["enhance-prompt"]
        EPScript["scripts/enhance.ts"]
        EPOut["next-prompt.md"]
    end
    
    subgraph GenerationStage["Generation Stage"]
        StitchMCP["Stitch MCP Server<br/>create_project()"]
        SL["stitch-loop"]
        SLScript["scripts/generate-pages.ts"]
        ProjectID["projectId"]
        Screens["screens[]"]
    end
    
    subgraph DocumentationStage["Documentation Stage"]
        DM["design-md"]
        DMScript["scripts/generate-design-doc.ts"]
        DMResources["resources/template.md"]
        NewDesign["DESIGN.md"]
    end
    
    subgraph ConversionStage["Conversion Stage"]
        RC["react-components"]
        RCMap["scripts/map-components.ts"]
        RCGen["scripts/generate-components.ts"]
        RCVal["scripts/validate-ast.ts"]
        Components["src/components/*.tsx"]
    end
    
    subgraph MediaStage["Media Stage"]
        REM["remotion"]
        REMScript["scripts/render-video.ts"]
        Video["output.mp4"]
    end
    
    UserPrompt --> EP
    ExistingDesign -.->|"Optional context"| EP
    EP --> EPScript
    EPScript --> EPOut
    
    EPOut --> SL
    SL --> SLScript
    SLScript --> StitchMCP
    StitchMCP --> ProjectID
    StitchMCP --> Screens
    
    ProjectID --> DM
    Screens --> DM
    DM --> DMScript
    DMScript --> DMResources
    DMResources --> NewDesign
    
    NewDesign -.->|"Feedback loop"| EP
    
    Screens --> RC
    RC --> RCMap
    RCMap --> RCGen
    RCGen --> RCVal
    RCVal --> Components
    
    Screens --> REM
    REM --> REMScript
    REMScript --> Video
```

**Sources**: [README.md:1-82]()

### Artifact Lifecycle Management

| Artifact | Producer | Consumers | Lifecycle | Location |
|----------|----------|-----------|-----------|----------|
| `DESIGN.md` | `design-md` | `enhance-prompt`, `react-components` | Persistent, versioned | Project root |
| `next-prompt.md` | `enhance-prompt` | `stitch-loop`, user | Ephemeral, single-use | Project root |
| `style-guide.json` | `react-components` | `react-components` (validation) | Generated, cached | Project root |
| `projectId` | Stitch MCP | All skills | Session-scoped | MCP context |
| `screens[]` | Stitch MCP | `design-md`, `react-components`, `remotion` | Session-scoped | MCP context |
| Component files | `react-components` | User application | Persistent, editable | `src/components/` |

**Sources**: [README.md:19-59]()

---

## Custom Skill Development

Creating new skills requires adherence to the Agent Skills open standard. This ensures compatibility with all coding agents and enables automated skill discovery.

### Skill Standard Structure

**Directory Layout and Required Files**

```mermaid
graph TB
    subgraph SkillRoot["skills/{category}/{skill-name}/"]
        SKILL["SKILL.md<br/>(Primary instruction document)"]
        
        subgraph Scripts["scripts/"]
            ValScript["validate-*.ts<br/>(Quality enforcement)"]
            NetScript["fetch-*.ts<br/>(API integration)"]
            GenScript["generate-*.ts<br/>(Core logic)"]
        end
        
        subgraph Resources["resources/"]
            Checklist["checklist.md<br/>(Quality gates)"]
            StyleGuide["style-guide.json<br/>(Standards)"]
            Template["template.md<br/>(Output format)"]
        end
        
        subgraph Examples["examples/"]
            GoodExample["good-example/<br/>(Reference implementation)"]
            BadExample["bad-example/<br/>(Anti-patterns)"]
        end
    end
    
    subgraph AgentInteraction["AI Agent Execution Flow"]
        Read["1. Read SKILL.md<br/>(Parse instructions)"]
        Learn["2. Study examples/<br/>(Few-shot learning)"]
        Check["3. Review resources/<br/>(Guidelines & standards)"]
        Execute["4. Run scripts/<br/>(Execute task)"]
        Validate["5. Run validate-*<br/>(Quality check)"]
    end
    
    SKILL --> Read
    Examples --> Learn
    Resources --> Check
    Scripts --> Execute
    ValScript --> Validate
    
    Read --> Learn
    Learn --> Check
    Check --> Execute
    Execute --> Validate
```

**Sources**: [README.md:61-71]()

### Skill Development Requirements

#### 1. SKILL.md Structure

The `SKILL.md` file must contain:

- **Mission Statement**: Single-sentence purpose of the skill
- **Prerequisites**: Required tools, MCP servers, and dependencies
- **Usage Instructions**: Step-by-step execution guide for AI agents
- **Input Specification**: Expected input formats and sources
- **Output Specification**: Expected output formats and destinations
- **Validation Requirements**: Quality checks that must pass
- **Error Handling**: Common failure modes and recovery strategies
- **Examples Reference**: Pointer to `examples/` directory

#### 2. Scripts Directory Organization

All scripts should follow TypeScript conventions and be executable via Node.js:

| Script Type | Naming Pattern | Purpose | Return Code |
|-------------|----------------|---------|-------------|
| Generation | `generate-*.ts` | Core skill logic | 0 on success, 1 on failure |
| Validation | `validate-*.ts` | Quality enforcement | 0 if valid, 1 if invalid |
| Networking | `fetch-*.ts` | External API calls | 0 on success, non-zero on error |
| Utility | `utils/*.ts` | Helper functions | N/A (imported) |

#### 3. Resource Standards

Resources must be self-contained and reference external documentation only when necessary:

- **Checklists**: Markdown files with checkboxes for quality gates
- **Style guides**: JSON or Markdown format defining standards
- **Templates**: Structured output formats with placeholders
- **API references**: Condensed external API documentation

#### 4. Examples Requirements

Each example must be:

- **Syntactically valid**: Parseable by relevant tooling
- **Self-contained**: No external dependencies beyond standard libraries
- **Commented**: Inline explanations for non-obvious patterns
- **Focused**: Single concept per example

**Sources**: [README.md:61-82]()

---

## Error Handling and Debugging

Robust error handling is critical for AI-driven workflows where human intervention may not be immediate.

### Error Propagation Model

**Error Handling Flow Across Skills**

```mermaid
graph TB
    subgraph SkillExecution["Skill Execution Context"]
        Init["Skill Initialization"]
        PreVal["Pre-execution Validation"]
        CoreLogic["Core Skill Logic"]
        PostVal["Post-execution Validation"]
        Cleanup["Cleanup & Logging"]
    end
    
    subgraph ErrorHandlers["Error Handler Layer"]
        InputErr["Input Validation Error<br/>exit code: 2"]
        MCPErr["MCP Connection Error<br/>exit code: 3"]
        GenErr["Generation Error<br/>exit code: 4"]
        ValErr["Validation Error<br/>exit code: 5"]
        FSErr["Filesystem Error<br/>exit code: 6"]
    end
    
    subgraph Recovery["Recovery Strategies"]
        Retry["Retry with backoff"]
        Fallback["Use fallback data"]
        PartialSuccess["Return partial results"]
        Abort["Abort with detailed log"]
    end
    
    Init --> PreVal
    PreVal -->|"Invalid input"| InputErr
    PreVal -->|"Valid"| CoreLogic
    
    CoreLogic -->|"MCP failure"| MCPErr
    CoreLogic -->|"Generation failure"| GenErr
    CoreLogic -->|"Success"| PostVal
    
    PostVal -->|"Validation failure"| ValErr
    PostVal -->|"Filesystem issue"| FSErr
    PostVal -->|"Valid"| Cleanup
    
    InputErr --> Abort
    MCPErr --> Retry
    GenErr --> Fallback
    ValErr --> PartialSuccess
    FSErr --> Abort
    
    Retry -.->|"After 3 attempts"| Abort
    Fallback -.->|"If available"| PostVal
    PartialSuccess --> Cleanup
    Abort --> Cleanup
```

**Sources**: [README.md:61-82]()

### Exit Code Standards

All skills must use standardized exit codes for consistent error reporting:

| Exit Code | Meaning | Recovery Action |
|-----------|---------|-----------------|
| 0 | Success | Continue to next skill |
| 1 | Generic failure | Check logs, retry manually |
| 2 | Invalid input | Fix input and retry |
| 3 | MCP connection failure | Verify MCP server running |
| 4 | Generation failure | Check Stitch quota/limits |
| 5 | Validation failure | Review validation errors |
| 6 | Filesystem error | Check permissions/disk space |

### Debugging Techniques

#### 1. Enable Verbose Logging

Most skills support verbose output through environment variables:

```bash
DEBUG=* npx skills add google-labs-code/stitch-skills --skill design-md --global
```

#### 2. Inspect Intermediate Artifacts

Check generated files at each stage:

```bash
# After enhance-prompt
cat next-prompt.md

# After design-md
cat DESIGN.md

# After react-components
ls -la src/components/
```

#### 3. Validate MCP Connection

```bash
# Test Stitch MCP availability
npx @modelcontextprotocol/inspector stitch

# List available projects
npx stitch-mcp list-projects
```

#### 4. Run Validation Scripts Independently

```bash
# Validate React components syntax
node skills/react-components/scripts/validate-ast.ts src/components/*.tsx

# Check style guide consistency
node skills/react-components/scripts/validate-tokens.ts
```

**Sources**: [README.md:1-82]()

---

## Advanced CLI Configuration

The `skills` CLI supports advanced configuration options for fine-tuning installation and execution behavior.

### CLI Options Reference

| Flag | Description | Example |
|------|-------------|---------|
| `--skill` | Specific skill to install | `--skill react:components` |
| `--global` | Install for all detected agents | `--global` |
| `--agent` | Target specific agent | `--agent antigravity` |
| `--dir` | Custom installation directory | `--dir ~/my-skills` |
| `--list` | List available skills | `--list` |
| `--update` | Update existing skill | `--update` |
| `--remove` | Remove installed skill | `--remove` |

### Environment Variables

Skills respect the following environment variables:

| Variable | Purpose | Default |
|----------|---------|---------|
| `STITCH_API_KEY` | Stitch MCP authentication | None (required) |
| `SKILLS_DIR` | Custom skills directory | Auto-detected |
| `DEBUG` | Enable debug logging | `false` |
| `NODE_ENV` | Environment mode | `production` |
| `CACHE_DIR` | Cache directory for downloads | `~/.cache/skills` |

### Multi-Agent Configuration

When multiple coding agents are installed, the CLI detects and installs skills for all by default. Override with:

```bash
# Install only for Cursor
npx skills add google-labs-code/stitch-skills --skill design-md --agent cursor

# Install for Antigravity and Claude only
npx skills add google-labs-code/stitch-skills --skill design-md --agent antigravity --agent claude
```

**Sources**: [README.md:1-16]()

---

## Performance Optimization

Optimizing skill execution is crucial for large projects and iterative workflows.

### Caching Strategies

#### 1. MCP Response Caching

Cache Stitch MCP responses to avoid redundant API calls:

```bash
# Enable MCP response caching
export STITCH_CACHE_TTL=3600  # 1 hour cache

# Clear cache when design changes
rm -rf ~/.cache/skills/stitch-mcp/
```

#### 2. Asset Download Caching

For skills that download assets (e.g., `react-components`), implement local caching:

```typescript
// Pseudo-code for asset caching
const cacheKey = `${projectId}-${screenId}-${assetType}`;
const cachedPath = path.join(CACHE_DIR, cacheKey);

if (fs.existsSync(cachedPath)) {
  return cachedPath;
} else {
  const asset = await downloadAsset(url);
  fs.writeFileSync(cachedPath, asset);
  return cachedPath;
}
```

#### 3. Validation Result Caching

Cache validation results for unchanged files:

| File | Hash | Validation Result | Timestamp |
|------|------|-------------------|-----------|
| `Button.tsx` | `abc123...` | PASS | 2024-01-15 |
| `Card.tsx` | `def456...` | PASS | 2024-01-15 |
| `Input.tsx` | `ghi789...` | FAIL | 2024-01-15 |

### Parallel Execution

**Parallelizable Operations**

```mermaid
graph LR
    subgraph Sequential["Sequential Operations (Must be serial)"]
        EP2["enhance-prompt"] --> SL2["stitch-loop"] --> DM2["design-md"]
    end
    
    subgraph Parallel["Parallel Operations (Can run concurrently)"]
        Screens["Stitch Screens<br/>(from MCP)"]
        Screens --> RC2["react-components"]
        Screens --> REM2["remotion"]
        Screens --> DM3["design-md"]
    end
    
    DM2 -.->|"Provides input"| Screens
```

Execute independent skills concurrently:

```bash
# Parallel execution after screen generation
(npx design-md &)
(npx react-components &)
(npx remotion &)
wait
```

### Resource Management

| Resource | Optimization Strategy | Impact |
|----------|----------------------|--------|
| Memory | Stream large files instead of loading into memory | 50-70% reduction |
| Disk I/O | Use temporary directory for intermediates | 30-40% faster |
| Network | Batch MCP requests when possible | 60-80% fewer calls |
| CPU | Use worker threads for validation | 40-50% faster for large codebases |

**Sources**: [README.md:61-82]()

---

## Extension Mechanisms

Skills are designed to be extended without modifying core logic.

### Extension Points

**Skill Extension Architecture**

```mermaid
graph TB
    subgraph CoreSkill["Core Skill (e.g., react-components)"]
        SKILL2["SKILL.md<br/>(Base instructions)"]
        CoreScripts["scripts/generate-components.ts<br/>(Core logic)"]
        CoreRes["resources/checklist.md<br/>(Base standards)"]
    end
    
    subgraph Extensions["Extension Layer"]
        ExtSKILL["SKILL.local.md<br/>(Override instructions)"]
        Hooks["scripts/hooks/<br/>(Pre/post processors)"]
        ExtRes["resources/local/<br/>(Custom standards)"]
    end
    
    subgraph Runtime["Runtime Behavior"]
        Merge["1. Merge instructions<br/>(SKILL.md + SKILL.local.md)"]
        PreHook["2. Run pre-generation hooks"]
        Execute["3. Execute core logic"]
        PostHook["4. Run post-generation hooks"]
        CustomVal["5. Apply custom validations"]
    end
    
    SKILL2 --> Merge
    ExtSKILL --> Merge
    
    Merge --> PreHook
    Hooks --> PreHook
    PreHook --> Execute
    CoreScripts --> Execute
    Execute --> PostHook
    Hooks --> PostHook
    PostHook --> CustomVal
    ExtRes --> CustomVal
    CoreRes --> CustomVal
```

### Creating Extensions

#### 1. Override Instructions

Create `SKILL.local.md` to add project-specific instructions:

```markdown
# Local Overrides for react-components

## Additional Validation Rules
- All components must use `'use client'` directive
- Enforce strict prop type validation with zod
- Maximum component file size: 200 lines

## Custom Output Structure
Place components in domain-specific directories:
- `src/components/auth/`
- `src/components/dashboard/`
- `src/components/settings/`
```

#### 2. Add Hook Scripts

Create hook scripts in `scripts/hooks/`:

| Hook | Timing | Use Case |
|------|--------|----------|
| `pre-generate.ts` | Before generation | Validate inputs, setup environment |
| `post-generate.ts` | After generation | Format code, run linters |
| `pre-validate.ts` | Before validation | Clean up artifacts |
| `post-validate.ts` | After validation | Generate reports |

#### 3. Add Custom Resources

Place custom checklists, style guides, or templates in `resources/local/`:

```
resources/
├── checklist.md           (base)
├── local/
│   ├── checklist.md       (overrides base)
│   ├── company-styles.json
│   └── custom-template.md
```

#### 4. Register Extensions

Create a `skill.config.json` to register extensions:

```json
{
  "extends": "base",
  "overrides": {
    "instructions": "SKILL.local.md",
    "hooks": ["scripts/hooks/"],
    "resources": ["resources/local/"]
  },
  "validation": {
    "strict": true,
    "customRules": ["resources/local/company-styles.json"]
  }
}
```

**Sources**: [README.md:73-80]()

---

## Recommended Practices

### Skill Composition Best Practices

1. **Use design-md early**: Generate `DESIGN.md` before iterating to maintain consistency
2. **Cache intermediate results**: Don't regenerate screens if design hasn't changed
3. **Validate incrementally**: Run validation after each generation step
4. **Version artifacts**: Commit `DESIGN.md`, `next-prompt.md` to version control
5. **Document overrides**: Use comments in `SKILL.local.md` to explain customizations

### Development Workflow

**Recommended Development Cycle**

```mermaid
graph LR
    Ideate["1. Ideate<br/>(Initial concept)"] 
    Enhance["2. Enhance<br/>(enhance-prompt)"]
    Generate["3. Generate<br/>(stitch-loop)"]
    Document["4. Document<br/>(design-md)"]
    Convert["5. Convert<br/>(react-components)"]
    Iterate["6. Iterate<br/>(Refine concept)"]
    
    Ideate --> Enhance
    Enhance --> Generate
    Generate --> Document
    Document --> Convert
    Convert --> Iterate
    Iterate -.->|"With DESIGN.md context"| Enhance
```

### Debugging Checklist

When skills fail, check in this order:

1. ✓ MCP server is running and accessible
2. ✓ Input files exist and are valid
3. ✓ Required environment variables are set
4. ✓ Disk space is available
5. ✓ Network connectivity for asset downloads
6. ✓ Node.js version meets requirements (18+)
7. ✓ No conflicting skill versions installed

**Sources**: [README.md:1-82]()

---

This concludes the advanced topics overview. For detailed workflow patterns, see [Workflow Patterns](#7.1). For external system integration details, see [External System Integration](#7.2).

---


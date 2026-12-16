<!-- source: DeepWiki mcp.deepwiki.com · repo Orchestra-Research/AI-Research-SKILLs · page 7 Reference · fetched 2026-11-19 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/SKILL_CREATION_GUIDE.md](docs/SKILL_CREATION_GUIDE.md)
- [docs/SKILL_TEMPLATE.md](docs/SKILL_TEMPLATE.md)

</details>



This page provides technical reference documentation for developers and contributors working with the AI Research Skills repository. It covers YAML frontmatter specifications, skill structure requirements, marketplace integration formats, GitHub Actions workflows, and agent detection systems.

For skill creation guidelines and best practices, see [Contributing](#6). For CLI command usage, see [CLI Tool Reference](#4).

---

## Skill Template

The `SKILL.md` template provides a complete structure for creating new skills, including all required sections and YAML frontmatter. It embodies the principles of conciseness, progressive disclosure, and workflow-based guidance.

For details on the structure and content of `SKILL.md`, see [Skill Template](#7.1).

Sources: [docs/SKILL_TEMPLATE.md:1-106]()

---

## CLI Configuration

The npm CLI for AI Research Skills offers various configuration options, including environment variables, installation paths, and configuration files. These settings control how skills are installed, updated, and managed on a user's system.

For a comprehensive guide to CLI configuration, including environment variables and file locations, see [CLI Configuration](#7.2).

Sources: [packages/ai-research-skills/src/cli.ts]()

---

## Marketplace JSON Format

The `.claude-plugin/marketplace.json` file is crucial for integrating skills with the Claude Code plugin marketplace. It defines the schema and structure for how skills are listed and discovered within the Claude environment.

### Marketplace JSON Schema

```mermaid
graph TB
    subgraph "marketplace.json File"
        Root[".claude-plugin/marketplace.json"]
        Schema["JSON Schema"]
    end
    
    subgraph "Top-Level Structure"
        Plugins["plugins: array"]
    end
    
    subgraph "Plugin Entry Object"
        Name["name: string<br/>Unique identifier"]
        Source["source: string<br/>Relative path to skill"]
        Desc["description: string<br/>What + When to use"]
    end
    
    subgraph "Validation Rules"
        NameValid["Must match YAML name field"]
        SourceValid["Must be valid directory path"]
        DescValid["Should match YAML description"]
    end
    
    subgraph "Installation Flow"
        Command["/plugin install category"]
        Registry["Claude Plugin Registry"]
        Install["Installed to ~/.claude/skills/"]
    end
    
    Root --> Schema
    Schema --> Plugins
    Plugins --> Name
    Plugins --> Source
    Plugins --> Desc
    
    Name --> NameValid
    Source --> SourceValid
    Desc --> DescValid
    
    Root --> Command
    Command --> Registry
    Registry --> Install
```

**Marketplace JSON Structure and Installation Flow**

### Schema Definition

```json
{
  "plugins": [
    {
      "name": "skill-name",
      "source": "./XX-category/skill-folder",
      "description": "Description from SKILL.md frontmatter (what it does AND when to use it)"
    }
  ]
}
```

### Field Specifications

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | `string` | Yes | Unique identifier, must match YAML `name` field |
| `source` | `string` | Yes | Relative path from repo root to skill directory |
| `description` | `string` | Yes | Brief description including what and when to use |

### Field Details

#### `name` Field

**Format**: Must match the `name` field in `SKILL.md` YAML frontmatter exactly.

**Example**:
```json
// If SKILL.md has:
// name: serving-llms-vllm

{
  "name": "serving-llms-vllm"  // ✅ Exact match
}
```

#### `source` Field

**Format**: Relative path from repository root, forward slashes only.

**Pattern**: `./XX-category/skill-folder`

**Examples**:
```json
{
  "source": "./10-inference-serving/vllm"        // ✅ Good
}
{
  "source": "./06-post-training/grpo-rl-training"  // ✅ Good
}
{
  "source": ".\\10-inference-serving\\vllm"      // ❌ Bad: backslashes
}
{
  "source": "10-inference-serving/vllm"          // ❌ Bad: missing ./
}
```

#### `description` Field

**Format**: Should match or closely match the `description` from `SKILL.md` YAML frontmatter.

**Requirements**:
- Include **what** the skill does
- Include **when** to use it
- Key terms for discovery

**Example**:
```json
{
  "description": "Serves LLMs with high throughput using vLLM's PagedAttention and continuous batching. Use when deploying production LLM APIs or optimizing inference latency/throughput."
}
```

Sources: [CONTRIBUTING.md:197-226]()

### Complete Entry Example

```json
{
  "plugins": [
    {
      "name": "serving-llms-vllm",
      "source": "./10-inference-serving/vllm",
      "description": "Serves LLMs with high throughput using vLLM's PagedAttention and continuous batching. Use when deploying production LLM APIs or optimizing inference latency/throughput."
    },
    {
      "name": "grpo-rl-training",
      "source": "./06-post-training/grpo-rl-training",
      "description": "Expert guidance for GRPO/RL fine-tuning with TRL for reasoning and task-specific model training. Use when implementing RLHF, reward modeling, or structured output training."
    }
  ]
}
```

### Validation

Validate `marketplace.json` after editing:

```bash
# Check JSON syntax
python3 -c "import json; json.load(open('.claude-plugin/marketplace.json'))"

# Check for common issues
# 1. Verify all source paths exist
jq -r '.plugins[].source' .claude-plugin/marketplace.json | \
  while read path; do
    [ -d "${path#./}" ] || echo "Missing: $path"
  done

# 2. Verify name matches YAML frontmatter
jq -r '.plugins[] | "\(.source)|\(.name)"' .claude-plugin/marketplace.json | \
  while IFS='|' read source name; do
    yaml_name=$(grep '^name:' "${source#./}/SKILL.md" | cut -d' ' -f2)
    [ "$yaml_name" = "$name" ] || echo "Mismatch: $source"
  done
```

Sources: [CONTRIBUTING.md:219-226]()

### Ordering Convention

Skills are ordered by category number (01-20) in the `plugins` array:

```json
{
  "plugins": [
    {
      "name": "litgpt",
      "source": "./01-model-architecture/litgpt",
      "description": "..."
    },
    {
      "name": "axolotl",
      "source": "./03-fine-tuning/axolotl",
      "description": "..."
    },
    {
      "name": "vllm",
      "source": "./10-inference-serving/vllm",
      "description": "..."
    }
  ]
}
```

**Rule**: Maintain numerical order by category when adding new entries.

Sources: [CONTRIBUTING.md:225]()

For a detailed explanation of the marketplace JSON format, see [Marketplace JSON Format](#7.3).

---

## GitHub Actions Workflows

The repository utilizes several GitHub Actions workflows to automate critical processes such as skill synchronization, npm package publishing, and inventory checks. These workflows ensure consistency, timely updates, and adherence to repository standards.

### Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["git push origin main"]
        Manual["workflow_dispatch"]
    end
    
    subgraph "sync-skills.yml Workflow"
        Checkout1["actions/checkout@v3"]
        DetectChanges["git diff HEAD^..HEAD"]
        ParseYAML["Extract YAML frontmatter"]
        AuthorCheck{"author contains<br/>'Orchestra'?"}
        CreateZip["Create ZIP archive"]
        PostAPI["POST /api/admin/sync-github-skill"]
    end
    
    subgraph "Supabase Backend"
        Storage["Supabase Storage"]
        Orchestra["research-skills/orchestra/"]
        Community["research-skills/community/"]
        Database["research_skills table"]
    end
    
    subgraph "publish-npm.yml Workflow"
        Checkout2["actions/checkout@v3"]
        SetupNode["actions/setup-node@v3"]
        Install["npm ci"]
        Build["npm run build"]
        Publish["npm publish"]
    end
    
    subgraph "Distribution Channels"
        Marketplace["Orchestra Marketplace<br/>orchestra-research.com"]
        NPMRegistry["npm Registry<br/>@orchestra-research/ai-research-skills"]
    end
    
    Push --> Checkout1
    Manual --> Checkout1
    Checkout1 --> DetectChanges
    DetectChanges --> ParseYAML
    ParseYAML --> AuthorCheck
    AuthorCheck -->|Yes| CreateZip
    AuthorCheck -->|No| CreateZip
    CreateZip --> PostAPI
    PostAPI --> Storage
    Storage --> Orchestra
    Storage --> Community
    Storage --> Database
    Database --> Marketplace
    
    Push --> Checkout2
    Checkout2 --> SetupNode
    SetupNode --> Install
    Install --> Build
    Build --> Publish
    Publish --> NPMRegistry
```

**GitHub Actions Workflow Architecture**

### `sync-skills.yml` Specification

**File**: `.github/workflows/sync-skills.yml`

**Purpose**: Automatically sync changed skills to Orchestra marketplace when pushed to main branch.

**Trigger Events**:
```yaml
on:
  push:
    branches:
      - main
  workflow_dispatch:  # Manual trigger
```

**Workflow Steps**:

| Step | Action | Purpose |
|------|--------|---------|
| 1. Checkout | `actions/checkout@v3` | Clone repository |
| 2. Detect Changes | `git diff HEAD^..HEAD` | Find modified skill directories |
| 3. Extract Metadata | Parse YAML frontmatter | Get `name`, `author`, `description`, etc. |
| 4. Author Classification | Check `author` field | Determine "Official" vs "Community" badge |
| 5. Create Archive | Zip skill directory | Package `SKILL.md` + `references/` + `scripts/` |
| 6. Upload | POST to Orchestra API | Sync to Supabase storage |

**Critical Logic: Author-Based Classification**

```python
# Pseudocode for author classification
def classify_skill(author: str) -> str:
    if "Orchestra" in author:
        return "orchestra"  # Official badge, stored in research-skills/orchestra/
    else:
        return "community"  # Community badge, stored in research-skills/community/
```

**Environment Variables Required**:

| Variable | Description | Source |
|----------|-------------|--------|
| `GITHUB_TOKEN` | GitHub API authentication | Auto-provided by GitHub Actions |
| `ORCHESTRA_API_KEY` | Orchestra API authentication | Repository secret |
| `SUPABASE_URL` | Supabase project URL | Repository secret |
| `SUPABASE_KEY` | Supabase service role key | Repository secret |

**API Endpoint**:
```
POST https://orchestra-research.com/api/admin/sync-github-skill
```

**Request Payload**:
```json
{
  "name": "serving-llms-vllm",
  "author": "Orchestra Research",
  "description": "Serves LLMs with high throughput...",
  "version": "1.0.0",
  "tags": ["Inference", "Serving", "vLLM"],
  "dependencies": ["vllm>=0.2.0"],
  "source": "orchestra",  // or "community"
  "archive": "<base64-encoded-zip>"
}
```

**Storage Paths**:
- Official skills: `research-skills/orchestra/<skill-name>.zip`
- Community skills: `research-skills/community/<skill-name>.zip`

Sources: Based on high-level system diagrams (Diagram 2, Diagram 3, Diagram 6)

### `publish-npm.yml` Specification

**File**: `.github/workflows/publish-npm.yml`

**Purpose**: Automatically publish npm package when version is updated.

**Trigger Events**:
```yaml
on:
  push:
    branches:
      - main
    paths:
      - 'packages/ai-research-skills/package.json'
  workflow_dispatch:  # Manual trigger
```

**Workflow Steps**:

| Step | Action | Purpose |
|------|--------|---------|
| 1. Checkout | `actions/checkout@v3` | Clone repository |
| 2. Setup Node.js | `actions/setup-node@v3` | Install Node.js 18.x |
| 3. Install Dependencies | `npm ci` | Clean install dependencies |
| 4. Build | `npm run build` | Compile TypeScript/bundle |
| 5. Publish | `npm publish` | Publish to npm registry |

**Environment Variables Required**:

| Variable | Description | Source |
|----------|-------------|--------|
| `NODE_AUTH_TOKEN` | npm authentication token | Repository secret |

**Publishing Logic**:

```bash
# Only publish if version changed
CURRENT_VERSION=$(npm view @orchestra-research/ai-research-skills version 2>/dev/null || echo "0.0.0")
PACKAGE_VERSION=$(node -p "require('./package.json').version")

if [ "$CURRENT_VERSION" != "$PACKAGE_VERSION" ]; then
  npm publish --access public
else
  echo "Version $PACKAGE_VERSION already published, skipping"
fi
```

**Package Name**: `@orchestra-research/ai-research-skills`

**Registry**: `https://registry.npmjs.org/`

Sources: Based on high-level system diagrams (Diagram 2, Diagram 6)

### Workflow Execution Order

When a contributor pushes to main:

1. Both workflows trigger in parallel
2. `sync-skills.yml` typically completes first (~2-3 minutes)
3. `publish-npm.yml` completes second (~3-5 minutes)
4. Skills become available:
   - Orchestra marketplace: immediately after sync
   - npm CLI: immediately after publish
   - Claude plugin marketplace: on next marketplace refresh

**Verification**:

```bash
# Check sync-skills.yml execution
gh run list --workflow=sync-skills.yml --limit 1

# Check publish-npm.yml execution
gh run list --workflow=publish-npm.yml --limit 1

# Verify skill in marketplace
curl https://orchestra-research.com/api/skills/<skill-name>

# Verify npm package version
npm view @orchestra-research/ai-research-skills version
```

For detailed documentation on all GitHub Actions workflows, including `check-inventory.yml` and `claude.yml`, see [GitHub Actions Workflows](#7.4).

---

## Agent Detection Specification

The npm CLI detects installed AI coding agents by checking for configuration directories and files in the user's home directory. This enables cross-agent installation via the canonical storage pattern.

### Agent Detection System

```mermaid
graph TB
    subgraph "Detection Process"
        CLI["npx @orchestra-research/<br/>ai-research-skills"]
        Detect["detectInstalledAgents()"]
        HomeDir["process.env.HOME or<br/>process.env.USERPROFILE"]
    end
    
    subgraph "Agent Detection Checks"
        Claude["fs.existsSync()<br/>~/.claude"]
        Cursor["fs.existsSync()<br/>~/.cursor"]
        Codex["fs.existsSync()<br/>~/.codex"]
        Windsurf["fs.existsSync()<br/>~/.windsurf"]
        Gemini["fs.existsSync()<br/>~/.gemini"]
        Kilo["fs.existsSync()<br/>~/.kilocode"]
        Qwen["fs.existsSync()<br/>~/.qwen"]
    end
    
    subgraph "Agent Configuration Objects"
        AgentArray["SUPPORTED_AGENTS array"]
        AgentObj1["name: 'Claude Code'<br/>configDir: '.claude'<br/>skillsPath: '.claude/skills'"]
        AgentObj2["name: 'Cursor'<br/>configDir: '.cursor'<br/>skillsPath: '.cursor/skills'"]
        AgentObj3["name: 'Gemini CLI'<br/>configDir: '.gemini'<br/>skillsPath: '.gemini/skills'"]
    end
    
    subgraph "Canonical Storage"
        Canonical["~/.orchestra-skills/"]
        Symlinks["Symbolic Links"]
        ClaudeSkills["~/.claude/skills/"]
        CursorSkills["~/.cursor/skills/"]
        GeminiSkills["~/.gemini/skills/"]
    end
    
    CLI --> Detect
    Detect --> HomeDir
    HomeDir --> Claude
    HomeDir --> Cursor
    HomeDir --> Codex
    HomeDir --> Windsurf
    HomeDir --> Gemini
    HomeDir --> Kilo
    HomeDir --> Qwen
    
    Claude --> AgentArray
    Cursor --> AgentArray
    Gemini --> AgentArray
    
    AgentArray --> AgentObj1
    AgentArray --> AgentObj2
    AgentArray --> AgentObj3
    
    AgentObj1 --> Canonical
    AgentObj2 --> Canonical
    AgentObj3 --> Canonical
    
    Canonical --> Symlinks
    Symlinks --> ClaudeSkills
    Symlinks --> CursorSkills
    Symlinks --> GeminiSkills
```

**Agent Detection System and Canonical Storage Pattern**

### `SUPPORTED_AGENTS` Array Structure

The `SUPPORTED_AGENTS` array defines all supported AI coding agents with their detection paths and installation directories.

**TypeScript Interface**:
```typescript
interface AgentConfig {
  name: string;          // Display name
  configDir: string;     // Config directory name (e.g., '.claude')
  skillsPath: string;    // Relative path to skills directory
  description?: string;  // Optional description
}

const SUPPORTED_AGENTS: AgentConfig[] = [
  // Array of agent configurations
];
```

### Agent Configurations

**1. Claude Code**

```typescript
{
  name: "Claude Code",
  configDir: ".claude",
  skillsPath: ".claude/skills",
  description: "Anthropic's Claude Code editor"
}
```

**Detection**: Check for `~/.claude/` directory  
**Skills Path**: `~/.claude/skills/`  
**Symlink Target**: `~/.orchestra-skills/` → `~/.claude/skills/`

**2. Cursor**

```typescript
{
  name: "Cursor",
  configDir: ".cursor",
  skillsPath: ".cursor/skills",
  description: "AI-first code editor"
}
```

**Detection**: Check for `~/.cursor/` directory  
**Skills Path**: `~/.cursor/skills/`  
**Symlink Target**: `~/.orchestra-skills/` → `~/.cursor/skills/`

**3. Codex**

```typescript
{
  name: "Codex",
  configDir: ".codex",
  skillsPath: ".codex/skills",
  description: "OpenAI Codex integration"
}
```

**Detection**: Check for `~/.codex/` directory  
**Skills Path**: `~/.codex/skills/`

**4. Windsurf**

```typescript
{
  name: "Windsurf",
  configDir: ".windsurf",
  skillsPath: ".windsurf/skills",
  description: "Windsurf AI coding assistant"
}
```

**Detection**: Check for `~/.windsurf/` directory  
**Skills Path**: `~/.windsurf/skills/`

**5. Gemini CLI**

```typescript
{
  name: "Gemini CLI",
  configDir: ".gemini",
  skillsPath: ".gemini/skills",
  description: "Google Gemini command-line interface"
}
```

**Detection**: Check for `~/.gemini/` directory  
**Skills Path**: `~/.gemini/skills/`

**6. Kilo Code**

```typescript
{
  name: "Kilo Code",
  configDir: ".kilocode",
  skillsPath: ".kilocode/skills",
  description: "Kilo AI coding environment"
}
```

**Detection**: Check for `~/.kilocode/` directory  
**Skills Path**: `~/.kilocode/skills/`

**7. Qwen Code**

```typescript
{
  name: "Qwen Code",
  configDir: ".qwen",
  skillsPath: ".qwen/skills",
  description: "Qwen AI coding assistant"
}
```

**Detection**: Check for `~/.qwen/` directory  
**Skills Path**: `~/.qwen/skills/`

Sources: Based on high-level system diagrams (Diagram 5)

### Detection Logic

**Function**: `detectInstalledAgents()`

```typescript
function detectInstalledAgents(): AgentConfig[] {
  const homeDir = process.env.HOME || process.env.USERPROFILE;
  if (!homeDir) {
    throw new Error('Could not determine home directory');
  }

  const installedAgents: AgentConfig[] = [];

  for (const agent of SUPPORTED_AGENTS) {
    const configPath = path.join(homeDir, agent.configDir);
    
    if (fs.existsSync(configPath)) {
      installedAgents.push(agent);
      console.log(`✓ Detected ${agent.name} at ${configPath}`);
    }
  }

  return installedAgents;
}
```

**Detection Steps**:
1. Get home directory from environment variables
2. Iterate through `SUPPORTED_AGENTS` array
3. For each agent, check if `~/<configDir>` exists
4. Return array of detected agents

**Output Example**:
```
✓ Detected Claude Code at /home/user/.claude
✓ Detected Cursor at /home/user/.cursor
✓ Detected Gemini CLI at /home/user/.gemini

Found 3 installed agents
```

### Adding New Agent Support

To add support for a new AI coding agent:

**Step 1**: Add entry to `SUPPORTED_AGENTS` array

```typescript
// In packages/ai-research-skills/src/agents.ts or similar

const SUPPORTED_AGENTS: AgentConfig[] = [
  // ... existing agents
  {
    name: "New Agent",
    configDir: ".newagent",
    skillsPath: ".newagent/skills",
    description: "New AI coding assistant"
  }
];
```

**Step 2**: Verify detection

```bash
# Test detection
npx @orchestra-research/ai-research-skills detect

# Expected output if agent installed:
# ✓ Detected New Agent at /home/user/.newagent
```

**Step 3**: Test installation

```bash
# Test skill installation
npx @orchestra-research/ai-research-skills install

# Verify symlink created
ls -la ~/.newagent/skills/
# Should show symlinks to ~/.orchestra-skills/
```

**Requirements**:
- Agent must store skills in a `skills/` subdirectory
- Agent must support standard `SKILL.md` format
- Agent must recognize YAML frontmatter (or ignore it gracefully)

### Canonical Storage Pattern

The CLI creates a single storage directory at `~/.orchestra-skills/` and symlinks skills to each agent's directory.

**Directory Structure**:
```
~/.orchestra-skills/
├── 01-model-architecture/
│   ├── litgpt/
│   ├── mamba/
│   └── torchtitan/
├── 06-post-training/
│   ├── grpo-rl-training/
│   ├── trl-fine-tuning/
│   └── verl/
└── 10-inference-serving/
    ├── vllm/
    ├── tensorrt-llm/
    └── sglang/
```

**Symlink Creation**:
```typescript
function createSymlinks(agent: AgentConfig, skills: string[]): void {
  const homeDir = process.env.HOME || process.env.USERPROFILE;
  const canonicalPath = path.join(homeDir, '.orchestra-skills');
  const agentSkillsPath = path.join(homeDir, agent.skillsPath);

  for (const skill of skills) {
    const sourcePath = path.join(canonicalPath, skill);
    const targetPath = path.join(agentSkillsPath, skill);
    
    // Create symlink: agentSkillsPath/skill -> ~/.orchestra-skills/skill
    fs.symlinkSync(sourcePath, targetPath, 'dir');
  }
}
```

**Example**:
```
~/.claude/skills/06-post-training/grpo-rl-training/
  → symlink to ~/.orchestra-skills/06-post-training/grpo-rl-training/

~/.cursor/skills/06-post-training/grpo-rl-training/
  → symlink to ~/.orchestra-skills/06-post-training/grpo-rl-training/

~/.gemini/skills/06-post-training/grpo-rl-training/
  → symlink to ~/.orchestra-skills/06-post-training/grpo-rl-training/
```

**Benefits**:
- **Disk Efficiency**: Skill downloaded once, used by all agents
- **Consistency**: All agents see identical skill content
- **Updates**: Update canonical storage, all agents receive update
- **Cleanup**: Remove from canonical storage, all symlinks break

Sources: Based on high-level system diagrams (Diagram 5, Diagram 6)

### Lock File Format

The CLI tracks installations in `~/.orchestra-skills/.lock.json`.

**Schema**:
```typescript
interface LockFile {
  version: string;
  installedSkills: {
    [skillPath: string]: {
      installedAt: string;      // ISO timestamp
      version: string;           // Skill version
      agents: string[];          // Agent names using this skill
    }
  };
}
```

**Example**:
```json
{
  "version": "1.0.0",
  "installedSkills": {
    "06-post-training/grpo-rl-training": {
      "installedAt": "2025-01-15T10:30:00.000Z",
      "version": "1.0.0",
      "agents": ["Claude Code", "Cursor", "Gemini CLI"]
    },
    "10-inference-serving/vllm": {
      "installedAt": "2025-01-15T10:30:00.000Z",
      "version": "1.2.3",
      "agents": ["Claude Code", "Cursor"]
    }
  }
}
```

**Usage**:
- Track which skills are installed
- Track which agents use each skill
- Enable selective updates
- Support skill removal

**Lock File Operations**:

```typescript
// Read lock file
function readLockFile(): LockFile {
  const lockPath = path.join(homeDir, '.orchestra-skills', '.lock.json');
  if (!fs.existsSync(lockPath)) {
    return { version: '1.0.0', installedSkills: {} };
  }
  return JSON.parse(fs.readFileSync(lockPath, 'utf8'));
}

// Update lock file
function updateLockFile(skill: string, version: string, agents: string[]): void {
  const lock = readLockFile();
  lock.installedSkills[skill] = {
    installedAt: new Date().toISOString(),
    version: version,
    agents: agents
  };
  const lockPath = path.join(homeDir, '.orchestra-skills', '.lock.json');
  fs.writeFileSync(lockPath, JSON.stringify(lock, null, 2));
}
```

Sources: Based on high-level system diagrams (Diagram 5, Diagram 6)

For a complete specification of the `SUPPORTED_AGENTS` array and how to add support for new AI coding agents, see [Agent Detection Specification](#7.5).

---

## Repository Governance Files

The repository includes several governance files that define contribution guidelines, licensing, and project roadmap. These files are essential for maintaining the quality, consistency, and community engagement of the AI Research Skills project.

For detailed documentation on `CLAUDE.md`, `WELCOME.md`, `CONTRIBUTING.md`, `ROADMAP`, `dev_data` planning documents, `LICENSE`/`CITATION.cff`, and the `check-inventory.sh` drift guard, see [Repository Governance Files](#7.6).

---

## Validation Rules Reference

### SKILL.md Validation

**File**: Validate with built-in checks or custom scripts.

**Line Count Validation**:
```bash
# Check SKILL.md line count
LINES=$(wc -l < SKILL.md)
if [ $LINES -gt 500 ]; then
  echo "ERROR: SKILL.md is $LINES lines (max 500)"
  exit 1
elif [ $LINES -gt 300 ]; then
  echo "WARNING: SKILL.md is $LINES lines (recommended max 300)"
fi
```

**YAML Frontmatter Validation**:
```bash
# Extract and validate YAML frontmatter
python3 -c "
import yaml
import sys

with open('SKILL.md', 'r') as f:
    content = f.read()
    
# Extract YAML between --- delimiters
if not content.startswith('---'):
    print('ERROR: Missing YAML frontmatter')
    sys.exit(1)

parts = content.split('---', 2)
if len(parts) < 3:
    print('ERROR: Invalid YAML frontmatter format')
    sys.exit(1)

# Parse YAML
try:
    metadata = yaml.safe_load(parts[1])
except yaml.YAMLError as e:
    print(f'ERROR: Invalid YAML: {e}')
    sys.exit(1)

# Validate required fields
required = ['name', 'description', 'version', 'author', 'license', 'tags']
for field in required:
    if field not in metadata:
        print(f'ERROR: Missing required field: {field}')
        sys.exit(1)

# Validate name format
import re
if not re.match(r'^[a-z0-9-]+$', metadata['name']):
    print(f'ERROR: Invalid name format: {metadata[\"name\"]}')
    sys.exit(1)

# Validate version format
if not re.match(r'^\d+\.\d+\.\d+$', metadata['version']):
    print(f'ERROR: Invalid version format: {metadata[\"version\"]}')
    sys.exit(1)

print('✓ YAML frontmatter valid')
"
```

**Code Block Language Detection**:
```bash
# Check for code blocks without language specification
grep -n '^```$' SKILL.md && {
  echo "ERROR: Found code blocks without language detection"
  echo "All code blocks must specify language: \`\`\`python, \`\`\`bash, etc."
  exit 1
} || echo "✓ All code blocks have language detection"
```

Sources: [CONTRIBUTING.md:113-124](), [CONTRIBUTING.md:189-196](), [docs/SKILL_CREATION_GUIDE.md:49-50]()

### References Structure Validation

**One-Level Deep Check**:
```bash
# Verify no nested reference directories
NESTED=$(find references/ -type d -mindepth 1 2>/dev/null)
if [ -n "$NESTED" ]; then
  echo "ERROR: Nested reference directories found:"
  echo "$NESTED"
  echo "References must be one level deep from SKILL.md"
  exit 1
fi
echo "✓ Reference structure valid (one level deep)"
```

**Documentation Size Check**:
```bash
# Check total documentation size
SIZE=$(du -sk references/ 2>/dev/null | cut -f1)
SIZE_MB=$((SIZE / 1024))

if [ $SIZE_MB -lt 1 ]; then
  echo "WARNING: References directory is ${SIZE_MB}MB (target: 300KB+)"
elif [ $SIZE_MB -ge 1 ]; then
  echo "✓ References directory is ${SIZE_MB}MB (exceeds minimum)"
fi
```

Sources: [CONTRIBUTING.md:104-124](), [docs/SKILL_CREATION_GUIDE.md:52-53]()

### Marketplace JSON Validation

```bash
# Validate marketplace.json syntax and structure
python3 -c "
import json
import os
import sys

# Load marketplace.json
try:
    with open('.claude-plugin/marketplace.json', 'r') as f:
        data = json.load(f)
except json.JSONDecodeError as e:
    print(f'ERROR: Invalid JSON syntax: {e}')
    sys.exit(1)

# Validate structure
if 'plugins' not in data:
    print('ERROR: Missing \"plugins\" array')
    sys.exit(1)

# Validate each plugin entry
for i, plugin in enumerate(data['plugins']):
    # Check required fields
    for field in ['name', 'source', 'description']:
        if field not in plugin:
            print(f'ERROR: Plugin {i} missing \"{field}\" field')
            sys.exit(1)
    
    # Validate source path exists
    source_path = plugin['source'].lstrip('./')
    if not os.path.isdir(source_path):
        print(f'ERROR: Source path does not exist: {source_path}')
        sys.exit(1)
    
    # Validate SKILL.md exists
    skill_md = os.path.join(source_path, 'SKILL.md')
    if not os.path.isfile(skill_md):
        print(f'ERROR: SKILL.md not found: {skill_md}')
        sys.exit(1)

print('✓ marketplace.json valid')
"
```

Sources: [CONTRIBUTING.md:219-226]()

---

This reference documentation provides the technical specifications needed to contribute skills, configure the CLI, integrate with the marketplace, and extend agent support. For implementation examples and usage guides, see the related pages linked at the beginning of this document.

---


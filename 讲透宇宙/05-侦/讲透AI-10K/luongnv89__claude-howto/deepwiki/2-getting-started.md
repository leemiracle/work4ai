<!-- source: DeepWiki mcp.deepwiki.com · repo luongnv89/claude-howto · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [10-cli/README.md](10-cli/README.md)
- [INDEX.md](INDEX.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
- [README.md](README.md)
- [claude-howto-logo.svg](claude-howto-logo.svg)
- [claude_concepts_guide.md](claude_concepts_guide.md)

</details>



This page provides installation instructions and guides you through your first interactions with Claude Code. It covers basic CLI usage and quick-start workflows to get productive within 15 minutes to 1 hour.

For comprehensive CLI reference including all flags, output formats, and advanced usage, see [CLI Interface](#2.1). For a structured multi-week learning path, see [Learning Roadmap](#1.2).

---

## Installation & Setup

### Installing Claude Code

Claude Code is distributed as an npm package:

```bash
# Install globally
npm install -g @anthropic-ai/claude-code

# Verify installation
claude --version
```

Sources: [10-cli/README.md:545-551]()

### API Key Configuration

Set your Anthropic API key as an environment variable:

```bash
# Set for current session
export ANTHROPIC_API_KEY=your-key-here

# Add to shell profile for persistence
echo 'export ANTHROPIC_API_KEY=your-key-here' >> ~/.zshrc
# or
echo 'export ANTHROPIC_API_KEY=your-key-here' >> ~/.bashrc
```

Sources: [10-cli/README.md:556-560]()

### Verification

Test your setup with a simple query:

```bash
# Interactive mode
claude

# Or print mode for non-interactive query
claude -p "what is 2+2?"
```

Sources: [10-cli/README.md:58-76]()

---

## Understanding Claude Code Modes

### Interactive Mode vs Print Mode

```mermaid
graph LR
    CLI["claude command"]
    Interactive["Interactive Mode"]
    Print["Print Mode -p"]
    
    CLI -->|"default"| Interactive
    CLI -->|"--print flag"| Print
    
    Interactive -->|"Features"| IntFeatures["Multi-turn conversation<br/>Tab completion<br/>Command history<br/>Slash commands"]
    Print -->|"Features"| PrintFeatures["Single query<br/>Scriptable<br/>Pipeable<br/>JSON output"]
    
    IntFeatures -->|"Use for"| IntUse["Development sessions<br/>Exploratory work<br/>Complex tasks"]
    PrintFeatures -->|"Use for"| PrintUse["CI/CD integration<br/>Scripts<br/>Automation"]
```

**Interactive Mode Diagram: Command Execution Flow**

Sources: [10-cli/README.md:47-76]()

### Interactive Mode (REPL)

Start an interactive session for multi-turn conversations:

```bash
# Start interactive session
claude

# Start with initial prompt
claude "explain this project"
```

Features available in interactive mode:
- Multi-turn conversation with context preservation
- Tab completion for commands
- Command history (↑/↓ arrow keys)
- Slash commands (`/optimize`, `/checkpoint`, etc.)
- Real-time tool execution

Sources: [10-cli/README.md:58-65]()

### Print Mode (Non-Interactive)

Use print mode for single queries, scripting, and CI/CD:

```bash
# Single query
claude -p "what does this function do?"

# Process file content via pipe
cat error.log | claude -p "explain this error"

# Chain with other tools
claude -p "list todos" | grep "URGENT"

# JSON output for programmatic processing
claude -p --output-format json "analyze main.py"
```

Sources: [10-cli/README.md:66-76](), [10-cli/README.md:163-176]()

---

## Directory Structure Setup

### Project Configuration Hierarchy

```mermaid
graph TB
    ProjectRoot["Project Root Directory"]
    ClaudeDir[".claude/"]
    Commands["commands/"]
    Agents["agents/"]
    Skills["skills/"]
    MCPConfig["mcp.json"]
    Settings["settings.json"]
    ProjectMem["CLAUDE.md"]
    
    ProjectRoot --> ClaudeDir
    ProjectRoot --> ProjectMem
    ClaudeDir --> Commands
    ClaudeDir --> Agents
    ClaudeDir --> Skills
    ClaudeDir --> MCPConfig
    ClaudeDir --> Settings
    
    Commands --> CommandFiles["*.md files<br/>slash commands"]
    Agents --> AgentFiles["*.md files<br/>subagent configs"]
    Skills --> SkillDirs["*/SKILL.md<br/>skill definitions"]
```

**Directory Structure: Project Configuration Layout**

Sources: [README.md:506-567](), [QUICK_REFERENCE.md:236-260]()

### Creating Configuration Directories

```bash
# Create project configuration directories
mkdir -p .claude/commands
mkdir -p .claude/agents
mkdir -p .claude/skills

# Create personal configuration directories
mkdir -p ~/.claude/commands
mkdir -p ~/.claude/agents
mkdir -p ~/.claude/skills
mkdir -p ~/.claude/hooks
```

The `.claude/` directory in your project root contains project-wide configurations tracked in git. The `~/.claude/` directory in your home directory contains personal preferences not tracked in git.

Sources: [README.md:506-567](), [INDEX.md:236-260]()

---

## Quick Start Paths

### 15-Minute First Win

Get your first productivity boost by installing and using a slash command:

```bash
# 1. Create commands directory
mkdir -p .claude/commands

# 2. Copy a slash command from the repository
cp 01-slash-commands/optimize.md .claude/commands/

# 3. Start Claude Code
claude

# 4. Try the command (in Claude prompt)
/optimize
```

**First Slash Command Installation Sequence**

```mermaid
sequenceDiagram
    participant User
    participant FileSystem as "File System"
    participant Claude as "Claude Code"
    
    User->>FileSystem: "mkdir -p .claude/commands"
    User->>FileSystem: "cp optimize.md .claude/commands/"
    User->>Claude: "Start: claude"
    Claude->>FileSystem: "Scan .claude/commands/"
    FileSystem-->>Claude: "Found: optimize.md"
    Claude->>Claude: "Register /optimize command"
    User->>Claude: "Type: /optimize"
    Claude->>FileSystem: "Load optimize.md content"
    FileSystem-->>Claude: "Return prompt template"
    Claude->>User: "Execute optimization analysis"
```

Sources: [README.md:96-102](), [LEARNING-ROADMAP.md:92-108]()

### 1-Hour Essential Setup

Build a foundation with commands, memory, and skills:

```bash
# 1. Install multiple slash commands (15 min)
mkdir -p .claude/commands
cp 01-slash-commands/*.md .claude/commands/

# 2. Create project memory (15 min)
cp 02-memory/project-CLAUDE.md ./CLAUDE.md
# Edit CLAUDE.md to match your project standards

# 3. Install a skill (15 min)
mkdir -p ~/.claude/skills
cp -r 03-skills/code-review ~/.claude/skills/

# 4. Try them together (15 min)
claude
# Use /optimize, check that CLAUDE.md context is loaded,
# say "review this code" to trigger the skill
```

Sources: [README.md:104-117](), [LEARNING-ROADMAP.md:78-114]()

### Weekend Full Setup

Achieve complete configuration with all features:

**Day 1 (6 hours):**
- Slash Commands (1 hour)
- Memory hierarchy (1 hour)
- Skills installation (2 hours)
- Hooks setup (2 hours)

**Day 2 (6 hours):**
- Subagents configuration (2 hours)
- MCP protocol setup (2 hours)
- Plugin installation (2 hours)

Sources: [README.md:119-124](), [LEARNING-ROADMAP.md:354-370]()

---

## First Example: Using a Slash Command

### Installation

The `optimize.md` slash command analyzes code for performance issues:

```bash
# Copy the command file
cp 01-slash-commands/optimize.md .claude/commands/

# Verify installation
ls -la .claude/commands/optimize.md
```

### Command Structure

Slash command files are Markdown documents with YAML frontmatter:

```markdown
---
name: Code Optimization
description: Analyze code for performance issues and suggest optimizations
tags: performance, analysis
---

# Code Optimization

Review the provided code for the following issues in order of priority:

1. **Performance bottlenecks** - identify O(n²) operations
2. **Memory leaks** - find unreleased resources
3. **Algorithm improvements** - suggest better data structures
4. **Caching opportunities** - identify repeated computations
5. **Concurrency issues** - find race conditions

Format your response with:
- Issue severity (Critical/High/Medium/Low)
- Location in code
- Explanation
- Recommended fix with code example
```

Sources: [claude_concepts_guide.md:75-99](), [01-slash-commands/optimize.md:1-25]() (example structure)

### Usage in Interactive Mode

```bash
# Start Claude Code
claude

# Type the command
/optimize

# Claude loads the prompt and waits for code input
# Paste or reference your code
# Claude executes the optimization analysis
```

**Slash Command Execution Flow**

```mermaid
sequenceDiagram
    participant User
    participant Claude as "Claude Code"
    participant FS as "File System .claude/commands/"
    participant API as "Claude API"
    
    User->>Claude: "Type: /optimize"
    Claude->>FS: "Search for optimize.md"
    FS-->>Claude: "Return file contents"
    Claude->>Claude: "Parse YAML frontmatter"
    Claude->>Claude: "Load prompt template"
    Claude->>User: "Display prompt context"
    User->>Claude: "Provide code to analyze"
    Claude->>API: "Send prompt + code"
    API-->>Claude: "Return analysis"
    Claude->>User: "Display optimization suggestions"
```

Sources: [claude_concepts_guide.md:180-196](), [README.md:134-150]()

---

## Second Example: Creating Project Memory

### What is Memory?

Memory (`CLAUDE.md` files) provides persistent context that Claude automatically loads. It stores project standards, coding conventions, and team preferences.

Sources: [README.md:155-179](), [02-memory/README.md:1-50]() (general structure)

### Creating Your First CLAUDE.md

```bash
# Copy template to project root
cp 02-memory/project-CLAUDE.md ./CLAUDE.md

# Edit for your project
vim CLAUDE.md
```

### Example Project Memory Structure

```markdown
# Project Configuration

## Tech Stack
- Language: TypeScript
- Framework: React 18
- Database: PostgreSQL
- Testing: Jest

## Coding Standards
- Use functional components with hooks
- Maximum line length: 100 characters
- 2-space indentation
- camelCase for variables/functions
- PascalCase for components

## Git Workflow
- Branch naming: feature/description or fix/description
- Conventional commits required
- PR required before merge
- Minimum 1 approval
```

Sources: [claude_concepts_guide.md:605-697](), [02-memory/project-CLAUDE.md:1-100]() (example structure)

### Memory Loading Hierarchy

```mermaid
graph TB
    Session["Claude Session Start"]
    LoadMem["Load Memory Files"]
    Global["~/.claude/CLAUDE.md<br/>Personal preferences"]
    Project["./CLAUDE.md<br/>Project root"]
    Directory["./src/api/CLAUDE.md<br/>Directory-specific"]
    
    Session --> LoadMem
    LoadMem --> Global
    LoadMem --> Project
    LoadMem --> Directory
    
    Global -.->|"Lowest priority"| Priority["Priority Order"]
    Project -.->|"Medium priority"| Priority
    Directory -.->|"Highest priority"| Priority
    
    Priority --> Context["Combined Context<br/>Sent to API"]
```

**Memory Loading Priority Diagram**

Sources: [claude_concepts_guide.md:559-579](), [README.md:167-176]()

### Verification

Test that memory is loaded:

```bash
# Start Claude
claude

# Ask a question that relates to your project standards
# Example: "What testing framework should I use?"
# Claude should respond using context from CLAUDE.md
```

Sources: [README.md:178-179]()

---

## Third Example: CLI Automation

### Print Mode for Scripts

Use print mode (`-p` flag) for non-interactive automation:

```bash
# Analyze a specific file
claude -p "review this file for bugs" < src/auth.ts

# Process error logs
tail -100 error.log | claude -p "summarize these errors"

# Generate JSON output for scripting
claude -p --output-format json "list all functions in main.py" | jq '.functions[]'
```

Sources: [10-cli/README.md:66-76](), [10-cli/README.md:370-393]()

### Basic Shell Integration

```bash
# Create an alias for common queries
alias code-review='claude -p "review this code for issues"'

# Use in scripts
for file in src/*.py; do
  echo "Reviewing $file..."
  cat "$file" | code-review
done
```

Sources: [10-cli/README.md:446-464]()

### Session Continuation

Resume previous conversations:

```bash
# Continue most recent session
claude -c

# Continue in print mode
claude -c -p "check for type errors"

# Resume specific named session
claude -r "feature-auth" "continue implementation"
```

Sources: [10-cli/README.md:30-34](), [10-cli/README.md:222-234]()

---

## Common First-Time Workflows

### Workflow 1: Code Review

```mermaid
graph LR
    Start["Start Claude Code"]
    LoadMem["Load CLAUDE.md<br/>project standards"]
    UseCmd["Use /optimize<br/>slash command"]
    Review["Claude analyzes code<br/>against standards"]
    Suggest["Provide suggestions<br/>with examples"]
    
    Start --> LoadMem
    LoadMem --> UseCmd
    UseCmd --> Review
    Review --> Suggest
```

**Code Review Workflow**

Sources: [README.md:613-627]()

### Workflow 2: Quick Question (Print Mode)

```bash
# Ask a quick question without starting interactive session
claude -p "how do I implement JWT authentication in Express?"

# Process file and get answer
cat config.json | claude -p "explain this configuration"
```

Sources: [10-cli/README.md:66-76]()

### Workflow 3: Documentation Generation

```bash
# Install documentation command
cp 01-slash-commands/generate-api-docs.md .claude/commands/

# Use in interactive session
claude
/generate-api-docs

# Or use in print mode
claude -p "generate API documentation for src/api/" > docs/api.md
```

Sources: [README.md:635-642](), [claude_concepts_guide.md:154-176]()

---

## Verifying Your Setup

### Check Installed Features

```bash
# List installed slash commands
ls -la .claude/commands/

# Check project memory exists
cat CLAUDE.md | head -20

# Verify API key is set
echo $ANTHROPIC_API_KEY | wc -c  # Should be > 0
```

### Test Interactive Mode

```bash
# Start Claude
claude

# Verify memory loading
# Ask: "What are our coding standards?"
# Should reflect content from CLAUDE.md

# Test slash command
/optimize
# Should load the command prompt

# Exit
exit or Ctrl+D
```

### Test Print Mode

```bash
# Simple query
claude -p "what is 2+2?"

# Should output: "4" (or explanation)

# File processing
echo "function test() { console.log('hello'); }" | claude -p "explain this code"

# Should output: explanation of the JavaScript function
```

Sources: [10-cli/README.md:514-528]()

---

## File Reference Table

### Configuration Files You've Created

| File Path | Purpose | Scope | Git Tracked |
|-----------|---------|-------|-------------|
| `.claude/commands/*.md` | Slash commands | Project | Yes |
| `~/.claude/commands/*.md` | Personal commands | User | No |
| `./CLAUDE.md` | Project memory | Project | Yes |
| `~/.claude/CLAUDE.md` | Personal memory | User | No |
| `.claude/mcp.json` | MCP configuration | Project | Yes |
| `.claude/settings.json` | Project settings | Project | Yes |

Sources: [claude_concepts_guide.md:53-60](), [QUICK_REFERENCE.md:236-260]()

---

## Next Steps

### Immediate Next Steps (1 hour)

1. **Install more slash commands** from `01-slash-commands/`
2. **Customize CLAUDE.md** with your actual project standards
3. **Try different CLI modes** (interactive vs print)
4. **Experiment with session continuation** using `-c` flag

### Learning Path Forward (1-2 weeks)

1. **Week 1**: Complete Milestone 1 - Slash Commands + Memory
   - See [Learning Roadmap](#1.2) for structured path
   
2. **Week 2**: Add automation with Skills and Hooks
   - Install skills from `03-skills/`
   - Set up hooks from `06-hooks/`

3. **Week 3+**: Advanced features
   - Configure subagents (see page #5.2)
   - Set up MCP protocol (see page #6.1)
   - Install complete plugins (see page #7.1)

Sources: [LEARNING-ROADMAP.md:330-370](), [README.md:32-50]()

### Reference Materials

- **CLI comprehensive reference**: See [CLI Interface](#2.1)
- **All features overview**: See [Overview](#1)
- **Learning progression**: See [Learning Roadmap](#1.2)
- **Advanced features**: See [Advanced Features](#8)

---

## Troubleshooting

### Command Not Found

**Problem:** `claude: command not found`

**Solution:**
```bash
# Install or reinstall
npm install -g @anthropic-ai/claude-code

# Check npm global bin in PATH
npm config get prefix
# Add to PATH if needed
export PATH="$(npm config get prefix)/bin:$PATH"
```

Sources: [10-cli/README.md:545-552]()

### API Key Not Set

**Problem:** Authentication failed or API key error

**Solution:**
```bash
# Check if key is set
echo $ANTHROPIC_API_KEY

# Set key if empty
export ANTHROPIC_API_KEY=your-key-here

# Make permanent by adding to shell profile
echo 'export ANTHROPIC_API_KEY=your-key-here' >> ~/.zshrc
source ~/.zshrc
```

Sources: [10-cli/README.md:556-560]()

### Slash Command Not Found

**Problem:** `/command` not recognized

**Solution:**
```bash
# Verify file exists and location
ls -la .claude/commands/command-name.md

# Check file naming matches command
# File: optimize.md → Command: /optimize

# Restart Claude Code to reload commands
```

Sources: [claude_concepts_guide.md:180-196]()

### Memory Not Loading

**Problem:** CLAUDE.md context not appearing in responses

**Solution:**
```bash
# Check file exists in correct location
ls -la ./CLAUDE.md

# Verify file is valid Markdown
head -20 CLAUDE.md

# Test by asking: "What are our project standards?"
# Response should reflect CLAUDE.md content
```

Sources: [claude_concepts_guide.md:834-858]()

---

**Summary:** You now have Claude Code installed, understand the basic CLI modes, and have created your first slash command and project memory file. For comprehensive CLI usage including all flags and options, proceed to [CLI Interface](#2.1). For a structured learning path through all features, see [Learning Roadmap](#1.2).

---


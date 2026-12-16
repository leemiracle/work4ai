<!-- source: DeepWiki mcp.deepwiki.com · repo ComposioHQ/awesome-claude-skills · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a comprehensive guide for setting up and using Claude Skills across Claude.ai, Claude Code, and the Claude API. It covers initial setup, skill installation, and verification steps for each platform. For detailed information about skill activation and usage patterns, see [Using Skills](#2.1). For platform-specific integration details and configuration options, see [Platform Integration](#2.2). For connecting Claude to external applications, see [connect-apps Plugin](#2.3).

## Platform Compatibility Overview

Claude Skills operate identically across three deployment environments, each with distinct installation mechanisms but unified execution semantics. The following table describes platform characteristics and typical use cases:

| Platform | Installation Method | Skill Location | Primary Use Case |
|----------|-------------------|----------------|------------------|
| **Claude.ai** | UI-based marketplace | Cloud storage (automatic) | Web-based interactive sessions |
| **Claude Code** | File system deployment | `~/.config/claude-code/skills/` | Local development workflows |
| **Claude API** | Programmatic parameter | Passed via `skills` parameter | Automated integrations |

All platforms share the same skill definition format based on `SKILL.md` files with YAML frontmatter metadata [README.md:247-264](). Skills are platform-agnostic by design—a single skill definition works across all three environments without modification [README.md:358-359]().

**Sources:** [README.md:36-36](), [README.md:197-241](), [README.md:358-359]()

## Skill File Structure

Before installation, understand the canonical skill directory structure. Each skill is a self-contained directory with required and optional components:

```mermaid
graph TD
    subgraph "Skill Directory Structure"
        ROOT["skill-name/"]
        SKILL["SKILL.md<br/>(Required)"]
        SCRIPTS["scripts/<br/>(Optional)"]
        TEMPLATES["templates/<br/>(Optional)"]
        RESOURCES["resources/<br/>(Optional)"]
        
        ROOT --> SKILL
        ROOT --> SCRIPTS
        ROOT --> TEMPLATES
        ROOT --> RESOURCES
        
        SKILL --> META["YAML Frontmatter:<br/>---<br/>name: skill-name<br/>description: text<br/>---"]
        SKILL --> CONTENT["Markdown Content:<br/>Instructions<br/>Examples<br/>Use Cases"]
        
        SCRIPTS --> HELPER["Helper scripts<br/>e.g., init-artifact.sh<br/>bundle-artifact.sh"]
        TEMPLATES --> DOCS["Document templates<br/>Configuration files"]
        RESOURCES --> REF["Reference materials<br/>Data files<br/>Assets"]
    end
    
    style SKILL fill:#f9f9f9
    style ROOT fill:#e8e8e8
```

The `SKILL.md` file must contain YAML frontmatter with `name` and `description` fields [README.md:260-263](). The frontmatter delimiter `---` marks the boundary between metadata and instructional content [README.md:260-263](). Supporting directories (`scripts/`, `templates/`, `resources/`) are optional but commonly used for complex skills like `artifacts-builder` which includes shell scripts and component archives.

**Sources:** [README.md:245-255](), [README.md:259-282]()

## Installation by Platform

### Claude.ai Installation

Claude.ai uses a graphical marketplace interface for skill management. The skill icon `🧩` appears in the chat interface toolbar [README.md:201]():

```mermaid
sequenceDiagram
    participant User
    participant UI as "Claude.ai UI"
    participant Marketplace as "Skills Marketplace"
    participant Claude as "Claude Instance"
    
    User->>UI: "Click 🧩 skill icon"
    UI->>Marketplace: "Open marketplace dialog"
    Marketplace->>User: "Display available skills"
    User->>Marketplace: "Select + add skill"
    Marketplace->>Claude: "Activate skill for session"
    Claude->>User: "Skill ready (automatic activation)"
```

**Installation Steps:**

1. Navigate to any Claude.ai conversation
2. Click the `🧩` skill icon in the chat toolbar [README.md:201]()
3. Browse or search the marketplace
4. Click "Add" on desired skill
5. Claude automatically activates the skill when contextually relevant [README.md:203]()

Skills added via Claude.ai persist across sessions and are cloud-synchronized. Custom skills can be uploaded directly through the marketplace interface.

**Sources:** [README.md:199-203]()

### Claude Code Installation

Claude Code loads skills from the local file system at startup. The skills directory path is `~/.config/claude-code/skills/` [README.md:207-210]():

```mermaid
graph LR
    subgraph "File System"
        SKILLS_DIR["~/.config/claude-code/skills/"]
        SKILL1["skill-name/"]
        SKILL2["another-skill/"]
        MD1["SKILL.md"]
        MD2["SKILL.md"]
        
        SKILLS_DIR --> SKILL1
        SKILLS_DIR --> SKILL2
        SKILL1 --> MD1
        SKILL2 --> MD2
    end
    
    subgraph "Claude Code Process"
        STARTUP["claude startup"]
        LOADER["Skill loader"]
        RUNTIME["Claude runtime"]
        
        STARTUP --> LOADER
        LOADER --> RUNTIME
    end
    
    SKILLS_DIR -.reads.-> LOADER
    MD1 -.parses.-> LOADER
    MD2 -.parses.-> LOADER
```

**Installation Steps:**

1. Create the skills directory if it doesn't exist:
   ```bash
   mkdir -p ~/.config/claude-code/skills/
   ```
   [README.md:208-209]()

2. Copy the skill directory to the skills path:
   ```bash
   cp -r skill-name ~/.config/claude-code/skills/
   ```
   [README.md:210]()

3. Verify the skill metadata is readable:
   ```bash
   head ~/.config/claude-code/skills/skill-name/SKILL.md
   ```
   [README.md:214-216]()

4. Start Claude Code:
   ```bash
   claude
   ```
   [README.md:219-220]()

5. The skill loads automatically and activates when relevant to the conversation [README.md:223]()

Skills in `~/.config/claude-code/skills/` are loaded at every Claude Code startup. No restart is required for initial installation, but modifications to existing skills require restarting the `claude` process.

**Sources:** [README.md:205-223]()

### Claude API Installation

The Claude API accepts skills programmatically via the `skills` parameter in the `messages.create()` method [README.md:234-238](). Skills are specified by their skill ID rather than directory path:

```mermaid
graph TD
    subgraph "Python Client Code"
        IMPORT["import anthropic"]
        CLIENT["client = anthropic.Anthropic()"]
        CREATE["client.messages.create()"]
        PARAMS["Parameters:<br/>- model<br/>- skills=['skill-id']<br/>- messages"]
    end
    
    subgraph "API Layer"
        VALIDATE["Validate skill IDs"]
        RESOLVE["Resolve skill definitions"]
        INJECT["Inject skill context"]
    end
    
    subgraph "Claude Model"
        RUNTIME["Claude with skills active"]
        RESPONSE["Generated response"]
    end
    
    IMPORT --> CLIENT
    CLIENT --> CREATE
    CREATE --> PARAMS
    PARAMS --> VALIDATE
    VALIDATE --> RESOLVE
    RESOLVE --> INJECT
    INJECT --> RUNTIME
    RUNTIME --> RESPONSE
```

**Installation Steps:**

1. Install the Anthropic Python SDK:
   ```bash
   pip install anthropic
   ```

2. Import the client library:
   ```python
   import anthropic
   ```
   [README.md:230]()

3. Initialize the client with your API key:
   ```python
   client = anthropic.Anthropic(api_key="your-api-key")
   ```
   [README.md:232]()

4. Pass skill IDs in the `skills` parameter:
   ```python
   response = client.messages.create(
       model="claude-3-5-sonnet-20241022",
       skills=["skill-id-here"],
       messages=[{"role": "user", "content": "Your prompt"}]
   )
   ```
   [README.md:234-238]()

The `skills` parameter accepts a list of skill identifiers [README.md:236](). Multiple skills can be activated simultaneously by passing multiple IDs in the array. The Claude Skills API documentation provides complete parameter specifications at [README.md:241]().

**Sources:** [README.md:227-241]()

## Prerequisites

Before installing skills, ensure the following requirements are met:

### For Claude.ai
- Active Claude.ai account with access to the skills feature
- Web browser with JavaScript enabled

### For Claude Code
- Claude Code CLI installed and configured
- File system access to `~/.config/claude-code/skills/` directory [README.md:207-210]()
- Sufficient disk space for skill files and dependencies

### For Claude API
- Valid Anthropic API key
- Python 3.7+ or compatible language SDK
- `anthropic` package installed [README.md:230]()

### For connect-apps Plugin
If using the `connect-apps` plugin for external application integration, additional setup is required:

1. Clone or download the `connect-apps-plugin` directory
2. Install the plugin:
   ```bash
   claude --plugin-dir ./connect-apps-plugin
   ```
   [README.md:50]()

3. Run setup and provide Composio API key:
   ```bash
   /connect-apps:setup
   ```
   [README.md:55-56]()

4. Obtain a free API key from `platform.composio.dev` [README.md:59]()

For detailed plugin configuration and supported applications, see [connect-apps Plugin](#2.3).

**Sources:** [README.md:42-73](), [README.md:207-210](), [README.md:230]()

## Verification and Testing

After installation, verify skills are correctly loaded and accessible:

### Claude.ai Verification

1. Open a new conversation
2. Click the `🧩` skills icon [README.md:201]()
3. Verify your installed skills appear in the list
4. Start a conversation that triggers skill activation
5. Observe skill badge or indicator when skill becomes active

### Claude Code Verification

1. Start Claude Code with verbose output:
   ```bash
   claude --verbose
   ```

2. Check startup logs for skill loading messages

3. List active skills by asking:
   ```
   What skills do you have available?
   ```

4. Inspect the skills directory contents:
   ```bash
   ls -la ~/.config/claude-code/skills/
   ```
   [README.md:207]()

5. Verify `SKILL.md` files are readable:
   ```bash
   head ~/.config/claude-code/skills/*/SKILL.md
   ```
   [README.md:214-216]()

### Claude API Verification

Execute a test request with a known skill ID:

```python
import anthropic

client = anthropic.Anthropic(api_key="your-api-key")

response = client.messages.create(
    model="claude-3-5-sonnet-20241022",
    skills=["skill-id-here"],
    messages=[{
        "role": "user", 
        "content": "Test skill activation"
    }]
)

print(response.content)
```
[README.md:230-238]()

Successful verification produces a response that demonstrates skill-specific behavior or knowledge.

### connect-apps Plugin Verification

The quickstart guide includes a verification step [README.md:62-70]():

1. Restart Claude Code after plugin installation:
   ```bash
   exit
   claude
   ```
   [README.md:64-65]()

2. Request Claude to send a test email
3. Check your inbox for the email
4. If received, the plugin successfully connects to 500+ external applications [README.md:70]()

**Sources:** [README.md:201](), [README.md:207-223](), [README.md:230-238](), [README.md:62-70]()

## Skill Activation Behavior

Claude automatically activates skills based on contextual relevance rather than explicit invocation [README.md:203](), [README.md:223](). The activation mechanism differs from traditional function calls:

```mermaid
flowchart TD
    USER_INPUT["User provides input"]
    ANALYZE["Claude analyzes request context"]
    MATCH["Match request to skill capabilities"]
    
    DECISION{"Skill relevant?"}
    
    ACTIVATE["Activate skill"]
    APPLY["Apply skill instructions"]
    EXECUTE["Execute with skill context"]
    
    STANDARD["Standard processing"]
    
    USER_INPUT --> ANALYZE
    ANALYZE --> MATCH
    MATCH --> DECISION
    
    DECISION -->|Yes| ACTIVATE
    DECISION -->|No| STANDARD
    
    ACTIVATE --> APPLY
    APPLY --> EXECUTE
    
    EXECUTE --> RESPONSE["Generate response with skill"]
    STANDARD --> RESPONSE_STD["Generate standard response"]
```

Skills activate automatically when:
- User input matches skill description keywords
- Conversation context aligns with skill use cases
- Task requirements match skill capabilities
- Explicit skill name is mentioned

This activation model means users typically don't need to explicitly invoke skills—Claude selects and applies them based on task requirements [README.md:203](), [README.md:223]().

**Sources:** [README.md:203](), [README.md:223]()

## Next Steps

After completing basic setup:

1. **Explore available skills**: Browse the marketplace or repository to find skills matching your workflow needs. See [Skill Categories](#3.1) for a taxonomy of available skills.

2. **Learn platform-specific features**: Each platform offers unique integration capabilities. See [Platform Integration](#2.2) for detailed configuration options.

3. **Connect external applications**: Enable Claude to perform real actions across 500+ services. See [connect-apps Plugin](#2.3) for setup and usage.

4. **Understand core skills**: Review documentation for complex skills like `artifacts-builder`. See [Core Skills](#4) for detailed technical documentation.

5. **Create custom skills**: Develop your own skills for specialized workflows. See [Contributing](#5) for skill creation guidelines.

**Sources:** [README.md:76-93](), [README.md:293-309]()

---


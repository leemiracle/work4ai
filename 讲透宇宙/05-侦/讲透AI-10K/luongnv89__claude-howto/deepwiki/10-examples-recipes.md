<!-- source: DeepWiki mcp.deepwiki.com · repo luongnv89/claude-howto · page 10 Examples & Recipes · fetched 2026-11-19 -->

# Examples & Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [03-skills/README.md](03-skills/README.md)
- [03-skills/brand-voice/SKILL.md](03-skills/brand-voice/SKILL.md)
- [03-skills/code-review/SKILL.md](03-skills/code-review/SKILL.md)
- [03-skills/doc-generator/SKILL.md](03-skills/doc-generator/SKILL.md)
- [04-subagents/README.md](04-subagents/README.md)
- [04-subagents/code-reviewer.md](04-subagents/code-reviewer.md)
- [04-subagents/documentation-writer.md](04-subagents/documentation-writer.md)
- [04-subagents/implementation-agent.md](04-subagents/implementation-agent.md)
- [04-subagents/secure-reviewer.md](04-subagents/secure-reviewer.md)
- [04-subagents/test-engineer.md](04-subagents/test-engineer.md)
- [06-hooks/README.md](06-hooks/README.md)
- [06-hooks/context-tracker-tiktoken.py](06-hooks/context-tracker-tiktoken.py)
- [06-hooks/context-tracker.py](06-hooks/context-tracker.py)

</details>



This document provides concrete, ready-to-use examples of Claude Code features including Skills, Subagents, Hooks, and integrated workflows. Each example includes the complete implementation with explanations of how it works.

For conceptual understanding of these features, see:
- Skills system overview: [Skills System](#5.1)
- Subagents overview: [Subagents](#5.2)
- Hooks system overview: [Hooks System](#6.2)
- Complete workflow integration: [Complete Workflow Integration](#10.4)

---

## Example Skills Overview

Skills are autonomous capabilities that Claude invokes based on context. The repository includes three production-ready example skills that demonstrate different use cases.

### Skill Discovery and Invocation Pattern

```mermaid
graph TB
    UserRequest["User: 'Review this code'"]
    ClaudeAnalysis["Claude analyzes request"]
    SkillScan["Scan ~/.claude/skills/<br/>.claude/skills/"]
    LoadMetadata["Load YAML frontmatter<br/>name + description"]
    MatchCheck["Match description keywords<br/>to user request?"]
    LoadSkill["Load SKILL.md content"]
    ExecuteSkill["Execute skill instructions"]
    ReturnResults["Return results to user"]
    
    UserRequest --> ClaudeAnalysis
    ClaudeAnalysis --> SkillScan
    SkillScan --> LoadMetadata
    LoadMetadata --> MatchCheck
    MatchCheck -->|"Matches: 'review', 'code quality'"| LoadSkill
    MatchCheck -->|"No match"| SkillScan
    LoadSkill --> ExecuteSkill
    ExecuteSkill --> ReturnResults
```

**Sources:** [03-skills/README.md:40-56]()

---

## Code Review Specialist Skill

A comprehensive code review skill that analyzes security, performance, quality, and maintainability.

### Implementation Structure

```
~/.claude/skills/code-review/
├── SKILL.md                      # Main skill definition
├── scripts/
│   ├── analyze-metrics.py       # Code metrics analyzer
│   └── compare-complexity.py    # Complexity comparison tool
└── templates/
    ├── review-checklist.md      # Review checklist
    └── finding-template.md      # Issue documentation template
```

### Skill Configuration

The skill is defined in [03-skills/code-review/SKILL.md:1-70]() with YAML frontmatter:

```yaml
---
name: code-review-specialist
description: Comprehensive code review with security, performance, and quality analysis. Use when users ask to review code, analyze code quality, evaluate pull requests, or mention code review, security analysis, or performance optimization.
---
```

**Key trigger words**: "review code", "code quality", "pull requests", "security analysis", "performance optimization"

### Analysis Categories

The skill performs four types of analysis as defined in [03-skills/code-review/SKILL.md:10-37]():

| Category | Focus Areas | Output |
|----------|-------------|--------|
| **Security** | Authentication/authorization, data exposure, injection vulnerabilities | Severity-rated findings |
| **Performance** | Algorithm efficiency (Big O), memory optimization, caching | Complexity analysis |
| **Code Quality** | SOLID principles, design patterns, naming conventions | Refactoring suggestions |
| **Maintainability** | Readability, function size (<50 lines), cyclomatic complexity | Improvement recommendations |

### Supporting Scripts

#### Metrics Analyzer

[03-skills/README.md:261-297]() provides a Python script that calculates:
- Function count
- Class count
- Average line length
- Complexity score (based on control flow keywords)

#### Complexity Comparator

[03-skills/README.md:299-461]() implements a sophisticated complexity analyzer with three metrics:

| Metric | Purpose | Threshold |
|--------|---------|-----------|
| **Cyclomatic Complexity** | Count decision points (if/for/while) | Lower is better |
| **Cognitive Complexity** | Measure understanding difficulty with nesting depth | Lower is better |
| **Maintainability Index** | Overall maintainability (0-100 scale) | >85 excellent, >65 good, >50 fair |

### Review Output Format

The skill follows a standardized template from [03-skills/code-review/SKILL.md:38-66]():

```markdown
### Summary
- Overall quality assessment (1-5)
- Key findings count
- Recommended priority areas

### Critical Issues (if any)
- **Issue**: Clear description
- **Location**: File and line number
- **Impact**: Why this matters
- **Severity**: Critical/High/Medium
- **Fix**: Code example
```

### Usage Example Flow

```mermaid
sequenceDiagram
    participant User
    participant Claude
    participant Skill as code-review-specialist
    participant Scripts as analyze-metrics.py<br/>compare-complexity.py
    
    User->>Claude: "Review this React component"
    Claude->>Skill: Load SKILL.md
    Skill->>Claude: Instructions + checklist
    Claude->>Scripts: Run metrics analysis
    Scripts-->>Claude: Complexity metrics
    Claude->>Claude: Apply review template
    Claude-->>User: Structured findings:<br/>- Security issues<br/>- Performance problems<br/>- Quality recommendations
```

**Sources:** [03-skills/code-review/SKILL.md:1-70](), [03-skills/README.md:175-677]()

---

## Brand Voice Consistency Skill

A skill that ensures all communications match brand voice and tone guidelines.

### Skill Definition

Located at [03-skills/brand-voice/SKILL.md:1-73](), this skill enforces brand consistency across marketing copy, customer communications, and public-facing content.

### Brand Guidelines Structure

```mermaid
graph TB
    BrandVoice["Brand Voice Skill"]
    Mission["Mission:<br/>'Help teams automate<br/>development with AI'"]
    Values["Values:<br/>Simplicity, Reliability,<br/>Empowerment"]
    Tone["Tone:<br/>Friendly but professional<br/>Clear and concise"]
    Vocabulary["Vocabulary Rules:<br/>✅ Preferred terms<br/>❌ Avoid terms"]
    Templates["Templates:<br/>Email, Social, Blog"]
    
    BrandVoice --> Mission
    BrandVoice --> Values
    BrandVoice --> Tone
    BrandVoice --> Vocabulary
    BrandVoice --> Templates
```

### Voice Guidelines

From [03-skills/brand-voice/SKILL.md:27-44]():

| Guideline Type | Do ✅ | Don't ❌ |
|---------------|-------|----------|
| **Addressing** | Use "you" | Use "we believe" |
| **Voice** | Active voice | Passive constructions |
| **Clarity** | Sentences under 20 words | Walls of text |
| **Technical** | Explain concepts simply | Assume technical knowledge |

### Vocabulary Control

The skill enforces specific terminology from [03-skills/brand-voice/SKILL.md:46-60]():

**Preferred Terms:**
- "Claude" (not "the Claude AI")
- "Code generation" (not "auto-coding")
- "Agent" (not "bot")
- "Streamline" (not "revolutionize")
- "Integrate" (not "synergize")

**Avoided Terms:**
- "Cutting-edge" (overused)
- "Game-changer" (vague)
- "Leverage" (corporate-speak)
- "Utilize" (use "use" instead)

### Template System

The skill includes templates at [03-skills/README.md:770-811]() for different content types:

```
.claude/skills/brand-voice/templates/
├── email-template.txt        # Email structure
├── social-post-template.txt  # Social media format
└── blog-post-template.md     # Blog post layout
```

### Example Comparison

From [03-skills/brand-voice/SKILL.md:62-72]():

**Good Example:**
> "Claude automates your code review process. Instead of manually checking each PR, Claude reviews security, performance, and quality—saving your team hours every week."

**Bad Example:**
> "Claude leverages cutting-edge AI to provide comprehensive software development solutions."

**Why the difference matters**: The good example provides clear value, specific benefits, and is action-oriented. The bad example uses vague corporate jargon without specific value.

**Sources:** [03-skills/brand-voice/SKILL.md:1-73](), [03-skills/README.md:679-812]()

---

## API Documentation Generator Skill

A skill that generates comprehensive API documentation from source code.

### Skill Configuration

Defined in [03-skills/doc-generator/SKILL.md:1-77]() with focus on OpenAPI specs and endpoint documentation.

### Documentation Types Generated

From [03-skills/doc-generator/SKILL.md:8-16]():
- OpenAPI/Swagger specifications
- API endpoint documentation
- SDK usage examples
- Integration guides
- Error code references
- Authentication guides

### Endpoint Documentation Template

The skill follows a standardized structure from [03-skills/doc-generator/SKILL.md:19-76]():

```markdown
## GET /api/v1/users/:id

### Description
Brief explanation of what this endpoint does

### Parameters
| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | string | Yes | User ID |

### Response
**200 Success**
{
  "id": "usr_123",
  "name": "John Doe",
  "email": "john@example.com"
}

### Examples
**cURL**, **JavaScript**, **Python** examples included
```

### Code Extraction Script

The skill includes a Python AST-based extractor at [03-skills/README.md:887-942]():

```mermaid
graph LR
    SourceCode["Python source code"]
    ASTParser["ast.parse()"]
    NodeVisitor["APIDocExtractor<br/>visit_FunctionDef()"]
    ExtractData["Extract:<br/>- name<br/>- docstring<br/>- params<br/>- return type"]
    GenerateMD["generate_markdown_docs()"]
    OutputDocs["API Documentation<br/>Markdown"]
    
    SourceCode --> ASTParser
    ASTParser --> NodeVisitor
    NodeVisitor --> ExtractData
    ExtractData --> GenerateMD
    GenerateMD --> OutputDocs
```

**Key extraction logic** from [03-skills/README.md:900-917]():
- Visits `FunctionDef` nodes for functions starting with `get_` or `post_`
- Extracts docstrings using `ast.get_docstring()`
- Captures parameter names from `node.args.args`
- Extracts return type from function annotations

**Sources:** [03-skills/doc-generator/SKILL.md:1-77](), [03-skills/README.md:814-942]()

---

## Example Subagents Overview

Subagents are specialized AI assistants with isolated contexts. The repository includes seven production-ready subagents demonstrating different specializations and tool access patterns.

### Subagent Architecture Pattern

```mermaid
graph TB
    MainAgent["Main Agent<br/>(50k token context)"]
    DelegationLogic["Delegation Logic:<br/>Match task to<br/>subagent description"]
    
    CodeReviewer["code-reviewer<br/>Tools: Read, Grep, Glob, Bash"]
    TestEngineer["test-engineer<br/>Tools: Read, Write, Bash, Grep"]
    DocWriter["documentation-writer<br/>Tools: Read, Write, Grep"]
    SecureReviewer["secure-reviewer<br/>Tools: Read, Grep (only)"]
    Implementation["implementation-agent<br/>Tools: All tools"]
    Debugger["debugger<br/>Tools: Read, Edit, Bash, Grep, Glob"]
    DataScientist["data-scientist<br/>Tools: Bash, Read, Write"]
    
    IsolatedContext1["Isolated Context<br/>20k tokens"]
    IsolatedContext2["Isolated Context<br/>20k tokens"]
    IsolatedContext3["Isolated Context<br/>20k tokens"]
    
    MainAgent --> DelegationLogic
    DelegationLogic --> CodeReviewer
    DelegationLogic --> TestEngineer
    DelegationLogic --> DocWriter
    DelegationLogic --> SecureReviewer
    DelegationLogic --> Implementation
    DelegationLogic --> Debugger
    DelegationLogic --> DataScientist
    
    CodeReviewer --> IsolatedContext1
    TestEngineer --> IsolatedContext2
    SecureReviewer --> IsolatedContext3
    
    IsolatedContext1 -->|"Results only"| MainAgent
    IsolatedContext2 -->|"Results only"| MainAgent
    IsolatedContext3 -->|"Results only"| MainAgent
```

**Sources:** [04-subagents/README.md:289-369]()

---

## Code Reviewer Subagent

A security and quality-focused code review subagent with read-only tool access.

### Configuration

From [04-subagents/code-reviewer.md:1-7]():

```yaml
---
name: code-reviewer
description: Expert code review specialist. Use PROACTIVELY after writing or modifying code to ensure quality, security, and maintainability.
tools: Read, Grep, Glob, Bash
model: inherit
---
```

**Tool restrictions**: Read-only operations prevent accidental code modification during reviews.

### Review Workflow

The subagent follows a structured process from [04-subagents/code-reviewer.md:10-16]():

```mermaid
sequenceDiagram
    participant Main as Main Agent
    participant CR as code-reviewer
    participant Git as git diff
    participant Files as File System
    
    Main->>CR: Delegate review task
    CR->>Git: Run git diff
    Git-->>CR: Recent changes
    CR->>Files: Read modified files
    Files-->>CR: File contents
    CR->>CR: Apply review checklist
    CR-->>Main: Structured findings
```

### Review Priorities

From [04-subagents/code-reviewer.md:18-24](), the subagent evaluates in this order:

1. **Security Issues** - Authentication, authorization, data exposure
2. **Performance Problems** - O(n²) operations, memory leaks, inefficient queries
3. **Code Quality** - Readability, naming, documentation
4. **Test Coverage** - Missing tests, edge cases
5. **Design Patterns** - SOLID principles, architecture

### Output Format

Each issue follows the structure from [04-subagents/code-reviewer.md:38-45]():

```markdown
### Issue: N+1 Query Problem
- **Severity**: High
- **Category**: Performance
- **Location**: src/user-service.ts:45
- **Issue**: Loop executes database query in each iteration
- **Fix**: Use JOIN or batch query
- **Impact**: Response time increases linearly with data size
```

**Sources:** [04-subagents/code-reviewer.md:1-62](), [04-subagents/README.md:443-456]()

---

## Test Engineer Subagent

A test automation specialist that writes comprehensive test suites.

### Configuration

From [04-subagents/test-engineer.md:1-6]():

```yaml
---
name: test-engineer
description: Test automation expert for writing comprehensive tests. Use PROACTIVELY when new features are implemented or code is modified.
tools: Read, Write, Bash, Grep
model: inherit
---
```

**Tool access**: Write access allows creating test files; Bash access enables running tests.

### Testing Strategy

The subagent implements a five-layer approach from [04-subagents/test-engineer.md:19-25]():

| Test Type | Purpose | Example |
|-----------|---------|---------|
| **Unit Tests** | Individual functions/methods in isolation | Single function with mocks |
| **Integration Tests** | Component interactions | API + database |
| **End-to-End Tests** | Complete workflows | User signup flow |
| **Edge Cases** | Boundary conditions | Null values, empty arrays |
| **Error Scenarios** | Failure handling | Network errors, invalid input |

### Coverage Requirements

From [04-subagents/test-engineer.md:35-39]():
- Minimum 80% code coverage overall
- 100% coverage for critical paths (authentication, payments, data handling)
- Reports missing coverage areas

### Test Structure Template

From [04-subagents/test-engineer.md:50-74]():

```javascript
describe('Feature: User Authentication', () => {
  beforeEach(() => {
    // Setup
  });

  afterEach(() => {
    // Cleanup
  });

  it('should authenticate valid credentials', async () => {
    // Arrange
    // Act
    // Assert
  });

  it('should reject invalid credentials', async () => {
    // Test error case
  });

  it('should handle edge case: empty password', async () => {
    // Test edge case
  });
});
```

**Sources:** [04-subagents/test-engineer.md:1-75](), [04-subagents/README.md:459-472]()

---

## Secure Reviewer Subagent

A security-focused subagent with minimal permissions for safe audits.

### Configuration

From [04-subagents/secure-reviewer.md:1-6]():

```yaml
---
name: secure-reviewer
description: Security-focused code review specialist with minimal permissions. Read-only access ensures safe security audits.
tools: Read, Grep
model: inherit
---
```

**Tool restriction rationale**: By design, the subagent cannot execute code, modify files, or run tests, ensuring it cannot accidentally break anything during security audits [04-subagents/secure-reviewer.md:12-19]().

### Security Focus Areas

From [04-subagents/secure-reviewer.md:22-49]():

```mermaid
graph TB
    SecureReviewer["secure-reviewer"]
    Auth["Authentication Issues:<br/>- Weak password policies<br/>- Missing MFA<br/>- Session management"]
    Authz["Authorization Issues:<br/>- Broken access control<br/>- Privilege escalation<br/>- Missing role checks"]
    DataExp["Data Exposure:<br/>- Sensitive logs<br/>- Unencrypted storage<br/>- API key exposure"]
    Injection["Injection Vulnerabilities:<br/>- SQL injection<br/>- Command injection<br/>- XSS"]
    Config["Configuration Issues:<br/>- Debug mode in prod<br/>- Default credentials<br/>- Insecure defaults"]
    
    SecureReviewer --> Auth
    SecureReviewer --> Authz
    SecureReviewer --> DataExp
    SecureReviewer --> Injection
    SecureReviewer --> Config
```

### Search Patterns

The subagent uses grep patterns from [04-subagents/secure-reviewer.md:53-65]():

```bash
# Hardcoded secrets
grep -r "password\s*=" --include="*.js" --include="*.ts"
grep -r "api_key\s*=" --include="*.py"

# SQL injection risks
grep -r "query.*\$" --include="*.js"
grep -r "execute.*%" --include="*.py"

# Command injection risks
grep -r "exec(" --include="*.js"
grep -r "os.system" --include="*.py"
```

### Vulnerability Output Format

From [04-subagents/secure-reviewer.md:69-76]():

```markdown
- **Severity**: Critical / High / Medium / Low
- **Type**: OWASP category
- **Location**: File path and line number
- **Description**: What the vulnerability is
- **Risk**: Potential impact if exploited
- **Remediation**: How to fix it
```

**Sources:** [04-subagents/secure-reviewer.md:1-76](), [04-subagents/README.md:491-504]()

---

## Documentation Writer Subagent

A technical documentation specialist for API docs, user guides, and architecture documentation.

### Configuration

From [04-subagents/documentation-writer.md:1-6]():

```yaml
---
name: documentation-writer
description: Technical documentation specialist for API docs, user guides, and architecture documentation.
tools: Read, Write, Grep
model: inherit
---
```

### Documentation Process

From [04-subagents/documentation-writer.md:12-16]():

```mermaid
graph LR
    Analyze["1. Analyze code/<br/>feature"]
    Identify["2. Identify<br/>target audience"]
    Create["3. Create docs<br/>following conventions"]
    Verify["4. Verify accuracy<br/>against code"]
    
    Analyze --> Identify
    Identify --> Create
    Create --> Verify
```

### Documentation Types

From [04-subagents/documentation-writer.md:18-25]() and [04-subagents/documentation-writer.md:36-52]():

| Type | Sections Included |
|------|-------------------|
| **API Documentation** | Description, Parameters (with types), Returns (with types), Throws, Examples (curl/JS/Python), Related endpoints |
| **User Guides** | Overview, Prerequisites, Step-by-step instructions, Expected outcomes, Troubleshooting, Related topics |

### Standards Enforced

From [04-subagents/documentation-writer.md:27-33]():
1. **Clarity** - Use simple, clear language
2. **Examples** - Include practical code examples
3. **Completeness** - Cover all parameters and returns
4. **Structure** - Use consistent formatting
5. **Accuracy** - Verify against actual code

### API Documentation Example

From [04-subagents/documentation-writer.md:64-98](), the subagent generates:

```markdown
## GET /api/users/:id

Retrieves a user by their unique identifier.

### Parameters
| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | string | Yes | The user's unique identifier |

### Response
```json
{
  "id": "abc123",
  "name": "John Doe",
  "email": "john@example.com"
}
```

### Errors
| Code | Description |
|------|-------------|
| 404 | User not found |
| 401 | Unauthorized |
```

**Sources:** [04-subagents/documentation-writer.md:1-99](), [04-subagents/README.md:475-488]()

---

## Implementation Agent Subagent

A full-stack implementation specialist with complete tool access for feature development.

### Configuration

From [04-subagents/implementation-agent.md:1-6]():

```yaml
---
name: implementation-agent
description: Full-stack implementation specialist for feature development. Has complete tool access for end-to-end implementation.
tools: Read, Write, Edit, Bash, Grep, Glob
model: inherit
---
```

**Complete capabilities**: All tools available for end-to-end feature implementation [04-subagents/implementation-agent.md:12-19]().

### Implementation Process

From [04-subagents/implementation-agent.md:23-29]():

```mermaid
graph LR
    Understand["1. Understand<br/>requirements"]
    Analyze["2. Analyze<br/>patterns"]
    Plan["3. Plan<br/>approach"]
    Implement["4. Implement<br/>incrementally"]
    Test["5. Test as<br/>you go"]
    Refactor["6. Clean up<br/>and refactor"]
    
    Understand --> Analyze --> Plan --> Implement --> Test --> Refactor
```

### Quality Guidelines

From [04-subagents/implementation-agent.md:31-60]():

| Category | Guidelines |
|----------|-----------|
| **Code Quality** | Follow existing conventions, self-documenting code, small focused functions, meaningful names |
| **File Organization** | Follow project structure, group related functionality, follow naming conventions |
| **Error Handling** | Handle all error cases, meaningful error messages, appropriate logging, graceful failure |
| **Testing** | Write tests for new functionality, ensure existing tests pass, cover edge cases |

### Completion Checklist

From [04-subagents/implementation-agent.md:72-79]():

```markdown
Before marking complete:
- [ ] Code follows project conventions
- [ ] All tests pass
- [ ] Build succeeds
- [ ] No linting errors
- [ ] Edge cases handled
- [ ] Error handling implemented
```

**Sources:** [04-subagents/implementation-agent.md:1-79](), [04-subagents/README.md:507-520]()

---

## Debugger Subagent

A debugging specialist for investigating errors, test failures, and unexpected behavior.

### Configuration

From [04-subagents/README.md:523-536]():

```yaml
---
name: debugger
description: Debugging specialist for errors, test failures, and unexpected behavior
tools: Read, Edit, Bash, Grep, Glob
model: inherit
---
```

**Specialization**:
- Root cause analysis
- Error investigation
- Test failure resolution
- Minimal fix implementation

### Use Cases

| Scenario | Debugger Approach |
|----------|-------------------|
| **Runtime Errors** | Analyze stack traces, check error logs, identify root cause |
| **Test Failures** | Run failing tests, analyze assertions, fix minimal scope |
| **Unexpected Behavior** | Compare expected vs actual, trace execution flow, isolate issue |

**Sources:** [04-subagents/README.md:523-536]()

---

## Data Scientist Subagent

A data analysis expert for SQL queries and data insights.

### Configuration

From [04-subagents/README.md:538-551]():

```yaml
---
name: data-scientist
description: Data analysis expert for SQL queries and data insights
tools: Bash, Read, Write
model: inherit
---
```

**Specialization**:
- SQL query optimization
- BigQuery operations
- Data analysis and visualization
- Statistical insights

**Sources:** [04-subagents/README.md:538-551]()

---

## Example Hooks Overview

Hooks are automated scripts that execute in response to specific events during Claude Code sessions. They receive JSON input via stdin and communicate results via exit codes and JSON stdout output.

### Hook Event Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant Claude
    participant PreHook as PreToolUse Hook<br/>(validate-bash.py)
    participant Tool as Bash Tool
    participant PostHook as PostToolUse Hook<br/>(security-scan.py)
    
    User->>Claude: "Run npm install"
    Claude->>Claude: Create tool parameters
    Claude->>PreHook: JSON via stdin
    PreHook->>PreHook: Validate command
    PreHook-->>Claude: Exit 0 (allow)
    Claude->>Tool: Execute bash command
    Tool-->>Claude: Command output
    Claude->>PostHook: JSON via stdin
    PostHook->>PostHook: Scan for issues
    PostHook-->>Claude: Exit 0 + additionalContext
    Claude-->>User: Result + security feedback
```

**Sources:** [06-hooks/README.md:5-15](), [06-hooks/README.md:206-253]()

---

## Context Tracker Hook

A sophisticated hook that tracks token consumption per request using paired event hooks.

### Hook Architecture

```mermaid
graph TB
    UPS["UserPromptSubmit Event"]
    Stop["Stop Event"]
    StateFile["Temp State File<br/>claude-context-{session_id}.json"]
    Transcript["Transcript File<br/>transcript.jsonl"]
    
    UPS -->|"1. Read transcript"| Transcript
    UPS -->|"2. Count tokens (pre)"| StateFile
    Transcript -->|"3. Parse messages"| UPS
    
    Stop -->|"4. Read transcript"| Transcript
    Stop -->|"5. Count tokens (post)"| StateFile
    StateFile -->|"6. Load pre-count"| Stop
    Stop -->|"7. Calculate delta"| Stop
    Stop -->|"8. Report to stderr"| User["User sees usage"]
```

### Implementation Details

The hook is implemented in [06-hooks/context-tracker.py:1-127]() with two versions:

| Version | Accuracy | Dependencies | Performance |
|---------|----------|--------------|-------------|
| **character-based** (context-tracker.py) | ~80-90% | None | <1ms |
| **tiktoken** (context-tracker-tiktoken.py) | ~90-95% | `pip install tiktoken` | <10ms |

### Token Counting Logic

From [06-hooks/context-tracker.py:30-38]():

```python
def count_tokens_estimate(text: str) -> int:
    """
    Estimate token count using character-based approximation.
    Uses ~4 characters per token ratio.
    """
    return len(text) // 4
```

### State Management

The hook uses session-isolated state files from [06-hooks/context-tracker.py:25-27]():

```python
def get_state_file(session_id: str) -> str:
    """Get temp file path isolated by session."""
    return os.path.join(tempfile.gettempdir(), f"claude-context-{session_id}.json")
```

### Hook Pairing Pattern

From [06-hooks/README.md:485-647](), the hook demonstrates the paired-hook pattern:

1. **UserPromptSubmit** (pre-message): Saves current token count before request
2. **Stop** (post-response): Calculates delta and reports usage
3. Each session is isolated via `session_id` in the temp filename

### Configuration

From [06-hooks/README.md:622-646]():

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/context-tracker.py\""
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/context-tracker.py\""
          }
        ]
      }
    ]
  }
}
```

### Output Format

From [06-hooks/context-tracker.py:102-110]():

```
Context (estimated): ~45,230 tokens (35.3% used, ~82,770 remaining)
This request: ~3,420 tokens
```

**Sources:** [06-hooks/context-tracker.py:1-127](), [06-hooks/context-tracker-tiktoken.py:1-150](), [06-hooks/README.md:485-662]()

---

## Bash Command Validator Hook

A PreToolUse hook that validates bash commands before execution to prevent dangerous operations.

### Implementation

From [06-hooks/README.md:298-330]():

```python
#!/usr/bin/env python3
import json
import sys
import re

BLOCKED_PATTERNS = [
    (r"\brm\s+-rf\s+/", "Blocking dangerous rm -rf / command"),
    (r"\bsudo\s+rm", "Blocking sudo rm command"),
]

def main():
    input_data = json.load(sys.stdin)
    
    tool_name = input_data.get("tool_name", "")
    if tool_name != "Bash":
        sys.exit(0)
    
    command = input_data.get("tool_input", {}).get("command", "")
    
    for pattern, message in BLOCKED_PATTERNS:
        if re.search(pattern, command):
            print(message, file=sys.stderr)
            sys.exit(2)  # Exit 2 = blocking error
    
    sys.exit(0)
```

### Hook Behavior

```mermaid
graph LR
    BashTool["Bash Tool Invoked"]
    Hook["validate-bash.py"]
    Check["Regex Pattern Check"]
    Block["Exit 2:<br/>Block execution"]
    Allow["Exit 0:<br/>Allow execution"]
    
    BashTool -->|"JSON via stdin"| Hook
    Hook --> Check
    Check -->|"Matches rm -rf /<br/>or sudo rm"| Block
    Check -->|"No match"| Allow
```

### Configuration

From [06-hooks/README.md:333-349]():

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/validate-bash.py\""
          }
        ]
      }
    ]
  }
}
```

**Key feature**: Exit code 2 triggers blocking behavior, displaying the stderr message to Claude [06-hooks/README.md:230-234]().

**Sources:** [06-hooks/README.md:298-349]()

---

## Security Scanner Hook

A PostToolUse hook that scans for hardcoded secrets after file modifications.

### Implementation

From [06-hooks/README.md:351-395]():

```python
#!/usr/bin/env python3
import json
import sys
import re

SECRET_PATTERNS = [
    (r"password\s*=\s*['\"][^'\"]+['\"]", "Potential hardcoded password"),
    (r"api[_-]?key\s*=\s*['\"][^'\"]+['\"]", "Potential hardcoded API key"),
]

def main():
    input_data = json.load(sys.stdin)
    
    tool_name = input_data.get("tool_name", "")
    if tool_name not in ["Write", "Edit"]:
        sys.exit(0)
    
    tool_input = input_data.get("tool_input", {})
    content = tool_input.get("content", "") or tool_input.get("new_string", "")
    file_path = tool_input.get("file_path", "")
    
    warnings = []
    for pattern, message in SECRET_PATTERNS:
        if re.search(pattern, content, re.IGNORECASE):
            warnings.append(message)
    
    if warnings:
        output = {
            "hookSpecificOutput": {
                "hookEventName": "PostToolUse",
                "additionalContext": f"Security warnings for {file_path}: " + "; ".join(warnings)
            }
        }
        print(json.dumps(output))
    
    sys.exit(0)
```

### Security Scanning Flow

```mermaid
graph TB
    WriteEdit["Write/Edit Tool<br/>Completes"]
    Hook["security-scan.py"]
    Extract["Extract file content"]
    Scan["Regex scan for secrets:<br/>- password=<br/>- api_key="]
    Found["Secrets found?"]
    AddContext["additionalContext:<br/>Security warnings"]
    Silent["Exit 0:<br/>No output"]
    
    WriteEdit --> Hook
    Hook --> Extract
    Extract --> Scan
    Scan --> Found
    Found -->|"Yes"| AddContext
    Found -->|"No"| Silent
    AddContext -->|"Claude sees warning"| Claude["Claude Context"]
```

### Output Control

From [06-hooks/README.md:383-390](), the hook uses `additionalContext` to provide feedback to Claude without blocking the operation:

```json
{
  "hookSpecificOutput": {
    "hookEventName": "PostToolUse",
    "additionalContext": "Security warnings for config.js: Potential hardcoded API key"
  }
}
```

**Sources:** [06-hooks/README.md:351-395]()

---

## Code Formatter Hook

A PostToolUse hook that automatically formats code after file modifications.

### Implementation

From [06-hooks/README.md:398-427]():

```bash
#!/bin/bash

# Read JSON from stdin
INPUT=$(cat)
TOOL_NAME=$(echo "$INPUT" | python3 -c "import sys, json; print(json.load(sys.stdin).get('tool_name', ''))")
FILE_PATH=$(echo "$INPUT" | python3 -c "import sys, json; print(json.load(sys.stdin).get('tool_input', {}).get('file_path', ''))")

if [ "$TOOL_NAME" != "Write" ] && [ "$TOOL_NAME" != "Edit" ]; then
    exit 0
fi

# Format based on file extension
case "$FILE_PATH" in
    *.js|*.jsx|*.ts|*.tsx|*.json)
        command -v prettier &>/dev/null && prettier --write "$FILE_PATH" 2>/dev/null
        ;;
    *.py)
        command -v black &>/dev/null && black "$FILE_PATH" 2>/dev/null
        ;;
    *.go)
        command -v gofmt &>/dev/null && gofmt -w "$FILE_PATH" 2>/dev/null
        ;;
esac

exit 0
```

### Formatting Logic

```mermaid
graph TB
    WriteEdit["Write/Edit Tool"]
    Hook["format-code.sh"]
    CheckTool["Tool = Write/Edit?"]
    GetExtension["Extract file extension"]
    FormatJS["prettier --write"]
    FormatPy["black"]
    FormatGo["gofmt -w"]
    Skip["Exit 0"]
    
    WriteEdit --> Hook
    Hook --> CheckTool
    CheckTool -->|"No"| Skip
    CheckTool -->|"Yes"| GetExtension
    GetExtension -->|".js/.ts/.json"| FormatJS
    GetExtension -->|".py"| FormatPy
    GetExtension -->|".go"| FormatGo
    FormatJS --> Skip
    FormatPy --> Skip
    FormatGo --> Skip
```

### Extension-to-Formatter Mapping

| File Extension | Formatter | Command |
|---------------|-----------|---------|
| `.js`, `.jsx`, `.ts`, `.tsx`, `.json` | prettier | `prettier --write` |
| `.py` | black | `black` |
| `.go` | gofmt | `gofmt -w` |

### Silent Execution

The hook uses `command -v` to check if formatters are installed, failing silently if not available [06-hooks/README.md:416-424](). This ensures the hook doesn't block Claude's workflow when formatters aren't installed.

**Sources:** [06-hooks/README.md:398-427]()

---

## Complete Multi-Hook Configuration

A production-ready configuration combining multiple hooks for a comprehensive development workflow.

### Configuration Structure

From [06-hooks/README.md:731-798]():

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/validate-bash.py\"",
            "timeout": 10
          }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [
          {
            "type": "command",
            "command": "\"$CLAUDE_PROJECT_DIR/.claude/hooks/format-code.sh\"",
            "timeout": 30
          },
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/security-scan.py\"",
            "timeout": 10
          }
        ]
      }
    ],
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/validate-prompt.py\""
          }
        ]
      }
    ],
    "SessionStart": [
      {
        "matcher": "startup",
        "hooks": [
          {
            "type": "command",
            "command": "\"$CLAUDE_PROJECT_DIR/.claude/hooks/session-init.sh\""
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          {
            "type": "prompt",
            "prompt": "Verify all tasks are complete before stopping.",
            "timeout": 30
          }
        ]
      }
    ]
  }
}
```

### Hook Execution Pipeline

```mermaid
graph TB
    SessionStart["SessionStart:<br/>session-init.sh"]
    UserPrompt["UserPromptSubmit:<br/>validate-prompt.py"]
    PreTool["PreToolUse:<br/>validate-bash.py"]
    ToolExec["Tool Execution"]
    PostTool["PostToolUse:<br/>1. format-code.sh<br/>2. security-scan.py"]
    StopHook["Stop:<br/>prompt-based completion check"]
    
    SessionStart -->|"Initialize environment"| UserPrompt
    UserPrompt -->|"Validate user input"| PreTool
    PreTool -->|"Validate tool params"| ToolExec
    ToolExec --> PostTool
    PostTool -->|"Format + scan"| StopHook
```

### Hook Execution Characteristics

From [06-hooks/README.md:801-808]():

| Aspect | Behavior |
|--------|----------|
| **Timeout** | 60 seconds default, configurable per command |
| **Parallelization** | All matching hooks run in parallel |
| **Deduplication** | Identical hook commands deduplicated |
| **Environment** | Runs in current directory with Claude Code's environment |

**Sources:** [06-hooks/README.md:731-808]()

---

## Integration Pattern: PR Review Workflow

A complete workflow demonstrating how Skills, Subagents, and Hooks work together for automated pull request reviews.

### Workflow Architecture

```mermaid
graph TB
    PR["Pull Request Created"]
    SessionStart["SessionStart Hook:<br/>Load PR context"]
    UserRequest["User: 'Review this PR'"]
    
    CodeReviewSkill["code-review-specialist<br/>Skill"]
    CodeReviewAgent["code-reviewer<br/>Subagent"]
    TestAgent["test-engineer<br/>Subagent"]
    
    PreToolHook["PreToolUse Hook:<br/>validate-bash.py"]
    PostToolHook["PostToolUse Hook:<br/>security-scan.py"]
    
    Results["Synthesize Results"]
    StopHook["Stop Hook:<br/>Verify completeness"]
    Output["PR Review Report"]
    
    PR --> SessionStart
    SessionStart --> UserRequest
    UserRequest --> CodeReviewSkill
    CodeReviewSkill -->|"Matches: 'review', 'code'"| CodeReviewAgent
    UserRequest --> TestAgent
    
    CodeReviewAgent -->|"Read files"| PreToolHook
    TestAgent -->|"Run tests"| PreToolHook
    
    PreToolHook --> PostToolHook
    PostToolHook --> Results
    
    Results --> StopHook
    StopHook --> Output
```

### Workflow Steps

1. **SessionStart Hook** - Loads PR metadata and sets environment variables
2. **User Request** - "Review this PR for security and test coverage"
3. **Skill Activation** - `code-review-specialist` skill matches request keywords
4. **Subagent Delegation**:
   - `code-reviewer` subagent analyzes security and quality
   - `test-engineer` subagent checks test coverage
5. **Hook Execution**:
   - PreToolUse hooks validate bash commands
   - PostToolUse hooks scan for security issues
6. **Result Synthesis** - Main agent combines findings
7. **Stop Hook** - Verifies all review aspects are complete

### Configuration Files

```
.claude/
├── skills/
│   └── code-review/
│       └── SKILL.md                    # Skill definition
├── agents/
│   ├── code-reviewer.md                # Security/quality subagent
│   └── test-engineer.md                # Test coverage subagent
├── hooks/
│   ├── validate-bash.py                # Command validation
│   └── security-scan.py                # Secret detection
└── settings.json                       # Hook configuration
```

### Example Output

```markdown
## PR Review Report

### Code Quality (code-reviewer subagent)
**Overall Score**: 4/5

#### Security Issues (1)
- **Severity**: High
- **Location**: auth.ts:45
- **Issue**: API key in source code
- **Fix**: Move to environment variable

### Test Coverage (test-engineer subagent)
**Current Coverage**: 78%
**Target Coverage**: 80%

#### Missing Tests
- auth.ts: No tests for password reset flow
- api.ts: Edge cases not covered

### Recommendations
1. Fix security issue (blocking)
2. Add missing tests (high priority)
3. Refactor long functions (nice to have)
```

**Sources:** [03-skills/README.md:1-260](), [04-subagents/README.md:289-369](), [06-hooks/README.md:1-253]()

---

## Integration Pattern: CI/CD Automation

A workflow showing how to use Hooks and Subagents in continuous integration pipelines.

### CI/CD Hook Configuration

```mermaid
graph LR
    GitPush["git push"]
    CI["CI/CD Pipeline"]
    SessionStart["SessionStart:<br/>Load project config"]
    PreCommit["PreToolUse:<br/>Validate changes"]
    Build["Build & Test"]
    PostBuild["PostToolUse:<br/>Verify artifacts"]
    Deploy["Deploy"]
    
    GitPush --> CI
    CI --> SessionStart
    SessionStart --> PreCommit
    PreCommit --> Build
    Build --> PostBuild
    PostBuild --> Deploy
```

### Headless Mode Integration

From documentation, Claude Code supports headless execution for CI/CD environments:

```bash
# CI/CD script
claude --headless \
  --task "Run full test suite and report coverage" \
  --agents '{
    "ci-validator": {
      "description": "Validates CI/CD pipeline requirements",
      "prompt": "Ensure all tests pass, coverage >80%, no security issues",
      "tools": ["Read", "Bash", "Grep"]
    }
  }'
```

### Hook Chain for CI/CD

| Hook Event | Purpose | Script |
|------------|---------|--------|
| **SessionStart** | Initialize CI environment | `ci-init.sh` |
| **PreToolUse (Bash)** | Validate test commands | `validate-test-cmd.py` |
| **PostToolUse (Write)** | Verify no test files modified | `protect-tests.py` |
| **Stop** | Ensure all tasks complete | Prompt-based verification |

### Pre-Commit Hook Integration

From [06-hooks/README.md:1-15](), hooks can integrate with git pre-commit workflows:

```bash
# .git/hooks/pre-commit
#!/bin/bash
# Trigger Claude Code hooks on pre-commit

claude --headless --task "Validate commit" \
  --settings .claude/settings.json
```

**Sources:** [06-hooks/README.md:1-850]()

---

## Integration Pattern: Multi-Agent Collaboration

An advanced pattern showing multiple subagents working together on complex tasks.

### Agent Coordination Flow

```mermaid
sequenceDiagram
    participant User
    participant Main as Main Agent
    participant Impl as implementation-agent
    participant Test as test-engineer
    participant Doc as documentation-writer
    participant Review as code-reviewer
    
    User->>Main: "Build new payment feature"
    Main->>Impl: Delegate implementation
    Impl->>Impl: Write payment logic
    Impl-->>Main: Implementation complete
    
    Main->>Test: Delegate test creation
    Test->>Test: Write unit & integration tests
    Test-->>Main: Tests complete (85% coverage)
    
    Main->>Doc: Delegate documentation
    Doc->>Doc: Generate API docs
    Doc-->>Main: Documentation complete
    
    Main->>Review: Delegate review
    Review->>Review: Security & quality review
    Review-->>Main: Review findings
    
    Main->>User: Feature complete with:<br/>- Implementation<br/>- Tests<br/>- Docs<br/>- Review report
```

### Agent Specialization Matrix

| Agent | Role | Input | Output |
|-------|------|-------|--------|
| **implementation-agent** | Feature builder | Requirements spec | Working code files |
| **test-engineer** | Test creator | Code files | Test suite + coverage report |
| **documentation-writer** | Docs generator | API endpoints | API documentation |
| **code-reviewer** | Quality assurance | All changes | Security + quality findings |

### Chaining Pattern

From [04-subagents/README.md:278-286](), subagents can be explicitly chained:

```bash
> First use the implementation-agent to build the payment feature,
  then use the test-engineer to create tests,
  then use the code-reviewer to verify security
```

### Context Isolation Benefits

```mermaid
graph TB
    MainContext["Main Agent Context<br/>50,000 tokens<br/>(High-level coordination)"]
    
    ImplContext["implementation-agent<br/>20,000 tokens<br/>(Clean slate for coding)"]
    TestContext["test-engineer<br/>20,000 tokens<br/>(Clean slate for testing)"]
    DocContext["documentation-writer<br/>20,000 tokens<br/>(Clean slate for docs)"]
    ReviewContext["code-reviewer<br/>20,000 tokens<br/>(Clean slate for review)"]
    
    MainContext -->|"Task spec only"| ImplContext
    MainContext -->|"Code files only"| TestContext
    MainContext -->|"API endpoints only"| DocContext
    MainContext -->|"All changes only"| ReviewContext
    
    ImplContext -->|"Distilled results"| MainContext
    TestContext -->|"Distilled results"| MainContext
    DocContext -->|"Distilled results"| MainContext
    ReviewContext -->|"Distilled results"| MainContext
```

**Key benefits**:
- Each subagent starts with minimal, relevant context
- No context pollution from unrelated previous work
- Main agent preserves full project context
- Enables longer sessions without token exhaustion

**Sources:** [04-subagents/README.md:289-369]()

---

## Recipe: Adding Custom Features

A step-by-step guide for adding new Skills, Subagents, and Hooks to your project.

### Step 1: Create a Custom Skill

```bash
# 1. Create skill directory
mkdir -p .claude/skills/my-skill

# 2. Create SKILL.md with YAML frontmatter
cat > .claude/skills/my-skill/SKILL.md << 'EOF'
---
name: my-skill
description: Clear description with trigger keywords. Use when [specific scenarios].
---

# My Skill

## Purpose
What this skill does

## Instructions
Step-by-step instructions for Claude

## Examples
Concrete examples
EOF
```

### Step 2: Create a Custom Subagent

```bash
# 1. Create agent file
mkdir -p .claude/agents

cat > .claude/agents/my-agent.md << 'EOF'
---
name: my-agent
description: Specialized purpose. Use PROACTIVELY when [conditions].
tools: Read, Write, Bash
model: inherit
---

# My Agent

You are an expert in [domain].

When invoked:
1. Step one
2. Step two
3. Step three
EOF
```

### Step 3: Create a Custom Hook

```bash
# 1. Create hooks directory
mkdir -p .claude/hooks

# 2. Create hook script
cat > .claude/hooks/my-hook.py << 'EOF'
#!/usr/bin/env python3
import json
import sys

def main():
    # Read JSON input
    data = json.load(sys.stdin)
    
    # Your logic here
    
    # Exit 0 for success, 2 for blocking
    sys.exit(0)

if __name__ == "__main__":
    main()
EOF

chmod +x .claude/hooks/my-hook.py

# 3. Configure in settings.json
cat > .claude/settings.json << 'EOF'
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/my-hook.py"
          }
        ]
      }
    ]
  }
}
EOF
```

### Step 4: Test Your Features

```bash
# Test skill
# Just ask Claude something matching your skill description

# Test subagent
claude
> Use my-agent to [task matching description]

# Test hook manually
echo '{"tool_name": "Bash", "tool_input": {"command": "ls"}}' | \
  python3 .claude/hooks/my-hook.py
echo "Exit code: $?"
```

### Feature Directory Structure

```
project/
├── .claude/
│   ├── skills/
│   │   └── my-skill/
│   │       ├── SKILL.md
│   │       ├── scripts/
│   │       └── templates/
│   ├── agents/
│   │   └── my-agent.md
│   ├── hooks/
│   │   └── my-hook.py
│   └── settings.json
└── ...
```

**Sources:** [03-skills/README.md:68-178](), [04-subagents/README.md:190-224](), [06-hooks/README.md:829-843]()

---

## Best Practices Summary

### Skill Design

| Do ✅ | Don't ❌ |
|-------|----------|
| Include specific trigger keywords in description | Use vague descriptions |
| Keep skills focused on single capability | Create overly broad skills |
| Provide concrete examples | Assume Claude understands context |
| Test with real user requests | Deploy untested skills |
| Document dependencies | Skip version history |

### Subagent Design

| Do ✅ | Don't ❌ |
|-------|----------|
| Start with Claude-generated agents | Write from scratch without testing |
| Design focused, single-responsibility agents | Mix multiple concerns |
| Limit tool access to necessary tools only | Grant all tools by default |
| Include "use PROACTIVELY" in description | Rely only on explicit invocation |
| Version control project agents | Keep agents only locally |

### Hook Design

| Do ✅ | Don't ❌ |
|-------|----------|
| Validate and sanitize all inputs | Trust input data blindly |
| Quote shell variables: `"$VAR"` | Use unquoted variables |
| Test hooks independently | Deploy without testing |
| Use absolute paths with `$CLAUDE_PROJECT_DIR` | Hardcode paths |
| Skip sensitive files (.env, .git/) | Process all files |

### Integration Patterns

| Pattern | Use When | Example |
|---------|----------|---------|
| **Skill + Subagent** | Need both detection and execution | Code review skill triggers reviewer subagent |
| **Hook Chain** | Multi-stage validation/processing | PreToolUse validation → Tool → PostToolUse scan |
| **Agent Chaining** | Sequential specialized tasks | Implement → Test → Document → Review |
| **Paired Hooks** | Track state across events | UserPromptSubmit + Stop for token tracking |

**Sources:** [03-skills/README.md:1032-1086](), [04-subagents/README.md:388-436](), [06-hooks/README.md:687-705]()

---


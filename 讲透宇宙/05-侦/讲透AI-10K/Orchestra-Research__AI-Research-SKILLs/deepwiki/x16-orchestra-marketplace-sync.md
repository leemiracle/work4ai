<!-- source: DeepWiki mcp.deepwiki.com · repo Orchestra-Research/AI-Research-SKILLs · extra page Orchestra Marketplace Sync · fetched 2026-11-19 -->

# Orchestra Marketplace Sync

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-inventory.yml](.github/workflows/check-inventory.yml)
- [.github/workflows/sync-skills.yml](.github/workflows/sync-skills.yml)
- [01-model-architecture/litgpt/SKILL.md](01-model-architecture/litgpt/SKILL.md)
- [01-model-architecture/mamba/SKILL.md](01-model-architecture/mamba/SKILL.md)
- [01-model-architecture/nanogpt/SKILL.md](01-model-architecture/nanogpt/SKILL.md)
- [03-fine-tuning/axolotl/SKILL.md](03-fine-tuning/axolotl/SKILL.md)
- [03-fine-tuning/llama-factory/SKILL.md](03-fine-tuning/llama-factory/SKILL.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [WELCOME.md](WELCOME.md)
- [demos/README.md](demos/README.md)
- [dev_data/GITHUB_SKILLS_SYNC_SETUP.md](dev_data/GITHUB_SKILLS_SYNC_SETUP.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/npm-package-plan.md](docs/npm-package-plan.md)
- [scripts/check-inventory.sh](scripts/check-inventory.sh)

</details>



This document describes the automated GitHub Actions workflow defined in `.github/workflows/sync-skills.yml` that syncs skills from the repository to the Orchestra marketplace. When skills are committed to the `main` branch, they are packaged into ZIP archives, validated against size guardrails, and uploaded via `curl` to the Orchestra API endpoint (`/api/admin/sync-github-skill`), where author-based classification routes them into official or community Supabase storage buckets.

For information about the npm CLI distribution mechanism, see [npm CLI Package](#3.3.1). For the Claude plugin marketplace integration, see [Claude Plugin Marketplace](#3.3.2). For the canonical storage pattern used by the CLI, see [Canonical Storage Pattern](#3.4).

## System Architecture

The synchronization pipeline executes a zero-touch publishing flow triggered by repository events, passing structured JSON payloads containing base64-encoded ZIP archives and extracted frontmatter metadata.

```mermaid
graph TB
    subgraph GitHub["GitHub Repository Space"]
        Commit["git push origin main"] --> Workflow["sync-skills.yml Workflow"]
        Workflow --> ChangeDetect["git diff HEAD^..HEAD"]
    end
    
    subgraph Processing["Workflow Processing Space"]
        ChangeDetect --> ExtractMeta["grep name: author: SKILL.md"]
        ExtractMeta --> Prune["find node_modules __pycache__ -prune"]
        Prune --> CreateZip["zip -r SKILL_NAME.zip"]
        CreateZip --> SizeGuard["unzip -l SKILL_NAME.zip (limit >190)"]
        SizeGuard --> Base64["base64 -w 0 SKILL_NAME.zip"]
        Base64 --> BuildPayload["jq -n --rawfile skillMdContent --rawfile zipBase64"]
    end
    
    subgraph API["Orchestra API Endpoint Space"]
        BuildPayload --> Endpoint["POST /api/admin/sync-github-skill"]
        Endpoint --> Auth["Header: X-Admin-API-Key"]
    end
    
    subgraph Storage["Supabase Storage Space"]
        Auth --> CheckAuthor{"Author contains 'Orchestra'?"}
        CheckAuthor -->|"Yes"| OfficialPath["research-skills/orchestra/SKILL.zip"]
        CheckAuthor -->|"No"| CommunityPath["research-skills/community/SKILL.zip"]
        OfficialPath --> Database[("research_skills table")]
        CommunityPath --> Database
    end
    
    subgraph WebUI["Orchestra Marketplace Space"]
        Database --> Browse["Browse Skills UI"]
        Browse --> Download["Download ZIP"]
    end
```

Sources: [.github/workflows/sync-skills.yml:1-189](), [dev_data/GITHUB_SKILLS_SYNC_SETUP.md:1-160]()

## GitHub Actions Workflow Configuration

The workflow `.github/workflows/sync-skills.yml` runs on `ubuntu-latest` runners and handles change detection, metadata extraction, artifact pruning, ZIP validation, and authenticated API submission.

### Workflow Triggers

The workflow responds to both automatic pushes and manual dispatches:

```yaml
on:
  push:
    branches:
      - main
  workflow_dispatch: # Allow manual trigger
```

Sources: [.github/workflows/sync-skills.yml:3-8]()

## Change Detection System

The `sync-skills` job detects modified skill directories using git diff pattern matching against the last two commits (`fetch-depth: 2`).

### Detection Algorithm Implementation

```mermaid
graph TD
    GitDiff["git diff --name-only HEAD^..HEAD"] --> Pattern1["grep -E '^[0-9]{2}-[^/]+/[^/]+/'"]
    GitDiff --> Pattern2["grep -E '^[0-9]{2}-[^/]+/SKILL\.md$'"]
    Pattern1 --> Merge["sort -u"]
    Pattern2 --> Merge
    Merge --> JQConvert["jq -R -s -c split('\n')"]
    JQConvert --> Output["skills=$SKILLS_JSON & count=$SKILL_COUNT"]
```

The script categorizes paths into nested skills (`XX-category/skill-name/`) and standalone skills (`XX-category/SKILL.md`):

```bash
CHANGED_FILES=$(git diff --name-only HEAD^..HEAD)
NESTED=$(echo "$CHANGED_FILES" | grep -E '^[0-9]{2}-[^/]+/[^/]+/' | sed -E 's|^([0-9]{2}-[^/]+/[^/]+)/.*|\1|' | sort -u)
STANDALONE=$(echo "$CHANGED_FILES" | grep -E '^[0-9]{2}-[^/]+/SKILL\.md$' | sed -E 's|^([0-9]{2}-[^/]+)/SKILL\.md$|\1|' | sort -u)
```

Sources: [.github/workflows/sync-skills.yml:14-63]()

## Metadata Extraction and Author-Based Classification

For each discovered directory, `grep` and `sed` extract metadata from the YAML frontmatter in `SKILL.md`.

### Metadata Parsing Flow

```mermaid
graph LR
    SKILLMD["SKILL.md"] --> GrepName["grep ^name:"]
    SKILLMD --> GrepAuthor["grep ^author:"]
    GrepName --> NameVar["SKILL_NAME"]
    GrepAuthor --> AuthorVar["AUTHOR"]
    NameVar --> FallbackName["Fallback: basename"]
    AuthorVar --> FallbackAuthor["Fallback: Orchestra Research"]
```

```bash
SKILL_NAME=$(grep -A 20 "^---$" "$SKILL_PATH/SKILL.md" | grep "^name:" | head -1 | sed 's/name: *//;s/"//g;s/'\''//g' | tr -d '\r')
AUTHOR=$(grep -A 20 "^---$" "$SKILL_PATH/SKILL.md" | grep "^author:" | head -1 | sed 's/author: *//;s/"//g;s/'\''//g' | tr -d '\r')
```

If the `author` field contains `"Orchestra"`, the backend classifies the entry under `orchestra`; otherwise, it classifies it under `community`.

Sources: [.github/workflows/sync-skills.yml:90-106](), [dev_data/GITHUB_SKILLS_SYNC_SETUP.md:162-207]()

## ZIP Packaging and Size Guardrails

Before uploading, skills are bundled into ZIP files. The workflow applies strict pruning and size verification to prevent server rejections.

### Packaging and Validation Pipeline

```mermaid
graph TB
    CopyFiles["cp -r $SKILL_PATH/* $TEMP_DIR/$SKILL_NAME/"] --> Prune["find prune node_modules __pycache__ .git"]
    Prune --> ZipCmd["zip -r $SKILL_NAME.zip -x '*/.*' '*/.gitkeep'"]
    ZipCmd --> UnzipCheck["unzip -l $SKILL_NAME.zip | tail -1"]
    UnzipCheck --> CheckCount{"FILE_COUNT > 190?"}
    CheckCount -->|"Yes"| Fail["❌ ERROR: Exceeds 200 file limit, exit 1"]
    CheckCount -->|"No"| Pass["base64 -w 0 $ZIP_FILE"]
```

To guard against the marketplace's 200-file-per-zip limit, the workflow inspects file counts and fails loudly:

```bash
find "$SKILL_DIR" \( -name node_modules -o -name __pycache__ -o -name .ipynb_checkpoints -o -name .git \) -type d -prune -exec rm -rf {} + 2>/dev/null || true
find "$SKILL_DIR" -name '*.pyc' -delete 2>/dev/null || true

zip -r "$ZIP_FILE" "$SKILL_NAME" \
  -x "*/.*" "*/.gitkeep" "*.DS_Store" \
     "*/node_modules/*" "*/__pycache__/*" "*.pyc" "*/.ipynb_checkpoints/*"

FILE_COUNT=$(unzip -l "$ZIP_FILE" | tail -1 | awk '{print $2}')
if [ "${FILE_COUNT:-0}" -gt 190 ]; then
  echo "❌ ERROR: $SKILL_NAME zip contains $FILE_COUNT files (limit 200)."
  exit 1
fi
```

Sources: [.github/workflows/sync-skills.yml:112-150]()

## API Payload Construction and Request Execution

Payloads are assembled using `jq` with `--rawfile` options to prevent argument length overflows when handling large base64 strings and markdown files.

### Payload Construction

```bash
SKILL_MD_FILE="$TEMP_DIR/skill.md"
cat "$SKILL_PATH/SKILL.md" > "$SKILL_MD_FILE"
base64 -w 0 "$ZIP_FILE" > "$ZIP_BASE64_FILE"

JSON_PAYLOAD=$(jq -n \
  --arg skillName "$SKILL_NAME" \
  --arg skillPath "$SKILL_PATH" \
  --arg author "$AUTHOR" \
  --rawfile skillMdContent "$SKILL_MD_FILE" \
  --rawfile zipBase64 "$ZIP_BASE64_FILE" \
  '{
    skillName: $skillName,
    skillPath: $skillPath,
    author: $author,
    skillMdContent: $skillMdContent,
    zipBase64: $zipBase64
  }')
```

### HTTP Submission

The payload is transmitted via `curl` to the Orchestra API endpoint using the `X-Admin-API-Key` authentication header:

```bash
RESPONSE=$(curl -s -w "\n%{http_code}" -L \
  -X POST \
  -H "Content-Type: application/json" \
  -H "X-Admin-API-Key: $ORCHESTRA_SYNC_API_KEY" \
  -d @"$JSON_FILE" \
  "$ORCHESTRA_API_URL/api/admin/sync-github-skill")
```

Sources: [.github/workflows/sync-skills.yml:154-173]()

---


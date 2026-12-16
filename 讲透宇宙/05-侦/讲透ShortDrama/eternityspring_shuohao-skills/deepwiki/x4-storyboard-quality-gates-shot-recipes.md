<!-- source: DeepWiki mcp.deepwiki.com · repo eternityspring/shuohao-skills · extra page Storyboard Quality Gates & Shot Recipes · fetched 2026-11-12 -->

# Storyboard Quality Gates & Shot Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/superpowers/plans/2026-08-21-shot-recipes-repository-migration.md
- docs/superpowers/specs/2026-08-21-shot-recipes-repository-migration-design.md
- skills/novel-storyboard/SKILL.md
- skills/novel-storyboard/scripts/novel-storyboard.mjs
- skills/novel-storyboard/scripts/selftest.mjs

</details>



This page details the implementation of the 17 deterministic quality gates, the `.gates.jsonl` audit logging and statistics engine, and the optional `--shots` camera recipe and technique card integration within the `novel-storyboard` skill [skills/novel-storyboard/SKILL.md:1-145]().

Sources: [skills/novel-storyboard/SKILL.md:1-145]()

---

## 1. The 17 Deterministic Quality Gates (`gateReport`)

The `novel-storyboard` pipeline enforces structural, narrative, and formatting correctness via 17 programmatic quality gates implemented in `skills/novel-storyboard/scripts/novel-storyboard.mjs` [skills/novel-storyboard/SKILL.md:12-110](). Unlike prompt compliance checks that rely on probabilistic model behavior, these gates execute deterministic checks over the `storyboard.json` document and its upstream dependencies (`script.json`, `outline.json`, `cast.json`, `art.json`) [skills/novel-storyboard/scripts/novel-storyboard.mjs:1-196]().

Key deterministic gates include:
- **`coverage`**: Verifies that every script beat is claimed exactly once by a storyboard cut, maintaining strict sequential order without gaps or overlapping ranges [skills/novel-storyboard/scripts/selftest.mjs:128-155]().
- **`segment-cap`**: Ensures that total segment duration ($0 < t \le 15$ seconds) does not exceed the video model's single-generation limit [skills/novel-storyboard/SKILL.md:51]().
- **`cut-length`**: Enforces that individual cuts fall within the 2 to 5-second attention rhythm window (`params.minCutSeconds` and `params.maxCutSeconds`) [skills/novel-storyboard/scripts/novel-storyboard.mjs:26-32]().
- **`dialogue-fit`**: Validates that assigned dialogue fits within the duration of the claiming cuts [skills/novel-storyboard/SKILL.md:51]().
- **`shot-recipe` (Optional)**: Activated only when `--shots <cards-dir>` is supplied; validates card IDs, mandatory phrases (`must_phrases`), and minimum cut constraints [skills/novel-storyboard/SKILL.md:107]().

```mermaid
graph TD
    sub5[""Natural Language Space (Rule Definition)""] --> sub6[""Code Entity Space (Validation Engine)""]
    
    sub6 --> A["gateReport(doc, ctx)"]
    A --> B["coverage()"]
    A --> C["segment-cap()"]
    A --> D["cut-length()"]
    A --> E["dialogue-fit()"]
    A --> F["recipeDrift()"]
    
    B --> G[".gates.jsonl"]
    C --> G
    D --> G
    E --> G
    F --> G
    
    G --> H["computeStats()"]
    
    style A fill:#none
    style G fill:#none
    style H fill:#none
```

Sources: [skills/novel-storyboard/SKILL.md:103-107](), [skills/novel-storyboard/scripts/novel-storyboard.mjs:1-196](), [skills/novel-storyboard/scripts/selftest.mjs:128-184]()

---

## 2. Gate Logging and Statistics (`.gates.jsonl` and `stats`)

Every invocation of `validate` or `checkup` appends the evaluation outcome of all 17 gates to a local audit log file named `.gates.jsonl` using node standard library file operations (`appendFileSync`) [skills/novel-storyboard/SKILL.md:168-179]().

### Audit Logging Mechanism
Each entry in `.gates.jsonl` records timestamped JSON objects representing the status, gate identifier, and failure details across validation runs [skills/novel-storyboard/SKILL.md:168-179](). To analyze this audit trail, the `stats` command invokes `computeStats()` to aggregate metrics across runs [skills/novel-storyboard/scripts/selftest.mjs:18-39]():

```bash
node skills/novel-storyboard/scripts/novel-storyboard.mjs stats
```

This diagnostic report answers three core operational questions:
1. **Most frequent failing gate**: Highlights which rule models violate most frequently, signaling prompt or instruction tuning needs [skills/novel-storyboard/SKILL.md:176]().
2. **Dormant gates**: Identifies zero-failure rules (potential dead code or fully internalized constraints) [skills/novel-storyboard/SKILL.md:176]().
3. **Failure detail distribution**: Surfaces edge cases not yet covered by explicit code checks [skills/novel-storyboard/SKILL.md:176]().

```mermaid
graph TD
    sub7[""CLI Execution Flow""] --> sub8[""Code Entity Space""]
    
    sub8 --> I["validateStoryboard()"]
    I --> J["gateReport()"]
    J --> K["appendFileSync()"]
    K --> L[".gates.jsonl"]
    L --> M["computeStats()"]
    M --> N["Terminal Stats Summary"]
    
    style I fill:#none
    style K fill:#none
    style M fill:#none
```

Sources: [skills/novel-storyboard/SKILL.md:168-179](), [skills/novel-storyboard/scripts/selftest.mjs:18-39]()

---

## 3. Optional Camera Recipe & Technique Card Library (`--shots`)

To provide advanced cinematic guidance without creating hard dependencies on external repositories, `novel-storyboard` supports an optional `--shots <cards-dir>` parameter [skills/novel-storyboard/SKILL.md:70](). 

### Card Library Contract
When a directory containing Markdown technique cards (such as those migrated to `shuohao-video-skills`) is provided, the validation pipeline unlocks the 17th quality gate (`shot-recipe`) [skills/novel-storyboard/SKILL.md:107](). 

The recipe validation engine executes three specific checks against individual cuts (`cut.recipe`):
1. **ID Existence**: Verifies that the referenced recipe ID exists within the loaded card library [skills/novel-storyboard/SKILL.md:107]().
2. **Mandatory Phrase Matching**: Confirms that all `must_phrases` defined in the recipe card appear within the cut's `frame` description (case-insensitive string inclusion) [skills/novel-storyboard/SKILL.md:107]().
3. **Minimum Cut Constraints**: Checks that if a card specifies a minimum cut threshold (`cuts` lower bound $\ge 2$), consecutive cuts sharing the same recipe ID satisfy the minimum count requirement [skills/novel-storyboard/SKILL.md:107]().

If `--shots` is omitted, the skill skips the 17th gate explicitly without failing, maintaining complete self-contained execution [skills/novel-storyboard/SKILL.md:70]().

Sources: [skills/novel-storyboard/SKILL.md:70-107](), [docs/superpowers/plans/2026-08-21-shot-recipes-repository-migration.md:1-45]()

---


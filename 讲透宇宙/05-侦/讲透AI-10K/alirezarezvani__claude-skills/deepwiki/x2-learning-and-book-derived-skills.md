<!-- source: DeepWiki mcp.deepwiki.com · repo alirezarezvani/claude-skills · extra page Learning and Book-Derived Skills · fetched 2026-11-19 -->

# Learning and Book-Derived Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engineering/book-to-skill/.claude-plugin/plugin.json](engineering/book-to-skill/.claude-plugin/plugin.json)
- [engineering/book-to-skill/README.md](engineering/book-to-skill/README.md)
- [engineering/book-to-skill/skills/book-to-skill/SKILL.md](engineering/book-to-skill/skills/book-to-skill/SKILL.md)
- [engineering/book-to-skill/skills/book-to-skill/scripts/book_skill_validator.py](engineering/book-to-skill/skills/book-to-skill/scripts/book_skill_validator.py)
- [engineering/book-to-skill/skills/book-to-skill/scripts/book_to_skill/parsers/docx.py](engineering/book-to-skill/skills/book-to-skill/scripts/book_to_skill/parsers/docx.py)
- [engineering/book-to-skill/skills/book-to-skill/scripts/book_to_skill/parsers/epub.py](engineering/book-to-skill/skills/book-to-skill/scripts/book_to_skill/parsers/epub.py)
- [engineering/book-to-skill/skills/book-to-skill/scripts/book_to_skill/parsers/pdf.py](engineering/book-to-skill/skills/book-to-skill/scripts/book_to_skill/parsers/pdf.py)
- [engineering/book-to-skill/skills/book-to-skill/scripts/book_to_skill/utils.py](engineering/book-to-skill/skills/book-to-skill/scripts/book_to_skill/utils.py)
- [engineering/book-to-skill/skills/book-to-skill/scripts/book_to_skill/zip_safety.py](engineering/book-to-skill/skills/book-to-skill/scripts/book_to_skill/zip_safety.py)
- [engineering/book-to-skill/skills/book-to-skill/scripts/extract_document.py](engineering/book-to-skill/skills/book-to-skill/scripts/extract_document.py)
- [engineering/book-to-skill/skills/book-to-skill/scripts/skill_plugin_emitter.py](engineering/book-to-skill/skills/book-to-skill/scripts/skill_plugin_emitter.py)
- [engineering/book-to-skill/skills/book-to-skill/scripts/token_budget_estimator.py](engineering/book-to-skill/skills/book-to-skill/scripts/token_budget_estimator.py)
- [engineering/boost-asio-pro/SKILL.md](engineering/boost-asio-pro/SKILL.md)
- [engineering/boost-asio-pro/references/build.md](engineering/boost-asio-pro/references/build.md)
- [engineering/boost-asio-pro/references/classic-boost.md](engineering/boost-asio-pro/references/classic-boost.md)
- [engineering/boost-asio-pro/references/coroutines.md](engineering/boost-asio-pro/references/coroutines.md)
- [engineering/boost-asio-pro/references/pre-cpp20.md](engineering/boost-asio-pro/references/pre-cpp20.md)
- [engineering/boost-asio-pro/references/ssl.md](engineering/boost-asio-pro/references/ssl.md)
- [engineering/deep-learning-book/.claude-plugin/authoring-notes.json](engineering/deep-learning-book/.claude-plugin/authoring-notes.json)
- [engineering/deep-learning-book/.claude-plugin/plugin.json](engineering/deep-learning-book/.claude-plugin/plugin.json)
- [engineering/deep-learning-book/README.md](engineering/deep-learning-book/README.md)
- [engineering/deep-learning-book/agents/cs-deep-learning-tutor.md](engineering/deep-learning-book/agents/cs-deep-learning-tutor.md)
- [engineering/deep-learning-book/commands/cs-deep-learning.md](engineering/deep-learning-book/commands/cs-deep-learning.md)
- [engineering/deep-learning-book/commands/cs-dl-diagnose.md](engineering/deep-learning-book/commands/cs-dl-diagnose.md)
- [engineering/deep-learning-book/commands/cs-dl-reading-path.md](engineering/deep-learning-book/commands/cs-dl-reading-path.md)
- [engineering/deep-learning-book/skills/deep-learning-book/SKILL.md](engineering/deep-learning-book/skills/deep-learning-book/SKILL.md)
- [engineering/deep-learning-book/skills/deep-learning-book/assets/example_layer_spec.json](engineering/deep-learning-book/skills/deep-learning-book/assets/example_layer_spec.json)
- [engineering/deep-learning-book/skills/deep-learning-book/scripts/capacity_planner.py](engineering/deep-learning-book/skills/deep-learning-book/scripts/capacity_planner.py)
- [engineering/deep-learning-book/skills/deep-learning-book/scripts/model_arithmetic.py](engineering/deep-learning-book/skills/deep-learning-book/scripts/model_arithmetic.py)
- [engineering/deep-learning-book/skills/deep-learning-book/scripts/reading_path_planner.py](engineering/deep-learning-book/skills/deep-learning-book/scripts/reading_path_planner.py)
- [scripts/smoke_exceptions.txt](scripts/smoke_exceptions.txt)

</details>



## Purpose and Scope
This page covers the advanced learning and book-derived domains within the repository: the `deep-learning-book` study suite, the `boost-asio-pro` C++ networking guide, and the end-to-end `book-to-skill` compilation pipeline. These skills bridge foundational texts, specialized systems programming manuals, and document-to-agent translation mechanics.

---

## 1. Deep Learning Book Plugin (`deep-learning-book`)
The `deep-learning-book` plugin operationalizes Ian Goodfellow, Yoshua Bengio, and Aaron Courville's *Deep Learning* (MIT Press, 2016). It avoids copyright infringement by pointing to the official web publication (`deeplearningbook.org`) while embedding deterministic planning, shape arithmetic, and training diagnostics scripts.

### Key Scripts and Classes
- `reading_path_planner.py`: Computes prerequisite-closed reading paths through the 20 chapters based on user goals, background profiles (`none`, `math`, `applied`, `research`), and available weekly hours [engineering/deep-learning-book/skills/deep-learning-book/scripts/reading_path_planner.py:1-97](). It returns strict exit codes (e.g., exit `3` for out-of-scope topics like RLHF, exit `4` for unroutable goals) [engineering/deep-learning-book/skills/deep-learning-book/scripts/reading_path_planner.py:17-22]().
- `model_arithmetic.py`: Evaluates parameters, FLOPs/MACs, and activation memory per layer for linear, conv2d, pool2d, embedding, layernorm, and multi-head attention (MHA) layers [engineering/deep-learning-book/skills/deep-learning-book/scripts/model_arithmetic.py:1-48](). It parses JSON layer specs [engineering/deep-learning-book/skills/deep-learning-book/assets/example_layer_spec.json:1-41]() and raises `ShapeError` (exit `5`) on consecutive layer mismatches [engineering/deep-learning-book/skills/deep-learning-book/scripts/model_arithmetic.py:31-36]().
- `capacity_planner.py`: Combines the Chapter 5 bias-variance budget with Chapter 7 regularizers and double-descent corrections for overparameterized regimes [engineering/deep-learning-book/skills/deep-learning-book/scripts/capacity_planner.py:1-86]().

### Agents and Commands
- `cs-deep-learning-tutor`: Serves as the persona agent enforcing hard rules against raw text reproduction, requiring 2016-to-2026 delta checks [engineering/deep-learning-book/agents/cs-deep-learning-tutor.md:1-38]().
- `/cs:deep-learning`, `/cs:dl-reading-path`, and `/cs:dl-diagnose`: Slash commands routing user inquiries to the underlying scripts and chapter indices [engineering/deep-learning-book/commands/cs-deep-learning.md:1-46](), [engineering/deep-learning-book/commands/cs-dl-reading-path.md:1-33](), [engineering/deep-learning-book/commands/cs-dl-diagnose.md:1-45]().

### Diagram: Deep Learning Book Tool Architecture
```mermaid
graph TD
    User["User Query"] --> Cmd["/cs:deep-learning commands/cs-deep-learning.md"]
    Cmd --> Agent["cs-deep-learning-tutor agents/cs-deep-learning-tutor.md"]
    Agent --> Planner["reading_path_planner.py"]
    Agent --> Arithmetic["model_arithmetic.py"]
    Agent --> Capacity["capacity_planner.py"]
    Planner --> OutPath["Prerequisite-Closed Path"]
    Arithmetic --> OutMath["Shape & FLOP Report"]
    Capacity --> OutCap["Double-Descent Regularization Plan"]
```
**Sources:** [engineering/deep-learning-book/skills/deep-learning-book/scripts/reading_path_planner.py:1-159](), [engineering/deep-learning-book/skills/deep-learning-book/scripts/model_arithmetic.py:1-48](), [engineering/deep-learning-book/agents/cs-deep-learning-tutor.md:1-38](), [engineering/deep-learning-book/commands/cs-deep-learning.md:1-46]()

---

## 2. Boost Asio Pro Plugin (`boost-asio-pro`)
The `boost-asio-pro` skill provides production-grade architectural guidance for asynchronous C++ network programming using Boost.Asio. 

### Reference Guides
- `build.md`: CMake integration, target configuration, and header-only vs. compiled library linking [engineering/boost-asio-pro/references/build.md]().
- `coroutines.md`: Modern C++20 coroutine patterns (`co_await`, `co_yield`) with Asio `yield_context` and `awaitable` [engineering/boost-asio-pro/references/coroutines.md]().
- `pre-cpp20.md`: Callback-heavy, future/promise, and `boost::asio::spawn` stackful coroutine patterns for older C++ standards [engineering/boost-asio-pro/references/pre-cpp20.md]().
- `ssl.md`: Secure socket streams, context configuration, and handshake lifecycles [engineering/boost-asio-pro/references/ssl.md]().
- `classic-boost.md`: Legacy reactor patterns and io_service execution loops [engineering/boost-asio-pro/references/classic-boost.md]().

**Sources:** [engineering/boost-asio-pro/SKILL.md](), [engineering/boost-asio-pro/references/build.md](), [engineering/boost-asio-pro/references/coroutines.md]()

---

## 3. Book-to-Skill Conversion Pipeline (`book-to-skill`)
The `book-to-skill` plugin transforms raw documentation, specs, or books (PDF, EPUB, DOCX, HTML, Markdown, etc.) into structured, memory-efficient agent knowledge bases [engineering/book-to-skill/README.md:1-26]().

### Output File Budgets & Structure
| File | Contents | Token Budget |
|------|----------|--------------|
| `SKILL.md` | Core frameworks + chapter index + topic index | < 4,000 tokens (resident) |
| `chapters/chNN-*.md` | One summary per chapter | 800–3,000 tokens (on demand) |
| `glossary.md` | Alphabetized terms with chapter pointers | < 1,500 tokens |
| `patterns.md` | Techniques and design patterns with trade-offs | < 2,000 tokens |
| `cheatsheet.md` | Decision rules, thresholds, matrices | < 1,200 tokens |

**Sources:** [engineering/book-to-skill/README.md:15-24]()

### Toolchain Scripts
- `extract_document.py`: Multi-format extractor supporting invisible Unicode sanitization, XXE defense, and chapter detection across Latin, Roman, and CJK heading styles [engineering/book-to-skill/README.md:81]().
- `token_budget_estimator.py`: Models context-dump versus discovery-loop versus compiled-skill costs pre-flight [engineering/book-to-skill/README.md:83]().
- `book_skill_validator.py`: Evaluates frontmatter host lenses, safety rules, token budget limits, and index cross-references [engineering/book-to-skill/README.md:82]().
- `skill_plugin_emitter.py`: Wraps a generated skill into a repository-compliant plugin directory [engineering/book-to-skill/skills/book-to-skill/scripts/skill_plugin_emitter.py:1-19]() containing `.claude-plugin/plugin.json` [engineering/book-to-skill/.claude-plugin/plugin.json:1-15](), authoring notes, agents, commands, and README.

### Rights Gating and Manifest Conventions
`skill_plugin_emitter.py` enforces rights gates. When invoked with `--distribution shareable`, it aborts unless `--rights` explicitly provides a valid legal basis (`public-domain`, `open-license`, `internal-docs`, `author-permission`) [engineering/book-to-skill/skills/book-to-skill/scripts/skill_plugin_emitter.py:24-30](). Provenance metadata is stored exclusively in `authoring-notes.json` rather than `plugin.json` to prevent Claude Code manifest rejection on unknown keys [engineering/book-to-skill/skills/book-to-skill/scripts/skill_plugin_emitter.py:28-30]().

### Diagram: Document-to-Skill Conversion Pipeline
```mermaid
graph TD
    SourceDoc["Raw Source PDF/EPUB/DOCX"] --> Extractor["extract_document.py"]
    Extractor --> FullText["full_text.txt & metadata.json"]
    FullText --> Estimator["token_budget_estimator.py"]
    Estimator --> AgentGen["Agent Compiles Knowledge Base"]
    AgentGen --> Validator["book_skill_validator.py"]
    Validator --> Emitter["skill_plugin_emitter.py"]
    Emitter --> Manifest[".claude-plugin/plugin.json"]
    Emitter --> PluginPackage["Packaged Plugin Directory"]
```
**Sources:** [engineering/book-to-skill/README.md:77-85](), [engineering/book-to-skill/skills/book-to-skill/scripts/skill_plugin_emitter.py:1-42](), [engineering/book-to-skill/.claude-plugin/plugin.json:1-15]()

---


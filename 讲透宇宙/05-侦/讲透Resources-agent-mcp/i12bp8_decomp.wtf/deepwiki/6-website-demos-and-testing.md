<!-- source: DeepWiki mcp.deepwiki.com · repo i12bp8/decomp.wtf · page 6 Website, Demos and Testing · fetched 2026-11-16 -->

# Website, Demos and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/decomp-wtf/.mcp.json](plugins/decomp-wtf/.mcp.json)
- [plugins/decomp-wtf/skills/decompile/SKILL.md](plugins/decomp-wtf/skills/decompile/SKILL.md)
- [site/public/home.js](site/public/home.js)
- [site/public/sim.js](site/public/sim.js)
- [tests/conftest.py](tests/conftest.py)

</details>



This page provides an overview of the supporting assets for `decomp.wtf`, including the marketing and download web portal, the synthetic demo project fixtures used for bootstrapping and demonstrations, and the comprehensive `pytest` test suite that verifies system integrity. 

For deep technical details on each sub-topic, refer to the child pages:
- [Marketing Site and Legal Pages](#6.1)
- [Demo Projects and Fixtures](#6.2)
- [Test Suite](#6.3)

```mermaid
graph TD
    sub-topic1[""Marketing Site and Legal Pages""] --> |"hosts"| file1[""site/public/home.js""]
    sub-topic2[""Demo Projects and Fixtures""] --> |"includes"| file2[""projects/""]
    sub-topic3[""Test Suite""] --> |"runs"| file3[""tests/conftest.py""]

    classDef default stroke:#000,fill:none;
```
Sources: `site/public/home.js:1-39`, `tests/conftest.py:1-5`

---

## 6.1 Marketing Site and Legal Pages

The marketing and download portal presents `decomp.wtf` to visitors, featuring installation script commands tailored to their operating system, interactive client-side simulations of automated matching decompilation, and legal/privacy documentation. The interface relies on lightweight vanilla JavaScript components for clipboard interactions and dynamic DOM updates.

For complete details, see [Marketing Site and Legal Pages](#6.1).

Sources: `site/public/home.js:1-39`, `site/public/sim.js:1-149`, `plugins/decomp-wtf/skills/decompile/SKILL.md:1-28`

---

## 6.2 Demo Projects and Fixtures

To enable offline testing, quick onboarding, and built-in project imports without requiring a user's proprietary game ROM immediately, the codebase supplies synthetic project fixtures under the `projects/` directory. These include mock environments for various retro architectures such as GameCube, Nintendo 64, Game Boy Advance, and PlayStation, complete with minimal `build.py` scripts, startup code (`crt0`), and linker scripts.

For complete details, see [Demo Projects and Fixtures](#6.2).

Sources: `site/public/sim.js:1-149`

---

## 6.3 Test Suite

The test harness located in the `tests/` directory uses `pytest` to validate core logic, including platform-specific end-to-end pipelines, fork management, judge evaluation, linker verification, and agent communication channels. Test fixtures are configured globally via `conftest.py` to isolate local testing environments from network dependencies like automated updates.

For complete details, see [Test Suite](#6.3).

```mermaid
graph TD
    sub-topic3[""Test Suite""] --> |"configures"| file3[""tests/conftest.py""]
    file3 --> |"sets environment"| env[""DECOMP_UPDATES=off""]

    classDef default stroke:#000,fill:none;
```
Sources: `tests/conftest.py:1-5`

---


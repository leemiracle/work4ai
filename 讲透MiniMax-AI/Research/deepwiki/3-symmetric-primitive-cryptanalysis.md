<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/Research · page 3 Symmetric Primitive Cryptanalysis · fetched 2026-12-14 -->

# Symmetric Primitive Cryptanalysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/Blender/README.md](Cryptography/Blender/README.md)
- [Cryptography/COLM/README.md](Cryptography/COLM/README.md)

</details>



## Purpose and scope

This page introduces three symmetric-primitive cryptanalysis projects: Blender and Waterfall, which concern hash functions, and COLM, which concerns authenticated encryption. It provides a project-level map; attack constructions, artifact inventories, and verification details belong on the child pages.

Sources: [Cryptography/Blender/README.md:1-12](), [Cryptography/COLM/README.md:1-12]()

## Project map

The repository’s Blender and COLM project READMEs identify their respective targets and link to paper and artifact directories. The child pages cover the project-specific artifacts and results. Waterfall is included in this section’s scope; its child page provides the corresponding project details.

**Diagram: Project names and their documentation entry points**

```mermaid
flowchart LR
    Blender["Blender"] --> BlenderREADME["Cryptography/Blender/README.md"]
    COLM["COLM"] --> COLMREADME["Cryptography/COLM/README.md"]
    Waterfall["Waterfall"] --> WaterfallPage["Waterfall: Unified Collision Attack"]
```

Sources: [Cryptography/Blender/README.md:1-7](), [Cryptography/COLM/README.md:1-7]()

**Diagram: Project documentation to paper and artifact directories**

```mermaid
flowchart LR
    BlenderREADME["Cryptography/Blender/README.md"] --> BlenderPaper["paper/main.pdf"]
    BlenderREADME --> BlenderArtifacts["artifacts/"]
    COLMREADME["Cryptography/COLM/README.md"] --> COLMPaper["paper/main.pdf"]
    COLMREADME --> COLMArtifacts["artifacts/"]
```

Sources: [Cryptography/Blender/README.md:3-7](), [Cryptography/COLM/README.md:3-7]()

## Blender: Carry Healing, SNF Steering, Subspace Collisions

The Blender project studies collision and preimage cryptanalysis of the Blender hash-function family. Its README summarizes full-round collision results, semi-free-start collisions across four variants, and preimage results; the detailed artifact and method descriptions are reserved for the child page. For details, see [Blender: Carry Healing, SNF Steering, Subspace Collisions](#3.1).

Sources: [Cryptography/Blender/README.md:1-12](), [Cryptography/Blender/README.md:14-24]()

## COLM: Splice Forgery and Proof Audit

The COLM project concerns nonce-respecting ciphertext forgery against `COLM₀`. Its README reports two-query forgery results using encryption queries without decryption-oracle access. The child page covers the proof-audit and splice-forgery artifacts. For details, see [COLM: Splice Forgery and Proof Audit](#3.2).

Sources: [Cryptography/COLM/README.md:1-12](), [Cryptography/COLM/README.md:14-22]()

## Waterfall: Unified Collision Attack

This section links to the Waterfall SHA-3 candidate collision project. Its attack and `unified_collision` artifact details are covered on the child page. For details, see [Waterfall: Unified Collision Attack](#3.3).

Sources: No Waterfall source file contents were provided for this page.

---


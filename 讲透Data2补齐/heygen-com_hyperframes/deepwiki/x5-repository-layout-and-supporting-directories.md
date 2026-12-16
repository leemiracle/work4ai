<!-- source: DeepWiki mcp.deepwiki.com · repo heygen-com/hyperframes · extra page Repository Layout and Supporting Directories · fetched 2026-11-22 -->

# Repository Layout and Supporting Directories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/changelog-video/SKILL.md](.agents/skills/changelog-video/SKILL.md)
- [.agents/skills/changelog-video/examples/master-skeleton.html](.agents/skills/changelog-video/examples/master-skeleton.html)
- [.agents/skills/changelog-video/references/build-spec.md](.agents/skills/changelog-video/references/build-spec.md)
- [.agents/skills/changelog-video/references/script-voice.md](.agents/skills/changelog-video/references/script-voice.md)
- [.agents/skills/motion-doctrine/references/seam-gate.md](.agents/skills/motion-doctrine/references/seam-gate.md)
- [.agents/skills/motion-doctrine/scripts/seam-gate.mjs](.agents/skills/motion-doctrine/scripts/seam-gate.mjs)
- [.claude/skills/changelog-video/SKILL.md](.claude/skills/changelog-video/SKILL.md)
- [.claude/skills/changelog-video/examples/master-skeleton.html](.claude/skills/changelog-video/examples/master-skeleton.html)
- [.claude/skills/changelog-video/references/build-spec.md](.claude/skills/changelog-video/references/build-spec.md)
- [.claude/skills/changelog-video/references/script-voice.md](.claude/skills/changelog-video/references/script-voice.md)
- [.claude/skills/motion-doctrine/references/seam-gate.md](.claude/skills/motion-doctrine/references/seam-gate.md)
- [.claude/skills/motion-doctrine/scripts/seam-gate.mjs](.claude/skills/motion-doctrine/scripts/seam-gate.mjs)
- [.gitattributes](.gitattributes)
- [.github/actions/setup-test-workspace/action.yml](.github/actions/setup-test-workspace/action.yml)
- [.github/workflows/motion-blur-nightly.yml](.github/workflows/motion-blur-nightly.yml)
- [.gitignore](.gitignore)
- [Dockerfile.test](Dockerfile.test)
- [docs/deploy/gcp-cloud-run.mdx](docs/deploy/gcp-cloud-run.mdx)
- [examples/k8s-jobs/Dockerfile.example](examples/k8s-jobs/Dockerfile.example)
- [examples/k8s-jobs/Dockerfile.example.dockerignore](examples/k8s-jobs/Dockerfile.example.dockerignore)
- [examples/k8s-jobs/README.md](examples/k8s-jobs/README.md)
- [gemini-extension.json](gemini-extension.json)
- [packages/aws-lambda/scripts/build-zip.ts](packages/aws-lambda/scripts/build-zip.ts)
- [packages/cli/scripts/pin-chrome.ts](packages/cli/scripts/pin-chrome.ts)
- [packages/cli/src/commands/templates.test.ts](packages/cli/src/commands/templates.test.ts)
- [packages/cli/src/commands/templates.ts](packages/cli/src/commands/templates.ts)
- [packages/cli/src/docker/Dockerfile.render](packages/cli/src/docker/Dockerfile.render)
- [packages/gcp-cloud-run/Dockerfile](packages/gcp-cloud-run/Dockerfile)
- [packages/producer/tests/chat/output/output.mp4](packages/producer/tests/chat/output/output.mp4)
- [packages/producer/tests/distributed/mp4-h264-sdr/output/compiled.html](packages/producer/tests/distributed/mp4-h264-sdr/output/compiled.html)
- [packages/producer/tests/distributed/mp4-h264-sdr/output/output.mp4](packages/producer/tests/distributed/mp4-h264-sdr/output/output.mp4)
- [plugin.json](plugin.json)
- [scripts/lint-skills.test.mjs](scripts/lint-skills.test.mjs)
- [scripts/lint-skills.ts](scripts/lint-skills.ts)
- [skills/hyperframes-registry/references/contributing.md](skills/hyperframes-registry/references/contributing.md)
- [skills/media-use/audio/references/tts-to-captions.md](skills/media-use/audio/references/tts-to-captions.md)
- [skills/remotion-to-hyperframes/references/eval.md](skills/remotion-to-hyperframes/references/eval.md)
- [skills/style-sampling/references/remix.md](skills/style-sampling/references/remix.md)

</details>



## Purpose and Scope

This page describes the repository areas outside `packages/` that support documentation and registry assets, agent skills, scripts, deployment examples, and repository hygiene. The available source excerpts give detailed evidence for the agent-skill mirrors, selected scripts, and deployment examples; they do not expose the implementation details of every named directory, so this tour limits those descriptions to what the provided files establish. [`.gitignore:84-107`](), [`.gitignore:117-149`](), [`examples/k8s-jobs/Dockerfile.example:1-32`]()

Sources: [`.gitignore:84-107`](), [`.gitignore:117-149`](), [`examples/k8s-jobs/Dockerfile.example:1-32`]()

---

## Documentation and Catalog Subsystem (`docs/` and `registry/`)

The available files establish repository policies for generated documentation media and selected hosted catalog paths, but do not include the documentation configuration, registry manifest, catalog generator, or catalog-index contents. Consequently, they do not support a detailed account of documentation navigation or catalog-generation data flow. [`.gitignore:21-25`](), [`.gitignore:197-199`]()

### Directory Roles and Artifact Flow

`docs/images/` is ignored because documentation media is served from a CDN rather than committed; the ignore-file comment points to preview-generation scripts and an upload command. The ignore rules also include exceptions for selected catalog item paths under `docs/public/catalog/items/`. These rules describe repository tracking behavior, not the complete docs or catalog build pipeline. [`.gitignore:21-25`](), [`.gitignore:197-199`]()

**Diagram: Documentation-media tracking and catalog path exceptions**

```mermaid
graph TD
    A["scripts/generate-{catalog,template}-previews.ts"] -->|"Generates previews"| B["docs/images/"]
    B -->|"Ignored; CDN-served"| C["bun run upload:docs-images"]
    D["docs/public/catalog/items/**/compositions/"] -->|"Git ignore exception"| E["Tracked catalog path"]
    F["docs/public/catalog/items/*-ad/"] -->|"Git ignore exception"| E
```

Sources: [`.gitignore:21-25`](), [`.gitignore:197-199`]()

---

## Agent Skills and Plugin Mirrors (`skills/`, `.claude/`, `.agents/`)

The root plugin metadata identifies the plugin as `hyperframes`, describes its HyperFrames authoring and rendering scope, and declares version `0.9.72`. A separate Gemini extension manifest uses the same name and version. [plugin.json:1-14](), [gemini-extension.json:1-5]()

### Plugin Architecture

The repository contains `skills/` alongside `.claude/` and `.agents/` skill directories. The ignore rules explain that `.claude/` and `.agents/` are auto-discovery locations for Claude Code and Codex CLI, and describe their intended mirror relationship. Agent-installed skills are ignored by default, while selected repo-native skills and each mirror’s `README.md` are re-included. [`.gitignore:117-145`]()

The plugin metadata files provide package-level identity, not the loading or execution implementation of individual skills. The available skill reference describes a `style-sampling` workflow that reads a template under `templates/<slug>/` and follows a prescribed sequence; it does not establish that all skills share that workflow. [plugin.json:1-14](), [gemini-extension.json:1-5](), [`skills/style-sampling/references/remix.md:1-20`]()

**Diagram: Agent-facing names mapped to repository entities**

```mermaid
graph TD
    A["Claude Code"] -->|"Discovers project skills"| B[".claude/skills/"]
    C["Codex CLI"] -->|"Discovers project skills"| D[".agents/skills/"]
    B -->|"Mirrors selected repo-native skills"| E["skills/changelog-video"]
    D -->|"Mirrors selected repo-native skills"| E
    F["plugin.json"] -->|"Declares plugin name and metadata"| G["hyperframes"]
    H["gemini-extension.json"] -->|"Declares extension name and version"| G
    I["skills/style-sampling/references/remix.md"] -->|"Specifies template workflow"| J["templates/<slug>/"]
```

Sources: [`.gitignore:117-145`](), [plugin.json:1-14](), [gemini-extension.json:1-5](), [`skills/style-sampling/references/remix.md:1-20`]()

### Mirror and Tracking Policy

The ignore file makes the distinction between user-installed skills and repository-native assets explicit: it ignores content under both mirror roots, then re-includes a `README.md` and six named skill directories in each. It also ignores `skills-lock.json` and identifies two skill directories as content from other pull requests rather than skills managed here. [`.gitignore:117-149`]()

`.gitattributes` routes MP4 and MP3 assets under both mirrors through Git LFS, specifically noting media shipped with the `changelog-video` skill. This complements the ignore rules: selected skill directories are tracked, while their larger media files use LFS. [`.gitattributes:40-49`](), [`.gitignore:123-144`]()

**Diagram: Skill mirror tracking and media handling**

```mermaid
graph LR
    A["Agent-installed skills"] -->|"Ignored by default"| B[".claude/skills/"]
    A -->|"Ignored by default"| C[".agents/skills/"]
    D["Repo-native skill directories"] -->|"Re-included"| B
    D -->|"Re-included"| C
    B -->|"MP4 and MP3 routed through LFS"| E[".gitattributes"]
    C -->|"MP4 and MP3 routed through LFS"| E
```

Sources: [`.gitignore:117-149`](), [`.gitattributes:40-49`]()

---

## Automation, Safety, and Release Scripts (`scripts/`, `plans/`, `releases/`)

The provided sources show a script entry referenced by `.gitignore` for catalog and template preview generation, and a Docker build that copies and runs `scripts/rewrite-relative-import-extensions.mjs`. They do not include the implementations of those scripts or evidence about a root-level `plans/` or `releases/` directory. [`.gitignore:21-25`](), [`Dockerfile.test:122-143`](), [`examples/k8s-jobs/Dockerfile.example:142-152`]()

### Scripts and Repository Hygiene

The regression-test Dockerfile copies `scripts/rewrite-relative-import-extensions.mjs` into the build context before copying package sources and building workspace packages. The Kubernetes example likewise copies that script and runs the core package build. These references establish its use in those build workflows, but not its internal transformation behavior. [`Dockerfile.test:122-143`](), [`examples/k8s-jobs/Dockerfile.example:142-152`]()

The ignore rules identify `docs/plans/` and `docs/contracts/` as working documents that are not committed. They do not establish the status or role of a root-level `plans/` directory, nor do the supplied excerpts document a `releases/` directory. [`.gitignore:84-86`]()

Sources: [`.gitignore:21-25`](), [`.gitignore:84-86`](), [`Dockerfile.test:122-143`](), [`examples/k8s-jobs/Dockerfile.example:142-152`]()

---

## Reference Examples and Themes (`examples/`, `themes/`)

The ignore rules show that `examples/*` is ignored by default, with explicit exceptions that re-include `examples/aws-lambda`, `examples/k8s-jobs`, `examples/gcp-cloud-run`, and `examples/docs-reference-project`. They also exclude local smoke-run artifacts within the GCP Cloud Run example. [`.gitignore:97-108`]()

`examples/k8s-jobs/Dockerfile.example` documents a reference container image for non-Lambda distributed rendering. Its stated use cases include Kubernetes Jobs, AWS ECS Fargate, Google Cloud Run Jobs, Azure Container Apps Jobs, and `docker run`; adopters build the image from the repository root rather than pulling a published image. [`examples/k8s-jobs/Dockerfile.example:1-31`]()

The Dockerfile assembles a Node-based environment with system dependencies, a pinned FFmpeg build, and `chrome-headless-shell`, then installs workspace dependencies and copies source packages needed by the producer. It builds the core package before running the distributed producer primitives. [`examples/k8s-jobs/Dockerfile.example:33-47`](), [`examples/k8s-jobs/Dockerfile.example:86-123`](), [`examples/k8s-jobs/Dockerfile.example:124-152`]()

The supplied files do not describe the contents or runtime role of a `themes/` directory, so no theme implementation details can be established here. [`examples/k8s-jobs/Dockerfile.example:1-31`]()

**Diagram: Kubernetes example image build and distributed-rendering role**

```mermaid
flowchart TD
    A["Repository root"] -->|"Build context"| B["examples/k8s-jobs/Dockerfile.example"]
    B --> C["Node 22 base image"]
    C --> D["Pinned FFmpeg and chrome-headless-shell"]
    D --> E["Bun workspace dependencies"]
    E --> F["packages/core build"]
    E --> G["@hyperframes/producer/distributed"]
    G --> H["Plan"]
    G --> I["RenderChunk"]
    G --> J["Assemble"]
    H --> K["Kubernetes Jobs or other orchestrator"]
    I --> K
    J --> K
```

Sources: [`examples/k8s-jobs/Dockerfile.example:1-31`](), [`examples/k8s-jobs/Dockerfile.example:33-47`](), [`examples/k8s-jobs/Dockerfile.example:86-123`](), [`examples/k8s-jobs/Dockerfile.example:124-152`]()

---


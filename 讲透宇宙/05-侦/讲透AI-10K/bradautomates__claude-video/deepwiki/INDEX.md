# DeepWiki 索引 — bradautomates/claude-video

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-19
> 结构 21 页 · 全文 133139 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started & Installation](1.1-getting-started-installation.md)
  - [1.2 Usage Guide](1.2-usage-guide.md)
- [2 Architecture & Processing Pipeline](2-architecture-processing-pipeline.md)
  - [2.1 Orchestrator: watch.py](2.1-orchestrator-watch.py.md)
  - [2.2 Video Download: download.py](2.2-video-download-download.py.md)
  - [2.3 Frame Extraction: frames.py](2.3-frame-extraction-frames.py.md)
  - [2.4 Transcription Pipeline: transcribe.py & whisper.py](2.4-transcription-pipeline-transcribe.py-whisper.py.md)
- [3 Environment Setup & Configuration](3-environment-setup-configuration.md)
  - [3.1 Preflight System: setup.py](3.1-preflight-system-setup.py.md)
  - [3.2 Session-Start Hook](3.2-session-start-hook.md)
- [4 Plugin & Skill Integration](4-plugin-skill-integration.md)
  - [4.1 Claude Code Plugin](4.1-claude-code-plugin.md)
  - [4.2 claude.ai Skill (SKILL.md contract)](4.2-claude.ai-skill-skill.md-contract.md)
  - [4.3 Codex & Agent Skills Plugin](4.3-codex-agent-skills-plugin.md)
- [5 Build, Packaging, Release & Development](5-build-packaging-release-development.md)
  - [5.1 Skill Build Script: build-skill.sh](5.1-skill-build-script-build-skill.sh.md)
  - [5.2 CI/CD: GitHub Actions Release Workflow](5.2-ci-cd-github-actions-release-workflow.md)
  - [5.3 Testing Suite](5.3-testing-suite.md)
  - [5.4 Developer Tooling: dev-sync.sh](5.4-developer-tooling-dev-sync.sh.md)
- [6 Glossary](6-glossary.md)

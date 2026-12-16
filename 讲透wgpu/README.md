# 讲透 wgpu（gfx-rs/wgpu）

> Rust WebGPU 标准实现：wgpu-core（API 校验/资源管理）+ wgpu-hal（后端抽象：Vulkan/Metal/DX12/GLES/WebGPU）+ Naga（WGSL 着色器编译到各后端语言）。Firefox/Bevy/deno 等的生产 GPU 基座。
> 本地仓 `/usr-data/data2/repos/agent-repos/gpu/wgpu`（clone 2026-11-18 @96aaa4849，2744 文件）。

## 全链状态表

| 步骤 | 状态 | 产物 | 备注 |
|---|---|---|---|
| clone | ✅ 2026-11-18 | `/usr-data/data2/repos/agent-repos/gpu/wgpu` | clash→github.com 本体（两镜像 GnuTLS 断连）；origin 保持 canonical |
| deepwiki | ✅ 2026-11-18 | `deepwiki/`（41 页 880K，TRUE_100） | MCP 通道一次过；exit1=三级页假阴性，dw_reconcile_dir 终判 |
| understand | ⏳ | — | Rust 仓：scanner 跨 crate use 盲区，套 rust_use_rescan 配方 |
| onboarding | ⏳ | — | |
| explain | ⏳ | — | |

## DeepWiki 章节速览

1 Overview · 2 Core API（Instance/Device/Resource/Pipeline/Command/Backend Dispatch/Experimental）· 3 HAL（架构/后端实现/能力）· 4 Shader Compilation（Naga/WGSL Frontend/翻译）· 5+ 详见 `deepwiki/INDEX.md`

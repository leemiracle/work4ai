# DeepWiki 索引 — EmbarkStudios/rust-gpu

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-17
> 结构 19 页 · 全文 265066 字符

- [1 Overview](1-overview.md)
- [2 Getting Started](2-getting-started.md)
  - [2.1 Toolchain Setup](2.1-toolchain-setup.md)
  - [2.2 Creating a Shader Crate](2.2-creating-a-shader-crate.md)
- [3 Core Architecture](3-core-architecture.md)
  - [3.1 rustc_codegen_spirv](3.1-rustc-codegen-spirv.md)
  - [3.2 spirv-builder](3.2-spirv-builder.md)
  - [3.3 spirv-std](3.3-spirv-std.md)
- [4 Example Shaders](4-example-shaders.md)
  - [4.1 Sky Shader](4.1-sky-shader.md)
  - [4.2 Compute Shader](4.2-compute-shader.md)
- [5 Runner Applications](5-runner-applications.md)
  - [5.1 wgpu Runner](5.1-wgpu-runner.md)
  - [5.2 ash/Vulkan Runner](5.2-ash-vulkan-runner.md)
  - [5.3 CPU Runner](5.3-cpu-runner.md)
- [6 Advanced Topics](6-advanced-topics.md)
  - [6.1 Debugging Shaders](6.1-debugging-shaders.md)
  - [6.2 SPIR-V Validation](6.2-spir-v-validation.md)
  - [6.3 Contributing to rust-gpu](6.3-contributing-to-rust-gpu.md)

## 附：结构清单外的页
- [ABI Translation](x1-abi-translation.md)
- [Code Generation](x2-code-generation.md)
- [Linker and Optimization](x3-linker-and-optimization.md)
- [Ray Tracing](x4-ray-tracing.md)

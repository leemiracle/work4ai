# 讲透gpt-oss

> openai/gpt-oss @7b58334（2026-11-13 全链收官）
> 定位：OpenAI 开放权重模型（gpt-oss-20b/120b，MXFP4 MoE）官方推理 cookbook——Python 多后端 + Metal C 运行时 + Responses API 参考服务器。

## 全链状态

| 阶段 | 状态 | 产物 |
|---|---|---|
| understand 图谱 | ✅ 481 节点 / 870 边 / 16 层 / 16 步 tour，validator 0 issues 0 warnings | 仓内 `.understand-anything/knowledge-graph.json`，fingerprints 152 文件基线@7b583341 |
| ONBOARDING | ✅ 7712 字符（含空格）/ 64 锚 / 10 节 | `onboarding/ONBOARDING.md` |
| explain | ✅ 6 篇，含空格 2157-2389 字符/篇，锚 92 个全好（终验 0 真坏） | `explain/01-06` |

## explain 索引

1. `explain/01-harmony-tokenizer-chat.md` — o200k_harmony 分词器（30 行）与 chat.py：Harmony 协议 token 层
2. `explain/02-torch-reference-model.md` — 纯 PyTorch 参考实现与惰性 safetensors/MXFP4 权重加载
3. `explain/03-responses-api-server.md` — FastAPI Responses API 服务器与六后端适配器契约
4. `explain/04-metal-context-process-tokens.md` — context.c:199-773 单函数前向引擎（prefill/sampling/perplexity 三模式）
5. `explain/05-metal-kernel-dispatch-objc.md` — metal-kernels.c 27 调度函数 + metal.m ObjC 桥接
6. `explain/06-tools-and-tests.md` — 参考工具集（simple_browser/apply_patch/docker）与 conftest 夹具链

## 源码级勘误与甄别

- **"三后端"与"六后端"是两个口径**：generate.py 的 torch/triton/vllm 三后端延迟导入（match-case 内 from import）；responses_api/inference/ 是六后端（+stub/ollama/transformers）
- **Metal kernel 三种计数**：14 个 .metal 源文件 / 27 个 encode_launch_* 调度函数（metal-kernels.c）/ 25 个 kernel-args 参数结构（kernel-args.h）——"16 metal kernel"说法不成立
- **ObjC 桥接实测 19 个** gptoss_metal_* 函数（metal.m，非 18）：device 3+library 2+function 2+buffer 3+command_queue 2+command_buffer 6+get_core_count 1
- **process_tokens 在 context.c:199-773**（约 575 行），不在 generate.c——同名 generate.c 是 C 命令行 demo；三模式参数注释钉版 :194-197
- **PEP 517 双模构建**：backend.py 默认 setuptools 纯 wheel（PyPI 拒收 linux_x86_64 tag），GPTOSS_BUILD_METAL=1 切 scikit-build-core——pyproject.toml:35-36 backend-path=_build
- **CI 发布零凭据**：CI.yml:56-58 Trusted Publishing 走 OIDC，无 pypi_token/username/password，attestations 默认开
- **conftest 集中夹具链**：test_api_endpoints 六组测试的夹具全在 tests/conftest.py（harmony_encoding→mock_infer_token→api_client 三级），测试文件不自带
- **model.c mmap 双区**：词表区 :247/权重区 :275 页对齐只读映射，:115-122 逐字节校验 `GPT-OSS ` 魔数

## 流水线备注

- 批产物 15/15（工人：Metal C 运行时 scanner 全盲手扫 42 条 include；vllm 第三方误解析 drop；13 条注册 drop 含 torch 延迟导入门禁）
- merge 3 条前缀错位悬空边手工回补（file:→config: 形态，CMakeLists/pyproject 目标）
- 字数口径双轨：explain 验收=含空格总字符（六篇全 ≥2000）；ONBOARDING 7712 含空格

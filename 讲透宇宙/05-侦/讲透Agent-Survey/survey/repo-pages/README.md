# 仓一页（47 篇）· 一个 agent 仓一页纸

> **一句话**：给本机「有深资产、但没有导航页」的 47 个 agent 仓各写一页——**为什么值得看／关键机制／已知问题与边界／去哪读**，每条带可回源的锚。让另一个 agent 不读上万字的 ONBOARDING／explain／CAPABILITY 就能判断「这个仓值不值得看、去哪读」。只转述本机已有材料，不做新研究。
> 数据截止 2026-12-10。★／深度／图谱数取自 `REPOS.tsv`（深度档：A 深研＝有审计卡／模式卡／能力卡；B＝有 understand 图谱；C＝只有知识层）。每页第 5 节列了读过的源件与锚根路径。
> 47 篇合计 286713 字节、1086 个锚。机检：`python3 tools/build_landscape.py --check-repo-pages`（结构／引言块事实对仓表／锚越界），现行 `PASS FAIL=0`。

## 怎么用

- **知道仓名**：在下表或 `REPOS.tsv` 里按 slug 找；文件名是 `<owner>__<repo>.md`。
- **不知道仓名、只知道需求**：先看 `topics/README.md`「怎么选篇」进对应主题分册，分册第 4 节会指到这里的页。
- **要判一个仓「现在有没有图谱文件」**：看 `REPOS.tsv` 的 `kg_path` 列，别只看页里的图谱数（那是生成时刻的快照）。
- **只有图谱、没有 onboarding／explain 的仓**（symphony、nanobot、owl、page-agent、trae-agent…共 38 个）：看 `graph-only.md`——是什么、图谱多大、去哪读；里面点名了 14 个值得升档写整页的，和 4 个当初被筛选条件漏掉的。
- 已有审计卡／模式卡 digest 的仓（codex、deepseek-harness、pi-mono、qda、三框架对照等）不在这里——它们在 `aiplus/agentic-books/_kb/digest/`。
- **要按设计维度（D1–D14）横向比这些仓**：看 `../SELECT-EVIDENCE.md`——11 个对象给逐维的源件行号，20 个只有仓一页的对象给页内「关键机制」条目的维度归类。

## 按主题选页

1. **编码 agent 与 harness 产品**（14）：[openclaw/openclaw](openclaw__openclaw.md) · [affaan-m/ECC](affaan-m__ECC.md) · [affaan-m/everything-claude-code](affaan-m__everything-claude-code.md) · [NousResearch/hermes-agent](NousResearch__hermes-agent.md) · [anomalyco/opencode](anomalyco__opencode.md) · [sst/opencode](sst__opencode.md) · [ultraworkers/claw-code](ultraworkers__claw-code.md) · [aaif-goose/goose](aaif-goose__goose.md) · [mattpocock/skills](mattpocock__skills.md) · [Leonxlnx/taste-skill](Leonxlnx__taste-skill.md) · [NVIDIA/skills](NVIDIA__skills.md) · [f/prompts.chat](f__prompts.chat.md) · [OpenHands/OpenHands](OpenHands__OpenHands.md) · [SWE-agent/SWE-agent](SWE-agent__SWE-agent.md)
2. **抓取、检索与 RAG 底座**（3）：[firecrawl/firecrawl](firecrawl__firecrawl.md) · [Tencent/WeKnora](Tencent__WeKnora.md) · [HKUDS/RAG-Anything](HKUDS__RAG-Anything.md)
3. **框架、协议与开发方法**（12）：[modelcontextprotocol/modelcontextprotocol](modelcontextprotocol__modelcontextprotocol.md) · [a2aproject/A2A](a2aproject__A2A.md) · [agentsmd/agents.md](agentsmd__agents.md.md) · [agentgateway/agentgateway](agentgateway__agentgateway.md) · [theagentrouter/agent-router](theagentrouter__agent-router.md) · [openai/swarm](openai__swarm.md) · [langchain-ai/langchain](langchain-ai__langchain.md) · [huggingface/smolagents](huggingface__smolagents.md) · [NirDiamant/agents-towards-production](NirDiamant__agents-towards-production.md) · [OthmanAdi/planning-with-files](OthmanAdi__planning-with-files.md) · [different-ai/openwork](different-ai__openwork.md) · [Significant-Gravitas/AutoGPT](Significant-Gravitas__AutoGPT.md)
4. **研究与垂直领域**（4）：[bytedance/deer-flow](bytedance__deer-flow.md) · [HKUDS/AI-Trader](HKUDS__AI-Trader.md) · [HKUDS/ViMax](HKUDS__ViMax.md) · [openJiuwen-ai/jiuwenswarm](openJiuwen-ai__jiuwenswarm.md)
5. **浏览器与 GUI 操作**（8）：[browser-use/browser-use](browser-use__browser-use.md) · [browser-use/browser-harness](browser-use__browser-harness.md) · [browser-use/web-ui](browser-use__web-ui.md) · [browser-use/video-use](browser-use__video-use.md) · [browser-use/workflow-use](browser-use__workflow-use.md) · [browser-use/macOS-use](browser-use__macOS-use.md) · [zai-org/Open-AutoGLM](zai-org__Open-AutoGLM.md) · [browser-use/jev-ultrafast](browser-use__jev-ultrafast.md)
6. **安全、评测与记忆**（6）：[NVIDIA/SkillSpector](NVIDIA__SkillSpector.md) · [NVIDIA/SkillEvaluator](NVIDIA__SkillEvaluator.md) · [NVIDIA/G-Assist](NVIDIA__G-Assist.md) · [NVIDIA/NeMo-Agent-Toolkit](NVIDIA__NeMo-Agent-Toolkit.md) · [libingzheren/Jev-Mem](libingzheren__Jev-Mem.md) · [DietrichGebert/ponytail](DietrichGebert__ponytail.md)

## 四十七页一览（机算表）

<!-- AUTO-TABLE-BEGIN（由 repo-pages/_INDEX.tsv 生成；改页面后重跑 --check-repo-pages 再刷新本表） -->
| 批 | 仓 | 深度 | ★ | 行数 | 字节 | 锚数 | 机检 WARN |
|---|---|---|---|---|---|---|---|
| A1 | [openclaw/openclaw](openclaw__openclaw.md) | A | 393384 | 44 | 6417 | 28 | 0 |
| A1 | [affaan-m/ECC](affaan-m__ECC.md) | A | 302119 | 45 | 6549 | 27 | 0 |
| A1 | [affaan-m/everything-claude-code](affaan-m__everything-claude-code.md) | A | 299927 | 45 | 6492 | 31 | 2 |
| A1 | [NousResearch/hermes-agent](NousResearch__hermes-agent.md) | A | 258554 | 46 | 6492 | 26 | 1 |
| A1 | [anomalyco/opencode](anomalyco__opencode.md) | A | 226512 | 46 | 6596 | 24 | 0 |
| A1 | [sst/opencode](sst__opencode.md) | A | 225657 | 47 | 6766 | 30 | 0 |
| A1 | [firecrawl/firecrawl](firecrawl__firecrawl.md) | A | 201345 | 46 | 6404 | 30 | 2 |
| A1 | [ultraworkers/claw-code](ultraworkers__claw-code.md) | A | 194966 | 45 | 6483 | 11 | 10 |
| A2 | [Significant-Gravitas/AutoGPT](Significant-Gravitas__AutoGPT.md) | A | 187819 | 43 | 6598 | 28 | 2 |
| A2 | [f/prompts.chat](f__prompts.chat.md) | A | 176611 | 44 | 6488 | 30 | 5 |
| A2 | [DietrichGebert/ponytail](DietrichGebert__ponytail.md) | A | — | 42 | 6445 | 24 | 4 |
| A2 | [mattpocock/skills](mattpocock__skills.md) | B | 306683 | 44 | 6245 | 22 | 4 |
| A2 | [browser-use/browser-use](browser-use__browser-use.md) | B | 120873 | 46 | 6490 | 28 | 1 |
| A2 | [Leonxlnx/taste-skill](Leonxlnx__taste-skill.md) | B | 105603 | 44 | 6373 | 24 | 1 |
| A2 | [OpenHands/OpenHands](OpenHands__OpenHands.md) | B | 93366 | 44 | 6377 | 22 | 10 |
| A2 | [bytedance/deer-flow](bytedance__deer-flow.md) | B | 85296 | 45 | 5905 | 23 | 8 |
| A3 | [aaif-goose/goose](aaif-goose__goose.md) | B | 56513 | 45 | 6398 | 22 | 1 |
| A3 | [Tencent/WeKnora](Tencent__WeKnora.md) | B | 37342 | 45 | 6305 | 23 | 6 |
| A3 | [browser-use/video-use](browser-use__video-use.md) | B | 30114 | 45 | 6305 | 24 | 2 |
| A3 | [OthmanAdi/planning-with-files](OthmanAdi__planning-with-files.md) | B | 27750 | 44 | 6236 | 23 | 4 |
| A3 | [zai-org/Open-AutoGLM](zai-org__Open-AutoGLM.md) | B | 26584 | 41 | 6302 | 23 | 5 |
| A3 | [a2aproject/A2A](a2aproject__A2A.md) | B | 26518 | 43 | 5811 | 18 | 4 |
| A3 | [NVIDIA/SkillSpector](NVIDIA__SkillSpector.md) | B | 25738 | 45 | 6427 | 24 | 2 |
| A3 | [agentsmd/agents.md](agentsmd__agents.md.md) | B | 25469 | 44 | 6038 | 24 | 2 |
| A4 | [HKUDS/RAG-Anything](HKUDS__RAG-Anything.md) | B | 24507 | 44 | 5425 | 21 | 3 |
| A4 | [browser-use/jev-ultrafast](browser-use__jev-ultrafast.md) | B | 23899 | 44 | 5313 | 22 | 3 |
| A4 | [HKUDS/AI-Trader](HKUDS__AI-Trader.md) | B | 23195 | 44 | 5675 | 24 | 1 |
| A4 | [openai/swarm](openai__swarm.md) | B | 22130 | 44 | 5609 | 20 | 6 |
| A4 | [NirDiamant/agents-towards-production](NirDiamant__agents-towards-production.md) | B | 21891 | 41 | 5223 | 16 | 1 |
| A4 | [SWE-agent/SWE-agent](SWE-agent__SWE-agent.md) | B | 20790 | 45 | 5409 | 21 | 0 |
| A4 | [browser-use/browser-harness](browser-use__browser-harness.md) | B | 19052 | 44 | 5220 | 21 | 2 |
| A4 | [browser-use/web-ui](browser-use__web-ui.md) | B | 16650 | 43 | 5497 | 19 | 2 |
| A5 | [HKUDS/ViMax](HKUDS__ViMax.md) | B | 12878 | 42 | 5836 | 17 | 4 |
| A5 | [openJiuwen-ai/jiuwenswarm](openJiuwen-ai__jiuwenswarm.md) | B | 8564 | 42 | 6331 | 20 | 3 |
| A5 | [NVIDIA/skills](NVIDIA__skills.md) | B | 3785 | 42 | 6396 | 21 | 6 |
| A5 | [NVIDIA/NeMo-Agent-Toolkit](NVIDIA__NeMo-Agent-Toolkit.md) | B | 2688 | 44 | 6462 | 20 | 1 |
| A5 | [NVIDIA/SkillEvaluator](NVIDIA__SkillEvaluator.md) | B | 612 | 45 | 6474 | 18 | 8 |
| A5 | [NVIDIA/G-Assist](NVIDIA__G-Assist.md) | B | 252 | 46 | 6499 | 26 | 3 |
| A5 | [libingzheren/Jev-Mem](libingzheren__Jev-Mem.md) | B | 250 | 47 | 6499 | 29 | 5 |
| A5 | [theagentrouter/agent-router](theagentrouter__agent-router.md) | B | — | 46 | 6488 | 23 | 2 |
| A6 | [modelcontextprotocol/modelcontextprotocol](modelcontextprotocol__modelcontextprotocol.md) | B | — | 45 | 6447 | 21 | 1 |
| A6 | [browser-use/workflow-use](browser-use__workflow-use.md) | B | — | 46 | 6192 | 23 | 3 |
| A6 | [browser-use/macOS-use](browser-use__macOS-use.md) | B | — | 43 | 5562 | 26 | 0 |
| A6 | [agentgateway/agentgateway](agentgateway__agentgateway.md) | B | — | 46 | 6774 | 32 | 3 |
| A6 | [langchain-ai/langchain](langchain-ai__langchain.md) | B | 149429 | 41 | 4778 | 18 | 2 |
| A6 | [huggingface/smolagents](huggingface__smolagents.md) | B | 30346 | 43 | 4917 | 22 | 0 |
| A6 | [different-ai/openwork](different-ai__openwork.md) | C | 24320 | 41 | 4745 | 17 | 2 |
<!-- AUTO-TABLE-END -->

## 哪些页材料薄

- **只有 DeepWiki 知识层、没有 onboarding／explain**：langchain、smolagents、openwork（最后一页连图谱都没有，仓表深度 C）。
- **深资产目录没有 README 状态表**：RAG-Anything、AI-Trader、jev-ultrafast、browser-harness、web-ui、workflow-use、macOS-use、ViMax、jiuwenswarm（页面以 ONBOARDING＋explain 成页）。
- **docs 型小仓**：A2A、agents.md（源件天然少）。
- **源件之间口径冲突——8 处，2026-12-10 已回源码裁决**（各仓克隆的 HEAD 与图谱 commit 相同；页内对应句子标「回源码核」）。其中 7 处是写作审查挂起的，第 2 处是页面自己挂的：

  1. **agentgateway 的 legacy-rmcp 不进生产**：旧版 0.10.0 挂在 `[dev-dependencies]` 下（`crates/agentgateway/Cargo.toml:230`），全仓只有测试模块 `src/mcp/mcp_tests.rs` 引用它；生产 `src/mcp/sse.rs:9` 导入的是 3.1.0 的 `rmcp`。README 的「测试基建」成立，ONBOARDING 的「生产代码用旧版」不成立。
  2. **agentgateway 的 provider 家数（24／9）**：UI `providerNames` 24 项（`ui/src/config.ts:47-72`），其中 9 项在 `coreProviderNames`；CRD 的 `ExactlyOneOf` 9 项（`controller/api/v1alpha1/agentgateway/agentgateway_backend_types.go:215`）是 `LLMProvider` 必须恰好设一个的配置类型。两个数各算各的枚举，不矛盾。
  3. **ECC 的 StateStore 方法数（101／87／92）**：`ecc2/src/session/store.rs:158-4217` 的 `impl StateStore` 共 101 个 fn＝87 个 pub＋14 个私有；全文件 pub fn 92，另 5 个在 `impl DaemonActivity`（:98 起）。101 数的是全部 fn，87／92 只数 pub——三个数都对，引用时带数法。
  4. **anomalyco/opencode 的新包数＝11**：与上游 sst/opencode@031f82a 的 `packages/` 逐目录比对，新目录 11 个（cli、client、codemode、effect-sqlite-node、httpapi-codegen、protocol、schema、sdk-next、server、session-ui、tui）且全带 `package.json`；26−15＝11 亦吻合。ONBOARDING 的 12 把上游已有的 `effect-drizzle-sqlite`、`script` 算成新包，又漏了 `tui`。
  5. **sst/opencode 的磁带数（45／40）与遗留数（23／30→25）**：`packages/llm/test/fixtures/recordings/` 实有 40 个 json、11 个子目录——说「llm 磁带」用 40；全仓三个 recordings 目录合计 45（llm 40＋opencode 3＋http-recorder 2），README 的 45 没写口径。**遗留数是 25**（2026-12-10 按源码规则静态推导，未跑测试）：磁带名＝`options.cassette ?? ${prefix}/${options.id ?? kebab(name)}`（`packages/llm/test/recorded-utils.ts:52-56`；golden 用例的 id＝`kebab(target.name)-scenarioId`，`recorded-golden.ts:77`），回放模式下盘上没有对应文件就 `test.skip`（`recorded-runner.ts:73-74`）。把 7 个消费文件的期望名 43 条（golden 表 18 个 target→35 条，其余 6 个文件→8 条）与盘上 40 枚对照：**活跃 15／遗留 25／期望而缺失 28**（三份名单在 `tools/evidence/opencode-cassettes-20261210.json`）。两份源件都不成立——ONBOARDING 的「23 枚遗留」实为 25：`anthropic-messages` 下两条带 `-with-default-patch`／`-without-patch` 后缀的磁带已无测试引用（该文件现行用例名是 `rejects malformed assistant tool order`，`anthropic-messages.recorded.test.ts:37`，对应的磁带盘上没有）；explain 的「活跃 10／遗留 30／缺失 9」期望集只有 19 条；它说解析的是「所有 recorded 测试」，而 `provider/bedrock-converse.test.ts:587-651` 这组用例的**文件名不带 `.recorded`**——按文件名找会漏掉，这 3 枚 `bedrock-converse/*` 磁带其实是活的。另两个目录：opencode 包 4 条用例在盘 3 枚（缺 `session/native-openai-tool-loop`），http-recorder 的 2 枚都被 `record-replay.test.ts:32`、`:235` 引用。
  6. **AI-Trader 的表数＝49**：`service/server/database.py` 建表 50 条、去重 49 张（`challenge_trades` 在迁移块里重建一次）；迁移脚本 `TABLE_ORDER`（`service/server/scripts/migrate_sqlite_to_postgres.py:32-55`）的 22 张全在其内，另 27 张不在迁移清单。表数取 49，「迁移脚本才是权威快照」不成立。
  7. **mattpocock/skills 的八术语成立**：`skills/engineering/improve-codebase-architecture/LANGUAGE.md:7-32` 依次是 Module／Interface／**Implementation**／Depth／Seam／Adapter／Leverage／Locality——源件括号里漏列的是 Implementation。
  8. **AutoGPT 的「799 行」指文件**：`autogpt_platform/backend/backend/blocks/_base.py` 全文件 799 行，`class Block` 占 :456–:795，:799 是模块级别名；页面的归属写法成立。

## 验收（2026-12-10）

- **机检**：`--check-repo-pages` → `PASS FAIL=0 WARN=137 files=47`（WARN 主体是「§4 表里 a＋b 双路径全角加号切不开」「源件内嵌的仓内源码路径」两类误报，另有若干「源件清单不足 3 件可解析」）。
- **独立审查（逐锚语义，三个审查员）**：合计抽 657 条锚——支撑 616／部分 40／死锚 1；**P0 1**（firecrawl 页把「消费者已裁、夹具保留」写反）／**P1 14**（WeKnora 页七条锚整体错位、把源件疑问句当事实、限定词收窄、页面自行调和矛盾源件）／**P2 80**（多为一条多分句只给部分锚）。全部发回原工人逐条处置；主会话抽验处置结果（两组 P0／P1 各处与换过的锚）全部成立。
- **主会话早期抽读**：openclaw 页 6 处锚 5 处逐字成立（1 处落在标题行，已改）；四页「最有把握」的锚 4/4 成立。
- **写作期纠正过的系统性问题**：转述源码标记时写出「TODO」四个字母；裸写 `ONBOARDING.md` 机检解析不到（要带 `onboarding/` 前缀）；清单里一个深资产目录写错（Open-AutoGLM，实在 `实战案例-Open-AutoGLM手机Agent/`）。

## 口径与维护

- 页面只转述源件，未重跑任何基准；源件里内嵌的仓内源码锚（`xxx.ts:123`）是源件写手的核实结果，页面照抄未重验。
- 页内标「回源码核（12-10）」「已回源码核」的句子例外：2026-12-10 主会话回到各仓克隆读源码定论（只读，未改任何仓），裁决全文见上面「哪些页材料薄」末条。
- ★／深度／图谱数／页数来源 `REPOS.tsv` 第 4／21／18-19／14 列；仓表重算后引言块会过期——改完重跑 `--check-repo-pages`（引言块与仓表逐字比对，不符即 FAIL）。
- 新增仓一页：在 `seed/repo-pages-list.tsv` 加一行（slug｜批｜深资产目录｜DeepWiki 目录｜备注，目录相对 `/data/usershare/ai/work4ai/`），照 `tools/TASKBOOK-repo-pages.md` 的六节结构写，再往 `seed/units-seed.tsv` 登记。

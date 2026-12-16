# 讲透 ECC（队列 driver #3 · 2026-11-20）

> affaan-m/ECC @8ad4151（2026-06-09）· 292793★ · Claude Code 配置聚合仓（everything-claude-code 改名前原仓）
> understand 全链：图谱在仓内 `.understand-anything/knowledge-graph.json`

## 状态表

| 阶段 | 状态 | 产出 |
|---|---|---|
| 裁剪 | ✅ 差异化策略：179 同名技能裁（知识在姊妹仓图谱）+82+x-api 独有保 → 536 文件 | `.understandignore` |
| prepare | ✅ 37 批/536 文件 | batches.json |
| 批分析 | ✅ 13 组 worker 零事故 | 37 批产物 |
| merge | ✅ 1836n/2770e **零 drop 零悬空** | assembled-graph.json |
| layers/tour | ✅ 16 层/16 步/536 全覆盖 | layers.json/tour.json |
| finalize | ✅ 双 validator 0/0+fingerprints 536@8ad41510 | knowledge-graph.json |
| onboarding | ✅ 8 节 9878 字符/64 锚 | onboarding/ONBOARDING.md |
| explain | ✅ 12 篇 58818 字符/711 锚 | explain/01-12 |
| **能力卡** | ✅ CAPABILITY 25 条（a6/b5/c4/d4/e6）+9/10 直列 5 | CAPABILITY.md+CAPABILITY-SKILL-CANDIDATES.md |

## 裁剪决策（姊妹仓差异化）

ECC 与 everything-claude-code 同源（改名史：pyproject URL 指旧仓名）。**skills 262 中 179 与姊妹仓同名→裁**（知识已在姊妹仓图谱），82+x-api 独有保留；编辑器镜像 8 群+配方层+docs/tests/assets 同 v3 策略。聚焦：src/llm Python LLM 抽象层（本仓独有）+ecc2 Rust v2 巨文件群+独有技能生态。

## 勘误清单（源码级，写作链三十七处修正精选）

1. **"83 独有"实为 82+x-api**：ignore 清单 178 条漏裁 x-api（ECC 版多 4 行 drift）；"注释 179 是笔误"勘误被再反转——注释才是对的
2. **"manager 4 倍演进"实为 2.5 倍**（8190/3249）；4.6× 是 main.rs（12595/2749）
3. "七命令树"实为 6 个 clap Subcommand+顶层 32 命令；巨型 match 1398 行（main.rs:1359-2757）
4. **manifest 与 ignore 口径分裂**：healthcare 四件被 .understandignore:115-118 忽略但被 manifests security 模块策展（install-modules.json:325）
5. **configures 33 条非 12**（33 个 openai.yaml→SKILL.md 一一对应）；depends_on 38 条
6. homelab 三厚卡在 manifest 零命中（策展层与内容厚度倒挂）；pihole 同卡自相矛盾（.home.lan vs home.arpa :195-198 vs :267）
7. **v1 勘误在 v2 兑现**：agent_program 从只认 claude 扩为四 harness+可配置 runner（manager.rs:2329-2345 附回归测试）；但 Stop 6 条 2KB inline 残留依旧（hooks.json:267/279/290）
8. PyPI openai 假边（scanner 把外部包解析为项目内 src/llm/providers/openai.py）
9. **假匹配拦截家族**：技能名在 commit 示例文本/GitHub URL/仓库名/清单数据值/指引文本——名字命中≠引用须消费链实证
10. 跨 harness 副本世代差精确化：everything-claude-code 双副本 442 行 diff 28 行 8 处；mle-workflow 仅第 4 行不同；漂移系统性
11. parseArgs 32 文件私有实现+runCommand 6 处语义分叉（null vs throw；utils.js:414 白名单版存在未被复用）
12. lifecycle 九态非八态；session-adapters 四后端；ci 域零项目内 require（比宣称更自包含）
13. angular 36 链接=35 文件（signal-forms.md 双链）；VALID_EVENTS 18（sed 切片丢首行险误 17）

## 深读发现精选

- **src/llm Python 抽象层**（本仓独有）：6 provider 类 5 注册链+统一 interface+5 错误子类
- **ecc2 Rust v2**：四 harness 支持+可配置 runner（v1→v2 演进审计范式）
- **worktree 九态分类机**（STATES Object.freeze）+可注入 git 层
- **mcp-inventory 三 reader+canonical 归一层**（claude-code/codex/opencode 三格式归一）
- **技能依赖图**：brand-voice 枢纽/mle-workflow→11 技能生态映射表 L44-63
- 薄卡+厚参考结构（angular-developer 35 references）

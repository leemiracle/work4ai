# 讲透 everything-claude-code（队列 driver #2 · 2026-11-19~20）

> affaan-m/everything-claude-code @1b3ccb85（2026-04-08）· 306217★ · Claude Code 配置与技巧聚合仓
> understand 全链：图谱在仓内 `.understand-anything/knowledge-graph.json`

## 状态表

| 阶段 | 状态 | 产出 |
|---|---|---|
| 裁剪 | ✅ 三轮收敛 1916→570 文件（83→64→41 批） | `.understandignore` v3 |
| prepare | ✅ 41 批/570 文件，importMap 92/570（JS 部分工作） | batches.json |
| 批分析 | ✅ 9 组 worker（1 次 1308 墙复活零损失） | 41 批产物 |
| merge | ✅ 1524n/2126e（1 条前缀错位边手术回补） | assembled-graph.json |
| layers/tour | ✅ 16 层/15 步/570 全覆盖 | layers.json/tour.json |
| finalize | ✅ 双 validator 0/0+fingerprints 570@1b3ccb85 | knowledge-graph.json |
| onboarding | ✅ 8 节 10012 字符/38 锚（三口径大勘误） | onboarding/ONBOARDING.md |
| explain | ✅ 12 篇 59822 字符/349 锚（假勘误反转 1 处） | explain/01-12 |
| **能力卡** | ✅ CAPABILITY 25 条（a6/b5/c4/d5/e5）+9/10 直列 6 | CAPABILITY.md+CAPABILITY-SKILL-CANDIDATES.md |

## 裁剪决策（41 批硬预算）

三轮收敛：v1 标准裁剪 1039 文件 83 批超预算 → v2 裁编辑器适配镜像群（.cursor 67/.opencode 77/.kiro 85/.codex 5/.codebuddy 6/.github 12=252 同构文件）64 批仍超 → **v3 终版再裁 prompt 配方层（/commands/79+/rules/89+/agents/47+/contexts/3 纯 md）→ 570 文件 41 批**，聚焦真代码层 scripts+skills+ecc2+.claude+hooks。配方层留待增补轮（价值=斜杠命令与规则文本，非代码结构）。

## 勘误清单（源码级）

1. **技能数三口径打架**：plugin.json:5 宣传 156（过期）vs 磁盘实测 181（WORKING-CONTEXT.md:13 唯一活口径）vs .gemini 142——以 181 为准
2. **hooks.json 实 31 条目**（30 本地+1 npx；构成=17 直连包装+7 inline 自举壳+2 bash+4 裸+1 npx）非 tour 所称 27；**bash `!` history expansion 事故只修了 SessionStart，Stop 6+SessionEnd 1 条仍 2KB inline `node -e` 同坑残留**
3. **技能宣称 vs 实现差集**：SKILL.md 三步流 vs evaluate-session.js:85-98 零提取（只数 user 消息打日志）；config.json 8 键仅 2 键被消费；continuous-learning v2 observer 默认 enabled:false（架构核心卖点默认不闭环）
4. **suggest-compact 命名漂移**：SKILL.md 三处写 .js 实为 .sh（照文档配 hook 会 file not found）
5. **ecc2 agent 类型宣称超前**：CLI 帮助十余处 "claude, codex, custom"，agent_program（manager.rs:812-817）只认 claude 其余 bail
6. **安装帮助滞后**：install-apply.js:29-32 列 3 target，SUPPORTED_INSTALL_TARGETS 实 7（install-manifests.js:7）
7. **schema 七真三虚**：package-manager/plugin/provenance 三件零代码引用（纯声明性）
8. **镜像漂移 10+2**（.agents/skills 全树 md5 对比实测）：strategic-compact 落后 28 行/video-editing fal API 参数改名两代并存（app_id/input_data vs model_name/input）/tdd-workflow 缺 Git Checkpoints
9. ecc-tools.json generatedBy=外部服务非 scripts/ecc.js（grep 零引用）
10. ratatui 版本漂移（research md 记 0.29 实 Cargo.toml 0.30）；remotion 宣称 29 rules 实 28 条链接；ck 注释宣称 SKILL ~50 行实测 147
11. manim "Optimimize" 错别字不存在（假勘误字节级反转删除）——小勘误必须 grep|cat -A 确认

## 深读发现精选

- **ecc2=Rust v2 重写**：manager.rs 3249 行/dashboard.rs 4359 行单体大文件风格，编排控制平面
- **skills/hooks 可靠性二分**：全仓哲学——skills 50-80% 可靠（LLM 判卷补差）vs hooks 100%（失败即透传）
- **LLM 判卷骨架**：classifier.py 85 行四步（模板替换→`claude -p` haiku→fence 剥离→容错解析）可搬
- **gacha 五维池** 40×20×20×20×25=800 万与宣称精确吻合

# 讲透 ponytail（队列 driver #8 · 2026-11-21 · 微仓从简档）

> DietrichGebert/ponytail @96608e0（2026-10-29）· 194966★ · 20+ 宿主分发的 agent 行为注入插件包（npm @dietrichgebert/ponytail v5.3.3）
> understand 全链：图谱在仓内 `.understand-anything/knowledge-graph.json`

## 状态表

| 阶段 | 状态 | 产出 |
|---|---|---|
| 裁剪 | ✅ 92 扫描文件微仓（标准裁剪） | `.understandignore` |
| prepare | ✅ 12 批/92 文件 | batches.json |
| 批分析 | ✅ **一组 worker 全做 12 批**（微仓模式） | 12 批产物 |
| merge | ✅ 184n/307e 零 drop | assembled-graph.json |
| layers/tour | ✅ 12 层/12 步/92 全覆盖 | layers.json/tour.json |
| finalize | ✅ 双 validator 0/0+fingerprints 92@96608e07 | knowledge-graph.json |
| onboarding | ✅ 8 节 12845 字符/124 锚 | onboarding/ONBOARDING.md |
| explain | ✅ 6 篇微仓档 29493 字符/128 锚（129 全界内零坏） | explain/01-06 |
| **能力卡** | ✅ CAPABILITY 18 条（a5/b3/c3/d3/e4）+9/10 直列 4 | CAPABILITY.md+CAPABILITY-SKILL-CANDIDATES.md |

## 勘误清单

1. **定性修正**：ponytail 非单纯 Claude Code 配置仓——是 20+ 宿主分发的 agent 插件包（hooks 双形态+Hermes Python 入口+Pi ESM 扩展）
2. **宿主口径三重**：README 徽章 20 vs INSTALL 实数 29 点名（17 专节+3 嵌套+兜底 9）vs ONBOARDING 约 26——按可复核枚举 29 为准
3. band CSV 实 16 列非 15（tr 现场计数）；INSTALL 21 个 ## 非 22（H1 混入）
4. **i18n 四语无 CI 锁**纯约定同步（与规则/版本机器锁对照——治理配比观察）
5. **onboard_prep tour title 硬索引坑**：tour 字段 name vs title 致 KeyError（finalize 内置 validator 不查——修复项落 pipeline-bin）
6. importMap 13/92 四类盲区（动态子进程依赖/type-only/bare re-export/硬编码路径运行时读取）

## 深读发现精选

- **canonical 三档锁分级**：字节锁（规则副本）+版本七文件锁（+release tag 外锚）+i18n 纯约定——按内容风险分级治理
- **钩子进程生存三契约**（stdin 1s ref'd 兜底/fs.writeSync/fail-open——#443/#790/#1043/#658 四事故存档）
- **常驻注入 prompt cache 经济学**（三宿主三策殊途同归——pre_llm_call 稳定重注入）
- **版本集体 stale 互检教训**（#260/#262：互检通过≠内容新鲜——外部锚点方法论）
- env 指纹互斥判定+六形状输出方言矩阵；createRequire 跨语言共享层桥接

# 讲透名校课程 台账（PROGRESS）

任务源：用户令 2026-11-22 20:12（bulletin.stanford.edu CS 本科课程详解落 work4ai + 斯坦福数学；20:13 追加 CMU 数学+CS+AI；恢复会话再纳入 MIT）。经历两次死机（20:34 第 8 次 / 会话中断）+ 三会话接力（4a62acfa 死前 195+205 门 → cc98c58f 重抓斯坦福+MIT+启动 CMU → a053338c 升级 fetch_mit/fetch_stanford → d046ad76 本会话收官）。

## 终态产物（data/ + 根目录）

| 产物 | 状态 | 说明 |
|---|---|---|
| data/stanford_courses.json | ✅ 506 门 | ExploreCourses 官方 API（CS 373+MATH 133），字段 13 项含 prereq/terms/url/ug_reqs |
| data/mit_courses.json | ✅ 656 门 | catalog.mit.edu 官方（6:457+18:199），U299/G276；**联合课真描述 625/656（95%）** |
| data/mit_alias_targets.json | ✅ | [J] 联合课主开课系映射 |
| data/cmu_courses.jsonl | ✅ 1473 门 | ScottyLabs API 号段扫描（10 系号段 ×100-999），断点=done_ids+misses 幂等续跑；err 84 个补扫完成 |
| data/cmu_courses.json | ✅ 1473 门 | 结构化版（prereq 内部 5 位码已解码为课号） |
| STANFORD-CS.md | ✅ 373 门 | 全目录表+逐课官方描述+文首 Track 制导读 |
| STANFORD-MATH.md | ✅ 133 门 | +数学序列导读（61DM 荣誉离散/109→120→122 代数线，数据核实版） |
| MIT-EECS.md | ✅ 457 门 | +新课号谱系导读 |
| MIT-MATH.md | ✅ 199 门 | +GIR 双枢纽导读（18.650[J] 修正版） |
| GUIDE.md | ✅ | 总导读：三校一图流+**MIT 旧号新号对照表**（6.006→6.1210 等逐门数据核实）+选课逻辑 |
| CMU-CS.md / CMU-MATH.md | ✅ 429+121 门 | CMU-CS=15-/10-/11- 三系（SCS 谱系）；CMU-MATH=21- 系；导读已插（预写课号经数据核实 17/17 全命中） |
| README.md | ✅ | 单元入口索引 |
| 区索引 01-学/README.md | ✅ 2026-11-22 挂入 | 52→53 项 |

## 脚本（data/，全部幂等可重跑）

- `fetch_stanford.py` / `fetch_mit.py`：官方目录抓取（raw/ 缓存页 >20KB 跳过重抓）
- `fetch_cmu.py`：号段扫描（12 并发，429 退避；断点续跑=已写 jsonl+misses 跳过；err 号段落 cmu_errors.txt 可重跑补）
- `patch_joint.py`：MIT 联合课描述回填（修两 bug：源系页 code 带粘着 `[J]` 须 norm 剥离；主库 6↔18 互指不需外部补抓；"See description for" 变体正则；二级跳防环）
- `gen_catalog.py`：四份 md 骨架程序化生成（零 token）
- `insert_guide.py`：GUIDE 小节插各 md 文首（幂等：先剥旧 GUIDE 块）

## 剩余工作

（无——2026-11-22 21:50 全部收官。可扩展项：CMU 其余号段 05/14/16/17/18/36 共 885 门已在 jsonl 中，用户令范围=数学+CS+AI 故未入 md，需要时 gen_catalog 加前缀即得）

## 钉版坑（本轮新增）

1. **恢复会话链的 token 浪费模式**：cc98/a053/本会话三度重演"找任务源头"考古（读 jsonl 提取用户指令+进展）——PROGRESS.md 先行可免
2. ScottyLabs `/courses` 全量端点 502，单课端点稳；号段扫描是唯一可行通道（死前会话已探明，勿再重探）
3. catalog.mit.edu 并发补抓会 SSL 掐连（curl exit 35）——单线程+sleep 3 错峰可过；一次跑不完分页缓存 raw/ 下次续
4. MIT 联合课三形态：主库键 '18.062 [J]'（空格）/ 源页 code '18.4041[J]'（粘着）/ desc 指针 '18.4041J'（裸 J）——任何匹配先 norm
5. gen_catalog 的 MIT 前缀过滤用 '6.'/'18.'——键带 ' [J]' 后缀不影响前缀匹配，但抽验时 '18.062' 查不到要用 '18.062 [J]'

# 02 · validate_plugins.py：507 行的治理引擎（全仓唯一代码）

## 角色定位

全仓唯一的可执行文件（`validate_plugins.py`，507 行，纯标准库 json/os/re/sys/pathlib，零第三方依赖）。它把 CLAUDE.md 的设计铁律翻译成机器可执法的检查项，是「知识仓库也有 CI」的实现：9 插件 110 组件的结构合法性、命名契约、交叉引用完整性全由它守门。实测 `python3 validate_plugins.py` 一次通过：ALL CHECKS PASSED (0 warnings)。

## 内部结构

五段式流水线 + 三色报告。配置区 L31-44 定义全部契约常量：REQUIRED_MANIFEST_FIELDS（name/version/description）、REQUIRED_SKILL_FIELDS（name/description）、REQUIRED_COMMAND_FIELDS（description）与 RECOMMENDED_COMMAND_FIELDS（argument-hint）、EXPECTED_README_SECTIONS（overview/install/skill/command 四关键词）。L49-57 的 class C 是 ANSI 调色板；L96-113 的 ValidationResult 实现 error/warn/note 三级严重度容器（errors 非空即 ok=False）。五个校验器函数：validate_manifest（L116，必填字段+name=目录名+semver 正则 L144+author 结构+keywords 数组+description≥20 字符）、validate_skill（L182，frontmatter 存在+必填+name=目录名+description≥30 字符+触发词检测 L216-219+字数 50-3000 区间警告）、validate_command（L232，frontmatter+必填+description≥10 字符+技能引用提取 L261）、validate_readme（L268，四关键词提示）、validate_cross_references（L289，命令引用的技能必须在本插件存在）。

## 外部连接

与 CLAUDE.md 是「法律-执法」镜像关系：CLAUDE.md:48-56 的每条设计规则都能在常量区或校验函数找到对应检查。与 9 个插件目录是动态发现关系——L483-486 扫描根目录下所有「含 .claude-plugin/ 子目录」的目录即视为插件，这意味着新增插件零注册成本，但反向也意味着任何孤儿目录只要误建 .claude-plugin/ 就会被卷入校验。main() L464-503 组装：Windows 下 UTF-8 stdout 包装（L467-469）、支持 `argv[1]` 传自定义路径（L472-475）、print_report 输出逐插件 [N skills, M commands] PASS/FAIL 摘要。

## 数据流

输入是文件系统本身：对每个插件读 plugin.json（json.load）、每个 SKILL.md/命令 md 经 parse_yaml_frontmatter（L62-81）——这是一个手写的平面 YAML 解析器，逐行正则 `^(\S+):\s*(.+)$` 抽键值并剥引号，只支持扁平结构（够用，因为契约字段全是平的）。命令的技能依赖通过正则 `\*\*(\w[\w-]+)\*\*\s+skill`（L261 与 L305 两处复用）从 markdown 正文抓取 `**skill-name** skill` 格式引用，再与 validate_plugin L325-334 收集的本插件技能目录名表比对。输出三通道：stdout 三色人读报告、ValidationResult 对象供 print_report 汇总、exit code（L503，errors>0 则 1）供 CI 判定。

## 设计决策

四个值得学的取舍：①零依赖手写 YAML 解析——frontmatter 是受控平坦子集，引入 pyyaml 反而增加贡献者环境负担；②error/warn/note 三级而非二级——README 缺章节只是 note（L283），argument-hint 缺失只是 warn（L253），只有破坏安装或契约的才是 error，这让「历史遗留瑕疵」不阻塞合并；③交叉引用只查同插件存在性而非可达性拓扑——最小执法面；④已知盲区：正则 `\w[\w-]+` 不匹配含点或斜杠的引用，且只认「`**name** skill`」字面格式，绕过格式即漏检——这是用约定换简化的典型代价，本仓自用足够。

## 新人提示

把它当「结构化 prompt 仓库的 lint」范例读：先看 L31-44 常量区（契约的机器表述），再对照 CLAUDE.md:46-56（契约的自然语言表述），体会 SSOT 的两面。跑它只需 `python3 validate_plugins.py`，传参可校验任意目录副本。注意文档与代码的一处口径差：CLAUDE.md:53 说命令 argument-hint 必填，代码里它是 recommended（缺失仅 WARN）——若上游将来想收紧，改 L41 把字段挪进 REQUIRED 即可。修改本文件不需要 bump 版本（它不在 manifest 体系内），但改完应自跑一次保持零 warning 基线。

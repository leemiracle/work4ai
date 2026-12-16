# CODEOWNERS 治理与 CC BY-NC-SA 许可

## 角色定位
清单仓的两件"宪法级"配套：CODEOWNERS 管谁有权改动（治理），LICENSE.md 管别人能怎样使用（授权）。两者都极简——3 行与 173 行——但决定了这份清单的运转方式。

## 内部结构
**CODEOWNERS（全文 3 行）**：前两行是说明注释（"These owners will be the default owners for everything in the repo. Unless a later match takes precedence."），第 3 行 `* @tizkovatereza` 把全仓所有文件（含唯一的实质文件 README.md）的默认代码所有权交给一个人。任何 PR——包括社区按 README.md:55-56 规则提交的收录 PR——都会自动请求她审查。

**LICENSE.md（173 行）**：Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International 全文，关键锚：LICENSE.md:39 定义 NonCommercial（"not primarily intended for or directed towards commercial advantage or monetary compensation"）；LICENSE.md:53/55 授权仅限 NC 目的（复制/共享/演绎均限）；LICENSE.md:85 Attribution 条款（署名义务）；LICENSE.md:109 ShareAlike 条款（演绎作品同许可发布）；LICENSE.md:23 定义 BY-NC-SA Compatible License（CC 官网认可的可替代许可清单）；LICENSE.md:69 禁止对下游附加额外限制；LICENSE.md:71 No endorsement（不得暗示原作者背书）。

## 外部连接
治理链：PR/表单（README.md:55-56）→ CODEOWNERS 自动 assign @tizkovatereza → 合并落地 README。授权链：LICENSE.md 约束 README.md 文本本身（图谱边 `document:README.md --related--> document:LICENSE.md`）。注意姊妹仓 awesome-sdks-for-ai-agents（README.md:58）是独立仓库，许可可能不同，转载前分别核对。

## 数据流
单人守门意味着收录吞吐受限于一个人的审查带宽——对照 TBD 注释块（README.md:1-23）里长期未转正的候选，可以推断瓶颈真实存在。授权侧，Web UI 版本（e2b.dev/ai-agents，README.md:40/50）是 README 数据的演绎作品，按 SA 条款同样须以 BY-NC-SA 开放。

## 设计决策
内容仓选 CC BY-NC-SA 而非代码仓惯用的 MIT，是因为保护对象是"编目劳动"：NC 防止他人拿清单直接商业化（与 e2b 自己的内容营销形成排他），SA 强制衍生清单保持开放。单人 CODEOWNERS 则是质量与速度的取舍：保证了 215 条目模板高度一致（破损仅 React Agent 一例），代价是更新渐缓。

## 新人提示
想提交条目：走 PR 或表单，记住字母序+正确分区两规则（README.md:56），等 @tizkovatereza 审查；别指望快速合并。想转载清单：商业场景（如嵌入付费产品）直接违反 NC 条款，非商业转载须署名且同许可共享，且应意识到清单会持续更新、快照会过期。

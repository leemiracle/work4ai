# README.md：分区结构与主题目录学

## 角色定位
README.md（389 行）是清单本体：2012-2016 最常被引深度学习论文 top-100，按十大主题节组织，外加六个附录节扩展。它同时是人读文档与机读数据源（两个脚本解析它），格式即 schema。

## 内部结构
三段式布局（锚均为 README.md）：
- **头部叙事（1-52 行）**：第 5 行 [Notice] 停更声明（2017 年起因论文洪流停维护）、9-10 行策展哲学（must-reads 而非大而全）、19-36 行 criteria 引子、42 行 (Update) 段落介绍三件配套工具、47 行起 Contents 目录；
- **十大主题节（71-212 行）**：Understanding/Generalization/Transfer（71，7 篇）、Optimization/Training（82，7）、Unsupervised/Generative（93，7）、CNN Models（103，12）、Segmentation/Detection（119，8）、Image/Video（131，11）、**NLP/RNNs（148，18 篇最厚）**、Speech（170，6）、RL/Robotics（180，9）、More Papers from 2016（193，15）——加粗条目合计恰 100，加粗就是主榜的形式边界；
- **附录六节（213-381 行）**：New papers（213，MobileNets 等 2017 新作）、Old Papers（233）、HW/SW/Dataset（253）、Book/Survey/Review（264）、Video Lectures（276）、Appendix: More than Top 100（299）——条目不加粗。

## 外部连接
每节尾的隐藏学者地图：10 处 `<!--- --->` 注释（80/91/102/117/129/144/146/168/178/191 行）按领域列 Key researchers——三巨头散布多节，NLP 节 168 行 Cho/Vinyals/Socher/Mikolov/Manning/Bengio 六人，RL 节 191 行 Levine/Mnih/Silver。渲染不可见，读 raw 源码才有。

## 数据流
主题聚类（十节）与年份门槛（Contributing.md:7-13）构成两套正交组织轴：前者服务"按方向找论文"，后者定义"凭什么入选"；More Papers from 2016 节（193 行）是两轴的缓冲带——够新但引用还没发酵的候选。

## 设计决策
把附录条目与主榜条目的差异编码在**加粗与否**上，是无 schema 环境下的聪明设计：人眼可辨等级，机器（fetch_papers.py:27 正则）可辨边界。代价是边界靠约定维持——bib 贡献者就混进了附录条目（对账见 explain 05）。选品上没有 Transformer（2017-06 发布晚于停更），清单恰好是 Pre-Transformer 时代的经典定本。

## 新人提示
按节浏览用 Contents（47 行）跳转；统计某节条目数用 `awk` 数该节内 `^\*\*` 行；找某论文 `grep -n '关键词' README.md`；注意目录第 4 条文字（50 行 Convolutional Network Models）与实际节标题（103 行 Convolutional Neural Network Models）不一致，属目录简写笔误但锚点容错仍可跳转。

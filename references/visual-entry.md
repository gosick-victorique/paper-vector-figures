# 按视觉问题选参考（顶会作者原图优先）

**第一优先级入口：** 动笔前先区分当前图是 **首页开篇 Teaser 图（`Figure 1`，回答“为何值得关注/核心发现是什么”）** 还是 **方法概览图（`Figure 2/3`，回答“内部如何一步步工作”）**，再按视觉子问题查阅 **跨顶会作者原图参考板**、[Teaser 专属语法](teaser-grammar.md)、[方法视觉语法](visual-grammar.md) 与 [原图结构化索引](original-anchors/index.json)（严禁直接抠取原图素材）：

### A. 首页开篇 Teaser 图（`Figure 1` — 3 秒问题钩子、受控对比与偏好反转）

| 当前 Teaser 视觉任务 | 优先查看的顶会 Teaser 原图板 | 代表 `Figure 1` 原图与可迁移画法 |
|---|---|---|
| **同输入受控现象对比（固定预算/照片，展示静态策略失灵 vs 任务自适应）** | [teaser-board-a-same-input-contrast.png](original-anchors/boards/teaser-board-a-same-input-contrast.png) | **SparseVLM**（左置大图，右侧同图对比不同条件下的 Patch 保留区域）、**Registers ViT**（零公式同图对比伪影尖峰 vs 干净语义聚焦）、**Rectified Flow**（锁定步数预算对照）、**Masked MDM** |
| **真实现象 + 零网格线定量胜出条 / 实验偏好反转（`T2 / T5`）** | [teaser-board-b-phenomenon-plus-metric.png](original-anchors/boards/teaser-board-b-phenomenon-plus-metric.png) | **Depth Anything V2**（上方 70% 困难样本直接视觉对比，下方 30% 白底无网格平头双侧指标条直印数值）、**VisionZip**（加速比与保持率直标）、**AlphaEdit**（同轴分布漂移对照）、**Artificial Hivemind** |
| **3 秒几何/轨迹范式跃迁（不画复杂流水线，只画核心几何差异）** | [teaser-board-c-paradigm-geometry.png](original-anchors/boards/teaser-board-c-paradigm-geometry.png) | **Consistency Models**（真实图像退化条 + 三条收敛弧直映原点）、**Diffusion Policy**（同双峰流形对比三类策略场）、**ToMe**（照片区域渐进合并 + 极简插入位）、**FlashAttention-3**（80%+ 纯白错位时序） |
| **单一输入/表示扇出多任务能力（省去内部模块细节，结果占 75%+）** | [teaser-board-d-capability-fanout.png](original-anchors/boards/teaser-board-d-capability-fanout.png) | **VGGT**（输入照片栈 → 核心三维场景 → 多任务几何读出，仅用 2 档线宽）、**Shape Space Spectra**（输入流形 → 谱模态 → 三类物理应用）、**MegaSaM**（颜色编码帧身份直映空间结构）、**SAM 2** |

### B. 方法概览与机制架构图（`Figure 2/3` — 对象中心变换与少线因果）

| 当前方法图视觉子问题 | 优先查看的顶会方法原图板 | 代表原图与可迁移画法 |
|---|---|---|
| **数量收缩/扩张、注意力作用域包裹、消减连线** | [board-a-quantity-and-scope.png](original-anchors/boards/board-a-quantity-and-scope.png) | **VGGT**（长/短柔和包裹面直接编码全局/逐帧作用域）、**PyramidDrop**（物理逐阶缩短的 Token 列 + 内嵌序列长度柱状图）、**VisionZip**（比例压缩条）、**FastV**（生命周期色块过滤后消失） |
| **模块功能轮廓、无黑框柔和色面、插槽叠合与括弧** | [board-b-silhouettes-and-surfaces.png](original-anchors/boards/board-b-silhouettes-and-surfaces.png) | **SAM 2**（无黑框柔和梯形编码器 + 白边时序退后叠层）、**π₀**（共享主干直接横跨输入/输出插槽 + `{ }` 括弧扇入扇出 + 内嵌主副标题）、**TRELLIS**（零描边色块右下角水印符号 + 深色对象胶囊）、**REPA** |
| **视觉矩阵方程、格内印数值匹配、无连线代数** | [board-c-visual-algebra-and-matrices.png](original-anchors/boards/board-c-visual-algebra-and-matrices.png) | **Mamba-2**（左 Q 顶 K 正交对齐 + 不套圈运算符 `∘, =` 构成视觉方程）、**SparseVLM**（小相似度矩阵内直接印有符号数值并轮廓高亮极值格）、**DeepSeek-V3**、**SageAttention** |
| **真实照片身份保持、磨砂白遮罩剪枝、有收益空间层叠** | [board-d-media-identity-and-interventions.png](original-anchors/boards/board-d-media-identity-and-interventions.png) | **SparseVLM Fig.1**（真实照片被剪 Patch 覆 80% 半透明磨砂白，保留区维持鲜明原色）、**ToMe**（合并区域彩色边界）、**VAR**（同主体多尺度透视金字塔）、**MegaSaM** |

---

## 次级机制迁移试验归档（仅作机制关系对照，不作默认美术模板）

下方截图来自本项目早期自绘机制试画（均非作者原图或实验结果），仅在需要核对特定局部因果防错边界时按需查阅；整图造型、面边质感与空间节奏一律以上方 **顶会作者原图板（`original-anchors/`）** 为准。

先按[顶会视觉语法](visual-grammar.md)与[图形主导与论文版面](visual-first-layout.md)完成 6 问视觉简报，不能照搬早期大屏试画或把历史评分当作论文适配证据。

已有图稿要改布局时，先看[三组修改对照](#已有图稿比较修改的收益与代价)，不用遍历全部图例。

<!-- visual-roles:start -->
## 先选主视觉的解释任务

![主视觉的三种职责](visual-entry/roles-board.png)

| 想让读者看懂 | 借用动作 | 具体例与取舍 |
|---|---|---|
| 对象与问题为何相关 | 用具体内容建立角色；独立解释例单独命名 | [ProAda R2](cases/proada.md)：车牌/车色说明两类问题，嵌入筛选由独立线性例解释，二者不是数据转换链 |
| 同一输入怎样决定后续结果 | 同一对象贯穿采样、判据和空间解释 | [Illusion of Depth R2](cases/illusion-depth.md)：同一信号得到像素与匹配代价，视差接几何；裁图省略SAD，必须回完整图追判据 |
| 数量如何分配、哪里不同 | 量决定图形宽度/位置，精确读数辅助 | [IAU-FOA R4](cases/iau-foa.md)：真实质量流带；小量可能不可见，完整表保留，目标改序需要按ID对应 |

> 先补全“读者通过____看懂____”。据此决定场景、运算或数量关系谁占主位；给其余内容分配支撑职责。参考与新论文只需在解释任务上匹配，不要求对象、布局或三维比例相同。独立算例不能冒充模型输出；同源计算也不等于真实实验。

这是对已有图稿的回看整理。与下方六种画法配合选用，无须逐项使用；本图板未经过新的前向生成或用户阅读测试。
<!-- visual-roles:end -->

![六种视觉动作及其取舍](visual-entry/board.png)

视觉对抗机制可进一步看[候选、反馈与共享权重图板](adversarial-entry.md)。三张已有局部对应不同的操作关系；仅研究主题相同，不足以套用相同构图。

## 从局部回到完整方法

| 局部 | 适合处理 | 完整案例与边界 |
|---|---|---|
| 01 · 让主体有形体 | 主体像平面图标，数据却依附于表面。 | [NORP · R4](cases/norp.md)。此裁图只显示双模态曲面；完整NORP还含材料、UV、训练状态与发布。人体为解析示意，非论文网格或实测热像。 |
| 02 · 让透明有用途 | 想增加空间层次，但厚盒子没有解释作用。 | [SLASH · R2](cases/slash.md)。这里只显示光学装配；同稿右侧才计算投影与衰减。部件距离和光路不来自物理追迹，裁图不能当完整光学模型。 |
| 03 · 空间关系配正视读数 | 抽象公式需要几何直觉，又不能靠透视读数。 | [PA-Attack · R7](cases/pa-attack.md)。只裁一个token的局部解释。向量是新构造的三维小例，不是鸟图嵌入或PCA；完整图还保留权重及两项小计，完整方法另附。 |
| 04 · 让边界承担选择范围 | 多种选择条件重复成一排容器，主体不明确。 | [CAGE · R4](cases/cage.md)。裁图省略概率公式、RDA分支和优化回路。八token及四个等概率预算均为示意；非均匀先验不能只数次数。 |
| 05 · 让内容直接成为主视觉 | 图里只有模块名，看不到方法改变了什么。 | [Graph-of-Agents · R6](cases/goa.md)。此裁图省略左侧peer全文和底部用户消息结构。代码更新是说明性例子，不是实测LLM输出；完整图才能看输入范围。 |
| 06 · 把操作放回对象所在处 | 主图细节很多，关键运算仍藏在loss框中。 | [SmuDPatch · R6](cases/smudpatch.md)。只裁候选的临时纹理评价；完整图另有进化搜索和最终纹理训练。这里仅示一个图像/分类器实例，没有优化结果或fitness值。 |

## 借用时写一句决定

> 我借用____的____，用于解释本论文的____；保留____作为正视读数；因为____，不沿用参考里的____。

这句话用来让选择具体，不是额外必填表。典型误用：给文本关系套人体，给网络层套镜头，以单位球解释非归一化点积，或者只保留漂亮局部而丢掉方法出口。不同表示能组合，但主体、操作和读数应来自同一机制。

更细的关系选型和各版本取舍见[构图指南](design-guide.md)，来源观察见[原论文图谱](reference-atlas.md)。局部裁图仅帮助选择表示；确定方案后仍需看完整图及图注。

## 没有匹配项时

这里不是六选一。AD²的相机×时间索引，应转构图指南“看分组”；FlashInfer的逻辑页映射应转“查对应”；Anti-I2V的色空间局部虽可借“空间配读数”，几何必须是其实际Lab平面，不能照搬单位球。以上是基于既有案例的人工选择推演，尚未进行新图生成测试。

CAGE局部由同坐标的上下两段裁图组成，省去右侧无关公式卡，没有移动其单元或数值。其他局部均为矩形裁图。


## 实际试用：TARA

用 2026-10-11 的新论文 [TARA](cases/tara.md) 实际试画：组合“表面承载数据”和“操作接回对象”，把两个视频轨迹作为主体、特征关系及权重放回二维。几何与遮挡生成同一支持面积，更新回路保留重新渲染。入口帮助明确了借用动作，但单次生成没有证明质量提升；完整图仍有长回线与小纹理的局限。不能把此前人工选型推演和这次出图当作用户审美认可。


<!-- design-decisions:start -->
## 已有图稿：比较修改的收益与代价

![三种构图修改的实际对照](visual-entry/decisions-board.png)

| 当前阅读成本 | 可借用的修改 | 先确认与取舍 |
|---|---|---|
| 重复对应：对象图与独立表在说同一件事 | [WebMirage R2→R4](cases/webmirage.md)：页面直接承载当前编号 | 对应信息已完整可读才可省表；失去竖直表扫描。裁图前后范围不同 |
| 局部太小：关键边界、取样点不易辨认 | [MROP R2→R4](cases/mrop.md)：全图定位、同源窗口放大 | 显示范围与运算范围分开；上下文缩小、完整比较域不再全部展开 |
| 汇总绕远：读数与所属集合分离 | [SAWR R2→R4](cases/sawr.md)：组旁贡献、总式合并 | 组内选择和权重仍完整；E/H不再逐列对齐，数值略有重复 |

> 先定位读者在哪一步需要多查一次，再只改变造成该成本的组织。借用前写清保留的对象/数据、变大的局部、缩小或省略的上下文；按同一关系看修改后的得失。没有匹配问题就按论文内容另选，不逐项套用。

图板只显示裁取范围，均等比适配；不能据截图尺寸断言阅读更快。原稿数据与完整方法见各案例。它整理已有修改，没有新增前向生成或用户审美测试。
<!-- design-decisions:end -->

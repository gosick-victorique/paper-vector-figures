# 双评委信息隔离盲审、AI 痕迹打分与角色分流协议（`visual-first-v2` — 支持 `teaser` 与 `method_overview`）

本流程默认用于**初始初版图稿**或**明确要求大修/重构的图稿**；常规局部微调无需重复调用双评委（除非用户明确要求复审）。两位评委必须由**两个物理隔离输入的独立子代理/子进程**并发执行，主绘图代理严禁自评冒充或提前在材料中塞入“设计意图标准答案”。

## 1. 程序级输入隔离（杜绝泄题回音室）

| 分发输入项 | Judge A：`blind_visual_reader`<br>*(packet-blind-visual.md)* | Judge B：`scientific_mechanism_auditor`<br>*(packet-scientific.md)* |
|---|:---:|:---:|
| 无字剪影图（`*-silhouette.png`，隐藏 100% 文字与数学符号） | ✓ | — |
| 校准至真实 `10 pt` 正文比例的版面预览（对 Judge A 隐去解码图注） | ✓ | ✓ |
| 高清成图 PNG + 目标插入尺寸（`width_mm × height_mm`）+ `figure_role` | ✓ | ✓ |
| 2–3 张同角色顶会作者原图板（`teaser` 用 `teaser-board-a..d.png`；`method_overview` 用 `board-a..d.png`） | ✓ | — |
| 最终配套图注（Caption，受职责与长度契约约束） | — *(防止靠文字脑补画面)* | ✓ |
| 论文原始章节（`teaser` 给 Abstract/Intro/相关实验表；`method_overview` 给 Method/公式） | — | ✓ |
| 可执行真值账本 `instance.json` + `check_svg.py` 确定性报告 | — | ✓ |
| **设计者的构图自辩、旧轮次分数、预期标准答案清单** | **严禁提供** | **严禁提供** |

## 2. “画布—图注—正文—代码”职责分工与 `teaser` / `method_overview` 双轨使命

> **统一治理定律（`v0.29.0`）**：*Construct Figure 1 around **Problem Pain Point + Core Idea Contrast**—never as a miniature method architecture (`Figure 2/3`), never as a Section-4 qualitative results gallery, and never from UI components. The code verifies the evidence. The paper explains the mathematics. The teaser exposes the pain point and core conceptual shift. The method figure reveals the architecture and mechanism. The experiments section presents qualitative and quantitative results.*
> - **Teaser 图（`Figure 1`，`figure_role: "teaser"`，默认 `problem_idea_teaser`）**：在 **3–5 秒** 内让零先验读者看清**现有范式的问题痛点（为何失效/冲突/低效）**与**本文的核心思想对比（旧范式 vs 新范式的单一概念转变）**（`P1–P4`），并通过纯白底开放排版的**点睛导读微文案（`E1` 范式锚点与痛点/思想短语、`E2` 受控不变量标题、`E3` 直白状态/现象键，`≤ 44` 词无预警 / `≤ 56` 词硬上限）**实现**不读图注即可独立读懂立题逻辑**；**严禁出现方法架构模块**（编码器/解码器/主干/LoRA/层堆叠/训练流程）与**下游定性结果展示墙**（多任务效果墙、多基线定性对比网格），默认**零公式、极少连线（`≤ 6` 条短连线、`all_wire_ratio ≤ 0.40`）、不强制要求实拍图面积占比**。
> - **方法概览图（`Figure 2/3`，`figure_role: "method_overview"`）**：在 **15–45 秒** 内让读者通过真实图像块、物理收缩、空间配对与输出差异看清**内部变换机制与架构流转**（`A1–A9`）；默认**零完整公式或极简原子符号**。

| ID | `figure_role: "teaser"`（首页开篇 Teaser 图 · 问题痛点 + 核心思想对比）强制使命与红线 | `figure_role: "method_overview"`（方法概览图）强制使命与红线 |
|---|---|---|
| `blind_visual_reader` | **三通联合盲读对照重构（`Label-Off` + `Label-On, Caption-Off` + `AI-Trace`）+ 防串台审查**<br>1. **Pass 1 — 3 秒无字剪影盲读（`visual_self_sufficiency ≥ 80`）**：先仅凭 `*-silhouette.png` 判断受控对象/场景/几何是什么、哪一侧呈现出明显的问题痛点（冲突、阻塞、伪影、盲区或冗余）、另一侧呈现怎样的核心范式转变；<br>2. **Pass 2 — 无图注独立命题读解（`Caption-Free Standalone Clarity`）**：在不给标题与图注的前提下阅读成图，检验纯白底 `E1–E3` 导读微文案是否让首次翻开论文第 1 页的读者一次读懂三件事——**(a) 现有方法在什么受控条件下暴露痛点**、**(b) 本文的核心思想对比究竟改变了哪一个关键假设/原则**、**(c) 为何该对比公平且直击要害**；同时**严查串台病灶**：在默认 `problem_idea_teaser` 下，若画面出现**方法架构模块**（如主干网络/编码器/解码器/LoRA/层块/训练流程）或**下游定性结果展示墙**（如分类/检测/分割多任务结果图、多基线效果图阵列），必须标记为 `major` 或 `critical` 缺陷；<br>3. **Pass 3 — 对照 `teaser-board-a..c.png`（*Registers ViT*, *Masked MDM*, *Consistency Models*, *Diffusion Policy*, *FlashAttention-3*, *AlphaEdit*）抓 AI 海报病灶（`ai_trace_score ≤ 25`）**：严查 `❌/✅` 裁判徽章、感叹号宣传词（`SOTA!`/`Collapse!`）、`>10` 词带句号解说长句、剪贴画图标、浅色 Bento KPI 卡片墙、缩微架构流程图、无基准虚浮大数字。 | **无字剪影机制重构（`visual_self_sufficiency ≥ 80`）+ 感知 AI 痕迹打分（`ai_trace_score ≤ 25`）+ 方法原图板校准**<br>1. 先只看 `*-silhouette.png` 重构核心物理动作（数量收缩、排序截断、替身跳接、保存细节块强弱差异）；再看无图注成图复述单对象追踪链（`tracked_object_trace`）；<br>2. 对照 `board-a..d.png`（*VGGT*, *PyramidDrop*, *ToMe*, *SAM 2*）严查公式拐杖、UI 圆角胶囊、浅色底板大卡、四格条形码伪特征 `[||||]` 与 90° 虚线电路绕线。 |
| `scientific_mechanism_auditor` | **立题痛点保真 & 受控对照诚实性审计 + 双硬禁令（严禁索要架构与定性结果）+ AI 痕迹独立打分（`≤ 25`）**<br>1. **核对痛点与核心对比的忠实度**：对照论文 Abstract/Introduction 核查图上呈现的现有方法痛点是否真实准确（未编造稻草人基线）、旧范式与核心思想的受控条件是否公平一致；若含任何诊断数值或观察数据，逐项与论文及 `instance.json` 核对；<br>2. **媒介诚实性审计**：核查示意几何/状态/诊断遮罩是否已在图注中诚实声明为 `illustrative`（未冒充模型推理输出）；<br>3. **双重硬禁令（Anti-Architecture & Anti-Results-Gallery）**：**(a) 严禁要求在 Teaser 中补画方法架构、网络层/编码器/解码器/LoRA、内部模块流水线或任何数学公式**（这些属于 Figure 2/3）；**(b) 在默认 `problem_idea_teaser` 下，严禁要求在 Teaser 中补充多任务下游定性效果图或完整实验对比表**（这些属于 Section 4）！若图稿自身泄露了方法架构模块或定性结果墙，反而应将其判定为 `major` 定位串台问题。 | **现象级科学保真审计 + 严禁索要画布公式 + AI 痕迹独立复核**<br>1. 对照论文方法章节、`instance.json` 与图注核对剪枝计数、排序、相似度配对、指针接力与恢复强度是否严格自洽；<br>2. **严禁要求往画布补写公式推导**：只要画面视觉关系忠实无误，缺少正式代数方程绝非缺陷；若有局部歧义，必须建议通过图像块身份、几何对齐或视觉关联改进；<br>3. 核查自然照片空间参照诚实声明与 60–110 词图注契约。 |

## 3. 感知 AI 痕迹打分标尺（`ai_trace_score`，0–100，越低越好）

两类图统一采用 6 项权重表（`0–4` 级严重度，`ai_trace_score = round(100 * Σ(w_k * s_k / 4))`）。注意：**受控科学对照所必需的同图注册重复（如 *SparseVLM* / *Registers ViT* 在同一照片上对比不同任务条件）属于实验控制，绝不得误判为模板机械重复！**

| 分项指标（key） | 权重 | `method_overview` 审查重点 | `teaser` 审查重点 |
|---|---:|---|---|
| `notation_dependency` | **20%** | 用公式/角标代替图像与几何变换 | 用公式或希腊字母赋值（`α=0`）替代可见现象对比 |
| `template_ui_residue` | **20%** | 圆角小胶囊、按钮徽章、浅色 Bento 分区卡 | Bento KPI 仪表盘、`❌/✅` 勾叉墙、营销徽章卡片 |
| `synthetic_object_repetition` | **20%** | 四格条形码 `[||||]` 或同质伪特征块 | 剪贴画图标、假热力图、无真实照片/数据的空洞色块 |
| `connector_routing_artificiality` | **15%** | 90° 虚线绕行总线、跨半张图飞线 | 把 Figure 3 压进 Figure 1 的缩微流程图与多余箭头 |
| `editorial_over_explanation` | **15%** | 防御性括号补丁、说明书式散文标签 | 感叹号宣传语（`Collapse!`/`SOTA!`）、`>10` 词解说句、有框横幅口号（注：纯白底无框 `E1–E3` `4–8` 词现象/冲突导读短语属顶会正统制图工艺，记 `0` 分不扣分） |
| `mechanical_visual_rhythm` | **10%** | 等大圆角框机械平铺、缺乏焦点层级 | 缺乏主次尺度的网格卡片堆砌（受控同图实验不扣分） |

| `ai_trace_score` 区间 | 等级判定 | 迭代动作硬规则 |
|---:|---|---|
| **0 – 15** | 顶级人工出版制图质感（如 *VGGT* / *Depth Anything V2* / *ToMe* 代表作） | 极佳，直接通过 |
| **16 – 25** | 干净专业的顶会插图，程序生成痕迹极轻微 | **达标通过（PASS 门槛 `≤ 25`）** |
| **26 – 45** | 可看出程序/AI 脚本痕迹、局部模板感或海报感 | **硬性拦截（MUST REVISE），执行去 AI 化减法重绘** |
| **46 – 100** | 严重流程图模板感、公式墙或 SaaS 营销海报感 | **退回推倒重排构图，严禁仅做局部挪移修补** |

## 4. 四维出版质量标尺（0–100，越高越好）

对 `aesthetics`（美观）、`professionalism`（专业工艺与诚实标注）、`method_explanation`（在 `method_overview` 下评判**机制视觉解释力**；在 `teaser` 下评判 **`claim_communication` 核心发现与科学论证传达力**）、`richness`（有效视觉现象与定量证据丰富度——绝不奖励堆砌公式、箭头或装饰框）按 `0–100` 打分。

## 5. 独立评委输出 JSON 结构

每位评委最多返回 **3–4 项**最关键问题（只要存在 `critical`/`major`，或 `ai_trace_score > 25`，或 `blind_visual_reader` 的 `visual_self_sufficiency < 80`，`verdict` **必须**为 `revise`）。在 `teaser` 角色下，`blind_reading.tracked_object_trace` 记录**跨受控面板与定量条的对比追踪链（`contrast_trace`）**：

```json
{
  "judge_id": "blind_visual_reader",
  "revision": "case-teaser-r1",
  "viewed_image": "/absolute/path/case-teaser-r1.png",
  "evidence_read": ["case-teaser-r1-silhouette.png", "case-teaser-r1-blind-page.png", "case-teaser-r1.png", "teaser-board-a-same-input-contrast.png", "teaser-board-b-phenomenon-plus-metric.png"],
  "first_impression": "10pt 真实版面比例下的 3 秒第一视觉印象、白底呼吸感与人类顶会 Teaser 质感判断",
  "ai_trace_audit": {
    "ai_trace_score": 16,
    "visual_self_sufficiency": 85,
    "criteria": {
      "notation_dependency": {"severity": 0, "note": "零公式，靠同图空间掩码与反向长短条传达"},
      "template_ui_residue": {"severity": 0, "note": "纯白底无卡片、无胶囊、无勾叉徽章"},
      "synthetic_object_repetition": {"severity": 1, "note": "真实注册图像样本与局部细节图例"},
      "connector_routing_artificiality": {"severity": 0, "note": "零流程连线，全靠共轴对齐"},
      "editorial_over_explanation": {"severity": 1, "note": "仅保留简短定量读数"},
      "mechanical_visual_rhythm": {"severity": 1, "note": "上方大幅视觉对照与下方紧凑反转条主次分明"}
    }
  },
  "blind_reading": {
    "visual_thesis": "先写 3 秒无字剪影看懂的受控对比与反转发现，再写完整无图注图命题",
    "tracked_object_trace": "从共享输入到不同条件下的空间变化面板，再到下方共轴对齐定量条的完整对照链",
    "anchor_comparison": "与 SparseVLM Fig.1、Depth Anything V2 Fig.1 等顶会 Teaser 原图的逐项对比",
    "uncertain_relations": []
  },
  "dimensions": {
    "aesthetics": {"score": 86, "reason": "评分依据", "evidence": ["具体视觉观察"]},
    "professionalism": {"score": 86, "reason": "评分依据", "evidence": ["版面比例与数据条精度证据"]},
    "method_explanation": {"score": 87, "reason": "核心发现与跨任务冲突论证传达力依据", "evidence": ["受控对比与偏好反转证据"]},
    "richness": {"score": 87, "reason": "评分依据", "evidence": ["真实摄影空间对比与双任务实验证据"]}
  },
  "strengths": ["必须保留的核心优点"],
  "issues": [],
  "preserve": ["下一轮严禁破坏的已有视觉优势"],
  "verdict": "ready"
}
```

## 6. 无规则图灵对抗否决门（`adversarial_turing_critic` — 打破古德哈特规则回音室，`v0.24.0`）

当评委与作者共享同一份内部规则手册（`SKILL.md` / `teaser-grammar.md`）时，极易发生**古德哈特定律失灵**——图稿清空了手册列出的第一代病灶（胶囊框、底色卡、公式墙），却用“隐形网页 KPI 抬头、圆角照片缩略图、12 顶点伪分割三角、无轴网页进度条、微型象形猜谜图标”拼出人眼一秒识破的**第二代前端仪表盘式 SVG**，而规则内评委仍给出高分。

为此，在 `problem_idea_teaser`（默认 Teaser 配置）、`pure_visual_teaser`、`empirical_hybrid_teaser`、`scientific_teaser`（或启用 `--require-turing`）下，必须额外运行**第三位完全不接触任何内部规则文档的独立图灵对抗评委 `adversarial_turing_critic`**：
- **严格允许的唯一输入（仅 4 张图，零规则文本）**：
  1. `image_1.png`：候选图稿（使用中性文件名，不暴露轮次或内部代号）；
  2. `image_2.png`：嵌入真实 `10 pt` 论文版面比例的候选预览图；
  3. `image_3.png` 与 `image_4.png`：**剔除了一切 `Move:` 教学批注的纯顶会人类原图参考板**（`turing-ref-board-a.png`, `turing-ref-board-b.png`）。
- **严格禁止提供的输入**：严禁提供 `SKILL.md`、`teaser-grammar.md`、`jury-review.md`、`visual-first-v2.json`、SVG 源码、旧轮次分数或任何“允许的微文案槽位/原语清单”。
- **输出结构（`adversarial_turing_critic.json`）与一票否决权**：输出 `turing_ai_score`（`0–100`，`0` = 与人类研究者发表在顶会的自然论文图视觉不可区分，`100` = 强烈机器模板感）及局部可观察对比证据 `observations` 与 `candidate_image_sha256`。**该分数严禁与常规评委分数求平均**：只要 `turing_ai_score > 25`（或缺失/哈希过期），`aggregate_jury.py` 必须一票否决（`publication_ready = false`）。

## 7. 硬门槛聚合与停止条件（`scripts/aggregate_jury.py`）

`publication_ready` 必须**同时**满足：
1. 确定性硬检查通过（`scene_validation.passed == true` 且 `check_svg.py` 在对应 profile 下 `0 errors`，含 `T24` 二阶检查）；
2. `unresolved_critical == 0` 且 `unresolved_major == 0`，双评委均返回 `verdict == "ready"`；
3. **AI 痕迹硬门槛通过**：`ai_trace_score` 均值 **`≤ 25`**（在 `teaser` 角色下，**两位评委各自均须 `≤ 25`**；在 `method_overview` 下单评委最高 `≤ 30`）；
4. **无规则图灵对抗一票否决门通过**（`problem_idea_teaser` / `pure_visual_teaser` / `empirical_hybrid_teaser` / `scientific_teaser` 或 `--require-turing` 下强制）：独立零规则 `adversarial_turing_critic` 的 **`turing_ai_score ≤ 25`** 且图像 SHA-256 哈希一致；
5. **纯视觉自解释硬门槛通过**：`blind_visual_reader` 的 `visual_self_sufficiency` **`≥ 80`**，且 `uncertain_relations` 为空（`0` 未决核心视觉歧义）；
6. 四维总均分 `≥ 80`、各维均值 `≥ 75`、`method_explanation`（Teaser 下为发现传达力）均值 `≥ 80`。

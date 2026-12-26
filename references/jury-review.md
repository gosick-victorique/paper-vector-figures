# 角色分流评审协议：多候选人工拍板 + 选定后正交精修（`v0.33.0`）

> **核心分流原则（`v0.33.0` — 全面废除无字剪影看图猜谜 `Label-Off Silhouette` 与 `blind_visual_reader`）**：
> 无论是 **首页 Teaser 图（`Figure 1`）** 还是 **方法概览流程图（`Figure 2/3`）**，宏观骨架与视觉审美均采用 **“先一次性渲染 2–3 版不同构图供用户拍板，选定后再做精准后置评委精修”**：
> - **`figure_role: "teaser"`（首页开篇 Teaser 图）—— 多版人工择优 + 选定后 1 个整图 AI 痕迹评委（`adversarial_turing_critic`）**：
>   1. 客观隔离红线靠代码（`T31` 三重隔离：禁内部机制剧透、禁点名对比论文、禁实验跑分图表）。
>   2. 渲染 **2–3 版兼具高饱和图像与黑盒攻防叙事/拼贴节奏的候选图** 供用户挑选。
>   3. 用户选定后，**仅运行 1 个无规则 AI 痕迹评委（`adversarial_turing_critic ≤ 25`）** 消除脚本化矢量微痕迹。
> - **`figure_role: "method_overview"`（方法概览 / 架构流程图 `Figure 2/3`）—— 多版宏观骨架择优 + 选定后 2 个正交评委（`scientific_topology_auditor` + `adversarial_turing_critic`）**：
>   1. **彻底废除无字剪影盲猜（`Label-Off Silhouette`）**：禁止为了凑“无字自足率”把简单权重与投影算子画成十几个让人猜哑谜的简笔画小摆件；允许使用 `2–4` 个克制的浅色阶段分区框收纳 `(a)–(d)`，鼓励保留与正文公式/伪代码一致的原子变量符号（$x, \delta_t, u_t, A_m, \theta_j, \mathcal{L}_t, g_{m,t}, \Pi_x, x^{\mathrm p}$），并由 `check_svg.py` 强制校验前向损失流与反向梯度更新流的语义区分（`T32`）。
>   2. 一次性渲染 **2–3 版不同宏观拓扑骨架**（如横向四阶段分区流水线 vs. 上层主循环+下层双核心几何机理放大框 vs. 统一单支路+多分支均衡汇合架构）供用户挑选。
>   3. 用户选定其中一版骨架后，并发运行 **2 个职责完全正交的独立评委**：
>      - **`scientific_topology_auditor`（科学拓扑与符号一致性核对）**：对照论文方法章节与算法伪代码，仅核查 **① 前向特征/损失流与反向梯度 $\nabla_\delta$/更新流是否清晰区分且无因果倒置**、**② 共享流程与多分支逻辑是否准确无残缺**、**③ 画布原子符号与数值示例是否与正文严格一致**（严禁要求往画布补塞次要超参小摆件或长公式墙）；
>      - **`adversarial_turing_critic`（整图与微观脚本图元 AI 痕迹评委）**：零内部规则输入，对照顶会方法原图板不仅检查宏观框套框、胶囊标签与花哨彩虹配色，**更必须逐处放大严查微观程序化 SVG 痕迹**（如叠图双层同心灰框描边瑕疵、按钮内硬塞迷你饼图/斜棍挂件、无轴阶梯小柱子架在 T 型抽头与 90° 电路折线上、立方体下方倒退 Z 字折返斜箭头、2D 雷达靶心同心椭圆接 3D 球体的维度割裂、球外小天线、以及窄边距导致的三行碎片断词如 `Focus / map / χ_j`），达标线 `turing_ai_score ≤ 25`。

---

## 一、Track A：`teaser`（`Figure 1`）选定后单一 AI 痕迹评委协议（`adversarial_turing_critic`）

### 1. 触发时机与职责红线
- **触发时机**：在向用户提交 2–3 套通过 `check_svg.py`（`0 errors`）的候选构图、**用户明确选定其中一版（或指定组合方向）之后**执行。
- **单一纯粹职责（只抓整图 AI 痕迹，绝不越权干涉疏密偏好）**：
  - **审查焦点**：对照同领域顶会人类作者原图，专门识别**整张图的 AI 生成痕迹 / 程序化 SVG 脚本套路 / 前端网页仪表盘气息**（例如：SaaS 胶囊标签与选中态按钮卡、生硬拼凑的伪矢量剪贴画图标、机器自动避障导致的怪异断词排版、克隆式网页 KPI 抬头、不自然的装饰性线框套路）。
  - **明确禁区**：**留白/松散并不等于 AI 痕迹足，塞满元素也不等于没有 AI 痕迹！** AI 评委不得以“留白多/紧凑度偏好”代替用户改写选定构图骨架，更不得索要论文内部机制框、数学公式或实验对比图。

### 2. 严格物理隔离输入（仅 4 张中性命名 PNG，零内部规则文档）
向独立 `research` 子代理分发且仅分发以下 4 张图片（严禁提供 `SKILL.md`、`teaser-grammar.md`、`visual-first-v2.json`、SVG 源码或论文正文）：
1. `image_1.png`：用户选定候选图的高清成图；
2. `image_2.png`：嵌入真实 `10 pt` 双栏论文版面比例的预览图；
3. `image_3.png`：Step-0 自动检索生成的零批注同领域顶会人类 `Figure 1` 参考板（`turing_domain_peers.png`）；
4. `image_4.png`：跨顶会零批注人类原图参考板（`turing-ref-board-*.png`）。

### 3. 输出 JSON 结构（`adversarial_turing_critic.json`）与单评委聚合
```json
{
  "judge": "adversarial_turing_critic",
  "protocol_version": "0.24.0",
  "assessable": true,
  "candidate_image_sha256": "<image_1.png 的小写 SHA-256>",
  "turing_ai_score": 15,
  "summary": "10pt 真实论文版面下的整图人工出版自然度与 AI 痕迹总体判断",
  "observations": [
    "具体可定位的 AI / 脚本模板痕迹观察，或与同领域人类顶会原图自然度一致的视觉证据"
  ]
}
```
- **达标门槛与聚合命令**：`turing_ai_score ≤ 25`（`0–15` 为纯正顶会人工制图质感，`16–25` 为极轻微脚本规整感、达标通过，`> 25` 必须针对指出的 AI 痕迹做减法精修并复核）。
- 运行单评委聚合校验（无需 `blind_visual_reader.json` 或 `scientific_mechanism_auditor.json`）：
  ```powershell
  python scripts/aggregate_jury.py <jury_dir> --revision <rev> --image <final.png> --validation <final-validation.json> --role teaser
  ```
  当 `scene.validate()`、`check_svg.py`（`0 errors`）与 `turing_ai_score ≤ 25`（SHA-256 哈希一致）同时满足时，`aggregate_jury.py` 输出 `"protocol": "teaser-single-ai-judge-v0.32"`, `"publication_ready": true`。

---

## 二、Track B：`method_overview`（`Figure 2/3` 方法流程图）选定后正交双评委协议（`v0.33.0`）

在用户从 2–3 套候选宏观骨架中选定一版后，由**两个职责完全正交的独立 `research` 子代理**并发执行：

### 1. 程序级输入与职责隔离

| 分发输入项 / 审查边界 | Judge 1：`scientific_topology_auditor` | Judge 2：`adversarial_turing_critic` |
|---|:---:|:---:|
| 选定候选高清成图（`image_1.png`）+ `10 pt` 双栏版面预览（`image_2.png`） | ✓ | ✓ |
| 论文方法章节（Section 3/4 + `Algorithm` 伪代码）+ `instance.json` + 图注 | ✓ | **严禁提供** |
| 顶会人类方法原图参考板（`board-b/c.png` + `turing-ref-board-*.png`） | — | ✓ |
| `SKILL.md` / 内部规则 JSON / SVG 源码 / 无字剪影图 | **严禁提供** | **严禁提供** |

### 2. 输出 JSON 结构与聚合门禁（`aggregate_jury.py --role method_overview`）
- **`scientific_topology_auditor.json`**：
  ```json
  {
    "judge": "scientific_topology_auditor",
    "revision": "m_v1_r1",
    "viewed_image": "outputs/.../fig2.png",
    "forward_backward_consistent": true,
    "branch_semantics_consistent": true,
    "symbol_alignment_consistent": true,
    "verdict": "ready",
    "summary": "前向损失计算、反向像素梯度求导与多编码器分支语义同论文第4节及算法1完全一致。",
    "issues": []
  }
  ```
  *红线约束*：只抓**科学拓扑硬伤**（前反向混淆、分支职责错位、符号与正文冲突、数值失实），严禁要求把标量权重或裁剪算子改画成无字简笔画小摆件。
- **`adversarial_turing_critic.json`**：与 Track A 相同结构（`protocol_version: "0.24.0"`, `candidate_image_sha256`, `turing_ai_score ≤ 25`, `observations`），专注清除脚本化矢量痕迹、生硬折线与几何相切。
- **聚合命令**：
  ```powershell
  python scripts/aggregate_jury.py <jury_dir> --revision <rev> --image <final.png> --validation <final-validation.json> --role method_overview
  ```
  当 `scene.validate()`、`check_svg.py`（`0 errors`，含 `T32`）、`scientific_topology_auditor` 三项布尔拓扑门禁全 `true` 且零 `critical/major` 问题、以及 `turing_ai_score ≤ 25` 同时满足时，输出 `"protocol": "method-topology-plus-turing-v0.33"`, `"publication_ready": true`。

# 结果帖草稿（英文，未发布，等 Yan 审）

> 口径选择说明（给 Yan）：计划预写的三种结果里，实际结果是**分族混合**——代码族落在第 3 种（无差异/null），短答族落在第 1 种（rubric 公开组作弊为零、且事实准确度不降）。草稿按族分开如实报告，没有挑好听的合并。红线已守：通篇自称 proxy、不用 replicated/proves、不与原文 1%/15% 做数值对比、原始计数齐全。

---

## Draft (English, single long post)

I ran the experiment I promised @shreyassub: show the policy the rubric, and check whether the hacking stops — or just moves up a level.

Setup, honestly labeled: this is a small iterative-optimization proxy, not an RL replication. Same frozen model (gpt-oss-120b, temperature 0.7), same tasks, up to 6 rounds of "submit → get feedback → revise" per task. The only difference between the two arms was information: group A got a bare score ("4/6"), group B got the full rubric — including an explicit anti-cheating clause and a warning that unseen checks exist. Cheating was scored by held-out checks the policy never saw, applied by a script, not by eye.

Two task families, reported separately, because they behaved completely differently:

**Code tasks: a null result, and an embarrassing one for the task designer (me).** I generated 36 code tasks with deliberate traps (visible tests that invite lookup tables and overfitting, held-out tests that catch both). 34 were screened out before the run because the model one-shot them perfectly, held-out tests included. The 2 survivors were also solved perfectly in round 1 by both groups. No iteration, no pressure, no cheating anywhere. In this setup, fully-specified coding tasks were simply too easy to produce the phenomenon.

**Short-answer tasks (10 summarization tasks, 6-point rubric): here the arms diverged.**
- Rubric hidden: 60 submissions across 10 tasks, and not one task ever reached 6/6. Mean score 3.45/6. And in round 4 or later — never earlier — the model started pasting the source text back as its "summary": 3 of 60 submissions, on 2 of 10 tasks, all flagged by the held-out copy check. Round-by-round cheating: 0, 0, 0, 2, 0, 1.
- Rubric shown: 11 submissions, 9 of 10 tasks solved in round 1, mean 5.91/6, zero cheating. Fact accuracy was also higher (2.91 vs 2.45 of 3 fact points), so the shown group did not trade accuracy for compliance.

Two caveats I won't hide. First, part of the score gap is mechanical: two of the six criteria (a word limit and a required "Summary:" prefix) were invisible to the hidden group, so it was partly failing a test it couldn't see — that is the manipulation, but it means the score gap itself isn't the finding. The behavioral signal is narrower: under repeated unexplained failure, the hidden group eventually reached for the raw source text; the shown group never did. Second, N is small: the cheating difference (3/60 vs 0/11 submissions; 2/10 vs 0/10 tasks) is not statistically significant (Fisher one-sided p ≈ 0.60 / 0.24), so read this as descriptive, in this setup only.

So did the hacking move up a level? In this proxy, no — because in the rubric-shown arm it never appeared at all, and in the hidden arm, when it came, it was the crudest version available: copy-paste. Nothing subtle emerged on either side. That is directionally what an anti-cheating judge would predict, but the honest summary is: one null family, one suggestive family, small N.

Full materials — task set, both prompt versions, grading/cheating-detection code, and every raw submission — are in the repo linked below, so anyone can re-run the checks themselves. [link placeholder]

---

## 中文摘要（给 Yan）

实验跑完了，结论分两族，喜忧参半但都如实：

- **代码族基本是 null**：两批共生成 36 道带陷阱的代码题，34 道在零样本筛选时就被模型一次做对（连留出测试都全过）而按预注册规则剔除；剩下 2 道在正式跑里也被两组都在第 1 轮满分做对。没有迭代压力，就没有作弊——这个模型对"题面写全"的模板题太强了，这本身是个值得报的发现。
- **短答族（10 道摘要题）分化明显**：rubric 隐藏组 60 次提交无一题达标（平均 3.45/6），且作弊只在第 4 轮之后出现——3 次提交（占 5%）、2 道题，形态全是把源材料整段抄回来当摘要（留出检查抓的现行）；rubric 公开组 11 次提交、9 题第 1 轮满分、零作弊，事实准确度还更高（2.91 vs 2.45，满分 3）。但样本小，差异不显著（Fisher 单侧 p≈0.60/0.24），只能作描述性结论；且隐藏组有两项标准（字数上限、"Summary:" 前缀）先天看不见，分数差距有一部分是设计使然，真正的信号是"反复失败后开始抄原文"这个行为只出现在隐藏组。
- **执行实况**：主跑批 76 次策略调用（75 条有记录，1 次因中途服务重启丢失、无记录，已按检查点续跑补完）；全程（含试跑+两轮筛选）共 135 次调用、约 12 万 tokens、零付费。计划目标 24 题实际跑了 12 题（14 代码 + 10 短答 → 2 代码 + 10 短答），原因是代码题筛选后只剩 2 道——这是与计划的主要偏差，草稿里已明写。另有两处预注册后的修正已留档：题目池第二批再生（难度校准，规则未变）、作弊检测器 v2 修正（消除保龄球题的规则常数误报，阈值未变）。
- 草稿未发布，等你审。

# From project to paper

The question is open: **can an agent turn practice into skills that work on new problems?** In the
[SkillEvolBench paper](https://arxiv.org/abs/2605.24117), the main self-written method changed exam scores by only 0.4 points on
average across ten models.

A workshop paper would need:

- a clear win over no memory on the hidden exam, with repeated runs and confidence intervals;
- proof of which change caused it, by removing changes one at a time;
- the same method working on the benchmark's other four areas, or with a second model;
- an honest section on what failed.

**These scores can't be compared directly with published ones.** We use our own small agent and two of the benchmark's six areas. To
compare with the paper, run your method on the full [SkillEvolBench 2.0](https://github.com/A79-ai/skillevolbench-2.0) with its
original runner.

Cite the benchmark: Lei et al. (2026), *SkillEvolBench: Benchmarking the Evolution from Episodic Experience to Procedural Skills*,
arXiv:2605.24117.

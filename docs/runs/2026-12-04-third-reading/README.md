# Third chair only on disagreement (4 December 2026)

The policy baseline that needs no model: two chairs grade every paper, and a third chair grades only
the papers the first two disagree on. Simulated on the recorded 2026 grades, and compared with letting
the model, length or chance choose the papers for a third reading. Rules: `WORK_LOG.md`, 4 December
2026, "Third chair only on disagreement: rules fixed before the first run", committed (`a42fff6`) before
`pooled_third_reading.py` existed. Result file: [`third_reading.json`](third_reading.json).

```bash
python pooled_third_reading.py      # about 30 seconds; needs the private grades and the saved M4 scores
```

## Answer

**Who gets the third reading hardly matters, because two chairs already agree with three almost
completely.** On 473 development papers in 16 committee-years (2026, papers with exactly three chairs):

| Policy | Third readings | Spearman with the three-chair result |
| --- | --- | --- |
| Two chairs, no third reading | 0 | 0.935 [0.922, 0.946] |
| Third chair when the two are 28+ points apart | 16 (3.4%) | 0.937 [0.924, 0.948] |
| Third chair on the 20% the two disagree on most | 100 (21%) | 0.939 [0.928, 0.949] |
| Third chair on the 20% where M4 disagrees most with the two | 100 (21%) | 0.940 [0.924, 0.954] |
| Third chair on 20% chosen at random | 100 (21%) | 0.936 [0.922, 0.949] |
| Third chair on the 50% the two disagree on most | 241 (51%) | 0.952 [0.938, 0.965] |

- **T1, the policy baseline** (20%): disagreement-triggered third readings minus two chairs, +0.004
  [-0.005, 0.012]. At 50% it is +0.017 [0.004, 0.028].
- **T2, primary** (20%): M4 as the trigger minus the chairs' disagreement, +0.001 [-0.009, 0.010]:
  **no difference shown.** M1 +0.001 [-0.011, 0.011]; length -0.003 [-0.011, 0.005].
- **T3** (20%): the chairs' disagreement minus a random choice, +0.003 [-0.003, 0.010]. Picking the
  papers the chairs disagree on is not shown to beat picking at random at any budget.
- Reported, choosing nothing: M4 as the trigger beats random at 10% (+0.005 [0.001, 0.008]), 30%
  (+0.005 [0.000, 0.010]) and 50% (+0.009 [0.003, 0.018]); the gains are under 0.01.
- **Award reading list:** the three-chair best paper was in the top 40% under every policy, including
  two chairs alone (hit rate 1.000 everywhere), so this outcome cannot separate the policies.
- **Final-test check** (2 committee-years, 64 papers, 6 cases): too few to read; T2 at 20% +0.005
  [-0.000, 0.011].

## What it means for the recommendation

The decision case asks whether the model can help with the third grade. On these records the third
grade itself changes the committee's order very little: two chairs' order is already 0.935 with the
three-chair order, and a third reading on a fifth of the papers moves that by less than 0.01 whichever
way the papers are chosen. So neither the chairs' disagreement nor the model is a useful way to
allocate third readings, and the policy baseline does not change the recommendation (a second
opinion, no grade replaced). The 1 December comparison (`docs/runs/2026-12-01-chair-comparison/`)
answers the neighbouring question, the model in place of a second chair: one chair + M4 against two
chairs +0.006 [-0.017, 0.031].

## Limits

- **The target contains the first two chairs' grades**, two thirds of every paper's three-chair mean,
  so 0.935 is high by construction and every policy reaches 1.0 when every paper gets a third reading.
  Triggers compared at the same budget are fair (each reads the third chair on the same number of
  papers); the absolute level is not a measure of truth.
- The order in which chairs actually graded is not recorded; each chair in turn is the third reader.
- 16 development committee-years, one per family; M4's held-out scores are one repeat and one training
  run.
- No time was measured: minutes per reading stay TO MEASURE, so no hours are given.
- Nobody followed this policy: it is a retrospective simulation on recorded grades.
- Every output is aggregate: no paper, grader, delegate or committee names or IDs.

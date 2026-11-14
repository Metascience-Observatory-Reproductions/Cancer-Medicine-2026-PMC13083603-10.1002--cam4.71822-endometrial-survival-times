"""Consistency checks on Table S1 that need no generator (except check 8, which scans one NumPy stream).
Run: python checks.py   (numpy, scipy)"""
import csv
from collections import Counter
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / 'table_S1.csv', encoding='utf-8')))
n = len(rows)
os_ = np.array([float(r['OS_Months']) for r in rows])
dfs = np.array([float(r['DFS_Months']) for r in rows])
ost = np.array([int(r['OS_Status']) for r in rows])
dst = np.array([int(r['DFS_Status']) for r in rows])
high = np.array([r['ANKRD62_Expression'] == 'High' for r in rows])
age = np.array([float(r['Age']) for r in rows])

print('1. Size and precision')
print(f'   {n} patients; every OS_Months/DFS_Months has at most one decimal: '
      f'{bool(np.all(np.abs(os_ * 10 - np.round(os_ * 10)) < 1e-9) and np.all(np.abs(dfs * 10 - np.round(dfs * 10)) < 1e-9))}')
print(f'   whole-number values stored without a decimal: OS {int(np.sum(os_ == np.round(os_)))}, DFS {int(np.sum(dfs == np.round(dfs)))}')

print('2. OS_Months by OS_Status')
ev, ce = os_[ost == 1], os_[ost == 0]
print(f'   OS_Status 1 (event): n={len(ev)}, min {ev.min()}, max {ev.max()}')
print(f'   OS_Status 0 (censored): n={len(ce)}, min {ce.min()}, max {ce.max()}')
print(f'   every event time is below every censored time: {bool(ev.max() < ce.min())} (gap {ev.max()} -> {ce.min()} months)')
print(f'   KS test of censored times against uniform[36, 84): p = {stats.kstest(ce, "uniform", args=(36, 48)).pvalue:.2f};'
      f' events against uniform[12.5, 36): p = {stats.kstest(ev, "uniform", args=(12.5, 23.5)).pvalue:.2f}')

print('3. DFS_Months against OS_Months')
same = dfs == os_
print(f'   DFS = OS in {int(same.sum())} rows; DFS < OS in {int((dfs < os_).sum())} rows; DFS > OS in {int((dfs > os_).sum())} rows')
print('   rows with DFS < OS:', ', '.join(f'{rows[i]["Name"]} (OS {os_[i]}, DFS {dfs[i]}, OS_Status {ost[i]}, DFS_Status {dst[i]})' for i in np.where(~same)[0]))
print('   (OS_Status, DFS_Status) counts:', dict(sorted(Counter(zip(ost.tolist(), dst.tolist())).items())))
print(f'   DFS_Status = 0 rows all have DFS = OS: {bool(np.all(same[dst == 0]))}')

print('4. FIGO_Stage by OS_Status')
for stage in ('I/II', 'III/IV'):
    m = np.array([r['FIGO_Stage'] == stage for r in rows])
    print(f'   {stage}: n={int(m.sum())}, OS events {int(ost[m].sum())}, DFS events {int(dst[m].sum())}')

print('5. Log-rank tests recomputed from the sheet (High vs Low ANKRD62_Expression; the paper gives no p-value in text)')


def logrank(t, e, g):
    times = np.unique(t[e == 1])
    o_minus_e, var = 0.0, 0.0
    for tt in times:
        at = t >= tt
        n_tot, n1 = at.sum(), (at & g).sum()
        d = ((t == tt) & (e == 1)).sum()
        d1 = ((t == tt) & (e == 1) & g).sum()
        o_minus_e += d1 - d * n1 / n_tot
        if n_tot > 1:
            var += d * (n1 / n_tot) * (1 - n1 / n_tot) * (n_tot - d) / (n_tot - 1)
    chi = o_minus_e ** 2 / var
    return chi, stats.chi2.sf(chi, 1)


for name, t, e in (('DFS', dfs, dst), ('OS', os_, ost)):
    chi, p = logrank(t, e, high)
    print(f'   {name}: events High {int(e[high].sum())}/{int(high.sum())}, Low {int(e[~high].sum())}/{int((~high).sum())}; chi2 = {chi:.2f}, p = {p:.2g}')

print('6. Row counts against the text')
print(f'   Table S1 has {n} rows, {int(high.sum())} High and {int((~high).sum())} Low ANKRD62_Expression; the Figure 1B legend gives n = 61 valid pairs'
      ' (initial cohort of 73), Table S2 is captioned n = 61, and the Results also mention "63 UCEC specimens".')

print('7. Age')
print(f'   Age min {age.min():.0f}, max {age.max():.0f}, mean {age.mean():.1f}, SD {age.std(ddof=1):.1f}')

print('8. Binary and categorical columns against seed 999 (threshold split on a window of 61 draws)')
u = np.random.RandomState(999).random_sample(10200)
z = np.random.RandomState(999).standard_normal(10200)
for col in ('ANKRD62_Expression', 'Lymph_Node_Metastasis', 'Deep_Myometrial_Invasion', 'Cervical_Invasion',
            'FIGO_Stage', 'Histological_Grade', 'OS_Status', 'DFS_Status'):
    vals = sorted({r[col] for r in rows})
    y = np.array([r[col] == vals[0] for r in rows])
    hits = 0
    for src in (u, z):
        for stride in (1, 2):
            for p in range(5000):
                x = src[p + stride * np.arange(n)]
                hits += x[y].min() > x[~y].max() or x[~y].min() > x[y].max()
    print(f'   {col}: {hits} perfectly separating windows in 4 x 5000 windows (uniform and normal draws, strides 1 and 2)')

print('9. The 8 DFS_Months cells that differ from OS_Months, against the seed-999 uniform stream')
d = np.where(dfs != os_)[0]
targets = {'DFS_Months': dfs[d], 'DFS/OS ratio': dfs[d] / os_[d], 'OS - DFS': os_[d] - dfs[d]}
ref = np.corrcoef(u[122 + np.where(ost == 1)[0]], os_[ost == 1])[0, 1]
print(f'   reference: event OS times against their own draws give |r| = {abs(ref):.5f}')
for name, y in targets.items():
    best = (0.0, None)
    for p in range(5000):
        for label, x in (('contiguous', u[p:p + len(d)]), ('row-indexed', u[p + d]), ('row-indexed x2', u[p + 2 * d])):
            c = abs(np.corrcoef(x, y)[0, 1])
            if c > best[0]:
                best = (c, (label, p))
    print(f'   {name}: best |r| over 3 x 5000 windows = {best[0]:.3f} ({best[1][0]}, start {best[1][1]})')
print('   a true affine match with one-decimal rounding would give |r| near 1; the best windows are chance level for 8 values')

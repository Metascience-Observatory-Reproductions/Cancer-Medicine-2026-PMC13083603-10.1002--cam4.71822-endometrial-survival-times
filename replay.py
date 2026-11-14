"""Regenerate the OS_Months and DFS_Months cells of Table S1 with NumPy only.

Recipe (np.random.seed(999) / RandomState(999), one stream, drawn in row order):
    u = random_sample(183)          # the first 122 draws are not used by any column we can identify
    for patient r = 1..61:          # r-th data row of the sheet (sheet row r+2)
        d = u[121 + r]              # stream positions 122..182
        OS_Months[r] = round(12.5 + 23.5 * d, 1)   if OS_Status[r] == 1    # uniform on [12.5, 36)
                       round(36   + 48   * d, 1)   if OS_Status[r] == 0    # uniform on [36, 84)
    DFS_Months[r] = OS_Months[r] in the 53 rows where the published DFS equals the published OS
                    (the other 8 rows are not reproduced; see README "Not explained")

Writes compare.csv; prints a summary ending in 'N of N ...'; exits non-zero on any mismatch.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SEED, FIRST = 999, 122            # seed, stream position of patient 1
TOL = 0.05 + 1e-9                 # half a printed step (one decimal)

rows = list(csv.DictReader(open(HERE / 'table_S1.csv', encoding='utf-8')))
u = np.random.RandomState(SEED).random_sample(FIRST + len(rows))

out, ok_os, ok_dfs, n_dfs, unexplained = [], 0, 0, 0, []
for r, row in enumerate(rows):
    d = u[FIRST + r]
    gen_os = 12.5 + 23.5 * d if row['OS_Status'] == '1' else 36 + 48 * d
    pub_os, pub_dfs = float(row['OS_Months']), float(row['DFS_Months'])
    ok_os += abs(pub_os - gen_os) <= TOL
    rec = {'sheet_row': row['sheet_row'], 'Name': row['Name'], 'stream_position': FIRST + r,
           'OS_Status': row['OS_Status'], 'DFS_Status': row['DFS_Status'],
           'OS_Months_published': row['OS_Months'], 'OS_Months_generated': repr(float(gen_os)),
           'OS_Months_diff': '0' if pub_os == gen_os else f'{pub_os - gen_os:.2e}'}
    if pub_dfs == pub_os:        # DFS_Months equals OS_Months: compare with the same draw
        n_dfs += 1
        ok_dfs += abs(pub_dfs - gen_os) <= TOL
        rec.update({'DFS_Months_published': row['DFS_Months'], 'DFS_Months_generated': repr(float(gen_os)),
                    'DFS_Months_diff': '0' if pub_dfs == gen_os else f'{pub_dfs - gen_os:.2e}'})
    else:                        # not reproduced: no generated value is claimed
        unexplained.append(row['Name'])
        rec.update({'DFS_Months_published': row['DFS_Months'], 'DFS_Months_generated': '', 'DFS_Months_diff': ''})
    out.append(rec)

with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

print(f'OS_Months:  {ok_os} of {len(rows)} cells reproduced (round(draw, 1); range depends on OS_Status)')
print(f'DFS_Months: {ok_dfs} of {n_dfs} cells equal to the generated OS draw (rows where DFS = OS)')
print(f'DFS_Months not claimed ({len(unexplained)} rows): ' + ', '.join(unexplained))
ok, n = ok_os + ok_dfs, len(rows) + n_dfs
print(f'\n{ok} of {n} claimed cells reproduced.')
sys.exit(0 if ok == n else 1)

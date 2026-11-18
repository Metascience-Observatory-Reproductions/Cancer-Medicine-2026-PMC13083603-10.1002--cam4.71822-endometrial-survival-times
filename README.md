# Reproducing data in "ANKRD62 Modulates NF‐κB Signaling to Promote Proliferation and Migration in UCEC" with a random number generator

**Summary**

- All 61 `OS_Months` cells of the supplementary Table S1 (61 patients) are equal, at the printed one decimal, to draws from NumPy's legacy generator, `np.random.seed(999)`, stream positions 122–182, one draw per patient in row order.
- The range of each draw depends on `OS_Status`: uniform on [36, 84) for the 53 patients with status 0, and uniform on [12.5, 36) for the 8 patients with status 1. The same recipe covers 53 `DFS_Months` cells, because those equal `OS_Months` in the sheet. 114 of 114 claimed cells are reproduced.
- The paper presents Table S1 as "Clinicopathological data were extracted from anonymized medical records". The data availability statement says no datasets were generated. Nothing in the paper says the values were simulated.
- The 8 remaining `DFS_Months` cells, the first 122 stream positions and every other column are not explained (see "Not explained").
- The values feed the paper's survival analysis: in this sheet all 13 DFS events and all 8 OS events are in the High `ANKRD62_Expression` group and none in the Low group (0 of 36).

## Paper

Hao C., Li Y., Li Z., Fu L., Lin S. "ANKRD62 Modulates NF‐κB Signaling to Promote Proliferation and Migration in UCEC." *Cancer Medicine* 2026, 15(4), e71822. [doi:10.1002/cam4.71822](https://doi.org/10.1002/cam4.71822) · [Europe PMC](https://europepmc.org/article/PMC/PMC13083603).

## Dataset

Supplementary Table S1 (`CAM4-15-e71822-s004.xlsx`, sheet `Sheet2`, titled "Table S1 The clinicopathological characteristics of UCEC patients") lists 61 patients ("pateint1" … "pateint61") with age, FIGO stage, grade, lymph-node and invasion status, `ANKRD62_Expression` (High/Low), `OS_Months`, `OS_Status`, `DFS_Months` and `DFS_Status`. `table_S1.csv` is a full transcription (`transcribe.py`).

What the paper says (all from the article text):

- Methods, 2.1 Human Studies: "Clinicopathological data were extracted from anonymized medical records (Table S1 ), with stringent measures implemented to safeguard patient confidentiality, including data encryption and restricted access to identifiers."
- Supporting information: "Table S1: The clinicopathological characteristics of UCEC patients."
- Data Availability Statement: "Data sharing not applicable to this article as no datasets were generated or analysed during the current study."
- Results 3.2 reports that "Prognostic analysis identified ANKRD62 as a significant predictor of disease‐free survival (DFS) in our patient cohort (Figure 2C)", and Tables S2/S3 are Cox regressions for overall survival ("local cohort (n = 61)").

## Finding

```python
import numpy as np
np.random.seed(999)
u = np.random.random_sample(183)          # u[0:122] not matched to any column
for r in range(61):                       # patients in sheet order
    d = u[122 + r]
    if OS_Status[r] == 1:  OS_Months[r] = round(12.5 + 23.5 * d, 1)   # uniform [12.5, 36)
    else:                  OS_Months[r] = round(36 + 48 * d, 1)       # uniform [36, 84)
```

- Each patient uses exactly one draw, consecutively (positions 122–182, in sheet row order). The unrounded draws differ from the published values by at most 0.0487 (`compare.csv`).
- The only information the recipe needs from the sheet is `OS_Status`; it picks which of the two ranges applies. The screen originally flagged only the 49 censored-patient cells in positions 141–180; setting the range by status extends the match to all 61 patients.
- `DFS_Months` equals `OS_Months` in 53 rows (including 5 patients with status 1), so those cells equal the same draw. In the other 8 rows `DFS_Months` is smaller than `OS_Months` and no generated value is claimed.
- The paper does not say that any of the values were simulated or generated.

Run `python replay.py`; it ends with:

```
114 of 114 claimed cells reproduced.
```

(61 of 61 `OS_Months` cells, 53 of 53 `DFS_Months` cells where DFS = OS.)

## Published vs generated values

Generated values are the draws rounded to one decimal; `compare.csv` has the unrounded values and the differences for all 61 rows. Rows 1–6 and 56–61 are shown; the 8 `DFS_Months` cells without a generated value are marked "–".

<table>
  <thead>
    <tr><th rowspan="2">Name</th><th rowspan="2">OS_Status</th><th rowspan="2">stream position</th><th colspan="2">OS_Months</th><th colspan="2">DFS_Months</th></tr>
    <tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
  </thead>
  <tbody>
    <tr><td align="center">patient 1</td><td align="center">0</td><td align="center">122</td><td align="right">69.6</td><td align="right">69.6</td><td align="right">69.6</td><td align="right">69.6</td></tr>
    <tr><td align="center">patient 2</td><td align="center">1</td><td align="center">123</td><td align="right">23.0</td><td align="right">23.0</td><td align="right">20.1</td><td align="right">–</td></tr>
    <tr><td align="center">patient 3</td><td align="center">0</td><td align="center">124</td><td align="right">61.2</td><td align="right">61.2</td><td align="right">61.2</td><td align="right">61.2</td></tr>
    <tr><td align="center">patient 4</td><td align="center">0</td><td align="center">125</td><td align="right">40.4</td><td align="right">40.4</td><td align="right">40.4</td><td align="right">40.4</td></tr>
    <tr><td align="center">patient 5</td><td align="center">0</td><td align="center">126</td><td align="right">68.3</td><td align="right">68.3</td><td align="right">68.3</td><td align="right">68.3</td></tr>
    <tr><td align="center">patient 6</td><td align="center">1</td><td align="center">127</td><td align="right">34.0</td><td align="right">34.0</td><td align="right">34.0</td><td align="right">34.0</td></tr>
    <tr><td align="center">patient 56</td><td align="center">1</td><td align="center">177</td><td align="right">12.5</td><td align="right">12.5</td><td align="right">11.8</td><td align="right">–</td></tr>
    <tr><td align="center">patient 57</td><td align="center">0</td><td align="center">178</td><td align="right">64.5</td><td align="right">64.5</td><td align="right">64.5</td><td align="right">64.5</td></tr>
    <tr><td align="center">patient 58</td><td align="center">0</td><td align="center">179</td><td align="right">75.4</td><td align="right">75.4</td><td align="right">75.4</td><td align="right">75.4</td></tr>
    <tr><td align="center">patient 59</td><td align="center">0</td><td align="center">180</td><td align="right">58.1</td><td align="right">58.1</td><td align="right">58.1</td><td align="right">58.1</td></tr>
    <tr><td align="center">patient 60</td><td align="center">1</td><td align="center">181</td><td align="right">28.0</td><td align="right">28.0</td><td align="right">28.0</td><td align="right">28.0</td></tr>
    <tr><td align="center">patient 61</td><td align="center">0</td><td align="center">182</td><td align="right">60.8</td><td align="right">60.8</td><td align="right">60.8</td><td align="right">60.8</td></tr>
  </tbody>
</table>

## Supporting observations (`python checks.py`)

1. **Precision.** Every `OS_Months` and `DFS_Months` value has at most one decimal.
2. **Separation by status.** All 8 event times (`OS_Status` 1) lie between 12.5 and 34.0 months; all 53 censored times lie between 38.7 and 83.1. No censored patient has less than 36 months, and no event is later than 34.0. The values fit uniform distributions on [12.5, 36) and [36, 84) (KS p = 0.61 and 0.77), as the recipe implies.
3. **DFS against OS.** DFS = OS in 53 rows, DFS < OS in 8, DFS > OS in none. Every row with DFS < OS has `DFS_Status` 1. `DFS_Status` 0 occurs only where DFS = OS.
4. **Events and expression.** Of 61 patients, 25 are High and 36 Low. All 8 OS events and all 13 DFS events are in the High group. Recomputed log-rank tests (High vs Low) give chi² = 25.28, p = 5e‑07 for DFS and chi² = 13.49, p = 0.00024 for OS. The paper gives no p-value in the text for Figure 2C, so these cannot be compared with a printed number.
5. **Stage.** FIGO I/II: 46 patients, 1 OS event; III/IV: 15 patients, 7 OS events.
6. **Cohort size.** Table S1 has 61 rows, matching "n = 61" in the Figure 1B legend and Table S2's caption. One Results sentence refers to "63 UCEC specimens"; the cohort is described as "an initial cohort of 73 pairs, 61 met the quality control criteria".
7. **Other columns against this stream.** None of eight binary or categorical columns (`ANKRD62_Expression`, `Lymph_Node_Metastasis`, `Deep_Myometrial_Invasion`, `Cervical_Invasion`, `FIGO_Stage`, `Histological_Grade`, `OS_Status`, `DFS_Status`) is a threshold split of any 61-draw window, stride 1 or 2, of 5,000 uniform or normal draws from seed 999 (0 windows each; check 8). `Age` (33–80, mean 54.7) was screened with `rngdetect` against the main index, with no match (`screen/screen_age.json`).

## Not explained

- **The 8 `DFS_Months` cells that differ from `OS_Months`** (pateint2, 11, 12, 28, 29, 33, 44, 56). `rngdetect` found nothing in these 8 values (`screen/screen_dfs_8rows.json`), but 8 values is little evidence. `checks.py` (check 9) compared the 8 values, their ratios to `OS_Months` and their differences from it with windows of the seed-999 stream; the best |r| was 0.98, against 0.99999 for the event times and their own draws. They could be real values, or derived by a step not identified here.
- **Stream positions 0–121.** 122 draws precede patient 1 (twice the 61 patients, possibly a coincidence). No column of the sheet matches them.
- **How `OS_Status` was assigned.** The recipe takes the status as given. Whether the status or the time came first cannot be told from the sheet.
- **All other columns** (`Age`, stage, grade, invasion, `ANKRD62_Expression`, the free-text "_Original" columns) are not reproduced by any generator tried.

## Open checks

- Tables S2 and S3 and Figure 2C were not available here (only the sheet `s004` was screened). Whether Figure 2C's Kaplan–Meier curves are drawn from these `DFS_Months` values is unchecked.
- No earlier version (preprint, thesis, conference paper) by these authors was looked for beyond the files in the paper folder.
- Whether the values come from a simulation or placeholder step, or whether the same seed-999 recipe underlies other files of this study, is unknown.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.

The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | CAM4-15-e71822-s004.xlsx [Sheet2], column 'OS_Months' | `np.random.seed(999)`, then `36 + 48 * np.random.random_sample(164)` | `rng(999)`, then `36 + 48 * rand(164, 1)` | 141–163 | 23 of 23 |
| F1B2 | CAM4-15-e71822-s004.xlsx [Sheet2], column 'OS_Months' | `np.random.seed(999)`, then `36 + 48 * np.random.random_sample(181)` | `rng(999)`, then `36 + 48 * rand(181, 1)` | 165–180 | 15 of 15 |
| F1B3 | CAM4-15-e71822-s004.xlsx [Sheet2], column 'DFS_Months' | `np.random.seed(999)`, then `36 + 48 * np.random.random_sample(177)` | `rng(999)`, then `36 + 48 * rand(177, 1)` | 166–176 | 11 of 11 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | the paper, the values, the generating recipe, checks, what is not explained, status |
| `table_S1.csv` | Table S1 (all 61 rows, the paper's column names), transcribed from the supplementary xlsx by `transcribe.py` |
| `transcribe.py` | xlsx to CSV (needs openpyxl and `sources/CAM4-15-e71822-s004.xlsx`) |
| `replay.py` | regenerates `OS_Months` and `DFS_Months` with NumPy and compares every cell; exits non-zero on any mismatch |
| `checks.py` | consistency checks that need no generator, plus a scan of the other columns against the stream |
| `compare.csv` | published value, generated value (exact generator output) and diff (published − generated), written by `replay.py` |
| `screen/` | `rngdetect screen` outputs for `Age`, the 8 DFS rows and the OS/DFS columns, with the input CSVs |
| `sources/` | the downloaded supplementary xlsx; not committed (see `.gitignore`) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "This work was supported by Guangzhou Panyu District science and technology plan major medical and health projects, 2022‐Z04‐113."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

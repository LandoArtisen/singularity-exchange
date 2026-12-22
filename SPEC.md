# Singularity clock: method specification

Status: frozen before any data series is downloaded. Written 2026-12-18.
Any later change is a new numbered revision with its own hash; old revisions stay in git.

## 1. Definition

The singularity is the first moment when all three conditions hold at once.
Time is counted from 2022-11-30 (UTC), the date on OpenAI's post "Introducing ChatGPT"
(https://openai.com/blog/chatgpt, opened 2026-12-18).

1. **Coverage.** In every domain in section 2, at least 80% of registered information
   sources have had at least 20% of their knowledge found, understood, processed, run or
   computed over by AI.
2. **Compounding.** Digital thinking output, counted in tokens generated, grew by at least
   1.618x in each of the last 4 closed six-month steps. Steps are counted from 2022-11-30;
   step boundaries fall on 30 May / 31 May and 30 November each year.
3. **Closure.** AI produces at least 50% of the real improvement in its own capability
   (algorithm speedups, efficiency gains, research and code that shipped).

## 2. Coverage domains (fixed list)

natural sciences; mathematics; medicine and biology; law and government; software and code;
engineering; economics and social sciences; history and humanities; arts and culture.

Coverage is decided by the slowest domain.

## 3. Source acceptance rule

A source is accepted only if all four hold:

- Published by the party that measures the quantity, or by an official data issuer.
- A dated series with at least 6 points.
- Fetchable by a script from the Mac mini, with no login a script cannot hold.
- Value and date are readable by code, with no language model in the loop.

A lead that fails is dropped and named in the audit with the rule it failed.
Every accepted source has a row in `sources.csv` with the URL that was opened and the date.

## 4. Proxy rule

Where a condition has no direct measurement, one proxy series stands in for it.
A proxy needs, in writing, before any fit:

- the sentence from its publisher saying what it measures;
- a mapping from proxy value to the condition's own scale, with a low, central and high
  version of that mapping;
- the owner's approval of the mapping.

A condition with neither a direct source nor an approved proxy is reported as UNMEASURED.
The page labels every reading MEASURED or PROXY.

## 5. Model

- **Coverage and Closure:** share s(t) follows a logistic curve; log-odds grow linearly in
  time. Fit by least squares on log-odds. Date = when the central mapping crosses the
  threshold (0.80 or 0.50).
- **Compounding:** ratio r(n) = tokens in step n / tokens in step n-1, closed steps only.
  A step is closed when its end date plus the source's publication lag is before the
  retrieval time. Good steps in a row k = count of consecutive closed steps, newest first,
  with r >= 1.618, capped at 4. If the newest closed step has r < 1.618 the clock is PAUSED.
  Otherwise Compounding lands in (4 - k) steps.
- **Clock date:** the latest of the three condition dates.

## 6. Uncertainty

10,000 simulated draws. Each draw samples: fit coefficients from their estimated error,
the proxy mapping between its low and high versions, and next-step token growth from the
spread of the last 4 closed ratios. Reported: median date, 10th and 90th percentile dates,
share of draws each condition decides, share of draws PAUSED. The clock counts to the median.
The random seed is the run id, so any run can be reproduced.

## 7. Backtest and the UNCHECKED rule

For each series: refit using only points older than 12 months before the newest point,
predict the held-out points, compare.

- Share series: UNCHECKED if the median absolute error exceeds 0.5 log-odds.
- Token series: UNCHECKED if any held-out step ratio is mis-predicted by more than 25%.
- Fewer than 3 held-out points: UNCHECKED (cannot be tested).

An UNCHECKED condition is shown as such on the page. It still contributes its date, with
the label beside it.

## 8. Run rules

- Runs at 00:00 and 12:00 UTC. Each run writes a new folder named by its UTC start time.
- Per source and run: HTTP status, bytes, parsed item count, value, the value's own date.
- Zero items from a source that normally has items: the reading is UNCHECKED, the last good
  value is kept and flagged stale. A stale value older than 3 publication cycles turns the
  condition UNCHECKED.
- `readings.csv` is append-only: `run_id, source_id, value, value_date, fetched_at_utc`
  (dates ISO 8601, UTC).
- The first line of the ledger is the SHA-256 of this file.

## 10. Revision 2 (2026-12-18): approved proxies and their mappings

Owner approval, 2026-12-18: OpenRouter tokens for Compounding; Epoch benchmark scores for
Coverage; both the paper-share series and the METR horizon series for Closure.

Disclosure: these mappings were written after the source audit, which showed file
structures, date ranges, and the November 2026 values of the paper-share series (math 53.7%,
statistics 28.8%, physics 27.2%, biology 23.5%). No benchmark score, token total or horizon
value had been read, and no fit had been run.

### 10.1 Compounding proxy: OR-RANK-DAILY

- Tokens per day = sum of `total_tokens` over all rows for that date, including `other`.
- A step's level = mean tokens per day over the days of the step that have data. A step with
  data for under 90% of its days is PARTIAL and is labelled so.
- Ratio r(n) = level(n) / level(n-1). A ratio with no data is UNMEASURED and counts as not good.
- Proxy range: each ratio is multiplied by a factor drawn evenly from 0.85 to 1.15, for the
  unknown drift in OpenRouter's share of all tokens.
- Future ratios are drawn log-normally from the measured ratios (spread at least 0.15 in logs).
- Clarifies section 5: Compounding lands at the end of the step in which the 4th consecutive
  good ratio closes.

### 10.2 Coverage proxy: EPOCH-BENCH

- Normalised score = (score x scale - random_baseline) / (score_ceiling - random_baseline),
  from `benchmark_metadata.csv`.
- A benchmark is PASSED at date t when the best normalised score among models released on or
  before t reaches the bar. The bar stands in for "20% of a source's knowledge": drawn evenly
  from 0.20 to 0.50, central value 0.35.
- Domain share at t = passed benchmarks / benchmarks of that domain released on or before t.
- `domain_map.csv` assigns each benchmark file to one SPEC domain by its name alone, before
  any score is read. Names that do not clearly belong to one domain go to `general`, which is
  not a SPEC domain and is left out.
- A benchmark marked `superseded_by` in the metadata is left out, so one test is not counted twice.
- A domain with fewer than 3 benchmarks is UNMEASURED. Coverage is decided by the slowest
  measured domain, and the page states how many of the 9 domains are measured.
- Fit: logistic on monthly shares over the last 36 months, shares clipped to 0.02..0.98.
  A domain whose latest share is 0.80 or more is met now. A flat or falling fit gives no date.

### 10.3 Closure proxies: EPOCH-RESEARCH-USE and METR-HORIZON

- (a) Paper share p(t) = plain mean over the four fields of acknowledged / examined, rows with
  an empty subfield. Closure log-odds = log-odds of p minus an offset d, because papers that
  used AI overstate progress made by AI. d is drawn evenly from 0.5 to 2.5, central 1.5.
  Fit: straight line on log-odds over the last 24 months.
- (b) Horizon h(t) = frontier 50% time horizon in hours (running maximum by release date),
  straight-line fit of log h on time from 2023-01-01. Closure share = h / (h + H), where H is
  the task length at which AI does half the work: drawn log-evenly from 40 hours to 2,000 hours,
  central 167 hours. METR's own caution applies: "Measurements above 16 hrs are unreliable with
  our current task suite."
- Closure date = the later of (a) and (b) in each draw. Both proxies must agree.

### 10.4 Backtest rule for the horizon series

Not covered by section 7: UNCHECKED if the median absolute error of held-out log h exceeds 0.5
(natural log), or fewer than 3 points are held out.

## 11. Revision 3 (2026-12-18): proxies added after the Deep Research source search

Owner approval, 2026-12-18: MMLU-Pro as the Coverage proxy for the missing domains, joined to
model release dates; the botcommits series as a third Closure proxy.

Disclosure: before this revision was written, the following had been seen: the results of the
first baseline (run 20261218T081150Z); MMLU-Pro's column names, one row of scores (GPT-4o
2024-05-13), and the date range of its datable models; the botcommits field names, its monthly
`total6` totals, three months of `pushes`, and its headline share of 17.8% for 2026-07. No fit
had been run on either new series.

### 11.1 Coverage, second measure: MMLU-PRO

- Scores: `results.csv` of TIGER-Lab/mmlu_pro_leaderboard_submission. Dates: `Publication date`
  in Epoch AI's `all_ai_models.csv`, matched on model name after lower-casing and removing
  bracketed text and every non-alphanumeric character. Unmatched models are left out and counted.
- Subject to domain: natural sciences = Chemistry, Physics; mathematics = Math; medicine and
  biology = Biology, Health; law and government = Law; software and code = Computer Science;
  engineering = Engineering; economics and social sciences = Economics, Business, Psychology;
  history and humanities = History, Philosophy. Arts and culture has no subject: UNMEASURED.
- Normalised score = (score - 0.10) / 0.90. The test has ten options ("from four to ten
  options", arXiv 2406.01574), so chance is 0.10.
- Subject frontier at t = best normalised score among dated models published on or before t.
  Domain share at t = mean of its subjects' frontiers. Each question stands for a piece of the
  domain's knowledge, so the share answered stands for the share of sources covered.
- Contamination discount c, drawn evenly from 0 to 0.10 (central 0.05), is subtracted, because
  the test is public and static. A domain is met when share - c reaches 0.80.
- Fit: logistic on monthly shares over the last 36 months of the series.
- A domain counts as measured with at least 1 MMLU-Pro subject or at least 3 usable Epoch
  benchmarks. Where both measures exist the later date counts.
- A series whose newest point is more than 3 months before retrieval is flagged STALE. It is
  still used, extended by its fit.

### 11.2 Closure, third proxy: BOTCOMMITS

- Share in month m = `total6` / `pushes` from botcommits.dev/data.json, full months only. `total6`
  is the publisher's sum of AI-attributed commits across its tool families; `pushes` is GitHub
  push events.
- Closure log-odds = log-odds of that share minus an offset d3, drawn evenly from 0 to 2,
  central 1.0. The series covers all software, not AI research, and counts only commits that
  carry an AI attribution.
- Fit: straight line on log-odds over the last 12 full months, shares clipped to 0.0001..0.98.
- Closure date = the latest of the three proxies in each draw.
- Backtest: the share rule of section 7. STALE flag as in 11.1.

### 11.3 Token cross-check: EPOCH-USAGE

Epoch AI's `ai_companies_usage_reports.csv` (company disclosures of daily tokens) is reported
beside the OpenRouter ratios as a cross-check. It does not enter the clock.

## 12. Revision 4 (2026-12-18): fixed random seed

Section 6 seeded the draws with the run id. Two runs on the same readings then gave different
medians (runs `20261218T090943Z` and `20261218T094646Z`: 2028-10-04 and 2028-10-03), so the
clock would move when no reading had moved.

- From this revision the seed is the fixed text `singularity-clock-spec-rev4` for every run.
  It was chosen without trying any other seed. Any run can still be reproduced from its run folder.
- The seed changes only with a numbered revision of this file.
- "Days moved since the last run" is reported only between two runs made under the same
  SPEC hash. Otherwise it is reported as not comparable.
- Nothing else changes: same sources, fits, mappings, draw count and backtest limits.

## 13. Revision 5 (2026-12-19): two more Coverage proxies

Status: written 2026-12-19 before any score or rating from either new source was read. It was
held in `SPEC_rev5_PENDING.md` (SHA-256 `b075f92649a1ae6068642159b066e84567082a511cdc165c2c50edf70bd35ec2`)
until the code followed it, because `model.py` stamps every run with the hash of this file.
Adopted here 2026-12-19 with only this paragraph and the next one changed.

Owner approval, 2026-12-19: Artificial Analysis for Coverage; LMArena for arts and culture only;
Closure and Compounding unchanged. The three mapping ranges in 13.1 and 13.2 were approved the
same day ("use your numbers"), before any fit. Section 13.1 is not yet in the code: no API key
exists, so that measure is absent, as 13.1 provides.

Disclosure: before this revision was written, the following had been seen.

- The results of every run through `20261219T000501Z`.
- Artificial Analysis: field names, the six Capability Index compositions on the methodology
  page, and the one example response in the API description (GLM-5.3 (Max), released 2026-08-18:
  intelligence 32, finance and accounting 42, strategy and ops 47, legal 36, healthcare and
  medical 39, engineering 38, economics 39, omniscience 6, openness 33, cyber 36). These example
  values are far under the 0.80 threshold, so it can be foreseen that this proxy gives later
  Coverage dates than MMLU-Pro. No other model's values were seen.
- LMArena: column names, category names, the row count (1,336,104), and the publish-date range
  (262 dates, 2023-05-08 to 2026-12-18). No rating was seen.
- From the source search of the same day, values for series this revision does not adopt: lab
  statements on the share of code written by AI, press figures for daily tokens, one Requesty
  headline share. Listed in the session record.

### 13.1 Coverage, third measure: AA-INDEX

- Source: `GET https://artificialanalysis.ai/api/v2/language/models/free` with an `x-api-key`
  header (free tier, 100 requests per 24 hours; the clock uses 2). Publisher's sentence
  (https://artificialanalysis.ai/methodology/capability-indexes, opened 2026-12-19): "Artificial
  Analysis Capability Indexes measure how well models perform on specific professional use cases,
  such as legal, healthcare, or finance work."
- Fields used: `release_date` and, under `evaluations`, four Capability Indexes.
- Index to domain: law and government = legal; medicine and biology = healthcare and medical;
  engineering = engineering; economics and social sciences = mean of economics and finance and
  accounting. The strategy and ops index and the intelligence index are not used.
- Scale: the methodology page does not state the scale. 0 to 100 is assumed. A value outside
  0 to 100 stops the run for this source and is reported.
- Frontier at t = best index among models with `release_date` on or before t. A null index is
  skipped. All values come from one snapshot, so one index version applies to every model.
- Domain share at t = (frontier / 100) / q, clipped to 0.02..0.98. q is the index level treated
  as full coverage: drawn evenly from 0.70 to 1.00, central 0.85. Reason: each index mixes
  knowledge recall with agentic task completion, and the definition asks only that knowledge was
  processed, so a perfect score is not required. A domain is met when its share reaches 0.80.
- Fit: logistic on monthly shares over the last 36 months of the series.
- A domain is measured by AA-INDEX only with frontier values in at least 6 distinct months.
- STALE when the newest `release_date` carrying that index is more than 3 months before retrieval.
- No key, or a failed fetch with no earlier good copy: the measure is absent and the page says so.
  The other measures are used as before.
- Terms: "Use of the API requires attribution across all tiers." The page's source list names and
  links Artificial Analysis.

### 13.2 Coverage, arts and culture only: LMARENA-TEXT

- Source: `https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset/resolve/main/text/full-00000-of-00001.parquet`
  (CC BY 4.0). Publisher's sentence (dataset README, opened 2026-12-19): "Historical snapshots of
  the [Arena](https://arena.ai/leaderboard) leaderboard." Column `rating` is described there as
  "Arena Score".
- Categories used: `creative_writing` and `industry_entertainment_and_sports_and_media`. A
  category name missing from the file is dropped and reported. No other name is substituted.
- This is a human-preference rating, not a test score. It is used for arts and culture because
  that domain has no other measure. It is used for no other domain.
- The README lists changes to the rating method over time, so ratings are compared only inside
  one snapshot, never across snapshots.
- Reference model, per category: the top-rated model on the first publish date on which the
  category appears.
- Gap g, per snapshot = top rating minus the reference model's rating, same category, same
  snapshot. A snapshot that does not list the reference model is skipped and counted.
- Monthly value = the last usable snapshot of the month.
- Share = 1 / (1 + 10^((d - g) / 400)). This is the chance that the leading model is preferred
  over a model d points above the first leader. d is drawn evenly from 0 to 400, central 200.
  The 400-point logistic scale is assumed; the README does not state it.
- Arts and culture share = mean of the two category shares, or the one that exists that month.
  Met when the share reaches 0.80.
- Fit: logistic on monthly shares over the last 36 months, shares clipped to 0.02..0.98.
- Measured only with at least 6 monthly values. STALE when the newest publish date is more than
  3 months before retrieval.

### 13.3 How the measures combine

- A domain counts as measured with at least 1 MMLU-Pro subject, or at least 3 usable Epoch
  benchmarks, or an AA-INDEX series under 13.1, or, for arts and culture, the series under 13.2.
- Where a domain has more than one measure, the latest date counts, as in section 11.1.
- Coverage is still decided by the slowest measured domain.
- Backtest: the share rule of section 7 for each new series (up to 4 for AA-INDEX, 1 for
  LMARENA-TEXT).
- All three conditions stay labelled PROXY.

### 13.4 What does not change

- Closure and Compounding: same sources, mappings and fits as revision 4. The 2026-12-19 search
  found no candidate for either that passes section 3.
- The seed stays `singularity-clock-spec-rev4`. Draw count and backtest limits are unchanged.
- "Days moved" is not comparable between a revision 4 run and a revision 5 run (section 12).

## 14. Revision 6 (2026-12-19): AA-INDEX read directly against 80 out of 100

Status: written 2026-12-19 before any score from Artificial Analysis was read. Held in
`SPEC_rev6_HELD.md` until the owner turns it on, because `model.py` stamps every run with the
hash of `SPEC.md`.

Owner approval, 2026-12-19: asked to choose between the 0.70 to 1.00 range of section 13.1
(option A) and reading the index directly against 80 out of 100 (option B), the owner answered
"B".

Reason: the 0.85 central level of section 13.1 was the author's judgement and no publisher states
it. The definition in section 1 already sets 80%. Reading the index against 80 removes one
judgement number.

Disclosure: before this revision was written, the following had been seen in addition to the
list in section 13.

- The revision 5 test run of 2026-12-19 (LMArena only, no Artificial Analysis): median
  2032-05-22, with arts and culture the slowest domain in 0.9998 of draws.
- Artificial Analysis: an API key was stored and tested. Only the HTTP status and the size of
  the response were read (200, 227,088 bytes; a false key returned 401). No score was read.
- It can be foreseen that this revision gives later AA-INDEX dates than section 13.1 as first
  written, because the same index value now maps to a smaller share.

### 14.1 Change to section 13.1

- Domain share at t = frontier / 100, clipped to 0.02..0.98. There is no level q and no draw
  for it. A domain is met when its share reaches 0.80, which is an index value of 80.
- Everything else in section 13.1 stands.

### 14.2 Details section 13.1 left open, fixed here before the data is read

- Fields: `artificial_analysis_legal_index`, `artificial_analysis_healthcare_and_medical_index`,
  `artificial_analysis_engineering_index`, `artificial_analysis_economics_index`,
  `artificial_analysis_finance_and_accounting_index`.
- Pages: the endpoint is read page by page (`page=1, 2, ...`) while `pagination.has_more` is
  true, to at most 10 pages. A page that fails stops the source for this run.
- Kept on disk: model name, `release_date` and the five fields. Nothing else is kept.
- Scale guard: a value under 0 or over 100 stops the source. So does an index whose largest
  value over every model is 1.0 or less, because that would mean a 0 to 1 scale.
- Economics and social sciences: the frontier of each of its two indexes is taken first, then
  the two frontiers are averaged. Both must exist.
- Monthly series: one value per month end, from the month of the first model carrying the index
  to the month of the newest model carrying it.
- "At least 6 distinct months" means both: the monthly series has at least 6 values, and the
  models carrying the index were released in at least 6 different calendar months.
- A fit that is flat or falling gives no date, as for every other share series.
- No new random draw is made for AA-INDEX beyond the fit noise of section 6.
- Key: environment variable `ARTIFICIAL_ANALYSIS_API_KEY`, or on TBC-HOME a user-scope DPAPI
  blob. It is never printed or logged.
- Where the slowest domain is decided by AA-INDEX, the page's Coverage reading names Artificial
  Analysis and gives that share.

### 14.3 What does not change

- Section 13.2 (LMARENA-TEXT), section 13.3 and section 13.4.
- The mapping numbers of section 13.2 were not changed after the revision 5 test run.
- The seed stays `singularity-clock-spec-rev4`.

## 9. What would change the method

Only a numbered revision of this file, made before the affected data is looked at, with the
reason written in the revision. A result that looks wrong is not a reason.

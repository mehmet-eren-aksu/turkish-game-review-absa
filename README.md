# Aspect-based sentiment analysis of Turkish puzzle game reviews on Google Play

[![checks](https://github.com/mehmet-eren-aksu/turkish-game-review-absa/actions/workflows/checks.yml/badge.svg)](https://github.com/mehmet-eren-aksu/turkish-game-review-absa/actions/workflows/checks.yml)

**English** · [Türkçe](README.tr.md)

We used a large language model (Claude Fable 5.2) as a teacher to label Turkish game reviews, trained BERTurk on those labels, compared both models with a hand-labelled gold set, and published the results for 39,364 reviews of 7 puzzle games on a dashboard.

## In short
- **39,364** Turkish reviews of 7 puzzle games from 5 studios were labelled by the model. In addition, 20,488 reviews of 101 Okey Plus were used to test the model on a genre it never saw.
- Agreement with the hand-labelled gold set (micro-F1): student BERTurk **0.66**, teacher Fable **0.73**. The student trails the teacher by 0.07 [0.02–0.11].

**Dashboard (in Turkish):** https://mehmet-eren-aksu.github.io/turkish-game-review-absa/
To open it locally, double-click `docs/index.html`.

![Dashboard: share of topics in Royal Match reviews](assets/dashboard.png)

## Questions
- On which topics do reviews of Dream Games and Peak games differ?
- Which topics are behind 1-star reviews?
- How close to a human can a small model distilled from a large language model get, and how much does it drop on a game genre it has never seen?

## Data

Google Play, `lang=tr`, newest reviews first, collected on 15 November 2026. Android only.

| Game | Studio | Clean reviews | Oldest | Newest |
|---|---|---:|---|---|
| Royal Match | Dream Games | 12,741 | 2020-07 | 2026-11 |
| Royal Kingdom | Dream Games | 3,450 | 2023-04 | 2026-11 |
| Toon Blast | Peak | 10,058 | 2017-03 | 2026-11 |
| Toy Blast | Peak | 11,731 | 2014-10 | 2026-11 |
| Pixel Flow | Loom Games | 257 | 2025-10 | 2026-11 |
| Magic Sort | Grand Games | 415 | 2024-06 | 2026-11 |
| Color Block Jam | Rollic | 712 | 2024-12 | 2026-11 |

Appendix (generalisation test, not part of the main analysis):

| Game | Studio | Clean reviews | Oldest | Newest |
|---|---|---:|---|---|
| 101 Okey Plus | Zynga | 20,488 | 2023-11 | 2026-11 |

**Game selection:** the top-grossing puzzle games of the 5 largest Turkish studios by 2026 in-app purchase revenue, from Pocket Gamer's October 2026 list. Match Factory (Peak) had only 75 Turkish reviews in the store and was replaced by Toy Blast.

**Cleaning:**
- Deduplicated by `review_id`.
- Reviews shorter than 4 words or made only of emoji were dropped.
- Non-Turkish reviews were removed with `lingua`.
- Reviews with identical text from different people stay in the analysis. Samples and training data keep one review per text, and no text appears in both training and test data.

## Labels

Each review gets one or more **(topic, polarity)** pairs. Polarities: complaint, praise, request.

Topics: technical · gameplay and content · ads · misleading ads · difficulty and fairness · monetisation · account and support · lives and waiting · events and social · general · other.

Definitions and boundary rules (in Turkish): [`plan/taxonomy.md`](plan/taxonomy.md). The model learns the 20 pairs with at least 15 training examples plus an "other" class: 21 classes in total. In the reports (dashboard and the tables below) "general praise" and "gameplay praise" are merged into one **"general and gameplay praise"** row: whether praise is about the game as a whole or about its gameplay is unclear even for a human labeller. The model still predicts the two separately; the merged row counts reviews that have either. The reports therefore have 20 topic rows.

## Method

1. **Sampling** (`src/sample.py`, `src/extend_pool.py`, seed 42)
   - The gold set was set aside first: 20 reviews from each puzzle game and 100 Okey reviews.
   - Then the Fable pool was built: up to 400 reviews per game, 2,626 in total.
   - Both are balanced by star rating, and by time within each star. A random draw would be 60% 5-star reviews, and topics concentrated in middle ratings (difficulty, monetisation, requests) would have very few examples for training and testing; balancing gives every topic enough examples. The cost is that the error on the real distribution has to be measured separately (step 7). Pixel Flow and Magic Sort did not have enough reviews, so the pool took all that were left.
2. **Teacher labels** (`src/label_batch.py`)
   - Fable 5.2 labelled the pool in batches of 100, looking at the text only; it did not see the star rating.
   - Labelling was done inside a Claude Code session; no paid API was used.
   - 200 reviews were relabelled in a separate session: exact match between the two rounds 87%, Cohen's kappa 0.93 (`src/consistency.py`).
3. **Gold set** (`tools/label_gold.html`)
   - The project owner labelled 240 reviews by hand: 140 puzzle and 100 Okey.
   - The labelling tool shows neither Fable's labels nor the star rating.
   - Gold set reviews are not in the training data or the Fable pool.
   - The gold set is one person's labels and is not error-free. Scores should therefore be read as **agreement** with this person, not as absolute accuracy; where Fable and the human disagree, it is not known which one is right.
4. **Training** (`src/train_baseline.py`, `src/train_bert.py`)
   - Baseline: TF-IDF and logistic regression.
   - Main model: `dbmdz/bert-base-turkish-cased` with a multi-label head, up to 128 tokens, trained on a MacBook Air M3 (MPS).
   - 2,346 training and 280 validation reviews. Early stopping and per-label thresholds were tuned on the validation set only.
5. **Evaluation** (`src/evaluate.py`)
   - **F1:** how well the model's labels for a topic overlap with the reference labels. It accounts for both "how many of the model's labels are right" (precision) and "how many of the reference labels it found" (recall). 1 is full agreement, 0 is none.
   - **Micro-F1:** every (review, topic) decision is counted in one pool. Frequent topics (e.g. ad complaints) dominate; read it as overall accuracy.
   - **Macro-F1:** F1 is computed for each topic and then averaged. Rare topics weigh as much as frequent ones, so macro-F1 shows the model's weakness on rare topics and is always lower. Topics absent from both the reference and the prediction are left out of the average.
   - **95% interval (bootstrap):** the 140 reviews were resampled with replacement 1,000 times and the score recomputed each time. The middle 95% shows where the score would most likely fall with another 140 reviews.
6. **Analysis** (`src/infer.py`, `src/aggregate.py`)
   - The model labelled all clean reviews.
   - Shares are recency-weighted: `w = 0.5 ^ (age / 365 days)`. The half-life can be changed on the dashboard.
   - The half-life is a trade-off. With a shorter one, Peak games rest on a few hundred recent reviews (at 180 days Toy Blast's effective sample is 189). With a longer one, Peak's older years dominate: at 365 days the weighted mean age of reviews is 3.2 years for Toy Blast and 1.3 years for Royal Match.
   - A studio's value is the plain mean of its games' shares, so a game with many reviews does not dominate its studio.
   - Confidence intervals use the weighted effective sample size (Σw)² / Σw² (Wilson).
7. **Natural-distribution audit** (`src/audit_sample.py`, `src/audit.py`)
   - **Why:** the gold and validation sets are balanced by star rating (equal numbers per star). In reality 60% of puzzle reviews are 5-star and 24% are 1-star; 2–4 stars make up 16%. The model's thresholds were tuned on the balanced set, while the dashboard shares come from the real distribution. We needed to see separately which topics the model over- or under-counts on the real distribution, and whether model error leaks into the Dream–Peak differences.
   - **How:** 533 reviews were drawn at random, regardless of star rating, from the last 365 days of the four Dream and Peak games and labelled by Fable. The model was compared with Fable on the same reviews. The reference is Fable, not a human (the labeller closest to the human, 0.73). This set was not used for training and stays an independent test.
   - **What we learned:**
     - On the real distribution the model agrees well with Fable: micro-F1 0.78 [0.75–0.81].
     - But it gives more labels per review (1.65 vs 1.49). It counts technical complaints 1.57×, account and support complaints 1.30× and difficulty complaints 1.19× as often as Fable; these shares are inflated on the dashboard. General and gameplay praise it counts correctly (0.99×).
     - In the Dream–Peak comparison the model measures the misleading-ads difference correctly (+13.7 / +13.7), but differs from Fable on events-and-social and technical complaints. The cause is the chat-closure complaints of recent months: our schema counts them as events and social, the model counts them as technical (see "Technical and chat closure" below). The studio comparison below therefore rests on the audit's numbers, not the model's.

## Results

### Model scorecard (reference: 140 hand-labelled puzzle reviews)

The reference is one person's labels; the scores show agreement with that person.

| | Micro-F1 | Macro-F1 |
|---|---|---|
| Fable 5.2 (teacher) | 0.729 [0.670–0.786] | 0.629 [0.516–0.696] |
| BERTurk (student) | 0.660 [0.607–0.714] | 0.514 [0.415–0.577] |
| TF-IDF + logistic regression | 0.590 [0.528–0.648] | 0.397 [0.321–0.487] |
| Distillation loss (teacher − student) | 0.069 [0.023–0.114] | 0.115 [0.033–0.183] |

- Ranking: Fable > BERTurk > baseline.
- **Learning curve:** validation micro-F1 is 0.56 with 350 training reviews, 0.67 with 700, 0.73 with 1,120 and 0.80 with 2,346. The curve is still rising, so more labels would most likely still help.
- **Strengths and weaknesses by topic:** BERTurk is strong on ad complaints (F1 0.98) and technical complaints (0.83). The weakest common class is "gameplay praise" (0.48). The human labeller marked 47 reviews in this class, Fable 29, BERTurk 24. The gap mostly does not come from the boundary between "general praise" and "gameplay praise": of the 43 reviews where both saw praise, only 9 were split differently. The real gap is passing praise inside complaints ("the game is fun but ..."): in 23 of the 26 reviews where the human labelled praise and Fable did not, the review also contains a complaint. The schema did not define this case explicitly; Fable labelled only the complaint, the human labelled both. Merging the two praise classes raises agreement a little (BERTurk 0.69, Fable 0.75), but the gap on praise inside complaints stays.

### Dream Games vs Peak (last year, 533-review audit)

This comparison covers not the whole studios but **two games from each**, chosen among their top-grossing puzzle games: Royal Match and Royal Kingdom from Dream Games, Toon Blast and Toy Blast from Peak. Peak's listed game Match Factory had too few Turkish reviews and was replaced by Toy Blast.

The difference is the Dream Games share minus the Peak share (percentage points), with games weighted equally. The reference is Fable's labels on these reviews; next to it is the difference the model finds on the same reviews.

| Topic | Difference (Fable) | 95% interval | Difference (model) |
|---|---:|---|---:|
| Misleading-ad complaints | +13.7 | +9.4 … +17.9 | +13.7 |
| Events and social complaints | −11.4 | −16.2 … −6.7 | −1.1 |
| Difficulty and fairness complaints | −7.1 | −13.5 … −0.7 | −6.4 |
| Ad praise | +6.1 | +2.2 … +9.9 | +6.1 |
| Account and support complaints | −4.2 | −9.9 … +1.4 | −7.1 |
| Technical complaints | −1.8 | −8.0 … +4.3 | −9.2 |

- **Misleading ads:** clearly more frequent in Dream Games reviews, especially Royal Kingdom. The model measures this correctly.
- **Events and social:** more frequent in Peak reviews. Two thirds of these complaints (21 of 32) are about chat being closed in some regions in recent months.
- **Technical and chat closure:** the model counts chat-closure complaints as technical problems; our schema ([`plan/taxonomy.md`](plan/taxonomy.md)) counts them as events and social. The boundary is debatable. The schema's reasoning: chat did not break, it was deliberately closed by region, and the game says so with a notice. On the other hand, some players write "I can't type, is something wrong?" without knowing it was closed; to them it is a malfunction. If the 19 chat-closure reviews found by keyword (17 Toon Blast, 2 Toy Blast) are counted as technical, the differences change as follows:

  | Topic (Dream − Peak, points) | Counted as social (schema) | Counted as technical | Model |
  |---|---:|---:|---:|
  | Technical complaints | −1.8 | −8.7 | −9.2 |
  | Events and social complaints | −11.4 | −4.6 | −1.1 |

  Whichever rule is chosen, the finding is the same: Peak players, mostly in Toon Blast, have been complaining about chat being closed in recent months. Only the topic the complaint is filed under changes. The rule was not changed in the model's favour after seeing the results.
- **Ad praise:** "no ads" praise is more frequent in Dream Games reviews.
- With 20 topics compared at once, one of them may look different by chance alone.

Details: `data/aggregates/audit_natural.json`, and on the dashboard below section 2.

## Appendix: a genre the model never saw (101 Okey Plus)

The model was trained on puzzle reviews only. 101 Okey Plus is a tile game; this section shows how the model labels reviews of a new genre. The reference is again 100 Okey reviews hand-labelled by one person. Section 6 on the dashboard.

| | Puzzle micro-F1 | Okey micro-F1 | Okey macro-F1 |
|---|---|---|---|
| Fable 5.2 (teacher) | 0.729 | 0.783 [0.713–0.855] | 0.664 [0.523–0.803] |
| BERTurk (student) | 0.660 | 0.614 [0.542–0.688] | 0.360 [0.296–0.497] |
| TF-IDF + logistic regression | 0.590 | 0.561 [0.482–0.638] | 0.295 [0.249–0.386] |
| Distillation loss | 0.069 | 0.169 [0.108–0.238] | 0.303 [0.146–0.401] |

- Fable does not drop on Okey; BERTurk's distillation loss rises from 0.07 to 0.17.
- BERTurk's drop from puzzle is 0.045 [−0.052; 0.141] in micro-F1 and 0.124 in macro-F1 on the same 13 labels. The micro-F1 interval includes zero: with 100 reviews the drop is not established.
- Largest drops: general praise (0.75 → 0.46; with general and gameplay praise counted together there is no drop: 0.69 → 0.77), account and support (0.67 → 0.42), technical (0.83 → 0.65). Ad and monetisation complaints carried over well to the new genre (0.89 and 0.76).
- **In Okey reviews the model found most often** ad complaints (32%), monetisation complaints (29%), technical complaints (22%) and difficulty complaints (20%). These are the topics the model recognises best on Okey (F1 0.57–0.89); shares of rarer topics are not reliable.

## Limitations
- **Android only:** no iOS reviews. The results describe people who write Turkish reviews on Google Play, not all players.
- **4-word rule:** the analysis uses reviews of 4 words or more; short reviews such as "nice game" are out of scope. The rule removes about 58% of raw reviews for Peak games and 37% for Dream Games. In hindsight this was a poor choice, but short reviews appear nowhere in training, the gold set or the audit, so removing the rule would need a new validation and it was kept.
- **Praise shares are conservative:** because the model follows Fable, it mostly does not count passing praise inside complaints ("fun but ..."), so praise shares on the dashboard stay low. The boundary between general and gameplay praise is unclear even for a human, so the two are one row in the reports.
- **Human labels:** the gold set is one person's labels; there was no second labeller and no relabelling by the same person, so human error was not measured.
- **Balanced sampling:** the gold set was not drawn at random but balanced by star rating (equal numbers per star). Its topic distribution therefore does not reflect the real one. The model's thresholds and early stopping were also tuned on a star-balanced validation set.
- **New topics:** because the training data spans a long period, the model can misclassify topics that appeared recently (e.g. chat closure). The 533-review Fable audit is the reference for the recent period (`data/aggregates/audit_natural.json`). The audit measures against Fable, not a human.
- **Model error:** shares are model estimates and are not corrected for model error. Confidence intervals cover sampling uncertainty only. In the last-year audit the model counts technical complaints 1.57×, account and support complaints 1.30× and difficulty complaints 1.19× as often as Fable.
- **Games with few reviews:** Peak games have very few reviews in the last 180 days (Toy Blast 41, Toon Blast 117). With a 365-day half-life their effective sample is about 1,000, but the shares then rest mostly on reviews 2–3 years old. Almost all Pixel Flow (257) and Magic Sort (415) reviews are in the training or test sets; their dashboard shares are uncertain.
- **Rare classes:** 11 of the 21 classes have fewer than 10 examples in the validation set. Their scores and shares are not reliable.
- **The studio comparison** rests on two games each, and the difference between games is often as large as the difference between studios. It is not a general judgement about the studios.
- **Single run:** each model was trained once with a single seed (42).

## Privacy
- User names were never stored.
- Raw review texts (`data/raw`, `data/clean`, `data/samples`), predictions and models are not in the repository.
- Label files in the repository hold only `review_id` and labels (checked by `tests/test_privacy.py`); the dashboard and this document contain no review quotes.

## Reproduce

Python 3.12, a `.venv` and pinned packages (`requirements.txt`):

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

Order (each step's output is the next step's input):

```bash
.venv/bin/python src/scrape.py --max 30000        # data/raw (not in git)
.venv/bin/python src/clean.py                     # data/clean
.venv/bin/python src/sample.py                    # gold set and Fable pool
.venv/bin/python src/extend_pool.py 400           # grows the pool to 400 per game
.venv/bin/python src/label_batch.py next          # batch of 100; labels are written in a Claude Code session
.venv/bin/python src/train_baseline.py
.venv/bin/python src/train_bert.py                # models/berturk (not in git)
.venv/bin/python src/evaluate.py                  # gold set: data/aggregates/evaluation.json
.venv/bin/python src/infer.py                     # data/predictions (not in git)
.venv/bin/python src/audit_sample.py && .venv/bin/python src/audit.py
.venv/bin/python src/aggregate.py                 # data/aggregates and docs/data/dashboard.js
node tools/check_dashboard.js                     # do the dashboard and aggregate.py give the same numbers?
```

Tests (`tests/`) cover the statistics (Wilson interval, recency weighting, F1, the merged praise class) and check that the committed label files contain no review text or user names. Tests and the dashboard check run automatically on every push (`.github/workflows/checks.yml`).

```bash
.venv/bin/pip install -r requirements-dev.txt && .venv/bin/python -m pytest -q
```

Store reviews change over time, so re-collected data will not be identical. The labels and aggregates in the repository belong to this run's data.

## How it was built
The research questions, labelling rules and every decision listed above (game choice, taxonomy, gold-set labels, what to keep and what to report) are the project owner's. Most of the code was written with Claude Code as a pair programmer; [`CLAUDE.md`](CLAUDE.md) holds the working rules it followed and [`PROGRESS.md`](PROGRESS.md) the session log (both in Turkish).

## Folders
- `src/`: data, training, evaluation and analysis code
- `tests/`: unit and privacy tests
- `plan/`: plan and taxonomy (Turkish)
- `config/games.yaml`: games and settings
- `data/labels/`: Fable and human labels (no text)
- `data/aggregates/`: aggregate counts and model scores
- `docs/`: dashboard (GitHub Pages)
- `tools/`: gold-set labelling tool, dashboard check
- `assets/`: README image

## License
Code is MIT-licensed ([`LICENSE`](LICENSE)). The labels and aggregates in the repository are shared under the same license; review texts are not included, and reviews belong to their authors.

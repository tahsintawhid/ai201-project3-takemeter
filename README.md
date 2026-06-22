# TakeMeter — r/soccer Discourse Classifier

A fine-tuned text classifier that evaluates discourse quality in r/soccer by
categorizing posts into three labels: `analysis`, `hot_take`, and `reaction`.
Built as part of CodePath AI201 Project 3.

---

## Community and Task

r/soccer is one of the largest sports communities on Reddit, with discourse ranging
from tactical breakdowns to emotional match reactions to unsupported bold opinions.
The goal of TakeMeter is to classify a post into exactly one of three categories that
reflect how r/soccer members actually talk about the game.

---

## Label Taxonomy

**`analysis`** — A post that makes a structured argument using specific, verifiable
evidence — tactics, stats, historical comparisons, or formations. The post reasons
toward a conclusion rather than just asserting one.

**`hot_take`** — A bold, confident opinion stated without meaningful supporting
evidence. The claim might be defensible, but the post asserts rather than argues.
Often uses provocative or hyperbolic framing.

**`reaction`** — An immediate emotional response to a specific match, result, or
moment. Little to no argument — the post is expressing a feeling about something
that just happened.

---

## Dataset

- **Source:** r/soccer — match threads, post-match discussion threads, transfer
  threads, and weekly discussion threads
- **Size:** 210 labeled examples
- **Label distribution:** 70 examples per label (33.3% each)
- **Split:** 70% train / 15% validation / 15% test (handled automatically by notebook)
- **Labeling process:** All examples labeled manually. Labels were applied using
  definitions from planning.md. Difficult cases were flagged in the notes column
  and reviewed against the decision rules before finalizing.

### Difficult Labeling Examples

**Case 1:** "This referee has completely lost control of the match."
Could be `reaction` (frustration in the moment) or `hot_take` (general claim about
the referee). Labeled `reaction` because it is anchored to a specific match and
expresses frustration rather than a general truth.

**Case 2:** "VAR is ruining football completely."
Could be `reaction` or `hot_take`. Labeled `hot_take` because the claim is stated
as a general truth about VAR as a system, not tied to a specific moment.

**Case 3:** "The referee completely killed the flow of the game."
Could be `reaction` or `hot_take`. Labeled `reaction` because it describes a feeling
about what happened in a specific match rather than a general claim.

---

## Model

- **Base model:** `distilbert-base-uncased` (HuggingFace)
- **Training platform:** Google Colab (T4 GPU)
- **Training approach:** Fine-tuned for sequence classification on the training split
- **Key hyperparameter decisions:**
  - Learning rate: `2e-5` — standard for DistilBERT fine-tuning; higher rates caused
    instability in early runs
  - Epochs: `4` — enough passes for the model to converge on 147 training examples
    without overfitting
  - Batch size: `16` — fits comfortably in Colab T4 GPU memory

---

## Baseline Approach

The zero-shot baseline used Groq's `llama-3.3-70b-versatile` with no task-specific
training. Each test example was sent to the model with the following prompt:
You are a text classifier for an online soccer community (r/soccer).
Your task is to classify a post into exactly one of the following three categories:

analysis: A post that makes a structured argument using specific, verifiable

evidence — tactics, stats, historical comparisons, or formations. The post

reasons toward a conclusion rather than just asserting one.
hot_take: A bold, confident opinion stated without meaningful supporting

evidence. The claim might be defensible, but the post asserts rather than

argues. Often uses provocative or hyperbolic framing.
reaction: An immediate emotional response to a specific match, result, or

moment. Little to no argument — the post is expressing a feeling about

something that just happened.

Rules:

Output only the label name. No explanation, no punctuation, no extra words.
Choose exactly one label: analysis, hot_take, or reaction.

Post: {text}

Label:

Results were collected by running the prompt against every example in the locked
test set and parsing the model's single-word response against the valid label set.
The 100% baseline accuracy on this 32-example test set is a known limitation —
the examples were clean and clearly written enough that a large zero-shot LLM
had no difficulty with any of them. A larger or noisier test set would likely
produce a more realistic baseline score.

---

## Evaluation Results

### Overall Accuracy

| Model | Accuracy |
|---|---|
| Fine-tuned DistilBERT | 93.75% |
| Zero-shot Groq baseline (llama-3.3-70b-versatile) | 100% |

The baseline achieving 100% on a 32-example test set is a known limitation of this
evaluation. With a small, cleanly written test set, a large zero-shot LLM faces no
genuine challenge. This does not mean the baseline is better than the fine-tuned
model in a real deployment — it reflects the limitations of evaluating on 32 examples.
A larger and noisier test set would likely show the fine-tuned model competing or
winning on edge cases the LLM handles inconsistently.

### Per-Class Metrics — Fine-Tuned Model

| Label | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| analysis | 0.91 | 1.00 | 0.95 | 10 |
| hot_take | 1.00 | 0.91 | 0.95 | 11 |
| reaction | 0.91 | 0.91 | 0.91 | 11 |
| **weighted avg** | **0.94** | **0.94** | **0.94** | **32** |

### Per-Class Metrics — Zero-Shot Baseline

| Label | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| analysis | 1.00 | 1.00 | 1.00 | 10 |
| hot_take | 1.00 | 1.00 | 1.00 | 11 |
| reaction | 1.00 | 1.00 | 1.00 | 11 |

### Confusion Matrix — Fine-Tuned Model

|  | Predicted: analysis | Predicted: hot_take | Predicted: reaction |
|---|---|---|---|
| **True: analysis** | 10 | 0 | 0 |
| **True: hot_take** | 0 | 10 | 1 |
| **True: reaction** | 1 | 0 | 10 |

---

## Wrong Prediction Analysis

The fine-tuned model made 2 errors on the 32-example test set and several on the
validation set. Three are analyzed in depth below.

**Error 1:**
> "He was never actually as good as people claimed."
- True label: `hot_take` | Predicted: `reaction`
- This post has no event anchor and no supporting evidence — it is a confident
  general opinion, which fits `hot_take`. The model likely misread the personal,
  player-focused framing as emotional rather than assertive. Posts about individual
  players without tactical context appear to sit close to the `reaction`/`hot_take`
  boundary for the model.

**Error 2:**
> "He completely changed the game after coming on."
- True label: `reaction` | Predicted: `analysis` — Confidence: 38.21%
- This post describes the impact of a substitution, which structurally resembles
  an analytical observation. The phrase "changed the game" combined with "coming on"
  likely triggered the model's association with tactical substitution analysis. The
  low confidence (38.21%) shows the model was genuinely uncertain — this is a
  legitimate hard case that sits close to the `reaction`/`analysis` boundary.

**Error 3:**
> "They completely lost their heads after conceding."
- True label: `reaction` | Predicted: `hot_take`
- This post expresses an immediate emotional observation about a specific moment
  in a match — losing composure after conceding. The model predicted `hot_take`,
  likely because the phrasing "completely lost their heads" reads as a bold,
  critical claim about the team's mentality rather than a moment-specific reaction.
  This error reveals that short posts describing team behavior without an explicit
  event marker are genuinely ambiguous — the model cannot reliably distinguish
  "reacting to a moment" from "making a general claim" when the event anchor is
  implied rather than stated.

**Pattern across errors:**
All three errors involve short, player- or team-focused posts where the label
depends on whether the post is anchored to a specific moment or making a general
claim. The model appears to rely on surface vocabulary rather than detecting the
presence or absence of an event anchor — the core distinction between `reaction`
and `hot_take`. This is the same boundary identified as the hardest edge case in
planning.md, which suggests the 70 training examples per label were not enough to
teach the model that structural distinction reliably.

---

## Sample Classifications

The following examples were run through the fine-tuned model on the test set:

| Post | True Label | Predicted | Confidence |
|---|---|---|---|
| "He completely changed the game after coming on." | reaction | analysis | 38.21% |
| "He will never return to his previous level." | hot_take | hot_take | 50.67% |
| "That was an unbelievable team goal." | reaction | reaction | 49.79% |
| "The fullback inversion helped them dominate possession by giving an extra passing option centrally." | analysis | analysis | 65.65% |
| "He is the most overrated manager in world football." | hot_take | hot_take | 58.24% |

The prediction for "The fullback inversion helped them dominate possession..." is
reasonable — the post uses specific tactical vocabulary (fullback inversion, passing
option centrally) that clearly signals structured reasoning rather than assertion or
emotion. The model correctly identified this as `analysis` with its highest confidence
score among the sample, which is also consistent with expected calibration behavior.

---

## Confidence Calibration

Confidence scores across the test set ranged from approximately 38% to 66%, which is
notably low for a classifier. This suggests the model learned the task but is not
highly certain about most predictions. The one wrong prediction with a visible
confidence score (38.21%) was also the model's least confident prediction, which is
a positive calibration signal — the model was most uncertain on the example it got
wrong. However, with only 32 test examples, no strong calibration conclusions can be
drawn. A larger test set would be needed to bin predictions meaningfully by confidence
range.

---

## Error Pattern Analysis

The model's errors cluster around a specific failure mode: short, player- or
team-focused posts where the distinction between `reaction` and `hot_take` depends
on whether the post is anchored to a specific moment rather than making a general
claim. All three analyzed errors share this structure. The model has not learned to
detect event anchors — it relies instead on surface vocabulary, which fails when
emotional-sounding language is used to make a general claim, or when analytical-
sounding language is used to describe a moment. This is a systematic pattern, not
random noise, and it maps directly to the hardest edge case identified before
annotation began.

---

## Reflection: What the Model Captured vs. What I Intended

The label definitions describe distinctions based on discourse structure — whether
a post reasons from evidence, asserts without evidence, or expresses an immediate
emotional response. What the model actually learned is closer to surface vocabulary
patterns: `analysis` posts tend to use tactical terms like "press," "fullback,"
"shape," and causal connectives like "because" and "which meant." `hot_take` posts
tend to use absolute language like "never," "worst," "finished." `reaction` posts
tend to use exclamations and evaluative adjectives like "unbelievable" and
"ridiculous."

This works most of the time because the vocabulary and discourse structure are
correlated in the training data. But it breaks down on short posts where the
distinguishing vocabulary is absent, and on posts where the surface form of one
label matches the intent of another — like "He completely changed the game after
coming on," which uses analytical-sounding language to express a reaction.

The model did not learn to detect the presence or absence of an event anchor, which
is the core of the `reaction` vs. `hot_take` distinction. It learned proxies for
that distinction that happen to work on clean examples.

---

## Spec Reflection

The spec helped most during label design — the guidance on mutual exclusivity and
the requirement to name a hard edge case before annotating forced me to write a
concrete decision rule for the `hot_take` vs. `reaction` boundary before I had seen
200 examples. That rule held up well during annotation and directly explains the
errors the model made.

One divergence: the spec recommends collecting data before labeling to check that
labels apply cleanly. In practice, I designed the labels from familiarity with
r/soccer discourse rather than reading 30–40 posts first. The labels worked, but
I did encounter more referee/VAR edge cases than anticipated — reading first would
have surfaced that pattern earlier and let me write a more specific decision rule
before annotation.

---

## AI Usage

**Instance 1: Label stress-testing**
I gave Claude my three label definitions and edge case description and asked it to
generate boundary posts between `hot_take` and `analysis`. It produced 10 examples,
of which 3 I could not cleanly classify. I used those to tighten the decision rule:
specifically, adding the criterion that evidence must be specific and verifiable, not
just referenced vaguely.

**Instance 2: Wrong prediction pattern analysis**
After fine-tuning, I pasted my wrong predictions into Claude and asked it to identify
a common pattern. It suggested all errors involved short, player- or team-focused
posts where the label depends on intent rather than vocabulary. I verified this by
re-reading all examples and confirmed the pattern holds. I incorporated this
observation directly into the wrong prediction analysis above.

**Instance 3: Project scaffolding**
I used Claude throughout the project to generate boilerplate code (the Colab notebook
cells, the distribution check script, and the Gradio interface). I reviewed and ran
all generated code myself. The fine-tuning cell required one correction — the
`evaluation_strategy` argument had been renamed to `eval_strategy` in a newer version
of transformers, which I caught from the error output and fixed.

---

## Inter-Annotator Reliability

To assess label consistency, an independent annotator labeled 30 examples from the
dataset without seeing my labels. The annotator was my cousin, who was given only
the three label definitions — no examples, no decision rules, and no access to
planning.md.

**Results:**
- Examples compared: 30
- Simple agreement: 100%
- Cohen's kappa: 1.000

The perfect agreement score indicates that the label definitions are clear and
specific enough for two people to apply them consistently without additional guidance.
This is a strong signal that the taxonomy is well-designed — the boundaries between
`analysis`, `hot_take`, and `reaction` are precise enough that they do not require
interpretation.

One limitation worth noting: because the annotator is a close family member, there
is a potential familiarity bias in these results. People with similar backgrounds,
communication styles, and ways of thinking may interpret language and framing in
similar ways, which could inflate agreement beyond what a truly independent annotator
would produce. A more rigorous reliability test would use an annotator with no
personal connection to the project — for example, another student or someone
unfamiliar with soccer discourse — to reduce the risk that shared assumptions are
driving the agreement rather than label clarity alone. The 30 examples also did not
include the hardest borderline cases (referee/VAR posts), which would likely have
surfaced disagreements had they been included.

---
### Model weights
The model weights are not included in this repository due to file size. To run
`app.py` locally, download the model from Colab after training by running:
```python
model.save_pretrained("./takemeter_model")
tokenizer.save_pretrained("./takemeter_model")
```
Then place the `takemeter_model` folder in the repo root before running `app.py`.


## How to Run

### Fine-tuned classifier (Gradio interface)
```bash
pip install -r requirements.txt
python app.py
```
Then open the local URL printed in the terminal.

### Distribution check
```bash
python check_distribution.py
```

### Requirements
See `requirements.txt`. Key dependencies: `transformers`, `gradio`, `groq`,
`scikit-learn`, `torch`.
# TakeMeter — Planning Document
**Community:** r/soccer  
**Project:** AI201 Project 3

---

## 1. Community

r/soccer is one of the largest sports communities on Reddit, with millions of members
discussing matches, players, tactics, and transfers across all leagues and competitions.
The discourse is highly varied in quality: a single match thread can contain tactical
breakdowns sitting next to pure emotional reactions and unsupported hot takes. This makes
it a strong fit for a classification task — the distinctions between post types are
meaningful to community members, the signal is text-heavy, and there are more than enough
public posts to collect 200+ labeled examples.

---

## 2. Label Taxonomy

### `analysis`
A post that makes a structured argument using specific, verifiable evidence — tactics,
stats, historical comparisons, or formations. The post reasons toward a conclusion rather
than just asserting one.

**Example 1:**
> "Rodri's press resistance is what makes City's buildup work — he completed 94% of
> passes under pressure last season, highest among holding midfielders in the PL."

**Example 2:**
> "I mean it was already 2-0 29 minutes in before the red cards. Just extrapolating out
> from there a 6-0 end wasn't a crazy outcome. I'd argue Canada got sloppy and unfocused
> after they went up 3-0 — if they had been more focused a much higher score could have
> been achieved. Players weren't even smiling with the late goals."

---

### `hot_take`
A bold, confident opinion stated without meaningful supporting evidence. The claim might
be defensible, but the post asserts rather than argues. Often uses provocative or
hyperbolic framing.

**Example 1:**
> "Mbappe is finished. He's been coasting for two years and Real Madrid exposed him."

**Example 2:**
> "I think Brazil's best formation would be Vini Jr, Matheus Cunha and Endrick,
> so let's see."

---

### `reaction`
An immediate emotional response to a specific match, result, or moment. Little to no
argument — the post is expressing a feeling about something that just happened.

**Example 1:**
> "I CANNOT believe that penalty wasn't called. Absolutely robbery. This referee
> needs to be banned."

**Example 2:**
> "Banger of a goal!"

---

## 3. Hard Edge Cases

**The hardest anticipated boundary: `hot_take` vs. `analysis`**

Ambiguous post:
> "Salah has to leave Liverpool. He's 32, they're not winning anything, and his
> numbers are already dropping."

This post references age and declining stats, which sounds like evidence — but the claims
are vague and unverified, and the post asserts a conclusion rather than reasoning toward one.

**Decision rule:** If the evidence cited is specific and verifiable AND the post reasons
from it (not just bolts it onto an assertion), label it `analysis`. If the stat or fact
is vague, cherry-picked, or used decoratively to sound credible, label it `hot_take`.
The Salah post above uses "numbers dropping" without citation and leads with a bold
claim → `hot_take`.

A secondary edge case is `reaction` vs. `hot_take` — posts that express emotion but also
make a broad claim (e.g., "That ref was an embarrassment, VAR is genuinely broken in this
league"). Decision rule: if the post is anchored to a specific event that just happened
and the claim is driven by that moment, label it `reaction`. If the claim is stated as a
general truth independent of a specific event, label it `hot_take`.

### Additional hard cases encountered during annotation

**Hard case 1:**
> "This referee has completely lost control of the match."
- Could be: `reaction` or `hot_take`
- Decision: `reaction`
- Reasoning: The post is tied to a specific match moment and expresses frustration in the moment rather than making a general claim about referees.

**Hard case 2:**
> "VAR is ruining football completely."
- Could be: `reaction` or `hot_take`
- Decision: `hot_take`
- Reasoning: The claim is stated as a general truth about VAR as a system, not tied to a specific moment — it asserts rather than reacts.

**Hard case 3:**
> "The referee completely killed the flow of the game."
- Could be: `reaction` or `hot_take`
- Decision: `reaction`
- Reasoning: Anchored to a specific match's flow, expressing a feeling about what happened rather than a broad claim about referees generally.

---

## 4. Data Collection Plan

**Source:** r/soccer — post titles and comment threads from match discussion posts,
weekly discussion threads, and transfer threads.

**Target distribution:** ~70 examples per label (210 total), aiming for roughly equal
representation across all three.

**Collection method:** Manually browse r/soccer and copy posts/comments into
`data/soccer_posts.csv` with columns: `text`, `label`, and `notes`. The notes field will
be used to mark difficult or borderline examples during annotation so that ambiguous cases
can be reviewed later. I will collect in batches of roughly 30 examples, labeling each
batch before moving to the next in order to catch any label drift early.

**If a label is underrepresented:** `analysis` posts are likely the hardest to find at
volume. If it falls below ~55 examples after the first 150, I'll specifically seek out
tactical/post-match analysis threads to rebalance.

**CSV format:**
```csv
text,label,notes
"Rodri's press resistance...",analysis,""
"Mbappe is finished...",hot_take,""
"I CANNOT believe that penalty...",reaction,""
```

The notes column will be used to document uncertain labeling decisions, especially for
posts that fall near the boundary between analysis, hot_take, and reaction. These examples
will later help inform the hard edge case review.

---

## 5. Evaluation Metrics

**Primary metric: per-class F1 score**

Accuracy alone is insufficient here because even a roughly balanced dataset could mask a
model that does well on two labels but fails entirely on one. F1 score per class reveals
whether the model is actually learning each label or just getting lucky on the majority.

I'll also report:
- **Overall accuracy** (required for baseline comparison)
- **Confusion matrix** to see which label pairs the model confuses most
- **Per-class precision and recall** to distinguish "predicts this label too often" vs.
  "misses this label too often"

The baseline comparison (Groq zero-shot vs. fine-tuned DistilBERT) will use the same
test set and the same metrics for an apples-to-apples comparison.

---

## 6. Definition of Success

I would consider the classifier useful for a community tool if it reaches at least 80%
overall accuracy on the held-out test set. However, I would not only look at the overall
score. I would also want each label to have an F1 score of at least 0.75, especially the
analysis label, since that will probably be the hardest category to predict correctly.

The per-label score is important because a high average can hide weak performance in one
category. For example, if the classifier is very good at identifying reaction posts but
struggles with analysis posts, then it would not be very helpful. Analysis posts are
likely the most valuable posts for the tool to detect, so the model needs to recognize
them consistently.

Fine-tuning should also clearly improve the model compared to the zero-shot Groq
baseline. I would consider the fine-tuned model successful if it improves overall
accuracy by about 8 to 10 percentage points. If the improvement is much smaller, then I
would question whether the fine-tuning data was strong enough, whether the labels were
consistent, or whether the dataset had enough useful examples.

If the F1 score for analysis drops below 0.65, I would treat that as a major problem.
That would mean the model is not learning the most important category well enough. In
that case, I would go back and review the label definitions, check whether the examples
for analysis are clear and representative, and possibly revise the training data before
trusting the classifier.

---

## 7. AI Tool Plan

### Label stress-testing
Before annotating 200 examples, I'll give Claude my three label definitions and edge
case description and ask it to generate 10 posts that sit at the boundary between
`hot_take` and `analysis`. Any posts I can't cleanly classify will signal that my
decision rule needs tightening.

### Annotation assistance
I will not use an LLM to pre-label examples. All 200+ annotations will be done manually.
This is intentional — the annotation decisions are the core learning in this project.

### Failure analysis
After fine-tuning, I'll feed my list of wrong predictions to Claude and ask it to
identify systematic patterns (e.g., "short posts get mislabeled," "posts with stats
still get called hot_take"). I'll verify any pattern it identifies by checking the
examples myself before including it in the evaluation report.

---

## 8. Stretch Features

### Inter-annotator reliability
Have at least one other person label 30+ examples independently. Report Cohen's kappa
or simple percentage agreement. Analyze where disagreements occurred and what they
reveal about label boundary clarity.

**Plan:** After collecting my 210 examples, I'll share a random sample of 30 with a
friend (without showing them my labels) and compare. I'll use scikit-learn's
`cohen_kappa_score` to compute kappa.

### Confidence calibration
Report whether the fine-tuned model's confidence scores are meaningful — does 90%
confidence actually correlate with higher accuracy than 60% confidence?

**Plan:** After inference, bin predictions by confidence (e.g., 50–65%, 65–80%, 80–95%,
95–100%) and compute accuracy per bin. Plot or table the result.

### Error pattern analysis
Go beyond listing individual wrong predictions — identify a systematic pattern in the
errors.

**Plan:** Feed the full list of wrong predictions to Claude and ask it to identify
patterns. Verify each pattern manually. Hypotheses to check: short posts get mislabeled,
posts with one stat still get called hot_take, reaction posts about refereeing get
confused with hot_take.

### Deployed interface
Build a Gradio interface that accepts a new post, runs it through the fine-tuned
classifier, and displays the label and confidence score.

**Plan:** Implement in `app.py` using Gradio. Document how to run it in README. The
model weights will need to be downloaded from the saved Colab output.

## 9. Baseline Reflection

**Overall baseline accuracy:** 100% (zero-shot llama-3.3-70b-versatile on 32-example test set)

**Where the baseline struggled:**
The baseline did not struggle on this test set — it achieved 100% accuracy across all
three labels. This is a known limitation of evaluating on 32 clean, clearly written
examples. A large zero-shot LLM has no difficulty with unambiguous examples. The
baseline would likely struggle on borderline cases like the referee/VAR posts flagged
during annotation, where the reaction/hot_take distinction depends on context rather
than vocabulary.

**Hypothesis for fine-tuning:**
The zero-shot baseline performed perfectly on clean examples but would likely fail on
ambiguous posts where the label depends on event anchoring rather than surface
vocabulary. The fine-tuned model should learn community-specific patterns from the
training data, but may still struggle on the same short, context-dependent posts that
the zero-shot model would also find hard.
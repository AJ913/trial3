TEMPLATE: delete this line when you fill this file.

# Data audit

Owner: Adwin Justa Manuel. Due at the Stage 1 gate, Mon 7 Dec, 23:59 IST.

Answer every question below with a number, a table or a short quote from the data, and name the script that produced it. A question you cannot answer yet stays visible with "open" and a date. Nothing here should be guessed.

## 1. Sources and licences

| Source | Link you downloaded from | Licence | Rows you received | What the licence lets you do | How you will cite it |
|---|---|---|---|---|---|
| Banking77 train | | | | | |
| Banking77 test | | | | | |
| CLINC150 | | | | | |

- Did `client/build_data.py` report that every file matches the client's copy?
- Copies of these datasets exist on other sites. Why does the source you use matter?

## 2. Counts and balance

- How many training messages does each intent have, and each queue once the official map is applied? Show the smallest and largest five intents.
- How does the queue mix of the training data compare with the frozen test? Why might the two differ?
- Which queue is smallest, and what does a small queue usually do to a model's errors on it?

## 3. Message length

- What are the shortest, median, 95th percentile and longest message lengths in words?
- Read the five longest and the five shortest messages. What will your system do with each kind, and with an empty message?

## 4. Repeats and conflicts

- How do you normalise text before comparing messages (case, punctuation, spaces)? Write the rule down.
- After normalising, how many training messages repeat? Does any text appear with two different intents?
- What do you do with repeats and conflicts (keep, drop, merge), and why? Record the decision in `docs/DECISIONS.md`.

## 5. Overlaps between sets

- Paste the output of `python client/accept.py leaks --train data/splits/train.csv --val data/splits/val.csv`.
- How did you build the split: fraction, stratification, seed, and how repeats were kept on one side?
- Does any training text also appear in the frozen test? If so, what will you do about it, and how will you report it?

## 6. A 50-message read for label quality

- Draw 50 training messages at random with a fixed seed (record the seed). Two members each mark every message as agree, disagree or unsure with its label, using `client/queues.md` and the map.
- What share do you disagree with? Where do the disagreements cluster?
- If some labels are wrong, what is the most accuracy any model could honestly show, and what does that tell you about a vendor quoting a single accuracy figure?

## 7. What the data lacks for an Indian bank

- List the words, payment systems, currency, languages and kinds of request an Indian customer would use that the training data does not contain. Count how often a few of them appear in training.
- How will field sample B test this gap, and what result would worry you?

## 8. Decisions taken from this audit

| Decision | Entry in `docs/DECISIONS.md` | Owner |
|---|---|---|
| | | |




### Duplicate and Conflicting Label Audit

The Banking77 training dataset contains 10,003 messages across 77 intents.

The duplicate audit identified:
- 9,972 unique normalised messages.
- 31 repeated-message groups.
- 62 rows belonging to repeated-message groups.
- 1 conflicting-intent group.

The conflicting records were:

| Original message | Intent | Queue |
|---|---|---|
| Has my top up gone through? | pending_top_up | TOPUPS |
| Has my top-up gone through? | top_up_reverted | TOPUPS |

Both messages become identical after text normalisation. However, the official intent-to-queue mapping maps both intents to TOPUPS.

**Decision:** Preserve both original records and their labels. Treat this as an intent-level conflict, not a queue-level conflict. During splitting, keep identical normalised messages in the same partition to prevent duplicate leakage.

### Frozen-Test Overlap Audit

After generating the training and validation split, the official leakage checker reported:

- 8,006 training rows.
- 2,097 validation rows.
- 0 normalised-text overlaps between training and validation.
- 0 Field A examples appearing in training.
- 18 training texts also appearing in the frozen test.

The 18 overlaps were inspected individually.

**Finding 1 — 17 Banking77 overlaps**

These records appeared in both Banking77 training and Banking77 test. They were identical or near-identical after lowercasing and removing punctuation. Their mapped bank queue labels agreed.

**Finding 2 — 1 cross-dataset label disagreement**

The message "I need to update my address" appeared in Banking77 training with the queue ACCOUNT and in the CLINC150 OOS frozen-test sample with the label OUT_OF_SCOPE.

This is a cross-dataset scope ambiguity. The available data does not establish which label is universally correct.

**Decision**

All original records were preserved. No training examples were removed or relabelled based on frozen-test observations. The frozen test was not modified. These overlaps and the scope ambiguity will be disclosed when interpreting final evaluation results.

The train-validation leakage check passed, with zero normalised-text overlap.
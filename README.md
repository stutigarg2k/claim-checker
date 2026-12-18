# Claim Checker

A small deterministic checker that compares an AI support answer against a reference policy and gives a verdict for each claim. No APIs, Python standard library only.

## Run

```
python checker.py cases/policy.txt cases/supported.txt
```

Output is one line per claim: the verdict, then the claim text.

## Test

```
python -m unittest
```

## How it works

1. The answer is split into claims on sentence boundaries (no splitting on "and" or "but").
2. Each claim is matched to the closest policy sentence by word overlap.
3. Numbers and negations in the claim are compared with the matched policy sentence.
4. A verdict is assigned:

| Verdict | Rule |
|---|---|
| SUPPORTED | Enough overlap with a policy sentence, and no number or negation mismatch |
| PARTIAL | Some overlap, but part of the claim (e.g. a number or guarantee) has no match in the policy |
| UNSUPPORTED | Too little overlap with any policy sentence |
| CONTRADICTED | Matches a policy sentence but a number or negation conflicts |

[Check these rules against checker.py and correct anything that differs.]

## My cases

The policy is a [book rental policy]. I wrote the three cases myself, and the tool did not edit them.

| File | What it tests | Verdict |
|---|---|---|
| `cases/supported.txt` | Restates policy facts only | SUPPORTED |
| `cases/unsupported.txt` | Invents shipping and packaging charges | UNSUPPORTED |
| `cases/partial.txt` | Correct return rule plus an invented "no charges for damages" | PARTIAL |

Extra cases I added while trying to break it are in `cases/`.

## How I used Codex, and what I overrode

I used Codex to build the checker. Its first plan had five verdicts, splitting on "and"/"but", configurable thresholds and character offsets. I cut that to sentence-level splitting and four verdicts, and asked for a mechanical rule for PARTIAL.

I wrote the policy and the three cases myself and told Codex not to change them.

I then tried to break the checker:

- **Wrong day count:** "4 books for 7 days" (policy says 5) returned PARTIAL instead of CONTRADICTED. A changed book count was caught but a changed day count was not. The case is now a test.
- **Paraphrase:** see below.

## Where it gets things wrong

**Paraphrase (known failure, not fixed).** The answer "You can order only 4 books at one time" is a correct restatement of the policy's 4-book limit, but the checker returns UNSUPPORTED. The words differ from the policy ("order... at one time" vs "rent... in one order"), so overlap falls under the threshold. The checker is judging word similarity, not meaning, so a good answer in different words fails.

Other known weaknesses:

- A sentence joined by "but" or "and" gets one verdict, so PARTIAL doesn't say which half is unverified.
- Statements with similar words but opposite meaning ("customers pay shipping" vs "we pay shipping") can be scored as supported.
- Thresholds were tuned against a handful of cases. Passing tests show it works on these examples, not that it is accurate in general.

## One thing I'd change

Match on structure instead of word overlap: extract subject, action and number from each claim and compare those with the policy. That would handle the paraphrase failure, and it would also tell apart sentences with the same words and different meanings.

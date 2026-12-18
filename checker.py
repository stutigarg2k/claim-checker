"""Check answer claims against policy text using word overlap."""

import argparse
import re
from pathlib import Path

STOP = set("a an the of in for to from on at by with is are be was were been have has you your we our it they all any and but that there".split())
NEGATIONS = {"no", "not", "never", "without", "non"}
GUARANTEES = {"always", "guarantee", "guaranteed", "guarantees", "will", "must", "definitely"}
BOUNDARY = re.compile(r"(?m)^[ \t]*(?:[-*â€¢]|\d+[.)])[ \t]+|[;!?â€¢]|\.(?!\d)")


def split_claims(text):
    return [part.strip() for part in BOUNDARY.split(text) if part.strip()]


def words(text):
    text = text.casefold().replace("â€™", "'").replace("n't", " not")
    text = re.sub(r"\bcannot (\w+) more than\b", r"can \1 maximum", text)
    text = re.sub(r"\brented\b", "rent", text)
    tokens = re.findall(r"[$â‚¬Â£â‚¹]?\d+(?:[.,]\d+)*%?|[^\W\d_]+", text)
    return [token for token in tokens if token not in STOP]


def numeric(word):
    return any(c.isdigit() for c in word)


def facts(tokens):
    """Associate keywords with immediately adjacent numbers and preceding negation."""
    for i, word in enumerate(tokens):
        if numeric(word) or word in NEGATIONS or word in GUARANTEES:
            continue
        before = tokens[i - 1] if i else ""
        after = tokens[i + 1] if i + 1 < len(tokens) else ""
        number = before if numeric(before) else after if numeric(after) else None
        yield word, number, before in NEGATIONS


def conflicts(answer, evidence):
    for key, number, negative in facts(answer):
        for other, value, negated in facts(evidence):
            if key == other and (negative != negated or
                                 (number and value and number != value)):
                return True
    return False


def verdict(claim, passages):
    tokens = words(claim)
    content = set(tokens)
    best = max(passages, key=lambda p: len(content.intersection(p)), default=[])
    if not content.intersection(best):
        return "UNSUPPORTED"
    if conflicts(tokens, best):
        return "CONTRADICTED"
    evidence = set(best)
    # Combine limits only when both passages share a topic and the same quantity/unit as the claim.
    quantities = {(k, n) for k, n, _ in facts(tokens) if n}
    topics = (content & evidence) - {"book", "books", "order", "can"} - GUARANTEES - NEGATIONS
    for passage in passages:
        if topics.intersection(passage):
            # A second passage may set a different limit than the best match.
            # Check for conflicts before requiring an exact quantity match.
            if conflicts(tokens, passage):
                return "CONTRADICTED"
            if any((k, n) in quantities for k, n, _ in facts(passage)):
                evidence.update(passage)
    missing = content.difference(evidence)
    if not missing:
        return "SUPPORTED"
    # Generic transaction nouns alone do not establish a policy topic.
    if not topics:
        return "UNSUPPORTED"
    if missing & GUARANTEES or any(map(numeric, missing)):
        return "PARTIAL"
    return "UNSUPPORTED"


def check_claims(reference, answer):
    passages = [words(part) for part in split_claims(reference)]
    return [(claim, verdict(claim, passages)) for claim in split_claims(answer)]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("policy", type=Path)
    parser.add_argument("answer", type=Path)
    args = parser.parse_args()
    for claim, label in check_claims(args.policy.read_text(encoding="utf-8-sig"),
                                     args.answer.read_text(encoding="utf-8-sig")):
        print(f"{label}\t{claim}")

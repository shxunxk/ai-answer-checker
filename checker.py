"""Conservative, offline checks for short policy statements."""

import argparse
import json
import re
from pathlib import Path


def claims(text):
    # Keep decimals and coordinated nouns ("books and games") together.
    boundary = (
        r"(?:[.!?]+(?=\s|$)|[;\n]+|,?\s+but\s+|"
        r",?\s+and\s+(?=[\w'-]+(?:\s+[\w'-]+){0,2}\s+"
        r"(?:can|cannot|may|must|is|are|will|does|do)\b))"
    )
    return [part.strip() for part in re.split(boundary, text, flags=re.I)
            if part.strip()]


def normalize(text):
    text = text.casefold().replace("’", "'").replace("can't", "cannot")
    text = re.sub(r"\bcan\s+not\b", "cannot", text)
    text = re.sub(r"^you may not\b", "you cannot", text)
    text = re.sub(r"^you (?:are allowed to|may)\b", "you can", text)
    return " ".join(text.split())


def opposite(statement):
    # Only reverse an explicit permission. Other mismatches remain unverified.
    match = re.fullmatch(r"(you|customers|members) (can|cannot) (.+)", statement)
    if match:
        subject, modal, action = match.groups()
        reverse = "cannot" if modal == "can" else "can"
        return f"{subject} {reverse} {action}"


def check(reference, answer):
    policy = {normalize(line): line for line in claims(reference)}
    results = []
    for claim in claims(answer):
        key = normalize(claim)
        support = policy.get(key)
        conflict = policy.get(opposite(key))
        if support and conflict:
            verdict = "ambiguous"
        elif support:
            verdict = "supported"
        elif conflict:
            verdict = "contradicted"
        else:
            verdict = "unsupported"
        results.append({"claim": claim, "verdict": verdict,
                        "evidence": [s for s in (support, conflict) if s]})
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", help="Policy text")
    parser.add_argument("answer", help="AI answer text")
    parser.add_argument("--files", action="store_true", help="Read both inputs as UTF-8 files")
    args = parser.parse_args()
    inputs = [args.reference, args.answer]
    if args.files:
        try:
            inputs = [Path(p).read_text(encoding="utf-8-sig") for p in inputs]
        except (OSError, UnicodeError) as error:
            parser.error(str(error))
    print(json.dumps(check(*inputs), indent=2))

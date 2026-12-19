# AI answer checker

Check a support reply against a policy locally with Python 3.10+ and the standard library. No setup or API key required.

## Interactive terminal

The React interface uses Ink to display verdicts and evidence from the Python checker. Install Node.js 22.12+ and Python 3.10+ with the `python` command on your PATH. From the repository root, run `npm ci` once, then `npm start`. Enter the policy and AI answer on separate lines.

| Task | Command |
| --- | --- |
| Try a mixed answer | `npm start -- --demo` |
| Check short text | `node cli.js "Shipping is free." "Shipping is free. Returns are free."` |
| Check multiline files | `node cli.js --files policy.txt answer.txt` |
| Run both test suites | `npm test` |

## Python CLI (JSON)

```sh
python checker.py "Standard shipping is free. You cannot return gift cards." "Standard shipping is free and you can return gift cards. Express shipping is free."
```

The CLI prints JSON in answer order. Each result includes the claim, verdict and matching policy excerpts.

| Claim | Verdict | Evidence |
| --- | --- | --- |
| Standard shipping is free | supported | Standard shipping is free |
| you can return gift cards | contradicted | You cannot return gift cards |
| Express shipping is free | unsupported | None |

For longer inputs, run `python checker.py --files policy.txt answer.txt` with two UTF-8 files. In Python, import `check` from `checker` and call `check(reference, answer)` with two strings.

## How it decides

The checker splits both inputs at sentence boundaries, line breaks, semicolons, “but” and some uses of “and” before a new clause. It compares whole statements after normalizing case, whitespace and a few permission phrases such as “you may” and “you can”. This keeps details like “unopened” and “14 days” in the comparison.

A match supports a claim. An opposite permission with the same subject and action contradicts it. If the policy contains both, the result is ambiguous. Unsupported means the checker found no match. A changed deadline gets this verdict too, since the checker does not reason about time limits.

## Examples and tests

Run `python -m unittest -v`. The examples in [test_checker.py](test_checker.py) share a policy allowing exchanges of unopened games within 14 days, prohibiting gift card returns and offering free standard shipping.

| Case | Answer | Expected verdicts |
| --- | --- | --- |
| Supported | You may exchange unopened games within 14 days. | supported |
| Invented | Express shipping is free. | unsupported |
| Mixed | Standard shipping is free and you can keep damaged items. | supported, unsupported |

## Where it fails

“Standard delivery costs nothing” misses a valid paraphrase. A more serious error is losing a condition across sentences. Given “For members only. Standard shipping is free.” the checker supports free shipping without the membership restriction.

I would first preserve qualifying headings and conditions with each policy statement, then add tests for replies that drop those restrictions.

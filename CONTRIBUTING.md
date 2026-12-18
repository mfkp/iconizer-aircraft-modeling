# Contributing

Every finding here came from a real build. Keep it that way: contribute what you measured or what a user reviewed, and say how sure it is.

## How

1. After a model is published (or when you hit a new bug or workaround), use the session that did the work. Ask Codex to “Use the iconizer-aircraft-modeling skill to draft a finding for [ICAO or topic]” or run `/iconizer-aircraft-modeling:add-finding [ICAO or topic]` in Claude Code. It drafts the edit and opens a PR from a `finding/<topic>` branch after you approve the diff.
2. Or edit by hand on a branch and open a PR. Do not push to `main`. Without write access, fork the repo (`gh repo fork mfkp/iconizer-aircraft-modeling --clone`) and open the PR from your fork.
3. A maintainer reviews and merges. Users pick it up on their next plugin update.

## Where things go

| Kind of finding | File |
| --- | --- |
| Drawing prep, scales, re-laying, CAD, rasters | `references/drawings.md` |
| Outlines, tracers, symmetry, scale check | `references/tracing.md` |
| Fuselage, nose, wings, winglets, tails, fairings, plates | `references/surfaces.md` |
| Nacelles, pylons, fans, inlet cuts | `references/engines.md` |
| Landing gear | `references/gear.md` |
| Size, checklist, publishing, live verification, catalog | `references/publishing.md` |
| Step rules, halts, controls, measuring | `references/workflow.md` |
| iconizer bugs (and fixes) | `references/known-bugs.md` |
| What happened on one aircraft | top of `references/case-studies.md` |

Keep `SKILL.md` short (it loads on every use). Put detail in the references.

## Rules

- A rule that held across models goes in a topic file; a one-session observation goes in the case studies until another model confirms it.
- If new evidence contradicts a line, change the line and give the evidence. Do not leave both versions.
- Give numbers in metres or ratios. Pixel numbers only with their px/m.
- When an iconizer bug is fixed, update its row and remove workarounds that are no longer needed.
- The repo is public. No session ids, outbox ids, local paths, user names, emails, tokens.
- No drawings, photos, GLBs or other third-party files. Manufacturer drawings carry their owners' copyright.
- Scripts: Python 3 + Pillow only, no hard-coded paths (use the working directory or `ICONIZER_WORKSPACE`), and test them on a real model before committing.

Before pushing, validate the manifests:

```sh
claude plugin validate .
claude plugin validate ./plugins/iconizer-aircraft-modeling
```

Test the Codex installation from the repository root in an isolated configuration:

```sh
(
  export CODEX_HOME="$(mktemp -d)"
  codex plugin marketplace add "$PWD" &&
  codex plugin add iconizer-aircraft-modeling@iconizer-aircraft-modeling
)
```

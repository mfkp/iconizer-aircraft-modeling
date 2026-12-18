# Add a finding

Work in a clone of [the source repository](https://github.com/mfkp/iconizer-aircraft-modeling). Reference paths below are relative to `plugins/iconizer-aircraft-modeling/skills/iconizer-aircraft-modeling/`. If the repository or GitHub is unavailable, provide a sanitized draft for review.

1. Collect what was learned: user feedback and how it was resolved, measurements that changed an approach, new bugs or workarounds, tool behaviour that surprised you. Use the build record (the model folder's `work/README.md`) if there is one.
2. Sort each item:
   - a general rule that held up → the matching topic reference (`drawings`, `tracing`, `surfaces`, `engines`, `gear`, `publishing`, `workflow`, `known-bugs`);
   - a one-session observation → a new entry at the top of `references/case-studies.md` (aircraft name, ICAO, layout, drawing type, 3-8 bullets);
   - something that contradicts an existing line → edit that line and state the evidence; do not leave both versions.
3. Scrub before writing: no session ids, outbox ids, local paths, user names, emails or tokens; no drawings, photos or GLBs. Give numbers in metres or as ratios, not in one session's pixels, unless the pixel scale is stated.
4. Show the user the proposed diff and wait for their go-ahead.
5. With their go-ahead, in a clone of the skill repo (ask the user for its path if unknown): create a branch `finding/<icao-or-topic>`, commit, push, and open a pull request with `gh pr create` describing the evidence. Never push to `main` directly. If the user has no write access to `mfkp/iconizer-aircraft-modeling`, use a fork (`gh repo fork mfkp/iconizer-aircraft-modeling --clone`) and open the PR from it. The repo is public: re-check the diff for personal data before pushing.

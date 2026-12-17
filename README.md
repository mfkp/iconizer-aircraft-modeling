# iconizer-aircraft-modeling

A Claude Code plugin with a shared skill for building aircraft icons and 3D models with the iconizer (Airframe) MCP and publishing them to adsb.win. It collects recipes, measured findings and bug workarounds from published models, plus helper scripts. Contributors keep it current through pull requests.

## Install

This repo is private, so Claude Code needs git access to it without prompting:

```sh
gh auth login          # once, with an account that can read this repo
gh auth setup-git      # lets git (and Claude Code) use that login over HTTPS
```

(An SSH key loaded in ssh-agent without a passphrase also works.)

Then, in Claude Code:

```
/plugin marketplace add mfkp/iconizer-aircraft-modeling
/plugin install iconizer-aircraft-modeling@iconizer-aircraft-modeling
```

You also need the iconizer MCP server connected in Claude Code. The skill loads automatically when you work with it; you can also invoke it with `/iconizer-aircraft-modeling:iconizer-aircraft-modeling`.

## Updates

The plugin has no fixed version, so updates follow new commits on `main`.

- Manual: `/plugin marketplace update iconizer-aircraft-modeling`, then update the plugin from `/plugin` (Installed) and run `/reload-plugins`.
- Automatic: enable auto-update for this marketplace under `/plugin` → Marketplaces (off by default for private marketplaces; it needs the non-interactive git access above).

Optional, for a shared aircraft workspace repo: commit this to its `.claude/settings.json` so collaborators are offered the marketplace when they trust the folder (each still runs the install command once):

```json
{
  "extraKnownMarketplaces": {
    "iconizer-aircraft-modeling": { "source": { "source": "github", "repo": "mfkp/iconizer-aircraft-modeling" } }
  },
  "enabledPlugins": { "iconizer-aircraft-modeling@iconizer-aircraft-modeling": true }
}
```

## What is inside

```
.claude-plugin/marketplace.json
plugins/iconizer-aircraft-modeling/
  .claude-plugin/plugin.json
  commands/add-finding.md            /iconizer-aircraft-modeling:add-finding
  skills/iconizer-aircraft-modeling/
    SKILL.md                         core procedure, rules, pointers
    references/                      drawings, tracing, surfaces, engines, gear, publishing, workflow, known bugs, case studies
    scripts/                         prep, tracing, loft helpers, GLB checks (Python 3 + Pillow)
    templates/                       per-model build record and publication pointer
```

Scripts are run with your aircraft workspace (one folder per ICAO type) as the working directory, or set `ICONIZER_WORKSPACE`.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). In short: after a build, run `/iconizer-aircraft-modeling:add-finding`, review the diff, and open a pull request. Never commit drawings, photos, GLBs, session ids or personal data.

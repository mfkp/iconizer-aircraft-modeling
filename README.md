# iconizer-aircraft-modeling

A Codex and Claude Code plugin with a shared skill for building aircraft icons and 3D models with the iconizer (Airframe) MCP and publishing them to adsb.win. It collects recipes, measured findings and bug workarounds from published models, plus helper scripts. Contributors keep it current through pull requests.

## Install

### Codex

With a Codex CLI that supports `codex plugin add`, run:

```sh
codex plugin marketplace add mfkp/iconizer-aircraft-modeling
codex plugin add iconizer-aircraft-modeling@iconizer-aircraft-modeling
```

The plugin provides guidance and scripts. Live modeling also requires the Iconizer MCP server. Check `codex mcp list`. If Iconizer is missing, replace the placeholder below with the streamable HTTP URL supplied by your server operator:

```sh
codex mcp add iconizer --url '<ICONIZER_MCP_URL>'
```

Start a new Codex session in your aircraft workspace. Try asking “Use the iconizer-aircraft-modeling skill to explain the drawing checks.” This works offline. For a read-only connection check, ask Codex to use Iconizer’s `session_list`.

### Claude Code

```
/plugin marketplace add mfkp/iconizer-aircraft-modeling
/plugin install iconizer-aircraft-modeling@iconizer-aircraft-modeling
```

You also need the iconizer MCP server connected in Claude Code. The skill loads automatically when you work with it; you can also invoke it with `/iconizer-aircraft-modeling:iconizer-aircraft-modeling`.

## Updates

### Codex

Refresh the marketplace and reinstall from the updated snapshot:

```sh
codex plugin marketplace upgrade iconizer-aircraft-modeling
codex plugin add iconizer-aircraft-modeling@iconizer-aircraft-modeling
```

### Claude Code

The plugin has no fixed version, so updates follow new commits on `main`.

- Manual: `/plugin marketplace update iconizer-aircraft-modeling`, then update the plugin from `/plugin` (Installed) and run `/reload-plugins`.
- Automatic: enable auto-update for this marketplace under `/plugin` → Marketplaces (off by default for third-party marketplaces).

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
.agents/plugins/marketplace.json     Codex
.claude-plugin/marketplace.json      Claude Code
plugins/iconizer-aircraft-modeling/
  .codex-plugin/plugin.json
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

See [CONTRIBUTING.md](CONTRIBUTING.md). In short: after a build, ask Codex to draft an Iconizer finding for the aircraft or run `/iconizer-aircraft-modeling:add-finding` in Claude Code. Review the diff, and open a pull request (from a fork if you do not have write access). This repo is public: never commit drawings, photos, GLBs, session ids or personal data.

## License

MIT, see [LICENSE](LICENSE). Contributions are accepted under the same license.

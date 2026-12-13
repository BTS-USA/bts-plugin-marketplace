<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/brand/bts-logo-white.svg">
    <img src="docs/brand/bts-logo.svg" alt="BTS" width="150">
  </picture>
</p>

<h1 align="center">BTS Plugin Marketplace</h1>

<p align="center">
  Design skills for BTS teams using Claude Desktop, Claude Code, Codex and Cursor.
</p>

<p align="center">
  <a href="https://github.com/BTS-USA/bts-plugin-marketplace/actions/workflows/test.yml"><img src="https://github.com/BTS-USA/bts-plugin-marketplace/actions/workflows/test.yml/badge.svg" alt="Tests"></a>
  <img src="https://img.shields.io/badge/Claude_Code-plugin_marketplace-CA1C68" alt="Claude Code plugin marketplace">
  <img src="https://img.shields.io/badge/Agent_Skills-compatible-24282B" alt="Agent Skills compatible">
</p>

<!-- project-info:start -->
## Project Info
- **What:** A plugin marketplace for Claude Desktop and Claude Code, with portable project skills for Claude Code, Codex and Cursor.
- **Why:** Give BTS teams one place to install, pin and update the skills they use.
- **For:** BTS designers and developers who work with AI agents
- **By:** Joshua Duffill
- **Type:** Internal tool
- **Status:** Prototype
- **Last reviewed:** 2026-11-13
<!-- project-info:end -->

**Contents:** [Install](#install) · [Plugins](#plugins) · [Layout](#layout) · [Add a skill](#add-a-skill) ·
[Add a plugin](#add-a-plugin) · [Update a skill](#update-a-skill) · [Checks](#checks) · [Credits](#credits-and-licences)

---

## Install

### Claude Desktop · Chat and Cowork

1. Choose **Plugins** in the left sidebar, then **Add → Add marketplace** at the top right.
2. In **URL**, paste `BTS-USA/bts-plugin-marketplace` and select the matching repository.
   Review the automatic sync setting, then choose **Sync**.
3. Search for **Bts design**, open the plugin and choose **Add**. If it says **Added**, you are ready.
4. Choose **New**, then **Chat** or **Cowork**. Type `/bts-design` and select `ui-animation` from the menu.
   In Chat, attach a screenshot and ask for a reduced-motion alternative. In Cowork, choose **Project or folder**
   and ask for a motion checklist that leaves the source files unchanged.

Chat works well with attached examples. In Cowork, give Claude access to the project folder for file tasks.
Available tools determine which images, scripts and browser checks a session can run. Chat skips plugin hooks.
See [Claude’s plugin guide](https://support.claude.com/en/articles/13837440-use-plugins-in-claude) for
installation options and organization settings.

### Claude Code

Add the marketplace one time. Then install the plugins that you want.

```
/plugin marketplace add BTS-USA/bts-plugin-marketplace
/plugin install bts-design@bts-plugin-marketplace
```

Claude Code 2.1.275 and later can do the two steps in one line:

```
/plugin install bts-design --marketplace BTS-USA/bts-plugin-marketplace
```

### Other agents

Use the [portable installer](tools/install_bts_design.py) for project skills in Claude Code, Codex or Cursor.
It uses Python 3.9+ and the local marketplace checkout. The installer copies the selected folders, including
their licences, scripts and reference files. It never runs those scripts or modifies your global settings.

Run these commands from the **simulation project root**. Skip the clone if you already have the marketplace
next to your sim. On Windows, replace `python3` with `py -3` if needed.

```bash
git clone https://github.com/BTS-USA/bts-plugin-marketplace.git ../bts-plugin-marketplace
python3 ../bts-plugin-marketplace/tools/install_bts_design.py --agent codex
```

Choose one target for the project. Each uses the same skill files.

| Agent | Installer flag | Project directory |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `--agent claude` | `.claude/skills/` |
| [Codex](https://developers.openai.com/codex/skills/) | `--agent codex` | `.agents/skills/` |
| [Cursor](https://cursor.com/docs/context/skills) | `--agent cursor` | `.cursor/skills/` |

The default includes all 15 design skills. To install a subset, append the names from the skills’ frontmatter.
If you downloaded the installer separately, pass the location of your checkout with `--source`.

```bash
python3 install_bts_design.py --source ../bts-plugin-marketplace --agent cursor redesign-existing-projects web-design-guidelines
```

Use `--project path/to/sim` to target a different existing project. Repeating an install leaves identical
copies alone. If a folder differs, the installer stops before adding anything. Review and back up your
changes before replacing an older copy.

Open a fresh agent session in the sim. Try a read-only request such as “Use redesign-existing-projects to
audit the current cover. Recommend three changes and leave the files untouched.” If the skill is missing
from the picker, ask the agent to read the installed `<project directory>/redesign-existing-projects/SKILL.md`.

**What changes in a project copy**

- The folder matches the skill name. The three aliases are `taste-skill` → `design-taste-frontend`,
  `redesign-skill` → `redesign-existing-projects` and `image-to-code-skill` → `image-to-code`.
- Project copies use shared frontmatter and agent-neutral instructions. Claude Code users can choose the
  native plugin above for namespaced commands and hooks. With project copies, run the browser checks in
  `design-taste-frontend` manually and request `review-animations` explicitly.
- Image generation requires an image tool. Browser, Python and media dependencies vary by skill.
  Check the **Needs** column below before running the relevant scripts.

---

## Plugins

| Plugin | Purpose | Skills |
| --- | --- | --- |
| [`bts-design`](plugins/bts-design) | Identity, websites, motion, reviews, image references and launch videos | 15 |

### bts-design

To make a short video from the simulation in your current project, run this in Claude Code.

```text
/bts-design:brag --full --tone polished --duration 20 --format landscape
```

With a project installation, use `$brag` in Codex or ask Cursor to follow
`.cursor/skills/brag/SKILL.md`. The full workflow uses Node.js 22+, FFmpeg and
[Hyperframes](https://hyperframes.heygen.com/). Check the setup with `npx hyperframes doctor`.
The plugin includes the skill and audio, and the rendering tools are separate.
With only Chat access, ask for a storyboard based on the screens you share.

For a continuous demo, point `ONETAKE_HOME` at the extracted OneTake folder containing `SKILL.md`.
BTS and client projects need [OneTake Pro](https://onetakemotion.com/). Keep the installation
outside your sim repository. The plugin includes a [local integration](plugins/bts-design/skills/onetake)
that reads this folder. It does not include OneTake itself or grant a commercial licence.

```text
/bts-design:onetake Show one participant decision and its impact on the results chart in 15 seconds.
```

In Codex, use `$onetake`. In Cursor, use `.cursor/skills/onetake/SKILL.md`. The
[public edition](https://github.com/feitangyuan/onetake) is for noncommercial projects only.
The [setup instructions](plugins/bts-design/skills/onetake/SKILL.md#optional-noncommercial-setup)
explain how to opt in.

| Skill | Use it to | Needs | Upstream | Licence |
| --- | --- | --- | --- | --- |
| [`logo-design`](plugins/bts-design/skills/logo-design) | Design, review and deliver a logo. The skill covers the brief, the concepts, SVG construction, tests, a presentation board and brand guidelines. It includes a library of 1,400+ reference logos. | Python 3.9+ | [kaankiziltug/logo-design-skill](https://github.com/kaankiziltug/logo-design-skill) | MIT |
| [`taste-skill`](plugins/bts-design/skills/taste-skill) | Build or redesign a website with art direction. The skill checks the page in a real browser. | Node 22+, Chrome or Edge | [leonxlnx/taste-skill](https://github.com/leonxlnx/taste-skill) | MIT |
| [`imagegen-frontend-web`](plugins/bts-design/skills/imagegen-frontend-web) | Make one reference image for each section of a website. | An agent that can generate images | [nexu-io/open-design](https://github.com/nexu-io/open-design/tree/main/skills/imagegen-frontend-web) | MIT |
| [`imagegen-frontend-mobile`](plugins/bts-design/skills/imagegen-frontend-mobile) | Make screen concepts for a mobile app, shown in a phone frame. | An agent that can generate images | [nexu-io/open-design](https://github.com/nexu-io/open-design/tree/main/skills/imagegen-frontend-mobile) | MIT |
| [`image-to-code-skill`](plugins/bts-design/skills/image-to-code-skill) | Make the design image first. Then build the page from the image. | An agent that can generate images | [nexu-io/open-design](https://github.com/nexu-io/open-design/tree/main/skills/image-to-code-skill) | MIT |
| [`redesign-skill`](plugins/bts-design/skills/redesign-skill) | Audit a website or an app that exists. Then improve its design. | — | [nexu-io/open-design](https://github.com/nexu-io/open-design/tree/main/skills/redesign-skill) | MIT |
| [`brandkit`](plugins/bts-design/skills/brandkit) | Make brand-kit boards, logo systems and identity decks as images. | An agent that can generate images | [nexu-io/open-design](https://github.com/nexu-io/open-design/tree/main/skills/brandkit) | MIT |
| [`emil-design-eng`](plugins/bts-design/skills/emil-design-eng) | Apply rules for UI polish, component design and animation decisions. | — | [nexu-io/open-design](https://github.com/nexu-io/open-design/tree/main/skills/emil-design-eng) | MIT |
| [`brag`](plugins/bts-design/skills/brag) | Turn a working project into a launch video, poster and share copy. | Node.js 22+, FFmpeg and Hyperframes for the full render | [latent-spaces/brag](https://github.com/latent-spaces/brag) | MIT for code, [CC BY 4.0 for music](plugins/bts-design/skills/brag/assets/music/README.md) |
| [`onetake`](plugins/bts-design/skills/onetake) | Connect the steps of a demo in one continuous shot. | Separate OneTake installation, Python, Chromium, FFmpeg and Node.js | [feitangyuan/onetake](https://github.com/feitangyuan/onetake) | [Pro for commercial use](https://onetakemotion.com/), [noncommercial public edition](https://github.com/feitangyuan/onetake/blob/main/LICENSE) |
| [`ui-animation`](plugins/bts-design/skills/ui-animation) | Implement, review and measure UI motion. Scripts measure the motion in a screen recording. | Python with `opencv-python`, `numpy`, `scipy`; `ffmpeg` (for the scripts only) | [nexu-io/open-design](https://github.com/nexu-io/open-design/tree/main/skills/ui-animation) | MIT |
| [`review-animations`](plugins/bts-design/skills/review-animations) | Review animation code against a high standard. | — | [nexu-io/open-design](https://github.com/nexu-io/open-design/tree/main/skills/review-animations) | MIT |
| [`web-design-guidelines`](plugins/bts-design/skills/web-design-guidelines) | Review UI code against the Web Interface Guidelines of Vercel. | — | [nexu-io/open-design](https://github.com/nexu-io/open-design/tree/main/skills/web-design-guidelines) | MIT |
| [`reference-design-contract`](plugins/bts-design/skills/reference-design-contract) | Turn screenshots, URLs and notes into a `DESIGN.md` file. | — | [nexu-io/open-design](https://github.com/nexu-io/open-design/tree/main/skills/reference-design-contract) | Apache-2.0 |
| [`pptx-html-fidelity-audit`](plugins/bts-design/skills/pptx-html-fidelity-audit) | Compare a `python-pptx` export with its HTML deck. Find the layout differences. | Python with `python-pptx` | [nexu-io/open-design](https://github.com/nexu-io/open-design/tree/main/skills/pptx-html-fidelity-audit) | Apache-2.0 |

---

## Layout

```
.claude-plugin/marketplace.json     the list of plugins
plugins/
  bts-design/
    .claude-plugin/plugin.json      the plugin manifest
    skills/
      logo-design/                  one folder for each skill
      taste-skill/
      ...                           15 skills in all
sources.json                        where each vendored skill comes from
tools/vendor_skill.py               copies the skills in sources.json from their upstream repos
tools/install_bts_design.py         installs portable project copies for one agent
tests/                              checks the marketplace and the project installer
docs/brand/                         BTS logos for this README
```

A *vendored skill* is a copy of a skill folder from another repo. `sources.json` records the repo, the folder,
the branch, the commit and the git tree id of each copy.

---

## Add a skill

### From a GitHub repo

1. Add an entry to `sources.json`. The key is the name of the skill folder.

   ```json
   "frontend-design": {
     "plugin": "bts-design",
     "repo": "https://github.com/nexu-io/open-design",
     "path": "skills/frontend-design",
     "ref": "main"
   }
   ```

2. Run the script with the name of the skill.

   ```bash
   python tools/vendor_skill.py frontend-design
   ```

   The script copies the folder into `plugins/bts-design/skills/`. It also copies the licence of the repo if the
   skill folder has none. Then it writes the commit to `sources.json` as `sha`.

3. Add a row to the skill table in this README.
4. Run the [checks](#checks).

The script downloads only the folder that you name. A large repo is not a problem.

### A skill that BTS wrote

1. Put the skill folder in `plugins/<plugin>/skills/<skill-name>/`. The folder must contain a `SKILL.md` file
   with `name` and `description` in its frontmatter.
2. Do not add the skill to `sources.json`. The script replaces each folder that `sources.json` lists.
3. Add a row to the skill table in this README.

---

## Add a plugin

### A plugin in this repo

1. Create `plugins/<plugin-name>/.claude-plugin/plugin.json`. Use
   [`plugins/bts-design/.claude-plugin/plugin.json`](plugins/bts-design/.claude-plugin/plugin.json) as the example.
2. Add the plugin to `plugins` in [`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json). Set
   `source` to `./plugins/<plugin-name>`.
3. Add skills to `plugins/<plugin-name>/skills/` as the section above shows.

The plugin manifests have no `version` field. Claude Code then uses the commit as the version. Thus each commit
on `main` is an update for the persons who installed the plugin.

### A plugin in a different repo

A plugin that is complete in its own repo needs no copy here. Add an entry to `plugins` in
`.claude-plugin/marketplace.json` that points to the repo.

```json
{
  "name": "example-plugin",
  "source": { "source": "github", "repo": "BTS-USA/example-plugin" },
  "description": "One sentence about the plugin."
}
```

---

## Update a skill

First, find the skills that changed in their upstream repos.

```bash
python tools/vendor_skill.py --check         # all the skills in sources.json
python tools/vendor_skill.py --check taste-skill
```

The check prints `UPDATE available` or `up to date` for each skill. Its exit code is 1 when a skill changed.
The check compares the skill folder only. A commit to a different part of the upstream repo is not an update.

Then copy the new version.

```bash
python tools/vendor_skill.py taste-skill     # one skill
python tools/vendor_skill.py                 # all the skills in sources.json
```

The script imports the upstream folder at `ref` and reapplies BTS guidance about available tools in
the relevant `bts-design` skills. The source commit and tree in `sources.json` still identify the upstream
content. Keep repeatable guidance changes in `tools/install_bts_design.py` so they survive a refresh.
Read the diff before you commit.

---

## Checks

```bash
python -m unittest discover -s tests -v      # the same check that CI runs
claude plugin validate .                     # the manifest check of Claude Code
```

The tests make sure that:

- each folder in `plugins/` is in `marketplace.json` and has a manifest,
- each skill has a `SKILL.md` file with `name` and `description`,
- each entry in `sources.json` has a vendored folder, a commit and a licence file,
- portable copies preserve the scripts, assets and licences for each agent and protect local edits.

---

## Credits and licences

The upstream skills are the work of their authors. BTS identifies its adaptations in each modified
`SKILL.md`. Native plugins retain upstream triggers, hooks, scripts and licences. The optional project
installer keeps the scripts and licences while adapting the instructions and frontmatter for each agent.

- **logo-design** is by [kaankiziltug](https://github.com/kaankiziltug). This repo started as a fork of
  [logo-design-skill](https://github.com/kaankiziltug/logo-design-skill).
- **taste-skill** is by [Leonxlnx](https://github.com/Leonxlnx).
- **brag** is by [Shunit Haviv Hakimi](https://github.com/latent-spaces/brag). The bundled tracks are
  [Happy Beats / Business Moves by Sascha Ende](plugins/bts-design/skills/brag/assets/music/README.md)
  under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Keep the music credit with any video
  that uses them. Sound effects come from [Kenney](https://kenney.nl/) and
  [unicae_games](https://opengameart.org/content/keyboard-soundpack-1-typing-and-single-keystrokes).
- **onetake** connects to [Patrick Tian's OneTake](https://github.com/feitangyuan/onetake).
  BTS maintains the integration. The external installation retains its own licence.
- The other skills come from the [open-design](https://github.com/nexu-io/open-design) collection by nexu-io.
  Their authors are Leonxlnx, Matt Pocock, Matthew Blode, Vercel Labs and nexu-io. The `LICENSE` file in each
  folder names the author.

Each skill folder contains its own `LICENSE` file. That file applies to that skill.

The logo library in `logo-design` contains trademarks of other companies. Read [TRADEMARKS.md](TRADEMARKS.md)
before you use them.

---
name: onetake
description: Make a continuous product film or UI reel with OneTake when the user asks for OneTake or a single-take demo. Resolve a separately installed copy first. BTS and client work requires OneTake Pro.
---

# OneTake for simulations

Use the project brief, duration, aspect ratio, language and supplied screens from the request.
Keep the source project intact. Build the film in a new output directory and use fictional
participant data. Never copy a licence key, the OneTake installation or client records into the project.

## Locate the skill

1. Use the licensed installation for company or client work. The free edition is for
   noncommercial projects only. See the [author's terms](https://onetakemotion.com/).
   Only use the free workflow below when the user identifies the task as noncommercial.
2. Run `python3 "<skill-dir>/scripts/resolve_onetake.py"` from the project, where
   `<skill-dir>` is the folder containing this file. Use `py -3` on Windows if needed.
   It reads `ONETAKE_HOME`. If the user gave an installation folder, pass it with
   `--home "<folder>"` instead. A successful check prints the path to the external
   `SKILL.md`. This checks the files only. It cannot confirm purchase or licence coverage.
3. If an installation is missing, ask for the folder containing the licensed copy.
   If project or filesystem access is unavailable, offer a storyboard based on the
   supplied screens and state what is missing for rendering. Never claim a render was made.

## Create and review the demo

Read the resolved `SKILL.md` and follow it with the original brief and options. Treat **its**
parent folder as the root for OneTake's references, libraries, templates and scripts.
Do not recursively invoke this integration.

For a simulation, follow a single decision from the participant's action through its outcome
and into the debrief. Choose one visual element to connect those moments. Confirm the
screens and numbers can be shared. Use the installed edition's setup and verification steps.
Check the draft for readable text, continuity and sound. Return the video path and report
any checks that could not run. Leave publishing to the user.

## Optional noncommercial setup

For explicitly noncommercial use, add `--noncommercial` to the resolver command.
If the user already has the [public edition](https://github.com/feitangyuan/onetake),
point `--home` at that folder. If they request installation of the free edition, use a
new folder outside the project. Preserve the [licence and notice](https://github.com/feitangyuan/onetake/blob/main/LICENSE).

```sh
git clone --filter=blob:none --no-checkout https://github.com/feitangyuan/onetake.git "<new-folder>"
git -C "<new-folder>" checkout --detach 10ca725efa17697e31fd48394df0921b18509d97
python3 "<skill-dir>/scripts/resolve_onetake.py" --noncommercial --home "<new-folder>"
```

This revision uses Python 3, Playwright with Chromium, FFmpeg, Node.js and the Python
packages listed in its `SKILL.md`. Check the local tools before rendering.

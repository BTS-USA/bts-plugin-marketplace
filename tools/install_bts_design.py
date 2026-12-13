#!/usr/bin/env python3
"""Install portable copies of BTS design skills into one project. Requires Python 3.9+."""
import argparse
import json
from pathlib import Path
import re
import shutil
import stat
from tempfile import TemporaryDirectory

AGENTS = {"claude": ".claude", "codex": ".agents", "cursor": ".cursor"}
IMAGE_SKILLS = {"image-to-code", "imagegen-frontend-mobile", "imagegen-frontend-web", "brandkit"}


# The vendor script uses the same adaptation for the native plugin. The project
# installer must also work as a standalone download with older checkouts.
IMAGE_NOTE = ("This skill needs image generation. If unavailable, explain what is missing "
              "and offer a prompt for an available image tool.")
NATIVE_NOTICE = "> BTS adapted this plugin copy for agents with different tools."
TOOL_NOTES = {
    "brag": "The full workflow needs project access, Node.js 22+, FFmpeg and Hyperframes. "
        "If rendering is unavailable, offer a storyboard and identify the missing tools. "
        "When using bundled music, include the track credit from assets/music/README.md in the share copy.",
    "design-taste-frontend": "The browser checks need Node 22+ and Chrome, Edge or Chromium. "
        "Run the manual gate when available. A supported stop hook also runs it at the end. "
        "With screenshots alone, give a visual review and identify the untested checks.",
    "ui-animation": "Only recording measurements need FFmpeg and the Python dependencies. "
        "Without those tools, review the motion and label any timing estimates.",
    "logo-design": "Use the bundled Python scripts when available. Otherwise, give a design brief "
        "or SVG source and state which renders and tests remain unverified.",
    "pptx-html-fidelity-audit": "Use Python and python-pptx for the full audit. With slide images "
        "alone, report visible differences and identify the checks that still need the source files.",
}


def portable_skill(text, *, native=False):
    """Return a skill name and adapted SKILL.md, preserving native plugin metadata when vendoring."""
    parts = text.split("\n---\n", 1)
    if len(parts) != 2 or not text.startswith("---\n"):
        raise ValueError("Missing SKILL.md frontmatter")
    header, body = parts
    # The marketplace uses bare names and plain, double-quoted or multiline descriptions.
    name_field = re.search(r"(?m)^name: ([a-z0-9]+(?:-[a-z0-9]+)*)$", header)
    desc_field = re.search(r"(?m)^description: (.+(?:\n[ \t]+.+)*)$", header)
    if not name_field or not desc_field:
        raise ValueError("Expected a lowercase skill name and a description")
    name = name_field[1]
    if re.fullmatch(r"con|aux|nul|prn|com[1-9]|lpt[1-9]", name):
        raise ValueError(f"Reserved directory name: {name}")
    if native and name not in IMAGE_SKILLS and name not in TOOL_NOTES:
        return name, text
    # Rebuilding from a published plugin and from its upstream source must agree.
    body = body.lstrip()
    if body.startswith(NATIVE_NOTICE):
        body = body.partition("\n")[2].lstrip()
    description = desc_field[1]
    if description.startswith(("|", ">")):
        description = " ".join(description.splitlines()[1:])
    elif description.startswith('"'):
        description = json.loads(description)
    description = " ".join(description.split())
    notes = ["BTS adapted this project copy for use across agents. See the bundled licence."]
    if name in IMAGE_SKILLS:
        notes.append(IMAGE_NOTE)
    if name == "image-to-code":
        description = ("Generate a readable design reference for each website section, inspect the "
                       "layout and typography, then implement the site from those images.")
        body = re.sub(r"(?m)^Outside Codex, .*\n", "", body)
        body = body.replace("CODEX-SPECIFIC ", "").replace("IMAGE-FIRST CODEX", "IMAGE-FIRST")
        body = body.replace("inside Codex or any environment", "in an environment")
        body = body.replace("Has Codex avoided", "Have you avoided")
        body = re.sub(r"(?i) (?:in|inside) Codex\b(?!,)", "", body)
        body = re.sub(r"(?i)\b(?:in|inside) Codex, ([a-z])", lambda m: m[1].upper(), body)
    elif name == "brag" and not native:
        # Keep the optional slim workflow and its model selection in portable copies.
        body = re.sub(r"Claude (?=Opus|Sonnet|Fable)", "", body)
        body = re.sub(
            r"(?m)^`<skill-dir>` is the directory containing .*",
            "`<skill-dir>` is the folder containing this SKILL.md. Find the bundled "
            "assets in `<skill-dir>/assets/` and scripts in `<skill-dir>/scripts/`.",
            body,
        )
        notes.append(TOOL_NOTES[name])
    elif name == "design-taste-frontend":
        notes.append("Run the start and finish commands in this skill manually from the project "
                     "root. This installation has no automatic stop hook. Use the manual gate "
                     "instructions in references/gate.md.")
        body = re.sub(r"(?s) \(in Claude Code it also runs.*?just stop again\)", "", body)
    elif name == "logo-design":
        body = re.sub(r"(?s) \(in Claude Code\nthat is .*?loaded from\)", "", body)
    elif name == "ui-animation":
        body = body.replace("Open Design execution context", "Project context")
        body = body.replace("installed by Open Design", "already installed")
    elif name == "review-animations":
        description = "Use only when the user explicitly requests a motion review. " + description

    if native:
        # Keep triggers, attribution, manual-only flags and hooks verbatim.
        if name == "image-to-code":
            header = header[:desc_field.start()] + "description: " + description + header[desc_field.end():]
        guidance = TOOL_NOTES.get(name, IMAGE_NOTE)
        if name == "brag":
            guidance = "Use `/bts-design:brag` for `/brag` in the examples below. " + guidance
        return name, f"{header}\n---\n\n{NATIVE_NOTICE} {guidance}\n\n{body}"

    if name in TOOL_NOTES:
        notes.append("Resolve bundled scripts, assets and references relative to the directory "
                     "containing this SKILL.md. Resolve project paths from the working directory.")
    if not description or len(description) > 1024 or len(name) > 64:
        raise ValueError(f"Check the name and description of {name}")
    # Restrict frontmatter to fields all three agents can load. Never install plugin hooks.
    frontmatter = f"---\nname: {name}\ndescription: {json.dumps(description, ensure_ascii=False)}\n---\n"
    return name, frontmatter + "\n> " + " ".join(notes) + "\n\n" + body.lstrip()


def check_path(path):
    """Reject links, Windows junctions and special files before reading or copying them."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        return
    if (getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
            or not (stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode))):
        raise ValueError(f"Unsupported link or special file: {path}")


def validate_entries(directory, names):
    """copytree callback. Validate every entry before copying a directory."""
    for name in names:
        check_path(Path(directory) / name)
    return []


def identical(left, right):
    check_path(right)
    if left.is_file():
        return (right.is_file() and left.stat().st_size == right.stat().st_size
                and left.read_bytes() == right.read_bytes())
    if not right.is_dir():
        return False
    names = {p.name for p in left.iterdir()}
    return names == {p.name for p in right.iterdir()} and all(
        identical(left / name, right / name) for name in names
    )


def install(source, project, agent, names):
    project = project.resolve(strict=True)
    if not project.is_dir() or project == Path.home().resolve():
        raise ValueError("Choose an existing project directory, separate from your home directory")
    skills = source.resolve(strict=True)
    for part in ("plugins", "bts-design", "skills"):
        skills /= part
        check_path(skills)
    if project.is_relative_to(skills):
        raise ValueError("Choose a project outside the source skills folder")

    available = {}
    for folder in sorted(skills.iterdir()):
        check_path(folder)
        if not folder.is_dir():
            continue
        file = folder / "SKILL.md"
        check_path(file)
        name, adapted = portable_skill(file.read_text(encoding="utf-8-sig"))
        if name in available:
            raise ValueError(f"Duplicate skill name: {name}")
        available[name] = (folder, adapted)
    if not available:
        raise ValueError(f"No skills found under {skills}")
    unknown = set(names) - available.keys()
    if unknown:
        raise ValueError("Unknown skill: " + ", ".join(sorted(unknown)) +
                         ". Choose from " + ", ".join(sorted(available)))

    target = project / AGENTS[agent] / "skills"
    check_path(target.parent)
    check_path(target)
    # Prepare the full selection before publishing any skill. Preserve local edits on re-runs.
    with TemporaryDirectory(prefix=".bts-install-", dir=project) as tmp:
        pending = []
        for name in sorted(set(names) or available):
            folder, adapted = available[name]
            dest = target / name
            check_path(dest)
            staged = Path(tmp) / name
            shutil.copytree(folder, staged, ignore=validate_entries)
            (staged / "SKILL.md").write_text(adapted, encoding="utf-8")
            if dest.exists():
                if not identical(staged, dest):
                    raise ValueError(f"Existing files differ in {dest}. Review them before retrying.")
                print(f"Unchanged  {name}")
            else:
                pending.append(name)

        target.mkdir(parents=True, exist_ok=True)
        for name in pending:
            (Path(tmp) / name).rename(target / name)
            print(f"Installed  {name}")
    print(f"Skills directory: {target.relative_to(project).as_posix()}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent", choices=sorted(AGENTS), required=True)
    parser.add_argument("--source", type=Path, default=Path(__file__).resolve().parents[1],
                        help="Root of the bts-plugin-marketplace checkout")
    parser.add_argument("--project", type=Path, default=Path.cwd(), help="Project root (default: current folder)")
    parser.add_argument("skills", nargs="*", help="Skill names from SKILL.md (default: all)")
    args = parser.parse_args()
    try:
        install(args.source, args.project, args.agent, args.skills)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()

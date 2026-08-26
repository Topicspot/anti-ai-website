#!/usr/bin/env python3
"""Validate an Agent Skill directory.

Checks the structural rules of the Agent Skills format:

  * SKILL.md exists and opens with a YAML frontmatter block
  * the frontmatter carries `name` and `description`
  * `name` is lowercase kebab-case, at most 64 characters, and matches the directory
  * `description` is a non-empty single paragraph of at most 1024 characters
  * every repository-relative path referenced from SKILL.md exists
  * every script compiles and declares a shebang

If the upstream `skills-ref` CLI is on PATH, its `validate` command runs as well and
its result is reported alongside. When it is absent, this script says so rather than
pretending the official validation ran.

Usage:
    python tools/validate-skill.py skills/human-web-design

Exit codes: 0 valid, 1 problems found, 2 usage error.
"""

from __future__ import annotations

import os
import py_compile
import re
import shutil
import subprocess
import sys
import tempfile

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
PATH_REF_RE = re.compile(r"`([A-Za-z0-9_./-]+\.(?:md|py|sh|json|ya?ml))`")
MAX_NAME = 64
MAX_DESCRIPTION = 1024


def parse_frontmatter(text: str) -> tuple[dict, list[str]]:
    """Minimal YAML frontmatter reader: flat `key: value` pairs only."""
    problems: list[str] = []
    if not text.startswith("---\n"):
        return {}, ["SKILL.md does not start with a '---' frontmatter fence"]
    end = text.find("\n---", 3)
    if end == -1:
        return {}, ["SKILL.md frontmatter block is never closed"]

    fields: dict[str, str] = {}
    key = None
    for raw in text[4:end].splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if raw.startswith((" ", "\t")) and key:
            fields[key] = f"{fields[key]} {raw.strip()}".strip()
            continue
        if ":" not in raw:
            problems.append(f"frontmatter line is not a key/value pair: {raw!r}")
            continue
        key, value = raw.split(":", 1)
        key = key.strip()
        value = value.strip()
        # a plain scalar carrying ": " is what most YAML parsers reject, and the
        # installers that read SKILL.md skip the skill entirely when they do
        if value and value[0] not in "'\"|>" and ": " in value:
            problems.append(
                f"frontmatter '{key}' is a plain scalar containing ': ', which YAML "
                "rejects: quote it, or write it as a '>-' block"
            )
        fields[key] = value.lstrip(">|-").strip().strip("'\"")
    return fields, problems


def validate(skill_dir: str) -> list[str]:
    problems: list[str] = []
    skill_dir = skill_dir.rstrip("/")
    skill_md = os.path.join(skill_dir, "SKILL.md")

    if not os.path.isdir(skill_dir):
        return [f"not a directory: {skill_dir}"]
    if not os.path.isfile(skill_md):
        return [f"missing {skill_md}"]

    with open(skill_md, encoding="utf-8") as handle:
        text = handle.read()

    fields, issues = parse_frontmatter(text)
    problems.extend(issues)

    name = fields.get("name", "")
    description = fields.get("description", "")

    if not name:
        problems.append("frontmatter is missing 'name'")
    else:
        if not NAME_RE.match(name):
            problems.append(f"name '{name}' is not lowercase kebab-case")
        if len(name) > MAX_NAME:
            problems.append(f"name is {len(name)} characters, the limit is {MAX_NAME}")
        if name != os.path.basename(skill_dir):
            problems.append(
                f"name '{name}' does not match the directory '{os.path.basename(skill_dir)}'"
            )

    if not description:
        problems.append("frontmatter is missing 'description'")
    elif len(description) > MAX_DESCRIPTION:
        problems.append(
            f"description is {len(description)} characters, the limit is {MAX_DESCRIPTION}"
        )

    body = text[text.find("\n---", 3) + 4 :]
    if len(body.split()) > 5000:
        problems.append("SKILL.md body is very long: move detail into references/")

    for match in PATH_REF_RE.finditer(text):
        target = match.group(1)
        candidates = [
            os.path.join(skill_dir, target),
            os.path.join(os.getcwd(), target),
            target,
        ]
        if target.startswith("skills/"):
            candidates.append(os.path.join(os.path.dirname(os.path.dirname(skill_dir)), target))
        if not any(os.path.exists(c) for c in candidates):
            problems.append(f"SKILL.md references a path that does not exist: {target}")

    scripts_dir = os.path.join(skill_dir, "scripts")
    if os.path.isdir(scripts_dir):
        for entry in sorted(os.listdir(scripts_dir)):
            if not entry.endswith(".py"):
                continue
            path = os.path.join(scripts_dir, entry)
            with open(path, encoding="utf-8") as handle:
                if not handle.readline().startswith("#!"):
                    problems.append(f"{path} has no shebang line")
            try:
                with tempfile.TemporaryDirectory() as tmp:
                    py_compile.compile(path, cfile=os.path.join(tmp, "out.pyc"), doraise=True)
            except py_compile.PyCompileError as error:
                problems.append(f"{path} does not compile: {error.msg.strip()}")

    return problems


def run_skills_ref(skill_dir: str) -> None:
    binary = shutil.which("skills-ref")
    if not binary:
        print("skills-ref not found on PATH: structural validation above is the local check.")
        print("To run the upstream validator, install it and run:")
        print(f"    skills-ref validate ./{skill_dir}")
        return
    print(f"skills-ref found at {binary}, running validate")
    result = subprocess.run([binary, "validate", skill_dir], check=False)
    print(f"skills-ref exit code: {result.returncode}")


def main(argv: list[str]) -> int:
    if len(argv) != 1 or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 2 if len(argv) != 1 else 0

    skill_dir = argv[0]
    problems = validate(skill_dir)
    for problem in problems:
        print(f"error: {problem}")

    if problems:
        print(f"\n{len(problems)} problem(s) in {skill_dir}")
    else:
        print(f"{skill_dir}: valid Agent Skill structure")

    run_skills_ref(skill_dir)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

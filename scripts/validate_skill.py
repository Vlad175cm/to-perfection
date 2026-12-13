#!/usr/bin/env python3
"""Validate the public to-perfection OpenCode skill repository.

Checks the SKILL.md frontmatter and body, every references/*.md file, and every
references/... path mentioned in SKILL.md. Uses only the Python standard library.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SKILL_NAME = "to-perfection"
MIN_BODY_CHARS = 200
REFERENCE_RE = re.compile(r"references/[A-Za-z0-9][A-Za-z0-9._/-]*")


def add_error(errors: list[str], path: str, message: str) -> None:
    errors.append(f"{path}: {message}")


def read_text(path: Path, label: str, errors: list[str]) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        add_error(errors, label, "file is missing")
    except UnicodeDecodeError:
        add_error(errors, label, "file is not valid UTF-8")
    except OSError as exc:
        add_error(errors, label, f"cannot read file: {exc}")
    return None


def parse_frontmatter(text: str) -> tuple[dict[str, str] | None, str | None, str | None]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, None, "missing opening frontmatter delimiter '---'"

    closing = None
    for index, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            closing = index
            break
    if closing is None:
        return None, None, "missing closing frontmatter delimiter '---'"

    fields: dict[str, str] = {}
    for line in lines[1:closing]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        match = re.match(r"^([A-Za-z0-9_-]+):[ \t]*(.*)$", line)
        if match is None:
            return None, None, f"invalid frontmatter line: {line!r}"
        key, value = match.group(1), match.group(2).strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
            value = value[1:-1]
        fields[key] = value

    body = "\n".join(lines[closing + 1 :])
    return fields, body, None


def validate(root: Path) -> list[str]:
    errors: list[str] = []
    skill_path = root / "SKILL.md"
    text = read_text(skill_path, "SKILL.md", errors)

    if text is not None:
        fields, body, error = parse_frontmatter(text)
        if error is not None:
            add_error(errors, "SKILL.md", error)
        else:
            assert fields is not None
            assert body is not None

            name = fields.get("name")
            if name != SKILL_NAME:
                add_error(
                    errors,
                    "SKILL.md",
                    f"frontmatter name must be {SKILL_NAME!r}, got {name!r}",
                )

            description = fields.get("description", "")
            if not description:
                add_error(errors, "SKILL.md", "frontmatter description is missing")
            elif not description.startswith("Use when"):
                add_error(
                    errors,
                    "SKILL.md",
                    "frontmatter description must start with 'Use when'",
                )

            body_chars = len(body.strip())
            if body_chars < MIN_BODY_CHARS:
                add_error(
                    errors,
                    "SKILL.md",
                    f"body must be at least {MIN_BODY_CHARS} characters, got {body_chars}",
                )

        mentioned = sorted({ref.rstrip(".,;:") for ref in REFERENCE_RE.findall(text)})
        for relative in mentioned:
            reference = root / relative
            if not reference.is_file():
                add_error(
                    errors,
                    "SKILL.md",
                    f"referenced file is missing: {relative}",
                )
            elif reference.stat().st_size == 0:
                add_error(errors, relative, "file is empty")

    references_dir = root / "references"
    if not references_dir.is_dir():
        add_error(errors, "references", "directory is missing")
    else:
        markdown_files = sorted(references_dir.glob("*.md"))
        if not markdown_files:
            add_error(errors, "references", "no markdown files found")
        for reference in markdown_files:
            relative = reference.relative_to(root).as_posix()
            if not reference.is_file():
                add_error(errors, relative, "not a regular file")
            elif reference.stat().st_size == 0:
                add_error(errors, relative, "file is empty")

    return list(dict.fromkeys(errors))


def main(argv: list[str] | None = None) -> int:
    default_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description="Validate the to-perfection skill structure."
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=default_root,
        help=f"repository root (default: {default_root})",
    )
    args = parser.parse_args(argv)

    root = args.root.resolve()
    if not root.is_dir():
        print(f"{args.root}: root is not a directory", file=sys.stderr)
        return 1

    errors = validate(root)
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1

    print("OK: to-perfection skill structure is valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

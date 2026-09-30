#!/usr/bin/env python3
"""Extract profile summaries into a Markdown Skill document.

Reads every profiles/*.profile and writes <repo>/profiles.md: per profile, its env
(linked to the file that defines it), the description from its metadata, one line
per layer (layer name + the layer's description), and the union of the layer skills.
Preset and user profiles are the same type and both render; one env, one profile —
an env defined in both kinds is an error.

Contract: see spec.md.

Usage:
    python3 tools/extract-profiles.py            regenerate profiles.md
    python3 tools/extract-profiles.py --check    verify it is in sync (non-zero if not)
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROFILES_DIR = ROOT / "profiles"
OUTPUT = ROOT / "profiles.md"
GENERATOR = "tools/extract-profiles.py"

HEADER = (
    "<!-- 由 %s 生成，勿手改；改 profiles/*.preset.profile 后重跑。 -->\n"
    "\n"
    "# Profiles\n"
    "\n"
    "每个环境一段：环境名链到它的 profile 文件。正文一句话描述、各层登记什么、"
    "本环境涉及的 skill；每个环境一份 profile（preset 或 user），两类不重名。\n"
) % GENERATOR

# The layer types an item can declare. Kept in sync with the "层类型" section of
# SKILL.md by hand — that list is the definition, this tuple is the check.
LAYER_TYPES = ("git", "worktree", "p4", "docs-repo")


class ProfileError(Exception):
    """A profile file is not usable."""


# --------------------------------------------------------------------------- #
# Parsing
# --------------------------------------------------------------------------- #


def _load_yaml(text: str):
    """Return (data, backend). Falls back to the built-in subset parser."""
    try:
        import yaml  # type: ignore
    except ImportError:
        return _parse_yaml_subset(text), "builtin"

    try:
        data = yaml.safe_load(text)
    except Exception as exc:  # malformed YAML is reported like any other error
        raise ProfileError("PyYAML could not parse the file: %s" % exc) from exc
    if not isinstance(data, dict):
        raise ProfileError("top level is not a mapping")
    return data, "pyyaml"


def _parse_yaml_subset(text: str):
    """Parse the profile subset: mappings, two-space indent, `- ` lists, `#` comments.

    Values are read as plain scalars; quotes are kept verbatim and placeholders
    such as `<path>（branch <branch>）` come through untouched.

    A `key:` with nothing after it gets a placeholder that becomes a mapping or a
    list depending on what follows — the subset has no way to know in advance.
    """
    root: dict = {}
    stack: list[tuple[int, object, object, object | None]] = [(-1, root, root, None)]

    for lineno, raw in enumerate(text.splitlines(), start=1):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue

        indent = len(raw) - len(raw.lstrip(" "))
        body = raw.strip()

        while indent <= stack[-1][0] and len(stack) > 1:
            stack.pop()
        _, current, parent, key = stack[-1]

        if body.startswith("-"):
            if isinstance(current, dict):
                if current:
                    raise ProfileError("line %d: list item inside a mapping" % lineno)
                # upgrade the placeholder into the list it is filling
                new_list: list = []
                if key is None:
                    raise ProfileError("line %d: list item at the document root" % lineno)
                parent[key] = new_list
                stack[-1] = (stack[-1][0], new_list, parent, key)
                current = new_list

            rest = body[1:].strip()
            if rest and ":" in rest:
                item: dict = {}
                current.append(item)
                key_part, _, value = rest.partition(":")
                item[key_part.strip()] = _scalar(value.strip())
                stack.append((indent, item, current, len(current) - 1))
            elif rest:
                current.append(_scalar(rest))
                stack.append((indent, value, current, len(current)))
            else:
                item = {}
                current.append(item)
                stack.append((indent, item, current, len(current) - 1))
            continue

        key_part, _, value = body.partition(":")
        if not key_part.strip():
            raise ProfileError("line %d: empty key" % lineno)
        if not isinstance(current, dict):
            raise ProfileError("line %d: mapping entry inside a list" % lineno)

        key_name = key_part.strip()
        if value.strip() == "":
            placeholder: dict = {}
            current[key_name] = placeholder
            stack.append((indent, placeholder, current, key_name))
        else:
            current[key_name] = _scalar(value.strip())

    return root


def _scalar(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


# --------------------------------------------------------------------------- #
# Model
# --------------------------------------------------------------------------- #


PROFILE_GLOB = "*.profile"


def env_of(filename: str) -> str:
    for suffix in (".preset.profile", ".user.profile"):
        if filename.endswith(suffix):
            return filename[: -len(suffix)]
    return filename


def read_profiles() -> list[dict]:
    files = sorted(PROFILES_DIR.glob(PROFILE_GLOB))
    if not files:
        raise ProfileError("no profiles/%s found in %s" % (PROFILE_GLOB, PROFILES_DIR))

    seen_files: dict[str, str] = {}
    for path in files:
        env = env_of(path.name)
        if env in seen_files:
            raise ProfileError(
                "env %r is defined twice (%s and %s); one environment, one profile"
                % (env, seen_files[env], path.name)
            )
        seen_files[env] = path.name

    profiles = []
    for path in files:
        raw, backend = _load_yaml(path.read_text(encoding="utf-8"))
        profiles.append(_validate(raw, path.name, backend))
    profiles.sort(key=lambda p: p["env"])
    return profiles


def _validate(raw: dict, filename: str, backend: str) -> dict:
    def fail(why: str):
        raise ProfileError("%s: %s" % (filename, why))

    env = raw.get("env")
    if not isinstance(env, str) or not env.strip():
        fail("missing `env`")
    env = env.strip()

    expected_env = env_of(filename)
    if env != expected_env:
        fail("`env` is %r but the file name implies %r" % (env, expected_env))

    metadata = raw.get("metadata")
    if not isinstance(metadata, dict):
        fail("missing `metadata`")
    metadata_description = metadata.get("description")
    if not isinstance(metadata_description, str) or not metadata_description.strip():
        fail("missing `metadata.description`")

    layers = raw.get("layers")
    if not isinstance(layers, dict) or not layers:
        fail("missing `layers`")

    clean_layers = []
    for name, layer in layers.items():
        if not isinstance(layer, dict):
            fail("layer %r is not a mapping" % name)

        layer_type = layer.get("type")
        if not isinstance(layer_type, str) or not layer_type.strip():
            fail("layer %r has no `type`" % name)
        layer_type = layer_type.strip()
        if layer_type not in LAYER_TYPES:
            fail(
                "layer %r declares type %r; allowed: %s"
                % (name, layer_type, ", ".join(LAYER_TYPES))
            )

        layer_description = layer.get("description")
        if not isinstance(layer_description, str) or not layer_description.strip():
            fail("layer %r has no `description`" % name)
        items = layer.get("items")
        if not isinstance(items, list) or not items:
            fail("layer %r has no `items`" % name)

        reference_skills: list[str] = []
        raw_skills = layer.get("referenceSkills")
        if raw_skills is not None:
            if not isinstance(raw_skills, list):
                fail("layer %r: `referenceSkills` is not a list" % name)
            for skill in raw_skills:
                if not isinstance(skill, str) or not skill.strip():
                    fail("layer %r: `referenceSkills` has an empty entry" % name)
                reference_skills.append(skill.strip())

        clean_items = []
        for item in items:
            if not isinstance(item, dict):
                fail("layer %r has an item that is not a mapping" % name)
            item_name = item.get("name")
            if not isinstance(item_name, str) or not item_name.strip():
                fail("layer %r has an item without `name`" % name)
            item_value = item.get("value")
            if not isinstance(item_value, str) or not item_value.strip():
                fail("layer %r item %r has no `value`" % (name, item_name))
            clean_items.append("%s `%s`" % (item_name.strip(), item_value.strip()))

        clean_layers.append(
            {
                "name": name.strip(),
                "type": layer_type,
                "description": layer_description.strip(),
                "referenceSkills": reference_skills,
                "items": clean_items,
            }
        )

    clean_rules: list[str] = []
    raw_rules = raw.get("rules")
    if raw_rules is not None:
        if not isinstance(raw_rules, list):
            fail("`rules` is not a list")
        for rule in raw_rules:
            if not isinstance(rule, str) or not rule.strip():
                fail("`rules` has an empty entry")
            clean_rules.append(rule.strip())

    return {
        "env": env,
        "metadata": {"description": metadata_description.strip()},
        "layers": clean_layers,
        "rules": clean_rules,
        "file": filename,
        "backend": backend,
    }


# --------------------------------------------------------------------------- #
# Rendering
# --------------------------------------------------------------------------- #


def render(profiles: list[dict]) -> str:
    parts = [HEADER]
    for profile in profiles:
        parts.append(
            "\n## [%s](./profiles/%s)\n" % (profile["env"], profile["file"])
        )
        parts.append("\n%s\n" % profile["metadata"]["description"])
        parts.append("\n各层登记什么：\n\n")
        for layer in profile["layers"]:
            parts.append("- **%s**：%s\n" % (layer["name"], layer["description"]))
        all_skills: list[str] = []
        for layer in profile["layers"]:
            for skill in layer["referenceSkills"]:
                if skill not in all_skills:
                    all_skills.append(skill)
        parts.append("\n本环境 skill 总和：\n\n")
        parts.append("%s\n" % "、".join("[[%s]]" % skill for skill in all_skills))
    return "".join(parts)


# --------------------------------------------------------------------------- #
# Entry point
# --------------------------------------------------------------------------- #


def main(argv: list[str]) -> int:
    check = "--check" in argv[1:]
    unknown = [a for a in argv[1:] if a != "--check"]
    if unknown:
        print("unknown argument: %s" % " ".join(unknown), file=sys.stderr)
        return 2

    try:
        profiles = read_profiles()
    except ProfileError as exc:
        print("profile error: %s" % exc, file=sys.stderr)
        return 1

    content = render(profiles)
    backends = sorted({p["backend"] for p in profiles})

    if check:
        if not OUTPUT.exists():
            print("%s is missing; run without --check" % OUTPUT.name, file=sys.stderr)
            return 1
        if OUTPUT.read_text(encoding="utf-8") != content:
            print(
                "%s is out of date; run `python3 %s`" % (OUTPUT.name, GENERATOR),
                file=sys.stderr,
            )
            return 1
        print("%s is in sync (%s)" % (OUTPUT.name, ", ".join(backends)))
        return 0

    OUTPUT.write_text(content, encoding="utf-8")
    print(
        "wrote %s: %d profile(s), %d layer(s) [%s]"
        % (
            OUTPUT.name,
            len(profiles),
            sum(len(p["layers"]) for p in profiles),
            ", ".join(backends),
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

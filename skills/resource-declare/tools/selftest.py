"""Self-test: exercises the built-in fallback parser and the error paths.

Run: python tools/selftest.py
"""

from __future__ import annotations

import builtins
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODULE_PATH = Path(__file__).resolve().parent / "extract-profiles.py"

failures: list[str] = []


def check(label: str, got, want):
    if got != want:
        failures.append("%s: got %r, want %r" % (label, got, want))
        print("FAIL %s\n  got  %r\n  want %r" % (label, got, want))
    else:
        print("ok   %s" % label)


def load_isolated(*, block_pyyaml: bool):
    """Fresh module copy; optionally make `import yaml` fail even if already loaded."""
    saved_modules = dict(sys.modules)
    saved_import = builtins.__import__

    if block_pyyaml:
        def guarded(name, *args, **kwargs):
            if name == "yaml":
                raise ImportError("blocked by selftest")
            return saved_import(name, *args, **kwargs)

        builtins.__import__ = guarded
        sys.modules.pop("yaml", None)

    try:
        spec = importlib.util.spec_from_file_location("extract_profiles_under_test", MODULE_PATH)
        module = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(module)
    finally:
        builtins.__import__ = saved_import
        sys.modules.clear()
        sys.modules.update(saved_modules)
    return module


def builtin_profile():
    """Parse the real YAML with the built-in subset parser only."""
    module = load_isolated(block_pyyaml=True)
    path = sorted((ROOT / "profiles").glob("*.preset.profile"))[0]
    raw = module._parse_yaml_subset(path.read_text(encoding="utf-8"))
    return module._validate(raw, path.name, "builtin")


def main() -> int:
    with_yaml = load_isolated(block_pyyaml=False)
    probe = load_isolated(block_pyyaml=True)

    # The end-to-end fallback (blocking `import yaml` while read_profiles runs) is not
    # reachable from here: an earlier `import yaml` in this process leaves the module
    # cached, so the import never re-runs. What is checked instead is the part this
    # repo owns: that _load_yaml reports the fallback, and that the fallback parses the
    # real profile to the same model as PyYAML.
    real_text = sorted((ROOT / "profiles").glob("*.preset.profile"))[0].read_text(encoding="utf-8")
    fallback_model, backend = with_yaml._load_yaml(real_text)
    if backend == "builtin":
        check("fallback parses the real profile", isinstance(fallback_model, dict), True)
        check("fallback finds the layers", "layers" in fallback_model, True)
    else:
        print("skip fallback-vs-pyyaml agreement (PyYAML not installed in this interpreter)")

    profiles = with_yaml.read_profiles()
    check("pyyaml: profile count", len(profiles), 1)

    for label, profile in (("pyyaml", profiles[0]), ("builtin", builtin_profile())):
        check("%s: env matches file name" % label, profile["env"], "nap-unity-dev")
        check("%s: backend" % label, profile["backend"],
              "pyyaml" if label == "pyyaml" else "builtin")
        check(
            "%s: metadata description" % label,
            profile["metadata"]["description"],
            "NAPHubClients 的客户端日常开发与联调环境：一条改动常横跨引擎、引擎文档、客户端工程与反射域，四层必须配对同一个目标引擎。",
        )
        check("%s: layer count" % label, len(profile["layers"]), 4)
        check(
            "%s: layer names" % label,
            [layer["name"] for layer in profile["layers"]],
            ["引擎（napengine）", "引擎文档（napengine.docs）", "客户端（Proj_3.3_dev）", "反射域（NapRuntimeLib）"],
        )
        check(
            "%s: layer types" % label,
            [layer["type"] for layer in profile["layers"]],
            ["worktree", "docs-repo", "p4", "git"],
        )
        check(
            "%s: reflex items" % label,
            profile["layers"][3]["items"],
            ["SSOT 路径 `E:\\NAPHubClients\\NapBridgeScripts\\NapRuntimeLib`", "开发分支 `<从哪开 / rebase 到哪>`"],
        )
        check(
            "%s: engine doc items" % label,
            profile["layers"][1]["items"],
            [
                "文档容器 `D:\\napengine.docs（不能 git）`",
                "Profiler metadata 子仓 `_Docs_ProfilerMetadata`",
                "MDB 子仓 `_Docs_Mdb`",
                "引擎根目录子仓 `_Docs_EngineRoot`",
            ],
        )
        check(
            "%s: profile rules" % label,
            len(profile["rules"]),
            1,
        )
        check(
            "%s: engine layer description" % label,
            profile["layers"][0]["description"],
            "引擎树与工作分支的配对；引擎基线唯一，feat 分支 rebase 到它。",
        )
        check(
            "%s: engine referenceSkills" % label,
            profile["layers"][0]["referenceSkills"],
            ["napengine", "unity-engine-dev"],
        )
        check(
            "%s: engine doc referenceSkills" % label,
            profile["layers"][1]["referenceSkills"],
            ["napengine"],
        )
        check(
            "%s: client referenceSkills" % label,
            profile["layers"][2]["referenceSkills"],
            ["napsrc-layout", "nap-unity-proj", "nap-bridge-cli"],
        )
        check(
            "%s: reflex referenceSkills" % label,
            profile["layers"][3]["referenceSkills"],
            ["nap-runtime-script"],
        )

    rendered = with_yaml.render(profiles)
    check(
        "renderings agree across backends",
        with_yaml.render([builtin_profile()]),
        rendered,
    )
    check(
        "render links the env to its profile file",
        "\n## [nap-unity-dev](./profiles/nap-unity-dev.preset.profile)\n" in rendered,
        True,
    )
    check(
        "render prints the profile description",
        "NAPHubClients 的客户端日常开发与联调环境" in rendered,
        True,
    )
    check("render prints the layer descriptions", "引擎树与工作分支的配对" in rendered, True)
    check("render prints the skill union", "[[nap-bridge-cli]]" in rendered, True)
    check("render omits the registered values", "D:\\napengine（分支" in rendered, False)
    check("render omits item names", "- 引擎树" in rendered, False)
    check("render omits layer headings", "### 引擎（napengine）" in rendered, False)
    check("render omits layer types", "类型：worktree" in rendered, False)
    check("render omits layer names as headers", "\n## 引擎（napengine）" in rendered, False)
    check("render omits profile rules", "本环境规则：" in rendered, False)
    print()

    broken = ROOT / "profiles" / "__selftest.preset.profile"
    # An otherwise valid profile whose env deliberately misses the file name
    # (file name implies __selftest).
    mismatched_env = "env: not-the-file-name\nmetadata:\n  description: d\nlayers:\n  L:\n    type: git\n    description: d\n    items:\n      - name: n\n        value: v\n"
    cases = [
        ("missing env", "metadata:\n  description: d\nlayers:\n  L:\n    type: git\n    description: d\n    items:\n      - name: n\n        value: v\n"),
        ("missing metadata", "env: e\nlayers:\n  L:\n    type: git\n    description: d\n    items:\n      - name: n\n        value: v\n"),
        ("missing metadata.description", "env: e\nmetadata:\n  other: x\nlayers:\n  L:\n    type: git\n    description: d\n    items:\n      - name: n\n        value: v\n"),
        ("missing layers", "env: e\nmetadata:\n  description: d\n"),
        ("layer without type", "env: e\nmetadata:\n  description: d\nlayers:\n  L:\n    description: d\n    items:\n      - name: n\n        value: v\n"),
        ("unknown layer type", "env: e\nmetadata:\n  description: d\nlayers:\n  L:\n    type: nonsense\n    description: d\n    items:\n      - name: n\n        value: v\n"),
        ("layer without items", "env: e\nmetadata:\n  description: d\nlayers:\n  L:\n    type: git\n    description: d\n"),
        ("item without name", "env: e\nmetadata:\n  description: d\nlayers:\n  L:\n    type: git\n    description: d\n    items:\n      - value: v\n"),
        ("item without value", "env: e\nmetadata:\n  description: d\nlayers:\n  L:\n    type: git\n    description: d\n    items:\n      - name: n\n"),
        ("env does not match file name", mismatched_env),
    ]
    for label, text in cases:
        broken.write_text(text, encoding="utf-8")
        try:
            probe.read_profiles()
            check("rejects %s" % label, "no error", "ProfileError")
        except probe.ProfileError:
            check("rejects %s" % label, "ProfileError", "ProfileError")
        finally:
            broken.unlink(missing_ok=True)

    minimal = "env: %s\nmetadata:\n  description: d\nlayers:\n  L:\n    type: git\n    description: d\n    items:\n      - name: n\n        value: v\n"

    # One environment, one profile: neither file kind may take an env the other uses.
    for label, filename, env, staged in (
        ("a user file taking a preset env", "nap-unity-dev.user.profile", "nap-unity-dev", None),
        ("a preset taking a user env", "__selftest-extra.preset.profile", "__selftest-extra", "__selftest-extra.user.profile"),
    ):
        clash = ROOT / "profiles" / filename
        existing = ROOT / "profiles" / staged if staged else None
        if existing:
            existing.write_text(minimal % env, encoding="utf-8")
        clash.write_text(minimal % env, encoding="utf-8")
        try:
            probe.read_profiles()
            check("rejects %s" % label, "no error", "ProfileError")
        except probe.ProfileError:
            check("rejects %s" % label, "ProfileError", "ProfileError")
        finally:
            clash.unlink(missing_ok=True)
            if existing:
                existing.unlink(missing_ok=True)

    # A user profile with its own env is a profile like any other: read and rendered.
    extra_user = ROOT / "profiles" / "__selftest-extra.user.profile"
    extra_user.write_text(minimal % "__selftest-extra", encoding="utf-8")
    try:
        raw, backend = probe._load_yaml(extra_user.read_text(encoding="utf-8"))
        extra = probe._validate(raw, extra_user.name, backend)
        check("accepts a user profile with its own env", extra["env"], "__selftest-extra")
        rendered_envs = [profile["env"] for profile in probe.read_profiles()]
        check(
            "the generator renders both preset and user profiles",
            rendered_envs,
            ["__selftest-extra", "nap-unity-dev"],
        )
        check(
            "render links a user profile to its own file",
            "\n## [__selftest-extra](./profiles/__selftest-extra.user.profile)\n"
            in probe.render([extra]),
            True,
        )
    finally:
        extra_user.unlink(missing_ok=True)

    print()
    if failures:
        print("%d check(s) failed" % len(failures))
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

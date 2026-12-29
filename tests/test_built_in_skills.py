"""Tests for scripts/built_in_skills.py, run with ``python -m unittest discover -s tests -v``."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "built_in_skills.py"

_spec = importlib.util.spec_from_file_location("built_in_skills", SCRIPT)
assert _spec is not None and _spec.loader is not None
bis = importlib.util.module_from_spec(_spec)
# dataclasses resolves the module through sys.modules while the class body is executed.
sys.modules["built_in_skills"] = bis
_spec.loader.exec_module(bis)

# Hash of the folder written by ``write_pinned_folder``, pinned to a literal. The Build Tools parity test asserts
# the same value for the same bytes (repos/hagibuild/tests/test_built_in_skills.py), so the two implementations
# are tied. The bytes stay as they are, so the pin does not move when the bundle fixture changes.
# ``verify`` and ``audit`` also call the release package audit of the Build Tools checkout beside this repository.
BUILD_TOOLS = Path(os.environ.get("HAGIBUILD_DIR") or REPO.parent / "hagibuild")
needs_build_tools = unittest.skipUnless((BUILD_TOOLS / "pybuild" / "package_audit.py").is_file(), "Build Tools checkout not found")

PINNED_FIXTURE_HASH = "sha256:b2adc38125f08a8e0ad2074234b83cdb71bbcbeabaf8ccfeb7a0442cf6af29b6"

PINNED_SKILL_MD = b"---\nname: sample\n---\nbody\n"
# A valid skill document for the bundle fixture (the pinned bytes above lack the required description).
VALID_SKILL_MD = b"---\nname: sample\ndescription: Sample skill for the tests.\n---\nbody\n"
FIXTURE_NOTES = b"notes\n"

# Shared with repos/hagibuild/tests/test_built_in_skills.py: the same texts and the same expected problems in
# both suites, so the two front matter checks are held to one set of verdicts.
FRONT_MATTER_FIXTURES: list[tuple[str, str, list[str]]] = [
    ("inline name and description", "---\nname: alpha\ndescription: Does a thing.\n---\nbody\n", []),
    ("quoted description with a colon", '---\nname: alpha\ndescription: "Does a thing: with a colon."\n---\n', []),
    ("single-quoted name", "---\nname: 'alpha'\ndescription: Does a thing.\n---\n", []),
    ("folded block description", "---\nname: alpha\ndescription: >\n  Does a thing\n  over two lines.\n---\nbody\n", []),
    ("literal block with chomping indicator", "---\nname: alpha\ndescription: |-\n  Does a thing.\n---\n", []),
    ("nested name below a valid pair", "---\nname: alpha\ndescription: Does a thing.\nmetadata:\n  name: beta\n---\n", []),
    ("CRLF line endings", "---\r\nname: alpha\r\ndescription: Does a thing.\r\n---\r\nbody\r\n", []),
    ("no front matter", "# Alpha\n\nbody\n", ["missing front matter block"]),
    ("blank first line", "\n---\nname: alpha\ndescription: Does a thing.\n---\n", ["missing front matter block"]),
    ("unclosed block", "---\nname: alpha\ndescription: Does a thing.\nbody\n", ["unclosed front matter block"]),
    ("indented closing marker", "---\nname: alpha\ndescription: Does a thing.\n  ---\nbody\n", ["unclosed front matter block"]),
    ("missing name", "---\ndescription: Does a thing.\n---\n", ["missing name"]),
    ("missing description", "---\nname: alpha\n---\n", ["missing description"]),
    ("missing both keys", "---\nlicense: MIT\n---\n", ["missing name", "missing description"]),
    ("name only nested", "---\nmetadata:\n  name: alpha\n  description: Does a thing.\n---\n", ["missing name", "missing description"]),
    ("empty inline name", "---\nname:\ndescription: Does a thing.\n---\n", ["empty name value"]),
    ("empty quoted description", '---\nname: alpha\ndescription: ""\n---\n', ["empty description value"]),
    ("block scalar without content", "---\nname: alpha\ndescription: >\n---\nbody\n", ["empty description value"]),
    ("block scalar with blank lines only", "---\nname: alpha\ndescription: |\n\n---\nbody\n", ["empty description value"]),
    ("comment as value", "---\nname: alpha\ndescription: # later\n---\n", ["empty description value"]),
    ("plain description with a colon not followed by a space", "---\nname: alpha\ndescription: See https://example.com/a:b for details.\n---\n", []),
    ("plain description with a hash inside a word", "---\nname: alpha\ndescription: Works with C# and F#.\n---\n", []),
    ("flow list in another key", "---\nname: alpha\ndescription: Does a thing.\nargument-hint: [topic]\n---\n", []),
    ("single-quoted description with an escaped quote", "---\nname: alpha\ndescription: 'Does the user''s thing: now.'\n---\n", []),
    ("double-quoted description over two lines", '---\nname: alpha\ndescription: "Does a thing:\n  over two lines."\n---\n', []),
    ("colon inside a nested mapping is not top level", "---\nname: alpha\ndescription: Does a thing.\nmetadata:\n  note: a: b\n---\n", []),
    ("unquoted description with a colon and a space", "---\nname: alpha\ndescription: Use it when: the user asks.\n---\n", ["invalid description value: is unquoted and contains \": \" (quote the whole value)"]),
    ("unquoted description ending with a colon", "---\nname: alpha\ndescription: Use it when:\n---\n", ["invalid description value: is unquoted and contains \": \" (quote the whole value)"]),
    ("unquoted description with a comment marker", "---\nname: alpha\ndescription: Does a thing # not this\n---\n", ["invalid description value: is unquoted and contains \" #\", which starts a comment (quote the whole value)"]),
    ("unquoted description continued on the next line with a colon", "---\nname: alpha\ndescription: Does a thing\n  and also: this\n---\n", ["invalid description value: is unquoted and contains \": \" (quote the whole value)"]),
    ("description starting with a reserved character", "---\nname: alpha\ndescription: @user does a thing.\n---\n", ["invalid description value: starts with \"@\", which YAML reserves (quote the value)"]),
    ("unclosed double quote", '---\nname: alpha\ndescription: "Does a thing.\n---\n', ["invalid description value: is missing its closing \""]),
    ("unclosed single quote", "---\nname: alpha\ndescription: 'Does a thing.\n---\n", ["invalid description value: is missing its closing '"]),
    ("text after the closing quote", '---\nname: alpha\ndescription: "Does a thing." and more\n---\n', ["invalid description value: has text after the closing \""]),
    ("invalid escape in a double-quoted value", '---\nname: alpha\ndescription: "Does a \\q thing."\n---\n', ["invalid description value: has an invalid escape sequence"]),
    ("unclosed flow list", "---\nname: alpha\ndescription: Does a thing.\nargument-hint: [topic\n---\n", ["invalid argument-hint value: is missing its closing ]"]),
    ("repeated key", "---\nname: alpha\ndescription: Does a thing.\nname: beta\n---\n", ["duplicate name key"]),
    ("bad scalar in a key other than name and description", "---\nname: alpha\ndescription: Does a thing.\nlicense: MIT: see file\n---\n", ["invalid license value: is unquoted and contains \": \" (quote the whole value)"]),
    ("unquoted name with a colon", "---\nname: alpha: beta\ndescription: Does a thing.\n---\n", ["invalid name value: is unquoted and contains \": \" (quote the whole value)"]),
]


def write_bundle(root: Path, slug: str = "sample") -> Path:
    """Write a consistent content folder with one skill, its lock entry and the plugin manifest."""
    skill = root / slug
    (skill / "reference").mkdir(parents=True, exist_ok=True)
    (skill / bis.SKILL_FILE_NAME).write_bytes(VALID_SKILL_MD)
    (skill / "reference" / "notes.md").write_bytes(FIXTURE_NOTES)
    lock = {
        "schemaVersion": 1,
        "skills": [
            {
                "slug": slug,
                "version": "1.0.0",
                "source": {"type": "local", "path": f"tests/{slug}"},
                "contentHash": bis.content_hash(skill),
            }
        ],
    }
    write_lock(root, lock)
    write_manifest(root)
    write_kit(root, "essential", "Essential", [slug])
    (root / ".gitattributes").write_text("* -text\n", encoding="utf-8")
    return root


def write_kit(root: Path, kit_id: str, name: str, skills: list) -> Path:
    """Write ``.kits/<kit_id>/kit.json`` with the given fields and return the kit folder."""
    folder = root / bis.KITS_DIR_NAME / kit_id
    folder.mkdir(parents=True, exist_ok=True)
    kit = {"schemaVersion": 1, "id": kit_id, "name": name, "skills": skills}
    (folder / bis.KIT_FILE_NAME).write_text(json.dumps(kit, indent=2) + "\n", encoding="utf-8")
    return folder


def fake_avif(width: int = 256, height: int = 256, padding: int = 0) -> bytes:
    """Bytes that read as an AVIF to the verifier: an ``ftyp`` box and an ``ispe`` box of the given size."""
    ftyp = b"\x00\x00\x00\x18ftypavif\x00\x00\x00\x00avifmif1"
    ispe = b"\x00\x00\x00\x14ispe\x00\x00\x00\x00" + width.to_bytes(4, "big") + height.to_bytes(4, "big")
    return ftyp + ispe + b"\x00" * padding


def write_kit_icon(folder: Path, data: bytes | None = None, declare: bool = True) -> Path:
    """Write ``icon.avif`` into a kit folder and, when ``declare``, add ``"icon": "icon.avif"`` to its ``kit.json``."""
    icon = folder / bis.KIT_ICON_FILE_NAME
    icon.write_bytes(fake_avif() if data is None else data)
    if declare:
        kit_file = folder / bis.KIT_FILE_NAME
        kit = json.loads(kit_file.read_text(encoding="utf-8"))
        kit["icon"] = bis.KIT_ICON_FILE_NAME
        kit_file.write_text(json.dumps(kit, indent=2) + "\n", encoding="utf-8")
    return icon


def write_lock(root: Path, lock: object) -> None:
    (root / bis.LOCK_FILE_NAME).write_text(json.dumps(lock, indent=2) + "\n", encoding="utf-8")


def read_lock(root: Path) -> dict:
    return json.loads((root / bis.LOCK_FILE_NAME).read_text(encoding="utf-8"))


def write_manifest(root: Path, text: str | None = None) -> None:
    manifest = root / bis.CLAUDE_PLUGIN_MANIFEST
    manifest.parent.mkdir(parents=True, exist_ok=True)
    if text is None:
        text = json.dumps({"name": bis.CLAUDE_PLUGIN_NAME, "skills": "./"}, indent=2) + "\n"
    manifest.write_text(text, encoding="utf-8")


def snapshot(root: Path) -> dict[str, tuple[bytes, int]]:
    """Bytes and modification time of every file, so a test can prove verify wrote nothing."""
    return {
        path.relative_to(root).as_posix(): (path.read_bytes(), path.stat().st_mtime_ns)
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


def kinds(findings: list) -> set[tuple[str, str]]:
    return {(finding.slug, finding.kind) for finding in findings}


class VerifyTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = write_bundle(Path(self._tmp.name) / "content")

    def test_consistent_folder_has_no_findings(self) -> None:
        self.assertEqual(bis.verify(self.root), [])

    def test_passing_folder_writes_nothing(self) -> None:
        before = snapshot(self.root)
        self.assertEqual(bis.verify(self.root), [])
        self.assertEqual(snapshot(self.root), before)

    def test_folder_without_lock_entry_is_reported(self) -> None:
        write_bundle(self.root, slug="extra")
        lock = read_lock(self.root)
        lock["skills"] = [entry for entry in lock["skills"] if entry["slug"] != "extra"]
        write_lock(self.root, lock)
        self.assertIn(("extra", bis.KIND_MISSING_LOCK), kinds(bis.verify(self.root)))

    def test_lock_entry_without_folder_is_reported(self) -> None:
        lock = read_lock(self.root)
        ghost = dict(lock["skills"][0], slug="ghost")
        lock["skills"].append(ghost)
        write_lock(self.root, lock)
        self.assertIn(("ghost", bis.KIND_ORPHAN_LOCK), kinds(bis.verify(self.root)))

    def test_changed_file_is_hash_drift(self) -> None:
        (self.root / "sample" / "reference" / "notes.md").write_bytes(b"changed\n")
        self.assertIn(("sample", bis.KIND_HASH_DRIFT), kinds(bis.verify(self.root)))

    def test_crlf_line_endings_count_as_drift(self) -> None:
        (self.root / "sample" / bis.SKILL_FILE_NAME).write_bytes(VALID_SKILL_MD.replace(b"\n", b"\r\n"))
        self.assertIn(("sample", bis.KIND_HASH_DRIFT), kinds(bis.verify(self.root)))

    def test_missing_skill_md_is_reported(self) -> None:
        (self.root / "sample" / bis.SKILL_FILE_NAME).unlink()
        self.assertIn(("sample", bis.KIND_MISSING_SKILL_MD), kinds(bis.verify(self.root)))

    def test_missing_lock_file_is_lock_invalid(self) -> None:
        (self.root / bis.LOCK_FILE_NAME).unlink()
        self.assertEqual(kinds(bis.verify(self.root)), {(bis.LOCK_FILE_NAME, bis.KIND_LOCK_INVALID)})

    def test_lock_file_that_is_not_json_is_lock_invalid(self) -> None:
        (self.root / bis.LOCK_FILE_NAME).write_text("{not json", encoding="utf-8")
        self.assertEqual(kinds(bis.verify(self.root)), {(bis.LOCK_FILE_NAME, bis.KIND_LOCK_INVALID)})

    def test_malformed_entry_is_lock_invalid(self) -> None:
        lock = read_lock(self.root)
        lock["skills"][0]["contentHash"] = "sha256:ABC"
        write_lock(self.root, lock)
        self.assertIn(("sample", bis.KIND_LOCK_INVALID), kinds(bis.verify(self.root)))

    def test_duplicate_entry_is_lock_invalid(self) -> None:
        lock = read_lock(self.root)
        lock["skills"].append(dict(lock["skills"][0]))
        write_lock(self.root, lock)
        self.assertIn(("sample", bis.KIND_LOCK_INVALID), kinds(bis.verify(self.root)))

    def test_manifest_with_wrong_name_is_bundle_entry_invalid(self) -> None:
        write_manifest(self.root, json.dumps({"name": "other", "skills": "./"}))
        self.assertIn(
            (bis.CLAUDE_PLUGIN_MANIFEST, bis.KIND_BUNDLE_ENTRY_INVALID), kinds(bis.verify(self.root))
        )

    def test_missing_manifest_is_bundle_entry_invalid(self) -> None:
        (self.root / bis.CLAUDE_PLUGIN_MANIFEST).unlink()
        self.assertIn(
            (bis.CLAUDE_PLUGIN_MANIFEST, bis.KIND_BUNDLE_ENTRY_INVALID), kinds(bis.verify(self.root))
        )

    def test_unknown_dot_entry_is_not_checked(self) -> None:
        (self.root / ".unlisted").mkdir()
        (self.root / ".unlisted" / "SKILL.md").write_text("not a skill\n", encoding="utf-8")
        self.assertEqual(bis.verify(self.root), [])


def add_locked_skill(root: Path, slug: str) -> None:
    """Add a second skill folder with its lock entry, so a kit can be tested against an unlisted skill."""
    skill = root / slug
    skill.mkdir(parents=True, exist_ok=True)
    (skill / bis.SKILL_FILE_NAME).write_bytes(VALID_SKILL_MD)
    lock = read_lock(root)
    lock["skills"].append(
        {
            "slug": slug,
            "version": "1.0.0",
            "source": {"type": "local", "path": f"tests/{slug}"},
            "contentHash": bis.content_hash(skill),
        }
    )
    write_lock(root, lock)


class SkillKitVerifyTests(unittest.TestCase):
    """Skill Kit folder rules of ``verify``. The fixture holds one skill, ``sample``, and the required kit."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = write_bundle(Path(self._tmp.name) / "content")
        self.essential = self.root / bis.KITS_DIR_NAME / "essential"

    def kit_kinds(self) -> set[tuple[str, str]]:
        return kinds(bis.kit_findings(self.root))

    def write_kit_file(self, folder: Path, text: str) -> None:
        (folder / bis.KIT_FILE_NAME).write_text(text, encoding="utf-8")

    def test_consistent_kit_folders_pass(self) -> None:
        self.assertEqual(bis.verify(self.root), [])

    def test_no_kit_is_required(self) -> None:
        shutil.rmtree(self.essential)
        self.assertEqual(self.kit_kinds(), set())

    def test_missing_kits_folder_is_not_a_problem(self) -> None:
        shutil.rmtree(self.root / bis.KITS_DIR_NAME)
        self.assertEqual(self.kit_kinds(), set())

    def test_folder_name_must_equal_the_id(self) -> None:
        folder = write_kit(self.root, "alpha", "Alpha", ["sample"])
        self.write_kit_file(folder, json.dumps({"schemaVersion": 1, "id": "beta", "name": "Beta", "skills": ["sample"]}))
        findings = [f for f in bis.kit_findings(self.root) if f.kind == bis.KIND_KIT_FOLDER_NAME]
        self.assertEqual([f.slug for f in findings], [".kits/alpha"])
        self.assertIn("alpha", findings[0].detail)
        self.assertIn("beta", findings[0].detail)

    def test_extra_entry_in_a_kit_folder_is_reported(self) -> None:
        (self.essential / "notes.md").write_text("extra\n", encoding="utf-8")
        self.assertIn((".kits/essential", bis.KIND_KIT_ENTRY_INVALID), self.kit_kinds())

    def test_declared_icon_with_the_file_passes(self) -> None:
        write_kit_icon(self.essential)
        self.assertEqual(bis.verify(self.root), [])

    def test_declared_icon_without_the_file_is_reported(self) -> None:
        kit_file = self.essential / bis.KIT_FILE_NAME
        kit = json.loads(kit_file.read_text(encoding="utf-8"))
        kit["icon"] = bis.KIT_ICON_FILE_NAME
        kit_file.write_text(json.dumps(kit), encoding="utf-8")
        self.assertIn((".kits/essential", bis.KIND_KIT_ICON_MISSING), self.kit_kinds())

    def test_icon_file_without_a_declaration_is_an_unexpected_entry(self) -> None:
        write_kit_icon(self.essential, declare=False)
        self.assertIn((".kits/essential", bis.KIND_KIT_ENTRY_INVALID), self.kit_kinds())

    def test_icon_with_another_name_is_reported(self) -> None:
        kit_file = self.essential / bis.KIT_FILE_NAME
        kit = json.loads(kit_file.read_text(encoding="utf-8"))
        kit["icon"] = "logo.png"
        kit_file.write_text(json.dumps(kit), encoding="utf-8")
        self.assertIn((".kits/essential", bis.KIND_KIT_ICON_INVALID), self.kit_kinds())

    def test_icon_that_is_not_an_avif_is_reported(self) -> None:
        write_kit_icon(self.essential, b"\x89PNG\r\n\x1a\n")
        self.assertIn((".kits/essential", bis.KIND_KIT_ICON_INVALID), self.kit_kinds())

    def test_icon_of_the_wrong_size_is_reported(self) -> None:
        write_kit_icon(self.essential, fake_avif(128, 128))
        self.assertIn((".kits/essential", bis.KIND_KIT_ICON_INVALID), self.kit_kinds())

    def test_icon_over_the_weight_limit_is_reported(self) -> None:
        write_kit_icon(self.essential, fake_avif(padding=bis.KIT_ICON_MAX_BYTES))
        self.assertIn((".kits/essential", bis.KIND_KIT_ICON_INVALID), self.kit_kinds())

    def test_non_folder_entry_in_kits_is_reported(self) -> None:
        (self.root / bis.KITS_DIR_NAME / "readme.md").write_text("not a kit\n", encoding="utf-8")
        self.assertIn((".kits/readme.md", bis.KIND_KIT_ENTRY_INVALID), self.kit_kinds())

    def test_missing_kit_file_is_reported(self) -> None:
        (self.essential / bis.KIT_FILE_NAME).unlink()
        self.assertIn((".kits/essential", bis.KIND_KIT_FILE_MISSING), self.kit_kinds())

    def test_kit_file_that_is_not_json_is_reported(self) -> None:
        self.write_kit_file(self.essential, "{")
        self.assertIn((".kits/essential", bis.KIND_KIT_FILE_INVALID), self.kit_kinds())

    def test_unsupported_schema_version_is_reported(self) -> None:
        self.write_kit_file(self.essential, json.dumps({"schemaVersion": 2, "id": "essential", "name": "E", "skills": ["sample"]}))
        self.assertIn((".kits/essential", bis.KIND_KIT_FILE_INVALID), self.kit_kinds())

    def test_boolean_schema_version_is_not_version_one(self) -> None:
        self.write_kit_file(self.essential, json.dumps({"schemaVersion": True, "id": "essential", "name": "E", "skills": ["sample"]}))
        self.assertIn((".kits/essential", bis.KIND_KIT_FILE_INVALID), self.kit_kinds())

    def test_invalid_id_is_reported(self) -> None:
        write_kit(self.root, "Bad_Id", "Bad", ["sample"])
        self.assertIn((".kits/Bad_Id", bis.KIND_KIT_ID_INVALID), self.kit_kinds())

    def test_id_longer_than_64_characters_is_reported(self) -> None:
        long_id = "a" * 65
        write_kit(self.root, long_id, "Long", ["sample"])
        self.assertIn((f".kits/{long_id}", bis.KIND_KIT_ID_INVALID), self.kit_kinds())

    def test_reserved_id_default_is_reported(self) -> None:
        write_kit(self.root, "default", "Default", ["sample"])
        self.assertIn((".kits/default", bis.KIND_KIT_ID_RESERVED), self.kit_kinds())

    def test_duplicate_id_is_reported(self) -> None:
        write_kit(self.root, "beta", "Beta", ["sample"])
        alpha = write_kit(self.root, "alpha", "Alpha", ["sample"])
        self.write_kit_file(alpha, json.dumps({"schemaVersion": 1, "id": "beta", "name": "Alpha", "skills": ["sample"]}))
        findings = [f for f in bis.kit_findings(self.root) if f.kind == bis.KIND_KIT_ID_DUPLICATE]
        self.assertEqual(len(findings), 1)
        self.assertIn("beta", findings[0].detail)

    def test_empty_name_is_reported(self) -> None:
        write_kit(self.root, "front-end", "   ", ["sample"])
        self.assertIn((".kits/front-end", bis.KIND_KIT_NAME_EMPTY), self.kit_kinds())

    def test_duplicate_member_slug_is_reported(self) -> None:
        self.write_kit_file(self.essential, json.dumps({"schemaVersion": 1, "id": "essential", "name": "Essential", "skills": ["sample", "sample"]}))
        findings = [f for f in bis.kit_findings(self.root) if f.kind == bis.KIND_KIT_MEMBER_DUPLICATE]
        self.assertEqual(len(findings), 1)
        self.assertIn("essential", findings[0].detail)
        self.assertIn("sample", findings[0].detail)

    def test_member_without_skill_folder_names_kit_and_slug(self) -> None:
        self.write_kit_file(self.essential, json.dumps({"schemaVersion": 1, "id": "essential", "name": "Essential", "skills": ["sample", "ghost"]}))
        findings = [f for f in bis.kit_findings(self.root) if f.kind == bis.KIND_KIT_MEMBER_MISSING]
        self.assertEqual([f.slug for f in findings], [".kits/essential"])
        self.assertIn("essential", findings[0].detail)
        self.assertIn("ghost", findings[0].detail)

    def test_skill_listed_by_no_kit_passes(self) -> None:
        add_locked_skill(self.root, "extra")
        self.assertEqual(bis.verify(self.root), [])

    def test_skill_listed_by_two_kits_passes(self) -> None:
        write_kit(self.root, "second", "Second", ["sample"])
        self.assertEqual(bis.verify(self.root), [])

    def test_second_kit_folder_passes_without_script_change(self) -> None:
        write_kit(self.root, "front-end", "Front-end Kit", ["sample"])
        self.assertEqual(bis.verify(self.root), [])

    def test_broken_kit_folder_is_not_changed_by_verify(self) -> None:
        write_kit(self.root, "default", "Default", ["ghost"])
        before = snapshot(self.root)
        bis.verify(self.root)
        self.assertEqual(snapshot(self.root), before)

    def test_verify_command_names_the_kit_folder(self) -> None:
        self.write_kit_file(self.essential, json.dumps({"schemaVersion": 1, "id": "essential", "name": "E", "skills": ["ghost"]}))
        errors = io.StringIO()
        with contextlib.redirect_stderr(errors):
            status = bis.main(["verify", "--content", str(self.root)])
        self.assertEqual(status, 1)
        self.assertIn(f".kits/essential: {bis.KIND_KIT_MEMBER_MISSING}", errors.getvalue())
        self.assertIn("ghost", errors.getvalue())


def write_pinned_folder(root: Path) -> Path:
    """Write the folder whose bytes ``PINNED_FIXTURE_HASH`` describes, and return the folder."""
    skill = root / "sample"
    (skill / "reference").mkdir(parents=True, exist_ok=True)
    (skill / bis.SKILL_FILE_NAME).write_bytes(PINNED_SKILL_MD)
    (skill / "reference" / "notes.md").write_bytes(FIXTURE_NOTES)
    return skill


class SkillIconVerifyTests(unittest.TestCase):
    """The per-skill pictures under ``.icons/<slug>.avif``, which sit beside the skill folders and outside their hash."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = write_bundle(Path(self._tmp.name) / "content")
        self.icons = self.root / bis.SKILL_ICONS_DIR_NAME

    def write_icon(self, name: str, data: bytes | None = None) -> Path:
        self.icons.mkdir(exist_ok=True)
        path = self.icons / name
        path.write_bytes(fake_avif() if data is None else data)
        return path

    def icon_kinds(self) -> set[tuple[str, str]]:
        return kinds(bis.skill_icon_findings(self.root))

    def test_no_icon_is_required(self) -> None:
        self.assertEqual(bis.skill_icon_findings(self.root), [])
        self.assertEqual(bis.verify(self.root), [])

    def test_icon_of_an_existing_skill_passes_and_does_not_touch_the_skill_hash(self) -> None:
        before = bis.content_hash(self.root / "sample")
        self.write_icon("sample.avif")
        self.assertEqual(bis.verify(self.root), [])
        self.assertEqual(bis.content_hash(self.root / "sample"), before)

    def test_icons_folder_is_never_a_skill(self) -> None:
        self.write_icon("sample.avif")
        self.assertNotIn(bis.SKILL_ICONS_DIR_NAME, bis._folder_slugs(self.root))

    def test_icon_without_a_skill_folder_is_an_orphan(self) -> None:
        self.write_icon("ghost.avif")
        self.assertEqual(self.icon_kinds(), {(".icons/ghost.avif", bis.KIND_SKILL_ICON_ORPHAN)})

    def test_entry_that_is_not_an_avif_file_name_is_reported(self) -> None:
        self.write_icon("sample.png")
        self.assertEqual(self.icon_kinds(), {(".icons/sample.png", bis.KIND_SKILL_ICON_INVALID)})

    def test_subfolder_is_reported(self) -> None:
        (self.icons).mkdir()
        (self.icons / "sample.avif").mkdir()
        self.assertEqual(self.icon_kinds(), {(".icons/sample.avif", bis.KIND_SKILL_ICON_INVALID)})

    def test_file_that_is_not_an_avif_is_reported(self) -> None:
        self.write_icon("sample.avif", b"\x89PNG\r\n\x1a\n")
        self.assertEqual(self.icon_kinds(), {(".icons/sample.avif", bis.KIND_SKILL_ICON_INVALID)})

    def test_icon_of_the_wrong_size_is_reported(self) -> None:
        self.write_icon("sample.avif", fake_avif(128, 128))
        findings = bis.skill_icon_findings(self.root)
        self.assertEqual([finding.kind for finding in findings], [bis.KIND_SKILL_ICON_INVALID])
        self.assertIn("128x128", findings[0].detail)

    def test_icon_over_the_weight_limit_is_reported(self) -> None:
        self.write_icon("sample.avif", fake_avif(padding=bis.SKILL_ICON_MAX_BYTES))
        self.assertEqual(self.icon_kinds(), {(".icons/sample.avif", bis.KIND_SKILL_ICON_INVALID)})

    def test_icons_that_is_a_file_is_reported(self) -> None:
        self.icons.write_text("not a folder\n", encoding="utf-8")
        self.assertEqual(self.icon_kinds(), {(".icons", bis.KIND_SKILL_ICON_INVALID)})

    def test_verify_includes_the_icon_findings(self) -> None:
        self.write_icon("ghost.avif")
        self.assertIn((".icons/ghost.avif", bis.KIND_SKILL_ICON_ORPHAN), kinds(bis.verify(self.root)))


class IgnoredEntriesTests(unittest.TestCase):
    def test_python_caches_are_not_part_of_a_skill(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp) / "sample"
            (skill / "scripts" / "__pycache__").mkdir(parents=True)
            (skill / bis.SKILL_FILE_NAME).write_bytes(PINNED_SKILL_MD)
            before = bis.content_hash(skill)
            (skill / "scripts" / "__pycache__" / "tool.cpython-312.pyc").write_bytes(b"cache")
            (skill / "scripts" / "old.pyc").write_bytes(b"cache")
            self.assertEqual(bis.content_hash(skill), before)
            self.assertEqual(list(bis._files_of(skill)), [bis.SKILL_FILE_NAME])


class HashTests(unittest.TestCase):
    def test_fixture_hash_is_pinned(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skill = write_pinned_folder(Path(tmp) / "content")
            self.assertEqual(bis.content_hash(skill), PINNED_FIXTURE_HASH)

    def test_hash_command_prints_the_content_hash(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = write_bundle(Path(tmp) / "content")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                status = bis.main(["hash", "sample", "--content", str(root)])
            self.assertEqual(status, 0)
            self.assertEqual(output.getvalue().strip(), bis.content_hash(root / "sample"))

    def test_hash_command_rejects_unknown_slug(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = write_bundle(Path(tmp) / "content")
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(bis.main(["hash", "nope", "--content", str(root)]), 2)


class CommandTests(unittest.TestCase):
    def test_verify_command_exits_one_and_names_the_slug(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = write_bundle(Path(tmp) / "content")
            (root / "sample" / "reference" / "notes.md").write_bytes(b"changed\n")
            errors = io.StringIO()
            with contextlib.redirect_stderr(errors):
                status = bis.main(["verify", "--content", str(root)])
            self.assertEqual(status, 1)
            self.assertIn(f"sample: {bis.KIND_HASH_DRIFT}", errors.getvalue())

    @needs_build_tools
    def test_verify_command_exits_zero_on_consistent_folder(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = write_bundle(Path(tmp) / "content")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(bis.main(["verify", "--content", str(root)]), 0)

    def test_missing_folder_exits_two(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(bis.main(["verify", "--content", str(Path(tmp) / "absent")]), 2)


class ReleaseAuditTests(unittest.TestCase):
    """``verify`` and ``audit`` run the Build Tools release package audit on the files that would ship."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = write_bundle(Path(tmp.name) / "content")

    def run_main(self, *argv: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            status = bis.main([*argv, "--content", str(self.root)])
        return status, out.getvalue(), err.getvalue()

    def plant_credential(self) -> None:
        (self.root / "sample" / "reference" / "notes.md").write_bytes(b"password: hunter2hunter2\n")
        (self.root / "built-in-skills.lock.json").write_text(
            json.dumps({"schemaVersion": 1, "skills": [{
                "slug": "sample", "version": "1.0.0", "source": {"type": "local", "path": "tests/sample"},
                "contentHash": bis.content_hash(self.root / "sample"),
            }]}),
            encoding="utf-8",
        )

    @needs_build_tools
    def test_clean_bundle_passes_verify_and_audit(self) -> None:
        for command in ("verify", "audit"):
            with self.subTest(command=command):
                status, out, _err = self.run_main(command)
                self.assertEqual(status, 0)
                self.assertIn("release package audit", out)

    @needs_build_tools
    def test_credential_fails_verify_and_audit_with_the_package_rule_id(self) -> None:
        self.plant_credential()
        for command in ("verify", "audit"):
            with self.subTest(command=command):
                status, _out, err = self.run_main(command)
                self.assertEqual(status, 1)
                self.assertIn("lib/Resources/BuiltInSkills/sample/reference/notes.md: content.credential-key", err)
                self.assertNotIn("hunter2", err)

    @needs_build_tools
    def test_unshipped_entries_are_not_audited(self) -> None:
        (self.root / ".gitattributes").write_text("password: hunter2hunter2\n", encoding="utf-8")
        self.assertEqual(self.run_main("audit")[0], 0)

    @needs_build_tools
    def test_audit_findings_name_the_entry_and_rule(self) -> None:
        self.plant_credential()
        self.assertEqual(
            [(item.slug, item.kind) for item in bis.audit_findings(self.root, BUILD_TOOLS)],
            [("lib/Resources/BuiltInSkills/sample/reference/notes.md", "content.credential-key")],
        )

    def test_missing_build_tools_is_an_error_not_a_pass(self) -> None:
        for command in ("verify", "audit"):
            with self.subTest(command=command):
                status, out, err = self.run_main(command, "--hagibuild", str(self.root / "absent"))
                self.assertEqual(status, 2)
                self.assertIn("could not run", err)
                self.assertNotIn("passed", out)

    def test_ordinary_findings_still_exit_one_when_build_tools_are_missing(self) -> None:
        (self.root / "sample" / "reference" / "notes.md").write_bytes(b"changed\n")
        status, _out, err = self.run_main("verify", "--hagibuild", str(self.root / "absent"))
        self.assertEqual(status, 1)
        self.assertIn(f"sample: {bis.KIND_HASH_DRIFT}", err)


class SyncHagiTests(unittest.TestCase):
    """``sync-hagi`` copies skills/hagi from a committed CLI ref and refreshes only the hagi lock entry."""

    HAGI_MD = b"---\nname: hagi\ndescription: Hagi CLI skill.\n---\nbody\n"

    def git(self, repo: Path, *args: str) -> str:
        return subprocess.run(
            ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
            check=True, capture_output=True, text=True,
        ).stdout.strip()

    def make_cli(self, tmp: Path) -> Path:
        cli = tmp / "cli"
        (cli / "skills" / "hagi" / "references").mkdir(parents=True)
        (cli / "skills" / "hagi" / "SKILL.md").write_bytes(self.HAGI_MD)
        (cli / "skills" / "hagi" / "references" / "a.md").write_bytes(b"a\r\n")
        self.git(cli, "init", "-q")
        self.git(cli, "add", ".")
        self.git(cli, "commit", "-q", "-m", "init")
        return cli

    def make_content(self, tmp: Path) -> Path:
        root = write_bundle(tmp / "content", "hagi")
        lock = read_lock(root)
        lock["skills"].append({"slug": "other", "version": "1", "source": {"type": "local", "path": "x"}, "contentHash": "sha256:" + "0" * 64})
        write_lock(root, lock)
        return root

    @needs_build_tools
    def test_copies_committed_bytes_and_refreshes_lock_entry(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_name:
            tmp = Path(tmp_name)
            cli, root = self.make_cli(tmp), self.make_content(tmp)
            # An uncommitted edit must not reach the copy.
            (cli / "skills" / "hagi" / "SKILL.md").write_bytes(b"uncommitted\n")
            head = self.git(cli, "rev-parse", "HEAD")
            self.assertEqual(bis.sync_hagi(cli, "HEAD", root), head)
            self.assertEqual((root / "hagi" / "SKILL.md").read_bytes(), self.HAGI_MD)
            self.assertEqual((root / "hagi" / "references" / "a.md").read_bytes(), b"a\r\n")
            entries = {entry["slug"]: entry for entry in read_lock(root)["skills"]}
            self.assertEqual(entries["hagi"]["source"], {"type": "github", "repository": "HagiCode-org/cli", "ref": head, "path": "skills/hagi"})
            self.assertEqual(entries["hagi"]["contentHash"], bis.content_hash(root / "hagi"))
            self.assertEqual(entries["other"]["contentHash"], "sha256:" + "0" * 64)

    @needs_build_tools
    def test_credential_in_the_committed_copy_is_refused_before_anything_is_written(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_name:
            tmp = Path(tmp_name)
            cli, root = self.make_cli(tmp), self.make_content(tmp)
            (cli / "skills" / "hagi" / "references" / "a.md").write_bytes(b"password: hunter2hunter2\n")
            self.git(cli, "add", ".")
            self.git(cli, "commit", "-q", "-m", "leak")
            before = snapshot(root)
            with self.assertRaises(ValueError) as ctx:
                bis.sync_hagi(cli, "HEAD", root)
            self.assertIn("lib/Resources/BuiltInSkills/hagi/references/a.md [content.credential-key]", str(ctx.exception))
            self.assertNotIn("hunter2", str(ctx.exception))
            self.assertEqual(snapshot(root), before)

    def test_missing_build_tools_stops_sync_before_anything_is_written(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_name:
            tmp = Path(tmp_name)
            cli, root = self.make_cli(tmp), self.make_content(tmp)
            before = snapshot(root)
            with self.assertRaises(bis.BuildToolsUnavailable):
                bis.sync_hagi(cli, "HEAD", root, hagibuild=tmp / "absent")
            self.assertEqual(snapshot(root), before)

    @needs_build_tools
    def test_removes_files_deleted_upstream_and_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_name:
            tmp = Path(tmp_name)
            cli, root = self.make_cli(tmp), self.make_content(tmp)
            (root / "hagi" / "stale.md").write_bytes(b"stale\n")
            bis.sync_hagi(cli, "HEAD", root)
            self.assertFalse((root / "hagi" / "stale.md").exists())
            before = snapshot(root)
            bis.sync_hagi(cli, "HEAD", root)
            self.assertEqual(snapshot(root).keys(), before.keys())
            self.assertEqual({k: v[0] for k, v in snapshot(root).items()}, {k: v[0] for k, v in before.items()})

    def test_command_reports_unknown_ref_and_leaves_folder_alone(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_name, contextlib.redirect_stderr(io.StringIO()):
            tmp = Path(tmp_name)
            cli, root = self.make_cli(tmp), self.make_content(tmp)
            before = snapshot(root)
            self.assertEqual(bis.main(["sync-hagi", "--cli", str(cli), "--ref", "nope", "--content", str(root)]), 2)
            self.assertEqual(snapshot(root), before)


class FrontMatterTests(unittest.TestCase):
    def test_shared_fixture_verdicts(self) -> None:
        for label, text, expected in FRONT_MATTER_FIXTURES:
            with self.subTest(label):
                self.assertEqual(bis.front_matter_problems(text), expected)

    def test_verify_reports_each_bad_fixture_under_its_slug(self) -> None:
        for label, text, expected in FRONT_MATTER_FIXTURES:
            with self.subTest(label), tempfile.TemporaryDirectory() as tmp:
                root = write_bundle(Path(tmp) / "content")
                (root / "sample" / bis.SKILL_FILE_NAME).write_bytes(text.encode("utf-8"))
                # The lock hash is stale for the rewritten file, so only the front matter findings are compared.
                found = [f for f in bis.verify(root) if f.kind == bis.KIND_INVALID_FRONT_MATTER]
                if expected:
                    self.assertEqual(found, [bis.Finding("sample", bis.KIND_INVALID_FRONT_MATTER, "; ".join(expected))])
                else:
                    self.assertEqual(found, [])

    def test_non_utf8_skill_md_is_invalid_front_matter(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = write_bundle(Path(tmp) / "content")
            (root / "sample" / bis.SKILL_FILE_NAME).write_bytes(b"\xff\xfe---\n")
            found = [f for f in bis.verify(root) if f.kind == bis.KIND_INVALID_FRONT_MATTER]
            self.assertEqual(found, [bis.Finding("sample", bis.KIND_INVALID_FRONT_MATTER, "front matter block unreadable (not UTF-8)")])

    def test_verify_command_names_the_slug_and_missing_key(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = write_bundle(Path(tmp) / "content")
            (root / "sample" / bis.SKILL_FILE_NAME).write_bytes(b"---\nname: sample\n---\nbody\n")
            errors = io.StringIO()
            with contextlib.redirect_stderr(errors):
                status = bis.main(["verify", "--content", str(root)])
            self.assertEqual(status, 1)
            self.assertIn(f"sample: {bis.KIND_INVALID_FRONT_MATTER} (missing description)", errors.getvalue())


class ImpeccablePreviewTests(unittest.TestCase):
    # The fourteen command references wired to the preview gate (see content/impeccable/LOCAL-PATCHES.md).
    GATED_COMMANDS = [
        "extract", "document", "optimize", "audit", "critique",
        "overdrive", "bolder", "quieter", "colorize", "animate", "delight", "typeset", "layout", "distill",
    ]
    UNGATED_COMMANDS = ["harden", "polish", "adapt", "clarify", "onboard", "shape", "init", "live", "generate", "visualize"]

    def setUp(self) -> None:
        self.reference = REPO / "content" / "impeccable" / "reference"

    def test_shared_reference_and_disclosure_exist(self) -> None:
        self.assertTrue((self.reference / "data-preview.md").is_file(), "missing reference/data-preview.md")
        self.assertTrue((REPO / "content" / "impeccable" / "LOCAL-PATCHES.md").is_file(), "missing LOCAL-PATCHES.md")

    def test_each_gated_command_links_to_the_shared_reference(self) -> None:
        for command in self.GATED_COMMANDS:
            text = (self.reference / f"{command}.md").read_text(encoding="utf-8")
            self.assertIn("(data-preview.md)", text, f"{command}.md does not link to data-preview.md")

    def test_ungated_commands_do_not_link_to_the_preview(self) -> None:
        for command in self.UNGATED_COMMANDS:
            text = (self.reference / f"{command}.md").read_text(encoding="utf-8")
            self.assertNotIn("data-preview.md", text, f"{command}.md links to data-preview.md but is not gated")

    def test_preview_rule_says_what_the_svg_shows(self) -> None:
        text = (self.reference / "data-preview.md").read_text(encoding="utf-8")
        self.assertIn("## What the SVG shows", text)
        self.assertIn("A gate yields one SVG", text)

    def test_retired_per_level_wording_is_gone(self) -> None:
        for command in ("quieter", "overdrive"):
            text = (self.reference / f"{command}.md").read_text(encoding="utf-8")
            self.assertNotIn("paired bars", text, f"{command}.md still draws paired bars per level")
            self.assertNotIn("four assessed bars", text, f"{command}.md still draws four bars per direction")


class UpstreamTests(unittest.TestCase):
    """check-upstream, update and capture-patches against local git repositories (no network)."""

    SKILL_V1 = "---\nname: demo\ndescription: Demo skill.\nmetadata:\n  version: 1.0.0\n---\nUse the helper skill.\nline two\n"
    SKILL_V2 = "---\nname: demo\ndescription: Demo skill.\nmetadata:\n  version: 1.1.0\n---\nUse the helper skill.\nline two\nline three\n"

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.upstream = self.tmp / "remotes" / "acme" / "skills.git"
        self.upstream.mkdir(parents=True)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "t")
        self.v1 = self.commit({"skills/demo/SKILL.md": self.SKILL_V1, "skills/demo/CREATION-LOG.md": "log\n", "README.md": "r1\n"})
        patch_env = {bis.GIT_BASE_ENV: (self.tmp / "remotes").as_uri() + "/"}
        previous = os.environ.get(bis.GIT_BASE_ENV)
        os.environ.update(patch_env)
        self.addCleanup(lambda: os.environ.__setitem__(bis.GIT_BASE_ENV, previous) if previous else os.environ.pop(bis.GIT_BASE_ENV, None))
        self.root = self.tmp / "content"
        self.patches = self.tmp / "patches"
        self.root.mkdir()
        # The local copy: upstream v1 minus CREATION-LOG.md, one edited line, one added file.
        folder = self.root / "demo"
        folder.mkdir()
        (folder / "SKILL.md").write_text(self.SKILL_V1.replace("the helper skill", "helper"), encoding="utf-8")
        (folder / "LICENSE-NOTICE.md").write_text("license\n", encoding="utf-8")
        write_lock(self.root, {"schemaVersion": 1, "skills": [{
            "slug": "demo", "version": "1.0.0",
            "source": {"type": "github", "repository": "acme/skills", "ref": self.v1, "path": "skills/demo"},
            "contentHash": bis.content_hash(folder),
        }]})

    def git(self, *args: str) -> str:
        return subprocess.run(["git", *args], cwd=self.upstream, check=True, capture_output=True, text=True).stdout.strip()

    def commit(self, files: dict[str, str | None]) -> str:
        for name, text in files.items():
            path = self.upstream / name
            if text is None:
                path.unlink()
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "c")
        return self.git("rev-parse", "HEAD")

    def capture(self) -> str:
        return bis.capture_patches(self.root, "demo", self.patches)

    def test_check_upstream_ignores_commits_outside_the_skill_path(self) -> None:
        self.commit({"README.md": "r2\n"})
        [row] = bis.check_upstream(self.root)
        self.assertEqual((row.state, row.slug), (bis.STATE_UP_TO_DATE, "demo"))

    def test_check_upstream_reports_a_changed_skill_path(self) -> None:
        latest = self.commit({"skills/demo/SKILL.md": self.SKILL_V2})
        [row] = bis.check_upstream(self.root)
        self.assertEqual((row.state, row.latest), (bis.STATE_BEHIND, latest))

    def test_check_upstream_reports_a_removed_path(self) -> None:
        self.commit({"skills/demo/SKILL.md": None, "skills/demo/CREATION-LOG.md": None})
        [row] = bis.check_upstream(self.root)
        self.assertEqual(row.state, bis.STATE_REMOVED)

    def test_check_upstream_reports_an_unreachable_repository_as_an_error(self) -> None:
        lock = read_lock(self.root)
        lock["skills"][0]["source"]["repository"] = "acme/missing"
        write_lock(self.root, lock)
        [row] = bis.check_upstream(self.root)
        self.assertEqual(row.state, bis.STATE_ERROR)

    def test_check_upstream_skips_hagi_unless_it_is_named(self) -> None:
        lock = read_lock(self.root)
        lock["skills"][0]["slug"] = "hagi"
        write_lock(self.root, lock)
        self.assertEqual(bis.check_upstream(self.root), [])
        self.assertEqual([row.slug for row in bis.check_upstream(self.root, ["hagi"])], ["hagi"])

    @needs_build_tools
    def test_capture_writes_the_layout_and_replays_to_the_locked_hash(self) -> None:
        self.capture()
        target = self.patches / "demo"
        self.assertEqual((target / bis.PATCH_EXCLUDE_FILE).read_text(encoding="utf-8"), "CREATION-LOG.md\n")
        self.assertIn("-Use the helper skill.", (target / bis.PATCH_DIFF_FILE).read_text(encoding="utf-8"))
        self.assertEqual((target / bis.PATCH_OVERLAY_DIR / "LICENSE-NOTICE.md").read_text(encoding="utf-8"), "license\n")
        result = bis.update_skill(self.root, "demo", self.v1, self.patches, dry_run=True)
        self.assertEqual(result.new_hash, result.old_hash)
        self.assertEqual(result.changes, [])

    def test_capture_of_an_unchanged_copy_leaves_no_patch_folder(self) -> None:
        shutil.rmtree(self.root / "demo")
        shutil.copytree(self.upstream / "skills" / "demo", self.root / "demo")
        lock = read_lock(self.root)
        lock["skills"][0]["contentHash"] = bis.content_hash(self.root / "demo")
        write_lock(self.root, lock)
        self.assertIn("no local changes", self.capture())
        self.assertFalse((self.patches / "demo").exists())

    @needs_build_tools
    def test_capture_falls_back_to_overlay_when_a_diff_cannot_replay(self) -> None:
        (self.root / "demo" / "SKILL.md").write_bytes(self.SKILL_V1.replace("\n", "\r\n").encode())
        lock = read_lock(self.root)
        lock["skills"][0]["contentHash"] = bis.content_hash(self.root / "demo")
        write_lock(self.root, lock)
        self.capture()
        result = bis.update_skill(self.root, "demo", self.v1, self.patches, dry_run=True)
        self.assertEqual(result.new_hash, result.old_hash)

    @needs_build_tools
    def test_update_replays_the_patches_on_a_newer_upstream(self) -> None:
        self.capture()
        latest = self.commit({"skills/demo/SKILL.md": self.SKILL_V2, "skills/demo/extra.md": "new\n"})
        result = bis.update_skill(self.root, "demo", None, self.patches)
        self.assertEqual(result.new_ref, latest)
        folder = self.root / "demo"
        self.assertFalse((folder / "CREATION-LOG.md").exists())
        self.assertTrue((folder / "extra.md").is_file())
        self.assertTrue((folder / "LICENSE-NOTICE.md").is_file())
        text = (folder / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Use helper.", text)
        self.assertIn("line three", text)
        entry = read_lock(self.root)["skills"][0]
        self.assertEqual((entry["source"]["ref"], entry["version"], entry["contentHash"]), (latest, "1.1.0", bis.content_hash(folder)))
        self.assertEqual([f for f in bis.verify(self.root) if f.slug == "demo"], [])

    @needs_build_tools
    def test_update_takes_the_version_from_the_repository_plugin_manifest(self) -> None:
        lock = read_lock(self.root)
        lock["skills"][0]["version"] = "5.3.3"
        write_lock(self.root, lock)
        self.capture()
        self.commit({
            "skills/demo/SKILL.md": self.SKILL_V2.replace("version: 1.1.0", "x: y"),
            ".claude-plugin/plugin.json": '{"version": "5.4.0"}\n',
        })
        result = bis.update_skill(self.root, "demo", None, self.patches)
        self.assertIn("version 5.3.3 -> 5.4.0 (from .claude-plugin/plugin.json)", result.notes)
        self.assertEqual(read_lock(self.root)["skills"][0]["version"], "5.4.0")

    @needs_build_tools
    def test_update_moves_a_commit_versioned_skill_to_the_new_short_commit(self) -> None:
        lock = read_lock(self.root)
        lock["skills"][0]["version"] = self.v1[:7]
        write_lock(self.root, lock)
        self.capture()
        latest = self.commit({"skills/demo/SKILL.md": self.SKILL_V2.replace("version: 1.1.0", "x: y"), ".claude-plugin/plugin.json": '{"version": "9.9.9"}\n'})
        bis.update_skill(self.root, "demo", None, self.patches)
        self.assertEqual(read_lock(self.root)["skills"][0]["version"], latest[:7])

    @needs_build_tools
    def test_capture_records_a_crlf_conversion_and_update_replays_it(self) -> None:
        self.commit({"skills/demo/run.cmd": "@echo off\necho one\n"})
        v2 = self.git("rev-parse", "HEAD")
        folder = self.root / "demo"
        (folder / "run.cmd").write_bytes(b"@echo off\r\necho one\r\n")
        lock = read_lock(self.root)
        lock["skills"][0]["source"]["ref"] = v2
        lock["skills"][0]["contentHash"] = bis.content_hash(folder)
        write_lock(self.root, lock)
        self.capture()
        target = self.patches / "demo"
        self.assertEqual((target / bis.PATCH_CRLF_FILE).read_text(encoding="utf-8"), "run.cmd\n")
        self.assertFalse((target / bis.PATCH_OVERLAY_DIR / "run.cmd").exists())
        self.commit({"skills/demo/run.cmd": "@echo off\necho two\n"})
        bis.update_skill(self.root, "demo", None, self.patches)
        self.assertEqual((folder / "run.cmd").read_bytes(), b"@echo off\r\necho two\r\n")

    @needs_build_tools
    def test_update_dry_run_writes_nothing(self) -> None:
        self.capture()
        self.commit({"skills/demo/SKILL.md": self.SKILL_V2})
        before = snapshot(self.root)
        result = bis.update_skill(self.root, "demo", None, self.patches, dry_run=True)
        self.assertNotEqual(result.new_hash, result.old_hash)
        self.assertEqual(result.changes, ["M SKILL.md"])
        self.assertEqual(snapshot(self.root), before)

    def test_update_that_cannot_apply_its_patch_changes_nothing(self) -> None:
        self.capture()
        self.commit({"skills/demo/SKILL.md": self.SKILL_V2.replace("Use the helper skill.", "Rewritten line.")})
        before = snapshot(self.root)
        with self.assertRaisesRegex(ValueError, "no longer applies"):
            bis.update_skill(self.root, "demo", None, self.patches)
        self.assertEqual(snapshot(self.root), before)

    @needs_build_tools
    def test_update_refuses_a_skill_that_breaks_the_front_matter_rule(self) -> None:
        self.commit({"skills/demo/SKILL.md": "---\nname: demo\n---\nbody\n"})
        before = snapshot(self.root)
        with self.assertRaisesRegex(ValueError, "front matter"):
            bis.update_skill(self.root, "demo", None, self.patches, use_patches=False)
        self.assertEqual(snapshot(self.root), before)
        bis.update_skill(self.root, "demo", None, self.patches, use_patches=False, force=True)

    @needs_build_tools
    def test_update_refuses_a_credential_in_upstream_even_with_force(self) -> None:
        self.commit({"skills/demo/references/setup.md": "password: hunter2hunter2\n"})
        before = snapshot(self.root)
        for dry_run in (True, False):
            with self.subTest(dry_run=dry_run):
                with self.assertRaises(ValueError) as ctx:
                    bis.update_skill(self.root, "demo", None, self.patches, dry_run=dry_run, use_patches=False, force=True)
                self.assertIn("lib/Resources/BuiltInSkills/demo/references/setup.md [content.credential-key]", str(ctx.exception))
                self.assertNotIn("hunter2", str(ctx.exception))
                self.assertEqual(snapshot(self.root), before)

    def test_missing_build_tools_stops_update_before_anything_is_written(self) -> None:
        self.commit({"skills/demo/SKILL.md": self.SKILL_V2})
        before = snapshot(self.root)
        with self.assertRaises(bis.BuildToolsUnavailable):
            bis.update_skill(self.root, "demo", None, self.patches, use_patches=False, hagibuild=self.tmp / "absent")
        self.assertEqual(snapshot(self.root), before)

    def test_update_refuses_own_skills_and_hagi(self) -> None:
        lock = read_lock(self.root)
        lock["skills"][0]["source"] = {"type": "local", "path": "content/demo"}
        write_lock(self.root, lock)
        with self.assertRaisesRegex(ValueError, "own skill"):
            bis.update_skill(self.root, "demo", None, self.patches)
        lock["skills"][0]["slug"] = "hagi"
        lock["skills"][0]["source"] = {"type": "github", "repository": "acme/skills", "ref": self.v1, "path": "skills/demo"}
        write_lock(self.root, lock)
        with self.assertRaisesRegex(ValueError, "sync-hagi"):
            bis.update_skill(self.root, "hagi", None, self.patches)

    def test_patches_cannot_reach_outside_the_skill_folder(self) -> None:
        target = self.patches / "demo"
        target.mkdir(parents=True)
        (target / bis.PATCH_EXCLUDE_FILE).write_text("../../escape\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "outside"):
            bis.update_skill(self.root, "demo", self.v1, self.patches, dry_run=True)


class RealContentTests(unittest.TestCase):
    def test_real_content_verifies(self) -> None:
        content = REPO / "content"
        self.assertTrue(content.is_dir(), f"missing {content}")
        self.assertEqual(bis.verify(content), [])

    def test_real_kits_are_the_shipped_set(self) -> None:
        content = REPO / "content"
        kit_folders = sorted(path.name for path in (content / bis.KITS_DIR_NAME).iterdir() if path.is_dir())
        self.assertEqual(kit_folders, ["agent-builder", "automation", "backend-design", "cpp", "dart", "design-languages", "designer", "devops", "documents", "dotnet", "elixir", "frontend", "game-design", "game-modding", "go", "godot", "hagicode-extend", "java", "kotlin", "localization", "lua", "marketing", "mobile", "php", "planning-directions", "presentation", "product-management", "python", "r", "research", "ruby", "rust", "scala", "security", "shader-gpu", "solidity", "spreadsheet", "sql", "swift", "testing-qa", "typescript", "unity", "video-motion", "writer", "zig"])
        extend = json.loads((content / bis.KITS_DIR_NAME / "hagicode-extend" / bis.KIT_FILE_NAME).read_text(encoding="utf-8"))
        self.assertEqual(extend["id"], "hagicode-extend")
        self.assertEqual(extend["name"], "HagiCode Extend")
        self.assertEqual(extend["skills"], ["repo-workflow"])
        self.assertIn("hagi:repo-workflow", extend["directive"])
        self.assertTrue(extend["directive"].startswith("<repository_workflow>"))
        self.assertTrue(extend["directive"].endswith("</repository_workflow>"))
        kit = json.loads((content / bis.KITS_DIR_NAME / "designer" / bis.KIT_FILE_NAME).read_text(encoding="utf-8"))
        self.assertEqual(kit["id"], "designer")
        self.assertEqual(kit["name"], "Designer")
        self.assertEqual(
            kit["skills"],
            [
                "impeccable",
                "frontend-design",
                "web-design-guidelines",
                "emil-design-eng",
                "theme-factory",
                "visualise",
                "epic-infographics",
            ],
        )
        frontend = json.loads((content / bis.KITS_DIR_NAME / "frontend" / bis.KIT_FILE_NAME).read_text(encoding="utf-8"))
        self.assertEqual(frontend["id"], "frontend")
        self.assertEqual(frontend["name"], "Frontend")
        self.assertEqual(
            frontend["skills"],
            [
                "vercel-react-best-practices",
                "vercel-composition-patterns",
                "vercel-react-view-transitions",
                "vercel-react-native-skills",
                "web-design-guidelines",
                "webapp-testing",
                "accessibility-wcag",
                "tailwind-shadcn",
                "vue-best-practices",
                "vue-debug-guides",
                "vue-testing-best-practices",
                "svelte-core-bestpractices",
            ],
        )

    def test_every_real_skill_has_an_icon(self) -> None:
        content = REPO / "content"
        icons = {path.name for path in (content / bis.SKILL_ICONS_DIR_NAME).iterdir()}
        expected = {slug + bis.SKILL_ICON_EXTENSION for slug in bis._folder_slugs(content)}
        self.assertEqual(sorted(expected - icons), [])
        self.assertEqual(sorted(icons - expected), [])

    def test_icons_folder_is_never_a_lock_entry(self) -> None:
        content = REPO / "content"
        locked = {entry["slug"] for entry in read_lock(content)["skills"]}
        self.assertNotIn(bis.SKILL_ICONS_DIR_NAME, locked)

    def test_kits_folder_is_never_a_skill_or_a_lock_entry(self) -> None:
        content = REPO / "content"
        self.assertNotIn(bis.KITS_DIR_NAME, bis._folder_slugs(content))
        locked = {entry["slug"] for entry in read_lock(content)["skills"]}
        self.assertNotIn(bis.KITS_DIR_NAME, locked)

    @needs_build_tools
    def test_real_content_verify_command_exits_zero_and_writes_nothing(self) -> None:
        content = REPO / "content"
        before = snapshot(content)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            status = bis.main(["verify", "--content", str(content)])
        self.assertEqual(status, 0)
        self.assertEqual(snapshot(content), before)

    def test_every_lock_source_is_in_the_third_party_notices(self) -> None:
        notices = (REPO / "THIRD-PARTY-NOTICES.md").read_text(encoding="utf-8")
        lock = json.loads((REPO / "content" / "built-in-skills.lock.json").read_text(encoding="utf-8"))
        for entry in lock["skills"]:
            repository = entry["source"].get("repository")
            if repository is not None:
                self.assertIn(f"`{repository}`", notices, f"{entry['slug']}: {repository} is not in THIRD-PARTY-NOTICES.md")

    def test_copied_skills_carry_a_license_file(self) -> None:
        # hagi and visualise are not edited here, so their license statement lives in THIRD-PARTY-NOTICES.md only.
        # monospecs, repo-workflow and create-private-repo-into-monospec are written for HagiCode and have no upstream, so they need no third-party license file.
        without_file = {"hagi", "visualise", "monospecs", "repo-workflow", "repo-kit-binding", "create-private-repo-into-monospec"}
        lock = json.loads((REPO / "content" / "built-in-skills.lock.json").read_text(encoding="utf-8"))
        for entry in lock["skills"]:
            if entry["slug"] in without_file or entry["source"].get("type") == "local":
                continue  # local skills are original HagiCode work under the repository license
            folder = REPO / "content" / entry["slug"]
            self.assertTrue(
                any((folder / name).is_file() for name in ("LICENSE", "LICENSE.txt", "LICENSE-NOTICE.md")),
                f"{entry['slug']} has none of LICENSE, LICENSE.txt and LICENSE-NOTICE.md",
            )

    def test_kit_tags_validation_accepts_valid_and_rejects_invalid(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill_dir = root / "alpha"
            skill_dir.mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text("---\nname: alpha\ndescription: alpha\n---\n", encoding="utf-8")

            kit_ok = root / ".kits" / "ok-kit"
            kit_ok.mkdir(parents=True)
            (kit_ok / "kit.json").write_text(
                json.dumps({"schemaVersion": 1, "id": "ok-kit", "name": "OK", "tags": ["programming-language"], "skills": ["alpha"]}),
                encoding="utf-8",
            )
            self.assertEqual(bis.kit_findings(root), [])

            kit_bad = root / ".kits" / "bad-kit"
            kit_bad.mkdir(parents=True)
            (kit_bad / "kit.json").write_text(
                json.dumps({"schemaVersion": 1, "id": "bad-kit", "name": "Bad", "tags": ["Invalid Tag", "dup", "dup"], "skills": ["alpha"]}),
                encoding="utf-8",
            )
            findings = bis.kit_findings(root)
            self.assertTrue(any(f.kind == bis.KIND_KIT_FILE_INVALID and f.slug == ".kits/bad-kit" for f in findings))

    def test_kit_match_validation_accepts_valid_and_rejects_invalid(self) -> None:
        def findings_for(match: object) -> list:
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                (root / "alpha").mkdir(parents=True)
                (root / "alpha" / "SKILL.md").write_text("---\nname: alpha\ndescription: alpha\n---\n", encoding="utf-8")
                kit = root / ".kits" / "m-kit"
                kit.mkdir(parents=True)
                (kit / "kit.json").write_text(
                    json.dumps({"schemaVersion": 1, "id": "m-kit", "name": "M", "match": match, "skills": ["alpha"]}),
                    encoding="utf-8",
                )
                return [f for f in bis.kit_findings(root) if f.kind == bis.KIND_KIT_FILE_INVALID]

        self.assertEqual(findings_for({"terms": ["prd", "需求文档"], "phrases": ["user story", "用户故事"], "notTerms": ["kubernetes"], "minHits": 2}), [])
        self.assertEqual(findings_for({"terms": ["prd", "roadmap"]}), [])
        self.assertEqual(findings_for({"terms": ["prd"], "scenarios": ["hagitask.research-investigation"], "phases": ["generate"], "minHits": 3}), [])
        self.assertEqual(findings_for({"scenarios": ["preset.normal-session"], "minHits": 1}), [])
        for bad in (
            "text",
            {},
            {"terms": ["Prd"]},
            {"terms": ["two words"]},
            {"terms": ["需"]},
            {"terms": ["prd", "prd"]},
            {"terms": ["prd"], "minHits": 0},
            {"terms": ["prd"], "minHits": 2},
            {"terms": ["prd"], "minHits": True},
            {"terms": ["prd"], "other": 1},
            {"phrases": "user story"},
            {"terms": ["prd"], "scenarios": ["Has Space"]},
            {"terms": ["prd"], "phases": "generate"},
            {"scenarios": ["a", "b"], "minHits": 2},
        ):
            self.assertTrue(findings_for(bad), f"expected a finding for {bad!r}")

    def test_kit_directive_validation_accepts_text_and_rejects_the_rest(self) -> None:
        def findings_for(directive: object) -> list:
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                (root / "alpha").mkdir(parents=True)
                (root / "alpha" / "SKILL.md").write_text("---\nname: alpha\ndescription: alpha\n---\n", encoding="utf-8")
                kit = root / ".kits" / "d-kit"
                kit.mkdir(parents=True)
                (kit / "kit.json").write_text(
                    json.dumps({"schemaVersion": 1, "id": "d-kit", "name": "D", "directive": directive, "skills": ["alpha"]}),
                    encoding="utf-8",
                )
                return [f for f in bis.kit_findings(root) if f.kind == bis.KIND_KIT_FILE_INVALID]

        self.assertEqual(findings_for("Read `alpha` before you edit a file here."), [])
        self.assertEqual(findings_for("x" * bis.KIT_DIRECTIVE_MAX_LENGTH), [])
        for bad in ("", "   ", 3, ["text"], None, "x" * (bis.KIT_DIRECTIVE_MAX_LENGTH + 1)):
            self.assertTrue(findings_for(bad), f"expected a finding for {bad!r}")

    def test_programming_language_kits_declare_tag(self) -> None:
        for kit_id in ("dotnet", "rust", "typescript", "python", "go", "lua", "java", "cpp", "kotlin", "swift", "php", "ruby", "dart", "sql", "zig", "elixir", "scala", "solidity", "shader-gpu", "r"):
            data = json.loads((REPO / "content" / ".kits" / kit_id / "kit.json").read_text(encoding="utf-8"))
            self.assertIn("programming-language", data.get("tags", []), f"{kit_id} should carry programming-language tag")


class PlanningDirectionsKitTests(unittest.TestCase):
    """The planning-directions kit and its shared Mermaid rules, read from the real content."""

    CONTENT = REPO / "content"
    KIT_ID = "planning-directions"
    EXPECTED_ORDER = [
        "explore",
        "change-map",
        "flowchart",
        "prototype",
        "architecture",
        "sequence",
        "repository-scope",
        "enhanced-visualization",
        "verification-plan",
        "open-decisions",
        "rollout",
        "compatibility",
        "plain-language",
    ]
    DEFAULT_OFF = {"enhanced-visualization", "rollout", "compatibility", "plain-language"}
    LOCALES = ["de-DE", "en-US", "es-ES", "fr-FR", "ja-JP", "ko-KR", "pt-BR", "ru-RU", "zh-CN", "zh-Hant"]
    SHARED = "planning-mermaid-rules"
    MARKER = "<!-- include: planning-mermaid-rules -->"

    def skill_dir(self, did: str) -> Path:
        return self.CONTENT / f"planning-{did}"

    def metadata(self, did: str) -> dict:
        return json.loads((self.skill_dir(did) / "planning-direction.json").read_text(encoding="utf-8"))

    def test_kit_lists_the_directions_in_order(self) -> None:
        kit = json.loads((self.CONTENT / bis.KITS_DIR_NAME / self.KIT_ID / bis.KIT_FILE_NAME).read_text(encoding="utf-8"))
        self.assertEqual(kit["id"], self.KIT_ID)
        self.assertEqual(kit["skills"], [f"planning-{did}" for did in self.EXPECTED_ORDER])
        self.assertNotIn("match", kit)
        self.assertNotIn("directive", kit)
        self.assertEqual(kit["icon"], bis.KIT_ICON_FILE_NAME)
        self.assertTrue((self.CONTENT / bis.KITS_DIR_NAME / self.KIT_ID / bis.KIT_ICON_FILE_NAME).is_file())
        self.assertNotIn(self.SHARED, kit["skills"])

    def test_every_member_has_valid_metadata_and_a_folder(self) -> None:
        for did in self.EXPECTED_ORDER:
            meta = self.metadata(did)
            self.assertEqual(meta["schemaVersion"], 1, did)
            self.assertEqual(meta["id"], did)
            self.assertIsInstance(meta["defaultEnabled"], bool, did)
            self.assertIn(meta["seed"], {"on", "off", "when-built-in-skills"}, did)
            self.assertIsInstance(meta["accent"], str, did)
            self.assertLessEqual(set(meta["previews"]), {"proposal", "design"}, did)
            self.assertIsInstance(meta["supersedes"], list, did)
            self.assertIsInstance(meta["includes"], list, did)
            for target in meta["supersedes"]:
                self.assertIn(target, self.EXPECTED_ORDER, f"{did} supersedes unknown {target}")
            self.assertTrue((self.skill_dir(did) / "SKILL.md").is_file(), did)
            self.assertTrue((self.skill_dir(did) / "references" / "zh-CN.md").is_file(), did)

    def test_default_flags_match_the_design(self) -> None:
        for did in self.EXPECTED_ORDER:
            meta = self.metadata(did)
            self.assertEqual(meta["defaultEnabled"], did not in self.DEFAULT_OFF, did)
            self.assertEqual(meta["supersedes"], ["prototype"] if did == "enhanced-visualization" else [], did)

    def test_every_member_has_all_ten_locale_files_matching_previews(self) -> None:
        for did in self.EXPECTED_ORDER:
            meta = self.metadata(did)
            declared = {"proposalPreview" if key == "proposal" else "designPreview" for key in meta["previews"]}
            for locale in self.LOCALES:
                data = json.loads((self.skill_dir(did) / "locales" / f"{locale}.json").read_text(encoding="utf-8"))
                for key in ("label", "description", "outcome", "example", "artifacts"):
                    self.assertIsInstance(data.get(key), str, f"{did} {locale} {key}")
                present = {key for key in ("proposalPreview", "designPreview") if key in data}
                self.assertEqual(present, declared, f"{did} {locale} previews")
                for key in present:
                    self.assertEqual(set(data[key]), {"title", "summary", "snippet"}, f"{did} {locale} {key}")

    def test_include_markers_match_includes(self) -> None:
        for did in self.EXPECTED_ORDER:
            meta = self.metadata(did)
            for path in (self.skill_dir(did) / "SKILL.md", self.skill_dir(did) / "references" / "zh-CN.md"):
                count = path.read_text(encoding="utf-8").count(self.MARKER)
                self.assertEqual(count, len(meta["includes"]), f"{path}")
                for target in meta["includes"]:
                    self.assertEqual(target, self.SHARED)

    def test_shared_rules_exist_outside_the_kit(self) -> None:
        shared = self.CONTENT / self.SHARED
        self.assertTrue((shared / "SKILL.md").is_file())
        self.assertTrue((shared / "references" / "zh-CN.md").is_file())
        self.assertTrue((self.CONTENT / bis.SKILL_ICONS_DIR_NAME / f"{self.SHARED}{bis.SKILL_ICON_EXTENSION}").is_file())

    def test_rule_block_appears_once_per_language_after_expansion(self) -> None:
        for did in self.EXPECTED_ORDER:
            if not self.metadata(did)["includes"]:
                continue
            for name in ("SKILL.md", "references/zh-CN.md"):
                body = (self.skill_dir(did) / name).read_text(encoding="utf-8")
                shared = (self.CONTENT / self.SHARED / name).read_text(encoding="utf-8")
                if shared.startswith("---\n"):
                    shared = shared.split("\n---\n\n", 1)[1]
                heading = next(line for line in shared.splitlines() if line.startswith("**Mermaid"))
                expanded = body.replace(self.MARKER + "\n", shared)
                self.assertEqual(expanded.count(heading), 1, f"{did} {name}")
                self.assertNotIn(self.MARKER, expanded, f"{did} {name}")


class ChineseAiToneTests(unittest.TestCase):
    """The Chinese AI-tone pass ships in chinese-writing-style and, as a copy, in the core humanizer skill."""

    SHARED = ("references/ai-tone.md", "scripts/ai_tone_scan.py")

    def test_humanizer_copies_match_chinese_writing_style(self) -> None:
        for name in self.SHARED:
            source = (REPO / "content" / "chinese-writing-style" / name).read_bytes()
            self.assertEqual(source, (REPO / "content" / "humanizer" / name).read_bytes(), f"content/humanizer/{name} differs")
            self.assertEqual(source, (REPO / "patches" / "humanizer" / "files" / name).read_bytes(), f"patches/humanizer/files/{name} differs")

    def run_scan(self, text: str, *args: str) -> subprocess.CompletedProcess:
        script = REPO / "content" / "chinese-writing-style" / "scripts" / "ai_tone_scan.py"
        return subprocess.run([sys.executable, "-I", str(script), "-", *args], input=text, capture_output=True, text=True, timeout=60)

    def test_check_fails_on_a_level_hits_and_reads_stdin(self) -> None:
        result = self.run_scan("真正的壁垒不是模型能力，而是工作流的设计。一句话总结：先把流程理顺。\n", "--check")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("standard input", result.stdout)

    def test_check_passes_on_plain_text(self) -> None:
        result = self.run_scan("真正的壁垒是工作流设计，模型能力算不上壁垒。先把流程理顺。\n", "--check", "--json")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout)["han_chars"], 26)

    def test_against_flags_a_dropped_denied_claim(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            original = Path(tmp) / "original.md"
            original.write_text("真正的壁垒不是模型能力，而是工作流的设计。这不是简单的功能叠加，而是范式转变。\n", encoding="utf-8")
            dropped = self.run_scan("真正的壁垒是工作流的设计。这是范式转变，不是几项功能的简单叠加。\n", "--check", "--json", "--against", str(original))
            self.assertEqual(dropped.returncode, 1, dropped.stdout + dropped.stderr)
            against = json.loads(dropped.stdout)["against"]
            self.assertEqual(against["checked"], 2)
            self.assertEqual([m["claim"] for m in against["missing"]], ["模型能力"])
            kept = self.run_scan("真正的壁垒是工作流的设计，模型能力算不上壁垒。这是范式转变，功能的简单叠加说不清它。\n", "--check", "--against", str(original))
            self.assertEqual(kept.returncode, 0, kept.stdout + kept.stderr)
            self.assertIn("0 missing", kept.stdout)


if __name__ == "__main__":
    unittest.main()

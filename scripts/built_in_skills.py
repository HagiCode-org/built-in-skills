"""Maintenance tool for the built-in skills in ``content/``: verify the folder against its lock file, or print a hash.

Standard library only, so it runs with any Python 3 interpreter and without the Build Tools repository::

    python scripts/built_in_skills.py verify
    python scripts/built_in_skills.py hash <slug>
    python scripts/built_in_skills.py sync-hagi --cli <path to repos/cli> [--ref <commit>]

Layout: ``content/<slug>/SKILL.md`` (plus supporting files), ``content/built-in-skills.lock.json`` and the
bundle-level entries in ``BUNDLE_LEVEL_ENTRIES``. Each lock entry records the slug, the version, the source
(``github`` with repository, ref and path, or ``local`` with path) and ``contentHash``.

Content hash (``sha256:<hex>``): list every regular file under the skill folder, with its path relative
to that folder in POSIX form, sorted by that path. Take the SHA-256 of each file's bytes as stored (no
line-ending normalisation). The hash is the SHA-256 of the UTF-8 text formed by writing, for each file in
that order, ``<relative path> TAB <file sha256 hex> LF``. The lock file and ``.gitattributes`` at the
bundle root belong to no skill and are not hashed.

Front matter rule (checked on every ``SKILL.md``, separate from the hash): the first line is ``---``, a later
line that is exactly ``---`` closes the block, and top-level ``name:`` and ``description:`` keys each have a
non-empty value (inline, quoted, or a ``>`` or ``|`` block scalar followed by a non-blank indented line).
A value must also be valid YAML as a strict parser reads it (Pi drops the whole skill otherwise): an unquoted
scalar must not contain ``: `` or `` #``, a quoted scalar must close and use legal escapes, a flow list or map must
close, and a key must not repeat. It is a line-based check. ``invalid-front-matter`` names the slug and each
missing, empty or invalid item.

The release build (``repos/hagibuild/pybuild/built_in_skills.py``) implements the same rules and checks.
``tests/test_built_in_skills.py`` pins the hash rule to a literal value and runs one shared fixture of front
matter texts, so the two cannot drift apart silently.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from dataclasses import dataclass
from pathlib import Path

CONTENT_DIR = Path(__file__).resolve().parent.parent / "content"
LOCK_FILE_NAME = "built-in-skills.lock.json"
SKILL_FILE_NAME = "SKILL.md"
# Dot-prefixed bundle-level entries that hold per-CLI files. They are not skills, so they are checked by
# their own rules and never against the lock file.
CLAUDE_PLUGIN_MANIFEST = ".claude-plugin/plugin.json"
CLAUDE_PLUGIN_NAME = "hagi"
BUNDLE_LEVEL_ENTRIES = (CLAUDE_PLUGIN_MANIFEST,)
# Skill Kits: one folder per kit under ``content/.kits/``, holding only ``kit.json``. The folder is dot-prefixed,
# so it is never read as a skill and needs no lock entry.
KITS_DIR_NAME = ".kits"
KIT_FILE_NAME = "kit.json"
KIT_SCHEMA_VERSION = 1
RESERVED_KIT_ID = "default"
KIT_ID_MAX_LENGTH = 64
# Optional kit icon: ``kit.json`` may declare ``"icon": "icon.avif"``, and the kit folder then holds that file. The
# server passes it to the web client unchanged, so the format is fixed here: a square AVIF of this size and weight.
KIT_ICON_FILE_NAME = "icon.avif"
KIT_ICON_SIZE_PX = 256
KIT_ICON_MAX_BYTES = 30 * 1024
# Optional skill icon: ``.icons/<slug>.avif`` next to the skill folders, one file per skill. It lives outside the skill
# folder so the folder's content hash, an upstream byte-for-byte copy and the files an agent loads stay untouched. The
# server passes it to the web client unchanged, so the format is the same as a kit icon.
SKILL_ICONS_DIR_NAME = ".icons"
SKILL_ICON_EXTENSION = ".avif"
SKILL_ICON_SIZE_PX = 256
SKILL_ICON_MAX_BYTES = 30 * 1024

KIND_MISSING_LOCK = "missing-lock-entry"
KIND_ORPHAN_LOCK = "orphan-lock-entry"
KIND_HASH_DRIFT = "hash-drift"
KIND_MISSING_SKILL_MD = "missing-skill-md"
KIND_LOCK_INVALID = "lock-invalid"
KIND_BUNDLE_ENTRY_INVALID = "bundle-entry-invalid"
KIND_INVALID_FRONT_MATTER = "invalid-front-matter"
KIND_KIT_ENTRY_INVALID = "kit-entry-invalid"
KIND_KIT_FILE_MISSING = "kit-file-missing"
KIND_KIT_FILE_INVALID = "kit-file-invalid"
KIND_KIT_FOLDER_NAME = "kit-folder-name-mismatch"
KIND_KIT_ID_INVALID = "kit-id-invalid"
KIND_KIT_ID_RESERVED = "kit-id-reserved"
KIND_KIT_ID_DUPLICATE = "kit-id-duplicate"
KIND_KIT_NAME_EMPTY = "kit-name-empty"
KIND_KIT_MEMBER_DUPLICATE = "kit-member-duplicate"
KIND_KIT_MEMBER_MISSING = "kit-member-missing-skill"
KIND_KIT_ICON_MISSING = "kit-icon-missing"
KIND_KIT_ICON_INVALID = "kit-icon-invalid"
KIND_SKILL_ICON_INVALID = "skill-icon-invalid"
KIND_SKILL_ICON_ORPHAN = "skill-icon-orphan"

_SLUG_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
_KIT_ID_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_HASH_PATTERN = re.compile(r"^sha256:[0-9a-f]{64}$")
_FRONT_MATTER_DELIMITER = "---"
_BLOCK_SCALAR_PATTERN = re.compile(r"^[>|][0-9+-]*$")
_FRONT_MATTER_KEYS = ("name", "description")


@dataclass(frozen=True)
class Finding:
    slug: str
    kind: str
    detail: str = ""


def _folder_slugs(root: Path) -> list[str]:
    return sorted(path.name for path in root.iterdir() if path.is_dir() and not path.name.startswith("."))


def content_hash(skill_dir: Path) -> str:
    """Hash one skill folder with the encoding described in the module docstring."""
    outer = hashlib.sha256()
    entries = sorted((path.relative_to(skill_dir).as_posix(), path) for path in skill_dir.rglob("*") if path.is_file())
    for relative, path in entries:
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        outer.update(f"{relative}\t{digest}\n".encode("utf-8"))
    return f"sha256:{outer.hexdigest()}"


def _front_matter_value_ok(block: list[str], index: int, key: str) -> bool:
    """Whether the top-level ``key:`` line at ``index`` of the front matter block has a non-empty value."""
    raw = block[index][len(key) + 1 :].strip()
    if not raw or raw.startswith("#"):
        return False
    if raw[0] in "\"'":
        inner = raw[1:-1] if len(raw) >= 2 and raw[-1] == raw[0] else raw[1:]
        return bool(inner.strip())
    if _BLOCK_SCALAR_PATTERN.match(raw):
        for line in block[index + 1 :]:
            if line.strip():
                return line[:1] in (" ", "\t")
        return False
    return True


_TOP_LEVEL_KEY_PATTERN = re.compile(r"^([A-Za-z0-9_][A-Za-z0-9_.-]*):(?:[ \t]+(.*))?$")
# Characters that cannot start a plain YAML scalar (anchors, aliases, tags, directives, flow and block indicators).
_PLAIN_FORBIDDEN_START = "&*!%@`,]}#"
_PLAIN_INDICATOR_PREFIXES = ("- ", "? ", ": ")
_PLAIN_COMMENT_PATTERN = re.compile(r"[ \t]#")
_DOUBLE_QUOTE_ESCAPES = set("0abt\tnvfre \"/\\N_LPxuU")


def _top_level_entries(block: list[str]) -> list[tuple[str, str, list[str]]]:
    """Split the front matter lines into ``(key, inline value, continuation lines)`` per top-level key."""
    entries: list[tuple[str, str, list[str]]] = []
    for line in block:
        stripped = line.rstrip()
        if not stripped or stripped[0] in " \t":
            if entries:
                entries[-1][2].append(stripped)
            continue
        match = _TOP_LEVEL_KEY_PATTERN.match(stripped)
        if match:
            entries.append((match.group(1), (match.group(2) or "").strip(), []))
    return entries


def _quoted_scalar_problem(text: str) -> str | None:
    """Check one quoted scalar (possibly spread over several lines) for a closing quote, escapes and trailing text."""
    quote = text[0]
    index = 1
    while index < len(text):
        char = text[index]
        if quote == '"' and char == "\\":
            if index + 1 >= len(text) or text[index + 1] not in _DOUBLE_QUOTE_ESCAPES:
                return "has an invalid escape sequence"
            index += 2
            continue
        if char == quote:
            if quote == "'" and text[index + 1 : index + 2] == "'":
                index += 2
                continue
            rest = text[index + 1 :].strip()
            if rest and not rest.startswith("#"):
                return f"has text after the closing {quote}"
            return None
        index += 1
    return f"is missing its closing {quote}"


def _plain_scalar_problem(text: str) -> str | None:
    """Check one plain (unquoted) scalar: the cases a strict YAML parser rejects or silently truncates."""
    if text[0] in _PLAIN_FORBIDDEN_START or text.startswith(_PLAIN_INDICATOR_PREFIXES):
        return f'starts with "{text[0]}", which YAML reserves (quote the value)'
    if ": " in text or text.endswith(":"):
        return 'is unquoted and contains ": " (quote the whole value)'
    if _PLAIN_COMMENT_PATTERN.search(text):
        return 'is unquoted and contains " #", which starts a comment (quote the whole value)'
    return None


def _front_matter_syntax_problems(block: list[str]) -> list[str]:
    """Strict-syntax problems of the top-level keys that a presence check cannot see.

    Covers an unquoted scalar holding ``: `` or `` #`` (a strict parser rejects the first and truncates at the
    second), a quoted scalar without its closing quote or with a bad escape, an unclosed flow list or map, and a
    repeated key. Empty values are left to the presence check.
    """
    problems: list[str] = []
    seen: set[str] = set()
    for key, value, continuation in _top_level_entries(block):
        if key in seen:
            problems.append(f"duplicate {key} key")
        seen.add(key)
        if not value or value.startswith("#") or _BLOCK_SCALAR_PATTERN.match(value):
            continue
        joined = "\n".join([value, *continuation]).rstrip()
        if value[0] in "\"'":
            why = _quoted_scalar_problem(joined)
        elif value[0] in "[{":
            closing = "]" if value[0] == "[" else "}"
            why = None if joined.endswith(closing) else f"is missing its closing {closing}"
        else:
            why = _plain_scalar_problem(" ".join(part.strip() for part in joined.split("\n")))
        if why:
            problems.append(f"invalid {key} value: {why}")
    return problems


def front_matter_problems(text: str) -> list[str]:
    """Return the missing or empty items of a ``SKILL.md`` text; an empty list means the front matter passes.

    Line-based by design (see the module docstring). The same rule is implemented in
    ``repos/hagibuild/pybuild/built_in_skills.py``, and both suites run one shared fixture of texts.
    """
    lines = text.split("\n")
    if not lines or lines[0].rstrip() != _FRONT_MATTER_DELIMITER:
        return ["missing front matter block"]
    close = next((index for index in range(1, len(lines)) if lines[index].rstrip() == _FRONT_MATTER_DELIMITER), None)
    if close is None:
        return ["unclosed front matter block"]
    block = lines[1:close]
    problems: list[str] = []
    for key in _FRONT_MATTER_KEYS:
        index = next((i for i, line in enumerate(block) if line.startswith(f"{key}:")), None)
        if index is None:
            problems.append(f"missing {key}")
        elif not _front_matter_value_ok(block, index, key):
            problems.append(f"empty {key} value")
    problems.extend(_front_matter_syntax_problems(block))
    return problems


def _front_matter_findings(skill_dir: Path) -> list[str]:
    try:
        text = (skill_dir / SKILL_FILE_NAME).read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return ["front matter block unreadable (not UTF-8)"]
    return front_matter_problems(text)


def _read_lock(root: Path) -> list[object]:
    lock_path = root / LOCK_FILE_NAME
    if not lock_path.is_file():
        raise ValueError(f"lock file missing: {LOCK_FILE_NAME}")
    try:
        data = json.loads(lock_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"lock file is not valid JSON: {exc}") from exc
    if not isinstance(data, dict) or data.get("schemaVersion") != 1 or not isinstance(data.get("skills"), list):
        raise ValueError("lock file must hold schemaVersion 1 and a skills list")
    return data["skills"]


def _entry_problems(entry: object) -> list[str]:
    if not isinstance(entry, dict):
        return ["entry is not an object"]
    problems: list[str] = []
    slug = entry.get("slug")
    if not isinstance(slug, str) or not _SLUG_PATTERN.match(slug):
        problems.append("slug is missing or not a folder name")
    version = entry.get("version")
    if not isinstance(version, str) or not version.strip():
        problems.append("version is missing")
    source = entry.get("source")
    if not isinstance(source, dict):
        problems.append("source is missing")
    else:
        kind = source.get("type")
        if kind == "github":
            required: tuple[str, ...] = ("repository", "ref", "path")
        elif kind == "local":
            required = ("path",)
        else:
            problems.append("source.type must be github or local")
            required = ()
        for key in required:
            value = source.get(key)
            if not isinstance(value, str) or not value.strip():
                problems.append(f"source.{key} is missing")
    recorded = entry.get("contentHash")
    if not isinstance(recorded, str) or not _HASH_PATTERN.match(recorded):
        problems.append("contentHash must be sha256 plus 64 lowercase hex digits")
    return problems


def _claude_manifest_problems(path: Path) -> list[str]:
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return [f"is not valid JSON: {exc}"]
    if not isinstance(manifest, dict):
        return ["must be a JSON object"]
    problems: list[str] = []
    if manifest.get("name") != CLAUDE_PLUGIN_NAME:
        problems.append(f"name must be {CLAUDE_PLUGIN_NAME}")
    # The bundle keeps the flat <slug>/SKILL.md layout, so skill discovery must read the bundle root.
    if manifest.get("skills") != "./":
        problems.append('skills must be "./" so the flat layout is read from the bundle root')
    return problems


def _bundle_entry_problems(root: Path, relative: str) -> list[str]:
    path = root / relative
    if not path.is_file():
        return ["file is missing"]
    if relative == CLAUDE_PLUGIN_MANIFEST:
        return _claude_manifest_problems(path)
    return []


def _avif_dimensions(data: bytes) -> tuple[int, int] | None:
    """Width and height from the first ``ispe`` box of an AVIF file, or None when the bytes are not an AVIF."""
    if len(data) < 12 or data[4:8] != b"ftyp" or data[8:12] not in (b"avif", b"avis"):
        return None
    index = data.find(b"ispe")
    if index < 0 or len(data) < index + 16:
        return None
    return (
        int.from_bytes(data[index + 8 : index + 12], "big"),
        int.from_bytes(data[index + 12 : index + 16], "big"),
    )


def _declared_kit_icon(kit_file: Path) -> object:
    """The ``icon`` value of ``kit.json``, or None when the file is missing, unreadable or declares none."""
    try:
        data = json.loads(kit_file.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return None
    return data.get("icon") if isinstance(data, dict) else None


def _kit_icon_findings(folder: Path, label: str, icon: object, shown: str) -> list[Finding]:
    """Check the icon a kit declares: the fixed file name, the file, the AVIF format, the size and the weight."""
    if icon != KIT_ICON_FILE_NAME:
        return [Finding(label, KIND_KIT_ICON_INVALID, f"kit id {shown}: icon must be {KIT_ICON_FILE_NAME!r}, not {icon!r}")]
    icon_file = folder / KIT_ICON_FILE_NAME
    if not icon_file.is_file():
        return [Finding(label, KIND_KIT_ICON_MISSING, f"kit id {shown} declares {KIT_ICON_FILE_NAME} but the file is missing")]
    try:
        data = icon_file.read_bytes()
    except OSError as exc:
        return [Finding(label, KIND_KIT_ICON_INVALID, f"kit id {shown}: {KIT_ICON_FILE_NAME} cannot be read: {exc}")]
    findings: list[Finding] = []
    if len(data) > KIT_ICON_MAX_BYTES:
        findings.append(Finding(label, KIND_KIT_ICON_INVALID, f"kit id {shown}: {KIT_ICON_FILE_NAME} is {len(data)} bytes, over the {KIT_ICON_MAX_BYTES} byte limit"))
    size = _avif_dimensions(data)
    if size is None:
        findings.append(Finding(label, KIND_KIT_ICON_INVALID, f"kit id {shown}: {KIT_ICON_FILE_NAME} is not an AVIF image"))
    elif size != (KIT_ICON_SIZE_PX, KIT_ICON_SIZE_PX):
        findings.append(Finding(label, KIND_KIT_ICON_INVALID, f"kit id {shown}: {KIT_ICON_FILE_NAME} is {size[0]}x{size[1]}, expected {KIT_ICON_SIZE_PX}x{KIT_ICON_SIZE_PX}"))
    return findings


def _kit_folder_findings(folder: Path, skill_slugs: set[str], seen_ids: set[str]) -> list[Finding]:
    """Check one kit folder: its entries, ``kit.json`` and the kit's fields. ``seen_ids`` collects the valid ids."""
    label = f"{KITS_DIR_NAME}/{folder.name}"
    findings: list[Finding] = []
    allowed = {KIT_FILE_NAME}
    if _declared_kit_icon(folder / KIT_FILE_NAME) == KIT_ICON_FILE_NAME:
        allowed.add(KIT_ICON_FILE_NAME)
    for entry in sorted(folder.iterdir(), key=lambda item: item.name):
        if entry.name not in allowed:
            findings.append(Finding(label, KIND_KIT_ENTRY_INVALID, f"unexpected entry {entry.name}"))
    kit_file = folder / KIT_FILE_NAME
    if not kit_file.is_file():
        findings.append(Finding(label, KIND_KIT_FILE_MISSING, f"no {KIT_FILE_NAME}"))
        return findings
    try:
        data = json.loads(kit_file.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        findings.append(Finding(label, KIND_KIT_FILE_INVALID, f"{KIT_FILE_NAME} is not valid JSON: {exc}"))
        return findings
    if not isinstance(data, dict):
        findings.append(Finding(label, KIND_KIT_FILE_INVALID, f"{KIT_FILE_NAME} must be a JSON object"))
        return findings
    version = data.get("schemaVersion")
    if type(version) is not int or version != KIT_SCHEMA_VERSION:
        findings.append(Finding(label, KIND_KIT_FILE_INVALID, f"unsupported schemaVersion {version!r}"))
        return findings

    kit_id = data.get("id")
    shown = repr(kit_id)
    if isinstance(kit_id, str) and kit_id != folder.name:
        findings.append(Finding(label, KIND_KIT_FOLDER_NAME, f"folder {folder.name} differs from kit id {kit_id}"))
    if not isinstance(kit_id, str) or not _KIT_ID_PATTERN.match(kit_id) or len(kit_id) > KIT_ID_MAX_LENGTH:
        findings.append(Finding(label, KIND_KIT_ID_INVALID, f"kit id {shown} is not lowercase kebab-case of at most {KIT_ID_MAX_LENGTH} characters"))
    elif kit_id == RESERVED_KIT_ID:
        findings.append(Finding(label, KIND_KIT_ID_RESERVED, f"kit id {kit_id} is reserved for the Global Skill Kit"))
    elif kit_id in seen_ids:
        findings.append(Finding(label, KIND_KIT_ID_DUPLICATE, f"kit id {kit_id} is declared by more than one kit folder"))
    else:
        seen_ids.add(kit_id)

    name = data.get("name")
    if not isinstance(name, str) or not name.strip():
        findings.append(Finding(label, KIND_KIT_NAME_EMPTY, f"kit id {shown} has an empty name"))

    if "icon" in data:
        findings.extend(_kit_icon_findings(folder, label, data["icon"], shown))

    skills = data.get("skills")
    if not isinstance(skills, list) or not all(isinstance(slug, str) for slug in skills):
        findings.append(Finding(label, KIND_KIT_FILE_INVALID, f"kit id {shown}: skills must be a list of skill slugs"))
        return findings
    listed: set[str] = set()
    for slug in skills:
        if slug in listed:
            findings.append(Finding(label, KIND_KIT_MEMBER_DUPLICATE, f"kit id {shown}, skill slug {slug} is listed twice"))
            continue
        listed.add(slug)
        if slug not in skill_slugs:
            findings.append(Finding(label, KIND_KIT_MEMBER_MISSING, f"kit id {shown}, skill slug {slug} has no folder under content/"))
    return findings


def kit_findings(root: Path = CONTENT_DIR) -> list[Finding]:
    """Return every problem of the Skill Kit folders under ``root/.kits``. Writes nothing.

    A missing ``.kits`` folder is not a problem by itself: no kit is required.
    """
    kits_dir = root / KITS_DIR_NAME
    findings: list[Finding] = []
    folders: list[Path] = []
    if kits_dir.is_dir():
        for entry in sorted(kits_dir.iterdir(), key=lambda item: item.name):
            if entry.is_dir():
                folders.append(entry)
            else:
                findings.append(Finding(f"{KITS_DIR_NAME}/{entry.name}", KIND_KIT_ENTRY_INVALID, "is not a kit folder"))
    elif kits_dir.exists():
        findings.append(Finding(KITS_DIR_NAME, KIND_KIT_ENTRY_INVALID, "is not a folder"))

    skill_slugs = set(_folder_slugs(root))
    seen_ids: set[str] = set()
    for folder in folders:
        findings.extend(_kit_folder_findings(folder, skill_slugs, seen_ids))
    return findings


def skill_icon_findings(root: Path) -> list[Finding]:
    """Return every problem of the skill icons under ``root/.icons``. Writes nothing.

    A missing ``.icons`` folder is not a problem by itself: no skill is required to have an icon. Each entry must be a
    file named ``<slug>.avif`` whose slug has a skill folder, and an AVIF of the fixed size and weight.
    """
    icons_dir = root / SKILL_ICONS_DIR_NAME
    if not icons_dir.exists():
        return []
    if not icons_dir.is_dir():
        return [Finding(SKILL_ICONS_DIR_NAME, KIND_SKILL_ICON_INVALID, "is not a folder")]
    skill_slugs = set(_folder_slugs(root))
    findings: list[Finding] = []
    for entry in sorted(icons_dir.iterdir(), key=lambda item: item.name):
        label = f"{SKILL_ICONS_DIR_NAME}/{entry.name}"
        if not entry.is_file() or not entry.name.endswith(SKILL_ICON_EXTENSION):
            findings.append(Finding(label, KIND_SKILL_ICON_INVALID, f"must be a file named <slug>{SKILL_ICON_EXTENSION}"))
            continue
        slug = entry.name[: -len(SKILL_ICON_EXTENSION)]
        if slug not in skill_slugs:
            findings.append(Finding(label, KIND_SKILL_ICON_ORPHAN, f"skill slug {slug} has no folder under content/"))
            continue
        try:
            data = entry.read_bytes()
        except OSError as exc:
            findings.append(Finding(label, KIND_SKILL_ICON_INVALID, f"cannot be read: {exc}"))
            continue
        if len(data) > SKILL_ICON_MAX_BYTES:
            findings.append(Finding(label, KIND_SKILL_ICON_INVALID, f"is {len(data)} bytes, over the {SKILL_ICON_MAX_BYTES} byte limit"))
        size = _avif_dimensions(data)
        if size is None:
            findings.append(Finding(label, KIND_SKILL_ICON_INVALID, "is not an AVIF image"))
        elif size != (SKILL_ICON_SIZE_PX, SKILL_ICON_SIZE_PX):
            findings.append(Finding(label, KIND_SKILL_ICON_INVALID, f"is {size[0]}x{size[1]}, expected {SKILL_ICON_SIZE_PX}x{SKILL_ICON_SIZE_PX}"))
    return findings


def verify(root: Path = CONTENT_DIR) -> list[Finding]:
    """Return every mismatch between the skill folders under ``root`` and its lock file, and every Skill Kit
    folder problem. Writes nothing."""
    try:
        entries = _read_lock(root)
    except ValueError as exc:
        return [Finding(LOCK_FILE_NAME, KIND_LOCK_INVALID, str(exc)), *kit_findings(root), *skill_icon_findings(root)]

    findings: list[Finding] = []
    locked: dict[str, dict] = {}
    for index, entry in enumerate(entries):
        problems = _entry_problems(entry)
        if problems:
            slug = entry.get("slug") if isinstance(entry, dict) else None
            findings.append(Finding(str(slug or f"entry {index}"), KIND_LOCK_INVALID, "; ".join(problems)))
            continue
        if entry["slug"] in locked:
            findings.append(Finding(entry["slug"], KIND_LOCK_INVALID, "duplicate lock entry"))
            continue
        locked[entry["slug"]] = entry

    folders = set(_folder_slugs(root))
    for slug in sorted(folders | set(locked)):
        if slug not in folders:
            findings.append(Finding(slug, KIND_ORPHAN_LOCK, "no folder"))
            continue
        skill_dir = root / slug
        has_skill_md = (skill_dir / SKILL_FILE_NAME).is_file()
        if not has_skill_md:
            findings.append(Finding(slug, KIND_MISSING_SKILL_MD))
        else:
            problems = _front_matter_findings(skill_dir)
            if problems:
                findings.append(Finding(slug, KIND_INVALID_FRONT_MATTER, "; ".join(problems)))
        if slug not in locked:
            findings.append(Finding(slug, KIND_MISSING_LOCK))
            continue
        if not has_skill_md:
            continue
        recorded = locked[slug]["contentHash"]
        actual = content_hash(skill_dir)
        if actual != recorded:
            findings.append(Finding(slug, KIND_HASH_DRIFT, f"folder hashes to {actual}"))

    for relative in BUNDLE_LEVEL_ENTRIES:
        for problem in _bundle_entry_problems(root, relative):
            findings.append(Finding(relative, KIND_BUNDLE_ENTRY_INVALID, problem))
    findings.extend(kit_findings(root))
    findings.extend(skill_icon_findings(root))
    return findings


HAGI_SLUG = "hagi"
HAGI_CLI_PATH = "skills/hagi"
HAGI_CLI_REPOSITORY = "HagiCode-org/cli"


def sync_hagi(cli_repo: Path, ref: str = "HEAD", root: Path = CONTENT_DIR) -> str:
    """Copy ``skills/hagi`` of ``cli_repo`` at ``ref`` into ``root/hagi`` and refresh its lock entry.

    The folder is read from the committed tree (``git archive``), never from the working tree, so uncommitted
    edits cannot reach the copy and the lock ``ref`` always names a commit that holds the copied bytes. Only
    ``root/hagi`` and the ``hagi`` lock entry change; every other entry and the lock file layout stay as they
    are. Returns the full commit the copy was taken from.
    """
    commit = subprocess.run(
        ["git", "-C", str(cli_repo), "rev-parse", "--verify", f"{ref}^{{commit}}"],
        check=True, capture_output=True, text=True,
    ).stdout.strip()
    archive = subprocess.run(
        ["git", "-C", str(cli_repo), "archive", "--format=tar", commit, HAGI_CLI_PATH],
        check=True, capture_output=True,
    ).stdout

    lock_path = root / LOCK_FILE_NAME
    lock = json.loads(lock_path.read_text(encoding="utf-8"))
    entry = next((item for item in lock["skills"] if item.get("slug") == HAGI_SLUG), None)
    if entry is None:
        raise ValueError(f"{lock_path} has no {HAGI_SLUG!r} entry to refresh")

    with tempfile.TemporaryDirectory() as tmp:
        staging = Path(tmp)
        with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
            tar.extractall(staging, filter="data")
        fresh = staging / HAGI_CLI_PATH
        if not (fresh / SKILL_FILE_NAME).is_file():
            raise ValueError(f"{HAGI_CLI_PATH}/{SKILL_FILE_NAME} is missing at {commit}")
        target = root / HAGI_SLUG
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(fresh, target)

    entry["source"] = {
        "type": "github",
        "repository": HAGI_CLI_REPOSITORY,
        "ref": commit,
        "path": HAGI_CLI_PATH,
    }
    entry["contentHash"] = content_hash(root / HAGI_SLUG)
    text = json.dumps(lock, indent=2, ensure_ascii=False) + "\n"
    if text != lock_path.read_text(encoding="utf-8"):
        lock_path.write_text(text, encoding="utf-8")
    return commit


def _add_root_option(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--content",
        type=Path,
        default=CONTENT_DIR,
        help="folder to check (default: content/ beside this script)",
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify content/ against its lock file, or print a skill's hash.")
    commands = parser.add_subparsers(dest="command", required=True)
    verify_parser = commands.add_parser("verify", help="exit 1 and name each offending slug on any mismatch")
    _add_root_option(verify_parser)
    hash_parser = commands.add_parser("hash", help="print the sha256 content hash of one skill folder")
    _add_root_option(hash_parser)
    hash_parser.add_argument("slug", help="skill folder name, for example visualise")
    sync_parser = commands.add_parser(
        "sync-hagi", help="copy skills/hagi from a commit of the CLI repository and refresh its lock entry"
    )
    _add_root_option(sync_parser)
    sync_parser.add_argument("--cli", type=Path, required=True, help="path to the CLI repository (repos/cli)")
    sync_parser.add_argument("--ref", default="HEAD", help="CLI commit to copy from (default: HEAD)")
    args = parser.parse_args(argv)

    root: Path = args.content
    if not root.is_dir():
        print(f"built-in skills folder missing: {root}", file=sys.stderr)
        return 2

    if args.command == "hash":
        if args.slug not in _folder_slugs(root):
            print(f"no skill folder named {args.slug!r} under {root}", file=sys.stderr)
            return 2
        print(content_hash(root / args.slug))
        return 0

    if args.command == "sync-hagi":
        try:
            commit = sync_hagi(args.cli, args.ref, root)
        except (subprocess.CalledProcessError, ValueError, OSError) as error:
            detail = getattr(error, "stderr", None) or str(error)
            if isinstance(detail, bytes):
                detail = detail.decode(errors="replace")
            print(f"sync-hagi failed: {detail.strip()}", file=sys.stderr)
            return 2
        print(f"hagi synced from {HAGI_CLI_REPOSITORY} {commit[:12]}")
        # fall through to verify, so a sync never leaves the folder in a state the release build would refuse

    findings = verify(root)
    if findings:
        for finding in sorted(findings, key=lambda item: (item.slug, item.kind)):
            detail = f" ({finding.detail})" if finding.detail else ""
            print(f"{finding.slug}: {finding.kind}{detail}", file=sys.stderr)
        print(f"built-in skills verify failed: {len(findings)} problem(s)", file=sys.stderr)
        return 1
    print(f"built-in skills verify passed: {len(_folder_slugs(root))} skill folders match the lock file")
    return 0


if __name__ == "__main__":
    sys.exit(main())

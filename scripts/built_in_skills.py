"""Maintenance tool for the built-in skills in ``content/``: verify the folder against its lock file, or print a hash.

The tool itself is standard library only. ``verify`` and ``audit`` also run the release package audit of the Build
Tools repository (``repos/hagibuild``, see "Release package audit" below), which needs that checkout beside this one
and an interpreter that has PyYAML. Every other command needs neither::

    python scripts/built_in_skills.py verify
    python scripts/built_in_skills.py audit
    python scripts/built_in_skills.py hash <slug>
    python scripts/built_in_skills.py sync-hagi --cli <path to repos/cli> [--ref <commit>]
    python scripts/built_in_skills.py check-upstream [<slug> ...] [--strict] [--json]
    python scripts/built_in_skills.py update <slug> [--ref <rev>] [--dry-run] [--no-patches] [--force]
    python scripts/built_in_skills.py capture-patches <slug> ... | --all

Layout: ``content/<slug>/SKILL.md`` (plus supporting files), ``content/built-in-skills.lock.json`` and the
bundle-level entries in ``BUNDLE_LEVEL_ENTRIES``. Each lock entry records the slug, the version, the source
(``github`` with repository, ref and path, or ``local`` with path) and ``contentHash``.

Content hash (``sha256:<hex>``): list every regular file under the skill folder, with its path relative
to that folder in POSIX form, sorted by that path. Take the SHA-256 of each file's bytes as stored (no
line-ending normalisation). The hash is the SHA-256 of the UTF-8 text formed by writing, for each file in
that order, ``<relative path> TAB <file sha256 hex> LF``. The lock file and ``.gitattributes`` at the
bundle root belong to no skill and are not hashed. Entries that match ``IGNORED_PATTERNS`` (Python bytecode caches,
written when a skill script runs in this checkout) are left out of the hash, of patches and of every copy.

Front matter rule (checked on every ``SKILL.md``, separate from the hash): the first line is ``---``, a later
line that is exactly ``---`` closes the block, and top-level ``name:`` and ``description:`` keys each have a
non-empty value (inline, quoted, or a ``>`` or ``|`` block scalar followed by a non-blank indented line).
A value must also be valid YAML as a strict parser reads it (Pi drops the whole skill otherwise): an unquoted
scalar must not contain ``: `` or `` #``, a quoted scalar must close and use legal escapes, a flow list or map must
close, and a key must not repeat. It is a line-based check. ``invalid-front-matter`` names the slug and each
missing, empty or invalid item.

Release package audit: the release build refuses a package that holds a credential, a secret file or runtime state
(``repos/hagibuild/pybuild/package_audit.py``). ``verify`` and ``audit`` call that same library on the files that
would ship (``pybuild.built_in_skills.audit_bundle``), so a skill the build would refuse is refused here first, with the
same rule id (for example ``content.credential-key``) and the same reviewed exceptions
(``repos/hagibuild/deployment/package-audit-allowlist.yml``). The rules are not copied into this repository. The Build
Tools checkout is ``../hagibuild`` unless ``--hagibuild`` or the ``HAGIBUILD_DIR`` environment variable names another.
``update`` and ``sync-hagi`` run the same audit on the staged copy before they write anything, so a credential in upstream
never reaches ``content/`` or the lock (``--force`` does not skip it).

The release build (``repos/hagibuild/pybuild/built_in_skills.py``) implements the same rules and checks.
``tests/test_built_in_skills.py`` pins the hash rule to a literal value and runs one shared fixture of front
matter texts, so the two cannot drift apart silently.
"""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from dataclasses import dataclass
from pathlib import Path

CONTENT_DIR = Path(__file__).resolve().parent.parent / "content"
HAGIBUILD_ENV = "HAGIBUILD_DIR"
DEFAULT_HAGIBUILD_DIR = Path(__file__).resolve().parent.parent.parent / "hagibuild"
LOCK_FILE_NAME = "built-in-skills.lock.json"
SKILL_FILE_NAME = "SKILL.md"
# Local run leftovers inside a skill folder: a file or folder whose name matches is never part of the skill. The same
# list is in ``repos/hagibuild/pybuild/built_in_skills.py``; keep the two equal.
IGNORED_PATTERNS = ("__pycache__", "*.pyc")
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
    for relative, path in sorted(_files_of(skill_dir).items()):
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


KIT_DIRECTIVE_MAX_LENGTH = 4000


def _kit_directive_findings(label: str, directive: object, shown: str) -> list[Finding]:
    """Validate the optional ``directive`` of a kit.json: the text the server adds to the system message when the kit is declared."""
    if not isinstance(directive, str) or not directive.strip():
        return [Finding(label, KIND_KIT_FILE_INVALID, f"kit id {shown}: directive must be a non-empty string")]
    if len(directive) > KIT_DIRECTIVE_MAX_LENGTH:
        return [Finding(label, KIND_KIT_FILE_INVALID, f"kit id {shown}: directive is {len(directive)} characters, over the {KIT_DIRECTIVE_MAX_LENGTH} character limit")]
    return []


KIT_MATCH_KEYS = frozenset({"terms", "phrases", "notTerms", "scenarios", "phases", "minHits"})
KIT_MATCH_MAX_ENTRIES = 80
KIT_MATCH_MAX_LENGTH = 64
KIT_MATCH_MIN_HITS_MAX = 10
# What the server's prompt tokenizer can produce as one token: an ASCII word, or 2 to 4 Chinese characters.
_KIT_MATCH_TERM_PATTERN = re.compile(r"^(?:[a-z0-9][a-z0-9\-\.]*|[\u3400-\u9fff]{2,4})$")
# Scenario keys and proposal phases are lowercase labels the server attaches to a session (never message text).
_KIT_MATCH_KEY_PATTERN = re.compile(r"^[a-z0-9][a-z0-9._-]*$")


def _kit_match_findings(label: str, match: object, shown: str) -> list[Finding]:
    """Validate the optional ``match`` block of a kit.json: bilingual prompt rules for kits that have no file signature."""

    def bad(message: str) -> list[Finding]:
        return [Finding(label, KIND_KIT_FILE_INVALID, f"kit id {shown}: match {message}")]

    if not isinstance(match, dict):
        return bad("must be an object")
    findings: list[Finding] = []
    unknown = sorted(set(match) - KIT_MATCH_KEYS)
    if unknown:
        findings.extend(bad(f"has unknown keys {unknown}"))
    counts: dict[str, int] = {}
    for key in ("terms", "phrases", "notTerms", "scenarios", "phases"):
        if key not in match:
            counts[key] = 0
            continue
        entries = match[key]
        if not isinstance(entries, list) or not all(isinstance(entry, str) for entry in entries):
            findings.extend(bad(f"{key} must be a list of strings"))
            counts[key] = 0
            continue
        if len(entries) > KIT_MATCH_MAX_ENTRIES:
            findings.extend(bad(f"{key} lists more than {KIT_MATCH_MAX_ENTRIES} entries"))
        seen: set[str] = set()
        for entry in entries:
            if not entry or entry != entry.strip() or entry != entry.lower() or len(entry) > KIT_MATCH_MAX_LENGTH:
                findings.extend(bad(f"{key} entry {entry!r} must be non-empty, trimmed, lowercase and at most {KIT_MATCH_MAX_LENGTH} characters"))
            elif key == "terms" and not _KIT_MATCH_TERM_PATTERN.match(entry):
                findings.extend(bad(f"terms entry {entry!r} must be one ASCII word or 2 to 4 Chinese characters (use phrases for anything longer)"))
            elif key in ("scenarios", "phases") and not _KIT_MATCH_KEY_PATTERN.match(entry):
                findings.extend(bad(f"{key} entry {entry!r} must be a lowercase label of letters, digits, '.', '_' or '-'"))
            elif key == "phrases" and len(entry) < 2:
                findings.extend(bad(f"phrases entry {entry!r} is too short"))
            elif entry in seen:
                findings.extend(bad(f"{key} entry {entry!r} is listed twice"))
            else:
                seen.add(entry)
        counts[key] = len(entries)
    # Each of scenarios and phases can add at most one hit, however many labels it lists.
    positive = counts["terms"] + counts["phrases"] + (1 if counts["scenarios"] else 0) + (1 if counts["phases"] else 0)
    if positive == 0:
        findings.extend(bad("needs at least one entry in terms, phrases, scenarios or phases"))
    min_hits = match.get("minHits", 2)
    if isinstance(min_hits, bool) or not isinstance(min_hits, int) or not 1 <= min_hits <= KIT_MATCH_MIN_HITS_MAX:
        findings.extend(bad(f"minHits must be an integer from 1 to {KIT_MATCH_MIN_HITS_MAX}"))
    elif positive and min_hits > positive:
        findings.extend(bad(f"minHits {min_hits} is more than the {positive} hits reachable from terms, phrases, scenarios and phases"))
    return findings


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

    if "tags" in data:
        tags = data["tags"]
        if not isinstance(tags, list) or not all(isinstance(tag, str) for tag in tags):
            findings.append(Finding(label, KIND_KIT_FILE_INVALID, f"kit id {shown}: tags must be a list of tag strings"))
        else:
            seen_tags: set[str] = set()
            for tag in tags:
                if not _KIT_ID_PATTERN.match(tag) or len(tag) > KIT_ID_MAX_LENGTH:
                    findings.append(
                        Finding(
                            label,
                            KIND_KIT_FILE_INVALID,
                            f"kit id {shown}: tag {tag!r} is not lowercase kebab-case of at most {KIT_ID_MAX_LENGTH} characters",
                        )
                    )
                elif tag in seen_tags:
                    findings.append(Finding(label, KIND_KIT_FILE_INVALID, f"kit id {shown}: tag {tag!r} is listed twice"))
                else:
                    seen_tags.add(tag)

    if "directive" in data:
        findings.extend(_kit_directive_findings(label, data["directive"], shown))

    if "match" in data:
        findings.extend(_kit_match_findings(label, data["match"], shown))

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


class BuildToolsUnavailable(ValueError):
    """The Build Tools library that holds the release package audit cannot be loaded."""


def _load_build_tools(hagibuild: Path | None) -> object:
    """Import ``pybuild.built_in_skills`` from the Build Tools checkout. Raises ``BuildToolsUnavailable``."""
    folder = Path(hagibuild or os.environ.get(HAGIBUILD_ENV) or DEFAULT_HAGIBUILD_DIR).resolve()
    if not (folder / "pybuild" / "built_in_skills.py").is_file():
        raise BuildToolsUnavailable(
            f"Build Tools checkout not found at {folder}; clone repos/hagibuild beside this repository "
            f"or pass --hagibuild / set {HAGIBUILD_ENV}"
        )
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))
    try:
        import pybuild.built_in_skills as library  # type: ignore[import-not-found]
    except ImportError as error:
        raise BuildToolsUnavailable(f"cannot import the Build Tools library from {folder}: {error} (PyYAML is required)") from error
    if Path(library.__file__).resolve().parent.parent != folder:
        raise BuildToolsUnavailable(f"another pybuild package is already loaded from {Path(library.__file__).resolve().parent.parent}")
    return library


def audit_findings(root: Path = CONTENT_DIR, hagibuild: Path | None = None) -> list[Finding]:
    """Return every release package audit finding of the files under ``root`` that would ship. Writes nothing.

    ``slug`` is the entry name as it appears inside a package and ``kind`` the audit rule id. Raises
    ``BuildToolsUnavailable`` when the Build Tools library cannot be loaded."""
    library = _load_build_tools(hagibuild)
    try:
        result = library.audit_bundle(root)
    except library.package_audit.PackageAuditError as error:
        raise BuildToolsUnavailable(str(error)) from error
    return [Finding(item.entry, item.rule, "release package audit") for item in result.findings]


def require_clean_skill_folder(folder: Path, slug: str, hagibuild: Path | None = None) -> None:
    """Raise ``ValueError`` when the folder, about to become ``content/<slug>``, would fail the release package audit.

    Run on the staged copy before anything is written, so a credential in upstream never reaches ``content/`` or
    the lock. The message names entry paths and rule ids only, never a value. There is no override: a reviewed false
    positive goes into ``repos/hagibuild/deployment/package-audit-allowlist.yml``. Raises ``BuildToolsUnavailable``
    (a ``ValueError`` subclass) when the Build Tools library cannot be loaded, so nothing is written unchecked."""
    library = _load_build_tools(hagibuild)
    prefix = f"lib/{library.PACKAGED_RELATIVE.as_posix()}/{slug}"
    try:
        result = library.package_audit.audit_directory(folder, entry_prefix=prefix)
    except library.package_audit.PackageAuditError as error:
        raise BuildToolsUnavailable(str(error)) from error
    if not result.passed:
        raise ValueError(
            f"{slug} would fail the release package audit, nothing was written:\n"
            + library.package_audit.folder_audit_message(result)
            + "\nFix the source, or review the entry into repos/hagibuild/deployment/package-audit-allowlist.yml"
        )


HAGI_SLUG = "hagi"
HAGI_CLI_PATH = "skills/hagi"
HAGI_CLI_REPOSITORY = "HagiCode-org/cli"


def sync_hagi(cli_repo: Path, ref: str = "HEAD", root: Path = CONTENT_DIR, hagibuild: Path | None = None) -> str:
    """Copy ``skills/hagi`` of ``cli_repo`` at ``ref`` into ``root/hagi`` and refresh its lock entry.

    The folder is read from the committed tree (``git archive``), never from the working tree, so uncommitted
    edits cannot reach the copy and the lock ``ref`` always names a commit that holds the copied bytes. Only
    ``root/hagi`` and the ``hagi`` lock entry change; every other entry and the lock file layout stay as they
    are. The copy must pass the release package audit before anything is written (``require_clean_skill_folder``).
    Returns the full commit the copy was taken from.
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
        require_clean_skill_folder(fresh, HAGI_SLUG, hagibuild)
        target = root / HAGI_SLUG
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(fresh, target, ignore=shutil.ignore_patterns(*IGNORED_PATTERNS))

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


# --- Upstream tracking and update -------------------------------------------------------------------------------
#
# A skill whose lock source is ``github`` is a copy of ``<repository>/<path>`` at ``ref``, plus local changes. The
# local changes live OUTSIDE ``content/`` in ``patches/<slug>/`` (never published, never hashed) so an update can
# replay them on a newer upstream. Layout, applied in this order to the fresh upstream copy:
#
#   exclude.txt   one path per line (file or folder, relative to the skill folder, ``#`` starts a comment): left out
#   local.patch   one unified diff (``git diff --no-index --no-prefix``, applied with ``git apply -p1``): edited files
#   crlf.txt      one path per line: files converted from LF to CRLF after the diff (a launcher kept in CRLF, say)
#   files/        a tree copied over the result: added files and whole-file replacements (binary files)
#
# ``capture-patches`` derives that layout from the current folder against upstream at the locked ref, and proves it
# reproduces the locked content hash. ``update`` fetches a newer upstream commit, replays the layout, and rewrites
# the folder and the lock entry. Remotes are ``https://github.com/<repository>.git``; ``BUILT_IN_SKILLS_GIT_BASE``
# replaces the ``https://github.com/`` prefix (the tests point it at local repositories).
PATCHES_DIR = Path(__file__).resolve().parent.parent / "patches"
GIT_BASE_ENV = "BUILT_IN_SKILLS_GIT_BASE"
DEFAULT_GIT_BASE = "https://github.com/"
PATCH_EXCLUDE_FILE = "exclude.txt"
PATCH_DIFF_FILE = "local.patch"
PATCH_CRLF_FILE = "crlf.txt"
PATCH_OVERLAY_DIR = "files"
GIT_TIMEOUT_SECONDS = 300
PLUGIN_MANIFEST_PATH = ".claude-plugin/plugin.json"
_COMMIT_PATTERN = re.compile(r"^[0-9a-f]{40}$")

STATE_UP_TO_DATE = "up-to-date"
STATE_BEHIND = "behind"
STATE_REMOVED = "upstream-path-missing"
STATE_ERROR = "error"


@dataclass(frozen=True)
class UpstreamStatus:
    slug: str
    repository: str
    current: str
    latest: str
    state: str
    detail: str = ""


@dataclass(frozen=True)
class UpdateResult:
    slug: str
    old_ref: str
    new_ref: str
    old_hash: str
    new_hash: str
    changes: list[str]
    notes: list[str]
    written: bool


def _git(*args: str, cwd: Path | None = None, data: bytes | None = None) -> subprocess.CompletedProcess:
    """Run git with prompts off and no end-of-line conversion; raise ``CalledProcessError`` on failure."""
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    return subprocess.run(
        ["git", "-c", "core.autocrlf=false", *args],
        cwd=cwd, input=data, env=env, check=True, capture_output=True, timeout=GIT_TIMEOUT_SECONDS,
    )


def _git_error(error: Exception) -> str:
    detail = getattr(error, "stderr", None) or str(error)
    if isinstance(detail, bytes):
        detail = detail.decode(errors="replace")
    return detail.strip() or error.__class__.__name__


def _remote_url(repository: str) -> str:
    return f"{os.environ.get(GIT_BASE_ENV, DEFAULT_GIT_BASE)}{repository}.git"


def _resolve_commit(repository: str, rev: str) -> str:
    if _COMMIT_PATTERN.match(rev):
        return rev
    out = _git("ls-remote", _remote_url(repository), rev).stdout.decode().splitlines()
    if not out:
        raise ValueError(f"{repository} has no ref {rev!r}")
    return out[0].split()[0]


def _fetch(gitdir: Path, repository: str, commits: list[str]) -> None:
    _git("init", "-q", str(gitdir))
    for commit in dict.fromkeys(commits):
        _git("fetch", "-q", "--depth", "1", _remote_url(repository), commit, cwd=gitdir)


def _tree_id(gitdir: Path, commit: str, path: str) -> str | None:
    spec = f"{commit}^{{tree}}" if path == "." else f"{commit}:{path}"
    try:
        return _git("rev-parse", "--verify", "-q", spec, cwd=gitdir).stdout.decode().strip() or None
    except subprocess.CalledProcessError:
        return None


def _extract_tree(gitdir: Path, commit: str, path: str, dest: Path) -> None:
    """Write ``path`` of ``commit`` into ``dest`` as stored blobs: no archive attributes, no end-of-line changes."""
    args = ["ls-tree", "-r", "-z", "--full-tree", commit]
    prefix = ""
    if path != ".":
        prefix = path.strip("/") + "/"
        args += ["--", prefix.rstrip("/")]
    entries: list[tuple[str, str, str]] = []
    for record in _git(*args, cwd=gitdir).stdout.split(b"\0"):
        if not record:
            continue
        meta, name_bytes = record.split(b"\t", 1)
        mode, kind, oid = meta.decode().split()
        name = name_bytes.decode("utf-8")
        if prefix and not name.startswith(prefix):
            continue
        if kind != "blob" or mode == "120000":
            raise ValueError(f"{name}: symlinks and submodules are not supported")
        entries.append((name[len(prefix):], mode, oid))
    if not entries:
        raise ValueError(f"path {path!r} is not in {commit[:12]}")
    data = _git("cat-file", "--batch", cwd=gitdir, data=("\n".join(oid for _, _, oid in entries) + "\n").encode()).stdout
    position = 0
    dest.mkdir(parents=True, exist_ok=True)
    for relative, mode, _ in entries:
        end = data.index(b"\n", position)
        size = int(data[position:end].split()[2])
        body = data[end + 1:end + 1 + size]
        position = end + 1 + size + 1
        target = dest / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(body)
        if mode == "100755":
            target.chmod(0o755)


def _stage_upstream(entry: dict, commit: str, work: Path) -> Path:
    source = entry["source"]
    gitdir, stage = work / "git", work / "stage"
    _fetch(gitdir, source["repository"], [commit])
    _extract_tree(gitdir, commit, source["path"], stage)
    return stage


def _is_ignored(relative: Path) -> bool:
    return any(fnmatch.fnmatch(part, pattern) for part in relative.parts for pattern in IGNORED_PATTERNS)


def _files_of(folder: Path) -> dict[str, Path]:
    """Every file of a skill folder by relative POSIX path, without the entries that match ``IGNORED_PATTERNS``."""
    return {
        path.relative_to(folder).as_posix(): path
        for path in sorted(folder.rglob("*"))
        if path.is_file() and not _is_ignored(path.relative_to(folder))
    }


def _safe_relative(root: Path, relative: str) -> Path:
    target = (root / relative).resolve()
    if root.resolve() not in target.parents:
        raise ValueError(f"{relative!r} points outside the skill folder")
    return target


def apply_local_patches(stage: Path, patch_dir: Path) -> list[str]:
    """Replay ``patch_dir`` (exclude, diff, crlf, then overlay) on ``stage``. Returns notes; raises ``ValueError``."""
    notes: list[str] = []
    if not patch_dir.is_dir():
        return notes
    exclude = patch_dir / PATCH_EXCLUDE_FILE
    if exclude.is_file():
        for raw in exclude.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            target = _safe_relative(stage, line)
            if target.is_dir():
                shutil.rmtree(target)
            elif target.is_file():
                target.unlink()
            else:
                notes.append(f"exclude {line}: not in upstream any more")
    diff = patch_dir / PATCH_DIFF_FILE
    if diff.is_file():
        try:
            _git("apply", "-p1", "-C1", "--whitespace=nowarn", str(diff.resolve()), cwd=stage)
        except subprocess.CalledProcessError as error:
            raise ValueError(
                f"{diff} no longer applies to upstream: {_git_error(error)}\n"
                f"Rework it: update {patch_dir.name} --no-patches, redo the edits in the folder, run capture-patches"
            ) from error
    crlf = patch_dir / PATCH_CRLF_FILE
    if crlf.is_file():
        for raw in crlf.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            target = _safe_relative(stage, line)
            if not target.is_file():
                notes.append(f"crlf {line}: not in upstream any more")
                continue
            data = target.read_bytes()
            if b"\r\n" in data:
                notes.append(f"crlf {line}: already CRLF upstream")
            else:
                target.write_bytes(data.replace(b"\n", b"\r\n"))
    overlay = patch_dir / PATCH_OVERLAY_DIR
    if overlay.is_dir():
        for relative, source in _files_of(overlay).items():
            target = _safe_relative(stage, relative)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
    return notes


def _github_entries(root: Path) -> dict[str, dict]:
    return {
        entry["slug"]: entry
        for entry in _read_lock(root)
        if isinstance(entry, dict) and isinstance(entry.get("source"), dict) and entry["source"].get("type") == "github"
    }


def check_upstream(root: Path = CONTENT_DIR, slugs: list[str] | None = None) -> list[UpstreamStatus]:
    """Compare each GitHub-sourced skill's locked ref with the upstream default branch. Writes nothing.

    A skill is ``behind`` only when its upstream path differs between the locked ref and the latest commit, so a new
    upstream commit elsewhere in the repository does not count. ``hagi`` is skipped unless named: ``sync-hagi`` owns it.
    """
    entries = _github_entries(root)
    chosen = slugs or [slug for slug in entries if slug != HAGI_SLUG]
    unknown = [slug for slug in chosen if slug not in entries]
    if unknown:
        raise ValueError(f"not a GitHub-sourced skill: {', '.join(unknown)}")
    by_repository: dict[str, list[dict]] = {}
    for slug in sorted(chosen):
        by_repository.setdefault(entries[slug]["source"]["repository"], []).append(entries[slug])

    rows: list[UpstreamStatus] = []
    for repository, group in by_repository.items():
        try:
            latest = _resolve_commit(repository, "HEAD")
            with tempfile.TemporaryDirectory() as tmp:
                gitdir = Path(tmp)
                _fetch(gitdir, repository, [latest, *(entry["source"]["ref"] for entry in group)])
                for entry in group:
                    source = entry["source"]
                    current_tree = _tree_id(gitdir, source["ref"], source["path"])
                    latest_tree = _tree_id(gitdir, latest, source["path"])
                    if latest_tree is None:
                        state, detail = STATE_REMOVED, f"{source['path']} is not in upstream HEAD"
                    elif latest_tree == current_tree:
                        state = STATE_UP_TO_DATE
                        detail = "" if latest == source["ref"] else "upstream HEAD moved, this path did not"
                    else:
                        state, detail = STATE_BEHIND, ""
                    rows.append(UpstreamStatus(entry["slug"], repository, source["ref"], latest, state, detail))
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired, ValueError, OSError) as error:
            rows.extend(
                UpstreamStatus(entry["slug"], repository, entry["source"]["ref"], "", STATE_ERROR, _git_error(error))
                for entry in group
            )
    return sorted(rows, key=lambda row: row.slug)


def _diff_folders(old: Path, new: Path) -> list[str]:
    old_files, new_files = _files_of(old) if old.is_dir() else {}, _files_of(new)
    changes = [f"A {name}" for name in sorted(new_files.keys() - old_files.keys())]
    changes += [f"D {name}" for name in sorted(old_files.keys() - new_files.keys())]
    changes += [
        f"M {name}" for name in sorted(old_files.keys() & new_files.keys())
        if old_files[name].read_bytes() != new_files[name].read_bytes()
    ]
    return changes


def _front_matter_version(text: str) -> str | None:
    lines = text.splitlines()
    if not lines or lines[0].strip() != _FRONT_MATTER_DELIMITER:
        return None
    for line in lines[1:]:
        if line.strip() == _FRONT_MATTER_DELIMITER:
            break
        match = re.match(r"^\s*version:\s*[\"']?([^\"'\s#]+)", line)
        if match:
            return match.group(1)
    return None


def _plugin_version(gitdir: Path, commit: str) -> str | None:
    """The ``version`` of the repository's ``.claude-plugin/plugin.json`` at ``commit``, or None."""
    try:
        data = json.loads(_git("show", f"{commit}:{PLUGIN_MANIFEST_PATH}", cwd=gitdir).stdout)
    except (subprocess.CalledProcessError, ValueError):
        return None
    version = data.get("version") if isinstance(data, dict) else None
    return version if isinstance(version, str) and version.strip() else None


def _new_version(entry: dict, commit: str, skill_md_text: str, gitdir: Path) -> tuple[str | None, str]:
    """Pick the lock ``version`` for the new copy and say where it came from.

    Order: a ``version:`` in the new ``SKILL.md`` front matter; the new short commit when the current version is the
    current short commit; the upstream repository's ``.claude-plugin/plugin.json`` version. None keeps the old value.
    """
    source = entry["source"]
    version = _front_matter_version(skill_md_text)
    if version is not None:
        return version, "SKILL.md"
    if entry["version"] == source["ref"][:7]:
        return commit[:7], "short commit"
    version = _plugin_version(gitdir, commit)
    if version is not None:
        return version, PLUGIN_MANIFEST_PATH
    return None, ""


def update_skill(
    root: Path, slug: str, rev: str | None = None, patches: Path = PATCHES_DIR,
    dry_run: bool = False, use_patches: bool = True, force: bool = False, hagibuild: Path | None = None,
) -> UpdateResult:
    """Replace ``root/slug`` with upstream at ``rev`` (default: upstream HEAD) plus ``patches/<slug>``, refresh the lock.

    The version comes from `_new_version`. Nothing is written until the new copy exists, passes the front matter rule
    (unless ``force``) and passes the release package audit (``force`` does not skip it), so a patch that no longer
    applies or a credential in upstream leaves the folder and the lock untouched.
    """
    lock_path = root / LOCK_FILE_NAME
    lock = json.loads(lock_path.read_text(encoding="utf-8"))
    entry = next((item for item in lock["skills"] if item.get("slug") == slug), None)
    if entry is None:
        raise ValueError(f"no lock entry for {slug!r}")
    source = entry["source"]
    if source.get("type") != "github":
        raise ValueError(f"{slug} is an own skill (source local): edit its folder directly")
    if slug == HAGI_SLUG:
        raise ValueError("hagi is copied from the CLI repository: use sync-hagi")
    commit = _resolve_commit(source["repository"], rev or "HEAD")
    with tempfile.TemporaryDirectory() as tmp:
        stage = _stage_upstream(entry, commit, Path(tmp))
        notes = apply_local_patches(stage, patches / slug) if use_patches else []
        skill_md = stage / SKILL_FILE_NAME
        if not skill_md.is_file():
            raise ValueError(f"{SKILL_FILE_NAME} is missing in upstream {source['path']} at {commit[:12]}")
        text = skill_md.read_text(encoding="utf-8", errors="replace")
        problems = front_matter_problems(text)
        if problems and not force:
            raise ValueError(
                f"{SKILL_FILE_NAME} breaks the front matter rule: {'; '.join(problems)}. "
                f"Fix it with a patch in patches/{slug}/, or rerun with --force and run capture-patches afterwards"
            )
        require_clean_skill_folder(stage, slug, hagibuild)
        new_hash = content_hash(stage)
        changes = _diff_folders(root / slug, stage)
        version, origin = _new_version(entry, commit, text, Path(tmp) / "git")
        if version is not None and version != entry["version"]:
            notes.append(f"version {entry['version']} -> {version} (from {origin})")
        elif version is None and commit != source["ref"]:
            notes.append(f"version stays {entry['version']}: set it by hand if upstream versions this skill")
        result = UpdateResult(slug, source["ref"], commit, entry["contentHash"], new_hash, changes, notes, not dry_run)
        if dry_run:
            return result
        target = root / slug
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(stage, target, ignore=shutil.ignore_patterns(*IGNORED_PATTERNS))
    entry["source"] = {**source, "ref": commit}
    entry["contentHash"] = new_hash
    if version is not None:
        entry["version"] = version
    lock_path.write_text(json.dumps(lock, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return result


def _collapse_excluded(excluded: set[str], upstream: set[str]) -> list[str]:
    """List excluded files, folding a folder in when every upstream file under it is excluded."""
    folded: set[str] = set()
    for name in sorted(excluded):
        top = name
        parts = name.split("/")
        for depth in range(1, len(parts)):
            folder = "/".join(parts[:depth])
            if all(other in excluded for other in upstream if other.startswith(folder + "/")):
                top = folder + "/"
                break
        folded.add(top)
    return sorted(folded)


def capture_patches(root: Path, slug: str, patches: Path = PATCHES_DIR) -> str:
    """Derive ``patches/<slug>/`` from the folder versus upstream at the locked ref and prove it replays to the lock hash.

    Returns a one-line summary. Raises ``ValueError`` when the layout cannot reproduce the locked content.
    """
    entry = _github_entries(root).get(slug)
    if entry is None:
        raise ValueError(f"{slug} has no GitHub source")
    folder = root / slug
    local = _files_of(folder)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        stage = _stage_upstream(entry, entry["source"]["ref"], work)
        upstream = _files_of(stage)
        removed = set(upstream) - set(local)
        added = set(local) - set(upstream)
        edited = {name for name in set(upstream) & set(local) if upstream[name].read_bytes() != local[name].read_bytes()}
        target = patches / slug

        def build(as_diff: set[str], as_crlf: set[str]) -> Path:
            """Write the layout into ``work/layout``: ``as_diff`` as diffs, ``as_crlf`` as conversions, other edits as overlay."""
            layout = work / "layout"
            shutil.rmtree(layout, ignore_errors=True)
            layout.mkdir()
            overlay = added | (edited - as_diff - as_crlf)
            if as_crlf:
                (layout / PATCH_CRLF_FILE).write_text("\n".join(sorted(as_crlf)) + "\n", encoding="utf-8")
            if removed:
                (layout / PATCH_EXCLUDE_FILE).write_text(
                    "\n".join(_collapse_excluded(removed, set(upstream))) + "\n", encoding="utf-8"
                )
            if as_diff:
                sides = work / "sides"
                shutil.rmtree(sides, ignore_errors=True)
                for name in sorted(as_diff):
                    for side, files in (("a", upstream), ("b", local)):
                        (sides / side / name).parent.mkdir(parents=True, exist_ok=True)
                        shutil.copyfile(files[name], sides / side / name)
                env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
                proc = subprocess.run(
                    ["git", "-c", "core.autocrlf=false", "diff", "--no-index", "--no-prefix", "a", "b"],
                    cwd=sides, env=env, capture_output=True, timeout=GIT_TIMEOUT_SECONDS,
                )
                if proc.returncode not in (0, 1):
                    raise ValueError(f"git diff failed: {proc.stderr.decode(errors='replace').strip()}")
                (layout / PATCH_DIFF_FILE).write_bytes(proc.stdout)
            for name in sorted(overlay):
                (layout / PATCH_OVERLAY_DIR / name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(local[name], layout / PATCH_OVERLAY_DIR / name)
            return layout

        def replays(layout: Path) -> bool:
            replay = work / "replay"
            shutil.rmtree(replay, ignore_errors=True)
            shutil.copytree(stage, replay)
            try:
                apply_local_patches(replay, layout)
            except ValueError:
                return False
            return content_hash(replay) == entry["contentHash"]

        if not (removed or added or edited):
            if target.exists():
                shutil.rmtree(target)
            return f"{slug}: no local changes"
        crlf_only = {
            name for name in edited
            if b"\r" not in upstream[name].read_bytes()
            and local[name].read_bytes() == upstream[name].read_bytes().replace(b"\n", b"\r\n")
        }
        text_edits = {
            name for name in edited - crlf_only
            if b"\0" not in upstream[name].read_bytes() + local[name].read_bytes()
        }
        layout = build(text_edits, crlf_only)
        if not replays(layout):
            layout = build(set(), crlf_only)
            if not replays(layout):
                raise ValueError(f"{slug}: the folder does not match upstream at the locked ref plus its local changes")
        if target.exists():
            shutil.rmtree(target)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(layout, target)
        kind = "with diff" if (target / PATCH_DIFF_FILE).is_file() else "no diff"
    return f"{slug}: {len(removed)} left out, {len(edited)} edited, {len(added)} added ({kind})"


def _add_hagibuild_option(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--hagibuild",
        type=Path,
        default=None,
        help=f"Build Tools checkout that holds the release package audit (default: ${HAGIBUILD_ENV}, else ../hagibuild)",
    )


def _add_root_option(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--content",
        type=Path,
        default=CONTENT_DIR,
        help="folder to check (default: content/ beside this script)",
    )


def _add_patches_option(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--patches", type=Path, default=PATCHES_DIR, help="folder of per-skill patches (default: patches/)")


def _run_check_upstream(root: Path, slugs: list[str], strict: bool, as_json: bool) -> int:
    rows = check_upstream(root, slugs or None)
    if as_json:
        print(json.dumps([row.__dict__ for row in rows], indent=2, ensure_ascii=False))
    else:
        width = max((len(row.slug) for row in rows), default=4)
        for row in rows:
            latest = row.latest[:10] or "-"
            detail = f"  {row.detail}" if row.detail else ""
            print(f"{row.slug:<{width}}  {row.current[:10]}  {latest:<10}  {row.state}{detail}")
        behind = [row.slug for row in rows if row.state == STATE_BEHIND]
        print(f"{len(rows)} checked, {len(behind)} behind, {sum(row.state == STATE_ERROR for row in rows)} errors")
        for slug in behind:
            print(f"  python3 scripts/built_in_skills.py update {slug} --dry-run")
    if any(row.state == STATE_ERROR for row in rows):
        return 2
    return 1 if strict and any(row.state in (STATE_BEHIND, STATE_REMOVED) for row in rows) else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify content/ against its lock file, or print a skill's hash.")
    commands = parser.add_subparsers(dest="command", required=True)
    verify_parser = commands.add_parser(
        "verify", help="exit 1 and name each offending slug on any mismatch, or any release package audit finding"
    )
    _add_root_option(verify_parser)
    _add_hagibuild_option(verify_parser)
    audit_parser = commands.add_parser(
        "audit", help="run only the release package audit of the Build Tools on the files that would ship"
    )
    _add_root_option(audit_parser)
    _add_hagibuild_option(audit_parser)
    hash_parser = commands.add_parser("hash", help="print the sha256 content hash of one skill folder")
    _add_root_option(hash_parser)
    hash_parser.add_argument("slug", help="skill folder name, for example visualise")
    sync_parser = commands.add_parser(
        "sync-hagi", help="copy skills/hagi from a commit of the CLI repository and refresh its lock entry"
    )
    _add_root_option(sync_parser)
    _add_hagibuild_option(sync_parser)
    sync_parser.add_argument("--cli", type=Path, required=True, help="path to the CLI repository (repos/cli)")
    sync_parser.add_argument("--ref", default="HEAD", help="CLI commit to copy from (default: HEAD)")
    check_parser = commands.add_parser(
        "check-upstream", help="list skills whose upstream path changed since the locked ref (writes nothing)"
    )
    _add_root_option(check_parser)
    check_parser.add_argument("slugs", nargs="*", help="skills to check (default: every GitHub-sourced skill but hagi)")
    check_parser.add_argument("--strict", action="store_true", help="exit 1 when any skill is behind")
    check_parser.add_argument("--json", action="store_true", help="print JSON instead of a table")
    update_parser = commands.add_parser(
        "update", help="replace a skill with upstream plus its patches/<slug>/ changes and refresh its lock entry"
    )
    _add_root_option(update_parser)
    _add_hagibuild_option(update_parser)
    _add_patches_option(update_parser)
    update_parser.add_argument("slug")
    update_parser.add_argument("--ref", help="upstream commit, branch or tag (default: upstream HEAD)")
    update_parser.add_argument("--dry-run", action="store_true", help="show what would change and write nothing")
    update_parser.add_argument("--no-patches", action="store_true", help="copy upstream as is, without patches/<slug>/")
    update_parser.add_argument("--force", action="store_true", help="write even when SKILL.md breaks the front matter rule")
    capture_parser = commands.add_parser(
        "capture-patches", help="write patches/<slug>/ from the folder versus upstream at the locked ref"
    )
    _add_root_option(capture_parser)
    _add_patches_option(capture_parser)
    capture_parser.add_argument("slugs", nargs="*")
    capture_parser.add_argument("--all", action="store_true", help="every GitHub-sourced skill but hagi")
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
            commit = sync_hagi(args.cli, args.ref, root, args.hagibuild)
        except (subprocess.CalledProcessError, ValueError, OSError) as error:
            detail = getattr(error, "stderr", None) or str(error)
            if isinstance(detail, bytes):
                detail = detail.decode(errors="replace")
            print(f"sync-hagi failed: {detail.strip()}", file=sys.stderr)
            return 2
        print(f"hagi synced from {HAGI_CLI_REPOSITORY} {commit[:12]}")
        # fall through to verify, so a sync never leaves the folder in a state the release build would refuse

    try:
        if args.command == "check-upstream":
            return _run_check_upstream(root, args.slugs, args.strict, args.json)
        if args.command == "capture-patches":
            slugs = sorted(s for s in _github_entries(root) if s != HAGI_SLUG) if args.all else args.slugs
            if not slugs:
                print("name at least one skill, or pass --all", file=sys.stderr)
                return 2
            for slug in slugs:
                print(capture_patches(root, slug, args.patches))
            return 0
        if args.command == "update":
            result = update_skill(root, args.slug, args.ref, args.patches, args.dry_run, not args.no_patches, args.force, args.hagibuild)
            same = result.new_hash == result.old_hash
            print(f"{result.slug}: {result.old_ref[:12]} -> {result.new_ref[:12]}, content {'unchanged' if same else 'changes'}")
            for change in result.changes:
                print(f"  {change}")
            for note in result.notes:
                print(f"  note: {note}")
            if args.dry_run:
                print(f"dry run: nothing written (new hash {result.new_hash})")
                return 0
            print("lock entry refreshed; review THIRD-PARTY-NOTICES.md if upstream changed its license; nothing is committed")
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, ValueError, OSError) as error:
        print(f"{args.command} failed: {_git_error(error)}", file=sys.stderr)
        return 2

    findings = [] if args.command == "audit" else verify(root)
    audit_note = ""
    try:
        audit = audit_findings(root, args.hagibuild)
        audit_note = " and pass the release package audit"
    except BuildToolsUnavailable as error:
        for finding in sorted(findings, key=lambda item: (item.slug, item.kind)):
            detail = f" ({finding.detail})" if finding.detail else ""
            print(f"{finding.slug}: {finding.kind}{detail}", file=sys.stderr)
        print(f"release package audit could not run: {error}", file=sys.stderr)
        # Findings of the checks that did run are the more specific result; without any, the missing audit is the error.
        return 1 if findings else 2
    findings = [*findings, *audit]
    if findings:
        for finding in sorted(findings, key=lambda item: (item.slug, item.kind)):
            detail = f" ({finding.detail})" if finding.detail else ""
            print(f"{finding.slug}: {finding.kind}{detail}", file=sys.stderr)
        print(f"built-in skills {args.command} failed: {len(findings)} problem(s)", file=sys.stderr)
        return 1
    if args.command == "audit":
        print("built-in skills audit passed: the files that would ship pass the release package audit")
    else:
        print(f"built-in skills verify passed: {len(_folder_slugs(root))} skill folders match the lock file{audit_note}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

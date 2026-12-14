---
name: shell-scripting
description: >
  Write robust Bash and POSIX sh scripts: strict mode and its caveats, quoting, arrays, traps and cleanup,
  argument parsing, shellcheck, portability, idempotent steps, and when to switch to a real language.
  Use when the user asks to write, fix or review a shell script or CI shell step, asks why a script
  breaks on spaces or filenames, wants cleanup on failure, or asks whether a script should become Python or Go.
---

# Shell scripting

## Purpose

Make small automation scripts predictable: they stop on errors, handle odd filenames, clean up after themselves, and can be run twice safely. Shell is excellent for gluing commands together and poor for complex data, so this skill also says when to stop.

## When to use

- Writing a script for build, deploy, bootstrap, file maintenance or CI glue.
- Reviewing a script that fails on spaces in paths, leaves temporary files, or misreports success.
- Choosing between `bash`, `sh` and a general-purpose language.

## Core principles

1. **Use strict mode, and know its limits.** `set -Eeuo pipefail` catches many errors, but `set -e` is ignored inside `if` conditions, `&&`/`||` chains except the last command, and command substitutions in some contexts. Check every step's status explicitly where it matters.
2. **Quote every expansion.** `"$var"`, `"$@"`, `"${files[@]}"`. Unquoted variables split on spaces and expand globs.
3. **Never parse `ls`.** Iterate with globs, or `find ... -print0` with `while IFS= read -r -d '' f`.
4. **Clean up with a trap.** Create temporary files with `mktemp`, and remove them in a function registered with `trap ... EXIT`.
5. **Make steps idempotent.** Running the script twice should reach the same state: `mkdir -p`, `ln -sfn`, `cp` over an existing target, checks before creating resources.
6. **Write for the reader.** Name functions, use `local`, keep one command per line, and put usage text at the top.

## Workflow

1. Choose the interpreter: `#!/usr/bin/env bash` when you use arrays or `[[ ]]`; `#!/bin/sh` only when the script must run on minimal systems and you test it with a POSIX shell such as `dash`.
2. Start with the skeleton below. Parse arguments before doing any work.
3. Run `shellcheck script.sh` and fix warnings instead of disabling them. Use `shfmt` if the project uses it.
4. Test the script in a scratch directory, with file names containing spaces and newlines, and run it a second time to check idempotency.
5. Run it with `bash -x` for a trace when behaviour is unclear; remove the trace afterwards.

```bash
#!/usr/bin/env bash
set -Eeuo pipefail

usage() {
  cat <<'EOF'
Usage: sync-assets.sh [-n] SOURCE_DIR DEST_DIR
  -n  dry run: print actions without changing files
EOF
}

dry_run=0
while getopts ':nh' opt; do
  case "$opt" in
    n) dry_run=1 ;;
    h) usage; exit 0 ;;
    *) usage >&2; exit 2 ;;
  esac
done
shift $((OPTIND - 1))
[[ $# -eq 2 ]] || { usage >&2; exit 2; }
src=$1 dst=$2

tmp_dir=$(mktemp -d)
cleanup() { rm -rf -- "$tmp_dir"; }
trap cleanup EXIT

log() { printf '%s\n' "$*" >&2; }

[[ -d $src ]] || { log "source not found: $src"; exit 1; }
mkdir -p -- "$dst"

while IFS= read -r -d '' file; do
  rel=${file#"$src"/}
  if (( dry_run )); then
    log "would copy: $rel"
  else
    mkdir -p -- "$dst/$(dirname -- "$rel")"
    cp -p -- "$file" "$dst/$rel"
  fi
done < <(find "$src" -type f -print0)
```

## Quoting and data

- `printf '%s\n' "$value"` instead of `echo "$value"`; `echo` interprets some inputs differently across shells.
- Arrays exist only in bash and zsh: `args=(--verbose "$path"); cmd "${args[@]}"`. In POSIX sh use `set --` for the positional list.
- Use `[[ ... ]]` and `(( ... ))` in bash; use `[ ... ]` with quoted operands in POSIX sh.
- `$(...)` strips trailing newlines. Read multi-line output with `mapfile -t lines < <(cmd)` in bash.
- Declare `local` variables inside functions, and separate `local x; x=$(cmd)` so the exit status of `cmd` is not hidden by `local`.

## Traps, errors and exit codes

- `trap cleanup EXIT` runs on normal exit and on `set -e` failures. Add `INT TERM` only when the cleanup differs.
- Exit with distinct codes for usage (2), precondition failures (1) and success (0); document them.
- Send diagnostics to stderr (`>&2`), results to stdout, so the script can be piped.
- For a required command, check it once at startup: `command -v jq >/dev/null || { echo "jq is required" >&2; exit 1; }`.

## Portability

- Know your target: GNU and BSD `sed`, `find`, `date`, `readlink` and `stat` differ. Avoid GNU-only flags in scripts meant for macOS or BusyBox.
- Avoid `source` in POSIX sh; use `.`.
- Check the shell version when using newer features (`${var,,}`, associative arrays need bash 4+).
- Keep platform differences behind one function that detects the platform.

## Checklists

- [ ] Shebang matches the features used.
- [ ] `set -Eeuo pipefail` present; the caveats above were considered for each branch.
- [ ] Every variable expansion is quoted unless it is intentionally split.
- [ ] No output of `ls` is parsed.
- [ ] Temporary resources have a trap-based cleanup.
- [ ] Arguments validated; usage message exists.
- [ ] `shellcheck` is clean.
- [ ] Rerunning the script does no harm.
- [ ] No secrets printed, and no secrets passed as command-line arguments where they show up in process lists.

## When to switch to a real language

Move to Python, Go, or the project's main language when the script needs:

- structured data (JSON, YAML, XML) beyond a single `jq` filter;
- more than about 100 lines, or deep nested conditionals;
- unit tests, typed interfaces or a reusable library;
- cross-platform behaviour that requires many `if` branches;
- network clients with retries, timeouts and error classes.

Keep the shell wrapper thin when you move: it should only invoke the program.

## Common pitfalls

- `cd dir && rm *` without checking that `cd` succeeded.
- `for f in $(ls)` and `for f in $(find ...)`, which break on spaces.
- `rm -rf "$dir/"` when `$dir` is empty: guard with `: "${dir:?}"`.
- Relying on `set -e` inside a function called in an `if` condition.
- `[ $a = $b ]` with unquoted operands.
- Piping into `while` and expecting variables to survive after the loop; in bash the loop runs in a subshell unless you use process substitution.
- Writing secrets into logs with `set -x` active.

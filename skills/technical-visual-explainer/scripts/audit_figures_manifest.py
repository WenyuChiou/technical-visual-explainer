#!/usr/bin/env python3
"""Read-only visual preflight and palette auditor for `.paper/figures.yml`.

Boundary: research-hub owns authoritative figure/data hash & number reconciliation
(`supports_claims`, `key_numbers`); this tool owns print legibility, SVG/PDF/PNG/
draw.io preflight, and explicit role-palette color-blindness checks.

Requires PyYAML to read `.paper/figures.yml` (fails with exit code 2 if missing;
never silently skips). Never modifies `.paper/figures.yml`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import sys
import tempfile
from pathlib import Path
from typing import Any

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

from audit_paper_figure import PRINT_MIN_PT, audit_single_path  # noqa: E402
from check_palette import check_palette  # noqa: E402

EMBEDDED_SENTINELS = frozenset({
    "embedded-in-manuscript",
    "embedded-in-supporting-information",
    "embedded-in-presentation",
})
_RESERVED_NAMES = frozenset(
    {"con", "prn", "aux", "nul"} | {f"{p}{i}" for p in ("com", "lpt") for i in range(1, 10)}
)
_SUPPORTED_LINT_SUFFIXES = frozenset({".py", ".png", ".svg", ".pdf", ".drawio"})
_SHA256_RE = re.compile(r"^[a-fA-F0-9]{64}$")
_HASH_CHUNK_BYTES = 1024 * 1024
_REPARSE_ATTR = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)


def _stream_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(_HASH_CHUNK_BYTES)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def _is_link_or_reparse(path: Path) -> bool:
    try:
        st = path.lstat()
    except FileNotFoundError:
        return False
    return stat.S_ISLNK(st.st_mode) or bool(getattr(st, "st_file_attributes", 0) & _REPARSE_ATTR)


def _resolve_safe_relative(root: Path, rel: str) -> tuple[Path | None, str | None]:
    if not isinstance(rel, str) or not rel:
        return None, "empty or non-string relative path"
    if "\\" in rel or "\x00" in rel or "\n" in rel or "\r" in rel:
        return None, f"unsafe path characters or backslash: {rel!r}"
    if rel.startswith("/") or re.match(r"^[A-Za-z]:", rel):
        return None, f"absolute path not allowed: {rel!r}"
    parts = rel.split("/")
    for part in parts:
        if part in {"", ".", ".."} or part.endswith(".") or ":" in part:
            return None, f"unsafe relative path component in {rel!r}"
        if part.split(".", 1)[0].lower() in _RESERVED_NAMES:
            return None, f"reserved Windows filename in {rel!r}"
    root_resolved = root.resolve()
    if _is_link_or_reparse(root):
        return None, f"evidence root must not be a symlink or junction: {root}"
    cur = root_resolved
    for part in parts:
        cur = cur / part
        if _is_link_or_reparse(cur):
            return None, f"path traverses symlink or junction: {rel!r}"
    try:
        target_resolved = cur.resolve()
    except OSError as exc:
        return None, f"cannot resolve {rel!r}: {exc}"
    if not target_resolved.is_relative_to(root_resolved):
        return None, f"path escapes evidence root: {rel!r}"
    return target_resolved, None


def _default_evidence_root(manifest_path: Path) -> Path:
    parent = manifest_path.resolve().parent
    if parent.name == ".paper":
        return parent.parent
    return parent


def _emit(payload: dict[str, Any], *, as_json: bool) -> None:
    if as_json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return
    print(
        f"{payload['status']}: checked={payload['checked']} skipped={len(payload['skipped'])} "
        f"findings={payload['finding_count']} errors={payload['error_count']}"
    )
    for err in payload.get("errors", []):
        print(f"  ERROR: {err}", file=sys.stderr)
    for fig in payload.get("figures", []):
        if fig["status"] in {"FINDINGS", "ERROR"}:
            print(f"  [{fig['status']}] {fig['id']} ({fig.get('file', '')})")
            for f in fig.get("findings", []):
                print(f"    {f['code']}: {f['message']}")
            for e in fig.get("errors", []):
                print(f"    ERROR: {e}")


def _write_sidecar(path: Path, payload: dict[str, Any]) -> None:
    dest = path.expanduser().resolve()
    dest.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_p = tempfile.mkstemp(prefix=".figures_visual_audit.", suffix=".tmp", dir=str(dest.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
            fh.flush()
            os.fsync(fh.fileno())
        if _is_link_or_reparse(dest) or dest.is_dir():
            raise OSError("refused symlink or directory sidecar destination")
        os.replace(tmp_p, dest)
    except OSError:
        Path(tmp_p).unlink(missing_ok=True)
        raise


def audit_manifest(
    manifest_path: Path,
    *,
    evidence_root: Path | None = None,
    default_print_width: float = 7.0,
    default_min_print_pt: float = PRINT_MIN_PT,
    min_width: int = 900,
    check_declared_palettes: bool = True,
) -> tuple[dict[str, Any], int]:
    try:
        import yaml
    except ImportError:
        payload = {
            "status": "ERROR",
            "manifest": str(manifest_path),
            "checked": 0,
            "finding_count": 0,
            "error_count": 1,
            "errors": ["PyYAML is required to read .paper/figures.yml (install with: pip install pyyaml)"],
            "figures": [],
            "skipped": [],
        }
        return payload, 2

    mp = manifest_path.expanduser()
    if _is_link_or_reparse(mp) or not mp.is_file():
        return {
            "status": "ERROR",
            "manifest": str(manifest_path),
            "checked": 0,
            "finding_count": 0,
            "error_count": 1,
            "errors": [f"Manifest file missing or unsafe symlink: {manifest_path}"],
            "figures": [],
            "skipped": [],
        }, 2

    try:
        data = yaml.safe_load(mp.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as exc:
        return {
            "status": "ERROR",
            "manifest": str(manifest_path),
            "checked": 0,
            "finding_count": 0,
            "error_count": 1,
            "errors": [f"Unable to parse manifest YAML: {exc}"],
            "figures": [],
            "skipped": [],
        }, 2

    if not isinstance(data, dict):
        return {
            "status": "ERROR",
            "manifest": str(manifest_path),
            "checked": 0,
            "finding_count": 0,
            "error_count": 1,
            "errors": ["Manifest root must be a YAML mapping"],
            "figures": [],
            "skipped": [],
        }, 2

    raw_entries: list[tuple[str, Any]] = []
    errors: list[str] = []
    for grp_name in ("figures", "tables"):
        grp = data.get(grp_name)
        if grp is None:
            continue
        if not isinstance(grp, list):
            errors.append(f"`{grp_name}` must be a list")
            continue
        for item in grp:
            raw_entries.append((grp_name, item))

    root = evidence_root.expanduser().resolve() if evidence_root is not None else _default_evidence_root(mp)
    figures_out: list[dict[str, Any]] = []
    skipped_out: list[str] = []
    checked = 0
    total_findings = 0
    total_errors = len(errors)

    for grp_name, entry in raw_entries:
        if not isinstance(entry, dict):
            msg = f"Invalid non-mapping entry in `{grp_name}`"
            errors.append(msg)
            total_errors += 1
            continue

        fid = str(entry.get("id") or f"{grp_name}:unnamed")
        f_raw = str(entry.get("file") or "").strip()
        if f_raw in EMBEDDED_SENTINELS:
            skipped_out.append(f"{fid}: {f_raw}")
            figures_out.append({
                "id": fid,
                "group": grp_name,
                "file": f_raw,
                "status": "SKIPPED",
                "sha256_match": None,
                "palette_status": "SKIPPED",
                "findings": [],
                "skipped": [f"embedded sentinel ({f_raw})"],
                "errors": [],
            })
            continue

        entry_findings: list[dict[str, Any]] = []
        entry_skipped: list[str] = []
        entry_errors: list[str] = []
        sha_match: bool | None = None
        palette_status = "SKIPPED"
        ran_check = False

        safe_file, path_err = _resolve_safe_relative(root, f_raw)
        if path_err or safe_file is None:
            entry_errors.append(f"Unsafe figure path: {path_err}")
        elif not safe_file.is_file():
            entry_errors.append(f"Figure file not found: {f_raw}")
        else:
            expected_sha = entry.get("figure_sha256")
            if expected_sha is not None and str(expected_sha).strip():
                sha_norm = str(expected_sha).strip().lower()
                if not _SHA256_RE.match(sha_norm):
                    entry_errors.append(f"Invalid figure_sha256 format for {fid}: {expected_sha!r}")
                    sha_match = False
                else:
                    actual_sha = _stream_sha256(safe_file)
                    if actual_sha != sha_norm:
                        entry_errors.append(
                            f"FIG_HASH_MISMATCH: expected {sha_norm}, got {actual_sha} ({f_raw})"
                        )
                        sha_match = False
                    else:
                        sha_match = True
                        ran_check = True

            pw = entry.get("print_width_in", default_print_width)
            mp_pt = entry.get("min_print_pt", default_min_print_pt)
            if not isinstance(pw, (int, float)) or isinstance(pw, bool) or pw <= 0:
                entry_errors.append(f"Invalid print_width_in for {fid}: {pw!r}")
            elif not isinstance(mp_pt, (int, float)) or isinstance(mp_pt, bool) or mp_pt <= 0:
                entry_errors.append(f"Invalid min_print_pt for {fid}: {mp_pt!r}")
            else:
                f_items, s_items = audit_single_path(
                    safe_file, min_width=min_width, min_print_pt=float(mp_pt), print_width_in=float(pw)
                )
                entry_findings.extend(f_items)
                entry_skipped.extend(s_items)
                if safe_file.suffix.lower() in _SUPPORTED_LINT_SUFFIXES:
                    ran_check = True

        # Optional generating_script (.py) preflight
        gscript = entry.get("generating_script")
        gscript_path: str | None = None
        if isinstance(gscript, str) and gscript.strip():
            gscript_path = gscript.strip()
        elif isinstance(gscript, dict) and str(gscript.get("path") or "").strip():
            gscript_path = str(gscript["path"]).strip()
        if gscript_path:
            gs_safe, gs_err = _resolve_safe_relative(root, gscript_path)
            if gs_err or gs_safe is None:
                entry_errors.append(f"Unsafe generating_script path: {gs_err}")
            elif not gs_safe.is_file():
                entry_errors.append(f"generating_script not found: {gscript_path}")
            else:
                if isinstance(gscript, dict) and gscript.get("sha256") is not None and str(gscript.get("sha256")).strip():
                    exp_gs = str(gscript["sha256"]).strip().lower()
                    if not _SHA256_RE.match(exp_gs) or _stream_sha256(gs_safe) != exp_gs:
                        entry_errors.append(f"FIG_HASH_MISMATCH: generating_script sha256 mismatch ({gscript_path})")
                    else:
                        ran_check = True
                sf_items, ss_items = audit_single_path(gs_safe, min_width=min_width, min_print_pt=default_min_print_pt)
                entry_findings.extend(sf_items)
                entry_skipped.extend(ss_items)
                if gs_safe.suffix.lower() in _SUPPORTED_LINT_SUFFIXES:
                    ran_check = True

        # Explicit role palette check only (never auto-extract black/white/grid SVG colors)
        palette = entry.get("palette")
        if check_declared_palettes and palette is not None:
            if not isinstance(palette, list) or len(palette) < 2 or not all(isinstance(c, str) for c in palette):
                entry_errors.append(f"Invalid palette for {fid}: expected list of >=2 hex colors")
                palette_status = "ERROR"
            else:
                try:
                    pal_rep = check_palette(palette)
                except ValueError as exc:
                    entry_errors.append(f"Invalid palette color for {fid}: {exc}")
                    palette_status = "ERROR"
                else:
                    palette_status = pal_rep["status"]
                    if palette_status in {"PASS", "FAIL"}:
                        ran_check = True
                    if pal_rep["status"] == "FAIL":
                        failing = [p for p in pal_rep["pairs"] if p["fails"]]
                        for pair_info in failing:
                            vis = ", ".join(f"{v}={pair_info['distance'][v]:g}" for v in pair_info["fails"])
                            entry_findings.append({
                                "code": "PAL001",
                                "artifact": f_raw or fid,
                                "line": 0,
                                "message": f"Role palette pair {pair_info['pair'][0]} vs {pair_info['pair'][1]} fails CVD separation ({vis})",
                            })

        if entry_errors:
            status = "ERROR"
        elif entry_findings:
            status = "FINDINGS"
        elif not ran_check:
            status = "SKIPPED"
        else:
            status = "PASS"

        if ran_check:
            checked += 1
        total_findings += len(entry_findings)
        total_errors += len(entry_errors)
        skipped_out.extend(f"{fid}: {s}" for s in entry_skipped)
        figures_out.append({
            "id": fid,
            "group": grp_name,
            "file": f_raw,
            "status": status,
            "sha256_match": sha_match,
            "palette_status": palette_status,
            "findings": entry_findings,
            "skipped": entry_skipped,
            "errors": entry_errors,
        })

    if total_errors > 0:
        top_status, exit_code = "ERROR", 2
    elif total_findings > 0:
        top_status, exit_code = "FINDINGS", 1
    elif checked == 0:
        top_status, exit_code = "NO_CHECKS", 1
    else:
        top_status, exit_code = "PASS", 0

    return {
        "status": top_status,
        "manifest": str(manifest_path),
        "checked": checked,
        "finding_count": total_findings,
        "error_count": total_errors,
        "errors": errors,
        "figures": figures_out,
        "skipped": skipped_out,
    }, exit_code


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="Path to .paper/figures.yml")
    parser.add_argument("--evidence-root", type=Path, default=None, help="Project root for resolving relative asset paths")
    parser.add_argument("--default-print-width", type=float, default=7.0, help="Fallback print width in inches (default: 7.0)")
    parser.add_argument("--min-print-pt", type=float, default=PRINT_MIN_PT, help=f"Fallback min printed text pt (default: {PRINT_MIN_PT:g})")
    parser.add_argument("--min-width", type=int, default=900, help="Minimum PNG raster width in pixels")
    parser.add_argument("--no-palette", action="store_true", help="Skip declared palette color-blindness checks")
    parser.add_argument("--sidecar-out", type=Path, default=None, help="Write JSON report atomically to a sidecar file")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON report to stdout")
    args = parser.parse_args(argv)

    if args.default_print_width <= 0 or args.min_print_pt <= 0:
        parser.error("--default-print-width and --min-print-pt must be positive")

    payload, code = audit_manifest(
        args.manifest,
        evidence_root=args.evidence_root,
        default_print_width=args.default_print_width,
        default_min_print_pt=args.min_print_pt,
        min_width=args.min_width,
        check_declared_palettes=not args.no_palette,
    )
    if args.sidecar_out is not None:
        try:
            _write_sidecar(args.sidecar_out, payload)
        except OSError as exc:
            payload["status"] = "ERROR"
            payload["error_count"] = int(payload.get("error_count", 0)) + 1
            payload.setdefault("errors", []).append(f"Failed to write sidecar report: {exc}")
            code = 2
    _emit(payload, as_json=args.as_json)
    return code


if __name__ == "__main__":
    raise SystemExit(main())

"""Validate PT-BR translations and inject them into a NEW copy of the Animal Crossing ISO.

NEVER modifies the original ISO.
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path
from typing import Dict, List

WORK_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(WORK_DIR))

from ac_codec import (  # noqa: E402
    FOREST_1ST_OFFSET,
    FOREST_1ST_SIZE,
    FOREST_2ND_OFFSET,
    FOREST_2ND_SIZE,
    ORIGINAL_ISO_PATH,
    build_table_and_data,
    decode_ac,
    encode_ac,
    extract_table_entries,
    extract_tags,
    patch_rarc_files,
    read_rarc_entries,
)

MSG_BUF_MAX = 1536  # mMsg_MSG_BUF_MAX
OUTPUT_ISO_PATH = WORK_DIR / "output" / "Animal Crossing (PT-BR Test).iso"

TARGETS = [
    ("forest_1st.arc", FOREST_1ST_OFFSET, FOREST_1ST_SIZE, "select_data"),
    ("forest_1st.arc", FOREST_1ST_OFFSET, FOREST_1ST_SIZE, "string_data"),
    ("forest_2nd.arc", FOREST_2ND_OFFSET, FOREST_2ND_SIZE, "message_data"),
]


def validate_and_build(
    table_name: str,
    orig_data_size: int,
    orig_tbl_size: int,
) -> tuple[bytes, bytes, Dict[int, str], int]:
    ext_path = WORK_DIR / "extracted" / f"{table_name}.json"
    tr_path = WORK_DIR / "translations" / f"{table_name}_ptbr.json"

    records = json.loads(ext_path.read_text(encoding="utf-8"))
    overrides_raw = json.loads(tr_path.read_text(encoding="utf-8")) if tr_path.exists() else {}
    overrides: Dict[int, str] = {int(k): v for k, v in overrides_raw.items()}

    errors = 0
    rebuilt_entries: List[bytes] = []

    for rec in records:
        idx = rec["id"]
        en_text = rec["en"]
        if idx in overrides:
            pt_text = overrides[idx]
            # 1. Control code sequence check
            en_tags = extract_tags(en_text)
            pt_tags = extract_tags(pt_text)
            if en_tags != pt_tags:
                print(f"[ERROR] {table_name}[{idx}] control code mismatch:")
                print(f"  EN tags: {en_tags}")
                print(f"  PT tags: {pt_tags}")
                errors += 1
            # 2. Encode check
            try:
                encoded = encode_ac(pt_text)
            except Exception as exc:
                print(f"[ERROR] {table_name}[{idx}] encode failed: {exc}")
                errors += 1
                encoded = encode_ac(en_text)
            # 3. Single-message buffer check
            if table_name == "message_data" and len(encoded) > MSG_BUF_MAX:
                print(
                    f"[ERROR] {table_name}[{idx}] length {len(encoded)} exceeds MSG_BUF_MAX ({MSG_BUF_MAX})"
                )
                errors += 1
            rebuilt_entries.append(encoded)
        else:
            rebuilt_entries.append(encode_ac(en_text))

    raw_total = sum(len(e) for e in rebuilt_entries)
    headroom = orig_data_size - raw_total
    print(
        f"  {table_name:14s}: {len(overrides):4d} translated | "
        f"{raw_total:9,}/{orig_data_size:9,} bytes used (headroom: {headroom:,} B) | errors={errors}"
    )

    if errors > 0:
        return b"", b"", overrides, errors

    data_bin, tbl_bin = build_table_and_data(rebuilt_entries, orig_data_size, orig_tbl_size)
    return data_bin, tbl_bin, overrides, 0


def main() -> int:
    OUTPUT_ISO_PATH.parent.mkdir(parents=True, exist_ok=True)
    orig_stat_before = ORIGINAL_ISO_PATH.stat()

    print("=== 1. Reading original archives (read-only) ===")
    with open(ORIGINAL_ISO_PATH, "rb") as f:
        f.seek(FOREST_1ST_OFFSET)
        arc1_orig = f.read(FOREST_1ST_SIZE)
        f.seek(FOREST_2ND_OFFSET)
        arc2_orig = f.read(FOREST_2ND_SIZE)

    arc_map = {
        "forest_1st.arc": (FOREST_1ST_OFFSET, FOREST_1ST_SIZE, arc1_orig, read_rarc_entries(arc1_orig)),
        "forest_2nd.arc": (FOREST_2ND_OFFSET, FOREST_2ND_SIZE, arc2_orig, read_rarc_entries(arc2_orig)),
    }

    print("\n=== 2. Validating translations & rebuilding tables ===")
    replacements: Dict[str, Dict[str, bytes]] = {"forest_1st.arc": {}, "forest_2nd.arc": {}}
    applied_overrides: Dict[str, Dict[int, str]] = {}
    total_errors = 0

    for arc_name, _off, _sz, tbl_name in TARGETS:
        files = arc_map[arc_name][3]
        orig_data_size = files[f"{tbl_name}.bin"][1]
        orig_tbl_size = files[f"{tbl_name}_table.bin"][1]
        data_bin, tbl_bin, overrides, errs = validate_and_build(
            tbl_name, orig_data_size, orig_tbl_size
        )
        total_errors += errs
        if errs == 0:
            replacements[arc_name][f"{tbl_name}.bin"] = data_bin
            replacements[arc_name][f"{tbl_name}_table.bin"] = tbl_bin
            applied_overrides[tbl_name] = overrides

    if total_errors > 0:
        print(f"\n[ABORT] Validation failed with {total_errors} error(s). ISO NOT modified/created.")
        return 1

    print("\n=== 3. Patching RARCs in-place ===")
    patched_arcs = {}
    for arc_name, (_off, orig_sz, arc_bytes, _files) in arc_map.items():
        patched = patch_rarc_files(arc_bytes, replacements[arc_name])
        assert len(patched) == orig_sz, f"{arc_name} size changed!"
        patched_arcs[arc_name] = patched
        print(f"  {arc_name}: patched {len(replacements[arc_name])} files ({len(patched):,} bytes)")

    print(f"\n=== 4. Copying original ISO -> {OUTPUT_ISO_PATH.name} ===")
    shutil.copy2(ORIGINAL_ISO_PATH, OUTPUT_ISO_PATH)
    with open(OUTPUT_ISO_PATH, "r+b") as out_f:
        out_f.seek(FOREST_1ST_OFFSET)
        out_f.write(patched_arcs["forest_1st.arc"])
        out_f.seek(FOREST_2ND_OFFSET)
        out_f.write(patched_arcs["forest_2nd.arc"])

    print("\n=== 5. Verifying read-back from generated test ISO ===")
    verify_errors = 0
    with open(OUTPUT_ISO_PATH, "rb") as vf:
        for arc_name, off, sz, tbl_name in TARGETS:
            vf.seek(off)
            vfiles = read_rarc_entries(vf.read(sz))
            ventries = extract_table_entries(
                vfiles[f"{tbl_name}.bin"][2], vfiles[f"{tbl_name}_table.bin"][2]
            )
            ov = applied_overrides[tbl_name]
            for idx, expected in ov.items():
                got = decode_ac(ventries[idx])
                if got != expected:
                    print(f"[VERIFY ERROR] {tbl_name}[{idx}] mismatch!\n  exp={expected!r}\n  got={got!r}")
                    verify_errors += 1
            sample_id = next(iter(sorted(ov)))
            print(f"  {tbl_name:14s}: verified {len(ov):4d} entries | sample[{sample_id}]={decode_ac(ventries[sample_id])!r}")

    orig_stat_after = ORIGINAL_ISO_PATH.stat()
    assert orig_stat_before.st_size == orig_stat_after.st_size
    assert orig_stat_before.st_mtime_ns == orig_stat_after.st_mtime_ns
    print(f"\nOriginal ISO untouched: size={orig_stat_after.st_size:,} bytes | OK")

    if verify_errors > 0:
        print(f"[FAIL] Read-back verification had {verify_errors} errors.")
        return 1

    print(f"\n[SUCCESS] Built and verified: {OUTPUT_ISO_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

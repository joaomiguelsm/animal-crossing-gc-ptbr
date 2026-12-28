"""Extract all 11 Animal Crossing text tables to JSON and verify 100% lossless round-trip."""

from __future__ import annotations

import json
import sys
from pathlib import Path

WORK_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(WORK_DIR))

from ac_codec import (  # noqa: E402
    FOREST_1ST_OFFSET,
    FOREST_1ST_SIZE,
    FOREST_1ST_TABLES,
    FOREST_2ND_OFFSET,
    FOREST_2ND_SIZE,
    FOREST_2ND_TABLES,
    ORIGINAL_ISO_PATH,
    build_table_and_data,
    decode_ac,
    encode_ac,
    extract_table_entries,
    read_rarc_entries,
)


def main() -> int:
    out_dir = WORK_DIR / "extracted"
    out_dir.mkdir(parents=True, exist_ok=True)

    archives = [
        ("forest_1st.arc", FOREST_1ST_OFFSET, FOREST_1ST_SIZE, FOREST_1ST_TABLES),
        ("forest_2nd.arc", FOREST_2ND_OFFSET, FOREST_2ND_SIZE, FOREST_2ND_TABLES),
    ]

    total_entries = 0
    total_ok = 0
    total_fail = 0

    with open(ORIGINAL_ISO_PATH, "rb") as f:
        for arc_name, arc_off, arc_size, tables in archives:
            f.seek(arc_off)
            arc_bytes = f.read(arc_size)
            files = read_rarc_entries(arc_bytes)
            print(f"=== {arc_name} ===")

            for name in tables:
                data_raw = files[f"{name}.bin"][2]
                tbl_raw = files[f"{name}_table.bin"][2]
                entries_raw = extract_table_entries(data_raw, tbl_raw)

                # Verify exact binary rebuild of unmodified table & data prefix
                rebuilt_data, rebuilt_tbl = build_table_and_data(
                    entries_raw, len(data_raw), len(tbl_raw)
                )
                data_prefix_len = sum(len(e) for e in entries_raw)
                data_match = rebuilt_data[:data_prefix_len] == data_raw[:data_prefix_len]
                # Check if table had trailing non-zero bytes after our parsed offsets
                tbl_match = rebuilt_tbl == tbl_raw
                trailing_data_nonzero = any(b != 0 for b in data_raw[data_prefix_len:])

                records = []
                ok = 0
                fail = 0
                for idx, raw in enumerate(entries_raw):
                    dec = decode_ac(raw)
                    try:
                        reenc = encode_ac(dec)
                    except Exception as exc:
                        fail += 1
                        if fail <= 5:
                            print(f"  [FAIL] {name}[{idx}] encode error: {exc} | raw={raw!r}")
                        continue
                    if reenc == raw:
                        ok += 1
                    else:
                        fail += 1
                        if fail <= 5:
                            print(
                                f"  [FAIL] {name}[{idx}] mismatch:\n"
                                f"    orig : {raw!r}\n"
                                f"    dec  : {dec!r}\n"
                                f"    reenc: {reenc!r}"
                            )
                    records.append({"id": idx, "en": dec, "bytes": len(raw)})

                total_entries += len(entries_raw)
                total_ok += ok
                total_fail += fail

                out_path = out_dir / f"{name}.json"
                with open(out_path, "w", encoding="utf-8") as jf:
                    json.dump(records, jf, ensure_ascii=False, indent=2)

                extra = ""
                if not tbl_match:
                    extra += " [WARN: tbl trailing diff]"
                if trailing_data_nonzero:
                    extra += " [WARN: data trailing nonzero]"
                if not data_match:
                    extra += " [WARN: data prefix diff]"
                print(
                    f"  {name:14s}: {ok:6,}/{len(entries_raw):6,} OK | fail={fail} | "
                    f"used={data_prefix_len:9,}/{len(data_raw):9,}{extra}"
                )

    print(f"\nTOTAL: {total_ok:,} / {total_entries:,} lossless round-trip OK | {total_fail} errors")
    return 0 if total_fail == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())

"""Animal Crossing (GameCube USA, GAFE01) text codec, RARC & table helpers.

Based on ACreTeam/ac-decomp:
  - include/m_font.h
  - src/game/m_font_main.c_inc
"""

from __future__ import annotations

import os
import re
import struct
from pathlib import Path
from typing import Dict, List, Tuple

ORIGINAL_ISO_PATH = Path(
    os.environ.get(
        "AC_ISO_PATH",
        Path(__file__).resolve().parent.parent
        / "Animal Crossing"
        / "data"
        / "AnimalCrossing"
        / "rom"
        / "Animal Crossing (USA).iso",
    )
)

FOREST_1ST_OFFSET = 0x569F7D20
FOREST_1ST_SIZE = 852896
FOREST_2ND_OFFSET = 0x56AC80C0
FOREST_2ND_SIZE = 4132608

FOREST_1ST_TABLES = [
    "mail_data",
    "maila_data",
    "mailb_data",
    "mailc_data",
    "ps_data",
    "psz_data",
    "select_data",
    "string_data",
    "super_data",
    "superz_data",
]
FOREST_2ND_TABLES = ["message_data"]

# Exact control code byte lengths (including 0x7F and opcode byte) from mFont_cont_info_tbl[123]
CTRL_SIZES: List[int] = [
    2, 2, 2, 3, 2, 5, 2, 2,   # 0..7
    5, 5, 5, 5, 5,            # 8..12
    2, 4, 4, 4, 4, 4,         # 13..18
    6, 8, 10, 6, 8, 10,       # 19..24
    2,                        # 25
    # 26..79 (54 entries of 2)
    2, 2, 2, 2, 2, 2, 2, 2, 2, 2,
    2, 2, 2, 2, 2, 2, 2, 2, 2, 2,
    2, 2, 2, 2, 2, 2, 2, 2, 2, 2,
    2, 2, 2, 2, 2, 2, 2, 2, 2, 2,
    2, 2, 2, 2, 2, 2, 2, 2, 2, 2,
    2, 2, 2, 2,
    6, 3, 3, 3, 3, 2,         # 80..85
    4, 4, 3, 3, 3, 2,         # 86..91
    2, 2, 2, 2, 2, 2, 2, 6,   # 92..99
    3, 3, 4, 3, 2, 2, 6,      # 100..106
    2, 2, 3, 3, 3, 3,         # 107..112
    2, 2, 2, 2, 2, 2,         # 113..118
    4, 4, 12, 14,             # 119..122
]
assert len(CTRL_SIZES) == 123

# Readable aliases for common 2-byte control codes (0x7F <op>)
CC_ALIASES: Dict[int, str] = {
    0x00: "END",
    0x01: "CONT",
    0x02: "CLEAR",
    0x04: "BTN",
    0x1A: "PLAYER",
    0x1B: "TALK_NAME",
    0x1C: "CATCHPHRASE",
    0x2F: "TOWN",
    0x71: "ISLAND",
}
ALIAS_TO_OP: Dict[str, int] = {v: k for k, v in CC_ALIASES.items()}

# Build 256-entry bijective char map
BYTE_TO_CHAR: Dict[int, str] = {}
# Default standard ASCII 0x20..0x7E
for _b in range(0x20, 0x7F):
    BYTE_TO_CHAR[_b] = chr(_b)

# Remove control code prefix
BYTE_TO_CHAR.pop(0x7F, None)

# Custom Animal Crossing (GAFE01) character overrides
_CUSTOM_MAP: Dict[int, str] = {
    0x00: "¡",
    0x01: "¿",
    0x02: "Ä",
    0x03: "À",
    0x04: "Á",
    0x05: "Â",
    0x06: "Ã",
    0x07: "Å",
    0x08: "Ç",
    0x09: "È",
    0x0A: "É",
    0x0B: "Ê",
    0x0C: "Ë",
    0x0D: "Ì",
    0x0E: "Í",
    0x0F: "Î",
    0x10: "Ï",
    0x11: "Ð",
    0x12: "Ñ",
    0x13: "Ò",
    0x14: "Ó",
    0x15: "Ô",
    0x16: "Õ",
    0x17: "Ö",
    0x18: "Ø",
    0x19: "Ù",
    0x1A: "Ú",
    0x1B: "Û",
    0x1C: "Ü",
    0x1D: "ß",
    0x1E: "Þ",
    0x1F: "à",
    0x23: "á",
    0x24: "â",
    0x2A: "~",
    0x2B: "♥",
    0x2F: "♪",
    0x3B: "💧",
    0x5B: "ã",
    0x5C: "💢",
    0x5D: "ä",
    0x5E: "å",
    0x60: "ç",
    0x7B: "è",
    0x7C: "é",
    0x7D: "ê",
    0x7E: "ë",
    0x81: "ì",
    0x82: "í",
    0x83: "î",
    0x84: "ï",
    0x85: "·",
    0x86: "ð",
    0x87: "ñ",
    0x88: "ò",
    0x89: "ó",
    0x8A: "ô",
    0x8B: "õ",
    0x8C: "ö",
    0x8D: "ø",
    0x8E: "ù",
    0x8F: "ú",
    0x90: "–",
    0x91: "û",
    0x92: "ü",
    0x93: "ý",
    0x94: "ÿ",
    0x95: "þ",
    0x96: "Ý",
    0x99: "ª",
    0x9A: "º",
    0xAE: "/",
    0xB4: "+",
    0xCD: "\n",
    0xD0: ";",
    0xD1: "#",
    0xDE: "\\",
}
BYTE_TO_CHAR.update(_CUSTOM_MAP)

CHAR_TO_BYTE: Dict[str, int] = {}
for _b, _ch in BYTE_TO_CHAR.items():
    if _ch in CHAR_TO_BYTE:
        raise ValueError(
            f"Duplicate character mapping for {_ch!r}: 0x{CHAR_TO_BYTE[_ch]:02X} and 0x{_b:02X}"
        )
    if _ch in ("{", "}"):
        raise ValueError(f"Brace character {_ch!r} must not be mapped directly (byte 0x{_b:02X})")
    CHAR_TO_BYTE[_ch] = _b

_TAG_RE = re.compile(r"\{([A-Za-z0-9_:]+)\}")


def ctrl_code_size(op: int) -> int:
    if 0 <= op < len(CTRL_SIZES):
        return CTRL_SIZES[op]
    return 2


def decode_ac(raw: bytes) -> str:
    """Losslessly decode Animal Crossing GAFE01 bytes to a tagged UTF-8 string."""
    out: List[str] = []
    i = 0
    n = len(raw)
    while i < n:
        b = raw[i]
        if b == 0x7F:
            if i + 1 < n:
                op = raw[i + 1]
                sz = ctrl_code_size(op)
                if i + sz <= n:
                    args = raw[i + 2 : i + sz]
                    if sz == 2 and op in CC_ALIASES:
                        out.append("{" + CC_ALIASES[op] + "}")
                    elif args:
                        out.append(f"{{CC:{op:02X}:{args.hex().upper()}}}")
                    else:
                        out.append(f"{{CC:{op:02X}}}")
                    i += sz
                    continue
            # Truncated control code: emit raw byte for lossless round-trip
            out.append(f"{{B:{b:02X}}}")
            i += 1
        elif b == 0x80:
            if i + 1 < n:
                arg = raw[i + 1]
                out.append(f"{{TAG:{arg:02X}}}")
                i += 2
            else:
                out.append(f"{{B:{b:02X}}}")
                i += 1
        elif b in BYTE_TO_CHAR:
            out.append(BYTE_TO_CHAR[b])
            i += 1
        else:
            out.append(f"{{B:{b:02X}}}")
            i += 1
    return "".join(out)


def encode_ac(text: str) -> bytes:
    """Encode a tagged UTF-8 string back to Animal Crossing GAFE01 bytes."""
    out = bytearray()
    pos = 0
    n = len(text)
    while pos < n:
        ch = text[pos]
        if ch == "{":
            end = text.find("}", pos + 1)
            if end == -1:
                raise ValueError(f"Unclosed '{{' at position {pos} in: {text!r}")
            tag = text[pos + 1 : end]
            if tag in ALIAS_TO_OP:
                op = ALIAS_TO_OP[tag]
                out.append(0x7F)
                out.append(op)
            elif tag.startswith("CC:"):
                parts = tag.split(":")
                if len(parts) == 2:
                    op = int(parts[1], 16)
                    if ctrl_code_size(op) != 2:
                        raise ValueError(
                            f"Control code 0x{op:02X} expects {ctrl_code_size(op)-2} arg bytes, got 0"
                        )
                    out.append(0x7F)
                    out.append(op)
                elif len(parts) == 3:
                    op = int(parts[1], 16)
                    args = bytes.fromhex(parts[2])
                    expected_args = ctrl_code_size(op) - 2
                    if len(args) != expected_args:
                        raise ValueError(
                            f"Control code 0x{op:02X} expects {expected_args} arg bytes, got {len(args)}"
                        )
                    out.append(0x7F)
                    out.append(op)
                    out.extend(args)
                else:
                    raise ValueError(f"Invalid CC tag: {{{tag}}}")
            elif tag.startswith("TAG:"):
                arg = int(tag[4:], 16)
                out.append(0x80)
                out.append(arg)
            elif tag.startswith("B:"):
                val = int(tag[2:], 16)
                out.append(val)
            else:
                raise ValueError(f"Unknown tag: {{{tag}}}")
            pos = end + 1
        elif ch == "}":
            raise ValueError(f"Unmatched '}}' at position {pos} in: {text!r}")
        else:
            if ch not in CHAR_TO_BYTE:
                raise ValueError(f"Unsupported character {ch!r} (U+{ord(ch):04X}) in: {text!r}")
            out.append(CHAR_TO_BYTE[ch])
            pos += 1
    return bytes(out)


def extract_tags(text: str) -> List[str]:
    """Return ordered list of all {TAG} tokens in a decoded/translated string."""
    return _TAG_RE.findall(text)


# --- RARC helpers ---

def read_rarc_entries(arc_bytes: bytes) -> Dict[str, Tuple[int, int, bytes]]:
    """Return {filename: (abs_offset_in_arc, size, raw_bytes)} for all files in a RARC."""
    magic, file_len, header_len, data_off = struct.unpack(">4sIII", arc_bytes[:16])
    if magic != b"RARC":
        raise ValueError(f"Invalid RARC magic: {magic!r}")
    info = header_len
    _num_nodes, _node_off, num_entries, entry_off, _str_len, str_off = struct.unpack(
        ">IIIIII", arc_bytes[info : info + 24]
    )
    entry_off += info
    str_off += info
    data_base = header_len + data_off

    def get_str(off: int) -> str:
        end = arc_bytes.index(b"\x00", str_off + off)
        return arc_bytes[str_off + off : end].decode("ascii", errors="replace")

    out: Dict[str, Tuple[int, int, bytes]] = {}
    for i in range(num_entries):
        eoff = entry_off + i * 20
        fid, _nhash, flags_name, doff, size = struct.unpack(">HHIII", arc_bytes[eoff : eoff + 16])
        if fid == 0xFFFF:
            continue
        name = get_str(flags_name & 0xFFFFFF)
        abs_off = data_base + doff
        out[name] = (abs_off, size, arc_bytes[abs_off : abs_off + size])
    return out


def patch_rarc_files(arc_bytes: bytes, replacements: Dict[str, bytes]) -> bytes:
    """Replace file payloads in-place inside a RARC archive without changing offsets or sizes."""
    entries = read_rarc_entries(arc_bytes)
    buf = bytearray(arc_bytes)
    for name, new_data in replacements.items():
        if name not in entries:
            raise KeyError(f"File {name!r} not found in RARC archive")
        abs_off, orig_size, _ = entries[name]
        if len(new_data) > orig_size:
            raise ValueError(
                f"{name}: new size {len(new_data)} exceeds original allocated size {orig_size}"
            )
        if len(new_data) < orig_size:
            new_data = new_data + b"\x00" * (orig_size - len(new_data))
        buf[abs_off : abs_off + orig_size] = new_data
    return bytes(buf)


# --- Offset table helpers ---

def parse_table_offsets(data_bytes: bytes, table_bytes: bytes) -> List[int]:
    """Parse big-endian uint32 END offsets [end_0, end_1, ..., end_{N-1}] from a *_table.bin.

    In Animal Crossing GAFE01, entry 0 starts at byte 0 and ends at table[0];
    entry i (i > 0) starts at table[i-1] and ends at table[i].
    """
    vals = struct.unpack(f">{len(table_bytes) // 4}I", table_bytes)
    ends: List[int] = []
    last = 0
    for i, v in enumerate(vals):
        if v == 0:
            if i == 0:
                ends.append(0)
                continue
            break
        if v > len(data_bytes) or v < last:
            break
        ends.append(v)
        last = v
    return ends


def extract_table_entries(data_bytes: bytes, table_bytes: bytes) -> List[bytes]:
    ends = parse_table_offsets(data_bytes, table_bytes)
    entries: List[bytes] = []
    start = 0
    for end in ends:
        entries.append(data_bytes[start:end])
        start = end
    return entries


def build_table_and_data(
    entries: List[bytes], max_data_size: int, table_size: int
) -> Tuple[bytes, bytes]:
    """Rebuild *_data.bin and *_table.bin padded to their exact original sizes."""
    data_out = bytearray()
    ends: List[int] = []
    for e in entries:
        data_out.extend(e)
        ends.append(len(data_out))

    if len(data_out) > max_data_size:
        raise ValueError(f"Rebuilt data size {len(data_out)} exceeds max {max_data_size}")
    raw_tbl = struct.pack(f">{len(ends)}I", *ends)
    if len(raw_tbl) > table_size:
        raise ValueError(f"Rebuilt table size {len(raw_tbl)} exceeds max {table_size}")

    data_padded = bytes(data_out) + b"\x00" * (max_data_size - len(data_out))
    tbl_padded = raw_tbl + b"\x00" * (table_size - len(raw_tbl))
    return data_padded, tbl_padded

#!/usr/bin/env python3
"""Prepare the Alpha3 Setup payload and a DXE FV containing three guarded drivers."""
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parent


def replace_utf16_fixed(data: bytearray, old: str, new: str) -> None:
    if len(old) != len(new):
        raise SystemExit(f"fixed-width replacement differs: {old!r} -> {new!r}")
    before, after = old.encode("utf-16le"), new.encode("utf-16le")
    count = data.count(before)
    if count != 1:
        raise SystemExit(f"expected one occurrence of {old!r}, found {count}")
    offset = data.index(before)
    data[offset:offset + len(before)] = after


setup = bytearray((ROOT / "build" / "BC250_5.1-alpha1_Setup.pe").read_bytes())
replace_utf16_fixed(setup, "Network Stack Configuration", "DXE Driver Configuration   ")
replace_utf16_fixed(setup, "Ipv4 PXE Support", "8 Core Unlock   ")
replace_utf16_fixed(setup, "Ipv4 HTTP Support", "ACPI Injection   ")

pxe_help = "Enable/Disable IPv4 PXE boot support. If disabled, IPv4 PXE boot support will not be available."
unlock_help = "Enable only after Linux testing. Accepts masks 0x77/0x7E; every unexpected mask is rejected."
replace_utf16_fixed(setup, pxe_help, unlock_help + " " * (len(pxe_help) - len(unlock_help)))

http_help = "Enable/Disable IPv4 HTTP boot support. If disabled, IPv4 HTTP boot support will not be available."
acpi_help = "Inject CPU P/C-state SSDTs for validated masks 0x77, 0x7E or 0xFF; reject every other mask."
replace_utf16_fixed(setup, http_help, acpi_help + " " * (len(http_help) - len(acpi_help)))

setup_out = ROOT / "build" / "BC250_5.1-alpha3_Setup.pe"
setup_out.write_bytes(setup)
print(f"wrote {setup_out}")


def align(value: int, alignment: int) -> int:
    return (value + alignment - 1) & ~(alignment - 1)


def checksum16_zero_sum(header: bytearray) -> int:
    if len(header) % 2:
        raise SystemExit("FV header length is not even")
    total = sum(struct.unpack(f"<{len(header)//2}H", header)) & 0xffff
    return (-total) & 0xffff


fv_candidates = [
    path for path in (ROOT / "extract" / "p51").rglob("section1.fv")
    if path.stat().st_size == 0x418000
]
if len(fv_candidates) != 1:
    raise SystemExit(f"expected one 0x418000 DXE FV, found {len(fv_candidates)}")
fv_path = fv_candidates[0]
fv = bytearray(fv_path.read_bytes())
old_size = struct.unpack_from("<Q", fv, 0x20)[0]
header_len = struct.unpack_from("<H", fv, 0x30)[0]
if old_size != len(fv) or old_size != 0x418000:
    raise SystemExit(f"unexpected inner FV size 0x{old_size:x}/0x{len(fv):x}")

trailing_free = 0
for value in reversed(fv):
    if value != 0xff:
        break
    trailing_free += 1
if trailing_free < 0x160:
    raise SystemExit(f"insufficient known trailing free space: 0x{trailing_free:x}")

drivers = [
    ROOT / "vendor" / "BC250-DXEv2-SMU-Core-Unlock" / "Build" / "Output" / "MeiMeiDXEv2_SMU_CoreUnlock.ffs",
    ROOT / "vendor" / "BC250-DXEv2-ACPI-AUTOINJECT" / "Build" / "Output" / "MeiMeiDXEv2_ACPI_AutoInject.ffs",
    ROOT / "vendor" / "BC250-DXEv2-COLD-BOOT" / "Build" / "Output" / "MeiMeiDXEv2_ColdBoot.ffs",
]
cursor = align(old_size - trailing_free, 8)
entries = []
for path in drivers:
    payload = path.read_bytes()
    end = cursor + len(payload)
    if end > len(fv):
        fv.extend(b"\xff" * (end - len(fv)))
    fv[cursor:end] = payload
    entries.append((path.name, cursor, len(payload)))
    cursor = align(end, 8)

new_size = align(cursor, 0x1000)
if len(fv) < new_size:
    fv.extend(b"\xff" * (new_size - len(fv)))
else:
    del fv[new_size:]

num_blocks, block_len = struct.unpack_from("<II", fv, 0x38)
if num_blocks * block_len != old_size or block_len != 0x1000:
    raise SystemExit(f"unexpected block map {num_blocks} x 0x{block_len:x}")
struct.pack_into("<Q", fv, 0x20, new_size)
struct.pack_into("<I", fv, 0x38, new_size // block_len)
struct.pack_into("<H", fv, 0x32, 0)
struct.pack_into("<H", fv, 0x32, checksum16_zero_sum(fv[:header_len]))

fv_out = ROOT / "build" / "BC250_5.1-alpha3-inner.fv"
fv_out.write_bytes(fv)
print(f"wrote {fv_out}, FV 0x{old_size:x}->0x{new_size:x}")
for name, offset, size in entries:
    print(f"inserted {name} at 0x{offset:x}, size 0x{size:x}")

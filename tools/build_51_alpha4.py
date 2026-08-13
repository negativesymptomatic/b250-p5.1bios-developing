#!/usr/bin/env python3
"""Build the Alpha4-lab Setup payload without changing any hardware defaults."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "build" / "BC250_5.1-alpha3_Setup.pe"
OUTPUT = ROOT / "build" / "BC250_5.1-alpha4_Setup.pe"


def replace_utf16_fixed(data: bytearray, old: str, new: str, expected_count: int = 1) -> None:
    if len(old) != len(new):
        raise SystemExit(f"fixed-width replacement differs: {old!r} -> {new!r}")
    before, after = old.encode("utf-16le"), new.encode("utf-16le")
    count = data.count(before)
    if count != expected_count:
        raise SystemExit(f"expected {expected_count} occurrence(s) of {old!r}, found {count}")
    data[:] = data.replace(before, after)


setup = bytearray(SOURCE.read_bytes())

# Make the existing cross-form NBIO entry describe its real scope.  It already
# contains GFX/UMA, NB/IOMMU and PCIe controls; no defaults are altered.
replace_utf16_fixed(setup, "GFX Configuration", "AMD NBIO Controls")

# Reuse the legacy North Bridge help token as an explicitly hazardous SMU lab
# label. The old North Bridge form remains reachable through the following
# Memory Configuration reference.
replace_utf16_fixed(setup, "North Bridge Parameters", "SMU LAB - KEEP AUTO    ")

# Replace the 50-byte North Bridge reference + inert filler with:
#   - scoped cross-formset reference to AMD CBS form 0x7009 (33 + End 2)
#   - local Memory Configuration reference to the legacy NB form (15)
# The scoped reference is used solely to consume the exact original byte budget
# without growing or shifting the HII package.
offset = 0x1201E
old = bytes(setup[offset:offset + 50])
expected_prefix = bytes.fromhex("0f0fea00eb007c000000ffff005c28")
if not old.startswith(expected_prefix):
    raise SystemExit(f"unexpected Alpha3 IFR bytes at 0x{offset:x}: {old.hex()}")

cbs_guid = bytes.fromhex("e33545b0043046499eb7149428983053")
smu_ref = (
    bytes.fromhex("0fa1") +          # scoped Ref, length 0x21
    bytes.fromhex("eb00eb00") +      # prompt/help: repurposed warning string
    bytes.fromhex("7c00") +          # existing unique question id
    bytes.fromhex("0000ffff") +      # no varstore
    bytes.fromhex("00") +            # flags
    bytes.fromhex("0970") +          # target form 0x7009
    bytes.fromhex("0000") +          # target question id 0
    cbs_guid +
    bytes.fromhex("2902")             # close scoped Ref
)
memory_ref = bytes.fromhex(
    "0f0ff900f9007d000000ffff005c28"  # Memory Configuration -> legacy NB form
)
replacement = smu_ref + memory_ref
if len(replacement) != 50:
    raise SystemExit(f"replacement length is {len(replacement)}, expected 50")
setup[offset:offset + 50] = replacement

OUTPUT.write_bytes(setup)
print(f"wrote {OUTPUT}; changed {sum(a != b for a, b in zip(SOURCE.read_bytes(), setup))} bytes")

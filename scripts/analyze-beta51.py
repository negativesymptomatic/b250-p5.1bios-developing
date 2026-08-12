#!/usr/bin/env python3
"""Summarize a directory produced by bc250-beta51-collect.sh."""
from pathlib import Path
import re
import sys


def read(path: Path) -> str:
    try:
        return path.read_text(errors="replace")
    except OSError:
        return ""


if len(sys.argv) != 2:
    raise SystemExit(f"Usage: {sys.argv[0]} <extracted-collection-directory>")

root = Path(sys.argv[1])
if not root.is_dir():
    raise SystemExit(f"Not a directory: {root}")

texts = {p.name: read(p) for p in root.rglob("*.txt")}
dmesg = texts.get("dmesg.txt", "") + texts.get("journal-kernel.txt", "")
lscpu = texts.get("lscpu.txt", "")
rocminfo = texts.get("rocminfo.txt", "")
vainfo = texts.get("vainfo.txt", "")

checks = []


def check(name: str, passed: bool, detail: str) -> None:
    checks.append(("PASS" if passed else "CHECK", name, detail))


cpu_count = re.search(r"^CPU\(s\):\s+(\d+)", lscpu, re.MULTILINE)
check("CPU enumeration", cpu_count is not None,
      f"logical CPUs={cpu_count.group(1)}" if cpu_count else "not detected")
check("SVM", bool(re.search(r"\bsvm\b", lscpu)), "CPU virtualization flag")
check("IVRS", "IVRS" in dmesg or "AMD-Vi" in dmesg, "kernel IOMMU evidence")
check("Interrupt remapping", bool(re.search(r"interrupt remapp", dmesg, re.I)),
      "kernel interrupt-remapping evidence")
check("KFD agent", bool(re.search(r"\bAgent\b|gfx\d+", rocminfo, re.I)),
      "rocminfo GPU/HSA agent")
check("VA-API", "VAProfile" in vainfo, "vainfo profiles")
check("GFXOFF", "gfxoff" in dmesg.lower() or any("gfxoff" in k for k in texts),
      "GFXOFF evidence")

bad_patterns = {
    "MCE/EDAC": r"\b(MCE|Machine Check|EDAC.*error)",
    "GPU reset": r"amdgpu.*(reset|timeout|ring .* stalled)",
    "IOMMU fault": r"(AMD-Vi|IOMMU).*(fault|error)",
    "BAR allocation": r"BAR .*failed|no space for .*BAR",
    "ACPI error": r"ACPI (Error|BIOS Error|Warning)",
}
for name, pattern in bad_patterns.items():
    match = re.search(pattern, dmesg, re.I)
    check(f"No {name}", match is None,
          "none found" if match is None else match.group(0)[:160])

namespace = {}
for path in root.rglob("*.dsl"):
    text = read(path)
    for scope in re.finditer(r"Scope\s*\(([^)]+)\)\s*\{([^}]()]|\([^)]*\))*", text, re.S):
        cpu = scope.group(1).strip()
        body = scope.group(0)
        if not re.search(r"P\d{3}$", cpu):
            continue
        for obj in ("_PSS", "_PCT", "_PSD", "_CST", "_CSD", "_CPC"):
            count = len(re.findall(rf"\b{re.escape(obj)}\b", body))
            if count:
                namespace[(cpu, obj)] = namespace.get((cpu, obj), 0) + count

duplicates = [(cpu, obj, count) for (cpu, obj), count in namespace.items() if count > 1]
check("ACPI processor object uniqueness", not duplicates,
      "no duplicates found" if not duplicates else str(duplicates[:20]))

print("BC250 Beta 5.1 collection analysis")
for status, name, detail in checks:
    print(f"[{status:5}] {name}: {detail}")

if any(status == "CHECK" for status, _, _ in checks):
    print("\nResult: evidence is incomplete or contains items requiring review.")
    raise SystemExit(1)
print("\nResult: all automated evidence checks passed; hardware qualification is still required.")

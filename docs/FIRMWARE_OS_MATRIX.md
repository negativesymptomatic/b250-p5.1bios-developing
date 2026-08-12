# BC250 Beta 5.1 — firmware/OS work matrix

## Key conclusion

The BIOS can prepare a correct platform, but it cannot by itself deliver ROCm,
hardware video acceleration or transparent unified-memory migration. The target
must be split between firmware, ACPI and the Linux graphics/compute stack.

## What “awaiting hardware data” means

No specific Beta 5.1 defect or brick has been discovered. The missing data are
ordinary runtime captures that cannot be reconstructed from a ROM file:

- final ACPI tables after firmware initialization;
- Linux IOMMU and PCI resource enumeration;
- CPU/GPU temperature and SMU metrics;
- C-state and GFXOFF residency;
- wall-power measurements;
- KFD, ROCm and video-acceleration detection.

The collection script is read-only and does not alter or flash the BIOS. Its
purpose is to replace assumptions with measurements before a Beta ROM is made.
Contributors can provide captures from multiple boards, including unsuccessful
configurations; these data help identify board-to-board differences safely.

## Firmware controls already confirmed in P5

| Function | Firmware control | Current default | Intended Beta treatment |
| --- | --- | --- | --- |
| SVM | `Setup[0xB0]` | Disabled | Virtualization profile only |
| Main IOMMU | `Setup[0xD2]` | Disabled | Virtualization profile only |
| CBS IOMMU | `AmdSetup[0x264]` | Auto | Set with main IOMMU after hardware validation |
| Above 4G | `Setup[0xDA]` | Disabled | Virtualization profile only |
| SR-IOV | `Setup[0xDB]` | Disabled | Separate opt-in |
| Integrated GPU | `AmdSetup[0x25D]` | Auto | Keep configurable |
| UMA mode | `AmdSetup[0x25E]` | Auto | Keep existing Alpha 4 menu |
| UMA size | `AmdSetup[0x25F]` | Auto | Keep existing Alpha 4 menu |
| Core Performance Boost | `AmdSetup[0x004]` | Auto/enabled | Expose in CPU Performance |
| Global C-state | `AmdSetup[0x005]` | Auto | Expose; do not force initially |
| PSS generation | `Setup[0xAC]` | Enabled | Audit against injected SSDTs |
| Channel interleaving | `Setup[0xD6]` | Enabled | Preserve |
| Unpopulated PCIe links | `Setup[0xEB]` | Keep on | Candidate Low Power option |
| UMI PHY PLL power-down | `Setup[0x146]` | Enabled | Preserve |
| SB GPP PLL power-down | `Setup[0x147]` | Enabled | Preserve |

## ACPI finding requiring runtime evidence

The stock Setup enables generation of `_PPC`, `_PSS` and `_PCT`. Alpha 3/4 can
also inject per-processor `_PSS`, `_PCT`, `_PSD`, `_CST` and `_CSD` objects.
The final firmware-generated ACPI namespace is not stored as a complete static
table set in the ROM, so duplication cannot be ruled out from the image alone.

Before changing ACPI, collect tables in at least these states:

1. stock P5 or Alpha 4 with ACPI injection disabled;
2. Alpha 4 with injection enabled and the original six-core mask;
3. Alpha 4 with injection enabled after successful eight-core unlock.

The Beta must either use the vendor-generated objects or replace them cleanly;
it must not publish duplicate processor methods.

## Unified memory

The RAM is physically shared by CPU and GPU, while UMA is the region reserved
for graphics at boot. True managed/unified memory additionally depends on:

- correct RAM, UMA and PCI MMIO maps;
- IOMMU/IVRS correctness;
- GPUVM and KFD support for GFX1013;
- PASID/ATS/PRI capabilities where required;
- Linux HMM and recoverable GPU page-fault support;
- ROCr/HIP support for the detected target.

Firmware work should therefore focus on valid maps and capabilities, not on
forcing a larger UMA. `hipMallocManaged` and pinned/zero-copy buffers are more
realistic initial targets than assuming transparent access to ordinary `malloc`
memory.

## Telemetry and power

P5 contains manual SMU telemetry calibration for VDDCR_VDD, VDDCR_SOC and
VDDCR_GFX. These values must remain on Auto until readings are compared with an
external power meter. Incorrect slopes or offsets could corrupt both reporting
and power-control decisions.

The operating system should be checked for:

- CPU and GPU temperature;
- total APU power;
- CPU/GPU clocks and residency;
- PPT/TDC/EDC and throttler status;
- `gpu_metrics` version and contents;
- GFXOFF enablement and residency;
- CPU idle driver and C-state residency;
- PCIe ASPM/link state;
- wall power at true idle.

## Low-power candidates

The conservative candidates, in test order, are:

1. verify existing CPU/DF C-state operation;
2. verify GFXOFF from the running amdgpu driver;
3. disable only genuinely unpopulated PCIe links;
4. enable ASPM only after link-stability testing;
5. verify IOMMU clock gating;
6. investigate memory power-down without changing timings;
7. introduce a Low Power profile only after measuring each change separately.

Do not alter AVFS, telemetry calibration, voltage, PPT, TDC, EDC or thermal
thresholds during this phase.

## ROCm and hardware acceleration gates

ROCm readiness requires `amdgpu`, KFD, an HSA agent, a supported LLVM target and
working runtime queues. Video acceleration independently requires successful
VCN discovery, firmware loading and Mesa/VA-API support. Neither can be inferred
from a BIOS menu.

The collection script accompanying this document captures the evidence needed
to decide the next firmware and kernel changes.

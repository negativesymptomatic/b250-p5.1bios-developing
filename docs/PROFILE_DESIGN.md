# BC250 Beta 5.1 — profile design

## Safety model

Profiles must be explicit presets, not new immutable defaults. Applying a
profile must:

1. save the previous values and a checksum;
2. create a one-shot `PendingProfile` marker;
3. apply only whitelisted variables;
4. request a reboot;
5. require a successful-boot acknowledgement from the OS;
6. restore the saved values after repeated unacknowledged boots.

Unknown variable sizes, unexpected current values or a failed variable write
must abort the entire operation. SMU voltage/current/clock controls are outside
the profile system.

## Virtualization profile v1

| Variable | Offset | Stock | Profile | Reason |
| --- | ---: | ---: | ---: | --- |
| `Setup` SVM | `0xB0` | `0` | `1` | CPU virtualization |
| `Setup` IOMMU | `0xD2` | `0` | `1` | Platform AMD-Vi gate |
| `Setup` Above 4G | `0xDA` | `0` | `1` | 64-bit PCI MMIO allocation |
| `AmdSetup` IOMMU | `0x264` | `0x0F` Auto | `1` | NBIO IOMMU gate |
| `AmdSetup` page format | `0x265` | `0x0F` Auto | `0x0F` Auto | Preserve vendor selection |
| `AmdSetup` minimum translation unit | `0x266` | `0x0F` Auto | `0x0F` Auto | Do not force bring-up/production mode |
| `Setup` SR-IOV | `0xDB` | `0` | unchanged | Separate opt-in after enumeration test |

The first profile deliberately avoids forcing SR-IOV, IOMMU clock gating or
page-table internals. Success requires IVRS, interrupt remapping, stable PCI
enumeration and usable IOMMU groups.

## CPU Performance page

The page should expose existing controls without silently grouping unsafe
changes:

- Core Performance Boost: `AmdSetup[0x004]`, `Auto` or `Disabled`;
- Global C-state: `AmdSetup[0x005]`, `Auto`, `Enabled` or `Disabled`;
- SMT: `AmdSetup[0x008]`, `Auto` or `Disabled`;
- CPU PSS generation status;
- read-only active core mask and active-core count;
- read-only ACPI mode: vendor, injected, conflict or unknown.

Initial presets:

| Preset | CPB | Global C-state | SMT | Frequency/voltage |
| --- | --- | --- | --- | --- |
| Stock | Auto | Auto | Auto | Auto |
| Compute | Auto | Auto | Auto | Auto |
| Low latency | Auto | Disabled | Auto | Auto |
| Low power | Auto | Enabled | Auto | Auto |

`Compute` initially differs only in OS policy and documentation. A firmware
profile must not claim a performance improvement until measurements prove one.

## Memory policy

- Preserve `Setup[0xD6]` Channel Interleaving = Enabled.
- Preserve fabric Memory Interleaving, size and hash on Auto.
- Preserve Memory P-state and GDDR5 power-down controls on Auto until measured.
- Keep UMA user-configurable; do not equate a larger UMA with unified memory.
- Validate that the OS-visible RAM plus reserved regions and PCI apertures match
  the firmware memory map without overlap.

## Low Power profile v1

The first version should change only one candidate beyond verified stock power
saving:

- `Setup[0xEB]` Unpopulated Links: `Disable Link`, but only after confirming the
  board topology and that no expected device disappears.

Everything below remains Auto for the first beta:

- PCIe memory deep sleep in L1;
- ATHUB and IOHC clock gating;
- IOMMU L1/L2 clock gating;
- memory power-down and Memory P-state.

UMI and SB GPP PLL power-down are already enabled by stock P5 and should remain
unchanged. GFXOFF is validated through amdgpu before any firmware intervention.

## Telemetry policy

Telemetry calibration remains Auto. Beta 5.1 may expose read-only values and
health flags, but must not write slopes or offsets. Calibration requires an
external wall-power measurement plus rail-level evidence.

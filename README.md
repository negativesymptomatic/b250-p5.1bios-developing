# BC250 P5.1 BIOS Development

Experimental firmware research and development for the AMD BC-250 / ASRock Rack BC-250 platform.

The project starts publicly from **Alpha 3** (`v0.3.0-alpha.3`). Its purpose is to develop a safer, more capable firmware based on the stock P5.00 BIOS while preserving as much of the original platform initialization as possible.

> [!CAUTION]
> **Nothing in this project has been validated on physical hardware yet.** The current images and patches have passed static firmware analysis only. Flashing experimental firmware can permanently brick a BC-250, corrupt its SPI flash, damage hardware, lose data, or leave the board unable to boot.
>
> You use this project entirely at your own risk. The authors, contributors, upstream developers, and maintainers are not responsible for bricked boards, damaged components, data loss, reduced hardware lifetime, instability, or any other consequence. Do not test without a complete verified SPI dump, a known-working external programmer, a compatible clip, and a proven recovery procedure.

## Why this project exists

The BC-250 contains substantially more functionality than is exposed by its original appliance-oriented firmware. Community projects have already demonstrated that parts of the CPU, GPU, memory architecture, SMU and platform configuration can be investigated or enabled.

Our goal is to move as much safe platform initialization and feature configuration as possible into firmware instead of depending on operating-system-specific kernel patches, boot scripts and post-boot register writes.

The long-term objective is to make the BC-250 behave as closely as reasonably possible to a conventional, stable x86 PC:

- predictable firmware configuration;
- normal CPU enumeration and ACPI descriptions;
- usable IOMMU and PCIe configuration;
- controllable UMA allocation;
- reliable power management;
- consistent behaviour across Linux distributions and other operating systems;
- fewer invasive kernel modifications;
- recoverable and board-aware experimental features.

This does not mean that every fused or disabled hardware block can be recovered. Some units may contain physically defective or permanently fused-off resources. Every proposed unlock must be treated as unproven until it is verified on multiple boards.

## What has actually been completed

### Alpha 1

- Verified the stock `Robin5.00` P5.00 image and the known P3.00 Chipset Menu image.
- Compared AGESA, SMU, NBIO, Setup, ACPI, IOMMU and related firmware modules.
- Ported the known P3.00 Setup/Chipset visibility patch to P5.00.
- Exposed the existing P5 AMD CBS/NBIO, IOMMU, UMA, GFX, PCIe and Above 4G controls.
- Left AGESA, PSP, SMU firmware, microcode, ACPI and NBIO implementation code unchanged.

### Alpha 2

- Added an experimental automatic eight-core DXE unlock.
- Implemented the known SMN `0x0115A870` / SMU Queue 3 message `0x98` sequence.
- Added a fail-closed whitelist for the known `0x77` and `0x7E` masks.
- Required the resulting mask to read back as `0xFF` before requesting a warm reset.
- Produced a reproducible driver build.
- Used the IPv4 PXE module slot as a temporary integration method; IPv4 PXE was therefore unavailable in Alpha 2.

### Alpha 3 — first public development version

- Reworked the eight-core unlock as a standalone DXE driver.
- Restored the original IPv4 PXE driver byte-for-byte.
- Added core-count-aware ACPI SSDT injection for validated masks.
- Added a one-shot guarded cold-boot path for disabling an already active unlock.
- Added strict validation of unlock masks, cold-boot markers and ACPI masks.
- Preserved the original P5 firmware defaults.
- Integrated all three drivers into a single valid DXE firmware volume.
- Verified that the compiled EFI drivers match the payloads extracted from the final image.
- Confirmed that unrelated firmware modules remain unchanged.

Alpha 3 is the first version intended for public review. It is **not** a recommendation to flash the firmware.

### Alpha 4 — conservative platform-control exposure

- Renamed the existing cross-form NBIO entry to `AMD NBIO Controls` so its real scope is clear.
- Exposed the original P5 AMD CBS/NBIO pages for integrated graphics, UMA, IOMMU and PCIe configuration.
- Added a direct link to the original P5 `SMU Debug Options` form, labelled `SMU LAB - KEEP AUTO`.
- Preserved the legacy North Bridge form under `Memory Configuration`.
- Kept IOMMU, Above 4G, UMA, SMU, voltage, clock, current and power defaults unchanged.
- Retained all three guarded Alpha 3 DXE drivers and the original IPv4 PXE driver byte-for-byte.
- Changed only Setup and its compressed parent container; 256 other inventoried modules remain unchanged.

Alpha 4 exposes vendor controls for controlled hardware research. It does not
claim that every setting works on BC-250 hardware, and it does not make unsafe
SMU values safe.

### Why there is no Beta 5.1 ROM yet

Beta 5.1 is not blocked by a known firmware failure. We simply do not yet have
the runtime measurements needed to turn the planned profiles into responsible
firmware defaults.

Static analysis can confirm module integrity, variable offsets and ACPI source
code, but a complete ACPI namespace is assembled while the board boots. We need
captures from real BC-250 hardware to check that vendor-generated CPU objects do
not overlap with the optional injected SSDTs and to verify IOMMU enumeration,
telemetry, idle residency, GPU metrics and power consumption.

The Beta 5.1 branch therefore contains documentation and read-only collection
and analysis tools. Running these tools does not flash or modify the firmware.
No Beta image will be labelled ready until the collected evidence passes the
published qualification gates. This is normal validation work, not evidence
that Alpha 4 has already failed or damaged a board.

## Current firmware controls

The development BIOS exposes or investigates:

- eight-core CPU unlock for known masks `0x77` and `0x7E`;
- ACPI CPU P-state and C-state SSDT injection;
- IOMMU / AMD-Vi;
- Above 4G Decoding;
- AMD CBS and NBIO configuration;
- integrated graphics configuration;
- UMA mode and framebuffer size;
- PCIe configuration;
- SMU-related firmware forms and diagnostics.

Unless specifically documented otherwise, settings retain their original P5 defaults. Experimental power, current, voltage, thermal and clock values must remain on `Auto` during initial testing.

## Operating-system and driver goals

Firmware work is only one part of the project. A further goal is to improve the complete software stack for the BC-250, including:

- better Linux hardware support with fewer out-of-tree patches;
- correct ACPI CPU power-management behaviour;
- stable IOMMU and PCI passthrough;
- improved `amdgpu` and Mesa behaviour for GFX1013/Cyan Skillfish;
- working hardware video encode/decode acceleration where the hardware permits it;
- improved Vulkan and OpenCL support;
- investigation of reliable ROCm/HIP support;
- correct GPU clock, power, temperature and utilisation reporting;
- stable suspend, shutdown and reboot behaviour;
- documentation and reproducible tests for multiple operating systems.

ROCm is currently an investigation target, not a completed feature. Existing community research indicates that GFX1013 compute queues, userspace libraries and target support all require careful validation. Firmware alone may not be sufficient.

## GPU-unlock research goals

An ambitious future research area is determining whether additional GPU resources can be enabled safely from firmware or through the SMU. Potential targets include:

- additional Compute Units (CUs);
- disabled shader arrays or workgroup processors;
- ROP partitions;
- cache slices;
- memory-controller or bandwidth-related features;
- hardware media and acceleration blocks;
- safe GPU power and clock configuration.

These are research goals, not claims of available functionality. Disabled blocks may be:

- logically masked but functional;
- disabled because of product segmentation;
- permanently fused off;
- electrically defective;
- unstable only under specific workloads;
- dependent on unavailable firmware, drivers or microcode.

The project should never blindly enable every resource on every board. The intended approach is board-aware and fail-closed:

1. identify the original hardware mask;
2. enable one resource class at a time;
3. verify enumeration and error registers;
4. stress-test CPU, GPU, memory and media workloads together;
5. monitor temperature, power delivery and clock behaviour;
6. store a validated profile for that individual board;
7. fall back to a partial unlock when the complete configuration is unstable;
8. refuse unknown masks or untested configurations by default.

A partially unlocked but stable board is more valuable than a fully unlocked board that corrupts data, crashes under load or suffers permanent damage.

## Safety and testing policy

Before testing any firmware produced by this project:

1. verify that the board works with its original firmware;
2. create a complete external SPI dump;
3. hash the dump and read it back again for comparison;
4. prove that the external programmer can restore the board;
5. keep the programmer and clip immediately available;
6. test one feature at a time;
7. record the board's CPU/GPU masks and relevant hardware revision;
8. run combined CPU, GPU and memory stress tests;
9. report both successful and failed configurations;
10. never assume that results from one BC-250 apply to another.

Development builds will continue to use prominent `DO-NOT-FLASH` naming until hardware recovery and validation procedures have been completed.

## Distribution policy

This repository should not redistribute the proprietary stock P5.00 firmware. Releases should contain source code, documentation, hashes and binary delta patches that require the user to supply an exact verified `Robin5.00` image.

Expected stock image SHA-256:

```text
0d6f136cb120cf3b2de26d5c4d7f255604fdbf4b9442af5ba55419b95b89aa82
```

Patched outputs must always be checked against the release-specific SHA-256 before use.

## Project status

- Firmware analysis: active
- P5 Chipset/Setup unlock: statically verified
- Eight-core DXE unlock: statically verified, not hardware tested by this project
- ACPI auto-injection: statically verified, not hardware tested by this project
- Automatic cold boot: statically verified, not hardware tested on P5.00
- IOMMU/Above 4G/UMA exposure: mapped through IFR, not hardware tested
- SMU controls: mapped, dangerous values intentionally not automated
- Alpha 4 menu exposure: statically verified, not hardware tested
- Beta 5.1 qualification tools: implemented; awaiting runtime captures from real boards
- GPU CU/ROP/cache unlock: research proposal only
- ROCm and broader OS support: future work

## Credits

This work builds on public BC-250 community research, including the core-unlock implementation and the RescueMei DXE projects. Each imported or adapted component must retain its original attribution and license in the repository.

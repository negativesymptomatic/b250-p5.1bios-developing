# BC250 Beta 5.1 — test and promotion gates

## ACPI

- No duplicate `_PSS`, `_PCT`, `_PSD`, `_CST`, `_CSD` or `_CPC` under a CPU.
- Processor count matches the active hardware mask and Linux enumeration.
- Six-core and eight-core configurations use the correct CPU namespace.
- No ACPI compiler errors after table extraction/decompilation.
- No new firmware/ACPI kernel warnings.

## Virtualization

- `svm` appears in CPU flags.
- IVRS is present and accepted by the kernel.
- Interrupt remapping is enabled.
- IOMMU groups exist and contain expected devices.
- PCI enumeration is identical before and after enabling the profile.
- A KVM guest boots and completes a memory/I/O stress test.
- Above 4G does not create BAR allocation failures.

## Unified memory and ROCm

- amdgpu initializes without firmware or GPUVM errors.
- KFD binds and `rocminfo` reports an HSA GPU agent.
- Reported target, wave size and memory pools are recorded.
- `hipMalloc`, pinned host memory and `hipMallocManaged` are tested separately.
- Zero-copy bandwidth and correctness are measured separately from migration.
- HMM/XNACK is claimed only if the device and kernel actually report it.
- No GPU reset, page fault storm or memory corruption occurs.

## Hardware acceleration

- VCN firmware loads without error.
- `vainfo` exposes expected decode/encode profiles.
- Decode and encode tests produce correct output.
- Vulkan and OpenGL render tests pass.
- Video, compute and CPU load can run concurrently without reset.

## Telemetry

- CPU/GPU temperature is plausible at ambient and under load.
- Reported APU power is compared with wall power over identical intervals.
- `gpu_metrics` parses consistently and exposes its structure version.
- No negative, wrapped or impossible clock/power/current value is accepted.
- Telemetry calibration remains Auto.

## Idle and Low Power

- Measure at the wall after five minutes of true idle.
- Record CPU idle driver/governor and per-state residency.
- Verify GFXOFF is enabled and enters the off state.
- Record PCIe link state and ASPM.
- Change one firmware control per run.
- Require at least three comparable samples per configuration.
- Reject any change causing device loss, link errors, wake failures or increased
  idle power outside measurement noise.

## Beta promotion

Promotion requires default boot, cold boot, ten warm reboots, shutdown/power-on,
one-hour CPU/GPU/memory combined load, clean MCE/EDAC logs and a proven stock
recovery path. Passing static checks alone is insufficient.

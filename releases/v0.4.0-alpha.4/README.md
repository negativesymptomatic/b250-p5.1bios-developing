# BC250 P5.1 Alpha 4

**Experimental, untested firmware. It may make a BC250 board unbootable.** No
hardware validation has been completed. Use only with a verified external SPI
recovery path and accept full responsibility for the result.

Alpha 4 builds on Alpha 3 and conservatively exposes existing P5 controls. It
does not force any platform setting or dangerous SMU value.

## Changes from Alpha 3

- `AMD NBIO Controls` opens the original P5 AMD CBS pages for GFX/UMA, NB/IOMMU and PCIe.
- `SMU LAB - KEEP AUTO` opens the original P5 SMU debug form.
- `Memory Configuration` retains access to the legacy North Bridge form.
- IOMMU and Above 4G remain disabled by default in Main Setup.
- AMD CBS IOMMU, integrated graphics and UMA remain `Auto` by default.
- Every SMU setting remains at its original P5 default.
- Alpha 3 core-unlock, ACPI injection and cold-boot drivers remain byte-identical.

## Important SMU warning

The vendor SMU form contains power, current, thermal and clock fields with
little or no input safety. Leave every SMU option on `Auto` during initial
testing. This release does not add voltage, temperature or current interlocks.

## Reconstruct the candidate

Install `xdelta3`, then run from the repository root:

```sh
./scripts/apply-alpha4.sh /path/to/Robin5.00 \
  /path/to/Robin5.00-to-BC250_5.1-alpha4.xdelta \
  BC250_5.1-alpha4_DO-NOT-FLASH.ROM
```

The script rejects the wrong base image and verifies the reconstructed ROM.

## Conservative first test

1. Boot once without changing any firmware setting.
2. Confirm the three renamed/new menu links open correctly.
3. Leave the entire SMU page on `Auto`.
4. Enable only IOMMU and verify IVRS plus interrupt remapping in Linux.
5. Restore defaults, then test Above 4G separately.
6. Test UMA separately, starting with `Auto`, then 1–4 GiB.
7. Combine features only after each isolated test is stable.

## Expected hashes

- Robin5.00: `0d6f136cb120cf3b2de26d5c4d7f255604fdbf4b9442af5ba55419b95b89aa82`
- Reconstructed Alpha 4: `741cda7f3d20da274e100eb3e554043228087664675783e5509c201de14469ba`
- Alpha 4 Setup PE: `ba914cf343f6aee3ae9bf00617b6490e777dc6446d1ec5879371487093ff524f`

Static comparison found 256 unchanged modules and two expected changes: Setup
and its compressed parent container. The complete pre-DXE region through
`0xADFFFF` is byte-identical to Alpha 3.

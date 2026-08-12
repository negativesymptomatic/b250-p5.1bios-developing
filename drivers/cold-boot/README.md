# BC250-DXEv2-COLD-BOOT

Standalone late-loading DXE driver for the BC-250 that automates a cold boot when requested by another driver.

Example bios using it: https://github.com/RescueMei/BC250-DXEv2-BIOSMOD

NOTE: Auto Cold Boot is only functional on BC250s that are constantly powered or are wired for native ATX control, the BC250 needs standby power to be awoken! BC250s that do not meet this requirement are automatically powered off, but require a manual restart.

## Behavior

The driver waits for `ReadyToBoot` before starting to ensure it can write to the display. Once started it checks the volatile UEFI variable
`DXERequestColdBoot` using the shared BC250 Cold Boot GUID.
If the marker is not present, it does nothing and normal boot continues.

When the marker is present, the driver consumes it, displays a ten-second
countdown, programs an RTC wake alarm one second in the future, enables the
ACPI PM1 RTC wake event, and enters ACPI S5 through the BC-250 PM1 control
block.

If RTC setup fails, it reports the error and continues boot rather than
shutting down without a verified wake path.

## Integration with Other Drivers

For example, `BC250-DXEv2-SMU-Core-Unlock` produces this request marker when it determines a cold boot is necessary.

- Name: `DXERequestColdBoot`
- GUID: `9a9e1be5-7e5b-4b7b-9f2d-5c410b71902e`
- Attributes: `EFI_VARIABLE_BOOTSERVICE_ACCESS`

The marker is deliberately volatile and only exists for the current boot session and is
cleared by reset or power loss. The Cold Boot driver consumes it before the
shutdown sequence, making it one-shot.

This DXE module must be the last to execute, or it will miss the request to reboot from a driver that executes afterwards.

## Build

Container build (Podman is the only container engine I tested.):

```bash
./build_ffs.sh
```

Host build with an existing EDK II workspace and built BaseTools:

```bash
NO_CONTAINER=1 EDK2_DIR=/path/to/edk2 ./build_ffs.sh
```

Artifacts are written to `Build/Output/`:

- `MeiMeiDXEv2_ColdBoot.efi`
- `MeiMeiDXEv2_ColdBoot.ffs`

The `.ffs` can be inserted into an AMI DXE firmware volume with UEFITool.

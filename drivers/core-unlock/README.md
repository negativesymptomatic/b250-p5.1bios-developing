# BC250-DXEv2-SMU-Core-Unlock
v2.1 of my SMU Core Unlock DXE Driver.
Now includes the ability to trigger a cold boot via
https://github.com/RescueMei/BC250-DXEv2-COLD-BOOT
on supported systems!

Made into a separate project so I could better organize it, as this was only ever intended to be a driver.

Reuses the existing setup byte at offset 0x01 from NetworkStackVar, which I have named "8 Core Unlock" in my BIOS.
In a stock 3.00 BIOS, it will be the IPv4 PXE enable setting.

Example bios using it: https://github.com/RescueMei/BC250-DXEv2-BIOSMOD

Credit to https://github.com/rw-r-r-0644 for creating an implementation of the core unlock, which I used as a reference when making this core unlock dxe driver

# BC250-DXEv2-SMU-Core-Unlock

V2 of my DXE driver for the BC250 that performs the all-core enable exploit via the SMU and a warm reset.

## Behavior

This package builds the DXE module `MeiMeiDXEv2_SMU_CoreUnlock`.

The optional automatic cold-boot handoff is implemented by the adjacent
`BC250-DXEv2-COLD-BOOT` project. Install that project's DXE driver separately
when this driver needs to power-cycle the platform after disabling unlock.

Driver logic:

1. Read the bios managed `NetworkStackVar` variable (`D1405D16-7AFC-4695-BB12-41459D3695A2`).
2. If `8 Core Unlock` (only in my bios, it may be an IPv4 PXE setting in others) at offset `0x01` is not enabled and the core mask is still `0xFF`, write the volatile `DXERequestColdBoot` handoff marker for the adjacent Cold Boot driver.
https://github.com/RescueMei/BC250-DXEv2-COLD-BOOT

3. If unlock is disabled with a normal mask, continue boot without action.
4. Read SMN `0x0115A870` via PCI `00:00.0` offsets `0xB8/0xBC`.
5. If the low byte is `0xFF`, exit as we have already enabled the cores.
6. Otherwise, use SMU Queue 3 message 0x98 to trick the SMU into writing 0xFF to the core mask.
7. Verify the mask changed to 0xFF.
8. Issue a warm reset so the next boot enumerates all 8 cores.


## Build

The build helper builds the DXE driver and emits both `.efi` and `.ffs` artifacts.

### Container build

```bash
./build_ffs.sh
```

### Host build

Requirements:

- an existing EDK II workspace
- built BaseTools

```bash
NO_CONTAINER=1 EDK2_DIR=/path/to/edk2 ./build_ffs.sh
```

## Output

Artifacts are written to:

- `Build/Output/MeiMeiDXEv2_SMU_CoreUnlock.efi`
- `Build/Output/MeiMeiDXEv2_SMU_CoreUnlock.ffs`

The `.ffs` can be inserted into an AMI DXE firmware volume with UEFITool.

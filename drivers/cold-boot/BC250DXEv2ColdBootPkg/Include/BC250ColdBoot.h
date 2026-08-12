/**
  Public contract between the requester and the BC-250 cold-boot DXE driver.

  A requester creates BC250_COLD_BOOT_VARIABLE_NAME in the GUID namespace below
  before boot.  The DXE driver detects that marker at ReadyToBoot, consumes it,
  and performs the scheduled ACPI S5 cold-boot sequence exactly once.
**/

#ifndef __BC250_COLD_BOOT_H__
#define __BC250_COLD_BOOT_H__

// Runtime variable name used as the one-shot cold-boot request marker.  The
// variable payload is not interpreted by this driver; its existence is enough.
#define BC250_COLD_BOOT_VARIABLE_NAME  L"DXERequestColdBoot"

// Private package GUID that keeps the request variable separate from unrelated
// platform variables.  Keep this value synchronized with any requester.
#define BC250_COLD_BOOT_VARIABLE_GUID \
  { 0x9a9e1be5, 0x7e5b, 0x4b7b, { 0x9f, 0x2d, 0x5c, 0x41, 0x0b, 0x71, 0x90, 0x2e } }

#endif
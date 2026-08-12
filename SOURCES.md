# Upstream sources and Alpha 3 changes

The Alpha 3 DXE work is based on three projects by jao-marcello. Their original
licenses are preserved in each directory under `drivers/`.

| Component | Upstream | Pinned commit | Alpha 3 hardening |
| --- | --- | --- | --- |
| Core unlock | https://github.com/jao-marcello/BC250-DXEv2-SMU-Core-Unlock | `ab62e00146c2b53a6dcb7850bbd08adb5a1757d8` | Accept only masks `0x77` and `0x7E`; reject unexpected values. |
| Cold boot | https://github.com/jao-marcello/BC250-DXEv2-COLD-BOOT | `504d83966b75826cfb25add4e584a9936884bef2` | Require the exact marker size/value and stop if marker deletion fails. |
| ACPI auto-inject | https://github.com/jao-marcello/BC250-DXEv2-ACPI-AUTOINJECT | `a82efe0ef052c3ecc8c5086f1923cfbab1400d90` | Accept only masks `0x77`, `0x7E`, and `0xFF`; reject unexpected values. |

The copied build scripts also forward `SOURCE_DATE_EPOCH` to improve build
reproducibility. The integration helper in `tools/build_51_alpha3.py` documents
how the guarded FFS drivers were placed in the P5 DXE firmware volume. It is a
research helper, not a one-command public build: it expects legally obtained,
locally extracted P5 firmware objects and external UEFI tooling.

`tools/build_51_alpha4.py` applies the fixed-width Setup/HII navigation changes
used by Alpha 4. It starts from the locally extracted Alpha 3 Setup payload,
changes no hardware defaults, and refuses to proceed if the expected original
strings or IFR byte sequence are not present exactly once.

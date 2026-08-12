# BC250 P5.1 Alpha 3

**Experimental, untested firmware. It may make a BC250 board unbootable.** No
hardware validation has been completed. Use only with a verified recovery path
and accept full responsibility for the result.

The release contains a binary delta, not the proprietary stock firmware. It can
only be applied to the known Robin5.00 image.

## Reconstruct the candidate

Install `xdelta3`, then run from the repository root:

```sh
./scripts/apply-alpha3.sh /path/to/Robin5.00 \
  releases/v0.3.0-alpha.3/Robin5.00-to-BC250_5.1-alpha3.xdelta \
  BC250_5.1-alpha3_DO-NOT-FLASH.ROM
```

The script rejects the wrong base image and verifies the reconstructed ROM.

## Expected hashes

- Robin5.00: `0d6f136cb120cf3b2de26d5c4d7f255604fdbf4b9442af5ba55419b95b89aa82`
- Reconstructed Alpha 3: `412430a2cdd235110acce0c0bd5aec8b370f3c61a5381e7bc5f03a294f79a726`

This release is a research artifact. It is not a recommendation to flash.

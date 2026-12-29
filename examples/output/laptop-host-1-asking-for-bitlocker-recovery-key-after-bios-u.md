# Laptop [HOST_1] asking for BitLocker recovery key after BIOS update
**Category:** Security/Encryption

## Problem
- Laptop [HOST_1] asking for BitLocker recovery key after BIOS update

## Symptoms
- BitLocker recovery screen on every boot since Monday

## Root cause
- found BIOS was updated by the vendor tool without suspending BitLocker, TPM measurements changed

## Fix (step by step)
1. got the recovery key from AD for the user, key [RECOVERY_KEY_1]
2. ran manage-bde -protectors -disable C: then restarted, then manage-bde -protectors -enable C:
3. checked tpm.msc, TPM ready

## Prevention
- next time suspend BitLocker before any BIOS update: Suspend-BitLocker -MountPoint "C:" -RebootCount 1

## Keywords
BIOS, BitLocker, manage-bde, TPM

_Generated in offline demo mode (no AI model)._

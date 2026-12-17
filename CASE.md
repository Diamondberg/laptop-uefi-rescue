# Every restart went back to BIOS. How we reached the desktop

[Русский](CASE.ru.md) · [Home](README.md) · [Data rescue](BACKUP.md) · [Errors and logs](evidence/README.md)

MSI Raider GE78 HX 13VH-283RU, MS-17S1 board, E17S1IMS.114 UEFI, one 2 TB Samsung NVMe SSD, Intel VMD enabled. The laptop worked before the reinstall. The order of events matters. Do not replay the partition changes on your laptop.

## 1. The first symptoms

Windows 11 Setup saw the SSD and copied files. After the first restart MSI Click BIOS opened. Exiting took us right back to setup. Another installation attempt displayed an error whose exact text was lost.

BIOS detected the SSD. F10 showed a confirmation dialog and Yes restarted the computer. A new value survived switching tabs but sometimes reverted after reboot. After sitting unused, the machine occasionally saved just one change. The touchpad pointer moved even when clicks stopped working. The clock showed an old date. The owner had disconnected the battery and RTC battery and updated BIOS from USB. The symptom persisted.

We initially suspected NVRAM or SPI flash. Later, several settings persisted, BootNext worked, and clicks and F10 returned. The Linux and RTC clocks also disagreed, breaking package signature checks until the time was corrected. A single cause for these observations was never established.

## 2. Narrowing it down

1. We prepared Debian Live Xfce on an 8 GB USB drive. F11 launched a working desktop. The private prototype used temporary key-based SSH between two computers. The public version works locally.
2. The original GPT held a 200 MiB ESP, 16 MiB MSR, Windows, 966 MiB WinRE and 21.5 GiB BIOS_RVY. SMART showed zero media errors and 1% used. Linux recognized VMD and read the NVMe drive. These checks cannot exclude all hardware faults.
3. Windows Boot Manager and BCD existed. We tried F11, boot priorities, Fast Boot changes and GRUB chainloading from USB and NVMe. GRUB reported `Application failed, r = 17` several times. One screen also reported a Secure Boot policy error. Status 17 is consistent with EFI_NO_MAPPING. The direct firmware return code is unknown. This does not identify VMD as the cause.
4. An earlier disk state in QEMU/OVMF with a temporary write overlay reached Windows installation at 0%. The physical laptop was failing earlier. Virtual firmware and devices differ.
5. F3 was already failing. We saved the layout and copies of EFI, MSR and WinRE, verified SHA-256 and recorded the BIOS_RVY digest. The factory partition stayed on the SSD. A hash alone cannot restore data.

## 3. Changes made with the owner's permission

**Our owner accepted losing the old Windows partition.** If your projects matter, start with [backup](BACKUP.md). Repartitioning can cost both your data and F3.

- We removed p1–p4 and preserved p5. Repeated NumLock and Fast Boot changes persisted and touchpad clicks returned. Timing alone cannot explain why F10 behaved differently.
- A new experimental 4 GiB FAT32 ESP held Debian Live. It booted without USB, confirming firmware access to NVMe. The extra ESP space was for Live.
- We recreated MSR and NTFS and manually applied the factory Windows 11 image (22621 family) from six split install.swm files on BIOS_RVY. Eight temporary Intel ipfsrv AF_UNIX objects were skipped. We did not perform the full MSI factory procedure.
- We first placed only the signed factory bootmgfw.efi. MSI discovered Windows Boot Manager in UEFI Hard Disk Drive BBS Priorities. The top-level priority list only showed the selected representative of that disk category. F10 worked.
- We adjusted the old BCD copy to match the new ESP and Windows partition IDs and restored EFI resources. One-time selection via BootNext ended in Debian. The later Windows-first, Linux-second order gave the same outcome.
- We staged an experimental entry using RE_DRIVE/RECOVERYCD_ISO, Boot.wim, boot.sdi and its own BCD. We temporarily substituted the main BCD and restored it. The log did not confirm that the separate MSI EFI actually ran. This was not a complete independent factory USB test.
- We restored WinRE to its original free sectors with its original GUID. Its hash matched, and GPT validation passed. The partition held winre.wim, boot.sdi, ReAgent.xml and ReCustomization.xml with the Restore MSI factory settings entry. The WIM contained MSI Recovery applications.
- We backed up the Windows XML, copied the WinRE XML and manually built a main BCD entry for WinRE, recoverysequence, an experimental F3 binding and a ten-second menu. BCDEdit on the helper computer returned Access denied. We verified the objects by a separate reader. F3 produced several logo flashes and Debian started.

## 4. What TPM recorded

Selected events from the last 106-event log with Secure Boot enabled. Four pairs of setup/return markers already preceded event 37. There were 19 such pairs overall.

~~~text
37  image  EFI/Microsoft/Boot/Bootmgfw.efi
38  Entering ROM Based Setup
39  Returning from EFI Application from Boot Option
... repeated firmware events ...
57  image  EFI/Microsoft/Boot/Bootmgfw.efi
... repeated firmware events ...
69  image  EFI/Microsoft/Boot/bootmgfw.efi
70  Entering ROM Based Setup
71  Returning from EFI Application from Boot Option
74  image  EFI/BOOT/BOOTX64.EFI
80  image  grubx64.efi
105 Exit Boot Services Invocation
106 Exit Boot Services Returned with Success
~~~

All three Microsoft measurements share one digest and partition, with a case difference in the path. TPM cannot tell us who requested setup, the application's return status or whether it read BCD. Nineteen pairs do not establish nineteen Windows launches.

SecureBoot=1, SetupMode=0, DeployedMode=1. The trust database contained Microsoft Windows and third-party UEFI certificates from both 2011 and 2023. Event 36 referenced Microsoft Windows Production PCA 2011. Event 73 referenced Microsoft Corporation UEFI CA 2011. A separate signature check passed for the factory loader. Its digest was absent from the inspected dbx hashes. This does not test all policies or later components. Expiry of an old certificate alone does not establish the cause.

## 5. The turning point

The owner revisited Secure Boot. This time it was possible to temporarily disable it and verify the setting after F10. Selecting Windows Boot Manager on Samsung via F11 finally showed Windows 11 / MSI - Windows Recovery Environment. Getting ready, language selection and the desktop followed. The menu returned on reboot. The same SSD was in use, VMD remained enabled and the owner reported Windows working.

**This makes Secure Boot a strong lead.** We also selected Windows manually through F11. No controlled retest with the same BCD and Secure Boot re-enabled has been completed. No specific key, revocation or firmware defect has been established. Disabling protection reduces boot security. Do not adopt it as a permanent fix. Before any changes, have your BitLocker key available, record the original settings and consult the administrator. Never erase PK, db, dbx or TPM. Once backed up, test current signed components and restore protection.

## 6. Why F3 remains a separate question

Selecting our manually created Recovery entry returned **0xc000000f**, required device unavailable. Fans spun up and the laptop powered off. The reason for shutdown is unknown. Later MSI Center rebooted into its own MSI Recovery environment and displayed Making BootDisk on a 64 GB Kingston. MSI Recovery reported success. We checked 475 files and all six factory image parts. A boot test from the finished USB is still pending.

Hardware F3, the main BCD, MSI Center and the factory USB may use different paths. Microsoft describes bootmgfw.efi with /RecoveryBCD and a secondary store at `\EFI\Microsoft\Recovery\BCD`. That store existed in our post-failure ESP backup but lacked a configured WinRE loader. We edited the primary BCD on the new ESP. The exact MSI firmware path and presence of a working secondary store need verification. A manual entry is not equivalent to native registration.

## 7. What to try on another machine

- **SSD missing in firmware and Linux.** Avoid writes and repeated power cycles if failure is suspected. Check the drive, connection and controller.
- **WinPE runs but cannot find the SSD.** Check the manufacturer's controller settings and Intel RST/VMD drivers. Switching VMD can break an existing Windows installation.
- **Linux boots and Windows returns immediately.** After backup, directly boot a current official Windows USB on two PCs up to the first screen without installing. Avoid GRUB for this control test.
- **Only Recovery fails.** Preserve BCD and inspect registration. Compare the MSI Center path, primary and secondary stores, RAM disk objects and WIM/SDI paths. A USB BCD cannot simply replace the internal one. Do not start a reset to test this.

Read-only checks in an elevated Windows Command Prompt. Redact identifiers and private paths before sharing.

~~~bat
reagentc /info
bcdedit /enum all /v
bcdedit /enum firmware /v
~~~

### Documentation

- [MSI GE78 HX 13VH](https://www.msi.com/Laptop/Raider-GE78-%20HX-13VX/support?sub_product=Raider-GE78HX-13VH)
- [MSI F3 limitations](https://us.msi.com/faq/faq-1774) · [MSI Center recovery USB](https://www.msi.com/support/technical_details/NB_OS_Burnrecovery2)
- [Microsoft — hardware recovery button and /RecoveryBCD](https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/add-a-hardware-recovery-button-to-start-windows-re?view=windows-11)
- [REAgentC](https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/reagentc-command-line-options?view=windows-11) · [BCDEdit](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/bcdedit)
- [Microsoft — Secure Boot CA updates](https://support.microsoft.com/en-us/servicing/os/secure-boot/2025/06/windows-secure-boot-certificate-expiration-and-ca-updates) · [MSI FAQ](https://us.msi.com/faq/faq-11305)
- [UEFI status codes](https://uefi.org/specs/UEFI/2.10/Apx_D_Status_Codes.html) · [GRUB EFI source](https://sources.debian.org/src/grub2/2.16-1/grub-core/loader/efi/peimage.c/#L1696)

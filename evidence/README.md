# MSI Raider GE78 HX 13VH error index and boot logs

[Русский](README.ru.md) · [Repair timeline](../CASE.md) · [Save your data](../BACKUP.md)

**Outcome on 17 December 2026.** Windows 11 reached the desktop after we disabled Secure Boot and selected Windows Boot Manager manually with F11. Both conditions changed. We have no controlled result isolating either one. F3 after recovery and booting the finished Kingston still need testing.

## Find a symptom

| Observation | Stage | Evidence and limits |
|---|---|---|
| Back to BIOS after restart, F10 changes sometimes lost | First Windows Setup restart | [Linux snapshots](linux.md) show the SSD and Windows Boot Manager. efivarfs reported 63 KiB free at one point. This did not test NVRAM writes. F10 and touchpad clicks later worked again. |
| `Not live until`, `/usr/bin/sqv`, `file:/run/live/medium` | APT in Debian Live | Linux and RTC dates disagreed. A missing local package source was a separate error. Do not order the boots by these timestamps. |
| `Application failed, r = 17` then `error: image not loaded.` | Starting boot2011.efi from ADATA via GRUB | This single result cannot identify a VMD, disk or certificate failure. |
| Flashing logo, then Debian after F3 | [106 TPM events](f3.tsv) | Events 37, 57 and 69 measure the same bootmgfw.efi PE image. Events 74 and 80 show BOOTX64.EFI and GRUB. The log cannot explain the return or confirm that F3 was handled. |
| `0xc000000f` required device unavailable | Selecting our custom MSI Recovery entry after Windows had reached the desktop | A separate incident. See the comparison below. |

## Three different recovery environments

| Source | Image | Shell | winload.efi |
|---|---|---|---|
| Kingston UEFI BCD | sources/Boot.wim on boot media | LaunchRecover.exe | 10.0.22621.1 |
| Our saved BCD13 recovery entry | Recovery/WindowsRE/winre.wim on GPT partition 4 | recenv.exe | 10.0.26100.8655 |
| Factory SWM index 2 | Embedded winre.wim | recenv.exe | 10.0.22621.1 |

The Kingston UEFI BCD matched the factory template we started from. Our BCD13 specified a partition and different WIM and SDI paths. The two boot.sdi files matched byte for byte. Recovery1.exe, Recovery2.exe and dvdRecovery1.exe matched between the two WinRE versions. The version difference alone does not explain the failure. BCD13 predates the successful Windows login. We did not capture MSI Center’s temporary boot configuration.

## Source notes

- [Early TPM extract](Raider-TPM-28-36.tsv) and [BCD.windows12 attempt](Raider-TPM-Windows12.tsv) come from separate boots. Event numbers restart. The F3 table retains measured EFI application digests only. A dash marks an omitted field. A PE digest differs from a whole-file SHA-256.
- [wimlib output](verification.md) covers Boot.wim, the saved WinRE, both indexes across all six SWM parts and the embedded WinRE. All 475 local files matched the SHA-256 values computed while reading the USB. Extra integrity tables were absent. Two comparison extractions reported NTFS permission warnings.
- Original reports in Russian cover [overnight tests before Windows started](night.ru.md) and [recovery checks](recovery.ru.md). Screen errors were transcribed from photos. Logs are excerpts with identifiers removed or replaced. Keep raw logs, keys, disk images and TPM dumps out of public issues.

To test the USB, stop at the first MSI menu and exit. **Do not run Restore as a test.** The factory script can erase the SSD partition table.

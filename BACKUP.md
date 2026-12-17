# Save projects from C: first

[Русский](BACKUP.ru.md) · [Build the USB](USB.md) · [Case](CASE.md)

**We removed the old C: only because the owner explicitly accepted data loss. This is not a troubleshooting step.** If the SSD holds the only copy of a project, postpone Setup, MSI Restore, resets, filesystem repair, partitioning and bootloader writes until the backup is verified.

## Stop conditions

- If the SSD disappears, produces I/O errors, hangs during reads or reports growing SMART errors, avoid repeated scans. Consider a recovery specialist for irreplaceable data. An expert may choose [GNU ddrescue](https://www.gnu.org/software/ddrescue/) with a mapfile and separate destination. The helper below is for healthy drives only.
- For BitLocker, device encryption, RAID, dynamic disks, LVM or unknown filesystems, stop. Use [your own recovery key](https://support.microsoft.com/en-us/windows/security/encryption/back-up-your-bitlocker-recovery-key) in a trusted Windows/WinPE environment. Do not send the key to anyone or clear TPM. EFS files also require the certificate and private key.
- If Windows hibernated or NTFS is dirty, never force mounting or remove hiberfil.sys. If mounting fails, a healthy unencrypted NTFS partition can still be imaged without mounting. That also preserves existing corruption.
- If Windows runs, close applications, save projects, export databases and back up there first. Cloud placeholders may not contain local data.

## Identify the source and destination

Boot Debian Live. Connect a **second physical USB disk** with sufficient free space on NTFS, ext4 or exFAT. Do not use your boot stick or another partition on the source disk. Open only the destination in the file manager. Keep the Windows source unmounted.

~~~bash
lsblk -o NAME,MODEL,TRAN,SIZE,TYPE,FSTYPE,MOUNTPOINTS
findmnt -T /run/live/medium
~~~

Linux has no C: drive letter. Check models, capacities, filesystem types and partition layout. Stop if uncertain. The examples assume Windows on /dev/nvme0n1p3 and an external disk mounted at /media/user/BACKUP. **Replace both** with your actual values. Do not disconnect either disk during the operation. Only simple partitions are supported. The helper asks for COPY before writing. Choose one or both methods.

## A. Critical folders first

~~~bash
sudo python3 -I /run/live/medium/save.py /dev/nvme0n1p3 "/media/user/BACKUP" --folder "Users/Alex/Projects"
~~~

The source path is case-sensitive and relative to the Windows partition root. If the account name is unknown, `--folder Users` is possible, but profiles often contain links. Each run creates a fresh Rescue-* directory. Include .git, uncommitted work, Desktop, Documents, AppData, credentials, local databases and projects outside Users. Protect the destination.

The helper copies regular files including dotfiles. It does not preserve Windows permissions, NTFS streams, timestamps, empty directories or links. It stops on links or special files. Prefer an image if metadata matters. Cloud-only OneDrive files may be absent from disk.

## B. Byte-for-byte image of the Windows partition

~~~bash
sudo python3 -I /run/live/medium/save.py /dev/nvme0n1p3 "/media/user/BACKUP" --image
~~~

A 1.8 TiB partition needs more than 1.8 TiB free even if only 80 GB is used. Windows.img excludes separate EFI, MSR, WinRE, OEM partitions and GPT. Full-disk recovery requires additional planning. The image can include deleted data and secrets. Never publish it.

## Verify

Wait for COPY VERIFIED. Any error means the partial directory is not a verified backup. Safely eject, reconnect and substitute the actual path below.

~~~bash
cd "/media/user/BACKUP/Rescue-EXAMPLE" && sha256sum -c SHA256SUMS
~~~

Expect OK for every file. Open several projects **from the external disk** and inspect .git, source files and database exports. For an image, check file access by mounting the copy read-only. Matching hashes do not establish completeness or bootability. Keep the original intact until verification succeeds.

# Linux · UEFI · NVMe

## Early RTC / Первые показания RTC

~~~text
Mon Apr 13 07:41:46 PM UTC 2026
rtc_time	: 10:28:00
rtc_date	: 2022-06-06
~~~

## Debian Live USB / До изменения разметки

~~~text
MSI v2
Microsoft UEFI CA 2023
Microsoft Windows Production PCA 2011
Windows UEFI CA 2023

--- date -u ---
Mon Apr 13 07:38:34 PM UTC 2026

--- cat /proc/driver/rtc ---
rtc_time	: 10:46:15
rtc_date	: 2022-06-06
--- cat /sys/class/dmi/id/product_name /sys/class/dmi/id/bios_version /sys/class/dmi/id/bios_date ---
Raider GE78HX 13VH
E17S1IMS.114
10/16/2025

--- lsblk -o NAME,TRAN,SIZE,RO,FSTYPE,PARTTYPE,MOUNTPOINT ---
NAME        TRAN    SIZE RO FSTYPE   PARTTYPE                             MOUNTPOINT
loop0               2.9G  1 squashfs                                      /run/live/rootfs/filesystem.squashfs
sda         usb     7.2G  0
└─sda1              7.2G  0 vfat     0xc                                  /run/live/medium
--- efibootmgr -v ---
timeout: failed to run command ‘efibootmgr’: No such file or directory
status 127

--- df -h /sys/firmware/efi/efivars ---
Filesystem      Size  Used Avail Use% Mounted on
efivarfs        192K  125K   63K  67% /sys/firmware/efi/efivars

--- mokutil --sb-state ---
timeout: failed to run command ‘mokutil’: No such file or directory
status 127
Boot0001 Windows Boot Manager active True
GPT ID-07 device /dev/nvme0n1p1
EFI path \EFI\Microsoft\Boot\bootmgfw.efi
Boot0002 UEFI: ADATA USB Flash Drive 0.00, Partition 1 active True
BootCurrent 0002
BootOrder 0001 0002
SecureBoot 0001

--- fdisk -l /dev/nvme0n1 ---
Disk /dev/nvme0n1: 1.86 TiB, 2048408248320 bytes, 4000797360 sectors
Disk model: SAMSUNG MZVL22T0HBLB-00B00
Units: sectors of 1 * 512 = 512 bytes
Sector size (logical/physical): 512 bytes / 512 bytes
I/O size (minimum/optimal): 512 bytes / 512 bytes
Disklabel type: gpt
Disk identifier: ID-01

Device              Start        End    Sectors  Size Type
/dev/nvme0n1p1       2048     411647     409600  200M EFI System
/dev/nvme0n1p2     411648     444415      32768   16M Microsoft reserved
/dev/nvme0n1p3     444416 3953743871 3953299456  1.8T Microsoft basic data
/dev/nvme0n1p4 3953743872 3955722239    1978368  966M Windows recovery environment
/dev/nvme0n1p5 3955722240 4000796671   45074432 21.5G Windows recovery environment
--- cat /sys/class/nvme/nvme0/model /sys/class/nvme/nvme0/firmware_rev /sys/class/nvme/nvme0/state ---
SAMSUNG MZVL22T0HBLB-00B00
GXB7601Q
live
critical_warning 0
temp_K 315
spare_pct 100
used_pct 1
power_hours 4152
unsafe_shutdowns 212
media_errors 0
error_entries 0
EFI partition /dev/nvme0n1p1
~~~

## After F3 / После попытки F3

~~~text
Raider GE78HX 13VH
E17S1IMS.114
Wed Dec 16 08:29:36 PM UTC 2026
NAME         SIZE FSTYPE   LABEL
loop0        2.9G squashfs
nvme0n1      1.9T
├─nvme0n1p1    4G vfat     MSITEST
├─nvme0n1p2   16M
├─nvme0n1p3  1.8T ntfs     Windows
├─nvme0n1p4  966M ntfs
└─nvme0n1p5 21.5G ntfs     BIOS_RVY
[    0.000000] Kernel is locked down from EFI Secure Boot; see man kernel_lockdown.7
[    0.000000] secureboot: Secure boot enabled
SecureBoot 01
SetupMode 00
DeployedMode 01
AuditMode 00
BootOrder 02000100
BootCurrent 0100
BootNext absent
OsIndications 0000000000000000
LastBootFailed 00000000
Boot0000 MSI Factory Recovery
Boot0001 UEFI OS
Boot0002 Windows Boot Manager
~~~

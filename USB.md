# Make the USB on a working computer

[Русский](USB.ru.md) · [Home](README.md) · [Next: save data](BACKUP.md)

**Use a separate blank stick.** Do not reuse the only Windows installer or MSI Recovery disk. The builder writes an ordinary folder. It never formats a disk. This is an extracted UEFI layout for x86-64, not a BIOS/Legacy or ARM image.

1. Download this repository via **Code → Download ZIP** and extract it. Open a terminal in the folder containing build.py. Inspect the scripts. Install [Python 3.11 or newer](https://www.python.org/downloads/) and ensure Windows tar.exe is available. Linux needs bsdtar (Debian package libarchive-tools).
2. Download [Debian Live Xfce amd64](https://www.debian.org/CD/live/) and the matching SHA256SUMS and signature. [Verify the signed list](https://www.debian.org/CD/verify), find the exact filename, then rename the ISO to debian.iso in this folder. Replace YOUR_VERIFIED_SHA256 with the 64 hex digits for that ISO. The builder checks the digest you provide. It cannot authenticate the source of that digest. Use a trusted Debian image only. Keep at least 10 GB free on the working computer.
3. Use an empty **single FAT32 partition** on an 8–32 GB USB stick. If formatting is required, back up the stick, confirm the model and capacity, then use the system format dialog on that USB volume only. Formatting destroys files. Leave the target empty. Never select the laptop SSD. The build will refuse an existing output directory or an incompatible ISO. After a failure, choose another new directory.

## Windows PowerShell

Run the first four commands, inspect the results, then replace **E** in the last line with the actual USB letter. Use your installed Python version if newer. The copy script checks the destination, asks for confirmation, and compares every copied file with the manifest.

~~~powershell
py -3.11 .\build.py .\debian.iso .\USB YOUR_VERIFIED_SHA256
Get-Disk | Format-Table Number,FriendlyName,BusType,Size,IsBoot,IsSystem
Get-Partition | Format-Table DiskNumber,DriveLetter,Size
Get-Volume | Format-Table DriveLetter,FileSystem,FileSystemLabel,SizeRemaining
.\Copy-Usb.ps1 -Letter E
~~~

If PowerShell blocks scripts, leave system policy alone. Copy the **contents** of USB manually to the empty stick using Explorer, then check with PowerShell (replace E).

~~~powershell
Get-Content .\USB\SHA256SUMS | ForEach-Object {
    $hash,$name = $_ -split '  ',2
    if ((Get-FileHash -LiteralPath (Join-Path 'E:\' $name) -ErrorAction Stop).Hash -ne $hash) { throw $name }
    "OK $name"
}
~~~

## Linux

~~~bash
python3 build.py ./debian.iso ./USB YOUR_VERIFIED_SHA256
lsblk -o NAME,MODEL,TRAN,SIZE,FSTYPE,MOUNTPOINTS
~~~

Mount the empty stick with the file manager. Check the target path and change the example below. If any hidden files exist, inspect them first. Do not delete them blindly. The copy below runs only for an empty mounted directory.

~~~bash
dest=/media/$USER/RESCUE
mountpoint -q "$dest" && test -z "$(ls -A "$dest")" &&
cp -r --no-clobber USB/. "$dest/" && sync &&
(cd "$dest" && sha256sum -c SHA256SUMS)
~~~

## Boot and verify

Check that EFI/boot/bootx64.efi, boot/grub/grub.cfg and live/filesystem.squashfs are at the USB root. Eject safely. On the affected laptop open the one-time boot menu (F11 on our MSI) and select the UEFI USB. Leave disk and security settings unchanged. If the stick is rejected, check the downloaded image and try unmodified Debian Live before changing firmware settings.

- First entry: open a terminal on the live desktop and run the command below.
- Second entry: [Debian live-config](https://manpages.debian.org/trixie/live-config-doc/live-config.7.en.html) runs the report hook in RAM with basic graphics. Read `cat /run/laptop-uefi.txt`. If missing, use the manual command. This entry runs hooks from the medium as root, so keep it trusted.

~~~bash
sudo python3 -I /run/live/medium/diagnose.py | tee /tmp/laptop-uefi.txt
~~~

The report disappears at shutdown. Copy it to another drive before rebooting. Review it before sharing. A live boot can update firmware state. The scripts do not change firmware variables. TPM reflects the current boot only. An absent event is not proof of a failed component.

**Testing limits:** built from a Debian 13 Xfce ISO on Windows. No physical boot or Secure Boot compatibility guarantee. If your distribution has a different layout or a file ≥4 GiB, use an unmodified official Debian Live USB and put diagnose.py and save.py on a separate trusted drive. Replace the script paths in these instructions accordingly.

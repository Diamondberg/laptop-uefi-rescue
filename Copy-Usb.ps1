# Run on Windows after building the USB folder. No formatting or partitioning.
param(
    [Parameter(Mandatory)][ValidatePattern('^[a-zA-Z]$')][string]$Letter,
    [string]$Source = '.\USB'
)
$ErrorActionPreference = 'Stop'
$src = (Resolve-Path -LiteralPath $Source).Path
$root = $Letter.ToUpper() + ':\'
$manifest = Join-Path $src 'SHA256SUMS'
$files = @(Get-Content -LiteralPath $manifest | ForEach-Object {
    if ($_ -notmatch '^([0-9a-f]{64})  ([a-z0-9._+-]+(?:/[a-z0-9._+-]+)*)$') {throw 'Invalid manifest'}
    $rel = $Matches[2]
    $hash = $Matches[1]
    if ($rel.Split('/') -contains '..' -or $rel.Split('/') -contains '.') {throw 'Unsafe path'}
    $file = Get-Item -LiteralPath (Join-Path $src $rel)
    if ((Get-FileHash -LiteralPath $file.FullName).Hash -ne $hash) {throw "Source mismatch: $rel"}
    [pscustomobject]@{Path=$rel; Hash=$hash; Size=$file.Length}
})
foreach($required in 'EFI/boot/bootx64.efi','EFI/boot/grubx64.efi','diagnose.py','save.py','live/filesystem.squashfs','live/initrd.img','boot/grub/grub.cfg','live/config-hooks/report') {
    if($files.Path -notcontains $required){throw "Missing $required"}
}
if(!($files.Path -match '^live/vmlinuz-')){throw 'Missing kernel'}
function Get-EmptyRescueDisk {
    $d = Get-Partition -DriveLetter $Letter | Get-Disk
    $v = Get-Volume -DriveLetter $Letter
    if ($d.BusType -ne 'USB' -or $d.IsBoot -or $d.IsSystem -or $d.IsReadOnly -or
        $v.FileSystem -ne 'FAT32' -or $v.SizeRemaining -lt (($files | Measure-Object Size -Sum).Sum + 16MB) -or
        @(Get-Partition -DiskNumber $d.Number).Count -ne 1) {throw 'Need a separate single-partition FAT32 USB drive with free space'}
    if (Get-ChildItem -LiteralPath $root -Force | Where-Object { $_.Name -notin @('System Volume Information','$RECYCLE.BIN') }) {
        throw 'Drive is not empty. No overwrite allowed.'
    }
    return $d
}
$disk = Get-EmptyRescueDisk
$disk | Format-Table Number,FriendlyName,BusType,Size
if ((Read-Host "Check the device. Type COPY $Letter to write to $root") -cne "COPY $Letter") {throw 'Cancelled'}
$again = Get-EmptyRescueDisk
if ($disk.Number -ne $again.Number -or $disk.UniqueId -ne $again.UniqueId) {throw 'Disk changed'}
foreach($entry in $files){
    $dst = Join-Path $root $entry.Path
    [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($dst))
    [IO.File]::Copy((Join-Path $src $entry.Path),$dst,$false)
    if ((Get-FileHash -LiteralPath $dst).Hash -ne $entry.Hash) {throw "USB mismatch: $dst"}
}
[IO.File]::Copy($manifest,(Join-Path $root 'SHA256SUMS'),$false)
Write-Host 'USB files verified. Safely eject, then test boot on the laptop.'

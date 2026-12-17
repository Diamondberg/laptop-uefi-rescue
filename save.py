"""Copy a healthy offline Windows partition, or regular files from one folder."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile


def run(*cmd):
    return subprocess.check_output(cmd, text=True).strip()


def parent(dev):
    if run("lsblk", "-dnro", "TYPE", dev) != "part":
        raise ValueError("Only simple disk partitions are supported")
    disk = run("lsblk", "-dnro", "PKNAME", dev)
    if not disk or run("lsblk", "-dnro", "TYPE", "/dev/" + disk) != "disk":
        raise ValueError("Cannot identify physical disk")
    return disk


def check_disks(source, target):
    src, dst = parent(source), parent(target)
    if src == dst:
        raise ValueError("Source and backup must be on different physical disks")
    if run("lsblk", "-dnro", "TRAN", "/dev/" + dst) != "usb":
        raise ValueError("Select a separate USB backup disk")
    if run("lsblk", "-nr", "-o", "MOUNTPOINTS", source):
        raise ValueError("Source must be unmounted")
    if run("lsblk", "-dnro", "FSTYPE", source) != "ntfs":
        raise ValueError("Expected plain NTFS. Check encryption or filesystem.")
    if run("lsblk", "-dnro", "FSTYPE", target) not in ("ntfs", "ext4", "exfat"):
        raise ValueError("Destination must be NTFS, ext4 or exFAT")
    return src, dst


def copy_verify(src, dst, expected):
    free = shutil.disk_usage(dst.parent).free
    if free < expected + 64 * 1024**2:
        raise ValueError("Not enough free space")
    h = hashlib.sha256()
    total = 0
    with src.open("rb") as reader, dst.open("xb") as writer:
        while chunk := reader.read(4 * 1024**2):
            h.update(chunk)
            writer.write(chunk)
            total += len(chunk)
        writer.flush()
        os.fsync(writer.fileno())
    if total != expected:
        raise ValueError("Unexpected length")
    with dst.open("rb") as saved:
        if hashlib.file_digest(saved, "sha256").digest() != h.digest():
            raise ValueError("Verification failed")
    return h.hexdigest()


def tree(root, rel):
    if rel.is_absolute() or ".." in rel.parts or not rel.parts:
        raise ValueError("Choose a relative directory, e.g. Users")
    path = root
    for item in rel.parts:
        path = path / item
        if path.is_symlink() or not path.is_dir():
            raise ValueError("Missing directory or link: " + str(path))
    def walk(folder):
        for obj in folder.iterdir():
            mode = obj.lstat().st_mode
            if stat.S_ISDIR(mode):
                yield from walk(obj)
            elif stat.S_ISREG(mode):
                yield obj
            else:
                raise ValueError("Link/special file. Use image mode: " + str(obj))
    yield from walk(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="unmounted Windows NTFS partition")
    parser.add_argument("destination", type=Path, help="mount point of a separate USB disk")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--folder", type=Path)
    mode.add_argument("--image", action="store_true")
    args = parser.parse_args()
    if os.geteuid() != 0:
        raise SystemExit("Use sudo python3 -I")
    os.umask(0o077)
    src, dest = args.source.resolve(strict=True), args.destination.resolve(strict=True)
    if not src.is_block_device() or not dest.is_mount() or dest == Path("/"):
        raise ValueError("Check source and destination mount point")
    # Hold the mount as cwd. Never fall back to a directory on the Live filesystem.
    os.chdir(dest)
    target = run("findmnt", "-nro", "SOURCE", "--target", ".")
    if not target.startswith("/dev/") or not Path(target).is_block_device():
        raise ValueError("Unsupported mount")
    disks = check_disks(src, target)
    size = int(run("blockdev", "--getsize64", src))
    print("READ", src, disks[0], size, "bytes | SAVE", target, disks[1], dest)
    print("Free bytes:", shutil.disk_usage(".").free)
    if input("Verify both devices. Type COPY to proceed: ") != "COPY":
        raise SystemExit("Cancelled")
    if check_disks(src, target) != disks:
        raise ValueError("Device change")
    out = Path(tempfile.mkdtemp(prefix="Rescue-", dir="."))
    print("New directory:", out, flush=True)
    with (out / "SHA256SUMS").open("x", encoding="utf-8") as manifest:
        if args.image:
            h = copy_verify(src, out / "Windows.img", size)
            print(h, " Windows.img", file=manifest)
        else:
            root = Path(tempfile.mkdtemp(dir="/run"))
            try:
                subprocess.run(["mount", "-t", "ntfs-3g", "-o",
                                "ro,norecover,nodev,noexec,nosuid", src, root], check=True)
                try:
                    if "ro" not in run("findmnt", "-nro", "OPTIONS", "--target", root).split(","):
                        raise ValueError("Read-only mount required")
                    files = list(tree(root, args.folder))
                    if not files or sum(f.stat().st_size for f in files) > shutil.disk_usage(".").free:
                        raise ValueError("Empty folder or insufficient space")
                    for f in files:
                        rel = f.relative_to(root)
                        if any(c in str(rel) for c in "\r\n\\"):
                            raise ValueError("Unsupported name. Use image mode")
                        dst = out / "files" / rel
                        dst.parent.mkdir(parents=True, exist_ok=True)
                        h = copy_verify(f, dst, f.stat().st_size)
                        print(h, " files/" + str(rel), file=manifest)
                finally:
                    subprocess.run(["umount", root], check=True)
            finally:
                if not root.is_mount():
                    root.rmdir()
    os.sync()
    print("COPY VERIFIED. Reconnect and check SHA256SUMS before relying on it.")


if __name__ == "__main__":
    main()

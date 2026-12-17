"""Build a new FAT32-ready directory. Never partition or format a device."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess

HERE = Path(__file__).resolve().parent


def digest(path):
    with path.open("rb") as fp:
        return hashlib.file_digest(fp, "sha256").hexdigest()


def build(iso, out, expected):
    if out.exists() or out.is_symlink():
        raise SystemExit("Choose a NEW output folder. Existing folders are refused.")
    if not re.fullmatch("[0-9a-fA-F]{64}", expected) or digest(iso) != expected.lower():
        raise SystemExit("ISO SHA-256 mismatch. Nothing written.")
    tar = "tar.exe" if os.name == "nt" else "bsdtar"
    files = subprocess.check_output([tar, "-tf", str(iso)], text=True).splitlines()
    selected = []
    for pattern in (r"EFI/boot/bootx64\.efi", r"EFI/boot/grubx64\.efi",
                    r"live/filesystem\.squashfs", r"live/initrd\.img",
                    r"live/vmlinuz-[a-zA-Z0-9.+_-]+-amd64"):
        matches = [f for f in files if re.fullmatch(pattern, f, re.I)]
        if len(matches) != 1:
            raise SystemExit(f"Unsupported ISO layout: {pattern}")
        selected.append(matches[0])
    out.mkdir()
    subprocess.run([tar, "-xf", str(iso), "-C", str(out), *selected], check=True)
    for name in selected:
        p = out / name
        if p.is_symlink() or not p.is_file() or not 0 < p.stat().st_size < 2**32:
            raise SystemExit(f"Not a FAT32-compatible regular file: {name}")
    cfg = out / "boot/grub/grub.cfg"
    cfg.parent.mkdir(parents=True)
    cfg.write_text((HERE / "grub.cfg").read_text().replace("@KERNEL@", selected[-1]),
                   encoding="ascii", newline="\n")
    for src, target in (("diagnose.py", "diagnose.py"), ("save.py", "save.py"),
                        ("live-hook", "live/config-hooks/report")):
        dest = out / target
        dest.parent.mkdir(exist_ok=True)
        dest.write_bytes((HERE / src).read_bytes().replace(b"\r\n", b"\n"))
        dest.chmod(0o755)
    paths = sorted(f for f in out.rglob("*") if f.is_file())
    (out / "SHA256SUMS").write_text("".join(
        f"{digest(f)}  {f.relative_to(out).as_posix()}\n" for f in paths), newline="\n")
    print(f"Ready: {out}. Copy its contents to an empty FAT32 USB. Do not copy the ISO.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("iso", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("sha256", help="Expected hash from Debian's verified SHA256SUMS")
    args = cli.parse_args()
    build(args.iso.resolve(), args.output, args.sha256)

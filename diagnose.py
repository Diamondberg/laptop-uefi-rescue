#!/usr/bin/env python3
"""Local UEFI triage. Print a minimal report without mounting disks."""
import datetime
import hashlib
import os
from pathlib import Path
import re
import struct
import subprocess

EFI = Path("/sys/firmware/efi/efivars")
GLOBAL = "8be4df61-93ca-11d2-aa0d-00e098032b8c"
TPM = Path("/sys/kernel/security/tpm0/binary_bios_measurements")
IMAGES = {"bootmgfw.efi", "bootx64.efi", "grubx64.efi", "shimx64.efi",
          "winload.efi", "winre.efi", "msirecovery.efi"}
ACTIONS = {b"Entering ROM Based Setup", b"Returning from EFI Application from Boot Option",
           b"Calling EFI Application from Boot Option", b"Exit Boot Services Invocation",
           b"Exit Boot Services Returned with Success"}


def variable(key):
    return (EFI / (key + "-" + GLOBAL)).read_bytes()[4:]


def image_name(nodes):
    names = []
    while nodes:
        kind, sub, length = struct.unpack_from("<BBH", nodes)
        if length < 4 or length > len(nodes):
            raise ValueError("invalid device path")
        if (kind, sub) == (4, 4):
            names.append(nodes[4:length].decode("utf-16-le", "replace").rstrip("\0"))
        nodes = nodes[length:]
    base = "".join(names).replace("\\", "/").split("/")[-1].lower()
    return base if base in IMAGES else "other/unknown"


def boot_entry(data):
    active, length = struct.unpack_from("<IH", data)
    start = next((i+2 for i in range(6, len(data)-1, 2) if data[i:i+2] == b"\0\0"), None)
    if start is None or start+length > len(data):
        raise ValueError("invalid boot entry")
    return ("active " if active & 1 else "inactive ") + image_name(data[start:start+length])


def events(data):
    # TCG PC Client crypto-agile log. Skip the legacy Spec ID event.
    if not data[32:48].startswith(b"Spec ID Event03"):
        raise ValueError("unsupported TPM log")
    pos = 32 + struct.unpack_from("<I", data, 28)[0]
    if pos > len(data):
        raise ValueError("truncated header")
    index = 0
    while pos < len(data):
        index += 1
        pcr, kind, count = struct.unpack_from("<III", data, pos)
        pos += 12
        if not 1 <= count <= 16:
            raise ValueError("digest count")
        sha = ""
        for _ in range(count):
            alg = struct.unpack_from("<H", data, pos)[0]
            pos += 2
            size = {4:20, 11:32, 12:48, 13:64, 18:32}.get(alg)
            if not size:
                raise ValueError("unknown digest")
            if alg == 11:
                sha = data[pos:pos+size].hex()
            pos += size
        length = struct.unpack_from("<I", data, pos)[0]
        pos += 4
        if length > len(data)-pos:
            raise ValueError("truncated event")
        body = data[pos:pos+length]
        pos += length
        if kind == 0x80000003:
            n = struct.unpack_from("<Q", body, 24)[0]
            if n > len(body)-32:
                raise ValueError("truncated EFI path")
            yield index, pcr, "image " + image_name(body[32:32+n]) + " " + sha
        elif kind == 0x80000007 and body.rstrip(b"\0") in ACTIONS:
            yield index, pcr, body.rstrip(b"\0").decode("ascii")


def main():
    print("Laptop UEFI Rescue | UTC", datetime.datetime.now(datetime.timezone.utc).isoformat())
    for key in ("product_name", "bios_version", "bios_date"):
        try:
            text = (Path("/sys/class/dmi/id") / key).read_text().strip()
            print(key, re.sub(r"[^a-zA-Z0-9.+ _/-]", "?", text)[:100])
        except OSError:
            print(key, "unavailable")
    try:
        rtc = Path("/proc/driver/rtc").read_text().splitlines()
        print(*(s for s in rtc if s.startswith(("rtc_time", "rtc_date"))))
    except OSError:
        print("RTC unavailable")
    try:
        print(subprocess.check_output(["/usr/bin/lsblk", "-o", "KNAME,TYPE,TRAN,SIZE,RO,FSTYPE,PARTTYPE", "--exclude", "7,253"],
                                      text=True, timeout=15, stderr=subprocess.DEVNULL))
    except (OSError, subprocess.SubprocessError):
        print("lsblk unavailable")
    print("UEFI interface:", EFI.parent.is_dir(), "| VMD driver present:", Path("/sys/module/vmd").exists())
    for key in ("SecureBoot", "SetupMode", "DeployedMode", "BootCurrent", "BootNext", "BootOrder"):
        try:
            val = variable(key)
            if key.startswith("Boot"):
                print(key, " ".join(f"{x:04X}" for x, in struct.iter_unpack("<H", val)))
            else:
                print(key, val[0])
        except (OSError, IndexError, struct.error):
            print(key, "absent/unreadable")
    for path in sorted(EFI.glob("Boot????-" + GLOBAL)):
        try:
            print(path.name[:8], boot_entry(path.read_bytes()[4:]))
        except (OSError, ValueError, struct.error):
            print(path.name[:8], "unreadable")
    try:
        data = TPM.read_bytes()
        print("Current boot TPM log SHA256", hashlib.sha256(data).hexdigest())
        for row in events(data):
            print(*row)
    except (OSError, ValueError, struct.error):
        print("TPM log unavailable, unsupported or incomplete")
    print("Review before sharing. Measurements alone do not prove execution or failure.")


if __name__ == "__main__":
    if os.name != "posix" or not Path("/proc/sys/kernel").exists():
        raise SystemExit("Run in Linux.")
    main()

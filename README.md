# Laptop UEFI Rescue

**[Русская версия](README.ru.md)** · [Build the USB](USB.md) · [Save your projects](BACKUP.md) · [The full repair story](CASE.md) · [Errors and logs](evidence/README.md)

Windows disappeared after the first reboot. The laptop kept opening BIOS. A Linux USB still worked. We spent a night troubleshooting an MSI Raider GE78 HX and finally reached the Windows 11 desktop. This repository documents the wrong turns as well as the result.

## Does this look familiar?

- Windows Setup copied its files, restarted, then sent you straight to firmware setup.
- BIOS sees the SSD. F11 even lists Windows Boot Manager, but choosing it flashes the logo and returns to setup or the next OS.
- F10 asks for confirmation. Some changes seem to vanish after a restart. On our machine, touchpad clicks sometimes stopped while the pointer still moved.
- F3 no longer opens MSI recovery. Linux Live boots reliably. Later, selecting our manually created recovery entry gave `0xc000000f`.
- After temporarily disabling Secure Boot, our Windows menu appeared and setup finished. **This single result does not identify the root cause.**

One matching symptom is enough to start with diagnostics. If the SSD disappears or reports read errors, skip repeated boot attempts and see [data rescue](BACKUP.md). If Windows already runs, back up there first.

## Give this to a local AI agent

> Open https://github.com/Diamondberg/laptop-uefi-rescue and read AGENTS.md and USB.md. Help me build a Debian diagnostic USB. Inspect the code, verify the official ISO and identify the target by model, size and USB bus. Show me the target before writing. Never erase anything without explicit approval. Verify the copied files. My projects may be on C:. Before repairs, help me save them to a second physical drive and verify the copy. Stop before changing the internal disk, firmware or encryption.

A chat-only assistant can guide you. Writing the USB requires access to your computer. A separate 8–32 GB empty FAT32 stick, another computer, Python 3.11+ and a verified Debian Live Xfce amd64 ISO are the simplest starting point.

## Start here

1. [Build and boot](USB.md). The first menu entry starts a live desktop. The second collects a local report in RAM.
2. [Back up files or image Windows](BACKUP.md). A separate backup drive is essential. Nothing is sent over the network.
3. [Compare the symptoms, evidence and next tests](CASE.md). Preserve the report before rebooting.

**Scope:** x86-64 UEFI laptops. General triage applies across brands. F3, BIOS_RVY and MSI Center are vendor-specific. No firmware, Windows images, private keys, remote access or automatic repair are bundled. This public rebuild has passed assembly and offline checks. It has not been boot-tested on physical hardware. The earlier private prototype ran on the Raider. Treat recovery as experimental.

[Debian Live](https://www.debian.org/CD/live/) · [Verify Debian media](https://www.debian.org/CD/verify) · [Microsoft BitLocker recovery](https://support.microsoft.com/en-us/windows/security/encryption/back-up-your-bitlocker-recovery-key)

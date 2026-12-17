# Laptop UEFI Rescue

## [Читать на русском](README.ru.md) · [Read in English](#english)

[Собрать флешку](USB.ru.md) · [Спасти проекты](BACKUP.ru.md) · [История ремонта](CASE.ru.md) · [Ошибки и журналы](evidence/README.ru.md)

После первой перезагрузки установщика Windows ноутбук начал открывать BIOS. Linux с флешки работал. За ночь диагностики MSI Raider GE78 HX мы проверили несколько версий и в итоге увидели рабочий стол Windows 11. Здесь собраны и удачные шаги, и ошибки.

## Похоже на ваш случай?

- Установщик Windows скопировал файлы. После перезагрузки продолжения установки нет, снова BIOS.
- SSD виден. По F11 есть Windows Boot Manager, но после выбора мигает логотип и опять открывается BIOS или запускается другая ОС.
- F10 просит подтвердить изменения, а после перезапуска часть настроек возвращается. У нас курсор иногда двигался, но клик тачпада пропадал.
- F3 перестала открывать восстановление MSI. Linux Live загружается. Позже наш вручную добавленный пункт Recovery выдал `0xc000000f`.
- После временного отключения Secure Boot появилось меню Windows и завершилась установка. **Точная причина остаётся открытой.**

Даже при частичном совпадении можно начать с диагностики. Если SSD пропадает или выдаёт ошибки чтения, прекратите повторные пуски и переходите к [спасению данных](BACKUP.ru.md). Если Windows уже работает, начните с копии данных прямо в ней.

## Скопируйте это ИИ-агенту с доступом к компьютеру

> Открой https://github.com/Diamondberg/laptop-uefi-rescue и прочитай AGENTS.md и USB.ru.md. Помоги собрать диагностическую флешку Debian. Проверь код, официальный ISO, модель, объём и шину USB. Покажи мне выбранный накопитель до записи. Ничего не стирай без отдельного согласия. Проверь записанные файлы. На C: могут быть проекты. До ремонта помоги скопировать их на другой физический диск и проверить копию. Остановись до изменений внутреннего диска, прошивки или шифрования.

Обычный чат может подсказать шаги. Для записи нужен доступ к компьютеру. Проще всего начать с отдельной пустой флешки FAT32 на 8–32 ГБ, исправного компьютера, Python 3.11+ и проверенного ISO Debian Live Xfce amd64.

## Порядок действий

1. [Собрать флешку и загрузиться](USB.ru.md). Первый пункт запускает рабочий стол, второй собирает отчёт в оперативной памяти.
2. [Скопировать проекты или снять образ Windows](BACKUP.ru.md). Нужен отдельный диск для копии. Скрипты ничего не отправляют по сети.
3. [Сверить наблюдения с историей ремонта](CASE.ru.md). Сохраните отчёт до перезапуска.

**Совместимость.** Ноутбуки x86-64 с UEFI. Общие проверки применимы к разным маркам. F3, BIOS_RVY и MSI Center относятся к MSI. Здесь нет прошивок, образов Windows, ключей, удалённого доступа или автоматического ремонта. Публичный вариант прошёл сборку и автономные проверки. На реальном ноутбуке запускался ранний частный прототип. Загрузку публичной версии на железе ещё предстоит проверить.

[Debian Live](https://www.debian.org/CD/live/) · [Проверка ISO](https://www.debian.org/CD/verify) · [Ключ восстановления BitLocker](https://support.microsoft.com/en-us/windows/security/encryption/back-up-your-bitlocker-recovery-key)

---

## English

**[Русская версия](README.ru.md)** · [Build the USB](USB.md) · [Save your projects](BACKUP.md) · [The full repair story](CASE.md) · [Errors and logs](evidence/README.md)

Windows disappeared after the first reboot. The laptop kept opening BIOS. A Linux USB still worked. We spent a night troubleshooting an MSI Raider GE78 HX and finally reached the Windows 11 desktop. This repository documents the wrong turns as well as the result.

### Does this look familiar?

- Windows Setup copied its files, restarted, then sent you straight to firmware setup.
- BIOS sees the SSD. F11 even lists Windows Boot Manager, but choosing it flashes the logo and returns to setup or the next OS.
- F10 asks for confirmation. Some changes seem to vanish after a restart. On our machine, touchpad clicks sometimes stopped while the pointer still moved.
- F3 no longer opens MSI recovery. Linux Live boots reliably. Later, selecting our manually created recovery entry gave `0xc000000f`.
- After temporarily disabling Secure Boot, our Windows menu appeared and setup finished. **This single result does not identify the root cause.**

One matching symptom is enough to start with diagnostics. If the SSD disappears or reports read errors, skip repeated boot attempts and see [data rescue](BACKUP.md). If Windows already runs, back up there first.

### Give this to a local AI agent

> Open https://github.com/Diamondberg/laptop-uefi-rescue and read AGENTS.md and USB.md. Help me build a Debian diagnostic USB. Inspect the code, verify the official ISO and identify the target by model, size and USB bus. Show me the target before writing. Never erase anything without explicit approval. Verify the copied files. My projects may be on C:. Before repairs, help me save them to a second physical drive and verify the copy. Stop before changing the internal disk, firmware or encryption.

A chat-only assistant can guide you. Writing the USB requires access to your computer. A separate 8–32 GB empty FAT32 stick, another computer, Python 3.11+ and a verified Debian Live Xfce amd64 ISO are the simplest starting point.

### Start here

1. [Build and boot](USB.md). The first menu entry starts a live desktop. The second collects a local report in RAM.
2. [Back up files or image Windows](BACKUP.md). A separate backup drive is essential. Nothing is sent over the network.
3. [Compare the symptoms, evidence and next tests](CASE.md). Preserve the report before rebooting.

**Scope:** x86-64 UEFI laptops. General triage applies across brands. F3, BIOS_RVY and MSI Center are vendor-specific. No firmware, Windows images, private keys, remote access or automatic repair are bundled. This public rebuild has passed assembly and offline checks. It has not been boot-tested on physical hardware. The earlier private prototype ran on the Raider. Treat recovery as experimental.

[Debian Live](https://www.debian.org/CD/live/) · [Verify Debian media](https://www.debian.org/CD/verify) · [Microsoft BitLocker recovery](https://support.microsoft.com/en-us/windows/security/encryption/back-up-your-bitlocker-recovery-key)

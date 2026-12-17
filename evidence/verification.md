# wimlib 1.14.5 · Final output / Итоги проверок

Repeated progress lines omitted. Повторяющиеся строки прогресса пропущены.

## boot-verify

~~~text
[WARNING] "Kingston-MSI-verify\sources\Boot.wim" does not contain integrity information.  Skipping integrity check.
Verifying metadata for image 1 of 1
Verifying file data: 1336 MiB of 1336 MiB (100%) done
"Kingston-MSI-verify\sources\Boot.wim" was successfully verified.
~~~

## previous-winre

~~~text
[WARNING] "WinRE-compare/winre.wim" does not contain integrity information.  Skipping integrity check.
Verifying metadata for image 1 of 1
Verifying file data: 2054 MiB of 2054 MiB (100%) done
"WinRE-compare/winre.wim" was successfully verified.
~~~

## factory-verify

~~~text
[WARNING] "Kingston-MSI-verify\RECOVERY_DVD\install.swm" does not contain integrity information.  Skipping integrity check.
[WARNING] "Kingston-MSI-verify\RECOVERY_DVD\install2.swm" does not contain integrity information.  Skipping integrity check.
[WARNING] "Kingston-MSI-verify\RECOVERY_DVD\install3.swm" does not contain integrity information.  Skipping integrity check.
[WARNING] "Kingston-MSI-verify\RECOVERY_DVD\install4.swm" does not contain integrity information.  Skipping integrity check.
[WARNING] "Kingston-MSI-verify\RECOVERY_DVD\install5.swm" does not contain integrity information.  Skipping integrity check.
[WARNING] "Kingston-MSI-verify\RECOVERY_DVD\install6.swm" does not contain integrity information.  Skipping integrity check.
Verifying metadata for image 1 of 2
Verifying metadata for image 2 of 2
Verifying file data: 32 GiB of 32 GiB (100%) done
"Kingston-MSI-verify\RECOVERY_DVD\install.swm" was successfully verified.
~~~

## extract-oem

~~~text
Extracting file data: 500 MiB of 500 MiB (100%) done
[WARNING] Extraction to "WinRE-compare\OEM" complete, but with one or more warnings:
[WARNING] - Could not set security descriptor at all
            on 1 files or directories.
[WARNING] To fully restore all security descriptors, run the program
          with Administrator rights.
Done extracting files.
~~~

## factory-winre

~~~text
[WARNING] "WinRE-compare\OEM\winre.wim" does not contain integrity information.  Skipping integrity check.
Verifying metadata for image 1 of 1
Verifying file data: 1362 MiB of 1362 MiB (100%) done
"WinRE-compare\OEM\winre.wim" was successfully verified.
~~~

## extract-loader

~~~text
Extracting file data: 2815 KiB of 2815 KiB (100%) done
[WARNING] Extraction to "WinRE-compare\OEM" complete, but with one or more warnings:
[WARNING] - Could not set security descriptor at all
            on 1 files or directories.
[WARNING] To fully restore all security descriptors, run the program
          with Administrator rights.
Done extracting files.
~~~

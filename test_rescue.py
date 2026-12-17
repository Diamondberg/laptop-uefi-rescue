import unittest
from unittest.mock import patch
from pathlib import Path
import tempfile
import struct
import build
import diagnose
import save


class RescueTests(unittest.TestCase):
    def test_same_disk(self):
        with patch.object(save, "parent", return_value="nvme0n1"):
            with self.assertRaisesRegex(ValueError, "different physical"):
                save.check_disks("p3", "p5")

    def test_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp)/"source", Path(tmp)/"output"
            a.write_bytes(b"x"*123456)
            self.assertEqual(save.copy_verify(a,b,123456), build.digest(a))
            with self.assertRaises(FileExistsError):
                save.copy_verify(a,b,123456)
            with self.assertRaises(ValueError):
                list(save.tree(Path(tmp), Path("../data")))

    def test_image(self):
        path = "\\EFI\\Microsoft\\Boot\\bootmgfw.efi\0".encode("utf-16le")
        nodes = struct.pack("<BBH",4,4,len(path)+4)+path
        self.assertEqual(diagnose.image_name(nodes),"bootmgfw.efi")
        with self.assertRaises(ValueError):
            diagnose.image_name(bytes(4))
        self.assertEqual(diagnose.boot_entry(struct.pack("<IH",1,len(nodes))+bytes(2)+nodes),
                         "active bootmgfw.efi")
        with self.assertRaises(ValueError):
            list(diagnose.events(bytes(100)))

    def test_build_refusal(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            iso = root / "fake.iso"
            iso.write_bytes(b"invalid")
            with self.assertRaises(SystemExit):
                build.build(iso, root, "0"*64)
            with self.assertRaises(SystemExit):
                build.build(iso, root/"new", "0"*64)
            self.assertFalse((root/"new").exists())


if __name__ == "__main__":
    unittest.main()

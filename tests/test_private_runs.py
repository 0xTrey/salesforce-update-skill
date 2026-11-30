import json
import os
import tempfile
import unittest
from pathlib import Path

from scripts.salesforce_update import ensure_dir, json_dump


class PrivateRunFilesTest(unittest.TestCase):
    def test_run_files_are_private_with_permissive_umask(self):
        with tempfile.TemporaryDirectory() as temporary:
            service_root = Path(temporary) / "salesforce-update"
            run_root = service_root / "runs"
            run_dir = run_root / "synthetic-run"
            old_umask = os.umask(0)
            try:
                ensure_dir(service_root)
                ensure_dir(run_root)
                ensure_dir(run_dir)
                context = run_dir / "context.json"
                json_dump(context, {"synthetic": "account record"})
            finally:
                os.umask(old_umask)

            for directory in (service_root, run_root, run_dir):
                self.assertEqual(directory.stat().st_mode & 0o777, 0o700)
            self.assertEqual(context.stat().st_mode & 0o777, 0o600)
            self.assertEqual(json.loads(context.read_text()), {"synthetic": "account record"})

            context.chmod(0o644)
            json_dump(context, {"synthetic": "replaced"})
            self.assertEqual(context.stat().st_mode & 0o777, 0o600)
            self.assertEqual(json.loads(context.read_text()), {"synthetic": "replaced"})


if __name__ == "__main__":
    unittest.main()

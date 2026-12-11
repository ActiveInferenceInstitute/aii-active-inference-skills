import json
import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

from aii_skills import intake


class SourceIntakeTest(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.data_dir = Path(temporary.name) / "data"
        package_data = Path(intake.__file__).with_name("data")
        shutil.copytree(package_data, self.data_dir)
        self.lock_path = self.data_dir / "sources.json"
        self.lock = json.loads(self.lock_path.read_text(encoding="utf-8"))
        self.copied = next(row for row in self.lock["sources"] if row["mode"] == "adapt")

    def write_lock(self):
        self.lock_path.write_text(json.dumps(self.lock), encoding="utf-8")

    def test_offline_plan_uses_locked_sources(self):
        with patch.object(intake, "_PublicMetadata") as metadata:
            result = intake.plan_sources(self.data_dir)
        metadata.assert_not_called()
        self.assertTrue(all(item["status"] == "pinned" for item in result["sources"]))
        self.assertEqual(len(result["sources"]), len(self.lock["sources"]))

    def test_modified_copied_payload_is_rejected(self):
        (self.data_dir / self.copied["payload"]).write_text("different", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Checksum mismatch"):
            intake.validate_sources(self.data_dir)

    def test_path_escape_and_symlink_are_rejected(self):
        source = self.copied
        path = self.data_dir / source["payload"]
        source["payload"] = "../outside.md"
        self.write_lock()
        with self.assertRaisesRegex(ValueError, "Unsafe source path"):
            intake.validate_sources(self.data_dir)
        source["payload"] = path.relative_to(self.data_dir).as_posix()
        self.write_lock()
        other = self.data_dir / "other.md"
        path.rename(other)
        path.symlink_to(other)
        with self.assertRaisesRegex(ValueError, "Symlink"):
            intake.validate_sources(self.data_dir)

    def test_copy_requires_a_reviewed_license(self):
        self.copied["license"] = "LicenseRef-Unknown"
        self.write_lock()
        with self.assertRaisesRegex(ValueError, "reviewed redistribution license"):
            intake.validate_sources(self.data_dir)

    def test_online_plan_detects_candidate_and_pinned_drift(self):
        row = self.copied
        api = Mock()
        api.public_head.return_value = "a" * 40
        api.blob.side_effect = [
            row["git_blob_sha1"],
            "b" * 40,
            row["license_git_blob_sha1"],
            row["license_git_blob_sha1"],
        ]
        result = intake._compare_source(row, api)
        self.assertEqual(result["status"], "review-required")
        self.assertEqual(result["changed_paths"], [row["path"]])
        api.blob.side_effect = None
        api.blob.return_value = "c" * 40
        self.assertEqual(intake._compare_source(row, api)["status"], "rejected")

    def test_truncated_tree_walk_rejects_paths_below_regular_files(self):
        api = intake._PublicMetadata()
        api.get = Mock(return_value={"tree": [{"path": "file", "type": "blob", "mode": "100644"}]})
        self.assertIsNone(api._walk_tree("repos/example/public/git/trees/abc", "file/child"))

    def test_metadata_requires_public_visibility_before_loading_a_ref(self):
        api = intake._PublicMetadata()
        api.get = Mock(
            return_value={"full_name": "Example/Public", "visibility": "private", "private": True}
        )
        with self.assertRaisesRegex(ValueError, "visibility"):
            api.public_head("Example/Public")
        api.get.assert_called_once_with("repos/Example/Public")

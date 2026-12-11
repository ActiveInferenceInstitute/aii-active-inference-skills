import json
import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

from aii_skills import intake, inventory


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
        api.public_source.return_value = (row["repository"], "a" * 40)
        api.blob.side_effect = [
            row["git_blob_sha1"],
            "b" * 40,
            row["license_git_blob_sha1"],
            row["license_git_blob_sha1"],
            *(digest for rights in row["rights"] for digest in [rights["git_blob_sha1"]] * 2),
        ]
        result = intake._compare_source(row, api)
        self.assertEqual(result["status"], "review-required")
        self.assertEqual(result["changed_paths"], [row["path"]])
        api.blob.side_effect = None
        api.blob.return_value = "c" * 40
        self.assertEqual(intake._compare_source(row, api)["status"], "rejected")

    def test_online_rename_and_rights_drift_require_review(self):
        row = self.copied
        api = Mock()
        renamed = "docxology/renamed-cogsec"
        api.public_source.return_value = (renamed, row["revision"])
        rights = row["rights"][0]
        api.blob.side_effect = [
            row["git_blob_sha1"],
            row["git_blob_sha1"],
            row["license_git_blob_sha1"],
            row["license_git_blob_sha1"],
            rights["git_blob_sha1"],
            "d" * 40,
        ]
        result = intake._compare_source(row, api)
        api.public_source.assert_called_once_with(row["repository"], row["repository_id"])
        self.assertEqual(result["status"], "review-required")
        self.assertTrue(result["renamed"])
        self.assertEqual(result["candidate_repository"], renamed)
        self.assertEqual(result["changed_paths"], [rights["path"]])
        self.assertTrue(intake.source_plan_failed({"sources": [result]}))
        self.assertFalse(intake.source_plan_failed({"sources": [{"status": "same-content"}]}))

    def test_stable_id_rejects_owner_transfers(self):
        api = intake._PublicMetadata()
        api.get = Mock(
            return_value={
                "id": 1,
                "full_name": "Different/Name",
                "visibility": "public",
                "private": False,
            }
        )
        with self.assertRaisesRegex(ValueError, "identity"):
            api.public_source("Example/Name", 1)
        api.get.assert_called_once_with("repositories/1")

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

    def test_public_inventory_compares_identity_without_writes(self):
        path = self.data_dir / "repositories.json"
        rows = json.loads(path.read_text(encoding="utf-8"))["repositories"]
        known = next(row for row in rows if row["status"] == "active")
        self_row = next(row for row in rows if row["status"] == "self")
        response = []
        for row in rows:
            name = row["name"]
            if row is known:
                name = "ActiveInferenceInstitute/renamed-example"
            response.append(
                {
                    "id": row["id"] if row is not self_row else 10000000000,
                    "full_name": name,
                    "archived": row["status"] == "archived",
                    "default_branch": row["default_branch"],
                    "private": False,
                    "visibility": "public",
                }
            )
        with patch.object(inventory, "_PublicMetadata") as fake:
            fake.return_value.get.return_value = response
            result = inventory.plan_inventory(self.data_dir)
        self.assertEqual(result["summary"], {"changed": 1, "self-available": 1})
        self.assertEqual(json.loads(path.read_text(encoding="utf-8"))["repositories"], rows)

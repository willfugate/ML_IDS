"""
test_feature_extraction.py

Placeholder unit tests for the feature extraction module.
"""

import unittest
import pandas as pd
from typing import Dict, Any

# Assuming feature_extractor can be imported correctly
# import sys
# sys.path.insert(0, '..') # Adjust path if necessary
from ml_ids.feature_extraction.feature_extractor import (
    extract_process_ancestry,
    extract_command_line_tokens,
    extract_failed_login_features,
    extract_new_binary_detection_features,
    featurize_event,
    featurize_batch
)

class TestFeatureExtraction(unittest.TestCase):

    def setUp(self):
        self.sample_event_process = {
            "timestamp": 1678886400.0,
            "hostname": "WIN-HOST-01",
            "os": "Windows",
            "event_id": "Sysmon_ProcessCreate",
            "process_name": "notepad.exe",
            "command_line": "notepad.exe C:\\Users\\Public\\document.txt",
            "user": "Administrator",
            "parent_process": "explorer.exe",
            "telemetry_type": "process_event",
            "new_binary_indicator": False
        }
        self.sample_event_malicious_process = {
            "timestamp": 1678886400.0,
            "hostname": "WIN-HOST-01",
            "os": "Windows",
            "event_id": "Sysmon_ProcessCreate",
            "process_name": "powershell.exe",
            "command_line": "powershell.exe -NoP -NonI -Exec Bypass",
            "user": "Administrator",
            "parent_process": "cmd.exe",
            "telemetry_type": "process_event",
            "new_binary_indicator": False
        }
        self.sample_event_login_failed = {
            "timestamp": 1678886400.0,
            "hostname": "LINUX-HOST-01",
            "os": "Linux",
            "event_id": "auditd_login",
            "user": "baduser",
            "login_status": "failed",
            "telemetry_type": "authentication_event"
        }

    def test_extract_process_ancestry(self):
        features = extract_process_ancestry(self.sample_event_process)
        self.assertIn("feature_process_ancestry_depth", features)
        self.assertEqual(features["feature_parent_process_name"], "explorer.exe")
        self.assertEqual(features["feature_is_child_of_explorer"], 1)

    def test_extract_command_line_tokens(self):
        features = extract_command_line_tokens(self.sample_event_process)
        self.assertIn("feature_cmd_line_length", features)
        self.assertGreater(features["feature_cmd_line_length"], 0)
        self.assertEqual(features["feature_has_suspicious_cmd_token"], 0)

        malicious_features = extract_command_line_tokens(self.sample_event_malicious_process)
        self.assertEqual(malicious_features["feature_has_suspicious_cmd_token"], 1)

    def test_extract_failed_login_features(self):
        features = extract_failed_login_features(self.sample_event_login_failed)
        self.assertIn("feature_is_failed_login", features)
        self.assertEqual(features["feature_is_failed_login"], 1)

    def test_extract_new_binary_detection_features(self):
        features = extract_new_binary_detection_features(self.sample_event_process)
        self.assertIn("feature_is_new_binary", features)
        self.assertEqual(features["feature_is_new_binary"], 0)

        event_new_binary = self.sample_event_process.copy()
        event_new_binary["new_binary_indicator"] = True
        features_new = extract_new_binary_detection_features(event_new_binary)
        self.assertEqual(features_new["feature_is_new_binary"], 1)

    def test_featurize_event(self):
        featurized = featurize_event(self.sample_event_process)
        self.assertIn("feature_process_ancestry_depth", featurized)
        self.assertIn("event_hostname", featurized)

    def test_featurize_batch(self):
        events = [self.sample_event_process, self.sample_event_login_failed]
        df = featurize_batch(events)
        self.assertIsInstance(df, pd.DataFrame)
        self.assertEqual(len(df), 2)
        self.assertIn("feature_is_failed_login", df.columns)

if __name__ == '__main__':
    unittest.main()

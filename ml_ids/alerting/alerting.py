"""
alerting.py

This script is responsible for generating security alerts based on ML model predictions
and integrating them with SIEM systems or dashboards.
"""

import json
import time
from typing import Dict, Any, List
import os

class AlertingSystem:
    """
    A class to handle the generation and forwarding of security alerts.
    """
    def __init__(self, siem_integration_enabled: bool = False, alert_sink_path: str = "ml_ids/alerts.jsonl"):
        """
        Initializes the AlertingSystem.

        Args:
            siem_integration_enabled (bool): If True, attempts to integrate with a SIEM (placeholder).
            alert_sink_path (str): Path to a file where alerts will be logged (JSONL format).
        """
        self.siem_integration_enabled = siem_integration_enabled
        self.alert_sink_path = alert_sink_path
        print(f"Alerting system initialized. SIEM integration: {self.siem_integration_enabled}")

    def generate_alert(self, event: Dict[str, Any], severity: str, rule_id: str, description: str) -> Dict[str, Any]:
        """
        Generates a standardized security alert.

        Args:
            event (Dict[str, Any]): The original or featurized telemetry event that triggered the alert.
            severity (str): The severity of the alert (e.g., "low", "medium", "high", "critical").
            rule_id (str): A unique identifier for the detection rule or model.
            description (str): A human-readable description of the alert.

        Returns:
            Dict[str, Any]: A dictionary representing the generated alert.
        """
        alert_id = f"alert_{int(time.time())}_{os.urandom(4).hex()}"
        alert = {
            "alert_id": alert_id,
            "timestamp": time.time(),
            "severity": severity,
            "rule_id": rule_id,
            "description": description,
            "source_event": event, # Include the event that caused the alert as evidence
            "status": "new",
            "investigation_status": "pending",
            "tags": ["ml-ids", "host-based", severity]
        }
        print(f"Generated alert: {json.dumps(alert, indent=2)}")
        return alert

    def forward_alert(self, alert: Dict[str, Any]):
        """
        Forwards a generated alert to the configured sink (SIEM or local file).

        Args:
            alert (Dict[str, Any]): The alert to forward.
        """
        if self.siem_integration_enabled:
            print(f"Forwarding alert {alert.get('alert_id')} to SIEM (placeholder)...")
            # Placeholder for actual SIEM API integration (e.g., Splunk HEC, Elastic SIEM, custom API)
            pass
        
        # Always log alerts to a local file for auditing/debugging
        with open(self.alert_sink_path, 'a') as f:
            f.write(json.dumps(alert) + '\n')
        print(f"Alert {alert.get('alert_id')} logged to {self.alert_sink_path}")

def main():
    """
    Main function to demonstrate alerting functionality.
    """
    alert_system = AlertingSystem(siem_integration_enabled=False, alert_sink_path="ml_ids/alerts.jsonl")

    # Simulate a scored event that triggers an alert
    simulated_scored_event = {
        "timestamp": time.time(),
        "hostname": "WIN-HOST-01",
        "os": "Windows",
        "event_id": "Sysmon_ProcessCreate",
        "process_name": "malicious.exe",
        "command_line": "malicious.exe --evil-payload",
        "user": "Guest",
        "parent_process": "explorer.exe",
        "telemetry_type": "process_event",
        "feature_process_ancestry_depth": 2,
        "feature_cmd_line_length": 45,
        "feature_has_suspicious_cmd_token": 1,
        "feature_is_failed_login": 0,
        "feature_is_new_binary": 1,
        "prediction": 1, # ML model predicted malicious
        "malicious_probability": 0.98
    }

    if simulated_scored_event.get("prediction") == 1 and simulated_scored_event.get("malicious_probability", 0) > 0.9:
        alert = alert_system.generate_alert(
            event=simulated_scored_event,
            severity="high",
            rule_id="ML_ANOMALY_001",
            description="Potential malicious process execution detected by ML model."
        )
        alert_system.forward_alert(alert)
    else:
        print("No alert generated for the simulated event.")

if __name__ == "__main__":
    main()

"""
feature_extractor.py

This script provides placeholder functions for extracting security-relevant features
from raw telemetry events. These features will be used for training and scoring ML models.
"""

import pandas as pd
import numpy as np
import json
from typing import Dict, Any, List

def extract_process_ancestry(event: Dict[str, Any]) -> Dict[str, Any]:
    """
    Placeholder function to extract process ancestry features.
    This would typically involve looking up parent-child relationships from process events.

    Args:
        event (Dict[str, Any]): A single telemetry event.

    Returns:
        Dict[str, Any]: A dictionary containing extracted process ancestry features.
    """
    # Example: Simple extraction of parent-child process names
    parent_process = event.get("parent_process", "Unknown")
    process_name = event.get("process_name", "Unknown")
    
    features = {
        "feature_process_ancestry_depth": 1, # Placeholder value
        "feature_parent_process_name": parent_process,
        "feature_process_name": process_name,
        "feature_is_child_of_explorer": 1 if parent_process == "explorer.exe" else 0, # Example
    }
    print(f"Extracted process ancestry features: {json.dumps(features)}")
    return features

def extract_command_line_tokens(event: Dict[str, Any]) -> Dict[str, Any]:
    """
    Placeholder function to extract features from command-line arguments.
    This could involve tokenization, entropy calculation, or detection of suspicious keywords.

    Args:
        event (Dict[str, Any]): A single telemetry event.

    Returns:
        Dict[str, Any]: A dictionary containing extracted command line features.
    """
    command_line = event.get("command_line", "")
    tokens = command_line.lower().split()
    
    features = {
        "feature_cmd_line_length": len(command_line), # Example: length of command line
        "feature_cmd_line_token_count": len(tokens), # Example: number of tokens
        "feature_has_suspicious_cmd_token": 1 if any(t in tokens for t in ["powershell", "mimikatz"]) else 0,
    }
    print(f"Extracted command line token features: {json.dumps(features)}")
    return features

def extract_failed_login_features(event: Dict[str, Any]) -> Dict[str, Any]:
    """
    Placeholder function to extract features related to failed login attempts.
    This could include counts of failed logins, time-based aggregations, etc.

    Args:
        event (Dict[str, Any]): A single telemetry event.

    Returns:
        Dict[str, Any]: A dictionary containing extracted failed login features.
    """
    login_status = event.get("login_status", "N/A")
    features = {
        "feature_is_failed_login": 1 if login_status == "failed" else 0,
        "feature_failed_login_count_1h": 0, # Placeholder for aggregation
    }
    print(f"Extracted failed login features: {json.dumps(features)}")
    return features

def extract_new_binary_detection_features(event: Dict[str, Any]) -> Dict[str, Any]:
    """
    Placeholder function for new binary detection features.
    This would typically involve tracking seen binaries and identifying new ones.

    Args:
        event (Dict[str, Any]): A single telemetry event.

    Returns:
        Dict[str, Any]: A dictionary containing extracted new binary detection features.
    """
    process_name = event.get("process_name", "Unknown")
    
    # In a real scenario, this would involve a persistent store of known binaries
    is_new_binary = 1 if "new_binary_indicator" in event and event["new_binary_indicator"] else 0 # Example

    features = {
        "feature_is_new_binary": is_new_binary,
        "feature_binary_path_entropy": 0.5, # Placeholder for entropy calculation
    }
    print(f"Extracted new binary detection features: {json.dumps(features)}")
    return features

def featurize_event(event: Dict[str, Any]) -> Dict[str, Any]:
    """
    Main function to orchestrate feature extraction from a single telemetry event.

    Args:
        event (Dict[str, Any]): A raw telemetry event.

    Returns:
        Dict[str, Any]: The original event augmented with extracted features.
    """
    extracted_features = {}
    event_type = event.get("telemetry_type", "generic")

    # Apply relevant feature extraction functions based on event type or content
    if event_type == "process_event":
        extracted_features.update(extract_process_ancestry(event))
        extracted_features.update(extract_command_line_tokens(event))
        extracted_features.update(extract_new_binary_detection_features(event))
    elif event_type == "authentication_event":
        extracted_features.update(extract_failed_login_features(event))
    
    # Add other common features or event metadata
    extracted_features.update({
        "event_timestamp": event.get("timestamp"),
        "event_hostname": event.get("hostname"),
        "event_os": event.get("os"),
        "event_id": event.get("event_id"),
    })

    return {**event, **extracted_features}

def featurize_batch(events: List[Dict[str, Any]]) -> pd.DataFrame:
    """
    Featurizes a batch of telemetry events.

    Args:
        events (List[Dict[str, Any]]): A list of raw telemetry events.

    Returns:
        pd.DataFrame: A Pandas DataFrame where each row is a featurized event.
    """
    featurized_data = [featurize_event(event) for event in events]
    return pd.DataFrame(featurized_data)

def main():
    """
    Main function to demonstrate feature extraction functionality.
    """
    sample_events = [
        {
            "timestamp": time.time() - 100,
            "hostname": "WIN-HOST-01",
            "os": "Windows",
            "event_id": "Sysmon_ProcessCreate",
            "process_name": "powershell.exe",
            "command_line": "powershell.exe -c Get-WmiObject Win32_ComputerSystem",
            "user": "Administrator",
            "parent_process": "cmd.exe",
            "telemetry_type": "process_event"
        },
        {
            "timestamp": time.time() - 50,
            "hostname": "LINUX-HOST-01",
            "os": "Linux",
            "event_id": "auditd_login",
            "user": "user_malicious",
            "login_status": "failed",
            "telemetry_type": "authentication_event"
        },
        {
            "timestamp": time.time(),
            "hostname": "WIN-HOST-01",
            "os": "Windows",
            "event_id": "Sysmon_ProcessCreate",
            "process_name": "calc.exe",
            "command_line": "calc.exe",
            "user": "User1",
            "parent_process": "explorer.exe",
            "telemetry_type": "process_event",
            "new_binary_indicator": True
        }
    ]

    print("\n--- Demonstrating single event featurization ---")
    featurized_event = featurize_event(sample_events[0])
    print(f"Featurized single event: {json.dumps(featurized_event, indent=2)}")

    print("\n--- Demonstrating batch featurization ---")
    featurized_df = featurize_batch(sample_events)
    print("Featurized DataFrame:")
    print(featurized_df.to_string())

if __name__ == "__main__":
    main()

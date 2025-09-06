"""
pipeline.py

This script is responsible for ingesting telemetry events and forwarding them to
 either a Kafka topic for real-time processing or a local staging folder for batch processing.
"""

import json
import os
import time
from typing import Dict, Any

# Placeholder for Kafka integration
try:
    from kafka import KafkaProducer
    KAFKA_AVAILABLE = True
except ImportError:
    KAFKA_AVAILABLE = False
    print("KafkaProducer not available. Please install 'kafka-python' if you intend to use Kafka.")

class TelemetryPipeline:
    """
    A class to handle the ingestion and forwarding of telemetry data.
    """

    def __init__(self, kafka_brokers: str = 'localhost:9092', staging_dir: str = 'local_staging'):
        """
        Initializes the TelemetryPipeline.

        Args:
            kafka_brokers (str): Comma-separated string of Kafka broker addresses.
            staging_dir (str): Directory to store events if using local staging.
        """
        self.kafka_brokers = kafka_brokers
        self.staging_dir = staging_dir
        self.producer = None

        if KAFKA_AVAILABLE:
            try:
                self.producer = KafkaProducer(bootstrap_servers=self.kafka_brokers,
                                                value_serializer=lambda v: json.dumps(v).encode('utf-8'))
                print(f"Kafka producer initialized for brokers: {self.kafka_brokers}")
            except Exception as e:
                print(f"Could not initialize Kafka producer: {e}. Falling back to local staging.")
                self.producer = None
        
        os.makedirs(self.staging_dir, exist_ok=True)
        print(f"Local staging directory '{self.staging_dir}' ensured.")

    def send_to_kafka(self, topic: str, event: Dict[str, Any]):
        """
        Sends a telemetry event to a Kafka topic.

        Args:
            topic (str): The Kafka topic to send the event to.
            event (Dict[str, Any]): The telemetry event to send.
        """
        if self.producer:
            try:
                future = self.producer.send(topic, event)
                record_metadata = future.get(timeout=10)
                print(f"Sent event to Kafka topic '{record_metadata.topic}' partition {record_metadata.partition} offset {record_metadata.offset}")
            except Exception as e:
                print(f"Failed to send event to Kafka: {e}. Saving to local staging instead.")
                self._save_to_local_staging(event)
        else:
            print("Kafka producer not initialized. Saving to local staging.")
            self._save_to_local_staging(event)

    def _save_to_local_staging(self, event: Dict[str, Any]):
        """
        Saves a telemetry event to a local staging directory.

        Args:
            event (Dict[str, Any]): The telemetry event to save.
        """
        timestamp_str = time.strftime("%Y%m%d%H%M%S", time.gmtime(event.get("timestamp", time.time())))
        filename = os.path.join(self.staging_dir, f"event_{timestamp_str}_{os.urandom(4).hex()}.json")
        with open(filename, 'w') as f:
            json.dump(event, f, indent=2)
        print(f"Saved event to local staging: {filename}")

    def ingest_and_forward(self, event: Dict[str, Any], use_kafka: bool = True, kafka_topic: str = 'telemetry_events'):
        """
        Ingests a telemetry event and forwards it either to Kafka or local staging.

        Args:
            event (Dict[str, Any]): The telemetry event to ingest.
            use_kafka (bool): If True, attempts to send to Kafka. Otherwise, saves to local staging.
            kafka_topic (str): The Kafka topic to use if sending to Kafka.
        """
        print(f"Ingesting event: {event.get('event_id', 'N/A')} from {event.get('hostname', 'N/A')}")
        if use_kafka and self.producer:
            self.send_to_kafka(kafka_topic, event)
        else:
            self._save_to_local_staging(event)

    def close(self):
        """
        Closes the Kafka producer if it was initialized.
        """
        if self.producer:
            self.producer.close()
            print("Kafka producer closed.")

def main():
    """
    Main function to demonstrate pipeline functionality.
    """
    pipeline = TelemetryPipeline(staging_dir='ml_ids/local_staging')

    # Simulate some events from agents
    sample_event_windows = {
        "timestamp": time.time(),
        "hostname": "WIN-HOST-01",
        "os": "Windows",
        "event_id": "Sysmon_ProcessCreate",
        "process_name": "cmd.exe",
        "command_line": "cmd.exe /c whoami",
        "user": "User1",
        "telemetry_type": "process_event"
    }

    sample_event_linux = {
        "timestamp": time.time(),
        "hostname": "LINUX-HOST-01",
        "os": "Linux",
        "event_id": "auditd_login",
        "user": "baduser",
        "login_status": "failed",
        "telemetry_type": "authentication_event"
    }

    print("\n--- Demonstrating local staging ---")
    pipeline.ingest_and_forward(sample_event_windows, use_kafka=False)
    time.sleep(1)
    pipeline.ingest_and_forward(sample_event_linux, use_kafka=False)

    print("\n--- Demonstrating Kafka (if available) ---")
    pipeline.ingest_and_forward(sample_event_windows, use_kafka=True)
    time.sleep(1)
    pipeline.ingest_and_forward(sample_event_linux, use_kafka=True)

    pipeline.close()

if __name__ == "__main__":
    main()

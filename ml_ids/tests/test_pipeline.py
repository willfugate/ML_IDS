"""
test_pipeline.py

Placeholder unit tests for the telemetry ingestion and forwarding pipeline.
"""

import unittest
import json
import os
from unittest.mock import patch, MagicMock

# Assuming TelemetryPipeline can be imported correctly
# import sys
# sys.path.insert(0, '..') # Adjust path if necessary
from ml_ids.pipeline.pipeline import TelemetryPipeline

class TestPipeline(unittest.TestCase):

    def setUp(self):
        self.test_staging_dir = "test_local_staging"
        os.makedirs(self.test_staging_dir, exist_ok=True)

    def tearDown(self):
        # Clean up test staging directory
        if os.path.exists(self.test_staging_dir):
            for f in os.listdir(self.test_staging_dir):
                os.remove(os.path.join(self.test_staging_dir, f))
            os.rmdir(self.test_staging_dir)

    @patch('ml_ids.pipeline.pipeline.KafkaProducer')
    def test_ingest_and_forward_local_staging(self, MockKafkaProducer):
        """
        Test that events are saved to local staging when Kafka is not used or fails.
        """
        MockKafkaProducer.return_value = MagicMock() # Mock Kafka producer
        pipeline = TelemetryPipeline(staging_dir=self.test_staging_dir)
        
        sample_event = {
            "event_id": "test_event_001",
            "hostname": "test_host",
            "timestamp": 1234567890.0
        }

        pipeline.ingest_and_forward(sample_event, use_kafka=False)

        # Assert that a file was created in the staging directory
        self.assertEqual(len(os.listdir(self.test_staging_dir)), 1)
        # Further assertions could include checking file content

    @patch('ml_ids.pipeline.pipeline.KafkaProducer')
    def test_ingest_and_forward_kafka(self, MockKafkaProducer):
        """
        Test that events are sent to Kafka when configured.
        """
        mock_producer_instance = MagicMock()
        MockKafkaProducer.return_value = mock_producer_instance
        
        pipeline = TelemetryPipeline(kafka_brokers='localhost:9092', staging_dir=self.test_staging_dir)
        
        sample_event = {
            "event_id": "test_event_002",
            "hostname": "test_host",
            "timestamp": 1234567891.0
        }

        pipeline.ingest_and_forward(sample_event, use_kafka=True, kafka_topic='test_topic')

        # Assert that Kafka producer's send method was called
        mock_producer_instance.send.assert_called_once_with('test_topic', sample_event)
        # Assert that no file was created in local staging (unless Kafka send failed, which is mocked here)
        self.assertEqual(len(os.listdir(self.test_staging_dir)), 0)

if __name__ == '__main__':
    unittest.main()

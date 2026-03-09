"""
Tests for the observability module.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from observability.metrics import (
    MetricsCollector, RequestMetrics, RequestTimer
)


class TestMetricsCollector:
    """Test metrics collection."""
    
    def test_record_request(self):
        """Test recording a request."""
        # Use a fresh collector
        collector = MetricsCollector()
        initial_count = collector.aggregate.total_requests
        
        metrics = RequestMetrics(
            request_id="test-001",
            session_id="session-001",
            latency_ms=150.5,
            tools_used=["search_books"],
            message_length=50,
            response_length=200
        )
        collector.record_request(metrics)
        
        assert collector.aggregate.total_requests == initial_count + 1
    
    def test_guardrail_tracking(self):
        """Test guardrail trigger tracking."""
        collector = MetricsCollector()
        initial_triggers = collector.aggregate.total_guardrail_triggers
        
        metrics = RequestMetrics(
            request_id="test-002",
            guardrail_triggered=True,
            guardrail_reason="off_topic"
        )
        collector.record_request(metrics)
        
        assert collector.aggregate.total_guardrail_triggers == initial_triggers + 1
    
    def test_get_summary(self):
        """Test getting metrics summary."""
        collector = MetricsCollector()
        summary = collector.get_summary()
        
        assert "total_requests" in summary
        assert "avg_latency_ms" in summary
        assert "tool_usage" in summary
        assert "guardrail_categories" in summary


class TestRequestTimer:
    """Test request timing context manager."""
    
    def test_timer_records_latency(self):
        """Timer should record latency."""
        import time
        
        with RequestTimer("test-timer-001") as metrics:
            time.sleep(0.01)  # 10ms
        
        assert metrics.latency_ms > 0


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])

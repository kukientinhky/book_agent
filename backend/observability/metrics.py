"""
Observability module for monitoring and logging agent performance.
Tracks:
- Request/response latency
- Tool usage statistics
- Guardrail trigger rates
- Error rates
- Token usage estimates
- Session metrics
"""
import json
import time
import logging
from datetime import datetime
from typing import Dict, Any, Optional, List
from pathlib import Path
from dataclasses import dataclass, field, asdict
from collections import defaultdict

import config

logger = logging.getLogger(__name__)


# =============================================================================
# Metrics Data Classes
# =============================================================================

@dataclass
class RequestMetrics:
    """Metrics for a single request."""
    request_id: str
    session_id: Optional[str] = None
    timestamp: str = ""
    message_length: int = 0
    response_length: int = 0
    latency_ms: float = 0.0
    tools_used: List[str] = field(default_factory=list)
    guardrail_triggered: bool = False
    guardrail_reason: Optional[str] = None
    search_type: str = ""
    results_count: int = 0
    error: Optional[str] = None
    
    def __post_init__(self):
        if not self.timestamp:
            self.timestamp = datetime.now().isoformat()


@dataclass
class AggregateMetrics:
    """Aggregated metrics over time."""
    total_requests: int = 0
    total_errors: int = 0
    avg_latency_ms: float = 0.0
    max_latency_ms: float = 0.0
    min_latency_ms: float = float('inf')
    total_guardrail_triggers: int = 0
    guardrail_categories: Dict[str, int] = field(default_factory=lambda: defaultdict(int))
    tool_usage: Dict[str, int] = field(default_factory=lambda: defaultdict(int))
    search_type_usage: Dict[str, int] = field(default_factory=lambda: defaultdict(int))
    unique_sessions: set = field(default_factory=set)
    start_time: str = ""
    last_updated: str = ""
    
    def __post_init__(self):
        if not self.start_time:
            self.start_time = datetime.now().isoformat()


# =============================================================================
# Metrics Collector
# =============================================================================

class MetricsCollector:
    """Collects and persists performance metrics."""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self._initialized = True
        self.aggregate = AggregateMetrics()
        self.recent_requests: List[RequestMetrics] = []
        self.max_recent = 100  # Keep last 100 requests in memory
        self.log_file = Path(config.METRICS_LOG_FILE)
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        self._latency_sum = 0.0
        
        # Restore metrics from persisted JSONL log
        self._restore_from_log()
        
        logger.info(f"MetricsCollector initialized. Log file: {self.log_file}")
    
    def _restore_from_log(self):
        """Reload historical metrics from the JSONL log so dashboards survive restarts."""
        if not self.log_file.exists():
            return
        try:
            count = 0
            with open(self.log_file, "r") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        data = json.loads(line)
                        m = RequestMetrics(
                            request_id=data.get("request_id", ""),
                            session_id=data.get("session_id"),
                            timestamp=data.get("timestamp", ""),
                            message_length=data.get("message_length", 0),
                            response_length=data.get("response_length", 0),
                            latency_ms=data.get("latency_ms", 0.0),
                            tools_used=data.get("tools_used", []),
                            guardrail_triggered=data.get("guardrail_triggered", False),
                            guardrail_reason=data.get("guardrail_reason"),
                            search_type=data.get("search_type", ""),
                            results_count=data.get("results_count", 0),
                            error=data.get("error"),
                        )
                        # Replay into aggregates (but skip writing back to log)
                        self._replay_metrics(m)
                        count += 1
                    except (json.JSONDecodeError, KeyError):
                        continue
            if count:
                logger.info(f"Restored {count} historical metrics from {self.log_file}")
        except Exception as e:
            logger.warning(f"Failed to restore metrics from log: {e}")
    
    def _replay_metrics(self, metrics: RequestMetrics):
        """Replay a single metric record into aggregates without writing to log."""
        self.aggregate.total_requests += 1
        self.aggregate.last_updated = metrics.timestamp or datetime.now().isoformat()
        
        self._latency_sum += metrics.latency_ms
        self.aggregate.avg_latency_ms = self._latency_sum / self.aggregate.total_requests
        self.aggregate.max_latency_ms = max(self.aggregate.max_latency_ms, metrics.latency_ms)
        self.aggregate.min_latency_ms = min(self.aggregate.min_latency_ms, metrics.latency_ms)
        
        if metrics.error:
            self.aggregate.total_errors += 1
        if metrics.guardrail_triggered:
            self.aggregate.total_guardrail_triggers += 1
            if metrics.guardrail_reason:
                self.aggregate.guardrail_categories[metrics.guardrail_reason] += 1
        for tool in metrics.tools_used:
            self.aggregate.tool_usage[tool] += 1
        if metrics.search_type:
            self.aggregate.search_type_usage[metrics.search_type] += 1
        if metrics.session_id:
            self.aggregate.unique_sessions.add(metrics.session_id)
        
        self.recent_requests.append(metrics)
        if len(self.recent_requests) > self.max_recent:
            self.recent_requests.pop(0)
    
    def record_request(self, metrics: RequestMetrics):
        """Record metrics for a completed request."""
        # Update aggregate
        self.aggregate.total_requests += 1
        self.aggregate.last_updated = datetime.now().isoformat()
        
        # Latency
        self._latency_sum += metrics.latency_ms
        self.aggregate.avg_latency_ms = self._latency_sum / self.aggregate.total_requests
        self.aggregate.max_latency_ms = max(self.aggregate.max_latency_ms, metrics.latency_ms)
        self.aggregate.min_latency_ms = min(self.aggregate.min_latency_ms, metrics.latency_ms)
        
        # Errors
        if metrics.error:
            self.aggregate.total_errors += 1
        
        # Guardrails
        if metrics.guardrail_triggered:
            self.aggregate.total_guardrail_triggers += 1
            if metrics.guardrail_reason:
                self.aggregate.guardrail_categories[metrics.guardrail_reason] += 1
        
        # Tools
        for tool in metrics.tools_used:
            self.aggregate.tool_usage[tool] += 1
        
        # Search type
        if metrics.search_type:
            self.aggregate.search_type_usage[metrics.search_type] += 1
        
        # Sessions
        if metrics.session_id:
            self.aggregate.unique_sessions.add(metrics.session_id)
        
        # Keep in recent list
        self.recent_requests.append(metrics)
        if len(self.recent_requests) > self.max_recent:
            self.recent_requests.pop(0)
        
        # Persist to log file
        self._write_to_log(metrics)
    
    def _write_to_log(self, metrics: RequestMetrics):
        """Write metrics to JSONL log file."""
        if not config.ENABLE_OBSERVABILITY:
            return
        try:
            with open(self.log_file, "a") as f:
                f.write(json.dumps(asdict(metrics), default=str) + "\n")
        except Exception as e:
            logger.error(f"Failed to write metrics: {e}")
    
    def get_summary(self) -> Dict[str, Any]:
        """Get a summary of all metrics."""
        return {
            "total_requests": self.aggregate.total_requests,
            "total_errors": self.aggregate.total_errors,
            "error_rate": (
                self.aggregate.total_errors / max(1, self.aggregate.total_requests)
            ),
            "avg_latency_ms": round(self.aggregate.avg_latency_ms, 2),
            "max_latency_ms": round(self.aggregate.max_latency_ms, 2),
            "min_latency_ms": round(
                self.aggregate.min_latency_ms if self.aggregate.min_latency_ms != float('inf') else 0, 2
            ),
            "total_guardrail_triggers": self.aggregate.total_guardrail_triggers,
            "guardrail_categories": dict(self.aggregate.guardrail_categories),
            "tool_usage": dict(self.aggregate.tool_usage),
            "search_type_usage": dict(self.aggregate.search_type_usage),
            "unique_sessions": len(self.aggregate.unique_sessions),
            "start_time": self.aggregate.start_time,
            "last_updated": self.aggregate.last_updated,
        }
    
    def get_recent_requests(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Get recent request metrics."""
        recent = self.recent_requests[-limit:]
        return [asdict(r) for r in recent]


# =============================================================================
# Context Manager for Request Timing
# =============================================================================

class RequestTimer:
    """Context manager for timing requests."""
    
    def __init__(self, request_id: str, session_id: Optional[str] = None):
        self.request_id = request_id
        self.session_id = session_id
        self.start_time = None
        self.metrics = RequestMetrics(
            request_id=request_id,
            session_id=session_id
        )
    
    def __enter__(self):
        self.start_time = time.perf_counter()
        return self.metrics
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        elapsed = (time.perf_counter() - self.start_time) * 1000  # to ms
        self.metrics.latency_ms = round(elapsed, 2)
        
        if exc_type:
            self.metrics.error = str(exc_val)
        
        # Record metrics
        collector = MetricsCollector()
        collector.record_request(self.metrics)
        
        return False  # Don't suppress exceptions


# =============================================================================
# Logging Setup
# =============================================================================

def setup_logging():
    """Configure structured logging for the application."""
    log_level = getattr(logging, config.LOG_LEVEL.upper(), logging.INFO)
    
    # Configure root logger
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s | %(levelname)-8s | %(name)-30s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    # Reduce noise from third-party libraries
    logging.getLogger("chromadb").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("openai").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    
    logger.info(f"Logging configured at level: {config.LOG_LEVEL}")


# Global accessor
def get_metrics_collector() -> MetricsCollector:
    """Get the singleton MetricsCollector instance."""
    return MetricsCollector()

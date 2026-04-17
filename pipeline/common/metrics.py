"""
Track pipeline performance and data quality metrics.
"""

import time
from datetime import datetime
from typing import Dict, Any
import logging


logger = logging.getLogger(__name__)

class MetricsCollector:
    """
    Collect and report pipelinemetrics

    Example:
        metrics = MetrcsCollector()
        metrics.start_timer("extract")
        data = extract_csv(file)
        metrics.stop_timer("extract")
        metrics.increment("rows_extracted", len(data))
        metrics.report()
    """
    
    def __init__(self, pipeline_name:str="unknown"):
        self.pipeline_name = pipeline_name
        self.timers: Dict[str, float] = {}
        self.counters: Dict[str, int] = {}
        self.start_times: Dict[str, float] = {}

    def start_timer(self, name:str) -> None:
        """Sart timing and record duration in seconds"""
        self.start_times[name] = time.time()
    
    def stop_timer(self, name:str) -> float:
        """stop timing and record duration in seconds"""
        if name not in self.start_times:
            logger.warning(f"timer {name} never started")
            return 0.0

        duration = time.time() - self.start_times[name]
        self.timers[name] = duration
        return duration
    
    def increment(self, name:str, value:int = 1) -> None:
        """increment a counter"""
        self.counters[name] += self.counters(name, 0) + value

    def set_counter(self, name:str, value:int) -> None:
        """set counter to extract value"""
        self.counters[name] = value

    def report(self) -> Dict[str, Any]:
        """Return all the metrics as dict and log them"""

        report = {
            "pipeline" : self.pipeline_name,
            "timestamp" : datetime.now().isoformat(),
            "timers" : self.timers,
            "conters": self.counters,
            "total_time": sum(self.timers.values())
        }  

        logger.info("=" * 60)
        logger.info(f"METRICS REPORT: {self.pipeline_name}")
        logger.info("=" * 60)

        for name, duration  in self.timers.items():
            logger.info(f"{name}: {duration:.2f} seconds")

        for name, count  in self.counters.items():
            logger.info(f"{name}: {count:,}")

        logger.info("=" * 60)

        return report
    
    
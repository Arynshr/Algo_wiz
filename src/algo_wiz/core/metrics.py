"""
Metrics calculator for scheduling algorithm performance.
"""

from typing import List, Dict
from algo_wiz.core.process import Process


class MetricsCalculator:
    """Calculate and manage scheduling performance metrics."""
    
    def __init__(self):
        self.total_time: int = 0
        self.idle_time: int = 0
        self.context_switches: int = 0
    
    def calculate_metrics(self, processes: List[Process], total_time: int) -> Dict[str, float]:
        """
        Calculate comprehensive metrics for completed processes.
        
        Args:
            processes: List of all processes
            total_time: Total simulation time
            
        Returns:
            Dictionary containing all metrics
        """
        completed = [p for p in processes if p.is_completed()]
        
        if not completed:
            return self._empty_metrics()
        
        # Calculate averages
        avg_waiting = sum(p.waiting_time for p in completed) / len(completed)
        avg_turnaround = sum(p.turnaround_time for p in completed) / len(completed)
        
        # Calculate CPU utilization
        total_burst = sum(p.burst_time for p in completed)
        cpu_utilization = (total_burst / total_time * 100) if total_time > 0 else 0
        
        # Throughput (processes per time unit)
        throughput = len(completed) / total_time if total_time > 0 else 0
        
        return {
            'avg_waiting_time': round(avg_waiting, 2),
            'avg_turnaround_time': round(avg_turnaround, 2),
            'cpu_utilization': round(cpu_utilization, 2),
            'throughput': round(throughput, 3),
            'completed_processes': len(completed),
            'total_processes': len(processes),
            'context_switches': self.context_switches,
            'total_time': total_time
        }
    
    def _empty_metrics(self) -> Dict[str, float]:
        """Return empty metrics when no processes completed."""
        return {
            'avg_waiting_time': 0.0,
            'avg_turnaround_time': 0.0,
            'cpu_utilization': 0.0,
            'throughput': 0.0,
            'completed_processes': 0,
            'total_processes': 0,
            'context_switches': 0,
            'total_time': 0
        }
    
    def increment_context_switch(self):
        """Increment context switch counter."""
        self.context_switches += 1
    
    def reset(self):
        """Reset all counters."""
        self.total_time = 0
        self.idle_time = 0
        self.context_switches = 0

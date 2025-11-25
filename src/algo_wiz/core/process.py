"""
Process class representing a single process in the scheduling system.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Optional


class ProcessState(Enum):
    """Enumeration of possible process states."""
    NEW = "NEW"
    READY = "READY"
    RUNNING = "RUNNING"
    TERMINATED = "TERMINATED"


@dataclass
class Process:
    pid: int
    arrival_time: int
    burst_time: int
    remaining_time: int = field(init=False)
    state: ProcessState = field(default=ProcessState.NEW)
    waiting_time: int = 0
    turnaround_time: int = 0
    start_time: Optional[int] = None
    completion_time: Optional[int] = None
    
    def __post_init__(self):
        """Initialize remaining time to burst time."""
        self.remaining_time = self.burst_time
    
    def execute(self, time_units: int) -> int:
        """Execute the process for the given time units."""
        if self.state != ProcessState.RUNNING:
            raise ValueError(f"Cannot execute process in {self.state} state")
        
        actual_time = min(time_units, self.remaining_time)
        self.remaining_time -= actual_time
        
        if self.remaining_time == 0:
            self.state = ProcessState.TERMINATED
        
        return actual_time
    
    def set_state(self, new_state: ProcessState):
        """Change process state."""
        self.state = new_state
    
    def is_completed(self) -> bool:
        """Check if process has completed execution."""
        return self.remaining_time == 0
    
    def calculate_metrics(self, current_time: int):
        """Calculate waiting and turnaround times."""
        if self.completion_time:
            self.turnaround_time = self.completion_time - self.arrival_time
            self.waiting_time = self.turnaround_time - self.burst_time
    
    def __repr__(self) -> str:
        return (f"Process(pid={self.pid}, arrival={self.arrival_time}, "
                f"burst={self.burst_time}, remaining={self.remaining_time}, "
                f"state={self.state.value})")

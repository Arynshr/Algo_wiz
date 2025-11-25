"""
Scheduler implementations for different CPU scheduling algorithms.
"""

from abc import ABC, abstractmethod
from typing import List, Optional
from collections import deque
from algo_wiz.core.process import Process, ProcessState


class Scheduler(ABC):
    """Abstract base class for all schedulers."""
    
    def __init__(self):
        self.ready_queue: List[Process] = []
        self.name: str = "Base Scheduler"
    
    @abstractmethod
    def add_process(self, process: Process):
        """Add a process to the ready queue."""
        pass
    
    @abstractmethod
    def select_next_process(self) -> Optional[Process]:
        """Select the next process to execute."""
        pass
    
    def remove_process(self, process: Process):
        """Remove a process from the ready queue."""
        try:
            self.ready_queue.remove(process)
        except (ValueError, AttributeError):
            # Process not in queue, or queue doesn't support remove (shouldn't happen)
            pass
    
    def get_ready_queue_size(self) -> int:
        """Get the current size of ready queue."""
        return len(self.ready_queue)
    
    def get_name(self) -> str:
        """Get scheduler name."""
        return self.name


class FCFSScheduler(Scheduler):
    """First Come First Serve (FCFS) Scheduler - Non-preemptive."""
    
    def __init__(self):
        super().__init__()
        self.name = "FCFS (First Come First Serve)"
        self.ready_queue = deque()
    
    def add_process(self, process: Process):
        """Add process to end of queue (FIFO)."""
        process.set_state(ProcessState.READY)
        self.ready_queue.append(process)
    
    def select_next_process(self) -> Optional[Process]:
        """Select first process in queue."""
        if self.ready_queue:
            process = self.ready_queue.popleft()
            process.set_state(ProcessState.RUNNING)
            return process
        return None


class SJFScheduler(Scheduler):
    """Shortest Job First (SJF) Scheduler - Non-preemptive."""
    
    def __init__(self):
        super().__init__()
        self.name = "SJF (Shortest Job First)"
    
    def add_process(self, process: Process):
        """Add process and maintain sorted order by remaining time."""
        process.set_state(ProcessState.READY)
        self.ready_queue.append(process)
        # Sort by remaining time (shortest first) for true SJF behavior
        self.ready_queue.sort(key=lambda p: p.remaining_time)
    
    def select_next_process(self) -> Optional[Process]:
        """Select process with shortest remaining time."""
        if self.ready_queue:
            process = self.ready_queue.pop(0)
            process.set_state(ProcessState.RUNNING)
            return process
        return None


class RoundRobinScheduler(Scheduler):
    """Round Robin (RR) Scheduler - Preemptive with time quantum."""
    
    def __init__(self, time_quantum: int = 2):
        super().__init__()
        self.name = f"Round Robin (Quantum={time_quantum})"
        self.time_quantum = time_quantum
        self.ready_queue = deque()
    
    def add_process(self, process: Process):
        """Add process to end of queue."""
        process.set_state(ProcessState.READY)
        self.ready_queue.append(process)
    
    def select_next_process(self) -> Optional[Process]:
        """Select next process in circular queue."""
        if self.ready_queue:
            process = self.ready_queue.popleft()
            process.set_state(ProcessState.RUNNING)
            return process
        return None
    
    def requeue_process(self, process: Process):
        """
        Put process back to ready queue after time quantum expires.
        Used for preemption in Round Robin.
        """
        if not process.is_completed():
            process.set_state(ProcessState.READY)
            self.ready_queue.append(process)
    
    def get_time_quantum(self) -> int:
        """Get the time quantum for this scheduler."""
        return self.time_quantum

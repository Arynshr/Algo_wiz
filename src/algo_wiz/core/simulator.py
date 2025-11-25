"""
Simulation engine for process scheduling.
"""

from typing import List, Optional, Tuple
from algo_wiz.core.process import Process, ProcessState
from algo_wiz.core.scheduler import Scheduler, RoundRobinScheduler
from algo_wiz.core.metrics import MetricsCalculator


class GanttEntry:
    """Represents a single entry in the Gantt chart."""
    
    def __init__(self, pid: int, start_time: int, end_time: int):
        self.pid = pid
        self.start_time = start_time
        self.end_time = end_time
    
    def __repr__(self):
        return f"P{self.pid}[{self.start_time}-{self.end_time}]"


class SimulationEngine:
    """
    Main simulation engine that runs the scheduling algorithm.
    Manages time advancement, process execution, and history tracking.
    """
    
    def __init__(self, scheduler: Scheduler):
        self.scheduler = scheduler
        self.current_time: int = 0
        self.processes: List[Process] = []
        self.current_process: Optional[Process] = None
        self.gantt_chart: List[GanttEntry] = []
        self.metrics_calc = MetricsCalculator()
        self.is_running: bool = False
        self.completed_count: int = 0
    
    def add_process(self, process: Process):
        """Add a new process to the simulation."""
        self.processes.append(process)
        
        # If process arrives now or in the past, add to ready queue
        if process.arrival_time <= self.current_time:
            self.scheduler.add_process(process)
    
    def remove_process(self, pid: int) -> bool:
        """
        Kill a process by PID.
        
        Args:
            pid: Process ID to kill
            
        Returns:
            True if process was killed, False if not found
        """
        # Find process
        process = next((p for p in self.processes if p.pid == pid), None)
        
        if not process:
            return False
        
        # Remove from scheduler if in ready queue
        self.scheduler.remove_process(process)
        
        # If it's currently running, stop it
        if self.current_process and self.current_process.pid == pid:
            self.current_process = None
        
        # Mark as terminated and remove from process list
        process.set_state(ProcessState.TERMINATED)
        self.processes.remove(process)
        
        return True
    
    def step(self) -> bool:
        """
        Execute one time step of the simulation.
        
        Returns:
            True if simulation should continue, False if complete
        """
        # Check for newly arrived processes at current time
        self._check_arrivals()
        
        # If no current process, try to get one from scheduler
        if not self.current_process:
            self.current_process = self.scheduler.select_next_process()
            
            if self.current_process:
                # Record start time on first execution
                if self.current_process.start_time is None:
                    self.current_process.start_time = self.current_time
                
                self.metrics_calc.increment_context_switch()
        
        # Determine execution time for this step
        if self.current_process:
            if isinstance(self.scheduler, RoundRobinScheduler):
                quantum = self.scheduler.get_time_quantum()
                exec_time = min(quantum, self.current_process.remaining_time)
            else:
                exec_time = 1
        else:
            exec_time = 1  # Idle time
        
        # Increment waiting time for all processes in READY state
        # (they wait for the duration of this execution)
        self._update_waiting_times(exec_time)
        
        # Execute current process if exists
        if self.current_process:
            actual_exec_time = self._execute_current_process()
            # Ensure actual_exec_time matches what we calculated
            if actual_exec_time != exec_time:
                raise RuntimeError(f"Execution time mismatch: expected {exec_time}, got {actual_exec_time}")
        else:
            actual_exec_time = exec_time
        
        # Increment time by actual execution time
        # Note: For Round Robin with quantum > 1, we advance multiple time units.
        # This means arrivals during the quantum (at intermediate time units) won't be
        # detected until the next step. For a simple simulator, this is acceptable.
        self.current_time += actual_exec_time
        
        # Check if simulation is complete
        return self._should_continue()
    
    def _update_waiting_times(self, time_units: int = 1):
        """Increment waiting time for all processes in READY state."""
        for process in self.processes:
            if process.state == ProcessState.READY:
                process.waiting_time += time_units
    
    def _check_arrivals(self):
        """Check for processes that arrive at current time."""
        for process in self.processes:
            if (process.arrival_time == self.current_time and 
                process.state == ProcessState.NEW):
                self.scheduler.add_process(process)
    
    def _execute_current_process(self) -> int:
        """
        Execute the current process.
        
        Returns:
            Actual execution time (for time advancement)
        """
        start_time = self.current_time
        
        # Determine execution time (1 for most, or quantum for RR)
        if isinstance(self.scheduler, RoundRobinScheduler):
            quantum = self.scheduler.get_time_quantum()
            exec_time = min(quantum, self.current_process.remaining_time)
        else:
            exec_time = 1
        
        # Execute
        actual_exec_time = self.current_process.execute(exec_time)
        
        # Add to Gantt chart
        self.gantt_chart.append(GanttEntry(
            self.current_process.pid,
            start_time,
            start_time + actual_exec_time
        ))
        
        # Handle completion or preemption
        if self.current_process.is_completed():
            self._complete_process(actual_exec_time)
        elif isinstance(self.scheduler, RoundRobinScheduler):
            # For RR, requeue after execution (preemption)
            self.scheduler.requeue_process(self.current_process)
            self.current_process = None
        
        return actual_exec_time
    
    def _complete_process(self, exec_time: int):
        """Handle process completion."""
        # Completion time is when execution finished: current_time + exec_time
        # (current_time will be incremented after this, so we add exec_time here)
        self.current_process.completion_time = self.current_time + exec_time
        self.current_process.calculate_metrics(self.current_time + exec_time)
        self.completed_count += 1
        self.current_process = None
    
    def _should_continue(self) -> bool:
        """Check if simulation should continue."""
        # Continue if there are incomplete processes
        incomplete = any(not p.is_completed() for p in self.processes)
        has_ready = self.scheduler.get_ready_queue_size() > 0
        has_current = self.current_process is not None
        
        return incomplete and (has_ready or has_current or self._has_future_arrivals())
    
    def _has_future_arrivals(self) -> bool:
        """Check if any processes will arrive in the future."""
        return any(p.arrival_time > self.current_time and 
                  p.state == ProcessState.NEW 
                  for p in self.processes)
    
    def get_metrics(self) -> dict:
        """Get current simulation metrics."""
        return self.metrics_calc.calculate_metrics(self.processes, self.current_time)
    
    def reset(self):
        """Reset the simulation to initial state."""
        self.current_time = 0
        self.current_process = None
        self.gantt_chart.clear()
        self.metrics_calc.reset()
        self.completed_count = 0
        
        # Reset all processes
        for process in self.processes[:]:
            process.remaining_time = process.burst_time
            process.state = ProcessState.NEW
            process.waiting_time = 0
            process.turnaround_time = 0
            process.start_time = None
            process.completion_time = None
        
        # Clear scheduler queue
        self.scheduler.ready_queue.clear()
        
        # Re-add processes that should be in ready queue (arrival_time <= 0)
        for process in self.processes:
            if process.arrival_time <= self.current_time:
                self.scheduler.add_process(process)
    
    def get_process_list(self) -> List[Process]:
        """Get list of all processes."""
        return self.processes.copy()
    
    def get_gantt_data(self) -> List[GanttEntry]:
        """Get Gantt chart data."""
        return self.gantt_chart.copy()

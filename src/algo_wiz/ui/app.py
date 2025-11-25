"""
Main TUI application using Textual framework.
"""

from textual.app import App, ComposeResult
from textual.containers import Container, Vertical, Horizontal
from textual.widgets import Header, Footer, Static, DataTable, Button
from textual.binding import Binding
from textual import events
from rich.text import Text
from rich.panel import Panel
from rich.table import Table as RichTable
import random

from algo_wiz.core.process import Process, ProcessState
from algo_wiz.core.scheduler import FCFSScheduler, SJFScheduler, RoundRobinScheduler
from algo_wiz.core.simulator import SimulationEngine
from algo_wiz.utils.colors import get_state_color, get_gantt_color
from algo_wiz.utils.config import KEYBINDINGS, DEFAULT_TIME_QUANTUM


class ProcessTableWidget(Static):
    """Widget to display the process table."""
    
    def __init__(self, app_instance, **kwargs):
        super().__init__(**kwargs)
        self.app_instance = app_instance
    
    def on_mount(self):
        self.update_display()
    
    def update_display(self):
        """Update the process table display."""
        table = RichTable(title="Process Table", show_header=True, header_style="bold magenta")
        table.add_column("PID", justify="center", style="cyan")
        table.add_column("Arrival", justify="center")
        table.add_column("Burst", justify="center")
        table.add_column("Remaining", justify="center")
        table.add_column("State", justify="center")
        table.add_column("Waiting", justify="center")
        table.add_column("Turnaround", justify="center")
        
        simulator = self.app_instance.simulator
        processes = simulator.get_process_list()
        
        for process in sorted(processes, key=lambda p: p.pid):
            state_style = get_state_color(process.state.value)
            
            table.add_row(
                str(process.pid),
                str(process.arrival_time),
                str(process.burst_time),
                str(process.remaining_time),
                Text(process.state.value, style=state_style),
                str(process.waiting_time),
                str(process.turnaround_time)
            )
        
        if not processes:
            table.add_row("--", "--", "--", "--", "--", "--", "--")
        
        self.update(table)


class GanttChartWidget(Static):
    """Widget to display the Gantt chart."""
    
    def __init__(self, app_instance, **kwargs):
        super().__init__(**kwargs)
        self.app_instance = app_instance
    
    def on_mount(self):
        self.update_display()
    
    def update_display(self):
        """Update the Gantt chart display."""
        simulator = self.app_instance.simulator
        gantt_entries = simulator.get_gantt_data()
        
        if not gantt_entries:
            self.update(Panel("Gantt chart will appear here...", title="Gantt Chart"))
            return
        
        # Build improved Gantt chart visualization
        max_time = simulator.current_time
        if max_time == 0:
            self.update(Panel("Gantt chart will appear here...", title="Gantt Chart"))
            return
        
        # Determine display range (show last 40 time units or all if less)
        display_start = max(0, max_time - 40)
        display_end = max_time
        
        # Build timeline
        lines = []
        
        # Time scale header
        time_scale = []
        for t in range(display_start, display_end + 1, max(1, (display_end - display_start) // 20)):
            time_scale.append(t)
        if time_scale[-1] != display_end:
            time_scale.append(display_end)
        
        time_line = "Time: "
        scale_line = "      "
        for i, t in enumerate(time_scale):
            if i == 0:
                time_line += f"{t:>3}"
            else:
                spacing = time_scale[i] - time_scale[i-1]
                time_line += " " * (spacing * 2 - 3) + f"{t:>3}"
            scale_line += "|" + " " * (2 if i < len(time_scale) - 1 else 0)
        
        lines.append(time_line)
        lines.append(scale_line)
        lines.append("")
        
        # Build execution timeline
        exec_line = "Exec: "
        for t in range(display_start, display_end):
            # Find which process was running at this time
            running_pid = None
            for entry in gantt_entries:
                if entry.start_time <= t < entry.end_time:
                    running_pid = entry.pid
                    break
            
            if running_pid is not None:
                exec_line += f"P{running_pid:>2}"
            else:
                exec_line += " --"  # Idle time
        
        lines.append(exec_line)
        lines.append("")
        lines.append(f"Current Time: {max_time}")
        
        # Add summary
        if gantt_entries:
            total_exec_time = sum(e.end_time - e.start_time for e in gantt_entries)
            idle_time = max_time - total_exec_time
            lines.append(f"Total Execution: {total_exec_time}, Idle: {idle_time}")
        
        content = "\n".join(lines)
        self.update(Panel(content, title="Gantt Chart - Timeline", border_style="blue"))


class MetricsWidget(Static):
    """Widget to display system metrics."""
    
    def __init__(self, app_instance, **kwargs):
        super().__init__(**kwargs)
        self.app_instance = app_instance
    
    def on_mount(self):
        self.update_display()
    
    def update_display(self):
        """Update metrics display."""
        simulator = self.app_instance.simulator
        metrics = simulator.get_metrics()
        
        content = f"""
[cyan]CPU Utilization:[/cyan] {metrics['cpu_utilization']:.2f}%
[cyan]Avg Waiting Time:[/cyan] {metrics['avg_waiting_time']:.2f}
[cyan]Avg Turnaround Time:[/cyan] {metrics['avg_turnaround_time']:.2f}
[cyan]Throughput:[/cyan] {metrics['throughput']:.3f} processes/time
[cyan]Context Switches:[/cyan] {metrics['context_switches']}
[cyan]Completed:[/cyan] {metrics['completed_processes']}/{metrics['total_processes']}
        """
        
        self.update(Panel(content.strip(), title="System Metrics"))


class ControlPanel(Static):
    """Widget for control buttons and information."""
    
    def __init__(self, app_instance, **kwargs):
        super().__init__(**kwargs)
        self.app_instance = app_instance
    
    def compose(self) -> ComposeResult:
        yield Button("Add Process (A)", id="add_process", variant="success")
        yield Button("Kill Process (K)", id="kill_process", variant="error")
        yield Button("Play/Pause (SPACE)", id="play_pause", variant="primary")
        yield Button("Step (S)", id="step", variant="default")
        yield Button("Reset (R)", id="reset", variant="warning")
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "add_process":
            self.app_instance.add_random_process()
        elif event.button.id == "kill_process":
            self.app_instance.kill_process()
        elif event.button.id == "play_pause":
            self.app_instance.toggle_play_pause()
        elif event.button.id == "step":
            self.app_instance.step_simulation()
        elif event.button.id == "reset":
            self.app_instance.reset_simulation()


class SchedulerApp(App):
    """Main application for OS Scheduling Visualizer."""
    
    CSS = """
    Screen {
        layout: vertical;
    }
    
    #main_container {
        height: 100%;
        layout: vertical;
    }
    
    #top_row {
        height: 40%;
        layout: horizontal;
    }
    
    #process_table {
        width: 60%;
        padding: 1;
    }
    
    #metrics_panel {
        width: 40%;
        padding: 1;
    }
    
    #gantt_chart {
        height: 30%;
        padding: 1;
    }
    
    #control_panel {
        height: 15%;
        padding: 1;
        layout: horizontal;
    }
    
    #info_panel {
        height: 15%;
        padding: 1;
    }
    
    Button {
        margin: 0 1;
    }
    """
    
    BINDINGS = [
        Binding("space", "play_pause", "Play/Pause"),
        Binding("s", "step", "Step"),
        Binding("r", "reset", "Reset"),
        Binding("a", "add_process", "Add Process"),
        Binding("k", "kill_process", "Kill Process"),
        Binding("1", "switch_fcfs", "FCFS"),
        Binding("2", "switch_sjf", "SJF"),
        Binding("3", "switch_rr", "Round Robin"),
        Binding("q", "quit", "Quit"),
    ]
    
    def __init__(self):
        super().__init__()
        self.scheduler = FCFSScheduler()
        self.simulator = SimulationEngine(self.scheduler)
        self.is_playing = False
        self.next_pid = 1
        
        # Add some initial processes
        self._add_initial_processes()
    
    def _add_initial_processes(self):
        """Add some initial processes for demonstration."""
        initial_processes = [
            Process(pid=1, arrival_time=0, burst_time=5),
            Process(pid=2, arrival_time=1, burst_time=3),
            Process(pid=3, arrival_time=2, burst_time=8),
        ]
        
        for process in initial_processes:
            self.simulator.add_process(process)
        
        self.next_pid = 4
    
    def compose(self) -> ComposeResult:
        """Compose the UI layout."""
        yield Header()
        
        with Container(id="main_container"):
            with Horizontal(id="top_row"):
                yield ProcessTableWidget(self, id="process_table")
                yield MetricsWidget(self, id="metrics_panel")
            
            yield GanttChartWidget(self, id="gantt_chart")
            yield ControlPanel(self, id="control_panel")
            
            yield Static(
                f"[bold]Scheduler:[/bold] {self.scheduler.get_name()}\n" + KEYBINDINGS,
                id="info_panel"
            )
        
        yield Footer()
    
    def on_mount(self):
        """Set up timer for automatic stepping."""
        self.set_interval(0.5, self.auto_step)
    
    def auto_step(self):
        """Automatically step if playing."""
        if self.is_playing:
            try:
                self.step_simulation()
            except Exception as e:
                # Stop playing on error
                self.is_playing = False
                self.notify(f"Error during simulation: {e}")
    
    def action_play_pause(self):
        """Toggle play/pause."""
        self.toggle_play_pause()
    
    def toggle_play_pause(self):
        """Toggle simulation play/pause state."""
        self.is_playing = not self.is_playing
        status = "Playing" if self.is_playing else "Paused"
        self.notify(f"Simulation {status}")
    
    def action_step(self):
        """Step forward one time unit."""
        self.step_simulation()
    
    def step_simulation(self):
        """Execute one step of simulation."""
        try:
            should_continue = self.simulator.step()
            if should_continue:
                self.update_all_widgets()
            else:
                # Simulation complete
                self.is_playing = False
                self.update_all_widgets()
                self.notify("Simulation complete!")
        except Exception as e:
            self.is_playing = False
            self.notify(f"Simulation error: {e}")
            self.update_all_widgets()
    
    def action_reset(self):
        """Reset the simulation."""
        self.reset_simulation()
    
    def reset_simulation(self):
        """Reset simulation to initial state."""
        self.simulator.reset()
        self.is_playing = False
        self.update_all_widgets()
        self.notify("Simulation reset")
    
    def action_add_process(self):
        """Add a new random process."""
        self.add_random_process()
    
    def add_random_process(self):
        """Add a random process to simulation."""
        arrival = random.randint(self.simulator.current_time, self.simulator.current_time + 5)
        burst = random.randint(2, 10)
        
        process = Process(pid=self.next_pid, arrival_time=arrival, burst_time=burst)
        self.simulator.add_process(process)
        self.next_pid += 1
        
        self.update_all_widgets()
        self.notify(f"Added Process P{process.pid} (Arrival: {arrival}, Burst: {burst})")
    
    def action_kill_process(self):
        """Kill a process."""
        self.kill_process()
    
    def kill_process(self):
        """Kill the first non-terminated process."""
        processes = self.simulator.get_process_list()
        for process in processes:
            if process.state != ProcessState.TERMINATED:
                if self.simulator.remove_process(process.pid):
                    self.update_all_widgets()
                    self.notify(f"Killed Process P{process.pid}")
                    return
        
        self.notify("No process to kill")
    
    def action_switch_fcfs(self):
        """Switch to FCFS scheduler."""
        self.switch_scheduler(FCFSScheduler())
    
    def action_switch_sjf(self):
        """Switch to SJF scheduler."""
        self.switch_scheduler(SJFScheduler())
    
    def action_switch_rr(self):
        """Switch to Round Robin scheduler."""
        self.switch_scheduler(RoundRobinScheduler(DEFAULT_TIME_QUANTUM))
    
    def switch_scheduler(self, new_scheduler):
        """Switch to a different scheduling algorithm."""
        # Stop playing if currently playing
        if self.is_playing:
            self.is_playing = False
            self.notify("Simulation paused for scheduler switch")
        
        self.scheduler = new_scheduler
        self.simulator = SimulationEngine(self.scheduler)
        self.next_pid = 1
        
        # Re-add initial processes
        self._add_initial_processes()
        
        # Update all widgets with new simulator
        self.update_all_widgets()
        
        # Update info panel
        info_panel = self.query_one("#info_panel", Static)
        if info_panel:
            info_panel.update(
                f"[bold]Scheduler:[/bold] {self.scheduler.get_name()}\n" + KEYBINDINGS
            )
        
        self.notify(f"Switched to {self.scheduler.get_name()}")
    
    def update_all_widgets(self):
        """Update all display widgets."""
        try:
            process_table = self.query_one("#process_table", ProcessTableWidget)
            if process_table:
                process_table.update_display()
        except Exception:
            pass  # Widget might not be mounted yet
        
        try:
            gantt_chart = self.query_one("#gantt_chart", GanttChartWidget)
            if gantt_chart:
                gantt_chart.update_display()
        except Exception:
            pass
        
        try:
            metrics_panel = self.query_one("#metrics_panel", MetricsWidget)
            if metrics_panel:
                metrics_panel.update_display()
        except Exception:
            pass


def main():
    """Entry point for the application."""
    app = SchedulerApp()
    app.run()


if __name__ == "__main__":
    main()

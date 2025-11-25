"""
Color definitions for the TUI application.
"""

from rich.style import Style

# Process state colors
STATE_COLORS = {
    'NEW': Style(color='yellow'),
    'READY': Style(color='cyan'),
    'RUNNING': Style(color='green', bold=True),
    'TERMINATED': Style(color='bright_black'),
}

# Gantt chart colors - cycle through these for different processes
GANTT_COLORS = [
    'bright_blue',
    'bright_magenta',
    'bright_cyan',
    'bright_green',
    'bright_yellow',
    'bright_red',
    'blue',
    'magenta',
]

def get_gantt_color(pid: int) -> str:
    """Get color for a process in Gantt chart based on PID."""
    return GANTT_COLORS[pid % len(GANTT_COLORS)]

def get_state_color(state: str) -> Style:
    """Get color style for a process state."""
    return STATE_COLORS.get(state, Style())

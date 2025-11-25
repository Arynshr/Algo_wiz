"""
Configuration constants for the application.
"""

# Simulation settings
DEFAULT_TIME_QUANTUM = 2
MAX_BURST_TIME = 20
MAX_ARRIVAL_TIME = 10

# UI settings
GANTT_CHART_HEIGHT = 10
PROCESS_TABLE_HEIGHT = 15
METRICS_PANEL_HEIGHT = 8

# Process generation
MIN_BURST_TIME = 1
MAX_PROCESSES = 50

# Keybindings help text
KEYBINDINGS = """
Keyboard Controls:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  SPACE    Play/Pause simulation
  S        Step forward one time unit
  R        Reset simulation
  A        Add new process
  K        Kill selected process
  1        Switch to FCFS scheduler
  2        Switch to SJF scheduler
  3        Switch to Round Robin scheduler
  Q        Quit application
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

from PyQt5.QtWidgets import QStatusBar, QLabel
from PyQt5.QtCore import QTimer
import psutil

class StatusBar(QStatusBar):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setContentsMargins(5, 2, 5, 2)
        
        # Recording indicator
        self.recording_indicator = QLabel("⏺")
        self.recording_indicator.setStyleSheet("color: red;")
        self.recording_indicator.hide()
        self.addPermanentWidget(self.recording_indicator)
        
        # Timer
        self.time_label = QLabel("00:00:00")
        self.addPermanentWidget(self.time_label)
        
        # Separator
        self.addPermanentWidget(QLabel("|"))
        
        # System stats
        self.cpu_label = QLabel("CPU: --%")
        self.addPermanentWidget(self.cpu_label)
        
        self.addPermanentWidget(QLabel("|"))
        
        self.mem_label = QLabel("MEM: --%")
        self.addPermanentWidget(self.mem_label)
        
        # Update timer
        self.stats_timer = QTimer()
        self.stats_timer.timeout.connect(self.update_stats)
        self.stats_timer.start(1000)
        
    def update_stats(self):
        self.cpu_label.setText(f"CPU: {psutil.cpu_percent()}%")
        self.mem_label.setText(f"MEM: {psutil.virtual_memory().percent}%")
        
    def set_recording(self, recording):
        self.recording_indicator.setVisible(recording)
        
    def update_time(self, seconds):
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        seconds = seconds % 60
        self.time_label.setText(f"{hours:02d}:{minutes:02d}:{seconds:02d}")
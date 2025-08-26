from PyQt5.QtWidgets import (QWidget, QLabel, QPushButton, QVBoxLayout, 
                           QHBoxLayout, QApplication, QStatusBar, QGraphicsDropShadowEffect)
from PyQt5.QtGui import (QIcon, QFont, QPixmap, QPainter, QColor, QImage, 
                        QLinearGradient, QBrush, QRadialGradient)
from PyQt5.QtCore import Qt, QTimer, QPoint, QPropertyAnimation, QEasingCurve, pyqtProperty
import psutil
import keyboard
import threading
import cv2
import numpy as np
from recorder.capture import capture_screen
from recorder.recorder import ManualRecorder
from recorder.replay_buffer import ReplayBuffer
from recorder.screenshot import take_screenshot

class PulsingWidget(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._opacity = 1.0
        self.animation = QPropertyAnimation(self, b"opacity")
        self.animation.setDuration(1500)
        self.animation.setStartValue(0.3)
        self.animation.setEndValue(1.0)
        self.animation.setEasingCurve(QEasingCurve.InOutSine)
        self.animation.setLoopCount(-1)
        
    def get_opacity(self):
        return self._opacity
        
    def set_opacity(self, value):
        self._opacity = value
        self.update()
        
    opacity = pyqtProperty(float, get_opacity, set_opacity)
    
    def start_pulsing(self):
        self.animation.start()
        
    def stop_pulsing(self):
        self.animation.stop()
        self.set_opacity(1.0)
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setOpacity(self._opacity)
        super().paintEvent(event)

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        # Window setup
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(900, 700)  # Slightly larger for better proportions
        
        # Initialize recorders
        self.manual = ManualRecorder()
        self.replay = ReplayBuffer()
        self.replay.start()
        
        # UI State
        self.is_recording = False
        self.recording_time = 0
        self.background = QPixmap("assets/logo.png")
        self.drag_pos = None
        
        # Setup UI
        self.init_ui()
        self.register_hotkeys()
        
        # Timers
        self.preview_timer = QTimer()
        self.preview_timer.timeout.connect(self.update_preview)
        self.preview_timer.start(30)  # ~30 FPS
        
        self.recording_timer = QTimer()
        self.recording_timer.timeout.connect(self.update_recording_time)
        
        self.stats_timer = QTimer()
        self.stats_timer.timeout.connect(self.update_stats)
        self.stats_timer.start(1000)

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(20)
        
        # Header with app title and close button
        header = QWidget()
        header.setFixedHeight(60)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(25, 15, 25, 15)
        
        # App title with modern typography
        title = QLabel("SHADOW")
        title.setStyleSheet("""
            QLabel {
                font-size: 32px;
                font-weight: 900;
                color: #ffffff;
                background: transparent;
                letter-spacing: 3px;
            }
        """)
        
        subtitle = QLabel("RECORDER")
        subtitle.setStyleSheet("""
            QLabel {
                font-size: 14px;
                font-weight: 300;
                color: #888888;
                background: transparent;
                letter-spacing: 5px;
                margin-left: 10px;
            }
        """)
        
        # Close button
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(35, 35)
        close_btn.setStyleSheet("""
            QPushButton {
                background: rgba(255, 255, 255, 0.1);
                color: #ffffff;
                border: 1px solid rgba(255, 255, 255, 0.2);
                border-radius: 17px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: rgba(255, 70, 70, 0.8);
                border: 1px solid #ff4646;
            }
        """)
        close_btn.clicked.connect(self.close)
        
        header_layout.addWidget(title)
        header_layout.addWidget(subtitle)
        header_layout.addStretch()
        header_layout.addWidget(close_btn)
        
        main_layout.addWidget(header)
        
        # Screen Preview Area with modern frame
        preview_container = QWidget()
        preview_container.setStyleSheet("""
            QWidget {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 rgba(40, 40, 50, 0.95),
                    stop:1 rgba(20, 20, 30, 0.95)
                );
                border: 2px solid rgba(100, 150, 255, 0.3);
                border-radius: 20px;
            }
        """)
        preview_container.setFixedHeight(380)
        
        # Add drop shadow effect
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(30)
        shadow.setXOffset(0)
        shadow.setYOffset(10)
        shadow.setColor(QColor(0, 0, 0, 80))
        preview_container.setGraphicsEffect(shadow)
        
        preview_layout = QVBoxLayout(preview_container)
        preview_layout.setContentsMargins(15, 15, 15, 15)
        
        self.preview_label = QLabel()
        self.preview_label.setAlignment(Qt.AlignCenter)
        self.preview_label.setStyleSheet("""
            QLabel {
                background: #1a1a1a;
                border: 1px solid rgba(100, 150, 255, 0.2);
                border-radius: 12px;
            }
        """)
        preview_layout.addWidget(self.preview_label)
        
        main_layout.addWidget(preview_container)
        
        # Controls Panel with glassmorphism effect
        controls = QWidget()
        controls.setStyleSheet("""
            QWidget {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 rgba(30, 35, 45, 240),
                    stop:0.5 rgba(25, 30, 40, 245),
                    stop:1 rgba(20, 25, 35, 240)
                );
                border: 1px solid rgba(100, 150, 255, 0.25);
                border-radius: 25px;
            }
        """)
        controls.setFixedHeight(180)
        
        # Add shadow to controls
        controls_shadow = QGraphicsDropShadowEffect()
        controls_shadow.setBlurRadius(25)
        controls_shadow.setXOffset(0)
        controls_shadow.setYOffset(8)
        controls_shadow.setColor(QColor(0, 0, 0, 60))
        controls.setGraphicsEffect(controls_shadow)
        
        controls_layout = QVBoxLayout(controls)
        controls_layout.setContentsMargins(30, 20, 30, 20)
        controls_layout.setSpacing(20)
        
        # Buttons with modern design
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(20)
        
        # Record button
        self.btn_record = QPushButton("● REC")
        self.btn_record.setFixedHeight(55)
        self.btn_record.setFixedWidth(140)
        self.btn_record.setStyleSheet("""
            QPushButton {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 #ff4757, stop:1 #ff3742
                );
                color: white;
                border: none;
                border-radius: 27px;
                font-size: 16px;
                font-weight: bold;
                letter-spacing: 1px;
            }
            QPushButton:hover {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 #ff6b7a, stop:1 #ff5252
                );
            }
        """)
        self.btn_record.clicked.connect(self.toggle_recording)
        
        # Replay button
        self.btn_replay = QPushButton("⟲ REPLAY")
        self.btn_replay.setFixedHeight(55)
        self.btn_replay.setFixedWidth(140)
        self.btn_replay.setStyleSheet("""
            QPushButton {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 #5352ed, stop:1 #3742fa
                );
                color: white;
                border: none;
                border-radius: 27px;
                font-size: 16px;
                font-weight: bold;
                letter-spacing: 1px;
            }
            QPushButton:hover {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 #7065f0, stop:1 #5a52ff
                );
            }
        """)
        self.btn_replay.clicked.connect(self.save_replay)
        
        # Screenshot button
        self.btn_screenshot = QPushButton("◉ SHOT")
        self.btn_screenshot.setFixedHeight(55)
        self.btn_screenshot.setFixedWidth(140)
        self.btn_screenshot.setStyleSheet("""
            QPushButton {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 #2ed573, stop:1 #1e90ff
                );
                color: white;
                border: none;
                border-radius: 27px;
                font-size: 16px;
                font-weight: bold;
                letter-spacing: 1px;
            }
            QPushButton:hover {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 #7bed9f, stop:1 #70a1ff
                );
            }
        """)
        self.btn_screenshot.clicked.connect(self.take_screenshot)
        
        buttons_layout.addStretch()
        buttons_layout.addWidget(self.btn_record)
        buttons_layout.addWidget(self.btn_replay)
        buttons_layout.addWidget(self.btn_screenshot)
        buttons_layout.addStretch()
        
        controls_layout.addLayout(buttons_layout)
        
        # Enhanced Status Bar
        status_container = QWidget()
        status_container.setFixedHeight(50)
        status_layout = QHBoxLayout(status_container)
        status_layout.setContentsMargins(20, 10, 20, 10)
        status_layout.setSpacing(15)
        
        # Recording Indicator (using PulsingWidget)
        self.recording_indicator = PulsingWidget()
        self.recording_indicator.setText("● LIVE")
        self.recording_indicator.setStyleSheet("""
            QLabel {
                color: #ff4757;
                font-size: 12px;
                font-weight: bold;
                padding: 8px 16px;
                background: rgba(255, 71, 87, 0.15);
                border-radius: 15px;
                border: 1px solid rgba(255, 71, 87, 0.4);
                letter-spacing: 1px;
            }
        """)
        self.recording_indicator.hide()
        
        # Timer with modern styling
        self.time_label = QLabel("00:00:00")
        self.time_label.setStyleSheet("""
            QLabel {
                color: #70a1ff;
                font-size: 14px;
                font-weight: bold;
                font-family: 'Consolas', 'Monaco', monospace;
                padding: 8px 16px;
                background: rgba(112, 161, 255, 0.15);
                border-radius: 15px;
                border: 1px solid rgba(112, 161, 255, 0.4);
                letter-spacing: 2px;
            }
        """)
        
        # System stats with gradient backgrounds
        self.cpu_label = QLabel("CPU 0%")
        self.cpu_label.setStyleSheet("""
            QLabel {
                color: #ffa502;
                font-size: 12px;
                font-weight: bold;
                padding: 8px 16px;
                background: rgba(255, 165, 2, 0.15);
                border-radius: 15px;
                border: 1px solid rgba(255, 165, 2, 0.4);
                letter-spacing: 1px;
            }
        """)
        
        self.mem_label = QLabel("RAM 0%")
        self.mem_label.setStyleSheet("""
            QLabel {
                color: #2ed573;
                font-size: 12px;
                font-weight: bold;
                padding: 8px 16px;
                background: rgba(46, 213, 115, 0.15);
                border-radius: 15px;
                border: 1px solid rgba(46, 213, 115, 0.4);
                letter-spacing: 1px;
            }
        """)
        
        status_layout.addWidget(self.recording_indicator)
        status_layout.addStretch()
        status_layout.addWidget(self.time_label)
        status_layout.addStretch()
        status_layout.addWidget(self.cpu_label)
        status_layout.addWidget(self.mem_label)
        
        controls_layout.addWidget(status_container)
        main_layout.addWidget(controls)

    def update_preview(self):
        try:
            frame = capture_screen()
            frame = cv2.resize(frame, (850, 320))
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, ch = frame.shape
            bytes_per_line = ch * w
            q_img = QImage(frame.data, w, h, bytes_per_line, QImage.Format_RGB888)
            self.preview_label.setPixmap(QPixmap.fromImage(q_img))
        except Exception as e:
            print(f"Preview error: {e}")

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Modern gradient background
        gradient = QRadialGradient(self.width()/2, self.height()/2, self.width()/2)
        gradient.setColorAt(0, QColor(25, 30, 40, 240))
        gradient.setColorAt(0.7, QColor(15, 20, 30, 250))
        gradient.setColorAt(1, QColor(5, 10, 20, 255))
        
        painter.setBrush(QBrush(gradient))
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(self.rect(), 30, 30)
        
        # Subtle border glow
        painter.setPen(QColor(100, 150, 255, 80))
        painter.setBrush(Qt.NoBrush)
        painter.drawRoundedRect(self.rect().adjusted(1, 1, -1, -1), 29, 29)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_pos = event.globalPos()

    def mouseMoveEvent(self, event):
        if self.drag_pos:
            self.move(self.pos() + event.globalPos() - self.drag_pos)
            self.drag_pos = event.globalPos()

    def mouseReleaseEvent(self, event):
        self.drag_pos = None

    def update_stats(self):
        cpu_percent = psutil.cpu_percent()
        mem_percent = psutil.virtual_memory().percent
        
        self.cpu_label.setText(f"CPU {cpu_percent:.0f}%")
        self.mem_label.setText(f"RAM {mem_percent:.0f}%")
        
        # Dynamic color based on usage
        if cpu_percent > 80:
            cpu_color = "#ff4757"
        elif cpu_percent > 50:
            cpu_color = "#ffa502"
        else:
            cpu_color = "#2ed573"
            
        if mem_percent > 80:
            mem_color = "#ff4757"
        elif mem_percent > 50:
            mem_color = "#ffa502"
        else:
            mem_color = "#2ed573"
            
        self.cpu_label.setStyleSheet(f"""
            QLabel {{
                color: {cpu_color};
                font-size: 12px;
                font-weight: bold;
                padding: 8px 16px;
                background: rgba(255, 165, 2, 0.15);
                border-radius: 15px;
                border: 1px solid rgba(255, 165, 2, 0.4);
                letter-spacing: 1px;
            }}
        """)
        
        self.mem_label.setStyleSheet(f"""
            QLabel {{
                color: {mem_color};
                font-size: 12px;
                font-weight: bold;
                padding: 8px 16px;
                background: rgba(46, 213, 115, 0.15);
                border-radius: 15px;
                border: 1px solid rgba(46, 213, 115, 0.4);
                letter-spacing: 1px;
            }}
        """)
        
    def toggle_recording(self):
        if self.is_recording:
            self.manual.stop()
            self.recording_indicator.hide()
            self.recording_indicator.stop_pulsing()
            self.btn_record.setText("● REC")
            self.btn_record.setStyleSheet("""
                QPushButton {
                    background: qlineargradient(
                        x1:0, y1:0, x2:1, y2:1,
                        stop:0 #ff4757, stop:1 #ff3742
                    );
                    color: white;
                    border: none;
                    border-radius: 27px;
                    font-size: 16px;
                    font-weight: bold;
                    letter-spacing: 1px;
                }
                QPushButton:hover {
                    background: qlineargradient(
                        x1:0, y1:0, x2:1, y2:1,
                        stop:0 #ff6b7a, stop:1 #ff5252
                    );
                }
            """)
            self.recording_timer.stop()
            self.recording_time = 0
        else:
            self.manual.start()
            self.recording_indicator.show()
            self.recording_indicator.start_pulsing()
            self.btn_record.setText("◼ STOP")
            self.btn_record.setStyleSheet("""
                QPushButton {
                    background: qlineargradient(
                        x1:0, y1:0, x2:1, y2:1,
                        stop:0 #ff3838, stop:1 #c44569
                    );
                    color: white;
                    border: none;
                    border-radius: 27px;
                    font-size: 16px;
                    font-weight: bold;
                    letter-spacing: 1px;
                }
                QPushButton:hover {
                    background: qlineargradient(
                        x1:0, y1:0, x2:1, y2:1,
                        stop:0 #ff5555, stop:1 #d63384
                    );
                }
            """)
            self.recording_timer.start(1000)
            
        self.is_recording = not self.is_recording
        
    def update_recording_time(self):
        self.recording_time += 1
        hours = self.recording_time // 3600
        minutes = (self.recording_time % 3600) // 60
        seconds = self.recording_time % 60
        self.time_label.setText(f"{hours:02d}:{minutes:02d}:{seconds:02d}")
        
    def save_replay(self):
        threading.Thread(target=self.replay.save_replay).start()
        
    def take_screenshot(self):
        threading.Thread(target=take_screenshot).start()
        
    def register_hotkeys(self):
        keyboard.add_hotkey("ctrl+alt+r", self.toggle_recording)
        keyboard.add_hotkey("ctrl+alt+i", self.save_replay)
        keyboard.add_hotkey("ctrl+alt+s", self.take_screenshot)
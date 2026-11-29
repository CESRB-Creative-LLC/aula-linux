# SPDX-License-Identifier: GPL-3.0-or-later
# Uses the AULA protocol adapted from livvaa/AulaToolkit.

import sys
from pathlib import Path

from PIL import Image, ImageOps, ImageSequence
from PySide6.QtCore import Qt, QTimer, QProcess
from PySide6.QtGui import QPixmap, QImage
from PySide6.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout, QFileDialog,
    QProgressBar, QComboBox, QPlainTextEdit, QStackedWidget, QTextBrowser
)

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT / "aula.py"
PREVIEW = ROOT / "prepared.gif"

class Window(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AULA Studio — S75 Pro")
        self.resize(1100, 690)

        self.source = None
        self.frames = []
        self.delays = []
        self.index = 0

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.animate)

        self.process = QProcess(self)
        self.process.setProcessChannelMode(
            QProcess.ProcessChannelMode.MergedChannels
        )
        self.process.readyReadStandardOutput.connect(self.output)
        self.process.finished.connect(self.finished)

        title = QLabel("AULA STUDIO")
        title.setObjectName("heading")

        subtitle = QLabel("S75 PRO / Linux Control Center")
        subtitle.setObjectName("subtitle")

        self.status = QLabel("Ready to connect")
        self.preview = QLabel("Select an image")
        self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview.setFixedSize(216, 384)
        self.preview.setObjectName("preview")

        self.info = QLabel("135 × 240 • RGB565")

        self.fit = QComboBox()
        self.fit.addItems(["Crop to fill", "Fit entire image"])
        self.fit.currentIndexChanged.connect(self.prepare)

        self.pick = QPushButton("Open GIF or PNG")
        self.pick.clicked.connect(self.choose)

        self.upload = QPushButton("Upload to keyboard")
        self.upload.setObjectName("primary")
        self.upload.clicked.connect(self.send)
        self.upload.setEnabled(False)

        self.clock = QPushButton("Sync date and time")
        self.clock.clicked.connect(
            lambda: self.run(["--sync-clock"])
        )

        # AULA keyboard guide integration
        from keyboard_guide import show_guide
        self.guide = QPushButton("Keyboard guide / shortcuts")
        self.guide.clicked.connect(lambda: show_guide(self))

        # AULA controls integration
        from controls_ui import show_controls
        self.controls = QPushButton("Lighting / profiles")
        self.controls.clicked.connect(lambda: show_controls(self) if self.process.state() == QProcess.ProcessState.NotRunning else None)

        self.scan = QPushButton("Detect keyboard")
        self.scan.clicked.connect(
            lambda: self.run(["--scan"])
        )

        self.progress = QProgressBar()
        self.progress.setValue(0)

        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        self.log.setPlaceholderText("Device activity")
        self.log.setMaximumBlockCount(500)

        controls = QVBoxLayout()
        for widget in [
            self.status, self.info, self.fit,
            self.pick, self.upload, self.clock,
            self.controls, self.scan, self.guide, self.progress, self.log
        ]:
            controls.addWidget(widget)

        content = QHBoxLayout()
        content.addWidget(self.preview)
        content.addLayout(controls, 1)

        from advanced_ui import editor
        from PySide6.QtCore import QUrl
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18,18,18,18)
        layout.addWidget(title); layout.addWidget(subtitle)
        body=QHBoxLayout(); layout.addLayout(body)
        nav=QVBoxLayout(); body.addLayout(nav)
        self.pages=QStackedWidget(); body.addWidget(self.pages,1)
        display=QWidget(); display.setLayout(content); self.pages.addWidget(display)
        self.pages.addWidget(editor(self)); self.pages.addWidget(editor(self,True))
        from macro_ui import macro_editor
        self.pages.addWidget(macro_editor(self))
        guide=QTextBrowser(); guide.setOpenExternalLinks(True); guide.setSource(QUrl.fromLocalFile(str(ROOT/'keyboard-guide.html'))); self.pages.addWidget(guide)
        for i,label in enumerate(['Display & status','Per-key RGB','Key mapping','Macros','Keyboard guide']):
            button=QPushButton(label); button.clicked.connect(lambda _,i=i:self.pages.setCurrentIndex(i) if self.process.state()==QProcess.ProcessState.NotRunning else None); nav.addWidget(button)
        settings_button=QPushButton('Lighting & profiles'); settings_button.clicked.connect(lambda: show_controls(self) if self.process.state()==QProcess.ProcessState.NotRunning else None);nav.addWidget(settings_button);nav.addStretch()
        self.controls.hide()

        self.setStyleSheet("""
            QWidget {
                background: #101014;
                color: #eeeeee;
                font-size: 13px;
            }
            QLabel#heading {
                font-size: 30px;
                font-weight: bold;
                color: #ff2d8a;
            }
            QLabel#subtitle {
                color: #9999aa;
                font-size: 14px;
            }
            QLabel#preview {
                background: #000000;
                border: 2px solid #34343e;
                border-radius: 12px;
            }
            QPushButton, QComboBox {
                background: #24242e;
                border: 1px solid #383846;
                border-radius: 8px;
                padding: 12px;
            }
            QPushButton:hover {
                border-color: #ff2d8a;
            }
            QPushButton#primary {
                background: #ff2d8a;
                color: white;
                font-weight: bold;
            }
            QPushButton:disabled {
                color: #777777;
                background: #29292e;
            }
            QProgressBar {
                border: 0;
                background: #24242e;
                border-radius: 5px;
                text-align: center;
                min-height: 20px;
            }
            QProgressBar::chunk {
                background: #ff2d8a;
                border-radius: 5px;
            }
            QPlainTextEdit {
                background: #09090d;
                border: 1px solid #30303a;
                border-radius: 8px;
                padding: 8px;
            }
        """)

        self.run(["--scan"])

    def choose(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select image", str(Path.home()),
            "Images (*.gif *.png *.jpg *.jpeg *.webp)"
        )
        if path:
            self.source = path
            self.prepare()

    def prepare(self):
        if not self.source:
            return

        self.timer.stop()
        self.frames = []
        frames = []
        delays = []

        try:
            with Image.open(self.source) as image:
                for i, frame in enumerate(
                    ImageSequence.Iterator(image)
                ):
                    if i >= 141:
                        break

                    rgba = frame.convert("RGBA")
                    bg = Image.new("RGBA", rgba.size, "black")
                    bg.alpha_composite(rgba)
                    rgb = bg.convert("RGB")

                    if self.fit.currentIndex() == 0:
                        rgb = ImageOps.fit(rgb, (135, 240))
                    else:
                        rgb = ImageOps.pad(
                            rgb, (135, 240), color="black"
                        )

                    frames.append(rgb)
                    delays.append(
                        max(30, min(500,
                            frame.info.get("duration", 100)))
                    )

            frames[0].save(
                PREVIEW,
                save_all=True,
                append_images=frames[1:],
                duration=delays,
                loop=0
            )

            self.frames = frames
            self.delays = delays
            self.index = 0
            self.info.setText(
                f"135 × 240 • {len(frames)} frames"
            )
            self.upload.setEnabled(True)
            self.animate()

        except Exception as e:
            self.log.appendPlainText(str(e))
            self.upload.setEnabled(False)

    def animate(self):
        if not self.frames:
            return

        frame = self.frames[self.index]
        image = QImage(
            frame.tobytes(), 135, 240, 405,
            QImage.Format.Format_RGB888
        ).copy()

        self.preview.setPixmap(
            QPixmap.fromImage(image).scaled(
                216, 384,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
        )

        self.timer.start(self.delays[self.index])
        self.index = (self.index + 1) % len(self.frames)

    def send(self):
        if self.frames:
            self.run([str(PREVIEW), "--upload"])

    def run(self, args):
        if self.process.state() != QProcess.ProcessState.NotRunning:
            return

        self.progress.setValue(0)
        self.status.setText("Communicating with keyboard…")

        for button in [
            self.pick, self.upload, self.clock, self.scan
        ]:
            button.setEnabled(False)

        self.fit.setEnabled(False)

        self.process.start(
            sys.executable,
            ["-u", str(BACKEND)] + args
        )

    def output(self):
        import re

        data = bytes(
            self.process.readAllStandardOutput()
        ).decode(errors="replace")

        for value in re.findall(
            r"Uploading:\s*(\d+)%", data
        ):
            self.progress.setValue(int(value))

        self.log.appendPlainText(data.strip())

    def finished(self, code, exit_status):
        self.output()

        self.status.setText(
            "Operation complete" if code == 0
            else "Operation failed — see log"
        )

        self.pick.setEnabled(True)
        self.fit.setEnabled(True)
        self.clock.setEnabled(True)
        self.scan.setEnabled(True)
        self.upload.setEnabled(bool(self.frames))

    def closeEvent(self, event):
        if self.process.state() != QProcess.ProcessState.NotRunning:
            event.ignore()
        else:
            event.accept()

app = QApplication(sys.argv)
window = Window()
window.show()
sys.exit(app.exec())

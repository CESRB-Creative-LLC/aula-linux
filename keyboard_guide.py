# SPDX-License-Identifier: GPL-3.0-or-later
from pathlib import Path
from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices, QTextDocument, QTextCursor
from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QLineEdit, QTextBrowser, QLabel

GUIDE = Path(__file__).with_name('keyboard-guide.html')

def show_guide(parent):
    dialog = QDialog(parent)
    dialog.setWindowTitle('AULA Studio — Keyboard Guide')
    dialog.resize(860, 720)
    layout = QVBoxLayout(dialog)
    tools = QHBoxLayout()
    search = QLineEdit(); search.setPlaceholderText('Find a shortcut or function…')
    next_button = QPushButton('Find next')
    browser_button = QPushButton('Open in browser')
    tools.addWidget(search, 1); tools.addWidget(next_button); tools.addWidget(browser_button)
    layout.addLayout(tools)
    status = QLabel('English reference • works offline'); layout.addWidget(status)
    view = QTextBrowser(); view.setOpenExternalLinks(True)
    view.setStyleSheet('QTextBrowser { background: #101014; color: #eaeaf0; border: 1px solid #393943; }')
    view.setSource(QUrl.fromLocalFile(str(GUIDE)))
    layout.addWidget(view, 1)
    def find_next(reset=False):
        word = search.text().strip()
        if not word:
            status.setText('English reference • works offline'); return
        if reset: view.moveCursor(QTextCursor.MoveOperation.Start)
        if view.find(word): status.setText('Match found • Enter for next'); return
        view.moveCursor(QTextCursor.MoveOperation.Start)
        status.setText('Match found • wrapped to start' if view.find(word) else 'No matching text')
    search.textChanged.connect(lambda _: find_next(True))
    search.returnPressed.connect(lambda: find_next())
    next_button.clicked.connect(lambda: find_next())
    browser_button.clicked.connect(lambda: QDesktopServices.openUrl(QUrl.fromLocalFile(str(GUIDE))))
    dialog.exec()

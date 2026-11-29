# SPDX-License-Identifier: GPL-3.0-or-later
from PySide6.QtWidgets import (QDialog,QVBoxLayout,QFormLayout,QComboBox,QSpinBox,QCheckBox,QPushButton,QColorDialog,QLabel,QTabWidget,QWidget,QMessageBox,QFileDialog)
from PySide6.QtGui import QColor
import json
from pathlib import Path
from aula_controls import Controller,EFFECTS,BAR,lighting,tagged

def show_controls(parent):
    d=QDialog(parent); d.setWindowTitle('S75 Pro — Lighting & profiles'); d.resize(520,510)
    outer=QVBoxLayout(d); notice=QLabel('Connect via USB. Values below are drafts, not readings from your keyboard. Nothing is written until you press Apply.'); notice.setWordWrap(True); outer.addWidget(notice)
    tabs=QTabWidget(); outer.addWidget(tabs)
    def page(name):
        w=QWidget(); f=QFormLayout(w); tabs.addTab(w,name); return f
    def combo(f,label,items):
        w=QComboBox(); [w.addItem(n,v) for v,n in items]; f.addRow(label,w); return w
    def spin(f,label,lo,hi,value):
        w=QSpinBox(); w.setRange(lo,hi); w.setValue(value); f.addRow(label,w); return w
    def check(f,label,value=False):
        w=QCheckBox(); w.setChecked(value); f.addRow(label,w); return w
    def write(op,p):
        try:
            with Controller() as c: c.write(op,p)
            QMessageBox.information(d,'Command sent','Transfer completed. Verify the change on the keyboard.')
        except Exception as e: QMessageBox.critical(d,'USB operation failed',str(e))
    def action(f,label,fn):
        b=QPushButton(label); b.clicked.connect(fn); f.addRow(b)
    f=page('RGB lighting'); mode=combo(f,'Effect',EFFECTS); bright=spin(f,'Brightness',0,5,5); speed=spin(f,'Speed',0,5,3); direction=combo(f,'Direction',[(0,'Default'),(1,'Reverse')]); rainbow=check(f,'Multicolor',True)
    color=QColor('#ff2d8a'); picker=QPushButton(color.name()); f.addRow('Color',picker)
    def pick():
        nonlocal color
        c=QColorDialog.getColor(color,d)
        if c.isValid(): color=c; picker.setText(c.name())
    picker.clicked.connect(pick)
    action(f,'Apply RGB lighting',lambda:write(0x13,lighting(mode.currentData(),(color.red(),color.green(),color.blue()),rainbow.isChecked(),bright.value(),speed.value(),direction.currentData())))
    def solid():
        mode.setCurrentIndex(mode.findData(1)); rainbow.setChecked(False)
        write(0x13,lighting(1,(color.red(),color.green(),color.blue()),False,bright.value(),speed.value(),0))
    action(f,'Apply solid key color',solid)
    f=page('Underglow'); bar=combo(f,'Verified mode',BAR)
    note=QLabel('Bottom wraparound strip. Solid color preserves the color selected on your keyboard. Use Fn + / to change that color.'); note.setWordWrap(True); f.addRow(note)
    action(f,'Apply underglow',lambda:write(0x13,tagged([bar.currentData()])))
    f=page('Accent bar'); note=QLabel('Upper strip beside the screen: Fn + Z cycles its modes. USB color commands are not yet verified.'); note.setWordWrap(True); f.addRow(note)
    combos={'mode':mode,'direction':direction,'bar':bar}; spins={'brightness':bright,'speed':speed}; checks={'rainbow':rainbow}
    f=page('Profiles')
    def save():
        path,_=QFileDialog.getSaveFileName(d,'Save draft profile','','JSON (*.json)')
        if not path:return
        try: Path(path).write_text(json.dumps({'schema':1,'color':color.name(),**{k:w.currentData() for k,w in combos.items()},**{k:w.value() for k,w in spins.items()},**{k:w.isChecked() for k,w in checks.items()}},indent=2))
        except Exception as e: QMessageBox.warning(d,'Profile error',str(e))
    def load():
        nonlocal color
        path,_=QFileDialog.getOpenFileName(d,'Load draft profile','','JSON (*.json)')
        if not path:return
        try:
            p=json.loads(Path(path).read_text()); c=QColor(p['color']); assert p['schema']==1 and c.isValid()
            for k,w in combos.items(): assert w.findData(p[k])>=0
            for k,w in spins.items(): assert type(p[k]) is int and w.minimum()<=p[k]<=w.maximum()
            for k in checks: assert type(p[k]) is bool
            for k,w in combos.items(): w.setCurrentIndex(w.findData(p[k]))
            for k,w in spins.items(): w.setValue(p[k])
            for k,w in checks.items(): w.setChecked(p[k])
            color=c; picker.setText(c.name())
        except Exception as e: QMessageBox.warning(d,'Invalid profile',str(e) or 'Unsupported profile')
    def apply_lighting_profile():
        if QMessageBox.question(d,'Apply lighting draft?','Apply main key lighting and underglow together? This does not change key mappings, device settings or the upper accent bar.')!=QMessageBox.StandardButton.Yes:return
        try:
            with Controller() as c:
                c.write(0x13,lighting(mode.currentData(),(color.red(),color.green(),color.blue()),rainbow.isChecked(),bright.value(),speed.value(),direction.currentData()))
                c.write(0x13,tagged([bar.currentData()]))
            QMessageBox.information(d,'Commands sent','Verify both zones on the keyboard.')
        except Exception as e: QMessageBox.critical(d,'USB operation failed','A partial change may have occurred: '+str(e))
    action(f,'Apply lighting draft',apply_lighting_profile)
    action(f,'Save draft profile',save); action(f,'Load draft profile (does not apply)',load)
    d.exec()

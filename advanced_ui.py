# SPDX-License-Identifier: GPL-3.0-or-later
import json
from pathlib import Path
from PySide6.QtWidgets import *
from PySide6.QtGui import QColor
from advanced import ROWS,KEYS,apply_rgb,apply_map,rgb_block,map_block

def editor(parent, mapping=False):
    w=QWidget(); layout=QVBoxLayout(w); colors={}; maps=[{},{}]; buttons={}; paint=QColor('#ff2d8a')
    note=QLabel('Draft only. Applying replaces the entire selected layer.' if mapping else 'Draft only. Unpainted keys become dark. Apply replaces the custom lighting layout.'); note.setWordWrap(True); layout.addWidget(note)
    toolbar=QHBoxLayout(); layout.addLayout(toolbar)
    layer=QComboBox(); layer.addItems(['Base layer','FN layer']); target=QComboBox(); target.addItem('Default',None)
    for n,c in KEYS.values():
        if c!=175: target.addItem(n,c)
    brightness=QSpinBox(); brightness.setRange(0,5); brightness.setValue(5)
    picker=QPushButton('Paint color: '+paint.name())
    def choose():
        nonlocal paint
        c=QColorDialog.getColor(paint,w)
        if c.isValid(): paint=c; picker.setText('Paint color: '+c.name())
    picker.clicked.connect(choose)
    if mapping: toolbar.addWidget(layer); toolbar.addWidget(target)
    else: toolbar.addWidget(picker); toolbar.addWidget(QLabel('Brightness')); toolbar.addWidget(brightness)
    def refresh():
        for i,b in buttons.items():
            name=KEYS[i][0]
            if mapping:
                code=maps[layer.currentIndex()].get(i); label=next((n for n,c in KEYS.values() if c==code),''); b.setText(name+('\n→ '+label if label else ''))
            else:
                rgb=colors.get(i,(28,28,35)); b.setStyleSheet('background: rgb(%d,%d,%d); color: %s; padding: 3px;' % (*rgb,'black' if sum(rgb)>420 else 'white'))
    def click(i):
        if mapping:
            if i==96:return
            m=maps[layer.currentIndex()]; c=target.currentData()
            if c is None:m.pop(i,None)
            else:m[i]=c
        else:colors[i]=(paint.red(),paint.green(),paint.blue())
        refresh()
    for row in ROWS:
        h=QHBoxLayout(); h.setSpacing(3); layout.addLayout(h)
        for n,c,i in row:
            b=QPushButton(n); b.setMinimumWidth(24); b.setMinimumHeight(37); b.clicked.connect(lambda _,i=i:click(i)); buttons[i]=b; h.addWidget(b,5 if n=='Space' else 2 if n in ('Backspace','Enter','L Shift','R Shift','Caps','Tab') else 1)
            if mapping and i==96:b.setEnabled(False)
    layer.currentIndexChanged.connect(refresh)
    actions=QHBoxLayout(); layout.addLayout(actions)
    def action(name,fn):
        b=QPushButton(name); b.clicked.connect(fn); actions.addWidget(b)
    def clear():
        (maps[layer.currentIndex()] if mapping else colors).clear(); refresh()
    def fill():
        colors.update({i:(paint.red(),paint.green(),paint.blue()) for i in KEYS}); refresh()
    def save():
        path,_=QFileDialog.getSaveFileName(w,'Save draft','','JSON (*.json)')
        if path:
            try:Path(path).write_text(json.dumps({'schema':1,'kind':'mapping' if mapping else 'rgb','maps':maps} if mapping else {'schema':1,'kind':'rgb','colors':colors,'brightness':brightness.value()},indent=2))
            except Exception as e:QMessageBox.warning(w,'Save failed',str(e))
    def load():
        path,_=QFileDialog.getOpenFileName(w,'Load draft','','JSON (*.json)')
        if not path:return
        try:
            p=json.loads(Path(path).read_text())
            if p['schema']!=1 or p['kind']!=('mapping' if mapping else 'rgb'):raise ValueError('Wrong profile type')
            if mapping:
                new=[{int(i):c for i,c in m.items()} for m in p['maps']]
                if len(new)!=2:raise ValueError('Expected two layers')
                for m in new:map_block(m)
                maps[:]=new
            else:
                new={int(i):tuple(c) for i,c in p['colors'].items()}; rgb_block(new)
                if type(p['brightness'])!=int or not 0<=p['brightness']<=5:raise ValueError('Invalid brightness')
                colors.clear();colors.update(new);brightness.setValue(p['brightness'])
            refresh()
        except Exception as e:QMessageBox.warning(w,'Invalid profile',str(e))
    def apply():
        if parent.process.state().value!=0:return
        if QMessageBox.question(w,'Replace hardware configuration?','This replaces the entire '+('selected key layer' if mapping else 'custom lighting layout')+'. Existing hardware values cannot be read back. Continue?')!=QMessageBox.StandardButton.Yes:return
        try:
            if mapping:apply_map(maps[layer.currentIndex()],layer.currentIndex()==1)
            else:apply_rgb(colors,brightness.value())
            QMessageBox.information(w,'Transfer completed','Check the keyboard to verify the result.')
        except Exception as e:QMessageBox.critical(w,'USB error',str(e))
    action('Clear draft',clear)
    if not mapping:action('Paint all',fill)
    action('Save',save);action('Load',load);action('Apply to keyboard',apply);layout.addStretch();refresh();return w

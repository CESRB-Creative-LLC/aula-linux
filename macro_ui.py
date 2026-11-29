# SPDX-License-Identifier: GPL-3.0-or-later
import json
from pathlib import Path
from PySide6.QtWidgets import (QWidget,QVBoxLayout,QHBoxLayout,QFormLayout,QLabel,QComboBox,QSpinBox,QPushButton,QListWidget,QFileDialog,QMessageBox)
from advanced import KEYS
from macro_backend import encode_macros,upload_macros,macro_mapping_block,upload_mapping


def macro_editor(parent):
    w=QWidget(); root=QVBoxLayout(w); library={}; maps=[{},{}]
    note=QLabel('USB only. Drafts are not read from the keyboard. Uploading replaces the entire macro library. Assigning macros replaces the selected key layer; import your saved mapping first if needed.'); note.setWordWrap(True); root.addWidget(note)
    form=QFormLayout(); root.addLayout(form)
    slot=QSpinBox(); slot.setRange(1,100); form.addRow('Macro slot',slot)
    events=QListWidget(); root.addWidget(events,1)
    kind=QComboBox(); kind.addItems(['Key down','Key up','Delay','Mouse down','Mouse up']); form.addRow('Event',kind)
    key=QComboBox(); form.addRow('Key / button',key)
    delay=QSpinBox(); delay.setRange(10,65535); delay.setValue(100); delay.setSuffix(' ms'); form.addRow('Delay',delay)
    def choices():
        key.clear(); k=kind.currentText(); delay.setEnabled(k=='Delay'); key.setEnabled(k!='Delay')
        if k.startswith('Mouse'):
            for n,v in [('Left',1),('Right',2),('Middle',3)]: key.addItem(n,v)
        else:
            for n,c in KEYS.values():
                if c!=175:key.addItem(n,c)
    kind.currentIndexChanged.connect(choices); choices()
    def steps():return library.setdefault(slot.value()-1,[])
    def refresh():
        events.clear()
        for k,v in library.get(slot.value()-1,[]):
            label=str(v)+' ms' if k=='Delay' else next((n for n,c in KEYS.values() if c==v),str(v)) if k.startswith('Key') else {1:'Left',2:'Right',3:'Middle'}.get(v,str(v))
            events.addItem(k+' · '+label)
    slot.valueChanged.connect(refresh)
    def add():
        k=kind.currentText(); steps().append([k,delay.value() if k=='Delay' else key.currentData()]); refresh(); events.setCurrentRow(events.count()-1)
    def tap():
        if kind.currentText()=='Delay':return
        k='Mouse' if kind.currentText().startswith('Mouse') else 'Key'; v=key.currentData(); steps().extend([[k+' down',v],['Delay',delay.value()],[k+' up',v]]);refresh()
    def remove():
        i=events.currentRow()
        if i>=0:steps().pop(i);refresh()
    def move(delta):
        i=events.currentRow(); j=i+delta; s=steps()
        if 0<=i<len(s) and 0<=j<len(s):s[i],s[j]=s[j],s[i];refresh();events.setCurrentRow(j)
    def row_actions(items):
        row=QHBoxLayout(); root.addLayout(row)
        for label,fn in items:
            b=QPushButton(label);b.clicked.connect(fn);row.addWidget(b)
    def save():
        p,_=QFileDialog.getSaveFileName(w,'Save macro project','','JSON (*.json)')
        if p:
            try: Path(p).write_text(json.dumps({'schema':1,'kind':'macro-project','macros':library,'maps':maps},indent=2))
            except Exception as e: QMessageBox.warning(w,'Save error',str(e))
    def load():
        p,_=QFileDialog.getOpenFileName(w,'Load project or existing key mapping','','JSON (*.json)')
        if not p:return
        try:
            data=json.loads(Path(p).read_text()); assert data['schema']==1
            newmaps=[{int(k):v for k,v in m.items()} for m in data['maps']]; assert len(newmaps)==2
            for m in newmaps:macro_mapping_block(m)
            if data['kind']=='macro-project':
                new={int(k):v for k,v in data['macros'].items()}; encode_macros(new); library.clear();library.update(new)
            elif data['kind']!='mapping':raise ValueError('Wrong file type')
            maps[:]=newmaps;refresh();refresh_bindings()
        except Exception as e:QMessageBox.warning(w,'Load error',str(e) or 'Invalid project')
    def confirm(text):return QMessageBox.question(w,'Confirm hardware write',text)==QMessageBox.StandardButton.Yes
    def send():
        if parent.process.state().value!=0:return
        try:
            encode_macros(library)
            if not confirm('Replace ALL macros on this keyboard with this draft? Existing hardware macros cannot be backed up automatically.'):return
            upload_macros(library);QMessageBox.information(w,'Transfer completed','Macro library sent. Verify on hardware.')
        except Exception as e:QMessageBox.critical(w,'Macro error',str(e))
    row_actions([('Add event',add),('Add tap',tap),('Remove',remove),('Up',lambda:move(-1)),('Down',lambda:move(1))])
    row_actions([('Save project',save),('Load project / mapping',load),('Upload macro library',send)])
    bindings=QLabel();bindings.setWordWrap(True);root.addWidget(bindings)
    bindform=QFormLayout();root.addLayout(bindform)
    layer=QComboBox();layer.addItems(['Base','FN']);bindform.addRow('Assignment layer',layer)
    dest=QComboBox();
    for i,(n,c) in KEYS.items():
        if i!=96:dest.addItem(n,i)
    bindform.addRow('Assign current slot to',dest)
    def refresh_bindings():
        m=maps[layer.currentIndex()]; items=[f'{KEYS[i][0]} → macro {v["macro"]+1}' for i,v in m.items() if isinstance(v,dict)]
        bindings.setText(f'{len(m)} assignments in selected layer. '+(' · '.join(items) if items else 'No macro bindings.'))
    layer.currentIndexChanged.connect(refresh_bindings)
    def bind():
        if not library.get(slot.value()-1): QMessageBox.warning(w,'Empty macro','Create a macro in this slot first.');return
        maps[layer.currentIndex()][dest.currentData()]={'macro':slot.value()-1,'mode':0,'loops':1};refresh_bindings()
    def unbind():maps[layer.currentIndex()].pop(dest.currentData(),None);refresh_bindings()
    def apply():
        if parent.process.state().value!=0:return
        try:
            m=maps[layer.currentIndex()];macro_mapping_block(m);encode_macros(library)
            if any(isinstance(v,dict) and not library.get(v['macro']) for v in m.values()):raise ValueError('A binding references an empty macro')
            if not confirm('Replace ALL device macros and the entire selected key layer? Other assignments not in this draft will revert to default.'):return
            upload_macros(library);upload_mapping(m,layer.currentIndex()==1);QMessageBox.information(w,'Transfer completed','Library and selected layer sent. Verify the macro on hardware.')
        except Exception as e:QMessageBox.critical(w,'Hardware error','A partial change may have occurred: '+str(e))
    row_actions([('Assign (play once)',bind),('Remove assignment',unbind),('Upload library + layer',apply)])
    refresh_bindings();return w

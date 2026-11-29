# SPDX-License-Identifier: GPL-3.0-or-later
# Protocol adapted from livvaa/AulaToolkit (GPL-3.0-or-later).
from aula_controls import Controller, tagged
import time
# (label, HID usage, hardware index); from S75 Pro layout.
ROWS=[[("Esc",41,1)]+[(f'F{i}',57+i,i+1) for i in range(1,13)]+[('Del',76,119)],
 [('`',53,19)]+[(str(i),29+i,19+i) for i in range(1,10)]+[('0',39,29),('-',45,30),('=',46,31),('Backspace',42,103),('Home',74,117)],
 [('Tab',43,37)]+[(k,ord(k)-61,38+i) for i,k in enumerate('QWERTYUIOP')]+[('[',47,48),(']',48,49),('\\',49,67),('End',77,120)],
 [('Caps',57,55)]+[(k,ord(k)-61,56+i) for i,k in enumerate('ASDFGHJKL')]+[(';',51,65),("'",52,66),('Enter',40,85)],
 [('L Shift',225,73)]+[(k,ord(k)-61,74+i) for i,k in enumerate('ZXCVBNM')]+[(',',54,81),('.',55,82),('/',56,83),('R Shift',229,84),('↑',82,101)],
 [('L Ctrl',224,91),('Win',227,92),('L Alt',226,93),('Space',44,94),('R Alt',230,95),('Fn',175,96),('R Ctrl',228,98),('←',80,99),('↓',81,100),('→',79,102)]]
KEYS={i:(n,c) for row in ROWS for n,c,i in row}
def rgb_block(colors):
    b=bytearray(576)
    for i,rgb in colors.items():
        if i not in KEYS or len(rgb)!=3 or any(type(x)!=int or not 0<=x<=255 for x in rgb): raise ValueError('Invalid RGB entry')
        b[i*4:i*4+4]=bytes([i,*rgb])
    b[-2:]=b'\xaa\x55'; return bytes(b)
def map_block(mapping):
    b=bytearray(576)
    for i,code in mapping.items():
        if i not in KEYS or i==96 or code not in {c for n,c in KEYS.values() if c!=175}: raise ValueError('Invalid mapping')
        if 224<=code<=231: v=[2,1<<(code-224),0,0]
        else: v=[2,0,code,0]
        b[i*4:i*4+4]=bytes(v)
    b[-2:]=b'\xaa\x55'; return bytes(b)
def write_block(c,op,data):
    c.cmd(0x18)
    try:
        c.cmd(op,0,len(data)//64); time.sleep(.035)
        for i in range(0,len(data),64): c.feature(data[i:i+64],False)
    finally: c.cmd(2)
    c.cmd(0xf0)
def apply_rgb(colors,brightness):
    data=rgb_block(colors)
    if not 0<=brightness<=5: raise ValueError('Invalid brightness')
    with Controller() as c:
        c.write(0x13,tagged([128,255,255,255,0,0,0,0,0,brightness,0,0]))
        write_block(c,0x23,data)
def apply_map(mapping,fn=False):
    data=map_block(mapping)
    with Controller() as c: write_block(c,0x27 if fn else 0x11,data)

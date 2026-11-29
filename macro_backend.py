# SPDX-License-Identifier: GPL-3.0-or-later
# Protocol adapted from livvaa/AulaToolkit, GPL-3.0-or-later.
# https://github.com/livvaa/AulaToolkit
import struct
import time
from aula_controls import Controller
from advanced import KEYS

EVENTS={'Key down':0xb0,'Key up':0x30,'Mouse down':0x90,'Mouse up':0x10,'Delay':0x50}

def encode_macros(macros):
    if not isinstance(macros,dict) or len(macros)>100: raise ValueError('Invalid macro library')
    buf=bytearray(0xe00); buf[:400]=b'\xff'*400; off=400
    for slot, steps in sorted(macros.items()):
        if type(slot)!=int or not 0<=slot<100 or not isinstance(steps,list): raise ValueError('Invalid slot or steps')
        if not steps: continue
        if off+8+4*len(steps)>len(buf)-64: raise ValueError('Macro memory full')
        struct.pack_into('<H',buf,slot*4,off); buf[slot*4+2:slot*4+4]=b'\0\0'
        struct.pack_into('<H',buf,off,len(steps))
        held=set()
        for j,step in enumerate(steps):
            kind,value=step
            if kind not in EVENTS or type(value)!=int: raise ValueError('Invalid event')
            if kind=='Delay':
                if not 10<=value<=65535: raise ValueError('Delay must be 10–65535 ms')
                entry=struct.pack('<HBB',value,0,EVENTS[kind])
            else:
                if kind.startswith('Key') and value not in {c for _,c in KEYS.values() if c!=175}: raise ValueError('Unsupported key')
                if kind.startswith('Mouse') and value not in (1,2,3): raise ValueError('Unsupported mouse button')
                token=(kind.split()[0],value)
                if kind.endswith('down'):
                    if token in held: raise ValueError('Duplicate press')
                    held.add(token)
                else:
                    if token not in held: raise ValueError('Release without press')
                    held.remove(token)
                entry=bytes((0,0,value,EVENTS[kind]))
            pos=off+8+4*j; buf[pos:pos+4]=entry
        if held: raise ValueError('Every press must have a matching release')
        off+=8+4*len(steps)
    packets=off//64+(1 if off%64==0 else 2)
    data=buf[:packets*64]; data[-2:]=b'\xaa\x55'; return bytes(data)

def upload_macros(macros):
    data=encode_macros(macros)
    with Controller() as c:
        c.cmd(0x19)
        try:
            c.cmd(0x15,0,len(data)//64); time.sleep(.030)
            for i in range(0,len(data),64): c.feature(data[i:i+64],False)
            time.sleep(.030)
        finally: c.cmd(0x02)

def macro_mapping_block(mapping):
    from advanced import map_block
    normal={i:v for i,v in mapping.items() if type(v)==int}
    data=bytearray(map_block(normal))
    for i,v in mapping.items():
        if type(v)==int: continue
        if i not in KEYS or i==96 or not isinstance(v,dict): raise ValueError('Invalid macro key')
        slot=v['macro']; mode=v['mode']; loops=v['loops']
        if any(type(x)!=int for x in (slot,mode,loops)) or not 0<=slot<100 or mode not in range(5) or not 1<=loops<=255: raise ValueError('Invalid macro binding')
        data[i*4:i*4+4]=bytes((6,slot,mode,loops))
    return bytes(data)

def upload_mapping(mapping,fn=False):
    from advanced import write_block
    data=macro_mapping_block(mapping)
    with Controller() as c: write_block(c,0x27 if fn else 0x11,data)

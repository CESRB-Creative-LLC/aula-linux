# SPDX-License-Identifier: GPL-3.0-or-later
# Protocol adapted from livvaa/AulaToolkit, GPL-3.0-or-later.
# https://github.com/livvaa/AulaToolkit
import struct
import time

EFFECTS = [(1,'Static'),(2,'Single On'),(3,'Single Off'),(4,'Glittering'),(5,'Fluttering'),(6,'Colourful'),(7,'Breath'),(8,'Spectrum'),(9,'Outward'),(10,'Scrolling'),(11,'Rolling'),(12,'Rotating'),(13,'Explode'),(14,'Launch'),(15,'Ripples'),(16,'Flowing'),(17,'Pulsating'),(18,'Tilt'),(19,'Shuttle'),(0,'Off')]
BAR = [(0x20,'Flowing'),(0x21,'Flowing variant (observed)'),(0x22,'Solid color'),(0x23,'Neon'),(0x24,'Off')]

def command(op, b2=0, count=0):
    p=bytearray(64); p[:3]=bytes((4,op,b2)); struct.pack_into('<H',p,8,count); return bytes(p)

def tagged(values):
    p=bytearray(64); p[:len(values)]=bytes(values); p[62:]=b'\xaa\x55'; return bytes(p)

def lighting(mode, color, colorful, brightness, speed, direction):
    if mode not in dict(EFFECTS) or not 0<=brightness<=5 or not 0<=speed<=5 or direction not in (0,1): raise ValueError('Invalid lighting setting')
    return tagged([mode,*color,0,0,0,0,int(colorful),brightness,speed,direction])

class Controller:
    def __enter__(self):
        import hid
        ds=[d for d in hid.enumerate(0x0c45,0x800a) if d['interface_number']==3]
        if len(ds)!=1: raise RuntimeError('Connect exactly one S75 Pro in wired mode.')
        self.dev=hid.device(); self.dev.open_path(ds[0]['path']); return self
    def __exit__(self,*args): self.dev.close()
    def feature(self,p,read=True):
        for attempt in range(2):
            time.sleep(.035)
            if self.dev.send_feature_report(b'\0'+p)!=65: raise RuntimeError('Short USB write')
            if not read: return
            time.sleep(.035)
            r=bytes(self.dev.get_feature_report(0,65))
            if len(r)!=65: raise RuntimeError('Short USB response')
            b=r[1:]
            if b[1]==p[1] and b[3]==255: continue
            return b
        raise RuntimeError('Device rejected command')
    def cmd(self,op,b2=0,count=0,read=True): return self.feature(command(op,b2,count),read)
    def write(self,op,p,b2=0,apply=True):
        self.cmd(0x18)
        try:
            self.cmd(op,b2,1); self.feature(p,False)
        finally: self.cmd(0x02)
        if apply: self.cmd(0xf0,read=False)

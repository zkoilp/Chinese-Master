"""Local stroke player. Frames are sampled from the same paths as the writing pad."""
from ui import *
from writing import Pad, FRAMES

class StrokePlayer(QDialog):
    def __init__(self,parent,sequence,index=0):
        super().__init__(parent,Qt.Dialog|Qt.FramelessWindowHint)
        self.setWindowTitle('Порядок черт')
        self.sequence=sequence
        self.clock=QTimer(self)
        self.clock.timeout.connect(self.tick)
        self.hold=0
        self.pad=Pad(sequence[index]['paths'])
        self.pad.preview=True
        self.pad.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.screen_rect=parent.screen().availableGeometry()
        side=min(400,self.screen_rect.height()-255,self.screen_rect.width()-60)
        self.pad.setFixedSize(max(110,side),max(110,side))
        self.title=label('','sub')
        self.title.setWordWrap(False)
        close=btn('Закрыть',self.reject,'ghost')
        close.setToolTip('Esc')
        self.count=label('','muted')
        self.count.setAlignment(Qt.AlignCenter)
        self.bar=QProgressBar()
        self.bar.setTextVisible(False)
        self.prev=btn('← Назад',lambda:self.step(-1))
        self.toggle=btn('Пауза',self.play_pause,'main')
        self.next=btn('Вперёд →',lambda:self.step(1))
        self.toggle.setMinimumWidth(128)
        self.prev.setToolTip('Назад на одну черту (←)')
        self.next.setToolTip('Вперёд на одну черту (→)')
        self.toggle.setToolTip('Пробел')
        for b in (self.prev,self.next,self.toggle,close):b.setAutoDefault(False)
        self.start=btn('С начала',self.replay,'ghost')
        self.start.setAutoDefault(False)
        layout=QVBoxLayout(self)
        layout.setContentsMargins(18,14,18,14)
        layout.setSpacing(10)
        layout.addWidget(group(self.title,None,close,row=True))
        layout.addWidget(self.pad,0,Qt.AlignCenter)
        layout.addWidget(self.bar)
        layout.addWidget(group(self.count,None,self.start,row=True))
        layout.addWidget(group(self.prev,self.toggle,self.next,row=True))
        for key,fn in [(Qt.Key_Left,lambda:self.step(-1)),(Qt.Key_Right,lambda:self.step(1)),(Qt.Key_Space,self.play_pause)]:
            shortcut=QShortcut(QKeySequence(key),self)
            shortcut.activated.connect(fn)
        self.load_sign(index)
        self.clock.start(40)
        self.refresh()

    def showEvent(self,event):
        super().showEvent(event)
        self.move(self.screen_rect.center()-self.rect().center())

    def done(self,result):
        self.clock.stop()
        super().done(result)

    def load_sign(self,index):
        self.index=index
        a=self.sequence[index]
        self.pad.ref=[[(x,900-y) for x,y in stroke] for stroke in a['paths']]
        self.pad.frame=0
        self.hold=0
        self.limit=FRAMES*len(self.pad.ref)
        self.bar.setRange(0,self.limit)
        self.title.setText(f"{a['x']}    ·    Знак {index+1} из {len(self.sequence)}")

    def end(self):
        return self.pad.frame==self.limit and self.index==len(self.sequence)-1

    def refresh(self):
        n=(self.pad.frame+FRAMES-1)//FRAMES
        self.count.setText(f'Черта {n} из {len(self.pad.ref)}')
        self.bar.setValue(self.pad.frame)
        self.prev.setEnabled(self.index>0 or self.pad.frame>0)
        self.next.setEnabled(not self.end())
        self.toggle.setText('Пауза' if self.clock.isActive() else 'Повторить' if self.end() else 'Продолжить')
        self.pad.update()

    def replay(self):
        self.load_sign(0)
        self.clock.start(40)
        self.refresh()

    def play_pause(self):
        if self.clock.isActive():self.clock.stop()
        elif self.end():return self.replay()
        else:self.clock.start(40)
        self.refresh()

    def tick(self):
        if self.pad.frame==self.limit:
            self.hold+=1
            if self.hold<18:return
            self.load_sign(self.index+1)
        self.pad.frame+=1
        if self.end():self.clock.stop()
        self.refresh()

    def step(self,direction):
        self.clock.stop()
        self.hold=0
        frame=self.pad.frame
        if direction<0:
            if frame:self.pad.frame=((frame-1)//FRAMES)*FRAMES
            elif self.index:
                self.load_sign(self.index-1)
                self.pad.frame=self.limit
        elif frame<self.limit:
            self.pad.frame=(frame//FRAMES+1)*FRAMES
        elif not self.end():
            self.load_sign(self.index+1)
            self.pad.frame=FRAMES
        self.refresh()


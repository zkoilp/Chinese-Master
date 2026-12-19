"""Automatic stroke playback, including repeated characters in a word."""
from ui import *
from writing import Pad
from player import StrokePlayer
from pathlib import Path
import json

def character_map(store):
    data={a['x']:a for a in store.data.values() if a['k']=='h' and a.get('paths')}
    data.setdefault('颐',dict(x='颐',id='stroke-yi',paths=json.loads(Path(__file__).with_name('yi.json').read_text('utf8'))))
    for x,paths in store.strokes.items():data.setdefault(x,dict(x=x,id='stroke-'+x,paths=paths))
    return data

class ExpandButton(QPushButton):
    def __init__(self):
        super().__init__()
        self.setCursor(Qt.PointingHandCursor)
        self.normal_icon=self.corners(C.jade)
        self.hover_icon=self.corners(Qt.white)
        self.setIcon(self.normal_icon)

    def enterEvent(self,event):
        super().enterEvent(event)
        self.setIcon(self.hover_icon)

    def leaveEvent(self,event):
        super().leaveEvent(event)
        self.setIcon(self.normal_icon)

    @staticmethod
    def corners(color):
        image=QPixmap(48,48)
        image.fill(Qt.transparent)
        painter=QPainter(image)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(QPen(QColor(color),4.4,Qt.SolidLine,Qt.RoundCap,Qt.RoundJoin))
        painter.translate(24,24)
        corner=QPainterPath(QPointF(-6,-18))
        corner.lineTo(-12,-18)
        corner.quadTo(-18,-18,-18,-12)
        corner.lineTo(-18,-6)
        for _ in range(4):
            painter.drawPath(corner)
            painter.rotate(90)
        painter.end()
        return QIcon(image)

class AutoWriting(QFrame):
    def __init__(self,word,chars):
        super().__init__()
        self.sequence=[chars[x] for x in word if x in chars]
        self.index=-1
        self.pad=None
        self.layout_=QVBoxLayout(self)
        self.layout_.setContentsMargins(0,0,0,0)
        self.title=label('','muted')
        self.title.setAlignment(Qt.AlignCenter)
        self.open_player=ExpandButton()
        self.open_player.setObjectName('expandStrokes')
        self.open_player.clicked.connect(self.open_video)
        self.open_player.setAccessibleName('Развернуть анимацию')
        self.open_player.setToolTip('Развернуть анимацию')
        self.open_player.setStyleSheet('QPushButton#expandStrokes {min-width:42px;max-width:42px;min-height:42px;max-height:42px;padding:0;border-radius:14px;border:none;background:transparent;} QPushButton#expandStrokes:hover {background:'+C.jade+';}')
        self.open_player.setIconSize(QSize(23,23))
        self.layout_.addWidget(group(self.title,self.open_player,row=True))
        self.layout_.addWidget(line(btn('С начала',self.replay),btn('Следующий знак',self.advance)) if len(self.sequence)>1 else btn('Показать ещё раз',self.replay))
        self.replay()

    def open_video(self):
        running=self.pad.timer.isActive()
        self.pad.timer.stop()
        player=StrokePlayer(self.window(),self.sequence,self.index if running else 0)
        try:player.exec()
        finally:
            player.deleteLater()
            if running:self.pad.timer.start(32)

    def replay(self):
        self.index=-1
        self.advance()

    def advance(self):
        if self.pad:
            self.pad.timer.stop()
            self.layout_.removeWidget(self.pad)
            self.pad.hide()
            self.pad.deleteLater()
        self.index=(self.index+1)%len(self.sequence)
        a=self.sequence[self.index]
        self.title.setText(f"{a['x']}    ·    Знак {self.index+1} из {len(self.sequence)}    ·    Черт {len(a['paths'])}")
        self.pad=Pad(a['paths'])
        self.pad.setFixedSize(172,172)
        self.pad.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.layout_.insertWidget(1,self.pad,0,Qt.AlignCenter)
        self.pad.timer.timeout.connect(self.finished)
        self.pad.play()

    def finished(self):
        if self.pad.timer.isActive():return
        if self.index+1<len(self.sequence):self.advance()
        else:
            self.pad.guide=False
            self.pad.strokes=self.pad.ref
            self.pad.update()


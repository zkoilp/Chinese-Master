"""Bento surfaces, desktop backdrop and common controls."""
from ui import *
from pathlib import Path
import math

def init_fonts():
    if not getattr(init_fonts,'loaded',False):
        QFontDatabase.addApplicationFont(str(Path(__file__).with_name('Inter.ttf')))
        init_fonts.loaded=True

def theme(dark):
    css=style(dark)
    C.dark=dark
    for name,value in zip('lime sky peach lilac mint fog violet accent'.split(),
            ('405531 244C5B 5B4129 443F67 234D47 222636 B3A0F5 75DEAC' if dark else
             'D8FFA0 A8DFEF FFDAA5 D9D5F5 C5F0DC E4E7EC A594F1 00A45E').split()):
        setattr(C,name,'#'+value)
    C.glass='rgba(28,36,47,190)' if dark else 'rgba(255,255,255,145)'
    C.frost='rgba(37,47,58,214)' if dark else 'rgba(255,255,255,186)'
    C.outlines={'词':'#188DB2','字':'#9174DC','学':'#7CA632'}
    C.pill=C.ink if dark else '#111111'
    return css+f"""
    QWidget#page,QScrollArea,QScrollArea#rail,QWidget#viewport {{background:transparent;border:none}}
    QFrame#rail,QFrame#box {{background:{C.glass};border:none;border-radius:26px}}
    QFrame#box {{background:{C.frost};border-radius:24px}}
    QLineEdit,QComboBox,QSpinBox,QTextEdit,QTableView,QListWidget {{border-radius:16px;border:1px solid transparent;background:{C.frost}}}
    QTableView,QListWidget {{padding:5px}}
    QListView#tiles {{background:transparent;border:none;outline:none}}
    QStackedWidget {{background:transparent}}
    QPushButton {{border-radius:19px;color:{C.ink};background:{C.frost};font-weight:500}}
    QPushButton#main {{background:{C.pill};color:{C.paper};border-radius:20px}}
    QPushButton#main:hover {{background:{C.sub}}}
    QPushButton#main:pressed {{background:{C.jade}}}
    QPushButton#nav {{border-radius:14px;min-height:34px;color:{C.ink};font-weight:400;padding:0 10px}}
    QPushButton#nav:checked {{background:{C.mint};color:{C.ink};font-weight:600}}
    QPushButton#nav:hover,QPushButton#ghost:hover {{background:{C.active}}}
    QPushButton#seal {{background:{C.jade};color:{C.on};font:26px 'Noto Sans SC'}}
    QPushButton#round {{border-radius:20px;padding:0;background:{C.frost}}}
    QPushButton#round:hover {{background:{C.mint}}}
    QLabel#title {{font-size:31px;font-weight:700}}
    QLabel#brand {{font-size:18px;font-weight:700}}
    QPushButton#miniPill {{background:{C.pill};color:{C.paper};min-height:34px;border-radius:17px;font-size:13px}}
    QPushButton#miniPill:hover {{background:{C.sub}}}
    QPushButton:focus,QPushButton#nav:focus,QComboBox:focus,QLineEdit:focus,QTableView:focus,QListWidget:focus {{border:1px solid {C.jade}}}
    QPushButton:disabled,QPushButton#main:disabled {{background:{C.edge};color:{C.sub}}}
    QDialog {{background:{C.fog}}}
    QProgressBar {{background:{C.guide}}}
    QProgressBar::chunk {{background:{C.accent}}}
    """

class AppShell(QWidget):
    def __init__(self,rail,area):
        super().__init__()
        from chrome import Caption
        outer=QVBoxLayout(self)
        outer.setContentsMargins(0,0,0,0)
        outer.setSpacing(0)
        self.caption=Caption()
        outer.addWidget(self.caption)
        l=QHBoxLayout()
        outer.addLayout(l,1)
        l.setContentsMargins(10,4,10,14)
        l.setSpacing(0)
        l.addWidget(rail)
        l.addWidget(area,1)
        for scroll in (rail,area):
            scroll.viewport().setObjectName('viewport')
            scroll.viewport().setAutoFillBackground(False)
    def paintEvent(self,event):
        p=QPainter(self)
        p.fillRect(self.rect(),QColor(C.fog))
        for x,y,size,color in [(.05,.46,.54,C.lilac),(.58,.1,.4,C.sky),(.96,.24,.52,C.violet),(.68,.65,.56,C.mint),(.14,.97,.47,C.sky),(.49,.95,.38,C.lilac),(.96,.96,.4,C.violet)]:
            g=QRadialGradient(self.width()*x,self.height()*y,self.width()*size)
            col=QColor(color)
            col.setAlpha(55 if C.dark else 104)
            g.setColorAt(0,col)
            col.setAlpha(0)
            g.setColorAt(1,col)
            p.fillRect(self.rect(),g)
        p.end()

def circle(name,title,fn):
    b=btn('',fn,'round')
    b.setFixedSize(42,42)
    b.setToolTip(title)
    b.setAccessibleName(title)
    b.setIcon(icon(name,C.ink))
    b.setIconSize(QSize(20,20))
    return b

def font(size,bold=False,han=False):
    f=QFont('Noto Sans SC' if han else 'Inter')
    f.setPixelSize(int(size))
    f.setWeight(QFont.Bold if bold else QFont.Normal)
    return f

def text_at(p,x,y,text,size=14,bold=False,color=None,width=None,center=False,han=False):
    f=font(size,bold,han)
    p.setFont(f)
    p.setPen(QColor(color or C.ink))
    metrics=QFontMetrics(f)
    text=str(text)
    if width is not None:text=metrics.elidedText(text,Qt.ElideRight,int(max(0,width)))
    if center:x-=metrics.horizontalAdvance(text)/2
    p.drawText(QPointF(x,y+metrics.ascent()),text)
    return metrics.horizontalAdvance(text)

def shape(p,x,y,w,h,r,color):
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(color))
    p.drawRoundedRect(QRectF(x,y,w,h),r,r)

def meter(p,x,y,w,fraction,color=None):
    shape(p,x,y,w,9,4.5,QColor(122,130,160,40))
    if fraction:shape(p,x,y,max(6,w*fraction),9,4.5,color or C.accent)

class ProgressCard(QWidget):
    def __init__(self,window):
        super().__init__()
        self.win=window
        self.setFixedHeight(185)
        self.go=btn('Продолжить      →',window.choose_path,'miniPill')
        self.go.setParent(self)
        self.go.setAccessibleName('Продолжить обучение')
        self.level=window.level
        self.level.setParent(self)
        self.level.setObjectName('inlineLevel')
        self.level.setStyleSheet('QComboBox#inlineLevel {background:transparent;border:none;padding:0;font-size:19px;font-weight:700;min-height:30px}')
    def resizeEvent(self,event):
        self.go.setGeometry(10,self.height()-46,self.width()-20,36)
        if self.level.parent() is self:self.level.setGeometry(86,16,self.width()-94,32)
    def paintEvent(self,event):
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w=self.width()
        shape(p,0,0,w,self.height(),22,QColor(C.paper).lighter() if C.dark else QColor(255,255,255,185))
        ratio,words,chars,days=self.win.summary
        for frac,col in [(1,C.edge),(ratio,C.accent)]:
            p.setPen(QPen(QColor(col),6,Qt.SolidLine,Qt.RoundCap))
            p.setBrush(Qt.NoBrush)
            p.drawArc(QRectF(16,16,56,56),1440,-int(frac*5760))
        text_at(p,85,48,f'Прогресс {ratio:.0%}',12,False,C.sub)
        for j,(n,t) in enumerate([(words,'слов'),(chars,'правил'),(days,'дней подряд')]):
            text_at(p,w*(j+.5)/3,92,n,13,True,center=True)
            text_at(p,w*(j+.5)/3,112,t,10,False,C.sub,center=True)
        p.end()


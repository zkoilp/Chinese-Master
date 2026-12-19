"""Native move/resize loops with a transparent Qt caption."""
from ui import *

class Control(QAbstractButton):
    def __init__(self,role):
        super().__init__()
        self.role=role
        self.setAttribute(Qt.WA_Hover)

    def paintEvent(self,event):
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        hover=self.underMouse() or self.hasFocus()
        close=self.role=='Закрыть'
        if hover:
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(C.bad if close else C.active))
            p.drawRoundedRect(self.rect(),7,7)
        p.setPen(QPen(QColor('white' if hover and close else C.ink),1.25))
        p.setBrush(Qt.NoBrush)
        p.translate(self.width()/2,self.height()/2)
        if close:
            p.drawLine(-5,-5,5,5)
            p.drawLine(-5,5,5,-5)
        elif self.role=='Свернуть':p.drawLine(-5,0,5,0)
        elif self.window().isMaximized():
            p.drawRect(-6,-3,9,9)
            p.drawPolyline([QPoint(-3,-3),QPoint(-3,-6),QPoint(6,-6),QPoint(6,3),QPoint(3,3)])
        else:p.drawRect(-5,-5,10,10)
        p.end()


class Caption(QFrame):
    def __init__(self):
        super().__init__()
        self.setFixedHeight(34)
        row=QHBoxLayout(self)
        row.setContentsMargins(14,0,4,0)
        row.setSpacing(0)
        title=label('Chinese Master','muted')
        title.setAttribute(Qt.WA_TransparentForMouseEvents)
        row.addWidget(title,1)
        for text,fn in [('Свернуть',lambda:self.window().showMinimized()),
                              ('Развернуть',self.toggle),
                              ('Закрыть',lambda:self.window().close())]:
            b=Control(text)
            b.setObjectName('closeWindow' if text=='Закрыть' else 'caption')
            b.setAccessibleName(text)
            b.setToolTip(text)
            b.setFixedSize(46,28)
            if text=='Развернуть':self.maximize=b
            b.clicked.connect(fn)
            row.addWidget(b)

    def toggle(self):
        w=self.window()
        if w.isMaximized():w.showNormal()
        else:w.showMaximized()

    def sync(self):
        large=self.window().isMaximized()
        self.maximize.update()
        name='Восстановить' if large else 'Развернуть'
        self.maximize.setToolTip(name)
        self.maximize.setAccessibleName(name)

    def mousePressEvent(self,event):
        if event.button()==Qt.LeftButton:self.window().windowHandle().startSystemMove()

    def mouseDoubleClickEvent(self,event):
        if event.button()==Qt.LeftButton:self.toggle()


class Edge(QWidget):
    def __init__(self,parent,edges,cursor):
        super().__init__(parent)
        self.edges=edges
        self.setCursor(cursor)

    def mousePressEvent(self,event):
        if event.button()==Qt.LeftButton:self.window().windowHandle().startSystemResize(self.edges)


class Frame(QObject):
    def __init__(self,w,caption):
        super().__init__(w)
        self.caption=caption
        self.edges=[]
        for x,h in enumerate((Qt.LeftEdge,None,Qt.RightEdge)):
            for y,v in enumerate((Qt.TopEdge,None,Qt.BottomEdge)):
                if not h and not v:continue
                cursor=(Qt.SizeFDiagCursor if x==y else Qt.SizeBDiagCursor) if h and v else (Qt.SizeHorCursor if h else Qt.SizeVerCursor)
                self.edges.append((x,y,Edge(w,h|v if h and v else h or v,cursor)))
        w.installEventFilter(self)

    def eventFilter(self,w,e):
        if e.type() in (QEvent.Resize,QEvent.WindowStateChange,QEvent.Show):
            self.caption.sync()
            for x,y,g in self.edges:
                g.setVisible(not w.isMaximized() and not w.isFullScreen())
                g.setGeometry((0,5,w.width()-5)[x],(0,5,w.height()-5)[y],
                              w.width()-10 if x==1 else 5,w.height()-10 if y==1 else 5)
                g.raise_()
        return False


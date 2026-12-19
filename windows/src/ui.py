from zen import *

def label(t,role=''):
    w=QLabel(str(t))
    w.setTextFormat(Qt.PlainText)
    w.setObjectName(role)
    w.setWordWrap(True)
    w.setTextInteractionFlags(Qt.TextSelectableByMouse)
    return w

def han(t,size):
    w=label(t)
    w.setStyleSheet(chinese(size))
    return w

def btn(t,fn,role=''):
    b=QPushButton(t)
    b.setObjectName(role)
    b.setCursor(Qt.PointingHandCursor)
    b.clicked.connect(lambda checked=False:fn())
    return b

class Select(QComboBox):
    def paintEvent(self,event):
        super().paintEvent(event)
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(QColor(C.sub),1.6,Qt.SolidLine,Qt.RoundCap,Qt.RoundJoin))
        p.translate(self.width()-17,self.height()/2)
        p.drawPolyline(QPolygonF([QPointF(-4,-2),QPointF(0,2),QPointF(4,-2)]))
        p.end()

class Switch(QCheckBox):
    def paintEvent(self,event):
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(C.jade if self.isChecked() else C.faint))
        mid=self.height()//2
        p.drawRoundedRect(2,mid-11,38,22,11,11)
        p.setBrush(QColor(C.on))
        p.drawEllipse(QPointF(29 if self.isChecked() else 13,mid),8,8)
        p.setPen(QColor(C.ink))
        p.drawText(self.rect().adjusted(52,0,0,0),Qt.AlignLeft|Qt.AlignVCenter,self.text())
        if self.hasFocus():
            p.setPen(QPen(QColor(C.jade),1))
            p.setBrush(Qt.NoBrush)
            p.drawRoundedRect(self.rect().adjusted(1,1,-1,-1),8,8)
        p.end()
    def hitButton(self,pos):return self.rect().contains(pos)
    def sizeHint(self):return super().sizeHint()+QSize(40,4)

class ReadingRows(QStyledItemDelegate):
    """Chinese line, reading and translation. Reflow when the viewport changes."""
    def parts(self,index):
        zh,pin,ru=index.data(Qt.UserRole+2)
        return [(zh,22,C.ink),(pin,14,C.jade),(ru,14,C.sub)]
    def layout_text(self,index,width,painter=None):
        y=12
        for text,size,color in self.parts(index):
            if not text:continue
            font=QFont('Noto Sans SC' if size==22 else 'Segoe UI')
            font.setPixelSize(size)
            rect=QRect(16,y,max(30,width-36),10000)
            flags=Qt.TextWordWrap|Qt.TextWrapAnywhere
            rect.setHeight(QFontMetrics(font).boundingRect(rect,flags,text).height()+3)
            if painter:
                painter.setPen(QColor(color))
                painter.setFont(font)
                painter.drawText(rect,flags,text)
            y+=rect.height()+4
        return y+8
    def sizeHint(self,option,index):
        return QSize(1,self.layout_text(index,self.parent().viewport().width()))
    def paint(self,p,opt,index):
        p.save()
        p.setClipRect(opt.rect)
        p.fillRect(opt.rect,QColor(C.active if opt.state & QStyle.State_Selected else C.soft if opt.state & QStyle.State_MouseOver else C.paper))
        p.setPen(QColor(C.edge))
        p.drawLine(opt.rect.bottomLeft(),opt.rect.bottomRight())
        p.translate(opt.rect.topLeft())
        self.layout_text(index,opt.rect.width(),p)
        p.restore()

class LessonRows(QStyledItemDelegate):
    def sizeHint(self,opt,index):return QSize(1,66)
    def paint(self,p,opt,index):
        p.save()
        r=opt.rect
        p.fillRect(r,QColor(C.active if opt.state & QStyle.State_Selected else C.soft if opt.state & QStyle.State_MouseOver else C.paper))
        p.setPen(QColor(C.edge))
        p.drawLine(r.bottomLeft(),r.bottomRight())
        mark,x,pin,ru=index.data(Qt.UserRole)
        w=r.width()
        narrow=w<530
        a=min(224,max(118,w//4))
        b=min(186,w//4) if pin and not narrow else 0
        chunks=[(mark,12,25,16,C.jade),(x,38,a-42,23,C.ink),(pin,a,b,15,C.jade),(ru,a+b,w-a-b-10,14,C.ink)]
        for t,left,width,size,color in chunks:
            if width<1:continue
            f=QFont(opt.font)
            f.setPixelSize(size)
            p.setFont(f)
            p.setPen(QColor(color))
            p.drawText(QRect(r.left()+left,r.top(),width,r.height()),Qt.AlignVCenter,p.fontMetrics().elidedText(t,Qt.ElideRight,width))
        p.restore()

def combo(items):
    w=Select()
    w.setView(QListView())
    w.addItems(items)
    return w

def group(*items,row=False,card=False):
    w=QFrame()
    if card:w.setObjectName('box')
    layout=(QHBoxLayout if row else QVBoxLayout)(w)
    m=20 if card else 0
    layout.setContentsMargins(m,m,m,m)
    layout.setSpacing(12)
    for it in items:
        if it is None:layout.addStretch()
        else:layout.addWidget(it)
    return w

class AdaptiveRow(QFrame):
    def __init__(self,items):
        super().__init__()
        self.row=QBoxLayout(QBoxLayout.LeftToRight,self)
        self.row.setSpacing(12)
        self.row.setContentsMargins(0,0,0,0)
        self.row.setSizeConstraint(QLayout.SetNoConstraint)
        for w in items:
            if w is None:self.row.addStretch()
            else:self.row.addWidget(w)
        self.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Preferred)
    def minimumSizeHint(self):
        hint=self.row.minimumSize()
        return QSize(0,hint.height())
    def resizeEvent(self,event):
        super().resizeEvent(event)
        widgets=[self.row.itemAt(i).widget() for i in range(self.row.count())]
        widgets=[w for w in widgets if w is not None and not w.isHidden()]
        need=sum(max(w.minimumWidth(),w.minimumSizeHint().width()) for w in widgets)+12*(len(widgets)-1)
        self.row.setDirection(QBoxLayout.TopToBottom if need>self.width()+2 else QBoxLayout.LeftToRight)
def line(*items):return AdaptiveRow(items)
def box(*items):return group(*items,card=True)

def clear(layout):
    while layout.count():
        w=layout.takeAt(0).widget()
        if w:w.hide();w.deleteLater()

class Trend(QWidget):
    def __init__(self,nums):
        super().__init__()
        self.nums=nums
        self.setMinimumHeight(115)
    def paintEvent(self,event):
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        dx=self.width()/len(self.nums)
        for i,v in enumerate(self.nums):
            h=5+v*80/max(1,max(self.nums))
            p.setBrush(QColor(C.jade if v else C.guide))
            p.setPen(Qt.NoPen)
            p.drawRoundedRect(QRectF(dx*(i+.22),109-h,dx*.56,h),4,4)
            if v:
                p.setPen(QColor(C.sub))
                p.drawText(QRectF(i*dx,85-h,dx,23),Qt.AlignCenter,str(v))


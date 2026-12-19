from glass import *
from store import day

class TilePainter(QStyledItemDelegate):
    def __init__(self,parent,hidepin):
        super().__init__(parent)
        self.hidepin=hidepin
    def sizeHint(self,option,index):
        return self.parent().gridSize()
    def paint(self,p,opt,index):
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        r=opt.rect.adjusted(5,5,-5,-5)
        p.setClipRect(r)
        p.translate(r.topLeft())
        w,h=r.width(),r.height()
        model=index.model()
        a=model.rows[index.row()]
        s=model.store.stat(a)
        tone=C.active if opt.state & QStyle.State_Selected else C.soft if opt.state & QStyle.State_MouseOver else C.paper
        shape(p,0,0,w,h,19,tone)
        if opt.state & QStyle.State_HasFocus:
            p.setBrush(Qt.NoBrush)
            p.setPen(QPen(QColor(C.jade),1))
            p.drawRoundedRect(QRectF(1,1,w-2,h-2),19,19)
        if a['k']=='g':
            text_at(p,16,12,a['r'],16,True,width=w-32)
            text_at(p,16,42,a['x'],21,False,C.jade,w-32,han=True)
            if a.get('info'):text_at(p,16,79,a['info'][1],14,False,C.sub,w-32)
            if a['ex']:text_at(p,16,107,a['ex'][0][0],17,False,C.ink,w-32,han=True)
        else:
            text_at(p,w/2,10,a['x'],48 if len(a['x'])==1 else 30,False,C.ink,w-18,True,True)
            if not self.hidepin:text_at(p,w/2,79,a['p'],14,False,C.jade,w-16,True)
            text_at(p,w/2,104,a['r'],13,False,C.sub,w-16,True)
            if s.get('run'):text_at(p,10,6,'✓',13,True,C.jade)
        if s.get('fav'):text_at(p,w-24,7,'★',15,True,C.gold)
        p.restore()

class Tiles(QListView):
    def __init__(self,table,hidepin,kind):
        super().__init__()
        self.kind=kind
        self.setObjectName('tiles')
        self.viewport().setAutoFillBackground(False)
        self.setViewMode(QListView.IconMode)
        self.setMovement(QListView.Static)
        self.setResizeMode(QListView.Adjust)
        self.setSelectionMode(QAbstractItemView.SingleSelection)
        self.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.setModel(table.model())
        self.setSelectionModel(table.selectionModel())
        self.setItemDelegate(TilePainter(self,hidepin))
        self.setUniformItemSizes(True)
        self.setMouseTracking(True)
        self.setGridSize(QSize(148,148))
        self.setMinimumHeight(232)
    def resizeEvent(self,event):
        super().resizeEvent(event)
        w=max(100,self.viewport().width()-10)
        unit={'h':134,'w':171,'g':263}.get(self.kind,176)
        self.setGridSize(QSize(w//max(1,w//unit),158 if self.kind=='g' else 148))


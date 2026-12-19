from ui import *
from math import dist

FRAMES=17

def sample(s):
    out=[s[0]]
    total=sum(dist(a,b) for a,b in zip(s,s[1:]))
    for i in range(1,16):
        left=total*i/16
        for a,b in zip(s,s[1:]):
            d=dist(a,b)
            if d and left<=d:
                out.append(tuple(x+(y-x)*left/d for x,y in zip(a,b)))
                break
            left-=d
        else:out.append(s[-1])
    return out+[s[-1]]

def match(stroke,ref):
    a,b=sample(stroke),sample(ref)
    error=sum(dist(x,y) for x,y in zip(a,b))/len(a)
    direction=dist((a[-1][0]-a[0][0],a[-1][1]-a[0][1]),(b[-1][0]-b[0][0],b[-1][1]-b[0][1]))
    return max(0,round(100-error*.46-direction*.18))

class Pad(QWidget):
    preview=False
    def __init__(self,paths):
        super().__init__()
        self.setFixedSize(390,390)
        self.ref=[[(x,900-y) for x,y in s] for s in paths]
        self.guide=True
        self.timer=QTimer(self)
        self.timer.timeout.connect(self.step)
        self.reset()

    def reset(self):
        self.timer.stop()
        self.strokes=[]
        self.compare=False
        self.down=False
        self.update()

    def play(self):
        self.frame=0
        self.timer.start(32)

    def step(self):
        self.frame+=1
        if self.frame>len(self.ref)*FRAMES+15:self.timer.stop()
        self.update()

    def paintEvent(self,e):
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.scale(self.width()/1024,self.height()/1024)
        p.fillRect(0,0,1024,1024,QColor(C.paper))
        p.setPen(QPen(QColor(C.grid),2,Qt.DashLine))
        for pts in [(0,512,1024,512),(512,0,512,1024),(0,0,1024,1024),(0,1024,1024,0)]:p.drawLine(*pts)
        def draw(s,color,width):
            p.setPen(QPen(QColor(color),width,Qt.SolidLine,Qt.RoundCap,Qt.RoundJoin))
            p.drawPolyline(QPolygonF([QPointF(*pt) for pt in s]))
        for i,s in enumerate(self.ref):
            if self.guide or self.compare:draw(s,C.guide,59)
            if self.preview or self.timer.isActive():draw(sample(s)[:max(0,self.frame-i*FRAMES)],C.jade,48)
            elif self.compare:draw(s,C.good,14)
            elif self.guide and i==len(self.strokes):
                p.setPen(QPen(QColor(C.warn),35,Qt.SolidLine,Qt.RoundCap))
                p.drawPoint(QPointF(*s[0]))
        if not self.timer.isActive():
            for i,s in enumerate(self.strokes):
                bad=self.compare and (i>=len(self.ref) or match(s,self.ref[i])<60)
                draw(s,C.bad if bad else C.ink,25 if self.compare else 38)
    def point(self,e):
        a=e.position()*1024/self.width()
        return a.x(),a.y()
    def mousePressEvent(self,e):
        if not self.compare and not self.timer.isActive():
            self.strokes.append([self.point(e)])
            self.down=True
    def mouseMoveEvent(self,e):
        if self.down:
            self.strokes[-1].append(self.point(e))
            self.update()
    def mouseReleaseEvent(self,e):
        if self.down:self.mouseMoveEvent(e)
        self.down=False

class Writing(QDialog):
    def __init__(self,parent,a):
        super().__init__(parent)
        self.setWindowTitle('Прописи')
        pad=Pad(a['paths'])
        guide=Switch('Образец и начало следующей черты')
        guide.setChecked(True)
        def toggle(v):
            pad.guide=v
            pad.update()
        guide.toggled.connect(toggle)
        result=label('Пишите с оранжевой точки. Каждая черта — отдельное движение.')
        check=btn('Проверить',lambda:score(),'main')
        def score():
            if not pad.strokes:return
            pad.timer.stop()
            pad.compare=True
            pad.update()
            scores=[match(s,r) for s,r in zip(pad.strokes,pad.ref)]
            value=round(sum(scores)/max(len(pad.strokes),len(pad.ref)))
            wrong=[str(i+1) for i,v in enumerate(scores) if v<60]
            ok=len(pad.ref)==len(pad.strokes) and not wrong and value>=65
            result.setText(f'{value} из 100   •   Черт {len(pad.strokes)} из {len(pad.ref)}\n'+('Верно!' if ok else 'Проверьте форму, направление и порядок. '+', '.join(wrong)))
            parent.store.grade(a,5 if ok and value>=85 else 4 if ok else 1,'Прописи')
            if hasattr(parent,'sync_summary'):parent.sync_summary()
            check.setEnabled(False)
        def reset():
            pad.reset()
            check.setEnabled(True)
            result.setText('Попробуйте ещё раз.')
        def undo():
            if pad.strokes and not pad.compare:pad.strokes.pop();pad.update()
        layout=QVBoxLayout(self)
        layout.addWidget(line(han(a['x'],58),label(str(len(pad.ref))+' черт'),None,btn('▶  По чертам',pad.play)))
        layout.addWidget(pad,0,Qt.AlignCenter)
        layout.addWidget(guide)
        layout.addWidget(result)
        layout.addWidget(line(btn('Отменить черту',undo),btn('Заново',reset),check))


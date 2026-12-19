from ui import *
from writing import Writing

def show_rule(parent, entry):
    window=QDialog(parent)
    window.setWindowTitle('Грамматика · '+entry['x'])
    window.resize(min(640,parent.width()-48),min(560,parent.height()-48))
    layout=QVBoxLayout(window)
    scroll=QScrollArea()
    scroll.setWidgetResizable(True)
    info=entry.get('info') or []
    content=box(han(entry['x'],26),label(info[2] if len(info)>2 else entry['r'],'sub'))
    if len(info)>1:
        content.layout().addWidget(label('Как строится фраза','muted'))
        content.layout().addWidget(label(info[1],'pin'))
    for z,p,r in entry['ex']:
        content.layout().addWidget(group(han(z,23),label(p,'pin'),label(r)))
    if len(info)>3 and not info[3].startswith('Правильно:'):
        content.layout().addWidget(label(info[3]))
    content.layout().addStretch()
    scroll.setWidget(content)
    layout.addWidget(scroll)
    layout.addWidget(btn('Вернуться к заданию  →',window.accept,'main'))
    window.exec()

def writing_button(parent,word,chars):
    letters=[x for x in dict.fromkeys(word) if x in chars and chars[x].get('paths')]
    def choose():
        choice=letters[0]
        if len(letters)>1:
            dialog=QDialog(parent)
            dialog.setWindowTitle('Прописи')
            grid=QGridLayout(dialog)
            grid.addWidget(label('Какой знак написать?','sub'),0,0,1,4)
            for i,x in enumerate(letters):
                key=btn(x,lambda i=i:dialog.done(i+1))
                key.setStyleSheet(chinese(25))
                key.setMinimumSize(66,60)
                grid.addWidget(key,i//4+1,i%4)
            k=dialog.exec()
            if not k:return
            choice=letters[k-1]
        Writing(parent,chars[choice]).exec()
    return btn('Прописи',choose) if letters else None

def reading(parent,entry,t):
    return entry.get('pins',{}).get(t) or ' '.join(parent.store.phonetics.get(c,c) for c in t)

class SentencePieces(QFrame):
    def __init__(self,parent,entry,options):
        super().__init__()
        self.options=options
        self.order=[]
        self.keys=[]
        wrap=QVBoxLayout(self)
        wrap.setContentsMargins(0,0,0,0)
        wrap.addWidget(label('Ваш ответ','sub'))
        self.answer=QGridLayout()
        wrap.addLayout(self.answer)
        self.tip=label('Выберите слова ниже. Нажмите на слово в ответе, чтобы вернуть его.','muted')
        wrap.addWidget(self.tip)
        self.bank=QGridLayout()
        wrap.addLayout(self.bank)
        for i,t in enumerate(options):
            key=btn('',lambda i=i:self.move_piece(i))
            key.setAccessibleName(t)
            layout=QVBoxLayout(key)
            layout.setContentsMargins(8,4,8,4)
            layout.setSpacing(2)
            for part in [han(t,21),label(reading(parent,entry,t),'pin')]:
                part.setAlignment(Qt.AlignCenter)
                part.setAttribute(Qt.WA_TransparentForMouseEvents)
                part.setWordWrap(False)
                layout.addWidget(part)
            key.setObjectName('piece')
            key.setStyleSheet('QPushButton#piece {min-height:74px; max-height:74px; padding:0;}')
            key.setMinimumWidth(max(72,layout.minimumSize().width()))
            self.keys.append(key)
        self.redraw()
    def value(self):
        return ''.join(self.options[i] for i in self.order)
    def move_piece(self,i):
        if i in self.order:self.order.remove(i)
        else:self.order.append(i)
        self.redraw()
    def resizeEvent(self,event):
        super().resizeEvent(event)
        self.redraw()
    def redraw(self):
        columns=max(1,min(6,self.width()//(max(k.minimumWidth() for k in self.keys)+12)))
        self.tip.setVisible(not self.order)
        for grid in (self.bank,self.answer):
            while grid.count():grid.takeAt(0)
        for grid,seq in [(self.answer,self.order),(self.bank,[i for i in range(len(self.keys)) if i not in self.order])]:
            for n,i in enumerate(seq):
                grid.addWidget(self.keys[i],n//columns,n%columns)



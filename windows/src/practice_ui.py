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
    complete=Signal(bool)

    def __init__(self,parent,entry,options):
        super().__init__()
        self.options=options
        self.order=[]
        self.keys=[]
        wrap=QVBoxLayout(self)
        wrap.setContentsMargins(0,0,0,0)
        wrap.setSpacing(12)
        response=QFrame()
        response.setObjectName('response')
        response.setStyleSheet(f'QFrame#response {{ background:{C.soft}; border:1px solid {C.active}; border-radius:16px; }}')
        area=QVBoxLayout(response)
        area.setContentsMargins(16,12,16,14)
        area.setSpacing(10)
        self.count=label('','pin')
        self.clear_button=btn('Очистить',self.clear_answer,'ghost')
        area.addWidget(line(label('Ваш ответ','sub'),self.count,None,self.clear_button))
        self.tip=label('Выберите слова снизу по порядку.','muted')
        self.tip.setMinimumHeight(34)
        self.tip.setAlignment(Qt.AlignCenter)
        area.addWidget(self.tip)
        self.answer=QVBoxLayout()
        area.addLayout(self.answer)
        wrap.addWidget(response)
        self.bank_title=label('Слова для выбора','sub')
        self.bank_title.setAlignment(Qt.AlignCenter)
        wrap.addWidget(self.bank_title)
        self.bank=QVBoxLayout()
        wrap.addLayout(self.bank)
        for grid in (self.answer,self.bank):
            grid.setAlignment(Qt.AlignTop)
            grid.setSpacing(10)
        for i,t in enumerate(options):
            key=btn('',lambda i=i:self.move_piece(i))
            key.setAccessibleName(t)
            layout=QVBoxLayout(key)
            layout.setContentsMargins(10,4,10,4)
            layout.setSpacing(1)
            for part in [han(t,21),label(reading(parent,entry,t),'pin')]:
                part.setAlignment(Qt.AlignCenter)
                part.setAttribute(Qt.WA_TransparentForMouseEvents)
                part.setWordWrap(False)
                layout.addWidget(part)
            key.setObjectName('piece')
            key.setFixedSize(max(78,layout.minimumSize().width()+8),68)
            self.keys.append(key)
        self.redraw()

    def value(self):
        return ''.join(self.options[i] for i in self.order)

    def clear_answer(self):
        self.order.clear()
        self.redraw()

    def move_piece(self,i):
        if i in self.order:self.order.remove(i)
        else:self.order.append(i)
        self.redraw()
        self.keys[i].setFocus()

    def resizeEvent(self,event):
        super().resizeEvent(event)
        self.redraw()

    def redraw(self):
        self.tip.setVisible(not self.order)
        self.count.setText(f'{len(self.order)} из {len(self.keys)}')
        self.clear_button.setEnabled(bool(self.order))
        finished=len(self.order)==len(self.keys)
        self.complete.emit(finished)
        self.bank_title.setText('Все слова выбраны' if finished else 'Слова для выбора')
        remaining=[i for i in range(len(self.keys)) if i not in self.order]
        for grid in (self.bank,self.answer):
            while grid.count():
                old=grid.takeAt(0).layout()
                while old.count():old.takeAt(0)
                old.deleteLater()
        for grid,seq in [(self.answer,self.order),(self.bank,remaining)]:
            placed=grid is self.answer
            available=self.width()-(34 if placed else 0)
            used=0
            for i in seq:
                key=self.keys[i]
                if key.property('placed')!=placed:
                    key.setProperty('placed',placed)
                    key.setToolTip('Вернуть в набор' if placed else 'Добавить в ответ')
                    border=C.jade if placed else C.guide
                    key.setStyleSheet(f"""
                        QPushButton#piece {{background:{C.paper}; border:1px solid {border}; border-radius:12px; padding:0; min-height:66px; max-height:66px;}}
                        QPushButton#piece:hover {{background:{C.active}; border-color:{C.jade};}}
                        QPushButton#piece:focus {{border:2px solid {C.jade};}}
                    """)
                if not used or used+key.width()>available:
                    row=QHBoxLayout()
                    row.setSpacing(10)
                    row.setAlignment(Qt.AlignHCenter)
                    grid.addLayout(row)
                    used=0
                row.addWidget(key)
                used+=key.width()+row.spacing()
                key.show()

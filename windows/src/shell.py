from glass import *
from store import day

class Navigation:
    def sidebar(self,entries):
        self.rail=group()
        self.rail.setObjectName('rail')
        layout=self.rail.layout()
        layout.setContentsMargins(12,16,12,16)
        layout.setSpacing(2)
        self.seal=btn('汉',self.toggle_rail,'ghost')
        self.seal.setFixedSize(40,40)
        self.seal.setObjectName('seal')
        self.seal.setToolTip('Свернуть или развернуть меню')
        self.brand=label('Chinese\nMaster','brand')
        self.brand.setWordWrap(False)
        self.brand.setSizePolicy(QSizePolicy.Ignored,QSizePolicy.Preferred)
        self.fold=btn('',self.toggle_rail,'ghost')
        self.fold.setToolTip('Свернуть меню')
        self.fold.setFixedWidth(32)
        self.fold.setStyleSheet("padding:0")
        layout.addWidget(group(self.seal,self.brand,self.fold,row=True))
        layout.addSpacing(12)
        self.progress_card=ProgressCard(self)
        layout.addWidget(self.progress_card)
        layout.addSpacing(8)
        self.captions=[]
        self.icons={}
        names='home book layers chat cards search clock sliders'.split()
        for i,(text,fn) in enumerate(entries):
            group_name={0:'ОБУЧЕНИЕ',4:'ПРАКТИКА',6:'ЛИЧНОЕ ПРОСТРАНСТВО'}.get(i)
            if group_name and i>0:
                cap=QFrame()
                cap.setFixedHeight(5)
                self.captions.append(cap)
                layout.addWidget(cap)
            b=btn(text,fn,'nav')
            b.setIconSize(QSize(20,20))
            b.setAccessibleName(text)
            b.setToolTip(text)
            b.setCheckable(True)
            self.nav[text]=b
            self.icons[text]=names[i]
            layout.addWidget(b)
        layout.addStretch()
        self.drawer=QScrollArea()
        self.drawer.setObjectName('rail')
        self.drawer.setWidgetResizable(True)
        self.drawer.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.drawer.setWidget(self.rail)
        self.small=None
        self.compact=self.store.pref.get('compact')=='1'
        self.adjust_rail()
        return self.drawer

    def toggle_rail(self):
        if self.width()<1080:
            self.level.showPopup()
            return
        self.compact=not self.compact
        self.store.option('compact',int(self.compact))
        self.adjust_rail()

    def adjust_rail(self):
        small=self.compact or self.width()<1080
        if self.small==small:return
        self.small=small
        if hasattr(self,'counter'):self.counter.setVisible(not small and self.counter.text()!='0')
        self.drawer.setFixedWidth(88 if small else 236)
        self.progress_card.setVisible(not small)
        if small:
            self.rail.layout().insertWidget(1,self.level)
            self.level.show()
        elif self.level.parent() is not self.progress_card:
            self.rail.layout().removeWidget(self.level)
            self.level.setParent(self.progress_card)
            self.level.setGeometry(86,16,self.progress_card.width()-94,32)
            self.level.show()
        for w in [self.brand,self.fold,*self.captions]:w.setVisible(not small)
        self.level.setObjectName('mini' if small else 'inlineLevel')
        self.level.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.level.setMinimumContentsLength(1)
        self.level.setSizePolicy(QSizePolicy.Ignored,QSizePolicy.Fixed)
        for i in range(9):
            self.level.setItemText(i,str(i+1) if small else 'HSK  '+str(i+1)+('   ·   7–9' if i>=6 else ''))
        self.level.setToolTip('Уровень HSK')
        self.level.setStyleSheet('QComboBox#mini {padding:0 2px} QComboBox#mini::drop-down {width:18px} QComboBox#inlineLevel {background:transparent;border:none;padding:0;font-size:19px;font-weight:700;min-height:30px}')
        for name,b in self.nav.items():
            b.setText('' if small else '  '+name)
            b.setProperty('small',small)
            b.style().unpolish(b)
            b.style().polish(b)
        self.seal.setToolTip('Уровень HSK' if self.width()<1080 else 'Свернуть или развернуть меню')

    def sync_summary(self):
        items=[a for a in self.store.level() if a['k']!='h']
        done=[a for a in items if self.store.stat(a).get('run')]
        self.activity=dict(self.store.db.execute('select substr(dt,1,10),count(*) from events group by 1'))
        streak=0
        start=0 if day() in self.activity else 1
        while day(-start-streak) in self.activity:streak+=1
        self.summary=(len(done)/max(1,len(items)),sum(a['k']=='w' for a in done),sum(a['k']=='g' for a in done),streak)
        self.progress_card.update()
        n=sum(a['k']=='w' and self.store.stat(a).get('due','9999')<=day() for a in items)
        b=self.nav['Карточки']
        if not hasattr(self,'counter'):
            self.counter=label('','badge')
            self.counter.setAttribute(Qt.WA_TransparentForMouseEvents)
            line=QHBoxLayout(b)
            line.setContentsMargins(0,0,6,0)
            line.addStretch()
            line.addWidget(self.counter)
        self.counter.setText(str(n))
        self.counter.setStyleSheet(f'background:{C.mint};padding:4px 6px;border-radius:8px;font-size:11px')
        self.counter.setVisible(bool(n) and not self.small)
        b.setToolTip('Карточки к повторению   ·   '+str(n))

    def paint_nav(self):
        self.fold.setIcon(icon('menu'))
        for name,b in self.nav.items():
            b.setIcon(icon(self.icons[name],C.jade if b.isChecked() else C.sub))

    def resizeEvent(self,event):
        super().resizeEvent(event)
        if hasattr(self,'compact'):self.adjust_rail()

    def toast(self,message):
        note=label(message,'toast')
        note.setParent(self)
        note.adjustSize()
        note.move((self.width()-note.width())//2,self.height()-note.height()-28)
        note.show()
        fade(note)
        QTimer.singleShot(1900,note.deleteLater)


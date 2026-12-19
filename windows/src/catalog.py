from ui import *
from practice_ui import writing_button
from penmanship import AutoWriting,character_map
from tiles import Tiles
from store import KINDS,norm,day
from practice import shuffle
from writing import Writing

def status(state):
    if not state.get('last'):return 'Новое'
    if state.get('due','9999')<=day():return 'Повторить'
    return 'Изучено' if state.get('run',0)>=3 else 'Изучается'

class Records(QAbstractTableModel):
    def __init__(self,store,kind,parent):
        super().__init__(parent)
        self.store=store
        self.rows=[]
        self.names=[{'':'Слово','w':'Слово','h':'Знак','g':'Конструкция'}.get(kind,'Запись'),'Пиньинь','Тема' if kind=='g' else 'Перевод','Статус','']
    def rowCount(self,parent=QModelIndex()):return len(self.rows)
    def columnCount(self,parent=QModelIndex()):return len(self.names)
    def headerData(self,i,orientation,role):
        if role==Qt.DisplayRole and orientation==Qt.Horizontal:return self.names[i]
    def data(self,index,role=Qt.DisplayRole):
        if not index.isValid() or index.row()>=len(self.rows):return
        a=self.rows[index.row()]
        s=self.store.stat(a)
        col=index.column()
        if role in (Qt.DisplayRole,Qt.ToolTipRole):
            return [a['x'],a['p'],a['r'] or a.get('cat',''),status(s),('Убрать из избранного' if s.get('fav') else 'В избранное') if role==Qt.ToolTipRole else ('★' if s.get('fav') else '☆')][col]
    def reset_rows(self,rows):
        self.beginResetModel()
        self.rows=rows
        self.endResetModel()

class DataTable(QTableView):
    def on_hover(self,index):
        self.hover_row=index.row()
        self.viewport().update()
    def leaveEvent(self,event):
        self.hover_row=-1
        self.viewport().update()
        super().leaveEvent(event)

class RowPainter(QStyledItemDelegate):
    def paint(self,p,opt,index):
        p.save()
        rect=opt.rect
        col=index.column()
        text=index.data() or ''
        selected=opt.state & QStyle.State_Selected
        bg=C.active if selected else C.soft if self.parent().hover_row==index.row() else C.paper
        p.fillRect(rect,QColor(bg))
        p.setPen(QColor(C.edge))
        p.drawLine(rect.bottomLeft(),rect.bottomRight())
        f=QFont(opt.font)
        f.setPixelSize([25 if len(text)<6 else 18,15,14,12,22][col])
        if col==0:f.setFamily('Noto Sans SC')
        if col==3:f.setWeight(QFont.Medium)
        p.setFont(f)
        r=rect.adjusted(12,0,-8,0)
        color=C.sub if col==1 else C.ink
        align=Qt.AlignLeft|Qt.AlignVCenter
        if col==3:
            color={'Новое':C.sub,'Повторить':C.error,'Изучено':C.success}.get(text,C.jade)
            fill=C.bg if text in ('Новое','Повторить') else C.soft
            p.setBrush(QColor(fill))
            p.setPen(Qt.NoPen)
            r=QRect(r.left(),r.center().y()-13,min(r.width(),p.fontMetrics().horizontalAdvance(text)+20),26)
            p.drawRoundedRect(r,9,9)
            align=Qt.AlignCenter
        if col==4:
            color=C.gold if text=='★' else C.faint
            align=Qt.AlignCenter
            r=rect
        p.setPen(QColor(color))
        p.drawText(r,align,p.fontMetrics().elidedText(text.replace('\n',' '),Qt.ElideRight,r.width()))
        p.restore()

class CatalogLayout(QFrame):
    def __init__(self,view,panel,hidepin):
        super().__init__()
        self.view=view
        self.panel=panel
        self.hidepin=hidepin
        self.stack=QBoxLayout(QBoxLayout.LeftToRight,self)
        self.stack.setContentsMargins(0,0,0,0)
        self.stack.setSpacing(16)
        self.pages=QStackedWidget()
        self.pages.addWidget(view)
        self.stack.addWidget(self.pages,1)
        self.stack.addWidget(panel)
        self.setMinimumWidth(0)
    def resizeEvent(self,event):
        super().resizeEvent(event)
        wide=self.width()>=850
        self.stack.setDirection(QBoxLayout.LeftToRight if wide else QBoxLayout.TopToBottom)
        self.panel.setMinimumWidth(0)
        self.panel.setMaximumWidth(16777215)
        self.panel.setMinimumHeight(0)
        self.panel.setMaximumHeight(16777215)
        if wide:self.panel.setFixedWidth(min(340,max(305,self.width()//3)))
        else:self.panel.setFixedHeight(292)
        self.view.setMinimumHeight(250 if wide else 230)
        self.stack.invalidate()
        self.stack.activate()
        w=self.width()-(self.panel.width()+16 if wide else 0)
        self.view.setColumnHidden(1,self.hidepin or w<484)
        self.view.setColumnHidden(3,w<565)
        self.view.setColumnWidth(0,max(96,min(170,w//5)))
        self.view.setColumnWidth(1,max(110,min(172,w//5)))

class Catalog:
    def library(self,k='',query='',mode=0,position=0,order=0,stage=0):
        self.page(KINDS.get(k,'Словарь'))
        store=self.store
        items=store.level(k) if k else [a for a in store.catalog.values() if a['k']=='w']
        stat=store.stat
        level='HSK '+str(self.level.currentIndex()+1) if k else 'Все уровни'
        header=label(level+'   ·   Всего записей   '+str(len(items)),'muted')
        practice=btn('Практика по выборке',lambda:train(),'main')
        header.setWordWrap(False)
        actions=[]
        if k in ('w','g') and self.level.currentIndex()<4:
            actions.append(btn('Уроки учебника',lambda:self.lesson(k)))
        self.add(line(header,None,*actions,practice))
        search=search_input(query)
        if not k:search.setPlaceholderText('Китайский ⇄ русский   ·   Слово или пиньинь')
        names=sorted({s.get('list') for s in store.state.values() if s.get('list')})
        filt=combo(['Все','Избранное','С заметками','Новые','Изученные','С примерами','С уроком','Обязательное письмо']+names)
        filt.setCurrentIndex(mode if mode<filt.count() else 0)
        sort=combo(['По программе','По пиньиню','По переводу','Сначала ошибки'])
        sort.setCurrentIndex(order)
        state=combo(['Все статусы','Новое','Изучается','Повторить','Изучено'])
        state.setCurrentIndex(stage)
        for w,title in [(sort,'Сортировка'),(state,'Статус'),(filt,'Фильтр')]:
            w.setAccessibleName(title)
            w.setToolTip(title)
            w.setMinimumContentsLength(9)
            w.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.add(line(search,filt,state,sort))
        view=DataTable()
        model=Records(store,k,view)
        view.setModel(model)
        view.setItemDelegate(RowPainter(view))
        view.setSelectionBehavior(QAbstractItemView.SelectRows)
        view.setSelectionMode(QAbstractItemView.SingleSelection)
        view.setEditTriggers(QAbstractItemView.NoEditTriggers)
        view.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        view.setMouseTracking(True)
        view.hover_row=-1
        view.entered.connect(view.on_hover)
        view.verticalHeader().hide()
        view.verticalHeader().setDefaultSectionSize(68)
        view.setShowGrid(False)
        h=view.horizontalHeader()
        h.setDefaultAlignment(Qt.AlignLeft|Qt.AlignVCenter)
        h.setSectionResizeMode(QHeaderView.Fixed)
        h.setSectionResizeMode(2,QHeaderView.Stretch)
        view.setColumnWidth(3,120)
        view.setColumnWidth(4,44)
        panel=QScrollArea()
        panel.setWidgetResizable(True)
        panel.setMinimumWidth(0)
        panel.setSizePolicy(QSizePolicy.Preferred,QSizePolicy.Expanding)
        layout=CatalogLayout(view,panel,self.hidepin)
        panel.viewport().setObjectName('viewport')
        panel.viewport().setAutoFillBackground(False)
        tiles=Tiles(view,self.hidepin,k)
        layout.pages.addWidget(tiles)
        self.add(layout,1)
        def switch_view():
            mode=1-layout.pages.currentIndex()
            store.option('tiles_'+k,mode)
            show_mode(mode)
        def show_mode(mode):
            layout.pages.setCurrentIndex(mode)
            toggle.setText('Список' if mode else 'Сетка')
            layout.pages.currentWidget().scrollTo(model.index(view.currentIndex().row(),0))
        toggle=btn('Сетка',switch_view)
        show_mode(int(store.pref.get('tiles_'+k,str(int(k in ('h','g'))))))
        count=label('','muted')
        open_button=btn('Открыть',lambda:open_item())
        self.add(line(count,None,toggle,open_button))
        chars=character_map(store)
        def current():
            i=view.currentIndex().row()
            return model.rows[i] if 0<=i<len(model.rows) else None
        def open_item(*_):
            if current():
                self.backargs=(k,search.text(),filt.currentIndex(),view.currentIndex().row(),sort.currentIndex(),state.currentIndex())
                self.detail(current(),True)
        def train():
            seq=model.rows
            if k=='g':self.begin(shuffle(seq),15,2,series=True)
            else:self.start_cards(shuffle(seq))
        def fill(*_,target=0):
            key=norm(search.text())
            ix=filt.currentIndex()
            rows=[]
            for a in items:
                if key and key not in a['search']:continue
                s=stat(a)
                if state.currentIndex() and state.currentText()!=status(s):continue
                match=[True,s.get('fav'),s.get('note'),not s.get('last'),s.get('run'),a['ex'],a.get('info'),a.get('write')]
                if match[ix] if ix<len(match) else s.get('list')==filt.currentText():rows.append(a)
            if key and not k and not sort.currentIndex():
                def rank(a):
                    values=[norm(a[x]) for x in ('x','p','r')]
                    return 0 if key in values else 1 if any(t.startswith(key) for t in values) else 2
                rows.sort(key=rank)
            if sort.currentIndex():
                rows.sort(key=[None,lambda a:norm(a['p']),lambda a:a['r'].lower(),lambda a:-stat(a).get('bad',0)][sort.currentIndex()])
            model.reset_rows(rows)
            count.setText('Найдено   '+str(len(rows)) if rows else 'Нет совпадений. Измените запрос или фильтр.')
            practice.setEnabled(bool(rows))
            open_button.setEnabled(bool(rows))
            view.hover_row=-1
            if rows:view.setCurrentIndex(model.index(min(target,len(rows)-1),0))
            else:
                old=panel.takeWidget()
                if old:old.hide();old.deleteLater()
                panel.setWidget(box(label('Ничего не найдено','sub'),btn('Сбросить фильтры',lambda:self.library(k))))
        def favorite(a):
            on=not stat(a).get('fav')
            with store.db:store.update(a,fav=on)
            if filt.currentIndex()==1:fill(target=view.currentIndex().row())
            else:
                view.viewport().update()
                tiles.viewport().update()
                render()
            self.toast('Добавлено в избранное' if on else 'Удалено из избранного')
        def learn(a,q):
            store.grade(a,q,'Изучение')
            self.sync_summary()
            idx=view.currentIndex().row()
            fill(target=idx+(0 if state.currentIndex() or filt.currentIndex()==3 else 1))
            self.toast('Следующее повторение   '+stat(a)['due'])
        def render(*_):
            a=current()
            if not a:return
            s=stat(a)
            star=btn('',lambda:favorite(a),'ghost')
            star.setIcon(icon('star',C.gold if s.get('fav') else C.sub))
            star.setToolTip('Убрать из избранного' if s.get('fav') else 'В избранное')
            info=box(line(label('HSK '+('7–9' if a['l']==7 else str(a['l'])),'badge'),None,label(status(s),'muted'),star))
            L=info.layout()
            L.setAlignment(Qt.AlignTop)
            if not k:L.setSpacing(6)
            add=L.addWidget
            text=han(a['x'],min(self.hanzi_size,84) if len(a['x'])<=4 else 29)
            text.setAlignment(Qt.AlignCenter)
            add(text)
            pin=label(a['p'],'pin')
            pin.setAlignment(Qt.AlignCenter)
            if self.hidepin and k:
                reveal=btn('Показать пиньинь',lambda:(pin.show(),reveal.hide()),'ghost')
                add(reveal)
                pin.hide()
            add(pin)
            if not k:
                gloss=label(a['r'],'sub')
                gloss.setAlignment(Qt.AlignCenter)
                add(gloss)

            if a['k']=='w':
                glyphs=[chars[x] for x in dict.fromkeys(a['x']) if x in chars]
                if glyphs:
                    add(AutoWriting(a['x'],chars))
            if a['k']!='g':
                sound=btn('Произнести',lambda:self.voice(a['x']),'ghost')
                sound.setIcon(icon('audio',C.jade))
                add(sound)
            if a.get('pos'):add(label(a['pos'],'muted'))
            if k:add(label(a['r'] or a.get('cat',''),'sub'))
            actions=[btn('Запомнил',lambda:learn(a,4),'main')]
            if a['k']=='w' and glyphs:actions.append(writing_button(self,a['x'],chars))
            actions.append(btn('Повторить позже',lambda:learn(a,1)))
            add(line(*actions))
            if a.get('info'):
                add(label(a['info'][1],'pin'))
                add(label(a['info'][2]))
            if a['ex']:add(label('Примеры','muted'))
            for zh,p,r in a['ex']:
                add(han(zh,21))
                if not self.hidepin:add(label(p,'pin'))
                if r:add(label(r))
            add(btn('Полная запись и заметки',open_item))
            old=panel.takeWidget()
            if old:old.hide();old.deleteLater()
            panel.setWidget(info)
            panel.verticalScrollBar().setValue(0)
        view.selectionModel().currentRowChanged.connect(render)
        view.activated.connect(open_item)
        tiles.activated.connect(open_item)
        view.clicked.connect(lambda index:favorite(current()) if index.column()==4 and current() else None)
        search.returnPressed.connect(open_item)
        search.textChanged.connect(fill)
        for w in (filt,sort,state):w.currentIndexChanged.connect(fill)
        fill(target=position)
        layout.pages.currentWidget().scrollTo(view.currentIndex())


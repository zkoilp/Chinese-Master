from ui import *
from practice_ui import writing_button
from penmanship import AutoWriting,character_map
from writing import Writing
from store import *
from practice import DIRS,TASKS,shuffle
import subprocess

class Library:
    def sentences(self):
        self.page('Предложения')
        search=search_input()
        search.setPlaceholderText('Поиск по тексту, пиньиню и переводу')
        translated=Switch('Только с переводом')
        translated.setChecked(True)
        self.add(line(search,translated))
        view=QListWidget()
        view.setMinimumHeight(400)
        view.setItemDelegate(ReadingRows(view))
        view.setResizeMode(QListView.Adjust)
        view.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        view.setLayoutMode(QListView.Batched)
        view.setBatchSize(100)
        self.add(view,1)
        records={}
        for a in sorted(self.store.level(),key=lambda z:z['k']!='g'):
            if a['k']=='h':continue
            for zh,p,r in a['ex']:
                if zh not in records or (not records[zh][2] and r):
                    records[zh]=(a,p,r,norm(zh+p+r))
        def fill():
            view.clear()
            key=norm(search.text())
            for zh,(a,p,r,index) in records.items():
                if key not in index or (translated.isChecked() and not r):continue
                it=QListWidgetItem(zh+('' if self.hidepin else '\n'+p)+('\n'+r if r else ''))
                it.setData(Qt.UserRole,a['id'])
                it.setData(Qt.UserRole+1,zh)
                it.setData(Qt.UserRole+2,(zh,'' if self.hidepin else p,r))
                view.addItem(it)
            view.setCurrentRow(0)
        search.textChanged.connect(fill)
        translated.toggled.connect(fill)
        fill()
        def open_entry(*_):
            if view.currentItem():self.detail(self.store.data[view.currentItem().data(Qt.UserRole)])
        view.itemActivated.connect(open_entry)
        self.add(line(btn('К материалу',open_entry),btn('▷  Произнести',lambda:self.voice(view.currentItem().data(Qt.UserRole+1)) if view.currentItem() else self.alert('Выберите предложение'))))

    def detail(self,a,back=False,lesson_items=None):
        unit='unit' in a and self.level.currentIndex()<4 and not back
        suffix='   /   Урок '+str(a['unit']+1) if unit else ''
        self.page(KINDS[a['k']]+'   /   HSK '+('7–9' if a['l']==7 else str(a['l']))+suffix)
        s=self.store.stat(a)
        def fav():
            with self.store.db:self.store.update(a,fav=not self.store.stat(a).get('fav'))
            star.setText('★ В избранном' if self.store.stat(a)['fav'] else '☆ В избранное')
        star=btn('★ В избранном' if s.get('fav') else '☆ В избранное',fav)
        self.add(line(btn('‹  К списку',lambda:self.course_lessons() if lesson_items else self.back_to_unit(a) if unit else self.library(*self.backargs) if back else self.library(a['k'])),None,label(a['id'],'muted'),star))
        def grade(q=4):
            self.store.grade(a,q,'Изучение')
            if lesson_items:
                pos=lesson_items.index(a)+1
                if pos==len(lesson_items):return self.course_lessons()
                return self.detail(lesson_items[pos],lesson_items=lesson_items)
            if back and self.backargs[0]=='':return self.library(*self.backargs)
            self.advance_unit(a) if unit else self.next_item(a)
        pin=btn('Показать пиньинь',lambda:pin.setText(a['p'])) if self.hidepin else label(a['p'],'pin')
        head=box(han(a['x'],self.hanzi_size if len(a['x'])<10 else 30),pin,label(a['r'] or a.get('cat',''),'sub'))
        h=head.layout()
        if a['k']=='w':
            chars=character_map(self.store)
            if back and not self.backargs[0]:pin.setText(a['p'])
            if any(x in chars for x in a['x']):h.addWidget(AutoWriting(a['x'],chars))
        if a['k']=='h':
            h.addWidget(label(f"Ключ   {a.get('rad','—')}     •     Черт   {len(a.get('paths',[]))}     •     Состав   {a.get('parts','—')}"))
            if a.get('origin'):h.addWidget(label(a['origin']))
            if a.get('write'):h.addWidget(label('Обязательное письмо с HSK '+str(a['write'])))
            if a.get('paths'):h.addWidget(btn('Прописи   ·   Порядок черт',lambda:Writing(self,a).exec(),'main'))
        if a['k']=='w':h.addWidget(label(a.get('pos') or 'Часть речи не указана в программе','muted'))
        if a['k']!='g':h.addWidget(btn('▷  Произнести',lambda:self.voice(a['x'])))
        self.add(head)
        if a.get('info'):
            if 'V' in a['info'][1] or any(c in a['info'][1] for c in 'ABXY'):
                self.add(label('V — глагол. A, B, X и Y обозначают части конструкции. Повтор буквы обозначает повтор элемента.','muted'))
            rule=box()
            self.add(rule)
            for title,t in zip(['Тема','Как строится фраза','Простыми словами','Проверьте себя'],a['info']):
                rule.layout().addWidget(label(title,'muted'))
                rule.layout().addWidget(label(t,'pin' if title=='Как строится фраза' else 'sub' if title=='Тема' else ''))
        elif a['k']=='g':self.add(label('Пункт программы HSK. Подробный урок пока не добавлен.','muted'))
        practice=btn('Карточка',lambda:self.start_cards([a])) if a['k']=='w' else btn('Закрепить правило',lambda:self.begin([a],1,2,series=True))
        self.add(line(btn('Запомнил  →',grade,'main'),practice,*([writing_button(self,a['x'],chars)] if a['k']=='w' else []),btn('Повторить позже',lambda:grade(1))))
        if a['k']=='h':
            words=[w for w in self.store.data.values() if w['k']=='w' and a['x'] in w['x'] and w['x']!=a['x']][:5]
            if words:self.add(label('В составе слов','sub'))
            for w in words:self.add(btn(w['x']+'    '+('' if self.hidepin else w['p'])+'    '+w['r'][:48],lambda w=w:self.detail(w)))
        if a.get('src') and a['ex']:
            source='Учебные примеры' if a['src']=='Урок' else 'Примеры из корпуса '+a['src']
            self.add(label(source+'    ·    Пиньинь предложений составлен автоматически','muted'))
        for x,p,r in a['ex']:
            self.add(box(han(x,23),label('' if self.hidepin else p,'pin'),label(r),btn('▷  Произнести',lambda x=x:self.voice(x))))
        if a.get('original'):
            original=QTextEdit()
            original.setReadOnly(True)
            original.setPlainText('\n'.join(a['original']))
            original.setMinimumHeight(190)
            original.setStyleSheet(chinese(19))
            original.hide()
            reveal=btn('Примеры из программы HSK на китайском',lambda:original.setVisible(original.isHidden()))
            self.add(reveal)
            self.add(original)
        note=QTextEdit()
        note.setPlaceholderText('Личная заметка')
        note.setPlainText(s.get('note',''))
        note.setFixedHeight(95)
        name=QLineEdit(s.get('list',''))
        name.setPlaceholderText('Название своего списка')
        def save():
            with self.store.db:self.store.update(a,note=note.toPlainText(),list=name.text().strip())
        name.textChanged.connect(save)
        note.textChanged.connect(save)
        self.add(box(label('Мои записи   ·   автосохранение','muted'),name,note,label(f"Верно  {s.get('ok',0)}    Ошибки  {s.get('bad',0)}    Следующее повторение  {s.get('due','—')}")))

    def next_item(self,a):
        items=self.store.level(a['k'])
        if a in items:
            i=items.index(a)+1
            items=items[i:]+items[:i]
        nxt=next((x for x in items if not self.store.stat(x).get('last')),None)
        if nxt:self.detail(nxt)
        else:self.library(a['k'])

    def voice(self,text):
        script="""$v=New-Object -ComObject SAPI.SpVoice
$z=$v.GetVoices() | Where-Object { $_.GetAttribute('Language') -match '^(804|1004|404)' } | Select-Object -First 1
if(!$z){exit 2}
$v.Voice=$z
[void]$v.Speak([Console]::In.ReadToEnd())"""
        # Pass plain text as base64, separate from the PowerShell source.
        import base64
        code=script.replace('[Console]::In.ReadToEnd()',"[Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('"+base64.b64encode(text.encode()).decode()+"')),16")
        p=QProcess(self)
        p.finished.connect(lambda status,_:self.alert('Китайский голос SAPI недоступен. Проверьте языковые компоненты Windows.') if status else None)
        p.start('powershell.exe',['-NoProfile','-NonInteractive','-Command',code])


"""Word-only four-choice study sessions."""
from ui import *
from store import day,norm
from practice import shuffle

def center(text,size,role=''):
    w=label(text,role)
    w.setAlignment(Qt.AlignCenter)
    w.setStyleSheet(f"font-size:{size}px")
    return w

import random,re
class Deck:
    def short_answer(self,a):
        if a['id'] in self.store.brief:return self.store.brief[a['id']]
        senses=[v.strip() for v in re.split('[•;,/]',re.sub(r'\([^)]*\)','',a['r'])) if v.strip()]
        return next((v for v in senses if len(v)<=30),senses[0] if senses else a['r'])

    def choose_path(self):
        self.page('Продолжить обучение')
        level=self.level.currentIndex()+1
        self.add(label(f'HSK {level}   ·   Как будем заниматься?','sub'))
        desc=(f'{len(self.store.units)} уроков учебника с лексикой и грамматикой' if level<=4 else
              'Подборки приложения по 15 слов в порядке программы HSK')
        self.add(box(label('По урокам','section'),label(desc,'muted'),btn('Учиться по урокам',self.course_lessons,'main')))
        self.add(box(label('Весь уровень','section'),label('Слова, грамматика и предложения без разбивки на уроки','muted'),btn('Смотреть всю программу курса',self.course)))

    def course(self):
        self.page('Программа курса   /   HSK '+str(self.level.currentIndex()+1))
        for kind,name,callback in [('w','Слова',lambda:self.library('w')),('g','Грамматика',lambda:self.library('g'))]:
            items=self.store.level(kind)
            seen=sum(bool(self.store.stat(a).get('run')) for a in items)
            self.add(box(label(name,'section'),label(f'Освоено   {seen} из {len(items)}','muted'),btn(name,callback,'main')))
        self.add(btn('Предложения',self.sentences))
        self.add(btn('‹  Выбрать режим',self.choose_path))

    def course_lessons(self,index=None):
        if self.level.currentIndex()<4:return self.lesson('w')
        words=self.store.level('w')
        batches=[words[i:i+15] for i in range(0,len(words),15)]
        key='lesson_'+str(self.level.currentIndex()+1)
        if index is None:index=min(int(self.store.pref.get(key,0)),len(batches)-1)
        self.store.option(key,index)
        self.page('Слова   /   По урокам')
        self.add(label('Подборки приложения в порядке программы HSK','muted'))
        picker=combo([f'Урок {i+1}     ·     {seq[0]["x"]} — {seq[-1]["x"]} · {seq[0]["p"]} — {seq[-1]["p"]}' for i,seq in enumerate(batches)])
        picker.setCurrentIndex(index)
        picker.currentIndexChanged.connect(self.course_lessons)
        self.add(picker)
        items=batches[index]
        view=QListWidget()
        view.setItemDelegate(LessonRows(view))
        for a in items:
            row=QListWidgetItem(a['x'])
            row.setData(Qt.UserRole,('✓' if self.store.stat(a).get('run') else '·',a['x'],'' if self.hidepin else a['p'],a['r']))
            row.setToolTip(a['r'])
            view.addItem(row)
        view.setCurrentRow(0)
        def show(*_):
            if view.currentRow()>=0:self.detail(items[view.currentRow()],lesson_items=items)
        view.itemActivated.connect(show)
        self.add(view,1)
        self.add(line(btn('Открыть',show),btn('Начать карточки',lambda:self.start_cards(items,self.course_lessons),'main')))

    def cards(self,offset=0):
        level=self.level.currentIndex()+1
        self.page(f'Карточки   /   HSK {level}')
        words=self.store.level('w')
        today=day()
        def due(a):return self.store.stat(a).get('due','9999')<=today
        def start(items,deck_key=None):
            review=[a for a in items if due(a)]
            fresh=[a for a in items if not due(a) and not self.store.stat(a).get('last')]
            rest=[a for a in items if not due(a) and self.store.stat(a).get('last')]
            self.start_cards(shuffle(review)+shuffle(fresh)+shuffle(rest),lambda:self.cards(offset),from_cards=True,deck_key=deck_key)
        review=[a for a in words if due(a)]
        buttons=[btn(f'Все слова HSK {level}',lambda:start(words),'main')]
        if review:buttons.append(btn(f'Повторить сегодня · {len(review)}',lambda:start(review)))
        self.add(line(*buttons,None,label('До 15 слов за один подход','muted')))
        units=self.store.units or [dict(w=words[j:j+15],title=words[j]['x']+' — '+words[min(j+14,len(words)-1)]['x'],py=words[j]['p']+' — '+words[min(j+14,len(words)-1)]['p'],ru='Подборка курса') for j in range(0,len(words),15)]
        self.add(label('По урокам учебника' if self.store.units else 'По подборкам курса','section'))
        columns=3 if self.area.width()>1060 else 2 if self.area.width()>700 else 1
        wrap=QFrame()
        grid=QGridLayout(wrap)
        grid.setContentsMargins(0,0,0,0)
        grid.setSpacing(14)
        for i,u in enumerate(units[offset:offset+24]):
            seq=u['w']
            seen=sum(bool(self.store.stat(a).get('last')) for a in seq)
            name=('Урок ' if self.store.units else 'Подборка ')+str(offset+i+1)
            deck_key=f'deck_{level}_{offset+i}'
            passed=self.store.pref.get(deck_key)=='1'
            key=btn('',lambda seq=seq,k=deck_key:start(seq,k))
            key.setAccessibleName(name)
            key.setObjectName('lessonTile')
            key.setStyleSheet('QPushButton#lessonTile { min-height:202px; padding:0; } QPushButton#lessonTile:hover {background:'+C.active+';}')
            if passed:
                shade='#164337' if C.dark else '#d9f4e4'
                key.setStyleSheet(key.styleSheet()+' QPushButton#lessonTile {background:'+shade+';border:1px solid '+C.jade+';} QPushButton#lessonTile:hover {background:'+C.active+';}')
            key.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Minimum)
            body=QVBoxLayout(key)
            body.setContentsMargins(18,14,18,14)
            body.setSpacing(5)
            for part in [label(name+('     ✓  Набор пройден' if passed else '    →'),'pin'),han(u['title'],21),label(u['py'],'pin'),label(u['ru']),label(f'Пройдено {seen} из {len(seq)}    ·    Повторить {sum(map(due,seq))}','muted')]:
                part.setAttribute(Qt.WA_TransparentForMouseEvents)
                body.addWidget(part)
            grid.setRowMinimumHeight(i//columns,216)
            grid.addWidget(key,i//columns,i%columns)
        wrap.setMinimumHeight(grid.rowCount()*230)
        self.add(wrap)
        if offset or len(units)>24:
            nav=[]
            if offset:nav.append(btn('← Назад',lambda:self.cards(offset-24)))
            if offset+24<len(units):nav.append(btn('Дальше →',lambda:self.cards(offset+24)))
            self.add(line(*nav))

    def start_cards(self,items,back=None,*,from_cards=False,deck_key=None):
        seen=set()
        self.deck=[]
        for a in items:
            if a['k']!='w' or not a['r'].strip() or a['x'] in seen:continue
            seen.add(a['x'])
            self.deck.append(a)
            if len(self.deck)==15:break
        if not self.deck:return self.alert('В подборке нет слов с переводом.')
        self.card_back=back
        self.from_cards=from_cards
        self.deck_key=deck_key
        self.variants=[a for a in self.store.level('w') if a['r'].strip()]
        self.round_number=0
        self.restart_cards()

    def restart_cards(self):
        self.round_number+=1
        self.deck=shuffle(self.deck)
        self.misses=[]
        self.position=0
        self.card_question()

    def card_question(self):
        if self.position>=len(self.deck):return self.card_result()
        a=self.deck[self.position]
        correct=self.short_answer(a)
        answers=[correct]
        used={norm(v) for v in [correct,*re.split('[•;,/]',a['r'])]}
        candidates=[]
        for other in self.variants:
            if other['x']==a['x']:continue
            val=self.short_answer(other)
            if not val or len(val)>30 or norm(val) in used:continue
            pos=a.get('pos','').split('、')[0]
            score=(0 if pos and pos in other.get('pos','').split('、') else 8)
            score+=abs(len(correct)-len(val))*.8+3*abs(len(correct.split())-len(val.split()))+1.5*abs(len(a['x'])-len(other['x']))
            candidates.append((score+random.random()*5,val))
        for _,val in sorted(candidates):
            if norm(val) in used:continue
            answers.append(val)
            used.add(norm(val))
            if len(answers)==4:break
        if len(answers)<4:return self.alert('Для карточек нужны четыре разных перевода.')
        self.page('Карточки')
        counter=label(f'Ошибок   {len(self.misses)}','muted')
        step=label(f'Слово {self.position+1} из {len(self.deck)}   ·   Попытка {self.round_number}','sub')
        step.setWordWrap(False)
        self.add(line(step,None,counter,btn('Завершить',self.card_result)))
        progress=QProgressBar()
        progress.setRange(0,len(self.deck))
        progress.setValue(self.position)
        progress.setTextVisible(False)
        self.add(progress)
        glyph=han(a['x'],min(108,self.hanzi_size+24,320//len(a['x'])))
        glyph.setAlignment(Qt.AlignCenter)
        card=box(glyph)
        self.add(card)
        grid=QGridLayout()
        grid.setSpacing(12)
        card.layout().addLayout(grid)
        choices=[]
        feedback=group()
        card.layout().addWidget(feedback)
        feedback.hide()
        def pick(value):
            if not choices[0].isEnabled():return
            ok=value==correct
            self.store.grade(a,4 if ok else 1,'Карточки')
            self.sync_summary()
            if not ok:self.misses.append(a)
            self.position+=1
            if self.deck_key and self.position==len(self.deck) and len(self.misses)<=5:
                self.store.option(self.deck_key,1)
            progress.setValue(self.position)
            for button in choices:
                text=button.accessibleName()
                button.setEnabled(False)
                if text in (value,correct):
                    right=text==correct
                    button.setProperty('result','yes' if right else 'no')
                    button.style().unpolish(button)
                    button.style().polish(button)
                    caption=button.findChild(QLabel)
                    caption.setText(('✓   ' if right else '×   ')+text)
                    caption.setStyleSheet('color:'+(C.success if right else C.error))
            counter.setText(f'Ошибок   {len(self.misses)}')
            failed=len(self.misses)>5
            result='Верно' if ok else f'Неверно   ·   Ошибок {len(self.misses)}'
            feedback.layout().addWidget(center(result,14,'right' if ok else 'wrong'))
            feedback.layout().addWidget(center(a['p'],32,'pin'))
            feedback.layout().addWidget(center(a['r'],16,'muted'))
            if failed:feedback.layout().addWidget(center('Шестая ошибка. Этот набор начнётся заново.',15))
            next_btn=btn('Начать заново' if failed else 'Дальше',self.restart_cards if failed else self.card_question,'main')
            feedback.layout().addWidget(next_btn)
            feedback.show()
            next_btn.setFocus()
            self.area.ensureWidgetVisible(next_btn)
        for i,value in enumerate(shuffle(answers)):
            button=btn('',lambda v=value:pick(v))
            button.setAccessibleName(value)
            button.setToolTip(value)
            caption=center(value,14)
            caption.setAttribute(Qt.WA_TransparentForMouseEvents)
            layout=QVBoxLayout(button)
            layout.setContentsMargins(10,8,10,8)
            layout.addWidget(caption)
            button.setMinimumHeight(max(58,38+20*(len(value)//(32 if self.area.width()<850 else 46))))
            button.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Preferred)
            button.setShortcut(str(i+1))
            choices.append(button)
            cols=1 if self.area.width()<640 else 2
            grid.addWidget(button,i//cols,i%cols)
        self.add(center('Выберите перевод. После шестой ошибки набор нужно пройти заново.',13,'muted'))

    def card_result(self):
        self.page('Карточки   /   Результат')
        completed=self.position==len(self.deck) and len(self.misses)<=5
        self.add(box(center('Набор пройден' if completed else 'Набор не пройден',24),
                     center(f'Верно   {self.position-len(self.misses)} из {len(self.deck)}    ·    Ошибок   {len(self.misses)}',17)))
        self.add(btn('Начать заново',self.restart_cards,'main'))
        if self.card_back:self.add(btn('Вернуться к карточкам' if self.from_cards else 'Вернуться к уроку',self.card_back))
        elif completed:self.add(btn('Следующие карточки',self.cards))
        self.add(btn('На главную',self.home))
        for a in self.misses:self.add(box(center(a['x'],32),center(a['p'],24,'pin'),center(a['r'],15,'muted')))




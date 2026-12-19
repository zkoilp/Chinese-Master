import random,re,time
from practice_ui import show_rule,SentencePieces,reading
from store import *
from ui import *

DIRS=['Китайский → русский','Русский → китайский','Китайский → пиньинь','Пиньинь → китайский']
TASKS=['Выбор ответа','Вставить пропуск','Собрать фразу','Перевести на китайский','Перевести на русский','Найти и исправить ошибку','Порядок слов']
FIELDS=[('x','r'),('r','x'),('x','p'),('p','x')]

def shuffle(seq):
    a=list(seq)
    random.shuffle(a)
    return a

def tokens(x,vocab):
    out=[]
    while x:
        n=next((i for i in range(min(4,len(x)),1,-1) if x[:i] in vocab),1)
        out.append(x[:n])
        x=x[n:]
    return out

def make(a,task,pool,vocab):
    x=a['x']
    g=a['k']=='g'
    explanation='  ·  '.join(filter(None,[x,a['p'],a['r'],a.get('cat')]))
    if a.get('info'):explanation+='\n'+'\n'.join(a['info'][1:4])
    if task==0 and not g:
        if not a['r']:return
        choices={a['r']}
        for other in shuffle(pool):
            if other['x']!=x and other['r']:choices.add(other['r'])
            if len(choices)==4:break
        return ('Выберите значение',x,a['r'],shuffle(choices),explanation)
    examples=[e for e in a['ex'] if e[2] or task not in (3,4)]
    if not examples:return
    for zh,p,ru in shuffle(examples):
        if not zh:continue
        reason=explanation+'\n'+zh+'  '+p+'\n'+ru
        if task in (3,4):return TASKS[task],ru if task==3 else zh,zh if task==3 else ru,[],reason
        parts=a.get('parts') or tokens(zh.strip('！。？，.!?'),vocab)
        if parts==['没关系']:parts=['没','关系']
        if len(set(parts))<2:continue
        if task in (0,1):
            targets=[z for z in parts if z in x and not re.search(r'\W',z)]
            key=x if not g and x in zh else a.get('focus') or next(iter(targets),parts[0])
            return 'Восстановите пропуск   ·   '+((ru or a['r'] or a.get('cat','')) if g else a['r']),zh.replace(key,'＿＿',1),key,[] if task==1 else shuffle([key]+list(dict.fromkeys(z for z in parts if z!=key))[:3]),reason
        answer=''.join(parts)
        mixed=shuffle(parts)
        if mixed==parts:mixed=parts[1:]+parts[:1]
        if task==2:return 'Нажимайте слова по порядку',ru or x,answer,mixed,reason
        if task==5:
            j=next(i for i in range(len(parts)-1) if parts[i]!=parts[i+1])
            mixed=parts[:]
            mixed[j],mixed[j+1]=mixed[j+1],mixed[j]
            return 'Исправьте порядок слов · '+ru,a.get('mistake') or ''.join(mixed),answer,[],reason
        return 'Введите фразу в правильном порядке',' / '.join(mixed),answer,[],reason

def series_for(entry,first,pool,vocab):
    formats=[first]+[n for n in (2,1,5) if n!=first]
    drills=entry.get('drills')
    # Bind examples to formats, even when the learner changes the starting order.
    examples=list({norm(e[0]):e for e in entry['ex']}.values())
    for step,kind in enumerate(formats[:3],1):
        variant=entry
        if drills and kind in (1,5):
            drill=drills[0 if kind==1 else 1]
            phrase=drill['example']
            variant=dict(entry,ex=[phrase],parts=list(norm(phrase[0])),
                         focus=drill.get('focus'),mistake=drill.get('mistake'))
        elif examples:
            example=entry['ex'][0] if drills else examples[(step-1)%len(examples)]
            variant=dict(entry,ex=[example])
        q=make(variant,kind,pool,vocab)
        if q is None:
            kind=(3,4,3)[step-1]
            q=make(variant,kind,pool,vocab)
        if q:yield kind,step,q

class Practice:
    def begin(self,items,count,task=-1,direction=0,blind=False,minutes=0,exam=False,series=False):
        self.steps=[]
        self.queue=[]
        self.exam=exam
        self.task=task
        self.done=[]
        self.blind=blind
        self.direction=direction
        pool=self.store.level()
        if items and 'unit' in items[0] and all(a.get('unit')==items[0]['unit'] for a in items):
            pool=self.store.units[items[0]['unit']][items[0]['k']]
        vocab={a['x'] for a in self.store.data.values() if a['k']=='w'}
        for a in items[:count] if series else items:
            if series:
                for kind,step,q in series_for(a,task,pool,vocab):
                    self.queue.append((a,q))
                    self.steps.append((kind,step))
                continue
            if task==-1:
                f,t=FIELDS[direction]
                if not a[f] or not a[t]:continue
                q=(DIRS[direction],a[f],a[t],[],a['x']+'   '+a['p']+'   '+a['r'])
            else:
                q=make(a,task if task>=0 else (random.choice([0,2,6]) if a['k']=='g' else 0),pool,vocab)
                if not q:continue
            self.queue.append((a,q))
            if len(self.queue)>=count:break
        if not self.queue:return self.alert('Для этого задания нужны дополнительные примеры или переводы. Выберите другой формат.')
        self.deadline=time.monotonic()+minutes*60 if minutes else None
        self.question()

    def question(self):
        if len(self.done)==len(self.queue):return self.results()
        a,(title,prompt,answer,options,why)=self.queue[len(self.done)]
        self.current=a
        if self.steps:
            self.task,step=self.steps[len(self.done)]
        self.page('Карточки' if self.task==-1 else 'Экзамен' if self.exam else 'Практика')
        if a['k']=='g' and not self.exam:
            badge=label(f'Тема  ·  {a["x"]}     /     Шаг {step} из 3','pin') if self.steps else None
            self.add(line(btn('←  Назад к правилу',lambda:show_rule(self,a)),None,badge))
        clock=label('','pin')
        self.add(line(label(f'Задание {len(self.done)+1} из {len(self.queue)}','sub'),None,clock,btn('Завершить',self.results)))
        if self.deadline:
            def tick():
                left=max(0,int(self.deadline-time.monotonic()+.99))
                clock.setText(f'{left//60:02}:{left%60:02}')
                if not left:self.results(True)
            self.timer.timeout.connect(tick)
            self.timer.start(250)
            tick()
            if not self.timer.isActive():return
        progress=QProgressBar()
        progress.setRange(0,len(self.queue))
        progress.setValue(len(self.done))
        progress.setTextVisible(False)
        self.add(progress)
        focus=han(prompt,min(120,self.hanzi_size+24) if self.task==-1 and len(prompt)<=4 and re.search('[一-鿿]',prompt) else self.hanzi_size if len(prompt)<8 else 25)
        focus.setAlignment(Qt.AlignCenter)
        focus.setMinimumHeight(200 if self.task==-1 else 64 if self.task==2 else 100)
        if self.task==2:focus.setStyleSheet('font-size:22px; font-weight:500;')
        card=box(label(title,'muted'),focus)
        self.add(card)
        lay=card.layout()
        field=QLineEdit()
        field.setPlaceholderText('Ваш ответ')
        if self.steps:field.setAlignment(Qt.AlignCenter)
        field.setClearButtonEnabled(True)
        choices=group()
        lay.addWidget(choices)
        def record(q,typed):
            self.store.grade(a,q,'Карточки' if self.task==-1 else 'Экзамен' if self.exam else 'Практика')
            self.done.append((a,prompt,typed,answer,q,why))
        def submit(typed):
            if not choices.isEnabled():return
            choices.setEnabled(False)
            if self.task==-1:
                lay.addWidget(han(answer,29))
                lay.addWidget(label(why))
                if a['ex']:lay.addWidget(label('   '.join(a['ex'][0])))
                def rate(n):
                    record(n,typed)
                    self.question()
                lay.addWidget(line(*[btn(t,lambda n=n:rate(n)) for n,t in [(1,'Забыл'),(3,'Трудно'),(4,'Помню'),(5,'Легко')]]))
            else:
                correct=norm(typed)==norm(answer) and bool(norm(answer)) or typed==answer
                record(4 if correct else 1,typed)
                if self.exam:return self.question()
                for button in choices.findChildren(QPushButton):
                    text=button.accessibleName()
                    if text and text in (typed,answer):
                        button.setProperty('result','yes' if text==answer else 'no')
                        button.style().polish(button)
                lay.addWidget(label(('Верно   ' if correct else 'Ответ по образцу   ')+answer,'right' if correct else 'wrong'))
                lay.addWidget(label(why))
                lay.addWidget(btn('Дальше',self.question,'main'))
        c=choices.layout()
        if self.task==-1:
            if self.blind:
                c.addWidget(field)
                field.textChanged.connect(lambda t:reveal.setEnabled(bool(t.strip())))
            reveal=btn('Открыть ответ',lambda:submit(field.text()),'main')
            reveal.setEnabled(not self.blind)
            c.addWidget(reveal)
        elif options and self.task!=2 and title!='Нажимайте слова по порядку':
            for t in options:
                b=btn('',lambda t=t:submit(t))
                inside=QHBoxLayout(b)
                caption=label(t+'   '+reading(self,a,t) if a['k']=='g' else t)
                caption.setAttribute(Qt.WA_TransparentForMouseEvents)
                inside.addWidget(caption)
                b.setMinimumHeight(52+22*(len(t)//68))
                b.setAccessibleName(t)
                b.setToolTip(t)
                c.addWidget(b)
        elif options:
            pieces=SentencePieces(self,a,options)
            c.addWidget(pieces)
            confirm=btn('Ответить' if self.exam else 'Проверить',lambda:submit(pieces.value()),'main')
            confirm.setEnabled(False)
            pieces.complete.connect(confirm.setEnabled)
            c.addWidget(confirm)
        else:
            c.addWidget(field)
            c.addWidget(btn('Проверить' if not self.exam else 'Ответить',lambda:submit(field.text()),'main'))
            field.returnPressed.connect(lambda:submit(field.text()))
            field.setFocus()

    def results(self,timeout=False):
        self.page('Время вышло' if timeout else 'Результаты')
        total=len(self.queue)
        ok=sum(r[4]>=3 for r in self.done)
        self.add(box(label(f'{ok} из {total}     ·     {ok/total:.0%}','title'),label(f'Без ответа  {total-len(self.done)}   •   Ошибок  {len(self.done)-ok}')))
        errors=[r for r in self.done if r[4]<3]
        errors.extend((a,q[1],'—',q[2],0,q[4]) for a,q in self.queue[len(self.done):])
        if errors:
            def retry():
                if not self.steps:
                    return self.begin([r[0] for r in errors],total,self.task,self.direction,self.blind)
                indices=[i for i in range(total) if i>=len(self.done) or self.done[i][4]<3]
                self.queue=[self.queue[i] for i in indices]
                self.steps=[self.steps[i] for i in indices]
                self.done=[]
                self.question()
            self.add(btn('Повторить ошибки',retry,'main'))
        first=self.queue[0][0]
        if 'unit' in first and self.level.currentIndex()<4:
            self.add(btn('Вернуться к уроку',lambda:self.back_to_unit(first),'main'))
        self.add(btn('На главную',self.home))
        for a,p,t,ans,_,why in errors:
            self.add(box(label(p,'sub'),label('Ваш ответ   '+(t or '—')),label('Образец   '+ans,'pin'),label(why),btn('Разобрать тему',lambda a=a:self.detail(a))))


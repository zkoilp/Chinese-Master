from glass import *
from store import day,date,KINDS
import calendar

def translucent(col,alpha):
    c=QColor(col)
    c.setAlpha(alpha)
    return c

class BentoCard(QFrame):
    def __init__(self,title,tone='',art='',size=15):
        super().__init__()
        self.tone=tone
        self.art=art
        self.head=title
        self.setAccessibleName(title)
        self.size=size
        self.l=QVBoxLayout(self)
        self.l.setContentsMargins(18,40,18,14)
        self.l.setSpacing(5)
        self.setMinimumWidth(0)
        self.setSizePolicy(QSizePolicy.Ignored,QSizePolicy.Expanding)
    def paintEvent(self,event):
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w,h=self.width(),self.height()
        path=QPainterPath()
        path.addRoundedRect(QRectF(0,0,w,h),26,26)
        p.setClipPath(path)
        base=getattr(C,self.tone,C.paper)
        gradient=QLinearGradient(0,0,w,h)
        gradient.setColorAt(0,translucent(base,248 if self.tone else 182))
        gradient.setColorAt(1,translucent(base,175 if self.tone else 150))
        p.fillPath(path,gradient)
        if self.tone and not C.dark:
            shape(p,0,0,w,h,26,QColor(255,255,255,36 if self.tone=='lime' else 60))
        if self.art in ('词','字','学'):
            color=C.outlines[self.art]
            glyph=QPainterPath()
            glyph.addText(0,0,font(min(102,h*.72),True,True),self.art)
            r=glyph.boundingRect()
            glyph.translate(w-r.right()-12,h-r.bottom()-5)
            p.setPen(QPen(translucent(color,135),1.25))
            p.setBrush(Qt.NoBrush)
            p.drawPath(glyph)
            if self.art=='学':
                p.save()
                p.translate(w-58,h+6)
                p.setPen(QPen(translucent(color,90),1))
                for i in range(24):
                    p.drawRoundedRect(QRectF(-131,-3,20,6),3,3)
                    p.rotate(4)
                p.restore()
        elif self.art=='tower':
            p.setPen(Qt.NoPen)
            p.setBrush(translucent(C.violet,46))
            for j in range(3):
                x=w-48
                y=h-18-32*j
                size=54-j*9
                roof=QPainterPath()
                roof.moveTo(x-size,y)
                roof.quadTo(x-size*.32,y-6,x,y-29)
                roof.quadTo(x+size*.32,y-6,x+size,y)
                roof.closeSubpath()
                p.drawPath(roof)
                p.drawRect(QRectF(x-size*.6,y,size*1.2,12))
            p.drawRoundedRect(QRectF(w-50,h-124,4,22),2,2)
        elif self.art=='rings':
            p.setBrush(Qt.NoBrush)
            p.setPen(QPen(translucent(C.violet,105),2))
            for i in range(9):p.drawEllipse(QPointF(w-50+i%3*26,h-60-i//3*26),10,10)
        if self.head:
            text_at(p,18,17,self.head,self.size,True,width=w-30)
        p.end()

class StatCard(BentoCard):
    def __init__(self,title,num,total,tone,art='',progress=True):
        super().__init__(title,tone,art)
        self.n=num
        self.total=total
        self.progress=progress
    def paintEvent(self,event):
        super().paintEvent(event)
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w=self.width()
        size=34 if len(str(self.n))+len(str(self.total))<7 or w>280 else 26
        x=text_at(p,18,43,f'{self.n:,}'.replace(',',' '),size,True)
        text_at(p,22+x,43+size-21,'/ '+f'{self.total:,}'.replace(',',' '),17,False,C.sub,width=w-x-28)
        if self.progress:
            value=self.n/max(self.total,1)
            length=max(68,w*.46)
            meter(p,18,self.height()-31,length,value,C.violet if self.art else C.accent)
            text_at(p,28+length,self.height()-36,f'{value:.0%}',13,True)
        if self.tone=='mint':
            shape(p,w-64,16,46,46,23,translucent(C.accent,35))
            icon('book',C.ink).paint(p,w-54,26,26,26)
        p.end()

class Week(BentoCard):
    def __init__(self,activity):
        super().__init__('Активность за неделю')
        self.activity=activity
    def paintEvent(self,event):
        super().paintEvent(event)
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        step=(self.width()-30)/7
        r=min(36,step-6)
        for i,name in enumerate('Пн Вт Ср Чт Пт Сб Вс'.split()):
            x=15+(i+.5)*step
            text_at(p,x,48,name,12,False,C.sub,center=True)
            active=self.activity.get(day(i-date.today().weekday()))
            y=self.height()-r-20
            shape(p,x-r/2,y,r,r,10,C.accent if active else translucent(C.sub,26))
            if active:text_at(p,x,y+5,'✓',17,True,C.on,center=True)
        p.end()

class BentoGrid(QFrame):
    def __init__(self,rows,side,area):
        super().__init__()
        self.area=area
        self.rows=rows
        self.side=side
        self.setMinimumWidth(0)
        for row in rows:
            for card in row:card.setParent(self)
        for card in side:card.setParent(self)
    def resizeEvent(self,event):
        super().resizeEvent(event)
        width=self.width()
        side=width>=930
        single=width<620
        gap=12
        sw=min(340,max(280,int(width*.265)))
        main=width-sw-gap if side else width
        heights=[70,155,126,180,132]
        minimum=sum(heights)+4*gap
        if single:minimum=sum(len(row)*(h+gap) for row,h in zip(self.rows,heights))-gap
        if not side:minimum+= (3*238+gap*3 if single else 268)
        if side:minimum=max(minimum,min(1020,self.area.height()-30))
        if self.minimumHeight()!=minimum:self.setMinimumHeight(minimum)
        extra=min(90,max(0,(minimum-sum(heights)-4*gap)//4)) if side else 0
        self.rows[0][0].findChild(QLabel,'title').setText('Привет!  👋' if main>=390 else 'Привет!')
        self.rows[0][0].findChild(QLabel,'subtitle').setVisible(main>=520)
        y=0
        for j,(row,h) in enumerate(zip(self.rows,heights)):
            if j:h+=extra
            x=0
            for i,card in enumerate(row):
                frac=[1,1/3,.5,.60,.535][j]
                cw=main if single else main-x if i==len(row)-1 else int((main-gap*(len(row)-1))*frac)
                card.setGeometry(x,y,cw,h)
                if not single:x+=cw+gap
                if single:y+=h+gap
            if not single:y+=h+gap
        if side:
            height=y-3*gap
            top=int(height*.365)
            middle=int(height*.37)
            for i,(pos,h) in enumerate([(0,top),(top+gap,middle),(top+middle+2*gap,height-top-middle)]):
                self.side[i].setGeometry(main+gap,pos,sw,h)
        else:
            for i,c in enumerate(self.side):
                cw=(width-2*gap)//3
                c.setGeometry(0 if single else i*(cw+gap),y+i*(238+gap) if single else y,width if single else cw,238 if single else 254)

def number(value,size=36):
    n=label(value)
    n.setWordWrap(False)
    n.setStyleSheet(f'font-size:{size}px;font-weight:700')
    return n

def action(name,fn):
    b=btn(name+'      →',fn,'main')
    b.setStyleSheet('font-size:13px;padding:0 16px')
    return b

def small_icon(card,name):
    b=QLabel(card)
    b.setPixmap(icon(name,C.ink).pixmap(20,20))
    b.setAlignment(Qt.AlignCenter)
    b.setFixedSize(34,34)
    b.setStyleSheet(f'background:{C.frost};border-radius:17px')
    b.setAttribute(Qt.WA_TransparentForMouseEvents)
    old=card.resizeEvent
    def move(e):
        old(e)
        b.move(card.width()-48,12)
    card.resizeEvent=move
    return b

class Dashboard:
    def home(self):
        self.page('Обзор')
        s=self.store
        level=self.level.currentIndex()+1
        ratio,words,chars,streak=self.summary
        pool=[a for a in s.level() if a['k']!='h']
        vocab=[a for a in pool if a['k']=='w']
        due=[a for a in vocab if s.stat(a).get('due','9999')<=day()]
        def find():
            self.library('')
            self.area.widget().findChild(QLineEdit).setFocus()
        title=group()
        title.layout().setSpacing(1)
        title.layout().addWidget(label('Привет!  👋','title'))
        subtitle=label('Продолжим изучение китайского?','muted')
        subtitle.setObjectName('subtitle')
        subtitle.setStyleSheet(f'font-size:16px;color:{C.sub}')
        subtitle.setWordWrap(False)
        title.layout().addWidget(subtitle)
        top=group(title,None,circle('search','Поиск по всем уровням',find),circle('bell','К повторению   '+str(len(due)),self.cards),row=True)
        language=BentoCard('Китайский язык',art='tower')
        language.l.addWidget(number('中文',44))
        language.l.addStretch()
        flag=label('★')
        flag.setFixedSize(21,21)
        flag.setAlignment(Qt.AlignCenter)
        flag.setStyleSheet(f'color:{C.gold};background:{C.error};border-radius:10px')
        language.l.addWidget(group(flag,label(f'Уровень   HSK {level}','muted'),None,row=True))
        current=BentoCard('Текущий уровень')
        current.l.addWidget(number('HSK '+str(level),32))
        bar=QProgressBar()
        bar.setTextVisible(False)
        bar.setValue(int(ratio*100))
        current.l.addWidget(group(bar,label(f'{ratio:.0%}'),row=True))
        levels=group(row=True)
        levels.layout().setSpacing(4)
        for i in range(1,7):
            b=btn(str(i),lambda n=i:self.level.setCurrentIndex(n-1))
            b.setStyleSheet(f'QPushButton {{padding:0;min-height:24px;border-radius:8px;font-size:12px;background:{C.accent if i==level else C.frost};color:{C.on if i==level else C.ink}}} QPushButton:hover {{background:{C.mint};color:{C.ink}}}')
            b.setSizePolicy(QSizePolicy.Ignored,QSizePolicy.Fixed)
            levels.layout().addWidget(b)
        current.l.addWidget(levels)
        wordstat=StatCard('Изучено слов',words,len(vocab),'sky','词',False)
        charstat=StatCard('Слова без ошибок',sum(bool(s.stat(a).get('ok')) and not s.stat(a).get('bad') for a in vocab),len(vocab),'lilac','字')
        grammar=[a for a in pool if a['k']=='g']
        gram=StatCard('Грамматика',sum(bool(s.stat(a).get('run')) for a in grammar),len(grammar),'mint')
        learn=BentoCard('Продолжить обучение','lime','学',20)
        learn.l.setContentsMargins(20,59,16,18)
        small_icon(learn,'cap')
        learn.l.addWidget(label('Курс   ·   HSK '+str(level)+'     /     '+('7–9' if level>=7 else 'HSK 3.0')))
        learn.l.addWidget(label(f'Пройдено   {sum(bool(s.stat(a).get("run")) for a in pool)} из {len(pool)}','muted'))
        learn.l.addStretch()
        learn.l.addWidget(action('Продолжить',self.choose_path),0,Qt.AlignLeft)
        repeat=BentoCard('Карточки',art='rings',size=17)
        small_icon(repeat,'cards')
        repeat.l.addWidget(group(number(len(due)),label('к повторению','muted'),None,row=True))
        repeat.l.addWidget(label('Из них сегодня   '+str(sum(s.stat(a)['due']==day() for a in due)),'muted'))
        repeat.l.addStretch()
        repeat.l.addWidget(action('Начать карточки',self.cards),0,Qt.AlignLeft)
        daily=BentoCard('Слово дня','peach')
        if vocab:
            a=vocab[date.today().toordinal()%len(vocab)]
            zh=number(a['x'],31 if len(a['x'])<=3 else 20)
            zh.setToolTip(a['x'])
            zh.setSizePolicy(QSizePolicy.Preferred,QSizePolicy.Preferred)
            zh.setMinimumWidth(0)
            zh.setWordWrap(False)
            zh.setText(QFontMetrics(zh.font()).elidedText(a['x'],Qt.ElideRight,84))
            pin=label('' if self.hidepin else a['p'],'muted')
            pin.setToolTip(a['p'] if not self.hidepin else '')
            gloss=label(QFontMetrics(pin.font()).elidedText(a['r'],Qt.ElideRight,114),'muted')
            gloss.setToolTip(a['r'])
            details=group(pin,gloss)
            details.layout().setSpacing(2)
            card=group(zh,details,circle('audio','Произнести',lambda a=a:self.voice(a['x'])),row=True)
            card.setObjectName('daily')
            card.setStyleSheet(f'QFrame#daily {{background:{C.frost};border-radius:18px}}')
            card.layout().setContentsMargins(10,4,8,4)
            card.layout().setSpacing(6)
            daily.l.addWidget(card)
            more=circle('next','Открыть слово дня',lambda a=a:self.detail(a))
            more.setParent(daily)
            daily.resizeEvent=lambda e:more.move(daily.width()-48,4)
        side=self.context_cards(due)
        grid=BentoGrid([[top],[language,current,wordstat],[charstat,gram],[learn,repeat],[Week(self.activity),daily]],side,self.area)
        self.add(grid,1)
        self.analytics()

    def context_cards(self,due):
        store=self.store
        db=store.db
        today=day()
        events=db.execute("select id,mode from events where substr(dt,1,10)=?",(today,)).fetchall()
        before={r[0] for r in db.execute("select distinct id from events where dt<?",(today,))}
        new={key for key,mode in events if key not in before and store.catalog.get(key,{}).get('k')=='w'}
        reviewed=sum(mode=='Карточки' for _,mode in events)
        rule=any(store.catalog.get(key,{}).get('k')=='g' for key,_ in events)
        tasks=BentoCard('Задачи на сегодня')
        small_icon(tasks,'test')
        tasks.l.setContentsMargins(14,52,14,16)
        checks=[(reviewed>=15,'Ответить на 15 карточек',self.cards),(len(new)>=10,'Изучить 10 новых слов',lambda:self.library('w',mode=3)),(rule,'Разобрать правило',lambda:self.library('g'))]
        for done,name,fn in checks:
            b=btn(('✓   ' if done else '○   ')+name,fn)
            b.setStyleSheet(f'text-align:left;font-size:13px;min-height:39px;border-radius:13px;padding:0 8px;color:{C.jade if done else C.ink}')
            tasks.l.addWidget(b)
        tasks.l.setSpacing(8)
        tasks.l.addStretch()
        n=sum(done for done,_,_ in checks)
        bar=QProgressBar()
        bar.setRange(0,3)
        bar.setValue(n)
        bar.setTextVisible(False)
        tasks.l.addWidget(group(bar,label(f'{n} из 3','muted'),row=True))
        recent=BentoCard('Недавно изученные')
        small_icon(recent,'clock')
        seen=[]
        for key, in db.execute('select id from events group by id order by max(rowid) desc'):
            a=store.catalog.get(key)
            if a and a['k']=='w':seen.append(a)
            if len(seen)==3:break
        recent.l.setContentsMargins(14,49,14,8)
        recent.l.setSpacing(3)
        for a in seen:
            zh=btn(a['x'][:3],lambda a=a:self.detail(a),'ghost')
            zh.setStyleSheet('font-size:19px;padding:0 3px')
            zh.setToolTip(a['x'])
            lines=[a['r'].split('•')[0].strip()]
            if not self.hidepin:lines.insert(0,a['p'])
            metrics=QFontMetrics(font(12))
            caption=label('\n'.join(metrics.elidedText(t,Qt.ElideRight,106) for t in lines),'muted')
            caption.setToolTip(a['r'])
            caption.setWordWrap(False)
            caption.setSizePolicy(QSizePolicy.Ignored,QSizePolicy.Preferred)
            recent.l.addWidget(group(zh,caption,circle('audio','Произнести',lambda a=a:self.voice(a['x'])),row=True))
        if not seen:
            recent.l.addWidget(label('Здесь появятся слова, которые вы оцените во время занятий.','muted'))
            recent.l.addWidget(btn('Открыть словарь',self.library))
        recent.l.addStretch()
        recent.l.addWidget(btn('Показать все    →',self.history,'ghost'))
        quick=BentoCard('Быстрые действия')
        quick.l.setContentsMargins(8,44,8,12)
        buttons=group(row=True)
        buttons.layout().setSpacing(4)
        for name,title,fn,tone in [('play','Карточки',self.cards,C.lime),('search','Словарь',self.library,C.lilac),('book','Слова',lambda:self.library('w'),C.sky)]:
            b=circle(name,title,fn)
            b.setFixedSize(48,48)
            b.setStyleSheet(f'QPushButton {{background:{tone};border-radius:16px}} QPushButton:hover {{background:{C.active}}}')
            cap=label(title)
            cap.setStyleSheet('font-size:11px')
            cap.setAlignment(Qt.AlignCenter)
            slot=group()
            slot.layout().setSpacing(6)
            slot.layout().addStretch()
            slot.layout().addWidget(b,0,Qt.AlignCenter)
            slot.layout().addWidget(cap)
            slot.layout().addStretch()
            buttons.layout().addWidget(slot,1)
        quick.l.addWidget(buttons)
        return [tasks,recent,quick]

    def analytics(self):
        active=self.activity
        db=self.store.db
        now=date.today()
        month=box(label(QLocale('ru_RU').standaloneMonthName(now.month).capitalize()+' '+str(now.year),'sub'))
        cal=QGridLayout()
        for i,t in enumerate('Пн Вт Ср Чт Пт Сб Вс'.split()):cal.addWidget(label(t,'muted'),0,i)
        for r,week in enumerate(calendar.monthcalendar(now.year,now.month),1):
            for col,n in enumerate(week):
                if not n:continue
                num=active.get(now.replace(day=n).isoformat(),0)
                cell=label(n,'badge' if num else '')
                cell.setToolTip('Ответов   '+str(num))
                if n==now.day:cell.setStyleSheet(f'border:1px solid {C.gold};border-radius:6px')
                cal.addWidget(cell,r,col)
        month.layout().addLayout(cal)
        n,ok=db.execute("select count(*),sum(grade>=3) from events where mode in ('Карточки','Практика','Экзамен')").fetchone()
        chart=box(label('Активность за 14 дней','sub'),Trend([active.get(day(i),0) for i in range(-13,1)]),label(f'Ответов сегодня   {active.get(day(),0)}   ·   Верно на практике   {ok or 0} из {n}','muted'))
        self.add(line(chart,month))
        self.add(label('Слов к повторению по всем уровням   '+str(sum(a['k']=='w' for a in self.due())),'muted'))
        last=db.execute('select id from events order by rowid desc limit 1').fetchone()
        if last and last[0] in self.store.catalog and self.store.catalog[last[0]]['k']!='h':
            a=self.store.catalog[last[0]]
            self.add(btn('Последнее занятие   ·   '+a['x'][:24],lambda:self.detail(a)))



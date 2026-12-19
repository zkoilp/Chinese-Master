from glass import *
from chrome import Frame
from updates import Updates,UpdatePanel
from release import VERSION
import os
from pathlib import Path
from deck import Deck
from shell import Navigation
from dashboard import Dashboard
from catalog import Catalog
from library import *
from textbook import Textbook
from practice import Practice
import sys,calendar,collections,traceback

class Window(Deck,Navigation,Dashboard,Catalog,QMainWindow,Library,Practice,Textbook):
    def __init__(self,store):
        super().__init__()
        init_fonts()
        self.store=store
        self.summary=(0,0,0,0)
        self.setWindowFlag(Qt.FramelessWindowHint)
        self.setWindowTitle('Chinese Master '+VERSION)
        self.updates=Updates(self)
        self.resize(1366,850)
        self.setMinimumSize(500,360)
        self.level=combo(['HSK  '+str(i)+('   ·   7–9' if i>=7 else '') for i in range(1,10)])
        self.level.setCurrentIndex(int(store.pref.get('level','1'))-1)
        self.level.currentIndexChanged.connect(self.switch)
        self.timer=QTimer(self)
        self.nav={}
        rail=self.sidebar([('Обзор',self.home),('Слова',lambda:self.library('w')),
            ('Грамматика',lambda:self.library('g')),('Предложения',self.sentences),
            ('Карточки',self.cards),('Словарь',self.library),('История',self.history),('Настройки',self.settings)])
        self.area=QScrollArea()
        self.area.setWidgetResizable(True)
        self.area.setMinimumWidth(0)
        root=AppShell(rail,self.area)
        self.setCentralWidget(root)
        self.frame_controls=Frame(self,root.caption)
        self.apply()
        self.home()

    def apply(self):
        self.hanzi_size=int(self.store.pref.get('size','64'))
        self.hidepin=self.store.pref.get('pin')=='1'
        dark=self.store.pref.get('dark')=='1'
        if getattr(self,'is_dark',None)!=dark:
            self.is_dark=dark
            QApplication.instance().setStyleSheet(theme(dark))
            self.paint_nav()

    def switch(self,i):
        self.store.option('level',i+1)
        self.home()

    def alert(self,t):
        m=QMessageBox(self)
        m.setWindowTitle('Chinese Master')
        m.setText(str(t))
        m.addButton('Понятно',QMessageBox.AcceptRole)
        m.exec()

    def page(self,title):
        self.current_page=title
        self.timer.stop()
        self.timer.deleteLater()
        self.timer=QTimer(self)
        for name,b in self.nav.items():b.setChecked(title==name or title.startswith(name+' '))
        self.paint_nav()
        self.sync_summary()
        old=self.area.takeWidget()
        if old:old.hide();old.deleteLater()
        content=group()
        content.setObjectName('page')
        self.body=content.layout()
        self.body.setContentsMargins(16,20,16,20)
        self.body.setSpacing(16)
        self.body.setAlignment(Qt.AlignTop)
        self.area.setWidget(content)
        self.area.verticalScrollBar().setValue(0)
        if title=='Обзор':
            self.body.setContentsMargins(16,8,0,8)
            self.body.setSpacing(12)
        else:self.add(label(title,'title'))
        fade(content)

    def add(self,w,n=0):
        self.body.addWidget(w,n)

    def due(self):
        return sorted([a for a in self.store.catalog.values() if a['k']=='w' and self.store.stat(a).get('due','9999')<=day()],key=lambda a:self.store.stat(a)['due'])

    def confirm_reset(self):
        dialog=QMessageBox(self)
        dialog.setWindowTitle('Сброс прогресса')
        dialog.setText('Начать заново на всех уровнях HSK?')
        dialog.setInformativeText('История, оценки и расписание будут очищены. Заметки, списки, избранное и импорт останутся. Перед сбросом сохранится копия.')
        cancel=dialog.addButton('Отмена',QMessageBox.RejectRole)
        yes=dialog.addButton('Сбросить прогресс',QMessageBox.DestructiveRole)
        dialog.setDefaultButton(cancel)
        dialog.exec()
        if dialog.clickedButton()!=yes:return
        try:path=self.store.reset_progress()
        except Exception as exc:return self.alert('Не удалось выполнить сброс. '+str(exc))
        self.settings()
        self.alert('Прогресс сброшен. Копия сохранена в '+str(path))

    def history(self):
        self.page('История')
        db=self.store.db
        n,b=db.execute('select count(*),sum(grade<3) from events').fetchone()
        self.add(line(*[box(label(title,'muted'),label(value,'section')) for title,value in [('Ответов',n),('Ошибок',b or 0),('Точность',f'{(n-(b or 0))/n:.0%}' if n else '—')]]))
        if not n:self.add(label('После первого занятия здесь появятся ваши ответы.','muted'))
        view=QListWidget()
        view.setMinimumHeight(400)
        for dt,i,q,m in db.execute('select * from events order by rowid desc limit 2000'):
            a=self.store.catalog.get(i)
            if a and a["k"]!="h":
                it=QListWidgetItem(f"{dt}     {'✓' if q>=3 else '×'}    {a['x']}    ·    {m}    ·    ошибок всего {self.store.stat(a).get('bad',0)}")
                it.setData(Qt.UserRole,i)
                view.addItem(it)
        view.itemActivated.connect(lambda it:self.detail(self.store.catalog[it.data(Qt.UserRole)]))
        self.add(view,1)

    def settings(self):
        self.page('Настройки')
        def change(k,v):
            self.store.option(k,v)
            self.apply()
        prefs=box(label('Внешний вид','sub'))
        self.add(prefs)
        for name,key in [('Тёмная тема','dark'),('Скрывать пиньинь','pin')]:
            b=Switch(name)
            b.setChecked(self.store.pref.get(key)=='1')
            b.toggled.connect(lambda v,k=key:change(k,int(v)))
            prefs.layout().addWidget(b)
        size=QSpinBox()
        size.setRange(32,112)
        size.setValue(self.hanzi_size)
        size.valueChanged.connect(lambda n:change('size',n))
        prefs.layout().addWidget(line(label('Размер иероглифов в карточках'),None,size))
        path_label=label(str(self.store.home),'muted')
        path_label.setSizePolicy(QSizePolicy.Ignored,QSizePolicy.Preferred)
        self.add(box(label('Локальные данные','sub'),path_label,btn('Импорт JSON или CSV',lambda:self.files(0)),btn('Создать копию',lambda:self.files(1)),btn('Восстановить из копии',lambda:self.files(2))))
        self.add(box(label('Обновления приложения','sub'),UpdatePanel(self.updates)))
        self.add(box(label('Начать заново','sub'),label('Сброс оценок и истории всех уровней с автоматической резервной копией.','muted'),btn('Сбросить прогресс',self.confirm_reset)))
        self.add(label('Chinese Master '+VERSION+'   ·   11 000 слов, 593 урока   ·   HSK 3.0   ·   Программа 2025, действует с июля 2026 года. Подробности и источники в руководстве.','muted'))

    def files(self,mode):
        choose=QFileDialog.getSaveFileName if mode==1 else QFileDialog.getOpenFileName
        path,_=choose(self,'Выберите файл','ChineseMaster-'+day()+'.sqlite' if mode==1 else '', 'Материалы (*.json *.csv)' if not mode else 'Копия (*.sqlite)')
        if not path:return
        try:
            if mode==0:msg='Загружено записей   '+str(self.store.import_data(path))
            elif mode==1:self.store.backup(path);msg='Копия сохранена'
            else:
                m=QMessageBox(self)
                m.setText('Заменить текущий прогресс? Перед заменой сохранится отдельная копия.')
                ok=m.addButton('Восстановить',QMessageBox.AcceptRole)
                m.addButton('Отмена',QMessageBox.RejectRole)
                m.exec()
                if m.clickedButton()!=ok:return
                self.store.restore(path)
                self.level.setCurrentIndex(int(self.store.pref.get('level','1'))-1)
                self.apply()
                self.home()
                msg='Данные восстановлены'
            self.toast(msg)
        except Exception as e:self.alert('Ошибка файла. '+str(e))

def run():
    app=QApplication(sys.argv)
    app.setStyle('Fusion')
    window=Window(Store())
    def error(kind,value,tb):
        with open(window.store.home/'errors.txt','a',encoding='utf8') as f:traceback.print_exception(kind,value,tb,file=f)
        window.alert('Не удалось выполнить действие. Подробности в errors.txt.')
    sys.excepthook=error
    window.show()
    marker=os.environ.pop('CM_READY',None)
    if marker and Path(marker).resolve()==Path(__file__).resolve().parents[1]/'.ready':
        QTimer.singleShot(1000,lambda:Path(marker).touch())
        if window.store.pref.get('attempted')==VERSION:
            QTimer.singleShot(1500,lambda:window.toast('Chinese Master обновлён до '+VERSION))
    window.updates.start()
    return app.exec()

if __name__=='__main__':run()

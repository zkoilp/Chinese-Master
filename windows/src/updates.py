from ui import *
import release
import os, sys, subprocess, ctypes, threading, time
from datetime import datetime
from pathlib import Path

class Updates(QObject):
    changed=Signal()
    result=Signal(str,object)
    def __init__(self,w):
        super().__init__(w)
        self.w=w
        self.store=w.store
        self.auto=self.store.pref.get('auto_update','1')=='1'
        self.status='Проверяем обновления…'
        self.latest=self.store.pref.get('latest_version','—')
        self.notes=self.store.pref.get('release_notes','')
        self.progress=-1
        self.busy=False
        self.ready=None
        self.result.connect(self.receive)
        self.timer=QTimer(self)
        self.timer.timeout.connect(self.safe_install)

    def start(self):
        QTimer.singleShot(100,self.check)

    def work(self,fn):
        def task():
            try:fn()
            except Exception as e:
                try:self.result.emit('error',str(e))
                except RuntimeError:pass
        threading.Thread(target=task,daemon=True).start()

    def check(self,manual=False):
        if self.busy:return
        self.busy=True
        self.ready=None
        self.progress=-1
        self.manual=manual
        self.status='Проверяем обновления…'
        self.changed.emit()
        self.work(lambda:self.result.emit('latest',release.latest()))

    def receive(self,kind,value):
        if kind=='failed':return self.failed()
        if kind=='latest':
            self.latest,self.notes=value
            self.store.option('checked_at',datetime.now().strftime('%d.%m.%Y %H:%M'))
            self.store.option('latest_version',self.latest)
            self.store.option('release_notes',self.notes)
            self.busy=False
            if release.version(self.latest)<=release.version(release.VERSION):
                self.status='Установлена последняя версия'
            else:
                self.status='Доступна новая версия'
                self.w.toast(self.status+' · '+self.latest)
                self.changed.emit()
                if self.manual or (self.auto and self.store.pref.get('attempted')!=self.latest):
                    self.busy=True
                    self.progress=0
                    self.status='Загрузка обновления…'
                    self.work(lambda:self.result.emit('ready',release.download(
                        self.store.home,self.latest,lambda n:self.result.emit('percent',n))))
        elif kind=='percent':
            self.progress=value
        elif kind=='ready':
            self.busy=False
            self.ready=value
            self.status='Доступна новая версия · готова к установке'
            self.w.toast('Обновление готово · установка в режиме ожидания')
            self.since=time.monotonic()
            self.timer.start(3000)
        elif kind=='installed':
            self.store.db.close()
            QApplication.quit()
            return
        elif kind=='error':
            self.status=('Не удалось проверить обновления' if self.progress<0 else
                         'Не удалось загрузить или проверить пакет')
            self.busy=False
            self.ready=None
            self.progress=-1
        self.changed.emit()

    def safe_install(self):
        if not self.ready or not self.auto or time.monotonic()-self.since<45:return
        if QApplication.activeModalWidget() or QApplication.activePopupWidget():return
        if self.w.current_page not in ('Обзор','Настройки'):return
        class Idle(ctypes.Structure):
            _fields_=[('size',ctypes.c_uint32),('tick',ctypes.c_uint32)]
        info=Idle(8,0)
        if ctypes.windll.user32.GetLastInputInfo(ctypes.byref(info)) and (
            ctypes.windll.kernel32.GetTickCount()-info.tick)&0xffffffff >= 45000:
            self.install()

    def install(self):
        if self.busy or not self.ready:return
        self.timer.stop()
        self.status='Установка обновления…'
        self.busy=True
        self.changed.emit()
        self.w.setEnabled(False)
        try:
            self.store.db.commit()
            self.store.backup(self.store.home/datetime.now().strftime('before-update-%Y%m%d-%H%M%S.sqlite'))
            self.store.option('attempted',self.latest)
            self.work(self.launch)
        except Exception:self.failed()

    def failed(self):
        self.w.setEnabled(True)
        self.busy=False
        self.status='Установка не удалась · сохранена текущая версия'
        self.changed.emit()

    def launch(self):
        try:
            release.verify(self.ready,self.latest)
            kernel=ctypes.windll.kernel32
            kernel.CreateEventW.restype=ctypes.c_void_p
            pid=str(os.getpid())
            event=ctypes.c_void_p(kernel.CreateEventW(None,True,False,'Local\\ChineseMasterReady'+pid))
            if not event.value:raise OSError()
            try:
                proc=subprocess.Popen([str(self.ready),'--update',pid],cwd=str(self.ready.parent))
                if kernel.WaitForSingleObject(event,15000)!=0:
                    if proc.poll() is None:proc.kill()
                    raise TimeoutError()
            finally:kernel.CloseHandle(event)
            self.result.emit('installed',None)
        except Exception:self.result.emit('failed',None)

    def toggle(self,v):
        self.auto=v
        self.store.option('auto_update',int(v))
        if v and not self.ready:self.check()

    def show_notes(self):
        d=QMessageBox(self.w)
        d.setWindowTitle('Что нового · '+self.latest)
        d.setTextFormat(Qt.PlainText)
        d.setText(self.notes[:1500] or 'Описание доступно на GitHub.')
        more=d.addButton('На GitHub',QMessageBox.ActionRole)
        d.addButton('Закрыть',QMessageBox.RejectRole)
        d.exec()
        if d.clickedButton()==more:QDesktopServices.openUrl(QUrl(release.REPO+'/releases/latest'))


class UpdatePanel(QFrame):
    def __init__(self,u):
        super().__init__()
        self.u=u
        self.info=label('','muted')
        self.state=label('')
        self.progress=QProgressBar()
        self.progress.setFixedHeight(22)
        self.progress.setAlignment(Qt.AlignCenter)
        self.progress.setStyleSheet('QProgressBar{border:0;border-radius:10px;background:rgba(127,140,135,40)}QProgressBar::chunk{background:rgba(49,184,124,145);border-radius:10px}')
        self.auto=Switch('Автоматические обновления')
        self.auto.setChecked(u.auto)
        self.auto.toggled.connect(u.toggle)
        self.check=btn('Проверить обновления',lambda:u.check(True))
        self.install=btn('Установить и перезапустить',u.install,'main')
        layout=QVBoxLayout(self)
        layout.setContentsMargins(0,0,0,0)
        for widget in (self.info,self.auto,self.state,self.progress,
                       line(self.check,btn('Что нового',u.show_notes)),self.install):
            layout.addWidget(widget)
        u.changed.connect(self.refresh)
        self.refresh()

    def refresh(self):
        u=self.u
        self.info.setText('Текущая версия  '+release.VERSION+'     ·     Последняя  '+u.latest+
                          '     ·     Проверка  '+u.store.pref.get('checked_at','—'))
        self.state.setText(u.status)
        self.progress.setVisible(u.progress>=0)
        self.progress.setValue(u.progress)
        self.check.setEnabled(not u.busy)
        self.install.setEnabled(bool(u.ready) and not u.busy)


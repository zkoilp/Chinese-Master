"""Isolated Windows integration checks. Run with windows/runtime/python.exe."""
import tempfile, os, sys, shutil, subprocess, sqlite3, io
from pathlib import Path
from unittest.mock import patch
import release
from main import Window, Store, QApplication, UpdatePanel
from PySide6.QtTest import QTest

os.environ['QT_QPA_PLATFORM']='offscreen'
app=QApplication([])
setup=Path('out/Chinese-Master-'+release.VERSION+'-x64.exe').resolve()
release.verify(setup,release.VERSION)
assert release.version('1.10.0')>release.version('1.9.9')
assert release.version('1.8.0+build.2')==release.version('1.8.0')
for s in ('1.8','1.8.0-rc.2','01.1.1','../1.2.3'):
    try:release.version(s)
    except ValueError:continue
    raise AssertionError(s)
with tempfile.TemporaryDirectory() as temp:
    root=Path(temp).resolve()
    os.environ['LOCALAPPDATA']=str(root)
    store=Store()
    store.option('level',2)
    a=store.level('w')[0]
    store.grade(a,5,'cards')
    with store.db:store.update(a,note='你好',favorite=True)
    w=Window(store)
    w.show()
    w.settings()
    u=w.updates
    with patch.object(release,'fetch',side_effect=OSError('offline')):
        u.check()
        QTest.qWait(500)
        assert not u.busy and 'Не удалось' in u.status
    assert w.area.findChild(UpdatePanel)
    for dark in (1,0):
        store.option('dark',dark)
        w.apply()
        w.resize(1240,820)
        w.area.verticalScrollBar().setValue(450)
        QTest.qWait(300)
        w.grab().save('out/settings-'+str(dark)+'.png')
    cap=w.centralWidget().caption
    cap.maximize.click()
    QTest.qWait(100)
    assert w.isMaximized()
    cap.maximize.click()
    assert not w.isMaximized()
    store.backup(root/'copy.sqlite')
    expected=store.stat(a).copy()
    w.close()
    store.db.close()
    class Stream(io.BytesIO):
        headers={'Content-Length':'9999999'}
    def read(url):
        return Stream(b'partial')
    def complete(url):
        ext=url.split('.exe')[-1]
        data=Path(str(setup)+ext).read_bytes()
        f=Stream(data)
        f.headers={'Content-Length':str(len(data))}
        return f
    with patch.object(release,'VERSION','1.7.1'):
        with patch.object(release,'fetch',side_effect=lambda url:complete(url) if not url.endswith('.exe') else read(url)):
            try:release.download(root,setup.name.removeprefix('Chinese-Master-').removesuffix('-x64.exe'),lambda x:None)
            except EOFError:pass
            else:raise AssertionError()
            assert not list((root/'updates').iterdir())
        with patch.object(release,'fetch',side_effect=complete):
            path=release.download(root,setup.name.removeprefix('Chinese-Master-').removesuffix('-x64.exe'),lambda x:None)
        with path.open('ab') as f:f.write(b'bad')
        try:release.verify(path,release.VERSION)
        except ValueError:pass
        else:raise AssertionError()
        path.with_suffix('.exe.sig').write_bytes(b'bad')
        try:release.verify(path,release.VERSION)
        except subprocess.CalledProcessError:pass
        else:raise AssertionError()
    print('network, interrupted transfer, signature, digest, UI OK',flush=True)
    # Start the real installer without writing user shortcuts.
    proc=subprocess.Popen([str(setup),'--portable'])
    try:
        code=proc.wait(timeout=120)
        if code:
            for log in root.rglob("*.txt"):
                if log.name in ("errors.txt","install-error.txt"):print(log.read_text(encoding="utf-8-sig"))
            for entry in root.glob("Programs/Chinese Master/*/src/main.py"):
                subprocess.run([entry.parents[1]/"runtime/python.exe","-B","-X","utf8","-c","from main import *; app=QApplication([]);w=Window(Store());w.show();app.processEvents()"],timeout=30)
        assert code==0,code
        target=next((root/'Programs/Chinese Master').glob('*/Chinese Master.exe'))
        assert (target.parent/'src/VERSION').read_text().strip()==release.VERSION
        check=Store()
        assert check.stat(a)==expected and check.pref['level']=='2'
        assert check.db.execute('select count(*) from events').fetchone()[0]==1
        check.db.close()
    finally:
        if proc.poll() is None:proc.kill()
        subprocess.run(['powershell.exe','-NoProfile','-Command',
            "Get-Process -Name 'Chinese Master' -ErrorAction SilentlyContinue | Where-Object {$_.Path -like ($env:LOCALAPPDATA+'\\Programs\\Chinese Master\\*')} | Stop-Process -Force"])
        QTest.qWait(600)
print('installation and profile OK')




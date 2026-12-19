from main import *
from writing import Pad,match
from PySide6.QtTest import QTest
import tempfile,time
app=QApplication([])
if app.platformName()=='offscreen':
    for name in ['NotoSansSC-VF.ttf','NotoSerifSC-VF.ttf','msyh.ttc']:
        QFontDatabase.addApplicationFont('C:/Windows/Fonts/'+name)
tmp=tempfile.TemporaryDirectory()
root=Path(tmp.name)
s=Store(root)
from practice import series_for
vocab={a['x'] for a in s.data.values() if a['k']=='w'}
topics=[a for a in s.catalog.values() if a.get('drills')]
assert len(topics)==822
for a in topics:
    gap,fix=a['drills']
    phrases={2:a['ex'][0],1:gap['example'],5:fix['example']}
    assert len({norm(e[0]) for e in phrases.values()})==3,a['id']
    for start in phrases:
        questions=list(series_for(a,start,[],vocab))
        assert len(questions)==3 and questions[0][0]==start
        for kind,step,q in questions:
            zh,py,ru=phrases[kind]
            assert zh and py and ru and zh in q[-1],a['id']
            if kind==1:assert q[1].replace('＿＿',q[2])==zh and '＿＿' in q[1]
            if kind==5:assert norm(q[1])!=norm(q[2]) and sorted(norm(q[1]))==sorted(norm(q[2]))
            if kind!=1:assert norm(q[2])==norm(zh)
print('Verified all grammar series',len(topics))
w=Window(s)
w.show()
errors=[]
sys.excepthook=lambda *args:(traceback.print_exception(*args),errors.append(traceback.format_exception(*args)))
def check():
    app.processEvents()
    if errors:raise AssertionError(errors)
def click(text):
    check()
    buttons=[b for b in w.area.widget().findChildren(QPushButton) if b.text()==text or b.accessibleName()==text]
    assert buttons,text
    buttons[0].click()
    check()
for i in range(9):
    w.level.setCurrentIndex(i)
    print(i+1,[(k,len(s.level(k)),sum(bool(a['ex']) for a in s.level(k))) for k in KINDS])
    for k in KINDS:
        a=s.level(k)[0]
        w.detail(a)
        check()
    assert any(a.get('info') for a in s.level('g'))
w.level.setCurrentIndex(0)
assert len(s.data)==14681
words=[a for a in s.data.values() if a['k']=='w']
topics=[a for a in s.data.values() if a['k']=='g']
assert len(words)==11000 and len(topics)==593
for a in topics:
    assert len(a['info'])==4 and all(a['info']) and len(a['ex'])>=2
    assert a['original'] and all(zh and p and ru for zh,p,ru in a['ex'])
for a in words:
    assert a['r'] and a['p'] and a['ex']
    for zh,p,ru in a['ex']:
        assert a['x'] in zh and a['p'].split('/')[0] in p and ru
for i in [71,149,245,340,410,460,593]:
    a=s.data['g'+str(i)]
    w.detail(a)
    check()
    click('Примеры из программы HSK на китайском')
    assert any(e.isReadOnly() and not e.isHidden() for e in w.area.widget().findChildren(QTextEdit))
    click('Примеры из программы HSK на китайском')
    w.begin([a],1,3)
    assert w.queue[0][1][2] in {ex[0] for ex in a['ex']}
    check()
print('Checked all words, grammar and examples')
for b in w.nav.values():
    b.click()
    check()
    QTest.qWait(170)
    check()
    w.grab()
for k in ('w','g'):
    w.library(k)
    click('Открыть')
    click('☆ В избранное')
    click('‹  К списку')
    check()
a=s.level('w')[0]
w.detail(a)
click('Запомнил  →')
for i in range(4):
    w.begin([a],1,-1,i,bool(i%2))
    if i%2:w.area.widget().findChild(QLineEdit).setText('ответ')
    click('Открыть ответ')
    click('Помню')
    click('На главную')
g=s.data['g4']
for i in range(7):
    w.begin([g],1,i)
    ans=w.queue[0][1][2]
    if i==0:click(ans)
    elif i==2:
        from practice_ui import SentencePieces
        pieces=w.area.widget().findChild(SentencePieces)
        pieces.keys[0].click()
        pieces.keys[0].click()
        assert not pieces.order
        for word in g.get('parts') or __import__('practice').tokens(ans,{x['x'] for x in s.data.values() if x['k']=='w'}):
            j=next(j for j,t in enumerate(pieces.options) if word==t and j not in pieces.order)
            pieces.keys[j].click()
        click('Проверить')
    else:
        w.area.widget().findChild(QLineEdit).setText(ans)
        click('Проверить')
    assert w.done[0][4]==4
    click('Дальше')
    check()
w.begin([a,g],2,-2,minutes=1,exam=True)
click(w.queue[0][1][2])
w.deadline=time.monotonic()-1
QTest.qWait(400)
check()
assert not w.timer.isActive()
h=s.level('h')[0]
dialog=Writing(w,h)
dialog.show()
p=dialog.findChild(Pad)
p.play()
QTest.qWait(200)
p.reset()
for path in p.ref:
    def pt(t):return QPoint(*[round(i*390/1024) for i in t])
    QTest.mousePress(p,Qt.LeftButton,pos=pt(path[0]))
    for xy in path[1:]:QTest.mouseMove(p,pt(xy))
    QTest.mouseRelease(p,Qt.LeftButton,pos=pt(path[-1]))
check()
next(b for b in dialog.findChildren(QPushButton) if b.text()=='Проверить').click()
check()
print([t.text() for t in dialog.findChildren(QLabel)])
assert s.stat(h)['run']==1
dialog.close()
s.backup(root/'copy.sqlite')
s.grade(a,1,'Тест')
assert s.stat(a)['run']==0
s.restore(root/'copy.sqlite')
assert s.stat(a)['run']==6
for ext,body in [('csv','id,k,l,x,p,r\nlocal,w,1,茶,chá,чай'),('json','[{"id":"local","r":"чай!"}]')]:
    path=root/('test.'+ext)
    path.write_text(body,encoding='utf8')
    s.import_data(path)
w.level.setCurrentIndex(1)
assert len(s.units)==15 and sum(len(u['w']) for u in s.units)==214
assert len(s.level('w'))==200 and len(s.level('g'))==78
assert set(w.nav)=={'Обзор','Слова','Грамматика','Предложения','Карточки','Словарь','История','Настройки'}
w.progress_card.go.click()
click('Смотреть всю программу курса')
click('Слова')
w.choose_path()
click('Учиться по урокам')
for i,u in enumerate(s.units):
    w.lesson('w',i)
    check()
    assert w.area.widget().findChild(QListWidget).count()==len(u['w'])
    click('Начать карточки')
    assert len(w.deck)==len(u['w']) and all(z['unit']==i for z in w.deck)
    click('Завершить')
    click('Вернуться к уроку')
    click('Грамматика   3')
    click('Начать упражнения')
    assert len(w.queue)==9 and w.steps==[(2,1),(1,2),(5,3)]*3 and all(a['unit']==i and a['k']=='g' for a,q in w.queue)
    check()
w.lesson('w',0)
w.area.widget().findChildren(QComboBox)[0].setCurrentIndex(12)
check()
assert s.pref['unit2']=='12'
click('Открыть')
click('Запомнил  →')
click('‹  К списку')
assert w.area.widget().findChild(QListWidget).currentRow()==1
w.area.widget().findChildren(QComboBox)[1].setCurrentIndex(3)
click('Начать карточки')
assert len(w.deck)==1
click(w.short_answer(w.deck[0]))
click('Дальше')
click('Вернуться к уроку')
w.lesson('g',14)
click('Открыть')
click('Повторить позже')
click('‹  К списку')
assert s.stat(s.units[14]['g'][0])['bad']==1
w.resize(1366,768)
w.library('w')
check()
panel=w.area.widget().findChild(QScrollArea)
table=w.area.widget().findChild(QTableView)
search=w.area.widget().findChild(QLineEdit)
assert table.model().rowCount()==200
for term in ('爱好','aihao','нравиться'):
    search.setText(term)
    check()
    assert table.model().rowCount()
search.setText('爱好')
assert table.model().rowCount()==1
assert panel.geometry().right()<panel.parent().width()
chosen=table.model().rows[0]
click('Запомнил')
assert s.stat(chosen)['run']>=1
search.setText('qqqqqqqq')
check()
assert not table.model().rowCount()
search.clear()
check()
for width in (1024,1280,1366,1920,2560,900,1366):
    w.resize(width,768)
    QTest.qWait(30)
    assert panel.geometry().right()<panel.parent().width()
w.toggle_rail()
check()
assert w.small
w.toggle_rail()
check()
click('Сетка')
from tiles import Tiles
tiles=w.area.widget().findChild(Tiles)
assert tiles.isVisible()
tiles.setCurrentIndex(tiles.model().index(3,0))
check()
assert table.currentIndex().row()==3
click('Список')
w.home()
from dashboard import BentoGrid
for width in (1235,1024,512,1366):
    w.resize(width,768)
    QTest.qWait(70)
    grid=w.area.widget().findChild(BentoGrid)
    rects=[c.geometry() for row in grid.rows for c in row]+[c.geometry() for c in grid.side]
    assert all(grid.rect().contains(r) for r in rects),(grid.rect(),rects)
    assert not any(r.intersects(other) for i,r in enumerate(rects) for other in rects[i+1:])
print('Checked catalog, grading, tiles and bento grid')

w.level.setCurrentIndex(2)
assert not any('Выбрать урок' in b.text() for b in w.area.widget().findChildren(QPushButton))
print('Checked all 15 lessons')


s2=Store(root)
assert s2.data['local']['r']=='чай!' and s2.stat(a)['run']==6
assert s2.stat(chosen)['run']>=1
s2.db.close()
w.choose_path()
click('Учиться по урокам')
click('Начать карточки')
initial={z['id'] for z in w.deck}
assert initial=={a['id'] for a in s.units[0]['w']}
def answer(correct):
    options=[b.accessibleName() for b in w.area.widget().findChildren(QPushButton) if b.accessibleName()]
    assert len(set(options))==4
    expected=w.short_answer(w.deck[w.position])
    assert expected in options
    click(expected if correct else next(t for t in options if t!=expected))
for j in range(6):
    answer(False)
    click('Дальше' if j<5 else 'Начать заново')
assert w.round_number==2 and not w.misses and w.position==0 and initial=={z['id'] for z in w.deck}
for j in range(len(initial)):
    answer(j>=5)
    click('Дальше')
assert len(w.misses)==5 and w.round_number==2
click('Вернуться к уроку')
from penmanship import AutoWriting,character_map
glyphs=character_map(s)
assert all(x in glyphs or x in 'AI3D·' for z in s.catalog.values() if z['k']=='w' for x in z['x'])
w.library('',query='帮忙')
check()
auto=w.area.widget().findChild(AutoWriting)
assert auto.pad.timer.isActive()
auto.pad.frame=len(auto.pad.ref)*17+15
QTest.qWait(120)
assert auto.index==1 and auto.pad.timer.isActive()
from player import StrokePlayer,FRAMES
def verify_player():
    player=app.activeModalWidget()
    try:
        assert isinstance(player,StrokePlayer) and player.clock.isActive()
        assert not auto.pad.timer.isActive()
        player.toggle.click()
        frame=player.pad.frame
        QTest.qWait(120)
        assert not player.clock.isActive() and player.pad.frame==frame
        player.start.click()
        player.toggle.click()
        player.next.click()
        assert player.pad.frame==FRAMES
        QTest.keyClick(player,Qt.Key_Right)
        assert player.pad.frame==FRAMES*2
        player.prev.click()
        assert player.pad.frame==FRAMES
        QTest.keyClick(player,Qt.Key_Space)
        QTest.qWait(140)
        assert player.pad.frame>FRAMES
        player.toggle.click()
        for _ in range(len(player.pad.ref)):player.next.click()
        assert player.index==1
        while player.next.isEnabled():player.next.click()
        assert player.end()
        player.toggle.click()
        assert player.index==0 and player.clock.isActive()
    finally:
        if player:player.reject()
QTimer.singleShot(100,verify_player)
auto.open_player.click()
check()
assert auto.pad.timer.isActive() and not app.activeModalWidget()
print('Checked stroke player, pause, steps, replay and close')
for term in ['bangmang','помогать']:
    w.area.widget().findChild(QLineEdit).setText(term)
    check()
    assert w.area.widget().findChild(QTableView).model().rowCount()>0
with s.db:s.update(chosen,note='Заметка',fav=True,list='Список')
backup=s.reset_progress()
assert not s.db.execute('select count(*) from events').fetchone()[0]
assert s.stat(chosen)==dict(note='Заметка',fav=True,list='Список')
assert s.data['local']['r']=='чай!'
s.restore(backup)
assert s.stat(chosen)['run']>=1
print('Checked deck limits, automatic strokes, reset and recovery')
w.home()
check()
from practice import make
for level,count in enumerate([15,15,18,20],1):
    w.level.setCurrentIndex(level-1)
    assert len(s.units)==count
    for i,unit in enumerate(s.units):
        assert unit['w'] and unit['g']
        w.start_cards(unit['w'])
        assert sorted(z['id'] for z in w.deck)==sorted(z['id'] for z in unit['w'])
        check()
        for word in unit['w']:
            assert word['l']==level and word['unit']==i
            assert len(w.short_answer(word))<=30
        for rule in unit['g']:
            for task in [1,2,5]:
                q=make(rule,task,unit['g'],set())
                assert q and q[2]==(rule['focus'] if task==1 else ''.join(rule['parts']))
                if task==5:assert q[1]!=q[2] and sorted(q[1])==sorted(q[2])
    w.lesson('g',count-1)
    check()
    w.area.widget().findChildren(QComboBox)[1].setCurrentIndex(2)
    click('Начать упражнения')
    assert w.task==5 and len(w.queue)==3*len(s.units[-1]['g'])
print('Checked 68 lessons and 687 grammar exercises')

for lv in [1,2,3,4,5]:
    w.level.setCurrentIndex(lv-1)
    w.cards()
    check()
    if lv==2:w.grab().save('screen171.png')
    if lv<=4:
        longest=max(range(len(s.units)),key=lambda i:len(s.units[i]['w']))
        click(f'Урок {longest+1}')
        assert len(w.deck)==len(s.units[longest]['w'])
        assert all(z['l']==lv and z['unit']==longest for z in w.deck)
w.level.setCurrentIndex(1)
w.lesson('g',1)
click('Начать упражнения')
from practice_ui import SentencePieces
p=w.area.widget().findChild(SentencePieces)
p.keys[0].click()
check()
def back():
    app.activeModalWidget().accept()
QTimer.singleShot(100,back)
click('←  Назад к правилу')
assert p.order==[0] and not w.done
w.grab().save('task171.png')
p.keys[0].click()
assert not p.order
w.lesson('w',0)
click('Открыть')
check()
w.grab().save('word171.png')
w.cards()
click('Урок 1')
click('Завершить')
click('Вернуться к карточкам')
assert 'deck_2_0' not in s.pref
click('Урок 1')
for j in range(6):
    answer(False)
    click('Дальше' if j<5 else 'Начать заново')
assert 'deck_2_0' not in s.pref
for j in range(len(w.deck)):
    answer(True)
    click('Дальше')
click('Вернуться к карточкам')
s.load()
assert s.pref['deck_2_0']=='1'
assert 'deck_1_0' not in s.pref
QTest.qWait(400)
w.grab().save('passed171.png')
print('UI 171 OK')

w.close()
s.db.close()
tmp.cleanup()
print('OK')






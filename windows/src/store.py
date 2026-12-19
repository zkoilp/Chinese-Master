import csv, gzip, json, sqlite3, os, unicodedata, re, math
from datetime import date, timedelta, datetime
from pathlib import Path

ROOT = Path(__file__).parent
KINDS = {'h':'Иероглифы','w':'Слова','g':'Грамматика'}

def norm(s):
    return re.sub(r'[^а-яa-z0-9一-鿿]', '', unicodedata.normalize('NFD',s.lower().replace('й','и').replace('ё','е')))

def day(n=0):
    return (date.today()+timedelta(days=n)).isoformat()

def read_file(path):
    with open(path,encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f)) if str(path).lower().endswith('.csv') else json.load(f)
    if not isinstance(rows,list) or not rows:
        raise ValueError('Ожидается непустой список записей')
    return rows

class Store:
    def __init__(self,folder=None):
        self.home=Path(folder or Path(os.environ['LOCALAPPDATA'])/'Chinese Master')
        self.home.mkdir(exist_ok=True,parents=True)
        self.path=self.home/'progress.sqlite'
        self.db=sqlite3.connect(self.path)
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS state(id TEXT PRIMARY KEY, payload TEXT);
        CREATE TABLE IF NOT EXISTS events(dt TEXT,id TEXT,grade INT,mode TEXT);
        CREATE TABLE IF NOT EXISTS extra(id TEXT PRIMARY KEY, payload TEXT);
        CREATE TABLE IF NOT EXISTS prefs(key TEXT PRIMARY KEY,value TEXT);
        """)
        self.load()

    def load(self):
        self.pref=dict(self.db.execute('select * from prefs'))
        self.state={i:json.loads(v) for i,v in self.db.execute('select * from state')}
        with gzip.open(ROOT/'course.gz','rt',encoding='utf8') as f:
            self.data={a['id']:a for a in json.load(f)}
        imported=set()
        for i,v in self.db.execute('select * from extra'):
            imported.add(i)
            user=json.loads(v)
            base=self.data.get(i,{})
            if 'ex' in user and user['ex']!=base.get('ex'):
                user.pop('src',None)
            self.data[i]=user
        for a in self.data.values():
            a['search']=norm(' '.join(a[k] for k in ('x','p','r')))

        pack=json.loads((ROOT/'books17.json').read_text(encoding='utf8'))
        self.drills=pack['drills']
        for key,drills in self.drills.items():
            if key in self.data and key not in imported:self.data[key]['drills']=drills
        self.phonetics=pack['phonetics']
        self.books=pack['books']
        self.strokes=pack['strokes']
        self.brief=pack['gloss']
        for key, in self.db.execute('select id from extra'):
            self.brief.pop(key,None)
        self.catalog=self.data.copy()
        for level,units in self.books.items():
            self.load_units(int(level),units)

    @property
    def units(self):
        return self.books.get(str(self.pref.get('level','1')),[])

    def load_units(self,level,units):
        for index,unit in enumerate(units):
            for kind in ('w','g'):
                for row,entry in enumerate(unit[kind]):
                    base=self.data.get(entry['id'],{})
                    item={'ex':[],**base,**entry,'k':kind,'l':level,'row':row,'unit':index}
                    if kind=='g' and entry['id'] in self.drills:
                        item['drills']=self.drills[entry['id']]
                    item['search']=norm(' '.join(item[k] for k in ('x','p','r')))
                    unit[kind][row]=item
                    self.catalog.setdefault(item['id'],item)

    def option(self,key,value):
        self.pref[key]=str(value)
        with self.db:self.db.execute('replace into prefs values(?,?)',(key,str(value)))

    def update(self,a,**fields):
        s=self.state.setdefault(a['id'],{})
        s.update(fields)
        self.db.execute('replace into state values(?,?)',(a['id'],json.dumps(s)))

    def stat(self,a):
        return self.state.get(a['id'],{})

    def grade(self,a,q,mode):
        s=self.stat(a)
        n=s.get('run',0)+1 if q>=3 else 0
        ef=s.get('ease',2.5)
        interval=1 if n<2 else 6 if n==2 else min(3650,round(s['interval']*ef))
        ef=max(1.3,ef+.1-(5-q)*(.08+(5-q)*.02))
        with self.db:
            self.update(a,run=n,interval=interval,ease=ef,due=day(interval),last=day(),
                        ok=s.get('ok',0)+int(q>=3),bad=s.get('bad',0)+int(q<3))
            self.db.execute('insert into events values (?,?,?,?)',
                (datetime.now().isoformat(' ',timespec='seconds'),a['id'],q,mode))

    def level(self,k=None):
        l=int(self.pref.get('level','1'))
        return [a for a in self.data.values() if (a['l']==l or (l>=7 and a['l']==7 and not a.get('single'))) and (not k or a['k']==k)]

    def import_data(self,path):
        rows=read_file(path)
        with self.db:
            for i,row in enumerate(rows,1):
                uid=row['id']
                if not isinstance(uid,str) or not uid:raise ValueError('Нужен строковый id')
                a=dict(p='',r='',ex=[],paths=[],info=[])
                a.update(self.data.get(uid,{}))
                a.pop('search',None)
                a.update(row)
                if 'ex' in row:
                    a.pop('src',None)
                a['l']=int(a['l'])
                if a['k'] not in KINDS or not 1<=a['l']<=9 or not a['x'] or not all(isinstance(a.get(j,''),str) for j in ('x','r','p','cat','parts','rad','pos','origin')):
                    raise ValueError('Строка '+str(i))
                for key in ('paths','ex','info'):
                    if isinstance(a[key],str):a[key]=json.loads(a[key] or '[]')
                    if not isinstance(a[key],list):raise ValueError(key)
                for e in a['ex']:
                    if not isinstance(e,list) or len(e)!=3 or not all(isinstance(t,str) for t in e):raise ValueError('Пример')
                if a['info'] and (len(a['info'])<4 or not all(isinstance(t,str) for t in a['info'])):raise ValueError('Урок')
                for stroke in a['paths']:
                    if len(stroke)<2 or any(not all(isinstance(v,(float,int)) and math.isfinite(v) and abs(v)<5000 for v in point) or len(point)!=2 for point in stroke):raise ValueError('Черта')
                self.db.execute('replace into extra values(?,?)',(uid,json.dumps(a)))
        self.load()
        return len(rows)

    def backup(self,path):
        if Path(path).resolve()==self.path.resolve():raise ValueError('Выберите другой файл')
        dest=sqlite3.connect(path)
        try:self.db.backup(dest)
        finally:dest.close()

    def restore(self,path):
        if Path(path).resolve()==self.path.resolve():raise ValueError('Это текущая база')
        src=sqlite3.connect(Path(path).resolve().as_uri()+'?mode=ro',uri=True)
        try:
            if src.execute('pragma integrity_check').fetchone()[0]!='ok':raise ValueError('Повреждённая копия')
            for table in ('prefs','state','events','extra'):src.execute('select * from '+table)
            before=self.home/('before-'+datetime.now().strftime('%Y%m%d%H%M%S')+'.sqlite')
            self.backup(before)
            src.backup(self.db)
            self.load()
        finally:src.close()

    def reset_progress(self):
        copy=self.home/('before-reset-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.sqlite')
        self.backup(copy)
        with self.db:
            self.db.execute('delete from events')
            self.db.execute('delete from state')
            for key,fields in self.state.items():
                keep={k:v for k,v in fields.items() if k in ('fav','note','list')}
                if keep:self.db.execute('insert into state values (?,?)',(key,json.dumps(keep)))
            self.db.execute("delete from prefs where key glob 'unit[1-4]' or key glob 'lesson_[1-9]' or key glob 'deck_*'")
        self.load()
        return copy

"""Дополнительные занятия по 新HSK教程 2. Основной каталог не меняется."""
from ui import *
from store import day
from practice import DIRS, shuffle

class Textbook:
    def book_link(self,kind='w'):
        if self.level.currentIndex()<4:
            self.add(btn(f'新 HSK {self.level.currentIndex()+1}    ·    Выбрать урок учебника    →',
                         lambda:self.lesson(kind),'main'))

    def lesson(self,kind='w',index=None,row=0):
        if self.level.currentIndex()>=4:
            return self.home()
        if index is None:
            index=int(self.store.pref.get('unit'+str(self.level.currentIndex()+1),'0'))
        units=self.store.units
        index=max(0,min(index,len(units)-1))
        unit=units[index]
        self.store.option('unit'+str(self.level.currentIndex()+1),index)
        self.page(('Слова' if kind=='w' else 'Грамматика')+f'   /   Уроки HSK {self.level.currentIndex()+1}')
        picker=combo([f"Урок {i}    ·    {u['title']}   ·   {u['py']}" for i,u in enumerate(units,1)])
        picker.setCurrentIndex(index)
        picker.currentIndexChanged.connect(lambda i:self.lesson(kind,i))
        self.add(line(picker,btn('Весь уровень',lambda:self.library(kind))))
        self.add(label(unit['py'],'pin'))
        self.add(line(label(unit['ru'],'sub'),None,label('Учебник   ·   стр. '+str(unit['page']),'muted')))
        def tab(k,title):
            return btn(title+'   '+str(len(unit[k])),lambda:self.lesson(k,index),'main' if k==kind else '')
        self.add(line(tab('g','Грамматика'),tab('w','Слова')))
        items=unit[kind]
        state=self.store.stat
        seen=[a for a in items if state(a).get('last')]
        due=[a for a in seen if state(a)['due']<=day()]
        fresh=[a for a in items if a not in seen]
        self.add(label(f'Пройдено   {len(seen)} из {len(items)}     ·     Новых   {len(fresh)}     ·     К повторению   {len(due)}','muted'))
        view=QListWidget()
        view.setMinimumHeight(155)
        view.setItemDelegate(LessonRows(view))
        view.setUniformItemSizes(True)
        for a in items:
            mark='↻' if a in due else '✓' if a in seen else '·'
            pin='' if self.hidepin or kind=='g' else '     '+a['p']
            text=mark+'     '+a['x']+pin+'     '+a['r']
            it=QListWidgetItem(text)
            it.setToolTip(text)
            it.setData(Qt.UserRole,(mark,a['x'],pin.strip(),a['r']))
            view.addItem(it)
        view.setCurrentRow(row)
        def open_row(*_):
            if view.currentRow()>=0:self.detail(items[view.currentRow()])
        view.itemActivated.connect(open_row)
        if kind=='w':
            selection=combo([f'Все слова ({len(items)})',f'Новые ({len(fresh)})',
                             f'К повторению ({len(due)})',f'Все пройденные ({len(seen)})'])
            def run():
                seq=[items,fresh,due,seen][selection.currentIndex()]
                if not seq:return self.alert('В этой группе пока нет слов. Выберите другую группу.')
                self.start_cards(shuffle(seq),lambda:self.lesson('w',index))
            self.add(line(selection,btn('Начать карточки',run,'main')))
        else:
            self.add(label(f'{len(items)*3} заданий · по 3 на тему. С чего начнём?', 'muted'))
            formats=combo(['Собрать предложение','Вставить пропущенное слово','Найти и исправить ошибку'])
            self.add(line(formats,btn('Начать упражнения',lambda:self.begin(items,len(items),[2,1,5][formats.currentIndex()],series=True),'main')))
        self.add(view,1)
        self.add(line(btn('Открыть',open_row,'main'),None,label('Двойной щелчок открывает запись','muted')))

    def back_to_unit(self,a):
        self.lesson(a['k'],a['unit'],a['row'])

    def advance_unit(self,a):
        items=self.store.units[a['unit']][a['k']]
        if a['row']+1<len(items):
            self.detail(items[a['row']+1])
        else:
            self.back_to_unit(a)


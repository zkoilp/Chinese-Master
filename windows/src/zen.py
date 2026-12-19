"""Shared Modern Zen palette, typography and vector glyphs."""
from PySide6.QtCore import *
from PySide6.QtGui import *
from PySide6.QtWidgets import *
from types import SimpleNamespace
SPACE=(4,8,12,16,20,24,32,40,48)
LIGHT='E4E7EC F5F5FB FFFFFF 108653 116543 EAF7F4 C5F0DC 151515 62656B 84918A E8ECE9 D5A65B 38875C C58B35 C65B5B FFFFFF A43939 356549 CBD7D1 DAB9AD'
DARK='141C19 18221E 1D2924 79D4AB 9AE4C2 263E34 2E4C40 ECF5EF B2C4BA 94A79D 32463D E0B876 75DCA0 E6B264 ED8989 10241B FBA5A5 A4DEB5 465B52 73594A'
keys='bg rail paper jade hover soft active ink sub faint edge gold good warn bad on error success guide grid'.split()
C=SimpleNamespace()
def palette(dark):
    vars(C).update(zip(keys,['#'+v for v in (DARK if dark else LIGHT).split()]))
palette(False)
def chinese(size):
    return f"font: {size}px "+("'Noto Serif SC','SimSun'" if size>=44 else "'Noto Sans SC','Microsoft YaHei UI'")+";"
def style(dark):
    palette(dark)
    return f"""
    QWidget {{color:{C.ink};font:14px 'Inter','Segoe UI','Noto Sans SC','Microsoft YaHei UI';selection-background-color:{C.jade};selection-color:{C.on}}}
    QMainWindow,QScrollArea,QWidget#page,QDialog {{background:{C.bg};border:none}}
    QScrollArea#rail,QFrame#rail {{background:{C.rail};border:none}}
    QFrame#rail {{border-right:1px solid {C.edge}}}
    QLabel {{background:transparent;border:none}}
    QLabel#title {{font-size:31px;font-weight:600}}
    QLabel#section {{font-size:21px;font-weight:600}}
    QLabel#sub {{font-size:17px;font-weight:600}}
    QLabel#muted,QLabel#group {{font-size:13px;color:{C.sub}}}
    QLabel#group {{font-size:11px;letter-spacing:1px;font-weight:600;padding:8px 8px 4px}}
    QLabel#pin {{font-size:17px;color:{C.jade}}}
    QPushButton#seal {{background:{C.jade};color:{C.on};border-radius:10px;padding:0;min-height:36px;font:25px 'Noto Serif SC','SimSun'}}
    QLabel#badge,QLabel#toast,QLabel#right,QLabel#wrong {{background:{C.soft};color:{C.success};padding:8px 12px;border-radius:8px;font-weight:600}}
    QLabel#toast {{background:{C.ink};color:{C.paper}}}
    QLabel#wrong {{color:{C.error};background:{C.rail}}}
    QFrame#box,QListWidget,QTableView,QComboBox,QSpinBox,QLineEdit,QTextEdit,QMenu,QComboBox QAbstractItemView {{
        background:{C.paper};border:1px solid {C.edge};border-radius:12px;outline:none}}
    QPushButton {{background:{C.soft};color:{C.hover};border:1px solid transparent;padding:0 12px;min-height:40px;border-radius:9px;font-weight:600}}
    QPushButton#nav,QPushButton#ghost {{background:transparent;color:{C.sub};font-weight:500;min-height:36px}}
    QPushButton#nav {{text-align:left;padding:0 8px}}
    QPushButton#nav[small="true"] {{text-align:center;padding:0}}
    QPushButton:hover,QPushButton#nav:hover,QPushButton#ghost:hover {{background:{C.active};color:{C.hover}}}
    QPushButton#nav:checked {{background:{C.active};color:{C.hover};font-weight:600}}
    QPushButton#main,QPushButton:pressed {{background:{C.jade};color:{C.on}}}
    QPushButton#main:hover {{background:{C.hover}}}
    QPushButton#main:pressed {{background:{C.success}}}
    QPushButton:disabled,QPushButton#main:disabled {{background:{C.edge};color:{C.sub}}}
    QPushButton[result="yes"]:disabled {{background:{C.active};border-color:{C.good}}}
    QPushButton[result="no"]:disabled {{background:{C.paper};border-color:{C.bad}}}
    QLineEdit,QSpinBox,QComboBox {{padding:0 12px;min-height:42px;border-radius:10px}}
    QTextEdit {{padding:12px}}
    QComboBox::down-arrow {{image:none}}
    QComboBox::drop-down {{width:28px;border:none}}
    QComboBox QAbstractItemView,QMenu {{padding:4px;selection-background-color:{C.active};selection-color:{C.ink}}}
    QComboBox QAbstractItemView::item,QMenu::item {{min-height:32px;padding:4px 12px;border-radius:6px}}
    QMenu::item:selected {{background:{C.active}}}
    QLineEdit:hover,QComboBox:hover,QTextEdit:hover {{border-color:{C.guide}}}
    QLineEdit:focus,QTextEdit:focus,QPushButton:focus,QSpinBox:focus,QComboBox:focus,QTableView:focus,QListWidget:focus {{border:1px solid {C.jade}}}
    QCheckBox,QRadioButton {{spacing:10px;min-height:32px}}
    QCheckBox::indicator {{width:18px;height:18px}}
    QCheckBox:focus,QRadioButton:focus {{color:{C.jade}}}
    QListWidget::item {{padding:14px;border-bottom:1px solid {C.edge}}}
    QListWidget::item:hover,QTableView::item:hover {{background:{C.soft}}}
    QListWidget::item:selected,QTableView::item:selected {{background:{C.active};color:{C.ink}}}
    QHeaderView {{background:{C.rail};border:none}}
    QHeaderView::section {{background:{C.rail};color:{C.sub};font-size:13px;font-weight:600;border:none;border-bottom:1px solid {C.edge};padding:12px}}
    QScrollBar:vertical {{width:9px;background:transparent}}
    QScrollBar:horizontal {{height:9px;background:transparent}}
    QScrollBar::handle {{background:{C.guide};border-radius:4px;min-height:28px;min-width:28px}}
    QScrollBar::handle:hover {{background:{C.faint}}}
    QScrollBar::add-line,QScrollBar::sub-line {{width:0;height:0}}
    QScrollBar::add-page,QScrollBar::sub-page {{background:transparent}}
    QProgressBar {{background:{C.edge};border:none;border-radius:4px;max-height:8px;min-height:8px}}
    QProgressBar::chunk {{background:{C.jade};border-radius:4px}}
    QToolTip {{background:{C.ink};color:{C.paper};border:none;padding:6px}}
    """
# Icons use a 24-unit view box and round strokes.
paths={
'home':'2 11 12 3 22 11|5 9 5 21 10 21 10 14 14 14 14 21 19 21 19 9',
'bell':'3 17 5 14 6 7 9 4 15 4 18 7 19 14 21 17 3 17|10 20 12 21 14 20|12 2 12 4',
'cap':'2 9 12 4 22 9 12 14 2 9|6 11 6 17 12 20 18 17 18 11|22 9 22 16',
'play':'6 3 20 12 6 21 6 3',
'grid':'3 3 10 3 10 10 3 10 3 3|14 3 21 3 21 10 14 10 14 3|3 14 10 14 10 21 3 21 3 14|14 14 21 14 21 21 14 21 14 14',
'pen':'4 20 5 15 17 3 21 7 9 19 4 20|14 6 18 10|13 21 21 21',
'book':'12 6 8 4 2 4 2 19 8 19 12 21 16 19 22 19 22 4 16 4 12 6 12 21',
'layers':'2 7 12 2 22 7 12 12 2 7|2 12 12 17 22 12|2 17 12 22 22 17',
'chat':'3 4 21 4 21 17 10 17 5 21 5 17 3 17 3 4|7 9 17 9|7 13 13 13',
'cards':'6 8 22 8 22 20 6 20 6 8|2 16 2 4 18 4|10 12 16 12',
'repeat':'3 11 3 9 6 6 20 6 16 2|20 6 16 10|21 13 21 15 18 18 4 18 8 22|4 18 8 14',
'test':'8 5 4 5 4 22 20 22 20 5 16 5|8 3 16 3 16 7 8 7 8 3|8 14 11 17 16 11',
'mark':'5 3 19 3 19 21 12 16 5 21 5 3',
'clock':'12 7 12 12 16 14',
'sliders':'3 6 7 6|11 6 21 6|3 12 14 12|18 12 21 12|3 18 6 18|10 18 21 18',
'menu':'3 4 21 4 21 20 3 20 3 4|9 4 9 20',
'search':'15 15 21 21',
'audio':'3 9 7 9 12 5 12 19 7 15 3 15 3 9|16 9 17 12 16 15|19 6 21 9 21 15 19 18',
'next':'9 5 16 12 9 19',
'star':'12 2 15 9 22 9 17 14 18 21 12 17 6 21 7 14 2 9 9 9 12 2'}
def icon(name,color=None):
    pix=QPixmap(72,72)
    pix.fill(Qt.transparent)
    p=QPainter(pix)
    p.setRenderHint(QPainter.Antialiasing)
    p.scale(3,3)
    p.setPen(QPen(QColor(color or C.sub),1.75,Qt.SolidLine,Qt.RoundCap,Qt.RoundJoin))
    for part in paths[name].split('|'):
        it=iter(map(int,part.split()))
        p.drawPolyline(QPolygonF([QPointF(x,y) for x,y in zip(it,it)]))
    for x,y,r in {'clock':[(12,12,9)],'search':[(10,10,7)],'sliders':[(9,6,2),(16,12,2),(8,18,2)]}.get(name,[]):
        p.drawEllipse(QPointF(x,y),r,r)
    p.end()
    return QIcon(pix)

def search_input(text=''):
    w=QLineEdit(text)
    w.addAction(icon('search'),QLineEdit.LeadingPosition)
    w.setPlaceholderText('Иероглиф, пиньинь или перевод')
    w.setClearButtonEnabled(True)
    w.setMinimumWidth(120)
    return w

def fade(widget):
    effect=QGraphicsOpacityEffect(widget)
    widget.setGraphicsEffect(effect)
    anim=QPropertyAnimation(effect,b'opacity',widget)
    anim.setDuration(175)
    anim.setStartValue(.55)
    anim.setEndValue(1.)
    anim.finished.connect(lambda:widget.setGraphicsEffect(None))
    anim.start()


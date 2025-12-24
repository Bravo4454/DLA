import sys
import hashlib
import base64
from PySide6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QPushButton, 
                               QLabel, QTextEdit, QFileDialog, QMessageBox, 
                               QHBoxLayout, QLineEdit, QProgressBar, QFrame, 
                               QTabWidget, QGridLayout, QGroupBox)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QPainter, QColor, QPen, QBrush, QPixmap, QImage

# --- 1. Векторная отрисовка иконок (без классов, функциями) ---

def create_vector_icon(w, h, type_name):
    # Создаем пустой холст
    px = QPixmap(w, h)
    px.fill(Qt.transparent)
    p = QPainter(px)
    p.setRenderHint(QPainter.Antialiasing)
    
    # Цвета
    c_blue = QColor("#38bdf8")
    c_green = QColor("#22c55e")
    c_purp = QColor("#a855f7")
    
    pen = QPen(c_blue, 2)
    p.setPen(pen)
    
    if type_name == "shield": # Иконка безопасности
        # Рисуем щит линиями
        p.drawLine(w//2, 2, 4, h//3)
        p.drawLine(w//2, 2, w-4, h//3)
        p.drawLine(4, h//3, 4, h//2)
        p.drawLine(w-4, h//3, w-4, h//2)
        p.drawLine(4, h//2, w//2, h-2)
        p.drawLine(w-4, h//2, w//2, h-2)
        # Замок по центру
        p.drawRect(w//2-4, h//2, 8, 6)
        p.drawArc(w//2-4, h//2-6, 8, 8, 0, 180*16)
        
    elif type_name == "grid": # Иконка битовой матрицы
        pen.setColor(c_green)
        p.setPen(pen)
        gap = 4
        # Сетка точек 3x3 для иконки
        for i in range(1, 4):
            for j in range(1, 4):
                p.drawPoint(i * (w//4), j * (h//4))
        p.drawRect(2, 2, w-4, h-4)
        
    elif type_name == "code": # Иконка кодирования
        pen.setColor(c_purp)
        p.setPen(pen)
        # Скобки < >
        p.drawLine(w//2-5, 8, 5, h//2)
        p.drawLine(5, h//2, w//2-5, h-8)
        p.drawLine(w//2+5, 8, w-5, h//2)
        p.drawLine(w-5, h//2, w//2+5, h-8)
        # Слеш /
        p.drawLine(w//2+2, 4, w//2-2, h-4)
        
    p.end()
    return px

# --- 2. Логика (хеши и кодировки) ---

def calc_crypto_digest(path, salt_str, pep_str):
    sha = hashlib.sha256()
    
    # Защита: добавляем Соль в начало потока
    if salt_str:
        sha.update(salt_str.encode('utf-8'))
    
    # Буферное чтение файла (Оптимизация ОЗУ)
    try:
        with open(path, 'rb') as f:
            while True:
                block = f.read(65536)
                if not block: break
                sha.update(block)
                
        # Защита: добавляем Перец в конец
        if pep_str:
            sha.update(pep_str.encode('utf-8'))
            
        return sha.hexdigest(), sha.digest()
    except:
        return None, None

def bits_from_bytes(data_bytes):
    # Превращаем байты в список битов [1, 0, 1, 1...]
    bits = []
    for b in data_bytes:
        for i in range(8):
            # Проверяем бит с конца (Big Endian)
            bit = (b >> (7 - i)) & 1
            bits.append(bit)
    return bits

# --- 3. Генерация бит-карты (Картинка 16x16) ---

def draw_hash_matrix(hex_str, lbl_target):
    # 256 бит = 16x16 пикселей
    # Если строка пустая - чистим
    if not hex_str:
        lbl_target.clear()
        return

    # Конвертируем HEX в Байты -> Биты
    try:
        raw_b = bytes.fromhex(hex_str)
        bits = bits_from_bytes(raw_b) # Должно быть 256 бит
    except: return

    # Рисуем Image
    img_size = 16
    scale = 12 # Увеличение пикселей для видимости
    img = QImage(img_size, img_size, QImage.Format_RGB32)
    
    white = QColor("white").rgb()
    black = QColor("black").rgb()
    
    idx = 0
    for y in range(img_size):
        for x in range(img_size):
            if idx < len(bits):
                if bits[idx] == 1:
                    img.setPixel(x, y, white)
                else:
                    img.setPixel(x, y, black)
            idx += 1
            
    # Масштабируем до размера лейбла (резко, без сглаживания, чтобы видеть пиксели)
    pix = QPixmap.fromImage(img)
    pix = pix.scaled(img_size * scale, img_size * scale, Qt.KeepAspectRatio)
    
    lbl_target.setPixmap(pix)


# --- 4. Интерфейс ---

app = QApplication(sys.argv)

# Темная тема (Rich UI)
css = """
QWidget { background-color: #0f172a; color: #e2e8f0; font-family: 'Segoe UI', sans-serif; }
QLineEdit { 
    background: #1e293b; border: 1px solid #334155; padding: 10px; 
    border-radius: 6px; color: #38bdf8; font-weight: bold; font-family: Consolas; 
}
QPushButton {
    background: #334155; border: 1px solid #475569; padding: 12px; 
    border-radius: 6px; color: white; font-weight: bold;
}
QPushButton:hover { background: #475569; border-color: #94a3b8; }
QPushButton#action_btn { 
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0ea5e9, stop:1 #3b82f6);
    border: none;
}
QPushButton#action_btn:hover { background: #0284c7; }

QTabWidget::pane { border: 0; background: #0f172a; }
QTabBar::tab { background: #1e293b; padding: 10px 20px; color: #94a3b8; margin-right: 2px; }
QTabBar::tab:selected { background: #0ea5e9; color: white; }

QGroupBox { 
    border: 1px solid #334155; margin-top: 20px; font-weight: bold; color: #94a3b8;
}
QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; }

QLabel#h1 { font-size: 20px; color: white; font-weight: bold; }
QLabel#sub { color: #64748b; font-size: 12px; }
QProgressBar { text-align: center; border: 1px solid #334155; height: 20px; background: #0f172a;}
QProgressBar::chunk { background: #22c55e; }
"""
app.setStyleSheet(css)

win = QWidget()
win.setWindowTitle("CryptoInfo Tool | Theory of Information")
win.resize(680, 750)

m_lay = QVBoxLayout()
m_lay.setContentsMargins(20,20,20,20)

# ШАПКА
head_fr = QFrame()
hl = QHBoxLayout(head_fr)
ico_shield = QLabel()
ico_shield.setPixmap(create_vector_icon(48, 48, "shield"))
vtxt = QVBoxLayout()
lbl_t = QLabel("FILE INTEGRITY SUITE")
lbl_t.setObjectName("h1")
lbl_sub = QLabel("SHA-256 + HMAC • Visual Matrix • Coding Theory")
lbl_sub.setObjectName("sub")
vtxt.addWidget(lbl_t)
vtxt.addWidget(lbl_sub)
hl.addWidget(ico_shield)
hl.addLayout(vtxt)
hl.addStretch()
m_lay.addWidget(head_fr)

# ВКЛАДКИ
tabs = QTabWidget()

# ТАБ 1: ХЕШИРОВАНИЕ (База)
tab1 = QWidget()
l1 = QVBoxLayout(tab1)

path_row = QHBoxLayout()
inp_path = QLineEdit("Файл не выбран")
inp_path.setReadOnly(True)
btn_browse = QPushButton("Открыть...")
path_row.addWidget(inp_path)
path_row.addWidget(btn_browse)

gp_sec = QGroupBox("Параметры HMAC (Security)")
gl = QHBoxLayout()
inp_salt = QLineEdit()
inp_salt.setPlaceholderText("Соль (Salt)")
inp_pep = QLineEdit()
inp_pep.setPlaceholderText("Перец (Pepper)")
gl.addWidget(inp_salt)
gl.addWidget(inp_pep)
gp_sec.setLayout(gl)

btn_calc = QPushButton("ВЫПОЛНИТЬ ПРЕОБРАЗОВАНИЕ")
btn_calc.setObjectName("action_btn")
btn_calc.setCursor(Qt.PointingHandCursor)

l1.addLayout(path_row)
l1.addWidget(gp_sec)
l1.addSpacing(10)
l1.addWidget(btn_calc)
l1.addWidget(QLabel("Результат SHA-256 (HEX):"))
res_hex = QLineEdit()
res_hex.setReadOnly(True)
l1.addWidget(res_hex)
l1.addStretch()

# ТАБ 2: МАТРИЦА (Визуализация ТИиК)
tab2 = QWidget()
l2 = QVBoxLayout(tab2)

head_viz = QHBoxLayout()
ic_mtx = QLabel()
ic_mtx.setPixmap(create_vector_icon(32, 32, "grid"))
head_viz.addWidget(ic_mtx)
head_viz.addWidget(QLabel("ВИЗУАЛИЗАЦИЯ 256 БИТ (16x16 PIXEL MAP)"))
head_viz.addStretch()

lbl_matrix = QLabel()
lbl_matrix.setAlignment(Qt.AlignCenter)
lbl_matrix.setStyleSheet("border: 1px solid #334155; background: black;")
lbl_matrix.setFixedSize(220, 220) # Место под картинку

lbl_desc = QLabel("Белая точка = Бит '1'\nЧерная точка = Бит '0'\nРавномерный 'шум' означает высокую энтропию.")
lbl_desc.setAlignment(Qt.AlignCenter)
lbl_desc.setStyleSheet("color: #94a3b8; font-style: italic;")

l2.addLayout(head_viz)
l2.addWidget(lbl_matrix, alignment=Qt.AlignCenter)
l2.addWidget(lbl_desc)
l2.addStretch()

# ТАБ 3: КОДИРОВАНИЕ (Системы счисления)
tab3 = QWidget()
l3 = QVBoxLayout(tab3)

head_code = QHBoxLayout()
ic_cod = QLabel()
ic_cod.setPixmap(create_vector_icon(32, 32, "code"))
head_code.addWidget(ic_cod)
head_code.addWidget(QLabel("ТЕОРИЯ КОДИРОВАНИЯ (OUTPUT FORMATS)"))
head_code.addStretch()

out_base64 = QTextEdit()
out_base64.setMaximumHeight(60)
out_base64.setReadOnly(True)

out_bin = QTextEdit()
out_bin.setMaximumHeight(80)
out_bin.setReadOnly(True)

btn_save = QPushButton("💾 Сохранить отчет (.sha256)")

l3.addLayout(head_code)
l3.addWidget(QLabel("BASE64 Encoding (Сжатое представление):"))
l3.addWidget(out_base64)
l3.addWidget(QLabel("BINARY Stream (Сырые биты):"))
l3.addWidget(out_bin)
l3.addSpacing(10)
l3.addWidget(btn_save)
l3.addStretch()

tabs.addTab(tab1, "1. Хеширование")
tabs.addTab(tab2, "2. Визуальная матрица")
tabs.addTab(tab3, "3. Кодировки")

m_lay.addWidget(tabs)
win.setLayout(m_lay)

# ПЕРЕМЕННЫЕ
current_hex = ""
current_raw = b""

# ФУНКЦИИ ЛОГИКИ

def on_browse():
    path, _ = QFileDialog.getOpenFileName(win, "Файл")
    if path:
        inp_path.setText(path)

def on_run():
    global current_hex, current_raw
    p = inp_path.text()
    if p == "Файл не выбран": return
    
    s = inp_salt.text()
    pep = inp_pep.text()
    
    h_hex, h_bytes = calc_crypto_digest(p, s, pep)
    
    if h_hex:
        current_hex = h_hex
        current_raw = h_bytes
        
        # Заполнение Таба 1
        res_hex.setText(h_hex)
        
        # Заполнение Таба 2 (Графика)
        draw_hash_matrix(h_hex, lbl_matrix)
        
        # Заполнение Таба 3 (Коды)
        b64_val = base64.b64encode(h_bytes).decode('utf-8')
        # Превращаем HEX в бинарную строку 
        # (парсим int -> format bin)
        int_val = int(h_hex, 16)
        bin_val = format(int_val, '0256b') # 256 бит, ведущие нули
        
        out_base64.setText(b64_val)
        out_bin.setText(bin_val)
        
        QMessageBox.information(win, "Успех", "Хеширование выполнено.\nПроверьте вкладки Визуализации и Кодировки.")
    else:
        QMessageBox.critical(win, "Ошибка", "Не удалось прочитать файл")

def on_save_report():
    if not current_hex:
        QMessageBox.warning(win, "Пусто", "Сначала сделайте расчет")
        return
        
    path, _ = QFileDialog.getSaveFileName(win, "Сохранить", "checksum.sha256")
    if path:
        try:
            name_only = inp_path.text().split("/")[-1]
            # Формат Linux sha256sum:  HASH  FILENAME
            line = f"{current_hex}  {name_only}"
            with open(path, 'w') as f:
                f.write(line)
            QMessageBox.information(win, "Готово", "Файл целостности создан.")
        except: pass

btn_browse.clicked.connect(on_browse)
btn_calc.clicked.connect(on_run)
btn_save.clicked.connect(on_save_report)

win.show()
sys.exit(app.exec())
"""
Interfaz gráfica del comunicador AAC.
Grid de botones navegable con gestos de cabeza y parpadeo.
"""
import json
import sys
from pathlib import Path
from typing import Optional, Callable

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QGridLayout, 
    QPushButton, QVBoxLayout, QHBoxLayout, QLabel,
    QStackedWidget, QFrame, QSizePolicy
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QSize
from PyQt6.QtGui import QFont, QColor, QPalette


class CommunicationButton(QPushButton):
    """Botón personalizado para el comunicador."""
    
    def __init__(self, text, color, parent=None):
        super().__init__(text, parent)
        self.base_color = color
        self.selected_color = self._lighten_color(color, 40)
        self._is_selected = False
        
        self.setMinimumSize(200, 120)
        self.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        self.setStyleSheet(self._get_style(color))
        # Word wrap habilitado vía stylesheet
        self.setProperty("wordWrap", True)
    
    def _lighten_color(self, hex_color, percent):
        """Aclara un color hexadecimal."""
        hex_color = hex_color.lstrip('#')
        rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        new_rgb = tuple(min(255, int(c + (255 - c) * percent / 100)) for c in rgb)
        return '#{:02x}{:02x}{:02x}'.format(*new_rgb)
    
    def _get_style(self, bg_color):
        return f"""
            QPushButton {{
                background-color: {bg_color};
                color: white;
                border: 4px solid transparent;
                border-radius: 15px;
                padding: 10px;
            }}
            QPushButton:hover {{
                border: 4px solid white;
            }}
            QPushButton:pressed {{
                background-color: {self._lighten_color(bg_color, 20)};
            }}
        """
    
    def set_selected(self, selected):
        """Marca o desmarca el botón como seleccionado."""
        self._is_selected = selected
        if selected:
            self.setStyleSheet(self._get_style(self.selected_color).replace(
                "border: 4px solid transparent;", 
                "border: 4px solid yellow;"
            ))
        else:
            self.setStyleSheet(self._get_style(self.base_color))
    
    def trigger(self):
        """Simula un click en el botón."""
        self.animateClick()


class CategoryScreen(QWidget):
    """Pantalla de una categoría con sus frases."""
    
    phrase_selected = pyqtSignal(str)
    back_requested = pyqtSignal()
    
    def __init__(self, category_data, parent=None):
        super().__init__(parent)
        self.category = category_data
        self.buttons = []
        self.selected_index = 0
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Título
        title = QLabel(self.category['nombre'])
        title.setFont(QFont("Arial", 28, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(f"color: {self.category['color']}; margin-bottom: 10px;")
        layout.addWidget(title)
        
        # Grid de botones
        grid_widget = QWidget()
        grid_layout = QGridLayout(grid_widget)
        grid_layout.setSpacing(15)
        
        frases = self.category['frases']
        color = self.category['color']
        
        # Crear botones en grid 4x2
        for i, frase in enumerate(frases):
            btn = CommunicationButton(frase, color)
            btn.clicked.connect(lambda checked, f=frase: self.phrase_selected.emit(f))
            
            row = i // 4
            col = i % 4
            grid_layout.addWidget(btn, row, col)
            self.buttons.append(btn)
        
        # Botón volver
        back_btn = CommunicationButton("← VOLVER", "#666666")
        back_btn.clicked.connect(self.back_requested.emit)
        grid_layout.addWidget(back_btn, len(frases) // 4 + 1, 0, 1, 4)
        self.buttons.append(back_btn)
        
        layout.addWidget(grid_widget)
        
        # Seleccionar primer botón
        if self.buttons:
            self.buttons[0].set_selected(True)
    
    def move_selection(self, direction):
        """Mueve la selección en la dirección dada."""
        if not self.buttons:
            return
        
        self.buttons[self.selected_index].set_selected(False)
        
        cols = 4
        rows = (len(self.buttons) + cols - 1) // cols
        current_row = self.selected_index // cols
        current_col = self.selected_index % cols
        
        if direction == 'left' and current_col > 0:
            self.selected_index -= 1
        elif direction == 'right' and current_col < cols - 1:
            if self.selected_index + 1 < len(self.buttons):
                self.selected_index += 1
        elif direction == 'up' and current_row > 0:
            self.selected_index = max(0, self.selected_index - cols)
        elif direction == 'down':
            new_index = self.selected_index + cols
            if new_index < len(self.buttons):
                self.selected_index = new_index
        
        self.buttons[self.selected_index].set_selected(True)
    
    def activate_selection(self):
        """Activa el botón seleccionado."""
        if self.buttons:
            self.buttons[self.selected_index].trigger()


class MainMenu(QWidget):
    """Menú principal con categorías."""
    
    category_selected = pyqtSignal(int)
    
    def __init__(self, categories, parent=None):
        super().__init__(parent)
        self.categories = categories
        self.buttons = []
        self.selected_index = 0
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Título principal
        title = QLabel("Mi Comunicador")
        title.setFont(QFont("Arial", 36, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("color: #333; margin: 20px;")
        layout.addWidget(title)
        
        # Grid de categorías
        grid_widget = QWidget()
        grid_layout = QGridLayout(grid_widget)
        grid_layout.setSpacing(20)
        
        for i, cat in enumerate(self.categories):
            btn = CommunicationButton(cat['nombre'], cat['color'])
            btn.clicked.connect(lambda checked, idx=i: self.category_selected.emit(idx))
            
            row = i // 4
            col = i % 4
            grid_layout.addWidget(btn, row, col)
            self.buttons.append(btn)
        
        layout.addWidget(grid_widget)
        layout.addStretch()
        
        # Seleccionar primera
        if self.buttons:
            self.buttons[0].set_selected(True)
    
    def move_selection(self, direction):
        """Mueve la selección."""
        if not self.buttons:
            return
        
        self.buttons[self.selected_index].set_selected(False)
        
        cols = 4
        if direction == 'left' and self.selected_index % cols > 0:
            self.selected_index -= 1
        elif direction == 'right' and (self.selected_index + 1) % cols > 0:
            if self.selected_index + 1 < len(self.buttons):
                self.selected_index += 1
        elif direction == 'up' and self.selected_index >= cols:
            self.selected_index -= cols
        elif direction == 'down':
            new_idx = self.selected_index + cols
            if new_idx < len(self.buttons):
                self.selected_index = new_idx
        
        self.buttons[self.selected_index].set_selected(True)
    
    def activate_selection(self):
        """Activa selección."""
        if self.buttons:
            self.buttons[self.selected_index].trigger()


class AACMainWindow(QMainWindow):
    """Ventana principal del comunicador."""
    
    phrase_selected = pyqtSignal(str)
    
    def __init__(self, vocabulario_path):
        super().__init__()
        self.setWindowTitle("Comunicador AAC")
        self.setMinimumSize(1200, 800)
        
        # Cargar vocabulario
        with open(vocabulario_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            self.categories = data['categorias']
        
        # Stack de pantallas
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)
        
        # Menú principal
        self.main_menu = MainMenu(self.categories)
        self.main_menu.category_selected.connect(self.show_category)
        self.stack.addWidget(self.main_menu)
        
        # Pantallas de categorías
        self.category_screens = []
        for cat in self.categories:
            screen = CategoryScreen(cat)
            screen.phrase_selected.connect(self.on_phrase_selected)
            screen.back_requested.connect(self.show_main_menu)
            self.stack.addWidget(screen)
            self.category_screens.append(screen)
        
        self.current_screen = self.main_menu
        
        # Estilo global
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f0f0f0;
            }
            QWidget {
                background-color: #f0f0f0;
            }
        """)
    
    def show_category(self, index):
        """Muestra pantalla de categoría."""
        self.stack.setCurrentIndex(index + 1)
        self.current_screen = self.category_screens[index]
    
    def show_main_menu(self):
        """Vuelve al menú principal."""
        self.stack.setCurrentIndex(0)
        self.current_screen = self.main_menu
    
    def on_phrase_selected(self, phrase):
        """Procesa frase seleccionada."""
        self.phrase_selected.emit(phrase)
    
    # Métodos para control por gestos
    def handle_head_left(self):
        self.current_screen.move_selection('left')
    
    def handle_head_right(self):
        self.current_screen.move_selection('right')
    
    def handle_head_up(self):
        self.current_screen.move_selection('up')
    
    def handle_head_down(self):
        self.current_screen.move_selection('down')
    
    def handle_blink(self):
        self.current_screen.activate_selection()
    
    def closeEvent(self, event):
        """Limpieza al cerrar."""
        event.accept()


def main():
    app = QApplication(sys.argv)
    
    # Ruta al vocabulario
    vocab_path = Path(__file__).parent.parent / "assets" / "vocabulario.json"
    
    window = AACMainWindow(str(vocab_path))
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

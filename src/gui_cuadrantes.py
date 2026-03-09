"""
Interfaz gráfica del comunicador AAC - Versión Cuadrantes.
4 zonas grandes para navegación más accesible.
"""
import json
import sys
from pathlib import Path

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, 
    QPushButton, QHBoxLayout, QLabel, QStackedWidget,
    QGridLayout, QSizePolicy
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QSize
from PyQt6.QtGui import QFont, QColor, QPalette


class QuadrantButton(QPushButton):
    """Botón grande para un cuadrante de la pantalla."""
    
    def __init__(self, text, color, position, parent=None):
        super().__init__(text, parent)
        self.base_color = color
        self.selected_color = self._lighten_color(color, 30)
        self.position = position  # 'tl', 'tr', 'bl', 'br' (top-left, top-right, etc.)
        self._is_selected = False
        
        # Botón grande que ocupa todo el cuadrante
        self.setMinimumSize(400, 250)
        self.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        self.setStyleSheet(self._get_style(color))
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
                border: 8px solid transparent;
                border-radius: 20px;
                padding: 20px;
            }}
            QPushButton:hover {{
                border: 8px solid white;
            }}
        """
    
    def set_selected(self, selected):
        """Marca o desmarca el botón como seleccionado."""
        self._is_selected = selected
        if selected:
            self.setStyleSheet(self._get_style(self.selected_color).replace(
                "border: 8px solid transparent;", 
                "border: 8px solid yellow;"
            ))
        else:
            self.setStyleSheet(self._get_style(self.base_color))
    
    def trigger(self):
        """Simula un click en el botón."""
        self.animateClick()


class QuadrantScreen(QWidget):
    """Pantalla con 4 cuadrantes para selección."""
    
    phrase_selected = pyqtSignal(str)
    back_requested = pyqtSignal()
    next_page_requested = pyqtSignal()  # Para más frases
    
    def __init__(self, all_options, title="Seleccionar", parent=None):
        """
        Args:
            all_options: Lista de tuplas (texto, color) - puede ser > 4
            title: Título de la pantalla
        """
        super().__init__(parent)
        self.all_options = all_options
        self.title_text = title
        self.buttons = {}
        self.current_quadrant = None
        self.current_page = 0
        self.setup_ui()
        self.show_page(0)
    
    def show_page(self, page_num):
        """Muestra una página de 4 frases."""
        self.current_page = page_num
        start = page_num * 4
        end = min(start + 4, len(self.all_options))
        page_options = self.all_options[start:end]
        
        # Actualizar botones
        positions = ['tl', 'tr', 'bl', 'br']
        for i, pos in enumerate(positions):
            if i < len(page_options):
                text, color = page_options[i]
                if pos in self.buttons:
                    self.buttons[pos].setText(text)
                    self.buttons[pos].base_color = color
                    self.buttons[pos].setStyleSheet(
                        self.buttons[pos]._get_style(color)
                    )
                    self.buttons[pos].show()
            else:
                if pos in self.buttons:
                    self.buttons[pos].hide()
        
        # Actualizar título con paginación
        total_pages = (len(self.all_options) + 3) // 4
        if total_pages > 1:
            self.title_label.setText(f"{self.title_text} (pág {page_num + 1}/{total_pages})")
        
        # Mostrar/ocultar botón "Más" si hay más páginas
        has_more = end < len(self.all_options)
        if 'more' in self.buttons:
            self.buttons['more'].setVisible(has_more)
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Título (guardar referencia para actualizar)
        self.title_label = QLabel(self.title_text)
        self.title_label.setFont(QFont("Arial", 24, QFont.Weight.Bold))
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_label.setStyleSheet("color: #333; margin-bottom: 10px;")
        layout.addWidget(self.title_label)
        
        # Grid de 2x2 para los cuadrantes
        grid = QGridLayout()
        grid.setSpacing(15)
        
        positions = [
            ('tl', 0, 0),  # Top-left
            ('tr', 0, 1),  # Top-right
            ('bl', 1, 0),  # Bottom-left
            ('br', 1, 1),  # Bottom-right
        ]
        
        # Crear los 4 botones de cuadrante (inicialmente vacíos)
        for pos, row, col in positions:
            btn = QuadrantButton("...", "#CCCCCC", pos)
            btn.clicked.connect(lambda checked, p=pos: self.on_quadrant_clicked(p))
            grid.addWidget(btn, row, col)
            self.buttons[pos] = btn
        
        # Botón "Más frases" (fila inferior izquierda)
        more_btn = QuadrantButton("Más frases →", "#AA96DA", 'more')
        more_btn.clicked.connect(self.on_more_clicked)
        grid.addWidget(more_btn, 2, 0)
        self.buttons['more'] = more_btn
        
        # Botón volver (fila inferior derecha)
        back_btn = QuadrantButton("← VOLVER", "#666666", 'back')
        back_btn.clicked.connect(self.back_requested.emit)
        grid.addWidget(back_btn, 2, 1)
        self.buttons['back'] = back_btn
        
        layout.addLayout(grid)
        
        # Indicador visual de ayuda
        help_text = QLabel("👤 Mové la cabeza al cuadrante + parpadeá para seleccionar")
        help_text.setFont(QFont("Arial", 12))
        help_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        help_text.setStyleSheet("color: gray; margin-top: 10px;")
        layout.addWidget(help_text)
    
    def on_quadrant_clicked(self, position):
        """Maneja click en un cuadrante."""
        idx = ['tl', 'tr', 'bl', 'br'].index(position)
        actual_idx = self.current_page * 4 + idx
        if actual_idx < len(self.all_options):
            text, _ = self.all_options[actual_idx]
            self.phrase_selected.emit(text)
    
    def on_more_clicked(self):
        """Muestra siguiente página o vuelve a la primera."""
        total_pages = (len(self.all_options) + 3) // 4
        next_page = (self.current_page + 1) % total_pages
        self.show_page(next_page)
    
    def select_quadrant(self, quadrant):
        """
        Selecciona un cuadrante basado en la dirección de la cabeza.
        
        Args:
            quadrant: 'tl' (top-left), 'tr' (top-right), 'bl' (bottom-left), 
                     'br' (bottom-right), o None
        """
        # Deseleccionar anterior
        if self.current_quadrant and self.current_quadrant in self.buttons:
            self.buttons[self.current_quadrant].set_selected(False)
        
        # Seleccionar nuevo
        self.current_quadrant = quadrant
        if quadrant and quadrant in self.buttons:
            self.buttons[quadrant].set_selected(True)
    
    def activate_selection(self):
        """Activa el botón del cuadrante seleccionado."""
        if self.current_quadrant and self.current_quadrant in self.buttons:
            self.buttons[self.current_quadrant].trigger()
    
    def get_current_text(self):
        """Devuelve el texto de la opción seleccionada actualmente."""
        if self.current_quadrant and self.current_quadrant in self.buttons:
            return self.buttons[self.current_quadrant].text()
        return None


class MainMenuQuadrants(QWidget):
    """Menú principal con categorías en 4 cuadrantes."""
    
    category_selected = pyqtSignal(int)
    
    def __init__(self, categories, parent=None):
        super().__init__(parent)
        self.categories = categories
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Título
        title = QLabel("🎯 Mi Comunicador")
        title.setFont(QFont("Arial", 32, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("color: #333; margin: 20px;")
        layout.addWidget(title)
        
        # Subtítulo
        subtitle = QLabel("Elegí una categoría moviendo la cabeza")
        subtitle.setFont(QFont("Arial", 14))
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color: #666; margin-bottom: 20px;")
        layout.addWidget(subtitle)
        
        # Grid de 2x2
        grid = QGridLayout()
        grid.setSpacing(20)
        
        positions = [
            ('tl', 0, 0), ('tr', 0, 1),
            ('bl', 1, 0), ('br', 1, 1),
        ]
        
        self.buttons = {}
        
        for i, (pos, row, col) in enumerate(positions):
            if i < len(self.categories):
                cat = self.categories[i]
                btn = QuadrantButton(cat['nombre'], cat['color'], pos)
                btn.clicked.connect(lambda checked, idx=i: self.category_selected.emit(idx))
                grid.addWidget(btn, row, col)
                self.buttons[pos] = btn
            else:
                spacer = QWidget()
                spacer.setMinimumSize(400, 250)
                grid.addWidget(spacer, row, col)
        
        layout.addLayout(grid)
        
        # Instrucciones
        instructions = QLabel(
            "👆 Arriba-Izq / Arriba-Der<br>"
            "👇 Abajo-Izq / Abajo-Der"
        )
        instructions.setFont(QFont("Arial", 12))
        instructions.setAlignment(Qt.AlignmentFlag.AlignCenter)
        instructions.setStyleSheet("color: gray; margin-top: 20px;")
        layout.addWidget(instructions)
        
        layout.addStretch()
    
    def select_quadrant(self, quadrant):
        """Selecciona un cuadrante."""
        # Deseleccionar todos
        for btn in self.buttons.values():
            btn.set_selected(False)
        
        # Seleccionar el activo
        if quadrant and quadrant in self.buttons:
            self.buttons[quadrant].set_selected(True)
    
    def activate_selection(self):
        """Activa el cuadrante seleccionado."""
        for pos, btn in self.buttons.items():
            if btn._is_selected:
                btn.trigger()
                break


class AACMainWindowQuadrants(QMainWindow):
    """Ventana principal del comunicador con navegación por cuadrantes."""
    
    phrase_selected = pyqtSignal(str)
    
    def __init__(self, vocabulario_path):
        super().__init__()
        self.setWindowTitle("Comunicador AAC - Cuadrantes")
        self.setMinimumSize(1000, 800)
        
        # Cargar vocabulario
        with open(vocabulario_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            self.categories = data['categorias']
        
        # Stack de pantallas
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)
        
        # Menú principal
        self.main_menu = MainMenuQuadrants(self.categories)
        self.main_menu.category_selected.connect(self.show_category)
        self.stack.addWidget(self.main_menu)
        
        # Pantallas de categorías
        self.category_screens = []
        for cat in self.categories:
            # Crear opciones para esta categoría (todas las frases)
            options = [(f, cat['color']) for f in cat['frases']]
            
            screen = QuadrantScreen(options, cat['nombre'])
            screen.phrase_selected.connect(self.on_phrase_selected)
            screen.back_requested.connect(self.show_main_menu)
            self.stack.addWidget(screen)
            self.category_screens.append(screen)
        
        self.current_screen = self.main_menu
        
        # Estilo global
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f5;
            }
            QWidget {
                background-color: #f5f5f5;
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
    
    # Métodos para control por gestos - ahora con cuadrantes
    def handle_quadrant(self, quadrant):
        """
        Maneja selección de cuadrante.
        quadrant: 'tl', 'tr', 'bl', 'br', o None
        """
        if hasattr(self.current_screen, 'select_quadrant'):
            self.current_screen.select_quadrant(quadrant)
    
    def handle_blink(self):
        """Maneja parpadeo - activa selección."""
        if hasattr(self.current_screen, 'activate_selection'):
            self.current_screen.activate_selection()
    
    # Compatibilidad con métodos antiguos
    def handle_head_left(self):
        """Izquierda: selecciona cuadrante izquierdo (tl o bl)."""
        pass  # No usado en modo cuadrantes
    
    def handle_head_right(self):
        """Derecha: selecciona cuadrante derecho (tr o br)."""
        pass  # No usado en modo cuadrantes
    
    def handle_head_up(self):
        """Arriba: selecciona cuadrante superior (tl o tr)."""
        pass  # No usado en modo cuadrantes
    
    def handle_head_down(self):
        """Abajo: selecciona cuadrante inferior (bl o br)."""
        pass  # No usado en modo cuadrantes


def main():
    """Demo de la interfaz por cuadrantes."""
    app = QApplication(sys.argv)
    
    vocab_path = Path(__file__).parent.parent / "assets" / "vocabulario.json"
    
    window = AACMainWindowQuadrants(str(vocab_path))
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

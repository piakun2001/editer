# Author: Hideki Hirano (Japan)
# Contact: piakun2001@gmail.com

import sys
import os
import re
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QPlainTextEdit, QVBoxLayout, QWidget,
    QFileDialog, QMessageBox, QMenuBar, QMenu, QDialog, QLabel,
    QLineEdit, QPushButton, QCheckBox, QHBoxLayout, QSpinBox, QComboBox,
    QStatusBar, QStyle
)
from PyQt5.QtCore import Qt, QRect, QSize
from PyQt5.QtGui import QColor, QPainter, QTextDocument, QFont, QIcon


class WhitespaceVisualizer(QPlainTextEdit):
    """QPlainTextEdit with ability to visualize whitespace characters"""
    def __init__(self):
        super().__init__()
        self.show_whitespace = False

    def set_show_whitespace(self, show):
        """Toggle whitespace visualization"""
        self.show_whitespace = show
        self.viewport().update()

    def paintEvent(self, event):
        """Paint event to visualize whitespace characters"""
        super().paintEvent(event)
        
        if not self.show_whitespace:
            return

        painter = QPainter(self.viewport())
        painter.setFont(self.font())
        
        # Get the character width for alignment
        fm = painter.fontMetrics()
        char_width = fm.averageCharWidth()
        char_height = fm.height()
        
        # Color for whitespace indicators
        ws_color = QColor(200, 200, 200)  # Light gray
        painter.setPen(ws_color)
        
        # Iterate through visible blocks
        block = self.firstVisibleBlock()
        block_number = block.blockNumber()
        top = self.blockBoundingGeometry(block).translated(self.contentOffset()).top()
        
        while block.isValid() and top <= event.rect().bottom():
            if top + char_height < event.rect().top():
                block = block.next()
                top += self.blockBoundingRect(block).height()
                continue
            
            text = block.text()
            left = self.blockBoundingGeometry(block).translated(self.contentOffset()).left()
            
            # Process each character
            for col, char in enumerate(text):
                x = left + col * char_width
                y = top + fm.ascent()
                
                if char == ' ':  # Half-width space
                    painter.drawText(int(x), int(y), "·")
                elif char == '\u3000':  # Full-width space
                    painter.drawText(int(x), int(y), "□")
                elif char == '\t':  # Tab
                    painter.drawText(int(x), int(y), "→")
            
            # Draw end-of-line marker
            if text:
                x = left + len(text) * char_width
            else:
                x = left
            y = top + fm.ascent()
            painter.drawText(int(x), int(y), "↵")
            
            block = block.next()
            top += self.blockBoundingRect(block).height()
        
        painter.end()


class TextEditor(QMainWindow):
    def __init__(self):
        super().__init__()
        self.current_file = None
        self.current_encoding = "utf-8"
        self.encoding_list = ["utf-8", "sjis", "cp932", "euc-jp", "utf-16", "ascii", "iso-8859-1"]
        self.init_ui()

    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle("Hirashu Editor")
        # Set a standard application icon
        self.setWindowIcon(QApplication.style().standardIcon(QStyle.SP_TitleBarMenuButton))
        self.setGeometry(100, 100, 800, 600)

        # Create the text editor widget
        self.text_edit = WhitespaceVisualizer()
        self.text_edit.setPlaceholderText("Type your text here...")
        
        # Create central widget and layout
        central_widget = QWidget()
        layout = QVBoxLayout()
        layout.addWidget(self.text_edit)
        central_widget.setLayout(layout)
        self.setCentralWidget(central_widget)

        # Create menu bar
        self.create_menu_bar()

        # Set window icon and styling
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f0f0f0;
            }
            QTextEdit {
                background-color: #ffffff;
                color: #000000;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 11pt;
                border: 1px solid #cccccc;
                padding: 5px;
            }
        """)

        # Create status bar
        self.init_status_bar()

    def init_status_bar(self):
        """Initialize the status bar with encoding selector"""
        status_bar = self.statusBar()
        
        # Encoding label and combo box
        encoding_label = QLabel("Encoding: ")
        self.encoding_combo = QComboBox()
        self.encoding_combo.addItems(self.encoding_list)
        self.encoding_combo.setCurrentText(self.current_encoding)
        self.encoding_combo.currentTextChanged.connect(self.on_encoding_changed)
        
        # Add to status bar
        status_bar.addPermanentWidget(encoding_label)
        status_bar.addPermanentWidget(self.encoding_combo)

    def create_menu_bar(self):
        """Create the menu bar with File menu"""
        menubar = self.menuBar()

        # File menu
        file_menu = menubar.addMenu("File")

        # New action
        new_action = file_menu.addAction("New")
        new_action.triggered.connect(self.new_file)
        new_action.setShortcut("Ctrl+N")

        # Open action
        open_action = file_menu.addAction("Open")
        open_action.triggered.connect(self.open_file)
        open_action.setShortcut("Ctrl+O")

        # Save action
        save_action = file_menu.addAction("Save")
        save_action.triggered.connect(self.save_file)
        save_action.setShortcut("Ctrl+S")

        # Save As action
        save_as_action = file_menu.addAction("Save As")
        save_as_action.triggered.connect(self.save_file_as)
        save_as_action.setShortcut("Ctrl+Shift+S")

        file_menu.addSeparator()

        # Exit action
        exit_action = file_menu.addAction("Exit")
        exit_action.triggered.connect(self.close)
        exit_action.setShortcut("Alt+F4")

        # Edit menu
        edit_menu = menubar.addMenu("Edit")

        # Undo action
        undo_action = edit_menu.addAction("Undo")
        undo_action.triggered.connect(self.text_edit.undo)
        undo_action.setShortcut("Ctrl+Z")

        # Redo action
        redo_action = edit_menu.addAction("Redo")
        redo_action.triggered.connect(self.text_edit.redo)
        redo_action.setShortcut("Ctrl+Y")

        edit_menu.addSeparator()

        # Cut action
        cut_action = edit_menu.addAction("Cut")
        cut_action.triggered.connect(self.text_edit.cut)
        cut_action.setShortcut("Ctrl+X")

        # Copy action
        copy_action = edit_menu.addAction("Copy")
        copy_action.triggered.connect(self.text_edit.copy)
        copy_action.setShortcut("Ctrl+C")

        # Paste action
        paste_action = edit_menu.addAction("Paste")
        paste_action.triggered.connect(self.text_edit.paste)
        paste_action.setShortcut("Ctrl+V")

        edit_menu.addSeparator()

        # Select All action
        select_all_action = edit_menu.addAction("Select All")
        select_all_action.triggered.connect(self.text_edit.selectAll)
        select_all_action.setShortcut("Ctrl+A")

        # Find and Replace action
        replace_action = edit_menu.addAction("Find & Replace")
        replace_action.triggered.connect(self.open_replace_dialog)
        replace_action.setShortcut("Ctrl+H")

        # View menu
        view_menu = menubar.addMenu("View")

        # Show Whitespace action
        self.show_whitespace_action = view_menu.addAction("Show Whitespace Characters")
        self.show_whitespace_action.setCheckable(True)
        self.show_whitespace_action.setChecked(False)
        self.show_whitespace_action.triggered.connect(self.toggle_whitespace)
        self.show_whitespace_action.setShortcut("Ctrl+Shift+W")

        # Help menu
        help_menu = menubar.addMenu("Help")
        about_action = help_menu.addAction("About")
        about_action.triggered.connect(self.show_about)

    def new_file(self):
        """Create a new file"""
        if self.text_edit.toPlainText() and not self.ask_save():
            return
        self.text_edit.clear()
        self.current_file = None
        self.setWindowTitle("Hirashu Editor")

    def open_file(self):
        """Open a file"""
        if self.text_edit.toPlainText() and not self.ask_save():
            return
        
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Open File",
            os.path.expanduser("~"),
            "Text Files (*.txt);;All Files (*.*)"
        )
        
        if file_path:
            try:
                # Try to detect encoding by trying different encodings
                detected_encoding = self.detect_encoding(file_path)
                with open(file_path, 'r', encoding=detected_encoding) as file:
                    self.text_edit.setText(file.read())
                self.current_file = file_path
                self.current_encoding = detected_encoding
                self.encoding_combo.blockSignals(True)
                self.encoding_combo.setCurrentText(detected_encoding)
                self.encoding_combo.blockSignals(False)
                self.setWindowTitle(f"Hirashu Editor - {os.path.basename(file_path)}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to open file:\n{str(e)}")

    def detect_encoding(self, file_path):
        """Detect file encoding"""
        # Try encodings in order
        encodings_to_try = ["utf-8", "utf-16", "cp932", "sjis", "euc-jp", "iso-8859-1", "ascii"]
        
        for encoding in encodings_to_try:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    f.read()
                return encoding
            except (UnicodeDecodeError, LookupError):
                continue
        
        # Default to utf-8 if all fail
        return "utf-8"

    def save_file(self):
        """Save the current file"""
        if self.current_file:
            self._save_to_file(self.current_file)
        else:
            self.save_file_as()

    def save_file_as(self):
        """Save file with a new name"""
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save File",
            os.path.expanduser("~"),
            "Text Files (*.txt);;All Files (*.*)"
        )
        
        if file_path:
            self._save_to_file(file_path)

    def _save_to_file(self, file_path):
        """Internal method to save content to a file"""
        try:
            # Use the selected encoding from combo box
            encoding = self.encoding_combo.currentText()
            with open(file_path, 'w', encoding=encoding) as file:
                file.write(self.text_edit.toPlainText())
            self.current_file = file_path
            self.current_encoding = encoding
            self.setWindowTitle(f"Hirashu Editor - {os.path.basename(file_path)}")
            QMessageBox.information(self, "Success", f"File saved successfully as {encoding}!")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save file:\n{str(e)}")

    def ask_save(self):
        """Ask user to save unsaved changes"""
        reply = QMessageBox.question(
            self,
            "Unsaved Changes",
            "You have unsaved changes. Do you want to save them?",
            QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel
        )
        
        if reply == QMessageBox.Save:
            self.save_file()
            return True
        elif reply == QMessageBox.Discard:
            return True
        else:
            return False

    def closeEvent(self, event):
        """Handle window close event"""
        if self.text_edit.toPlainText() and not self.ask_save():
            event.ignore()
        else:
            event.accept()

    def show_about(self):
        """Show about dialog"""
        QMessageBox.information(
            self,
            "About",
            "Hirashu Editor v1.0\n\n"
            "A lightweight text editor built with PyQt5.\n"
            "No installation required!\n\n"
            "Author: Hideki Hirano (Japan)\n"
            "Contact: piakun2001@gmail.com"
        )

    def toggle_whitespace(self):
        """Toggle whitespace visualization"""
        show = self.show_whitespace_action.isChecked()
        self.text_edit.set_show_whitespace(show)

    def open_replace_dialog(self):
        """Open find and replace dialog"""
        dialog = ReplaceDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            pattern = dialog.get_pattern()
            replacement = dialog.get_replacement()
            use_regex = dialog.is_regex_enabled()
            match_case = dialog.is_match_case_enabled()
            replace_all = dialog.is_replace_all()

            try:
                self.perform_replace(pattern, replacement, use_regex, match_case, replace_all)
            except re.error as e:
                QMessageBox.critical(self, "Regex Error", f"Invalid regular expression:\n{str(e)}")

    def perform_replace(self, pattern, replacement, use_regex=True, match_case=False, replace_all=False):
        """Perform the find and replace operation"""
        text = self.text_edit.toPlainText()
        
        if not use_regex:
            # Simple string replacement
            flags = 0 if match_case else re.IGNORECASE
            if replace_all:
                new_text = re.sub(pattern, replacement, text, flags=flags)
            else:
                new_text = re.sub(pattern, replacement, text, count=1, flags=flags)
        else:
            # Regex replacement
            flags = 0 if match_case else re.IGNORECASE
            if replace_all:
                new_text = re.sub(pattern, replacement, text, flags=flags)
            else:
                new_text = re.sub(pattern, replacement, text, count=1, flags=flags)
        
        if new_text != text:
            self.text_edit.setPlainText(new_text)
            QMessageBox.information(self, "Success", "Replacement completed!")
        else:
            QMessageBox.information(self, "No Match", "No matches found for the pattern.")

    def on_encoding_changed(self, encoding):
        """Handle encoding change"""
        self.current_encoding = encoding

    def load_file_from_path(self, file_path):
        """Load a file from the given path (called from command line)"""
        if os.path.isfile(file_path):
            try:
                detected_encoding = self.detect_encoding(file_path)
                with open(file_path, 'r', encoding=detected_encoding) as file:
                    self.text_edit.setText(file.read())
                self.current_file = file_path
                self.current_encoding = detected_encoding
                self.encoding_combo.blockSignals(True)
                self.encoding_combo.setCurrentText(detected_encoding)
                self.encoding_combo.blockSignals(False)
                self.setWindowTitle(f"Hirashu Editor - {os.path.basename(file_path)}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to open file:\n{str(e)}")
        else:
            QMessageBox.warning(self, "Warning", f"File not found: {file_path}")


class ReplaceDialog(QDialog):
    """Dialog for find and replace with regex support"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        self.setWindowTitle("Find & Replace")
        self.setGeometry(200, 200, 500, 250)

    def init_ui(self):
        """Initialize the dialog UI"""
        layout = QVBoxLayout()

        # Find pattern field
        find_label = QLabel("Find (Regular Expression):")
        self.find_input = QLineEdit()
        self.find_input.setPlaceholderText("Enter text or regex pattern...")
        layout.addWidget(find_label)
        layout.addWidget(self.find_input)

        # Replace pattern field
        replace_label = QLabel("Replace With:")
        self.replace_input = QLineEdit()
        self.replace_input.setPlaceholderText("Enter replacement text...")
        layout.addWidget(replace_label)
        layout.addWidget(self.replace_input)

        # Checkboxes for options
        options_layout = QHBoxLayout()
        
        self.regex_checkbox = QCheckBox("Use Regex")
        self.regex_checkbox.setChecked(True)
        options_layout.addWidget(self.regex_checkbox)

        self.match_case_checkbox = QCheckBox("Match Case")
        options_layout.addWidget(self.match_case_checkbox)

        self.replace_all_checkbox = QCheckBox("Replace All")
        self.replace_all_checkbox.setChecked(True)
        options_layout.addWidget(self.replace_all_checkbox)

        layout.addLayout(options_layout)

        # Buttons
        button_layout = QHBoxLayout()
        
        replace_button = QPushButton("Replace")
        replace_button.clicked.connect(self.accept)
        button_layout.addWidget(replace_button)

        cancel_button = QPushButton("Cancel")
        cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(cancel_button)

        layout.addLayout(button_layout)
        self.setLayout(layout)

    def get_pattern(self):
        return self.find_input.text()

    def get_replacement(self):
        return self.replace_input.text()

    def is_regex_enabled(self):
        return self.regex_checkbox.isChecked()

    def is_match_case_enabled(self):
        return self.match_case_checkbox.isChecked()

    def is_replace_all(self):
        return self.replace_all_checkbox.isChecked()


def main():
    app = QApplication(sys.argv)
    editor = TextEditor()
    
    # Check if a file path is provided as command line argument
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
        editor.load_file_from_path(file_path)
    
    editor.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()

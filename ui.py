from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, 
    QGroupBox, QLabel, QPushButton, QFrame, QApplication, QMessageBox,
    QSpacerItem, QSizePolicy
)
from PySide6.QtGui import QFont, QIcon, QClipboard, QCursor
from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices
from exporter import Exporter
import os

class MainUI(QWidget):
    def __init__(self, sys_data_engine):
        super().__init__()
        self.sys_data = sys_data_engine
        self.is_dark_mode = True
        self.init_ui()
        self.refresh_data()

    def get_stylesheet(self):
        if self.is_dark_mode:
            return """
            QWidget {
                background-color: #0f172a;
                font-family: 'Segoe UI', Arial, sans-serif;
                color: #f1f5f9;
            }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #334155;
                border-radius: 6px;
                margin-top: 12px;
                background-color: #1e293b;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
                color: #cbd5e1;
            }
            QLabel {
                background-color: transparent;
                color: #f1f5f9;
            }
            QPushButton {
                padding: 8px 15px;
                border: none;
                border-radius: 5px;
                font-weight: bold;
                color: white;
                background-color: #475569;
            }
            QPushButton:hover {
                background-color: #334155;
            }
            """
        else:
            return """
            QWidget {
                background-color: #f8fafc;
                font-family: 'Segoe UI', Arial, sans-serif;
                color: #334155;
            }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #cbd5e1;
                border-radius: 6px;
                margin-top: 12px;
                background-color: #ffffff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
                color: #1e293b;
            }
            QLabel {
                background-color: transparent;
                color: #334155;
            }
            QPushButton {
                padding: 8px 15px;
                border: none;
                border-radius: 5px;
                font-weight: bold;
                color: white;
                background-color: #94a3b8;
            }
            QPushButton:hover {
                background-color: #64748b;
            }
            """

    def apply_theme(self):
        # Update specific label colors based on theme
        accent_color = "#38bdf8" if self.is_dark_mode else "#0284c7"
        red_color = "#ef4444" if self.is_dark_mode else "#dc2626"
        
        self.lbl_serial_number.setStyleSheet(f"color: {red_color}; font-weight: bold;")
        self.lbl_cpu_name.setStyleSheet(f"color: {accent_color}; font-weight: bold; font-size: 14px;")
        self.lbl_cpu_cores.setStyleSheet(f"color: {accent_color}; font-weight: bold; font-size: 13px;")
        
        self.btn_theme.setText("☀️ Giao diện Sáng" if self.is_dark_mode else "🌙 Giao diện Tối")
        
        theme_hover_bg = "#334155" if self.is_dark_mode else "#f1f5f9"
        
        # Hover styles for buttons
        btn_style = f"""
        QPushButton#btn_refresh {{ background-color: #2563eb; }}
        QPushButton#btn_refresh:hover {{ background-color: #1d4ed8; }}
        
        QPushButton#btn_copy {{ background-color: #475569; color: white; }}
        QPushButton#btn_copy:hover {{ background-color: #334155; }}
        
        QPushButton#btn_export {{ background-color: #3b82f6; }}
        QPushButton#btn_export:hover {{ background-color: #2563eb; }}
        
        QPushButton#btn_close {{ background-color: #94a3b8; }}
        QPushButton#btn_close:hover {{ background-color: #64748b; }}
        
        QPushButton#btn_theme {{ background-color: transparent; color: #fbbf24; border: 1px solid #fbbf24; }}
        QPushButton#btn_theme:hover {{ background-color: {theme_hover_bg}; color: #fbbf24; }}
        """
        
        # re-apply to app to override
        self.setStyleSheet(self.get_stylesheet() + btn_style)
        if getattr(self, 'current_pc', None) is not None:
            self.update_ui_with_data() # refresh colors inside dynamic layouts without fetching data

    def toggle_theme(self):
        self.is_dark_mode = not self.is_dark_mode
        self.apply_theme()

    def init_ui(self):
        self.setWindowTitle("POD Software")
        self.setWindowIcon(QIcon("podsoftware.ico"))
        self.resize(900, 620)
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        # Header Title
        title_frame = QFrame()
        title_frame.setStyleSheet("background-color: #1e293b; border-radius: 8px;")
        title_layout = QGridLayout(title_frame)
        title_layout.setContentsMargins(10, 10, 10, 10)
        
        title_label = QLabel("SYSTEM INFORMATION")
        title_label.setStyleSheet("color: #fbbf24; font-size: 26px; font-weight: bold; background: transparent; padding: 5px;")
        
        self.btn_theme = QPushButton()
        self.btn_theme.setObjectName("btn_theme")
        self.btn_theme.setCursor(QCursor(Qt.PointingHandCursor))
        self.btn_theme.clicked.connect(self.toggle_theme)
        
        title_layout.setColumnStretch(0, 1)
        title_layout.addWidget(title_label, 0, 1, alignment=Qt.AlignCenter)
        title_layout.setColumnStretch(2, 1)
        title_layout.addWidget(self.btn_theme, 0, 2, alignment=Qt.AlignRight)
        
        main_layout.addWidget(title_frame)

        # Content Layout
        content_layout = QGridLayout()
        content_layout.setVerticalSpacing(15)
        content_layout.setHorizontalSpacing(15)
        main_layout.addLayout(content_layout)

        # 1. PC Info
        pc_group = QGroupBox("Thông tin máy")
        pc_layout = QGridLayout(pc_group)
        pc_layout.setAlignment(Qt.AlignTop)
        pc_layout.setSpacing(10)
        self.lbl_manufacturer = QLabel("")
        self.lbl_computer_name = QLabel("")
        self.lbl_serial_number = QLabel("")
        self.lbl_mainboard = QLabel("")
        self.lbl_os = QLabel("")
        
        labels_pc = [
            ("Hãng sản xuất:", self.lbl_manufacturer),
            ("Tên máy:", self.lbl_computer_name),
            ("Serial Number:", self.lbl_serial_number),
            ("Mainboard:", self.lbl_mainboard),
            ("Windows/OS:", self.lbl_os)
        ]
        for row, (text, widget) in enumerate(labels_pc):
            lbl = QLabel(text)
            lbl.setFixedWidth(120)
            lbl.setStyleSheet("font-weight: bold;")
            pc_layout.addWidget(lbl, row, 0)
            pc_layout.addWidget(widget, row, 1)
            
        content_layout.addWidget(pc_group, 0, 0, 2, 1)

        # 2. CPU
        cpu_group = QGroupBox("Bộ xử lý - CPU")
        cpu_layout = QVBoxLayout(cpu_group)
        cpu_layout.setAlignment(Qt.AlignTop)
        self.lbl_cpu_name = QLabel("")
        self.lbl_cpu_cores = QLabel("")
        cpu_layout.addWidget(self.lbl_cpu_name)
        cpu_layout.addWidget(self.lbl_cpu_cores)
        content_layout.addWidget(cpu_group, 0, 1)

        # 3. GPU
        gpu_group = QGroupBox("Đồ họa - GPU")
        self.gpu_layout = QVBoxLayout(gpu_group)
        self.gpu_layout.setAlignment(Qt.AlignTop)
        content_layout.addWidget(gpu_group, 1, 1)

        # 4. RAM
        ram_group = QGroupBox("Bộ nhớ RAM")
        self.ram_layout = QVBoxLayout(ram_group)
        self.ram_layout.setAlignment(Qt.AlignTop)
        content_layout.addWidget(ram_group, 2, 0)

        # 5. Storage
        storage_group = QGroupBox("Ổ lưu trữ")
        self.storage_layout = QVBoxLayout(storage_group)
        self.storage_layout.setAlignment(Qt.AlignTop)
        content_layout.addWidget(storage_group, 2, 1)

        # 6. Office
        office_group = QGroupBox("Microsoft Office và tình trạng kích hoạt")
        office_layout = QVBoxLayout(office_group)
        office_layout.setAlignment(Qt.AlignTop)
        self.lbl_office = QLabel("")
        office_layout.addWidget(self.lbl_office)
        content_layout.addWidget(office_group, 3, 0, 1, 2)
        
        # Add stretch row at the bottom of grid to push everything up
        content_layout.setRowStretch(4, 1)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setContentsMargins(0, 10, 0, 5)
        btn_layout.setSpacing(10)
        
        self.btn_refresh = QPushButton("KIỂM TRA LẠI")
        self.btn_refresh.setObjectName("btn_refresh")
        self.btn_refresh.setCursor(QCursor(Qt.PointingHandCursor))
        self.btn_refresh.clicked.connect(self.refresh_data)
        
        self.btn_copy = QPushButton("COPY THÔNG TIN")
        self.btn_copy.setObjectName("btn_copy")
        self.btn_copy.setCursor(QCursor(Qt.PointingHandCursor))
        self.btn_copy.clicked.connect(self.copy_to_clipboard)
        
        self.btn_export = QPushButton("XUẤT WORD")
        self.btn_export.setObjectName("btn_export")
        self.btn_export.setCursor(QCursor(Qt.PointingHandCursor))
        self.btn_export.clicked.connect(self.export_word)
        
        self.btn_close = QPushButton("ĐÓNG")
        self.btn_close.setObjectName("btn_close")
        self.btn_close.setCursor(QCursor(Qt.PointingHandCursor))
        self.btn_close.clicked.connect(self.close)

        btn_layout.addWidget(self.btn_refresh)
        btn_layout.addWidget(self.btn_copy)
        btn_layout.addWidget(self.btn_export)
        btn_layout.addWidget(self.btn_close)
        
        main_layout.addLayout(btn_layout)

        # Footer
        footer = QLabel("System Information Tools | By IT POD Software")
        footer.setAlignment(Qt.AlignCenter)
        footer.setStyleSheet("color: #64748b; font-size: 11px;")
        main_layout.addWidget(footer)
        
        self.apply_theme()

    def clear_layout(self, layout):
        if layout is not None:
            while layout.count():
                item = layout.takeAt(0)
                widget = item.widget()
                if widget is not None:
                    widget.deleteLater()
                else:
                    self.clear_layout(item.layout())

    def refresh_data(self):
        self.current_pc = self.sys_data.get_pc_info()
        self.current_cpu = self.sys_data.get_cpu_info()
        self.current_gpus = self.sys_data.get_gpu_info()
        self.current_ram = self.sys_data.get_ram_info()
        self.current_storage = self.sys_data.get_storage_info()
        self.current_office = self.sys_data.get_office_info()
        self.update_ui_with_data()

    def update_ui_with_data(self):
        if getattr(self, 'current_pc', None) is None:
            return
            
        pc = self.current_pc
        self.lbl_manufacturer.setText(pc['manufacturer'])
        self.lbl_computer_name.setText(pc['computer_name'])
        self.lbl_serial_number.setText(pc['serial_number'])
        self.lbl_mainboard.setText(pc['mainboard'])
        self.lbl_os.setText(pc['os'])

        cpu = self.current_cpu
        self.lbl_cpu_name.setText(cpu['name'])
        self.lbl_cpu_cores.setText(f"{cpu['cores']} nhân / {cpu['threads']} luồng")

        accent_color = "#38bdf8" if self.is_dark_mode else "#0284c7"
        green_color = "#22c55e" if self.is_dark_mode else "#16a34a"
        orange_color = "#fbbf24" if self.is_dark_mode else "#d97706"

        self.clear_layout(self.gpu_layout)
        for gpu in self.current_gpus:
            lbl = QLabel(f"• {gpu}")
            lbl.setStyleSheet(f"color: {accent_color}; font-weight: bold;")
            self.gpu_layout.addWidget(lbl)

        self.clear_layout(self.ram_layout)
        ram = self.current_ram
        lbl_total = QLabel(f"Tổng cộng:   {ram['total_gb']} GB")
        lbl_total.setStyleSheet("font-weight: bold; margin-bottom: 5px;")
        self.ram_layout.addWidget(lbl_total)
        for slot in ram['slots']:
            lbl = QLabel(f"• {slot}")
            lbl.setStyleSheet(f"color: {green_color};")
            self.ram_layout.addWidget(lbl)
        lbl_slots = QLabel(f"Trống: {ram['empty_slots']} khe cắm - Tổng số khe: {ram['total_slots']}")
        lbl_slots.setStyleSheet(f"color: {orange_color}; font-weight: bold; margin-top: 10px;")
        self.ram_layout.addWidget(lbl_slots)

        self.clear_layout(self.storage_layout)
        for disk in self.current_storage:
            if disk.get("type") == "logical":
                lbl = QLabel(f"• {disk['name']} [{disk['interface']}]\n  Đã dùng: {disk['used']} GB / {disk['capacity']} GB ({disk['percent']}%)")
            else:
                lbl = QLabel(f"• {disk['name']}\n  Dung lượng: {disk['capacity']} GB - {disk['interface']}")
            lbl.setWordWrap(True)
            self.storage_layout.addWidget(lbl)

        self.lbl_office.setText(f"• {self.current_office}")

    def copy_to_clipboard(self):
        report = Exporter.get_text_report(self.sys_data)
        cb = QApplication.clipboard()
        cb.setText(report, mode=QClipboard.Clipboard)
        QMessageBox.information(self, "Thành công", "Đã copy thông tin vào Clipboard!")

    def export_word(self):
        import pathlib
        import platform
        import subprocess
        home_dir = str(pathlib.Path.home())
        output_file = os.path.join(home_dir, "Desktop", "System_Information.docx")
        
        success, path = Exporter.export_to_word(self.sys_data, output_file)
        if success:
            reply = QMessageBox.question(
                self, "Thành công", 
                f"Đã xuất file Word ra Desktop:\n{path}\n\nBạn có muốn mở file này ngay bây giờ không?",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                if platform.system() == 'Windows':
                    os.startfile(path)
                elif platform.system() == 'Darwin':
                    subprocess.call(('open', path))
                else:
                    subprocess.call(('xdg-open', path))
        else:
            if "Permission denied" in path or "Errno 13" in path:
                QMessageBox.warning(self, "Lỗi quyền truy cập", f"Không thể lưu file.\n\nNguyên nhân thường là do file '{output_file}' đang được mở bằng Word. Vui lòng đóng file đó lại và thử lại!")
            else:
                QMessageBox.warning(self, "Lỗi", f"Có lỗi khi xuất file Word:\n{path}")

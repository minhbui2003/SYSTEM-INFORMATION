import sys
import os
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon
from ui import MainUI
from sys_data import SystemInfo

def get_resource_path(relative_path):
    import sys
    import os
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)

def main():
    import platform
    if platform.system() == 'Windows':
        try:
            import ctypes
            myappid = 'podsoftware.sysinfo.tool.1'
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
        except Exception:
            pass

    app = QApplication(sys.argv)
    
    icon_path = get_resource_path("podsoftware.ico")
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))
    
    # Khởi tạo bộ lấy dữ liệu hệ thống
    sys_data_engine = SystemInfo()
    
    # Khởi tạo và hiển thị Giao diện
    window = MainUI(sys_data_engine)
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()

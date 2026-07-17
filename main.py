import sys
import os
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon
from ui import MainUI
from sys_data import SystemInfo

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
    
    if os.path.exists("podsoftware.ico"):
        app.setWindowIcon(QIcon("podsoftware.ico"))
    
    # Khởi tạo bộ lấy dữ liệu hệ thống
    sys_data_engine = SystemInfo()
    
    # Khởi tạo và hiển thị Giao diện
    window = MainUI(sys_data_engine)
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()

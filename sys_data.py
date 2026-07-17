import platform
import psutil
import sys
import os
import subprocess

def bytes_to_gb(bytes_value):
    return round(bytes_value / (1024**3), 1)

class SystemInfo:
    def __init__(self):
        self.is_windows = sys.platform == 'win32'
        self.is_mac = sys.platform == 'darwin'
        
        self.w = None
        if self.is_windows:
            try:
                import wmi
                self.w = wmi.WMI()
            except ImportError:
                pass

    def get_pc_info(self):
        info = {
            "manufacturer": "N/A",
            "model": "N/A",
            "computer_name": platform.node(),
            "serial_number": "N/A",
            "mainboard": "N/A",
            "os": f"{platform.system()} {platform.release()} - {platform.architecture()[0]}"
        }
        
        if self.is_windows and self.w:
            try:
                cs = self.w.Win32_ComputerSystem()[0]
                info["manufacturer"] = cs.Manufacturer
                info["model"] = cs.Model
                
                bios = self.w.Win32_BIOS()[0]
                info["serial_number"] = bios.SerialNumber
                
                board = self.w.Win32_BaseBoard()[0]
                info["mainboard"] = f"{board.Manufacturer} - {board.Product}"
                
                os_info = self.w.Win32_OperatingSystem()[0]
                info["os"] = f"{os_info.Caption} - {os_info.OSArchitecture}\nVersion: {os_info.Version} - Build: {os_info.BuildNumber}"
                
                # Check Windows Activation
                activation = "Không rõ"
                try:
                    products = self.w.query("SELECT LicenseStatus FROM SoftwareLicensingProduct WHERE ApplicationId = '55c92734-d682-4d71-983e-d6ec3f16059f' AND PartialProductKey IS NOT NULL")
                    if products:
                        if products[0].LicenseStatus == 1:
                            activation = "Đã kích hoạt"
                        else:
                            activation = "Chưa kích hoạt"
                except Exception:
                    pass
                info["os"] += f"\nBản quyền: {activation}"
                
            except Exception as e:
                print(f"Error PC Info: {e}")
                
        elif self.is_mac:
            try:
                hw_info = subprocess.check_output(['system_profiler', 'SPHardwareDataType']).decode('utf-8')
                for line in hw_info.split('\n'):
                    if 'Model Name' in line:
                        info['model'] = line.split(':')[1].strip()
                    if 'Model Identifier' in line:
                        info['mainboard'] = line.split(':')[1].strip()
                    if 'Serial Number' in line:
                        info['serial_number'] = line.split(':')[1].strip()
                info['manufacturer'] = 'Apple'
                info['os'] = f"macOS {platform.mac_ver()[0]} {platform.architecture()[0]}"
            except Exception:
                pass
                
        return info

    def get_cpu_info(self):
        info = {
            "name": "N/A",
            "cores": psutil.cpu_count(logical=False),
            "threads": psutil.cpu_count(logical=True)
        }
        
        if self.is_windows and self.w:
            try:
                proc = self.w.Win32_Processor()[0]
                info["name"] = proc.Name.strip()
            except Exception:
                pass
        elif self.is_mac:
            try:
                info["name"] = subprocess.check_output(['sysctl', '-n', 'machdep.cpu.brand_string']).decode('utf-8').strip()
            except Exception:
                info["name"] = platform.processor()
        else:
            info["name"] = platform.processor()
            
        return info

    def get_gpu_info(self):
        gpus = []
        if self.is_windows and self.w:
            try:
                for gpu in self.w.Win32_VideoController():
                    vram_gb = 0
                    if gpu.AdapterRAM:
                        vram_gb = round(abs(int(gpu.AdapterRAM)) / (1024**3))
                    gpus.append(f"{gpu.Name} ({vram_gb} GB)")
            except Exception:
                pass
        elif self.is_mac:
            try:
                gpu_info = subprocess.check_output(['system_profiler', 'SPDisplaysDataType']).decode('utf-8')
                for line in gpu_info.split('\n'):
                    if 'Chipset Model' in line:
                        gpus.append(line.split(':')[1].strip())
            except Exception:
                pass
                
        if not gpus:
            gpus.append("N/A")
            
        return gpus

    def get_ram_info(self):
        virtual_mem = psutil.virtual_memory()
        info = {
            "total_gb": bytes_to_gb(virtual_mem.total),
            "slots": [],
            "empty_slots": "N/A",
            "total_slots": "N/A"
        }
        
        if self.is_windows and self.w:
            try:
                mem_modules = self.w.Win32_PhysicalMemory()
                mem_array = self.w.Win32_PhysicalMemoryArray()
                
                if mem_array:
                    info["total_slots"] = int(mem_array[0].MemoryDevices)
                    info["empty_slots"] = info["total_slots"] - len(mem_modules)
                
                for i, mod in enumerate(mem_modules):
                    cap_gb = bytes_to_gb(int(mod.Capacity))
                    speed = mod.Speed if mod.Speed else "Unknown"
                    manuf = mod.Manufacturer if mod.Manufacturer else "Unknown"
                    loc = mod.DeviceLocator if mod.DeviceLocator else f"DIMM{i}"
                    info["slots"].append(f"{loc}: {cap_gb} GB - Bus {speed} - {manuf}")
            except Exception:
                pass
        return info

    def get_storage_info(self):
        disks = []
        if self.is_windows and self.w:
            try:
                for drive in self.w.Win32_DiskDrive():
                    cap_gb = bytes_to_gb(int(drive.Size)) if drive.Size else 0
                    disks.append({
                        "name": drive.Model,
                        "capacity": cap_gb,
                        "interface": drive.InterfaceType,
                        "type": "physical"
                    })
            except Exception:
                pass
        
        for part in psutil.disk_partitions(all=False):
            if 'cdrom' in part.opts or part.fstype == '': continue
            try:
                usage = psutil.disk_usage(part.mountpoint)
                disks.append({
                    "name": f"Phân vùng {part.device}" if sys.platform == 'win32' else f"Ổ {part.mountpoint}",
                    "capacity": bytes_to_gb(usage.total),
                    "used": bytes_to_gb(usage.used),
                    "free": bytes_to_gb(usage.free),
                    "percent": usage.percent,
                    "interface": part.fstype,
                    "type": "logical"
                })
            except Exception:
                pass
        return disks

    def get_office_info(self):
        if not self.is_windows:
            return "Không khả dụng trên Mac."
        
        paths = [
            r"C:\Program Files\Microsoft Office\Office16\ospp.vbs",
            r"C:\Program Files (x86)\Microsoft Office\Office16\ospp.vbs",
            r"C:\Program Files\Microsoft Office\Office15\ospp.vbs",
            r"C:\Program Files (x86)\Microsoft Office\Office15\ospp.vbs"
        ]
        
        ospp_path = None
        for p in paths:
            if os.path.exists(p):
                ospp_path = p
                break
                
        if not ospp_path:
            return "Không tìm thấy Microsoft Office hoặc phiên bản không hỗ trợ."
            
        try:
            kwargs = {'stderr': subprocess.STDOUT}
            if sys.platform == 'win32':
                kwargs['creationflags'] = subprocess.CREATE_NO_WINDOW

            output = subprocess.check_output(
                ['cscript', '//nologo', ospp_path, '/dstatus'],
                **kwargs
            ).decode('utf-8', errors='ignore')
            
            license_name = ""
            status = "Chưa kích hoạt"
            
            for line in output.split('\n'):
                line = line.strip()
                if line.startswith("LICENSE NAME:"):
                    license_name = line.replace("LICENSE NAME:", "").strip()
                if line.startswith("LICENSE STATUS:"):
                    if "LICENSED" in line:
                        status = "Đã kích hoạt"
            
            if license_name:
                return f"{license_name}: {status}"
            else:
                return "Không đọc được tình trạng bản quyền Office."
        except Exception as e:
            return f"Lỗi khi đọc bản quyền Office: {e}"

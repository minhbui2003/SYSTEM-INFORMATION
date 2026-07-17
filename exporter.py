import os
from docx import Document

class Exporter:
    @staticmethod
    def get_text_report(sys_data):
        pc = sys_data.get_pc_info()
        cpu = sys_data.get_cpu_info()
        gpus = sys_data.get_gpu_info()
        ram = sys_data.get_ram_info()
        storage = sys_data.get_storage_info()
        office = sys_data.get_office_info()

        report = f"--- SYSTEM INFORMATION ---\n\n"
        report += f"[Thông tin máy]\n"
        report += f"Hãng sản xuất: {pc['manufacturer']}\n"
        report += f"Tên máy: {pc['computer_name']}\n"
        report += f"Serial Number: {pc['serial_number']}\n"
        report += f"Mainboard: {pc['mainboard']}\n"
        report += f"Windows/OS: {pc['os']}\n\n"

        report += f"[Bộ xử lý - CPU]\n"
        report += f"Tên: {cpu['name']}\n"
        report += f"Số nhân/luồng: {cpu['cores']} nhân / {cpu['threads']} luồng\n\n"

        report += f"[Đồ họa - GPU]\n"
        for gpu in gpus:
            report += f"- {gpu}\n"
        report += "\n"

        report += f"[Bộ nhớ RAM]\n"
        report += f"Tổng cộng: {ram['total_gb']} GB\n"
        for slot in ram['slots']:
            report += f"- {slot}\n"
        report += f"Trống: {ram['empty_slots']} khe cắm - Tổng số khe: {ram['total_slots']}\n\n"

        report += f"[Ổ lưu trữ]\n"
        for disk in storage:
            report += f"- {disk['name']}\n  Dung lượng: {disk['capacity']} GB - {disk['interface']}\n"
        report += "\n"

        report += f"[Microsoft Office]\n"
        report += f"- {office}\n"

        return report

    @staticmethod
    def export_to_word(sys_data, output_path="System_Information.docx"):
        try:
            from docx.shared import Pt, Inches
            doc = Document()
            
            # Configure Page Margins
            for section in doc.sections:
                section.top_margin = Inches(0.5)
                section.bottom_margin = Inches(0.5)
                section.left_margin = Inches(0.5)
                section.right_margin = Inches(0.5)
                
            # Configure Default Style
            style = doc.styles['Normal']
            font = style.font
            font.name = 'Arial'
            font.size = Pt(10)
            style.paragraph_format.space_after = Pt(2)
            style.paragraph_format.space_before = Pt(0)
            
            # Title
            title = doc.add_paragraph()
            title.alignment = 1 # Center
            r = title.add_run('SYSTEM INFORMATION REPORT')
            r.bold = True
            r.font.size = Pt(14)
            
            # Helper to add section
            def add_section(title_text, content_lines):
                p = doc.add_paragraph()
                p.paragraph_format.space_before = Pt(8)
                p.paragraph_format.space_after = Pt(2)
                r = p.add_run(f"[{title_text}]")
                r.bold = True
                r.font.size = Pt(11)
                
                for line in content_lines:
                    p = doc.add_paragraph(line)
                    p.paragraph_format.space_after = Pt(0)
            
            pc = sys_data.get_pc_info()
            add_section('Thông tin máy', [
                f"Hãng sản xuất: {pc['manufacturer']}",
                f"Tên máy: {pc['computer_name']}",
                f"Serial Number: {pc['serial_number']}",
                f"Mainboard: {pc['mainboard']}",
                f"OS: {pc['os']}"
            ])

            cpu = sys_data.get_cpu_info()
            add_section('Bộ xử lý - CPU', [
                f"{cpu['name']}",
                f"Số luồng: {cpu['cores']} nhân / {cpu['threads']} luồng"
            ])

            gpus = sys_data.get_gpu_info()
            add_section('Đồ họa - GPU', [f"- {gpu}" for gpu in gpus])

            ram = sys_data.get_ram_info()
            add_section('Bộ nhớ RAM', 
                [f"Tổng cộng: {ram['total_gb']} GB"] + 
                [f"- {slot}" for slot in ram['slots']] + 
                [f"Trống: {ram['empty_slots']} khe cắm - Tổng số khe: {ram['total_slots']}"]
            )

            storage = sys_data.get_storage_info()
            add_section('Ổ lưu trữ', [
                f"- {disk['name']} (Đã dùng: {disk['used']} GB / {disk['capacity']} GB) - {disk['percent']}%" if disk.get('type') == 'logical'
                else f"- {disk['name']} (Dung lượng: {disk['capacity']} GB - {disk['interface']})"
                for disk in storage
            ])

            office = sys_data.get_office_info()
            add_section('Microsoft Office', [f"- {office}"])

            doc.save(output_path)
            return True, output_path
        except Exception as e:
            return False, str(e)

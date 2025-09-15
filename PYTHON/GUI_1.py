import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import json
import os
from threading import Timer
import math

class LoanManagementSystem:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("ระบบจัดการกู้ยืมเงิน")
        self.window.geometry("1200x800")
        self.window.configure(bg='#f0f0f0')
        
        # กำหนดอัตราดอกเบี้ยตามกฎหมาย (ร้อยละต่อปี)
        self.legal_interest_rates = {
            'daily': 15.0,    # 15% ต่อปี สำหรับรายวัน
            'monthly': 15.0,  # 15% ต่อปี สำหรับรายเดือน
            'yearly': 15.0    # 15% ต่อปี สำหรับรายปี
        }
        
        self.loans = []
        self.load_data()
        
        self.setup_ui()
        self.start_reminder_system()
    
    def setup_ui(self):
        # หัวข้อหลัก
        title_label = tk.Label(self.window, text="ระบบจัดการกู้ยืมเงิน", 
                              font=('Arial', 24, 'bold'), bg='#f0f0f0', fg='#2c3e50')
        title_label.pack(pady=20)
        
        # สร้าง Notebook สำหรับแท็บต่างๆ
        notebook = ttk.Notebook(self.window)
        notebook.pack(fill='both', expand=True, padx=20, pady=10)
        
        # แท็บเพิ่มสัญญากู้ยืม
        self.create_loan_frame = ttk.Frame(notebook)
        notebook.add(self.create_loan_frame, text="เพิ่มสัญญากู้ยืม")
        self.setup_create_loan_tab()
        
        # แท็บรายการกู้ยืม
        self.loan_list_frame = ttk.Frame(notebook)
        notebook.add(self.loan_list_frame, text="รายการกู้ยืม")
        self.setup_loan_list_tab()
        
        # แท็บรายงาน
        self.report_frame = ttk.Frame(notebook)
        notebook.add(self.report_frame, text="รายงาน")
        self.setup_report_tab()
    
    def setup_create_loan_tab(self):
        # กรอบสำหรับฟอร์ม
        form_frame = ttk.LabelFrame(self.create_loan_frame, text="ข้อมูลสัญญากู้ยืม", padding=20)
        form_frame.pack(fill='x', padx=20, pady=20)
        
        # ชื่อผู้กู้
        tk.Label(form_frame, text="ชื่อผู้กู้:", font=('Arial', 12)).grid(row=0, column=0, sticky='w', pady=5)
        self.borrower_name = tk.Entry(form_frame, font=('Arial', 12), width=30)
        self.borrower_name.grid(row=0, column=1, pady=5, padx=(10, 0))
        
        # จำนวนเงินกู้
        tk.Label(form_frame, text="จำนวนเงินกู้ (บาท):", font=('Arial', 12)).grid(row=1, column=0, sticky='w', pady=5)
        self.loan_amount = tk.Entry(form_frame, font=('Arial', 12), width=30)
        self.loan_amount.grid(row=1, column=1, pady=5, padx=(10, 0))
        
        # ประเภทการชำระ
        tk.Label(form_frame, text="ประเภทการชำระ:", font=('Arial', 12)).grid(row=2, column=0, sticky='w', pady=5)
        self.payment_type = ttk.Combobox(form_frame, values=['daily', 'monthly', 'yearly'], 
                                       font=('Arial', 12), width=27, state='readonly')
        self.payment_type.grid(row=2, column=1, pady=5, padx=(10, 0))
        self.payment_type.set('monthly')
        
        # ระยะเวลา (งวด)
        tk.Label(form_frame, text="จำนวนงวด:", font=('Arial', 12)).grid(row=3, column=0, sticky='w', pady=5)
        self.loan_period = tk.Entry(form_frame, font=('Arial', 12), width=30)
        self.loan_period.grid(row=3, column=1, pady=5, padx=(10, 0))
        
        # วันที่เริ่ม
        tk.Label(form_frame, text="วันที่เริ่ม (DD/MM/YYYY):", font=('Arial', 12)).grid(row=4, column=0, sticky='w', pady=5)
        self.start_date = tk.Entry(form_frame, font=('Arial', 12), width=30)
        self.start_date.grid(row=4, column=1, pady=5, padx=(10, 0))
        self.start_date.insert(0, datetime.now().strftime("%d/%m/%Y"))
        
        # เบอร์โทรศัพท์
        tk.Label(form_frame, text="เบอร์โทรศัพท์:", font=('Arial', 12)).grid(row=5, column=0, sticky='w', pady=5)
        self.phone_number = tk.Entry(form_frame, font=('Arial', 12), width=30)
        self.phone_number.grid(row=5, column=1, pady=5, padx=(10, 0))
        
        # ปุ่มคำนวณ
        calculate_btn = tk.Button(form_frame, text="คำนวณยอดผ่อน", 
                                font=('Arial', 12), bg='#3498db', fg='white',
                                command=self.calculate_payment)
        calculate_btn.grid(row=6, column=0, columnspan=2, pady=20)
        
        # แสดงผลการคำนวณ
        self.calculation_result = tk.Text(form_frame, height=8, width=70, font=('Arial', 10))
        self.calculation_result.grid(row=7, column=0, columnspan=2, pady=10)
        
        # ปุ่มบันทึก
        save_btn = tk.Button(form_frame, text="บันทึกสัญญากู้ยืม", 
                           font=('Arial', 14, 'bold'), bg='#27ae60', fg='white',
                           command=self.save_loan)
        save_btn.grid(row=8, column=0, columnspan=2, pady=20)
    
    def setup_loan_list_tab(self):
        # กรอบสำหรับรายการ
        list_frame = ttk.Frame(self.loan_list_frame)
        list_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Treeview สำหรับแสดงรายการ
        columns = ('ID', 'ชื่อผู้กู้', 'จำนวนเงิน', 'ประเภท', 'งวด', 'วันที่เริ่ม', 'สถานะ')
        self.loan_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        # กำหนดหัวคอลัมน์
        for col in columns:
            self.loan_tree.heading(col, text=col)
            self.loan_tree.column(col, width=120)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.loan_tree.yview)
        self.loan_tree.configure(yscrollcommand=scrollbar.set)
        
        self.loan_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # ปุ่มจัดการ
        button_frame = ttk.Frame(self.loan_list_frame)
        button_frame.pack(fill='x', padx=20, pady=10)
        
        refresh_btn = tk.Button(button_frame, text="รีเฟรช", 
                              font=('Arial', 12), bg='#34495e', fg='white',
                              command=self.refresh_loan_list)
        refresh_btn.pack(side='left', padx=5)
        
        payment_btn = tk.Button(button_frame, text="บันทึกการชำระ", 
                              font=('Arial', 12), bg='#27ae60', fg='white',
                              command=self.record_payment)
        payment_btn.pack(side='left', padx=5)
        
        delete_btn = tk.Button(button_frame, text="ลบสัญญา", 
                             font=('Arial', 12), bg='#e74c3c', fg='white',
                             command=self.delete_loan)
        delete_btn.pack(side='left', padx=5)
    
    def setup_report_tab(self):
        # กรอบสำหรับรายงาน
        report_frame = ttk.LabelFrame(self.report_frame, text="รายงานสรุป", padding=20)
        report_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # แสดงสถิติ
        self.report_text = tk.Text(report_frame, height=25, width=100, font=('Arial', 11))
        self.report_text.pack(fill='both', expand=True)
        
        # ปุ่มรีเฟรชรายงาน
        refresh_report_btn = tk.Button(self.report_frame, text="รีเฟรชรายงาน", 
                                     font=('Arial', 12), bg='#9b59b6', fg='white',
                                     command=self.generate_report)
        refresh_report_btn.pack(pady=10)
    
    def calculate_payment(self):
        try:
            amount = float(self.loan_amount.get())
            period = int(self.loan_period.get())
            payment_type = self.payment_type.get()
            
            # คำนวณดอกเบี้ยตามประเภท
            annual_rate = self.legal_interest_rates[payment_type] / 100
            
            if payment_type == 'daily':
                daily_rate = annual_rate / 365
                total_interest = amount * daily_rate * period
                daily_payment = (amount + total_interest) / period
                
                result = f"การคำนวณสำหรับการชำระรายวัน:\n"
                result += f"เงินต้น: {amount:,.2f} บาท\n"
                result += f"อัตราดอกเบี้ย: {self.legal_interest_rates[payment_type]}% ต่อปี\n"
                result += f"ระยะเวลา: {period} วัน\n"
                result += f"ดอกเบี้ยรวม: {total_interest:,.2f} บาท\n"
                result += f"ยอดรวมทั้งหมด: {amount + total_interest:,.2f} บาท\n"
                result += f"ยอดชำระต่อวัน: {daily_payment:,.2f} บาท\n"
                
            elif payment_type == 'monthly':
                monthly_rate = annual_rate / 12
                # ใช้สูตร annuity
                monthly_payment = amount * (monthly_rate * (1 + monthly_rate)**period) / ((1 + monthly_rate)**period - 1)
                total_payment = monthly_payment * period
                total_interest = total_payment - amount
                
                result = f"การคำนวณสำหรับการชำระรายเดือน:\n"
                result += f"เงินต้น: {amount:,.2f} บาท\n"
                result += f"อัตราดอกเบี้ย: {self.legal_interest_rates[payment_type]}% ต่อปี\n"
                result += f"ระยะเวลา: {period} เดือน\n"
                result += f"ดอกเบี้ยรวม: {total_interest:,.2f} บาท\n"
                result += f"ยอดรวมทั้งหมด: {total_payment:,.2f} บาท\n"
                result += f"ยอดชำระต่อเดือน: {monthly_payment:,.2f} บาท\n"
                
            else:  # yearly
                yearly_interest = amount * annual_rate
                total_interest = yearly_interest * period
                yearly_payment = (amount + total_interest) / period
                
                result = f"การคำนวณสำหรับการชำระรายปี:\n"
                result += f"เงินต้น: {amount:,.2f} บาท\n"
                result += f"อัตราดอกเบี้ย: {self.legal_interest_rates[payment_type]}% ต่อปี\n"
                result += f"ระยะเวลา: {period} ปี\n"
                result += f"ดอกเบี้ยรวม: {total_interest:,.2f} บาท\n"
                result += f"ยอดรวมทั้งหมด: {amount + total_interest:,.2f} บาท\n"
                result += f"ยอดชำระต่อปี: {yearly_payment:,.2f} บาท\n"
            
            self.calculation_result.delete(1.0, tk.END)
            self.calculation_result.insert(1.0, result)
            
        except ValueError:
            messagebox.showerror("ข้อผิดพลาด", "กรุณากรอกข้อมูลตัวเลขให้ถูกต้อง")
    
    def save_loan(self):
        try:
            # ตรวจสอบข้อมูล
            if not all([self.borrower_name.get(), self.loan_amount.get(), 
                       self.loan_period.get(), self.start_date.get()]):
                messagebox.showerror("ข้อผิดพลาด", "กรุณากรอกข้อมูลให้ครบถ้วน")
                return
            
            amount = float(self.loan_amount.get())
            period = int(self.loan_period.get())
            start_date = datetime.strptime(self.start_date.get(), "%d/%m/%Y")
            
            # สร้างข้อมูลสัญญา
            loan = {
                'id': len(self.loans) + 1,
                'borrower_name': self.borrower_name.get(),
                'loan_amount': amount,
                'payment_type': self.payment_type.get(),
                'period': period,
                'start_date': start_date.strftime("%d/%m/%Y"),
                'phone_number': self.phone_number.get(),
                'payments_made': 0,
                'status': 'active',
                'created_date': datetime.now().strftime("%d/%m/%Y %H:%M:%S")
            }
            
            self.loans.append(loan)
            self.save_data()
            
            # ล้างฟอร์ม
            self.borrower_name.delete(0, tk.END)
            self.loan_amount.delete(0, tk.END)
            self.loan_period.delete(0, tk.END)
            self.phone_number.delete(0, tk.END)
            self.start_date.delete(0, tk.END)
            self.start_date.insert(0, datetime.now().strftime("%d/%m/%Y"))
            self.calculation_result.delete(1.0, tk.END)
            
            messagebox.showinfo("สำเร็จ", "บันทึกสัญญากู้ยืมเรียบร้อยแล้ว")
            self.refresh_loan_list()
            
        except ValueError:
            messagebox.showerror("ข้อผิดพลาด", "กรุณากรอกข้อมูลให้ถูกต้อง")
    
    def refresh_loan_list(self):
        # ล้างรายการเดิม
        for item in self.loan_tree.get_children():
            self.loan_tree.delete(item)
        
        # เพิ่มรายการใหม่
        for loan in self.loans:
            self.loan_tree.insert('', 'end', values=(
                loan['id'],
                loan['borrower_name'],
                f"{loan['loan_amount']:,.0f}",
                loan['payment_type'],
                f"{loan['payments_made']}/{loan['period']}",
                loan['start_date'],
                loan['status']
            ))
    
    def record_payment(self):
        selected = self.loan_tree.selection()
        if not selected:
            messagebox.showwarning("คำเตือน", "กรุณาเลือกสัญญาที่ต้องการบันทึกการชำระ")
            return
        
        item = self.loan_tree.item(selected[0])
        loan_id = int(item['values'][0])
        
        # หาสัญญาที่เลือก
        loan = next((l for l in self.loans if l['id'] == loan_id), None)
        if not loan:
            return
        
        if loan['payments_made'] >= loan['period']:
            messagebox.showinfo("แจ้งเตือน", "สัญญานี้ชำระครบแล้ว")
            return
        
        # บันทึกการชำระ
        loan['payments_made'] += 1
        if loan['payments_made'] >= loan['period']:
            loan['status'] = 'completed'
        
        self.save_data()
        self.refresh_loan_list()
        messagebox.showinfo("สำเร็จ", f"บันทึกการชำระงวดที่ {loan['payments_made']} เรียบร้อยแล้ว")
    
    def delete_loan(self):
        selected = self.loan_tree.selection()
        if not selected:
            messagebox.showwarning("คำเตือน", "กรุณาเลือกสัญญาที่ต้องการลบ")
            return
        
        if messagebox.askyesno("ยืนยัน", "คุณต้องการลบสัญญานี้หรือไม่?"):
            item = self.loan_tree.item(selected[0])
            loan_id = int(item['values'][0])
            
            self.loans = [l for l in self.loans if l['id'] != loan_id]
            self.save_data()
            self.refresh_loan_list()
            messagebox.showinfo("สำเร็จ", "ลบสัญญาเรียบร้อยแล้ว")
    
    def generate_report(self):
        active_loans = [l for l in self.loans if l['status'] == 'active']
        completed_loans = [l for l in self.loans if l['status'] == 'completed']
        
        total_active_amount = sum(l['loan_amount'] for l in active_loans)
        total_completed_amount = sum(l['loan_amount'] for l in completed_loans)
        
        overdue_loans = []
        for loan in active_loans:
            next_payment_date = self.get_next_payment_date(loan)
            if next_payment_date and next_payment_date < datetime.now():
                overdue_loans.append(loan)
        
        report = "=" * 60 + "\n"
        report += "รายงานสรุประบบกู้ยืมเงิน\n"
        report += "=" * 60 + "\n\n"
        report += f"วันที่สร้างรายงาน: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n\n"
        
        report += "สรุปภาพรวม:\n"
        report += "-" * 40 + "\n"
        report += f"จำนวนสัญญาทั้งหมด: {len(self.loans)} สัญญา\n"
        report += f"สัญญาที่ดำเนินอยู่: {len(active_loans)} สัญญา\n"
        report += f"สัญญาที่เสร็จสิ้น: {len(completed_loans)} สัญญา\n"
        report += f"สัญญาที่เกินกำหนด: {len(overdue_loans)} สัญญา\n\n"
        
        report += f"มูลค่าเงินกู้ที่ดำเนินอยู่: {total_active_amount:,.2f} บาท\n"
        report += f"มูลค่าเงินกู้ที่เสร็จสิ้น: {total_completed_amount:,.2f} บาท\n"
        report += f"มูลค่ารวมทั้งหมด: {total_active_amount + total_completed_amount:,.2f} บาท\n\n"
        
        if overdue_loans:
            report += "รายการเกินกำหนดชำระ:\n"
            report += "-" * 40 + "\n"
            for loan in overdue_loans:
                report += f"• {loan['borrower_name']} - {loan['loan_amount']:,.0f} บาท "
                report += f"(งวด {loan['payments_made']}/{loan['period']})\n"
                if loan['phone_number']:
                    report += f"  โทร: {loan['phone_number']}\n"
            report += "\n"
        
        report += "รายละเอียดสัญญาที่ดำเนินอยู่:\n"
        report += "-" * 40 + "\n"
        for loan in active_loans:
            report += f"#{loan['id']} {loan['borrower_name']}\n"
            report += f"  จำนวน: {loan['loan_amount']:,.0f} บาท\n"
            report += f"  ประเภท: {loan['payment_type']}\n"
            report += f"  ความคืบหน้า: {loan['payments_made']}/{loan['period']} งวด\n"
            next_date = self.get_next_payment_date(loan)
            if next_date:
                report += f"  กำหนดชำระถัดไป: {next_date.strftime('%d/%m/%Y')}\n"
            report += "\n"
        
        self.report_text.delete(1.0, tk.END)
        self.report_text.insert(1.0, report)
    
    def get_next_payment_date(self, loan):
        try:
            start_date = datetime.strptime(loan['start_date'], "%d/%m/%Y")
            payments_made = loan['payments_made']
            
            if loan['payment_type'] == 'daily':
                return start_date + timedelta(days=payments_made + 1)
            elif loan['payment_type'] == 'monthly':
                # คำนวณเดือนถัดไป
                months = payments_made + 1
                year = start_date.year + (start_date.month + months - 1) // 12
                month = (start_date.month + months - 1) % 12 + 1
                return datetime(year, month, start_date.day)
            elif loan['payment_type'] == 'yearly':
                return datetime(start_date.year + payments_made + 1, start_date.month, start_date.day)
        except:
            return None
    
    def start_reminder_system(self):
        """เริ่มระบบเตือน"""
        def check_reminders():
            today = datetime.now().date()
            
            for loan in self.loans:
                if loan['status'] != 'active':
                    continue
                
                next_payment_date = self.get_next_payment_date(loan)
                if not next_payment_date:
                    continue
                
                days_until_payment = (next_payment_date.date() - today).days
                
                # เตือนล่วงหน้า 3 วัน, 1 วัน, และวันครบกำหนด
                if days_until_payment in [3, 1, 0]:
                    self.show_reminder(loan, days_until_payment)
                elif days_until_payment < 0:  # เกินกำหนด
                    self.show_overdue_reminder(loan, abs(days_until_payment))
            
            # ตั้งเวลาเช็คใหม่ในอีก 1 ชั่วโมง
            Timer(3600, check_reminders).start()
        
        # เริ่มเช็คทันที
        check_reminders()
    
    def show_reminder(self, loan, days_until):
        if days_until == 0:
            message = f"วันนี้ครบกำหนดชำระ!\n\n"
        else:
            message = f"อีก {days_until} วัน ครบกำหนดชำระ\n\n"
        
        message += f"ชื่อ: {loan['borrower_name']}\n"
        message += f"จำนวน: {loan['loan_amount']:,.0f} บาท\n"
        message += f"งวดที่: {loan['payments_made'] + 1}/{loan['period']}\n"
        if loan['phone_number']:
            message += f"โทร: {loan['phone_number']}"
        
        messagebox.showwarning("เตือนการชำระ", message)
    
    def show_overdue_reminder(self, loan, days_overdue):
        message = f"เกินกำหนดชำระแล้ว {days_overdue} วัน!\n\n"
        message += f"ชื่อ: {loan['borrower_name']}\n"
        message += f"จำนวน: {loan['loan_amount']:,.0f} บาท\n"
        message += f"งวดที่: {loan['payments_made'] + 1}/{loan['period']}\n"
        if loan['phone_number']:
            message += f"โทร: {loan['phone_number']}"
        
        messagebox.showerror("เกินกำหนดชำระ", message)
    
    def save_data(self):
        """บันทึกข้อมูลลงไฟล์"""
        with open('loan_data.json', 'w', encoding='utf-8') as f:
            json.dump(self.loans, f, ensure_ascii=False, indent=2)
    
    def load_data(self):
        """โหลดข้อมูลจากไฟล์"""
        if os.path.exists('loan_data.json'):
            try:
                with open('loan_data.json', 'r', encoding='utf-8') as f:
                    self.loans = json.load(f)
            except:
                self.loans = []
        else:
            self.loans = []
    
    def run(self):
        # โหลดข้อมูลเริ่มต้น
        self.refresh_loan_list()
        self.generate_report()
        
        # รันโปรแกรม
        self.window.mainloop()

if __name__ == "__main__":
    app = LoanManagementSystem()
    app.run()

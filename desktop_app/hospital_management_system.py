import customtkinter as ctk
from tkinter import messagebox
import datetime

# ================== CONFIGURATION & THEME ==================

ctk.set_appearance_mode("Light")  
ctk.set_default_color_theme("blue")

class Theme:
    # Color Palette
    PRIMARY = "#005691"        # Professional Blue
    ACCENT = "#00A8CC"         # Cyan/Teal Accent
    SIDEBAR = "#1F2937"        # Dark Slate
    BG_MAIN = "#F3F4F6"        # Light Gray Background
    CARD_BG = "#FFFFFF"        # White Card
    TEXT_MAIN = "#111827"      # Almost Black
    TEXT_SUB = "#6B7280"       # Gray Text
    SUCCESS = "#10B981"        # Green
    WARNING = "#F59E0B"        # Orange
    DANGER = "#EF4444"         # Red

# ================== DATA STORE (Logic) ==================

class DataStore:
    def __init__(self):
        self.patients = {}
        self.orders = {}
        self.invoices = {}
        self.next_mrn = 1000
        self.next_order = 1
        self.next_invoice = 1

    def generate_mrn(self):
        mrn = str(self.next_mrn)
        self.next_mrn += 1
        return mrn

    def generate_order_id(self):
        oid = f"{self.next_order:04d}"
        self.next_order += 1
        return oid

    def generate_invoice_id(self):
        iid = f"INV-{self.next_invoice:03d}"
        self.next_invoice += 1
        return iid

store = DataStore()

# ================== UI COMPONENTS ==================

class Sidebar(ctk.CTkFrame):
    """A reusable sidebar component for consistent navigation look."""
    def __init__(self, master, title, role, username, logout_command, **kwargs):
        super().__init__(master, fg_color=Theme.SIDEBAR, width=220, corner_radius=0, **kwargs)
        self.grid_rowconfigure(4, weight=1) # Spacer

        # Logo / Brand
        self.logo_label = ctk.CTkLabel(
            self, text="🏥 MedSys Pro",
            font=ctk.CTkFont("Roboto", 22, "bold"),
            text_color="white"
        )
        self.logo_label.grid(row=0, column=0, padx=20, pady=(30, 10), sticky="w")

        self.role_label = ctk.CTkLabel(
            self, text=f"{role} Module",
            font=ctk.CTkFont("Roboto", 12),
            text_color=Theme.ACCENT
        )
        self.role_label.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="w")

        # Separator
        self.sep = ctk.CTkFrame(self, height=2, fg_color="#374151")
        self.sep.grid(row=2, column=0, sticky="ew", padx=20, pady=10)

        # User Info
        self.user_lbl = ctk.CTkLabel(
            self, text=f"👤 {username}",
            font=ctk.CTkFont("Roboto", 13),
            text_color="#9CA3AF"
        )
        self.user_lbl.grid(row=3, column=0, padx=20, pady=10, sticky="w")

        # Logout at bottom
        self.logout_btn = ctk.CTkButton(
            self, text="🚪 Sign Out",
            fg_color="transparent", border_width=1, border_color="#EF4444",
            text_color="#EF4444", hover_color="#7f1d1d",
            command=logout_command
        )
        self.logout_btn.grid(row=5, column=0, padx=20, pady=30, sticky="ew")

class StatCard(ctk.CTkFrame):
    """A small dashboard widget to show stats."""
    def __init__(self, master, label, value, icon="📊", **kwargs):
        super().__init__(master, fg_color=Theme.CARD_BG, corner_radius=10, **kwargs)
        self.rowconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)

        self.icon_lbl = ctk.CTkLabel(self, text=icon, font=ctk.CTkFont(size=24))
        self.icon_lbl.grid(row=0, column=0, rowspan=2, padx=15, pady=15)

        self.val_lbl = ctk.CTkLabel(self, text=value, font=ctk.CTkFont(size=20, weight="bold"), text_color=Theme.PRIMARY)
        self.val_lbl.grid(row=0, column=1, sticky="sw", padx=(0,15))

        self.lbl = ctk.CTkLabel(self, text=label, font=ctk.CTkFont(size=11), text_color=Theme.TEXT_SUB)
        self.lbl.grid(row=1, column=1, sticky="nw", padx=(0,15))

# ================== PHARMACY MODULE ==================

class PharmacyHome(ctk.CTk):
    def __init__(self, username="User"):
        super().__init__()
        self.title("MedSys | Pharmacy")
        self.geometry("1100x650")
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # 1. Sidebar
        self.sidebar = Sidebar(self, "Pharmacy", "Pharmacy", username, self.logout)
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        # 2. Main Content Area
        self.main_area = ctk.CTkFrame(self, fg_color=Theme.BG_MAIN, corner_radius=0)
        self.main_area.grid(row=0, column=1, sticky="nsew")
        self.main_area.grid_columnconfigure(0, weight=4) # List
        self.main_area.grid_columnconfigure(1, weight=3) # Detail
        self.main_area.grid_rowconfigure(1, weight=1)

        # Header
        self.header = ctk.CTkLabel(self.main_area, text="💊 Medication Orders", font=ctk.CTkFont(size=24, weight="bold"), text_color=Theme.TEXT_MAIN)
        self.header.grid(row=0, column=0, sticky="w", padx=30, pady=(30, 20))

        # --- LEFT: Orders List ---
        self.left_frame = ctk.CTkFrame(self.main_area, fg_color=Theme.CARD_BG, corner_radius=15)
        self.left_frame.grid(row=1, column=0, sticky="nsew", padx=(30, 15), pady=(0, 30))
        self.left_frame.grid_rowconfigure(2, weight=1)
        self.left_frame.grid_columnconfigure(0, weight=1)

        # Search
        self.search_frame = ctk.CTkFrame(self.left_frame, fg_color="transparent")
        self.search_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=20)
        
        self.search_entry = ctk.CTkEntry(self.search_frame, placeholder_text="🔍 Search Order ID or MRN...", height=40)
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        ctk.CTkButton(self.search_frame, text="Search", fg_color=Theme.PRIMARY, height=40, command=self.search_orders).pack(side="right")

        # Scrollable List Container
        self.list_header = ctk.CTkLabel(self.left_frame, text="Active Orders", font=ctk.CTkFont(size=14, weight="bold"), text_color=Theme.TEXT_SUB)
        self.list_header.grid(row=1, column=0, sticky="w", padx=20)

        self.orders_scroll = ctk.CTkScrollableFrame(self.left_frame, fg_color="transparent")
        self.orders_scroll.grid(row=2, column=0, sticky="nsew", padx=10, pady=10)

        # --- RIGHT: Details ---
        self.right_frame = ctk.CTkFrame(self.main_area, fg_color=Theme.CARD_BG, corner_radius=15)
        self.right_frame.grid(row=1, column=1, sticky="nsew", padx=(15, 30), pady=(0, 30))
        self.right_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(self.right_frame, text="Order Details", font=ctk.CTkFont(size=18, weight="bold")).grid(row=0, column=0, columnspan=2, pady=20, padx=20, sticky="w")

        # Inputs
        self.oid_entry = self.create_field(1, "Order ID")
        self.mrn_entry = self.create_field(2, "MRN")
        self.pat_entry = self.create_field(3, "Patient Name")
        self.med_entry = self.create_field(4, "Medication")
        self.dose_entry = self.create_field(5, "Dosage")
        
        ctk.CTkLabel(self.right_frame, text="Status", font=ctk.CTkFont(size=12, weight="bold")).grid(row=6, column=0, sticky="w", padx=20, pady=5)
        self.status_var = ctk.StringVar(value="Pending")
        self.status_combo = ctk.CTkComboBox(self.right_frame, variable=self.status_var, values=["Pending", "Dispensed", "Cancelled"], width=200)
        self.status_combo.grid(row=6, column=1, sticky="ew", padx=20, pady=5)

        ctk.CTkLabel(self.right_frame, text="Pharmacist Notes", font=ctk.CTkFont(size=12, weight="bold")).grid(row=7, column=0, sticky="nw", padx=20, pady=10)
        self.notes_box = ctk.CTkTextbox(self.right_frame, height=80, border_color="#E5E7EB", border_width=2)
        self.notes_box.grid(row=7, column=1, sticky="ew", padx=20, pady=10)

        # Buttons
        self.btn_frame = ctk.CTkFrame(self.right_frame, fg_color="transparent")
        self.btn_frame.grid(row=8, column=0, columnspan=2, sticky="ew", padx=20, pady=20)
        
        ctk.CTkButton(self.btn_frame, text="✔ Dispense", fg_color=Theme.SUCCESS, hover_color="#059669", command=self.mark_dispensed).pack(side="left", expand=True, fill="x", padx=5)
        ctk.CTkButton(self.btn_frame, text="💾 Save/Update", fg_color=Theme.PRIMARY, command=self._save_current_order_to_store).pack(side="left", expand=True, fill="x", padx=5)
        ctk.CTkButton(self.btn_frame, text="✕ Clear", fg_color=Theme.TEXT_SUB, command=self.clear_form).pack(side="left", expand=True, fill="x", padx=5)

        self.refresh_list()

    def create_field(self, row, text):
        ctk.CTkLabel(self.right_frame, text=text, font=ctk.CTkFont(size=12, weight="bold"), text_color="#4B5563").grid(row=row, column=0, sticky="w", padx=20, pady=5)
        entry = ctk.CTkEntry(self.right_frame, height=35)
        entry.grid(row=row, column=1, sticky="ew", padx=20, pady=5)
        return entry

    def refresh_list(self):
        # Clear existing
        for widget in self.orders_scroll.winfo_children():
            widget.destroy()

        if not store.orders:
            ctk.CTkLabel(self.orders_scroll, text="No active orders found.", text_color="gray").pack(pady=20)
            return

        # Render rows
        for oid, order in store.orders.items():
            self.draw_order_row(oid, order)

    def draw_order_row(self, oid, order):
        # A card-like row
        row_frame = ctk.CTkFrame(self.orders_scroll, fg_color="white", border_width=1, border_color="#E5E7EB")
        row_frame.pack(fill="x", pady=5, padx=5)
        
        # Color strip based on status
        color = Theme.WARNING if order['status'] == 'Pending' else Theme.SUCCESS if order['status'] == 'Dispensed' else Theme.DANGER
        strip = ctk.CTkFrame(row_frame, width=5, fg_color=color, corner_radius=0)
        strip.pack(side="left", fill="y")

        info_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
        info_frame.pack(side="left", padx=10, pady=10)

        ctk.CTkLabel(info_frame, text=f"Order #{oid}", font=ctk.CTkFont(weight="bold")).pack(anchor="w")
        ctk.CTkLabel(info_frame, text=f"{order.get('medication')} ({order.get('mrn')})", font=ctk.CTkFont(size=11), text_color="gray").pack(anchor="w")

        ctk.CTkButton(row_frame, text="Select", width=60, height=25, fg_color="#E5E7EB", text_color="black", hover_color="#D1D5DB", 
                      command=lambda o=order: self.load_order_into_form(o)).pack(side="right", padx=10)

    # ... [Logic methods remain largely the same, just mapped to new UI] ...
    def load_order_into_form(self, order):
        self.clear_form()
        self.oid_entry.insert(0, order.get("order_id", ""))
        self.mrn_entry.insert(0, order.get("mrn", ""))
        self.pat_entry.insert(0, order.get("patient_name", ""))
        self.med_entry.insert(0, order.get("medication", ""))
        self.dose_entry.insert(0, order.get("dose", ""))
        self.status_var.set(order.get("status", "Pending"))
        self.notes_box.insert("1.0", order.get("notes", ""))

    def _save_current_order_to_store(self):
        oid = self.oid_entry.get().strip()
        if not oid: oid = store.generate_order_id(); self.oid_entry.insert(0, oid)
        
        order = store.orders.get(oid, {})
        order.update({
            "order_id": oid,
            "mrn": self.mrn_entry.get().strip(),
            "patient_name": self.pat_entry.get().strip(),
            "medication": self.med_entry.get().strip(),
            "dose": self.dose_entry.get().strip(),
            "status": self.status_var.get(),
            "notes": self.notes_box.get("1.0", "end").strip()
        })
        store.orders[oid] = order
        self.refresh_list()
        messagebox.showinfo("Success", "Order saved.")

    def search_orders(self):
        key = self.search_entry.get().strip()
        if not key: self.refresh_list(); return
        # Simple filter logic
        found = {k: v for k, v in store.orders.items() if key in k or key in v.get('mrn', '')}
        
        for widget in self.orders_scroll.winfo_children(): widget.destroy()
        for oid, order in found.items(): self.draw_order_row(oid, order)

    def mark_dispensed(self):
        self.status_var.set("Dispensed")
        self._save_current_order_to_store()

    def clear_form(self):
        for e in [self.oid_entry, self.mrn_entry, self.pat_entry, self.med_entry, self.dose_entry]:
            e.delete(0, "end")
        self.notes_box.delete("1.0", "end")
        self.status_var.set("Pending")

    def logout(self):
        self.destroy()
        LoginWindow().mainloop()

# ================== BILLING MODULE ==================

class BillingHome(ctk.CTk):
    def __init__(self, username="User"):
        super().__init__()
        self.title("MedSys | Billing")
        self.geometry("1100x650")
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = Sidebar(self, "Billing", "Billing", username, self.logout)
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        self.main_area = ctk.CTkFrame(self, fg_color=Theme.BG_MAIN, corner_radius=0)
        self.main_area.grid(row=0, column=1, sticky="nsew")
        self.main_area.grid_columnconfigure((0,1), weight=1)
        self.main_area.grid_rowconfigure(2, weight=1)

        # Header
        ctk.CTkLabel(self.main_area, text="💳 Billing & Invoices", font=ctk.CTkFont(size=24, weight="bold"), text_color=Theme.TEXT_MAIN).grid(row=0, column=0, sticky="w", padx=30, pady=(30, 20))

        # Top Stats
        stats_frame = ctk.CTkFrame(self.main_area, fg_color="transparent")
        stats_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=30, pady=(0, 20))
        stats_frame.grid_columnconfigure((0,1,2), weight=1)
        
        StatCard(stats_frame, "Total Invoices", str(len(store.invoices)), "📄").grid(row=0, column=0, sticky="ew", padx=(0,10))
        # Simple calc for display
        total_rev = sum(i.get('paid', 0) for i in store.invoices.values())
        StatCard(stats_frame, "Revenue Collected", f"{total_rev:,.0f} SAR", "💰").grid(row=0, column=1, sticky="ew", padx=10)
        pending_cnt = sum(1 for i in store.invoices.values() if i.get('status') == 'Unpaid')
        StatCard(stats_frame, "Pending Payments", str(pending_cnt), "⏳").grid(row=0, column=2, sticky="ew", padx=(10,0))

        # --- Content Split ---
        content_split = ctk.CTkFrame(self.main_area, fg_color="transparent")
        content_split.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=30, pady=(0, 30))
        content_split.grid_columnconfigure(0, weight=1)
        content_split.grid_columnconfigure(1, weight=1)

        # List (Left)
        list_card = ctk.CTkFrame(content_split, fg_color=Theme.CARD_BG, corner_radius=15)
        list_card.grid(row=0, column=0, sticky="nsew", padx=(0, 15))
        list_card.grid_rowconfigure(1, weight=1)
        list_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(list_card, text="Recent Invoices", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, sticky="w", padx=20, pady=15)
        
        self.invoice_scroll = ctk.CTkScrollableFrame(list_card, fg_color="transparent")
        self.invoice_scroll.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))

        # Detail (Right)
        detail_card = ctk.CTkFrame(content_split, fg_color=Theme.CARD_BG, corner_radius=15)
        detail_card.grid(row=0, column=1, sticky="nsew", padx=(15, 0))
        detail_card.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(detail_card, text="Invoice Processing", font=ctk.CTkFont(size=16, weight="bold")).grid(row=0, column=0, columnspan=2, sticky="w", padx=20, pady=20)
        
        self.inv_id_entry = self.field(detail_card, 1, "Invoice ID")
        self.mrn_entry = self.field(detail_card, 2, "MRN")
        self.pat_entry = self.field(detail_card, 3, "Patient Name")
        self.total_entry = self.field(detail_card, 4, "Total Amount (SAR)")
        self.paid_entry = self.field(detail_card, 5, "Paid Amount (SAR)")

        ctk.CTkLabel(detail_card, text="Payment Method", font=ctk.CTkFont(weight="bold")).grid(row=6, column=0, sticky="w", padx=20, pady=5)
        self.method_var = ctk.StringVar(value="Cash")
        ctk.CTkComboBox(detail_card, variable=self.method_var, values=["Cash", "Card", "Insurance"]).grid(row=6, column=1, sticky="ew", padx=20, pady=5)

        ctk.CTkButton(detail_card, text="Generate / Save", height=40, fg_color=Theme.PRIMARY, command=self.save_invoice).grid(row=8, column=0, columnspan=2, sticky="ew", padx=20, pady=(30, 10))
        ctk.CTkButton(detail_card, text="Mark Fully Paid", height=30, fg_color=Theme.SUCCESS, command=self.mark_paid).grid(row=9, column=0, columnspan=2, sticky="ew", padx=20, pady=(0, 20))

        self.refresh_list()

    def field(self, parent, row, text):
        ctk.CTkLabel(parent, text=text, text_color="#4B5563").grid(row=row, column=0, sticky="w", padx=20, pady=5)
        e = ctk.CTkEntry(parent, height=32)
        e.grid(row=row, column=1, sticky="ew", padx=20, pady=5)
        return e

    def refresh_list(self):
        for w in self.invoice_scroll.winfo_children(): w.destroy()
        if not store.invoices:
            ctk.CTkLabel(self.invoice_scroll, text="No invoices found.").pack(pady=20)
            return
        
        for iid, inv in store.invoices.items():
            f = ctk.CTkFrame(self.invoice_scroll, fg_color="white", border_width=1, border_color="#E5E7EB")
            f.pack(fill="x", pady=5, padx=5)
            
            # Status dot
            col = Theme.SUCCESS if inv['status'] == 'Paid' else Theme.DANGER
            ctk.CTkFrame(f, width=5, fg_color=col).pack(side="left", fill="y")
            
            info = ctk.CTkFrame(f, fg_color="transparent")
            info.pack(side="left", padx=10, pady=10)
            ctk.CTkLabel(info, text=f"{iid}", font=ctk.CTkFont(weight="bold")).pack(anchor="w")
            ctk.CTkLabel(info, text=f"{inv['total']} SAR - {inv['status']}", font=ctk.CTkFont(size=11), text_color="gray").pack(anchor="w")
            
            ctk.CTkButton(f, text="Edit", width=50, height=25, fg_color="#F3F4F6", text_color="black", command=lambda x=inv: self.load_inv(x)).pack(side="right", padx=10)

    def load_inv(self, inv):
        self.inv_id_entry.delete(0, "end"); self.inv_id_entry.insert(0, inv['invoice_id'])
        self.mrn_entry.delete(0, "end"); self.mrn_entry.insert(0, inv['mrn'])
        self.pat_entry.delete(0, "end"); self.pat_entry.insert(0, inv['patient_name'])
        self.total_entry.delete(0, "end"); self.total_entry.insert(0, str(inv['total']))
        self.paid_entry.delete(0, "end"); self.paid_entry.insert(0, str(inv['paid']))
        self.method_var.set(inv.get('payment_method', 'Cash'))

    def save_invoice(self):
        iid = self.inv_id_entry.get().strip()
        if not iid: iid = store.generate_invoice_id(); self.inv_id_entry.insert(0, iid)
        
        try:
            tot = float(self.total_entry.get() or 0)
            pd = float(self.paid_entry.get() or 0)
        except: messagebox.showerror("Error", "Invalid amounts"); return

        status = "Paid" if pd >= tot and tot > 0 else "Unpaid" if pd == 0 else "Partially Paid"
        
        store.invoices[iid] = {
            "invoice_id": iid, "mrn": self.mrn_entry.get(), "patient_name": self.pat_entry.get(),
            "total": tot, "paid": pd, "status": status, "payment_method": self.method_var.get()
        }
        self.refresh_list()
        messagebox.showinfo("Saved", "Invoice processed.")

    def mark_paid(self):
        tot = self.total_entry.get()
        self.paid_entry.delete(0, "end"); self.paid_entry.insert(0, tot)
        self.save_invoice()

    def logout(self):
        self.destroy(); LoginWindow().mainloop()


# ================== RECEPTION MODULE ==================

class ReceptionHome(ctk.CTk):
    def __init__(self, username="User"):
        super().__init__()
        self.title("MedSys | Reception")
        self.geometry("1150x700")
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = Sidebar(self, "Reception", "Reception", username, self.logout)
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        # Main Layout
        self.main_area = ctk.CTkFrame(self, fg_color=Theme.BG_MAIN, corner_radius=0)
        self.main_area.grid(row=0, column=1, sticky="nsew")
        self.main_area.grid_rowconfigure(1, weight=1)
        self.main_area.grid_columnconfigure(0, weight=1)

        # Header
        head = ctk.CTkFrame(self.main_area, fg_color=Theme.CARD_BG, height=80, corner_radius=0)
        head.grid(row=0, column=0, sticky="ew")
        ctk.CTkLabel(head, text="Patient Registration", font=ctk.CTkFont(size=24, weight="bold")).pack(side="left", padx=30, pady=20)

        # Tab View for cleaner interface
        self.tabs = ctk.CTkTabview(self.main_area, fg_color="transparent")
        self.tabs.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        
        self.tab_reg = self.tabs.add("  📝 Registration & Info  ")
        self.tab_search = self.tabs.add("  🔍 Patient Directory  ")

        # === REGISTRATION TAB ===
        self.tab_reg.grid_columnconfigure(0, weight=1)
        self.tab_reg.grid_columnconfigure(1, weight=2)
        
        # Actions Panel (Left)
        reg_actions = ctk.CTkFrame(self.tab_reg, fg_color=Theme.CARD_BG, corner_radius=15)
        reg_actions.grid(row=0, column=0, sticky="nsew", padx=(0, 15), pady=10)
        
        ctk.CTkLabel(reg_actions, text="Actions", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=20, padx=20, anchor="w")
        
        self.action_btn(reg_actions, "➕ Register New", Theme.PRIMARY, self.register_patient)
        self.action_btn(reg_actions, "💾 Update Info", Theme.ACCENT, self.update_patient)
        ctk.CTkFrame(reg_actions, height=2, fg_color="#F3F4F6").pack(fill="x", pady=10, padx=20)
        self.action_btn(reg_actions, "💊 Create Order", Theme.SIDEBAR, self.create_order)
        self.action_btn(reg_actions, "📋 Patient History", Theme.SIDEBAR, self.view_history)
        self.action_btn(reg_actions, "📄 Print Face Sheet", Theme.SIDEBAR, self.generate_face_sheet)

        # Form Panel (Right)
        form_card = ctk.CTkFrame(self.tab_reg, fg_color=Theme.CARD_BG, corner_radius=15)
        form_card.grid(row=0, column=1, sticky="nsew", pady=10)
        
        ctk.CTkLabel(form_card, text="Patient Details", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=20, padx=30, anchor="w")
        
        form_grid = ctk.CTkFrame(form_card, fg_color="transparent")
        form_grid.pack(fill="both", expand=True, padx=30)
        form_grid.grid_columnconfigure(1, weight=1)

        self.mr_entry = self.add_field(form_grid, 0, "MR Number")
        self.name_entry = self.add_field(form_grid, 1, "Full Name")
        self.age_entry = self.add_field(form_grid, 2, "Age")
        self.phone_entry = self.add_field(form_grid, 3, "Phone")
        
        ctk.CTkLabel(form_grid, text="Gender").grid(row=4, column=0, sticky="w", pady=10)
        self.gender_var = ctk.StringVar(value="Male")
        ctk.CTkComboBox(form_grid, variable=self.gender_var, values=["Male", "Female"]).grid(row=4, column=1, sticky="ew", pady=10)

        ctk.CTkLabel(form_grid, text="Address").grid(row=5, column=0, sticky="nw", pady=10)
        self.addr_txt = ctk.CTkTextbox(form_grid, height=80, border_color="#E5E7EB", border_width=2)
        self.addr_txt.grid(row=5, column=1, sticky="ew", pady=10)

        # === DIRECTORY TAB ===
        self.search_entry = ctk.CTkEntry(self.tab_search, placeholder_text="Search Name or MRN...", height=40)
        self.search_entry.pack(fill="x", padx=20, pady=20)
        ctk.CTkButton(self.tab_search, text="Search", fg_color=Theme.PRIMARY, command=self.do_search).pack(padx=20)
        
        self.dir_scroll = ctk.CTkScrollableFrame(self.tab_search, fg_color="transparent")
        self.dir_scroll.pack(fill="both", expand=True, padx=20, pady=20)
        self.refresh_directory()

    def action_btn(self, parent, text, color, cmd):
        ctk.CTkButton(parent, text=text, fg_color=color, height=40, anchor="w", command=cmd).pack(fill="x", padx=20, pady=5)

    def add_field(self, parent, row, text):
        ctk.CTkLabel(parent, text=text).grid(row=row, column=0, sticky="w", pady=10)
        e = ctk.CTkEntry(parent, height=35)
        e.grid(row=row, column=1, sticky="ew", pady=10, padx=(10,0))
        return e

    # --- Logic ---

    def do_search(self):
        val = self.search_entry.get().lower()
        self.refresh_directory(filter_txt=val)

    def refresh_directory(self, filter_txt=""):
        for w in self.dir_scroll.winfo_children(): w.destroy()
        
        for mrn, p in store.patients.items():
            if filter_txt and (filter_txt not in mrn and filter_txt not in p['name'].lower()):
                continue
            
            row = ctk.CTkFrame(self.dir_scroll, fg_color="white")
            row.pack(fill="x", pady=5)
            
            ctk.CTkLabel(row, text=f"👤 {p['name']}", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=10, pady=10)
            ctk.CTkLabel(row, text=f"MRN: {mrn} | {p['gender']} | {p['phone']}", text_color="gray").pack(side="left", padx=10)
            ctk.CTkButton(row, text="Load", width=60, fg_color=Theme.ACCENT, command=lambda x=p: self.load_patient(x)).pack(side="right", padx=10)

    def load_patient(self, p):
        self.mr_entry.delete(0, "end"); self.mr_entry.insert(0, p['mrn'])
        self.name_entry.delete(0, "end"); self.name_entry.insert(0, p['name'])
        self.age_entry.delete(0, "end"); self.age_entry.insert(0, p['age'])
        self.phone_entry.delete(0, "end"); self.phone_entry.insert(0, p['phone'])
        self.gender_var.set(p['gender'])
        self.addr_txt.delete("1.0", "end"); self.addr_txt.insert("1.0", p['address'])
        self.tabs.set("  📝 Registration & Info  ")

    def register_patient(self):
        mrn = store.generate_mrn()
        self.mr_entry.delete(0, "end"); self.mr_entry.insert(0, mrn)
        self.update_patient()
        
    def update_patient(self):
        mrn = self.mr_entry.get()
        if not mrn: return
        store.patients[mrn] = {
            "mrn": mrn, "name": self.name_entry.get(), "age": self.age_entry.get(),
            "gender": self.gender_var.get(), "phone": self.phone_entry.get(),
            "address": self.addr_txt.get("1.0", "end").strip()
        }
        messagebox.showinfo("Success", "Patient saved.")
        self.refresh_directory()

    def create_order(self):
        mrn = self.mr_entry.get()
        if not mrn or mrn not in store.patients: messagebox.showerror("Error", "Load patient first."); return
        oid = store.generate_order_id()
        store.orders[oid] = {
            "order_id": oid, "mrn": mrn, "patient_name": self.name_entry.get(),
            "medication": "", "dose": "", "status": "Pending", "notes": ""
        }
        messagebox.showinfo("Order Created", f"Order {oid} created for Pharmacy.")

    def view_history(self):
        # (Simplified for brevity - pop up)
        mrn = self.mr_entry.get()
        if not mrn: return
        
        hist_win = ctk.CTkToplevel(self)
        hist_win.geometry("400x400")
        hist_win.title(f"History - {mrn}")
        txt = ctk.CTkTextbox(hist_win)
        txt.pack(fill="both", expand=True)
        
        txt.insert("end", f"HISTORY FOR {self.name_entry.get()}\n\nORDERS:\n")
        for o in store.orders.values():
            if o['mrn'] == mrn: txt.insert("end", f"- {o['order_id']}: {o['medication']} ({o['status']})\n")
        txt.insert("end", "\nINVOICES:\n")
        for i in store.invoices.values():
            if i['mrn'] == mrn: txt.insert("end", f"- {i['invoice_id']}: {i['total']} SAR ({i['status']})\n")

    def generate_face_sheet(self):
        pass # Placeholder

    def logout(self):
        self.destroy(); LoginWindow().mainloop()

# ================== LOGIN ==================

class LoginWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("MedSys | Login")
        self.geometry("800x500")
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Left Side (Branding)
        left = ctk.CTkFrame(self, fg_color=Theme.PRIMARY, corner_radius=0)
        left.grid(row=0, column=0, sticky="nsew")
        
        ctk.CTkLabel(left, text="🏥", font=ctk.CTkFont(size=80)).pack(expand=True, pady=(0, 20))
        ctk.CTkLabel(left, text="MedSys Pro", font=ctk.CTkFont("Roboto", 30, "bold"), text_color="white").pack()
        ctk.CTkLabel(left, text="Hospital Management System", text_color="#E0E7FF").pack(pady=10)

        # Right Side (Form)
        right = ctk.CTkFrame(self, fg_color="white", corner_radius=0)
        right.grid(row=0, column=1, sticky="nsew")
        right.pack_propagate(False)

        frame = ctk.CTkFrame(right, fg_color="transparent")
        frame.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(frame, text="Welcome Back", font=ctk.CTkFont("Segoe UI", 24, "bold"), text_color="#1F2937").pack(pady=30)
        
        self.user = ctk.CTkEntry(frame, placeholder_text="Username", width=250, height=45)
        self.user.pack(pady=10)
        
        self.pwd = ctk.CTkEntry(frame, placeholder_text="Password", show="*", width=250, height=45)
        self.pwd.pack(pady=10)
        
        ctk.CTkButton(frame, text="Secure Login", width=250, height=45, fg_color=Theme.PRIMARY, command=self.do_login).pack(pady=20)
        
        self.lbl_err = ctk.CTkLabel(frame, text="", text_color="red")
        self.lbl_err.pack()
        
        ctk.CTkLabel(frame, text="Demo usernames: reception, pharmacy, billing'", font=ctk.CTkFont(size=10), text_color="gray").pack(pady=20)

    def do_login(self):
        u = self.user.get().lower().strip()
        p = self.pwd.get().strip()
        
        if p != "123456":
            self.lbl_err.configure(text="Invalid password for demo mode. (Try 123456)")
            return

        self.destroy()
        if u in ["reception", "admin"]: ReceptionHome(u).mainloop()
        elif u in ["pharmacy", "pharma"]: PharmacyHome(u).mainloop()
        elif u in ["billing", "finance"]: BillingHome(u).mainloop()
        else: LoginWindow().mainloop() # Restart if invalid user

if __name__ == "__main__":
    app = LoginWindow()
    app.mainloop()
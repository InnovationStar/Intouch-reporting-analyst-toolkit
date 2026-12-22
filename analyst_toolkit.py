"""
InTouch — Reporting Analyst Universal Toolkit (Power BI Prep & Excel Vault)
Created & Coded by: Yasser ELmorsy | Reporting Analyst
Copyright (c) 2026 Yasser ELmorsy — InTouch. All Rights Reserved.
"""

import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import threading
import queue
import time
import random
import math
import zipfile
from datetime import datetime
from pathlib import Path
import pandas as pd
import openpyxl

from toolkit_core import (
    THEMES,
    FIDELITY_MODES,
    HACKER_LOGS,
    hash_password,
    load_vault,
    save_vault,
    verify_and_consume_license,
    copy_cell_style,
    get_safe_output_path,
    process_clean_workbook,
    xml_unprotect_and_unhide,
    README_SECTIONS,
    get_readme_text,
    render_rich_readme,
)

# =============================================================================
# LOGIN & LICENSE ACTIVATION WINDOW
# =============================================================================
class LoginGate:
    def __init__(self, root):
        self.root = root
        self.root.title("InTouch Login & License Activation — Yasser ELmorsy")
        self.root.geometry("490x510")
        self.root.configure(bg="#0f1713")
        self.root.resizable(False, False)

        tk.Label(
            root, text="InTouch Analyst Portal",
            font=("Segoe UI", 16, "bold"), bg="#0f1713", fg="#4ade58"
        ).pack(pady=(22, 2))

        tk.Label(
            root, text="Authentication & License Verification Required",
            font=("Segoe UI", 9), bg="#0f1713", fg="#9ca3af"
        ).pack(pady=(0, 18))

        card = tk.Frame(root, bg="#15211b", padx=26, pady=20)
        card.pack(fill="x", padx=32)

        tk.Label(card, text="Username", font=("Segoe UI", 9, "bold"), bg="#15211b", fg="#f3f4f6").pack(anchor="w")
        self.user_entry = tk.Entry(card, font=("Segoe UI", 10), bg="#0a0f0c", fg="white", insertbackground="white", bd=0)
        self.user_entry.insert(0, "yasser.elmorsy")
        self.user_entry.pack(fill="x", pady=(4, 12), ipady=6)

        tk.Label(card, text="Password", font=("Segoe UI", 9, "bold"), bg="#15211b", fg="#f3f4f6").pack(anchor="w")
        self.pass_entry = tk.Entry(card, font=("Segoe UI", 10), show="•", bg="#0a0f0c", fg="white", insertbackground="white", bd=0)
        self.pass_entry.pack(fill="x", pady=(4, 12), ipady=6)

        tk.Label(card, text="License Key (Required on First Login or Renewal)", font=("Segoe UI", 9, "bold"), bg="#15211b", fg="#4ade58").pack(anchor="w")
        self.key_entry = tk.Entry(card, font=("Consolas", 9), bg="#0a0f0c", fg="#4ade58", insertbackground="white", bd=0)
        self.key_entry.pack(fill="x", pady=(4, 16), ipady=6)

        btn_row = tk.Frame(card, bg="#15211b")
        btn_row.pack(fill="x")

        tk.Button(
            btn_row, text="SIGN IN & VERIFY", font=("Segoe UI", 10, "bold"),
            bg="#4ade58", fg="#0a0f0c", bd=0, padx=14, pady=9, cursor="hand2", command=self.handle_login
        ).pack(side="left", fill="x", expand=True, padx=(0, 6))

        tk.Button(
            btn_row, text="REGISTER", font=("Segoe UI", 9, "bold"),
            bg="#192820", fg="white", bd=0, padx=10, pady=9, cursor="hand2", command=self.handle_register
        ).pack(side="left", padx=(0, 6))

        tk.Button(
            btn_row, text="README", font=("Segoe UI", 9, "bold"),
            bg="#263b30", fg="#4ade58", bd=0, padx=10, pady=9, cursor="hand2", command=self.open_readme_modal
        ).pack(side="right")

        tk.Label(
            root, text="© 2026 Yasser ELmorsy — Reporting Analyst | InTouch",
            font=("Segoe UI", 8), bg="#0f1713", fg="#6b7280"
        ).pack(side="bottom", pady=12)

    def handle_register(self):
        username = self.user_entry.get().strip().lower()
        password = self.pass_entry.get().strip()
        key = self.key_entry.get().strip()

        if len(username) < 3 or len(password) < 6:
            messagebox.showwarning("Invalid Input", "Username must be 3+ chars and password 6+ chars.")
            return
        if not key:
            messagebox.showwarning("License Required", "You must enter a valid InTouch License Key to register.")
            return

        vault = load_vault()
        if vault.get("_tampered"):
            messagebox.showerror("Security Alert", "Vault integrity check failed.")
            return
        if username in vault["users"]:
            messagebox.showerror("Exists", "User already exists. Click 'Sign In & Verify' instead.")
            return

        temp_record = {"password_hash": hash_password(password), "license_key": key, "runs_used": 0}
        valid, msg = verify_and_consume_license(username, key, temp_record)
        if not valid:
            messagebox.showerror("License Rejected", msg)
            return

        vault["users"][username] = temp_record
        save_vault(vault)
        messagebox.showinfo("Registered", f"Account created & activated!\nTier: {msg}")
        self.launch_app(username, msg)

    def handle_login(self):
        username = self.user_entry.get().strip().lower()
        password = self.pass_entry.get().strip()
        new_key = self.key_entry.get().strip()

        # =====================================================================
        # [RESERVED FOR FUTURE ONLINE AUTHENTICATION ENDPOINT]
        # import requests
        # r = requests.post("https://your-domain.com", json={"u": username, "p": password, "k": new_key})
        # =====================================================================

        vault = load_vault()
        if vault.get("_tampered"):
            messagebox.showerror("Security Alert", "Vault integrity check failed (Tampered or copied from another PC).")
            return

        user_rec = vault["users"].get(username)
        if not user_rec or user_rec["password_hash"] != hash_password(password):
            messagebox.showerror("Access Denied", "Invalid username or password.")
            return

        active_key = new_key if new_key else user_rec.get("license_key", "")
        if not active_key:
            messagebox.showwarning("Activation Required", "Please paste your InTouch License Key.")
            return

        valid, msg = verify_and_consume_license(username, active_key, user_rec)
        if not valid:
            messagebox.showerror("License Invalid / Expired", msg)
            return

        user_rec["license_key"] = active_key
        save_vault(vault)
        self.launch_app(username, msg)

    def open_readme_modal(self):
        win = tk.Toplevel(self.root)
        win.title("README.md — InTouch Reporting Analyst Toolkit (Yasser ELmorsy)")
        win.geometry("780x580")
        win.configure(bg="#0f1713")

        top_bar = tk.Frame(win, bg="#15211b", padx=18, pady=12)
        top_bar.pack(fill="x")
        tk.Label(
            top_bar, text="README.md  •  InTouch Reporting Analyst Toolkit",
            font=("Segoe UI", 12, "bold"), bg="#15211b", fg="#4ade58"
        ).pack(side="left")

        box = scrolledtext.ScrolledText(
            win, font=("Segoe UI", 10), bg="#0a0f0c", fg="#d1fae5",
            bd=0, padx=18, pady=14, wrap="word"
        )
        box.pack(fill="both", expand=True, padx=16, pady=14)
        render_rich_readme(box, get_readme_text("all"))
        box.configure(state="disabled")

    def launch_app(self, username, license_badge):
        for widget in self.root.winfo_children():
            widget.destroy()
        self.root.resizable(True, True)
        AnalystToolkit(self.root, username, license_badge)

# =============================================================================
# MAIN REPORTING ANALYST TOOLKIT UI
# =============================================================================
class AnalystToolkit:
    def __init__(self, root, username, license_badge):
        self.root = root
        self.username = username
        self.license_badge = license_badge
        self.root.title(f"InTouch | Reporting Analyst Toolkit — {username}")
        self.root.geometry("950x740")
        self.root.minsize(800, 600)

        self.current_theme = "InTouch Dark"
        self.cards = []
        self.cmd_queue = queue.Queue()
        self.waiting_for_input = False

        self.build_ui()
        self.apply_theme(self.current_theme)
        self.show_startup_welcome()
    def build_ui(self):
        self.header = tk.Frame(self.root, height=84, padx=24, pady=12)
        self.header.pack(fill="x")
        self.header.pack_propagate(False)

        brand_frame = tk.Frame(self.header)
        brand_frame.pack(side="left", fill="y")
        self.brand_frame = brand_frame

        self.logo_canvas = tk.Canvas(brand_frame, width=56, height=48, highlightthickness=0, bd=0)
        self.logo_canvas.pack(side="left", padx=(0, 14))

        title_stack = tk.Frame(brand_frame)
        title_stack.pack(side="left", fill="y", pady=2)
        self.title_stack = title_stack

        self.title_lbl = tk.Label(title_stack, text="InTouch  |  Reporting Analyst Toolkit", font=("Segoe UI", 15, "bold"), anchor="w")
        self.title_lbl.pack(anchor="w")

        self.sub_lbl = tk.Label(title_stack, text=f"User: {self.username}  •  {self.license_badge}", font=("Segoe UI", 9, "bold"), anchor="w")
        self.sub_lbl.pack(anchor="w", pady=(2, 0))

        theme_frame = tk.Frame(self.header)
        theme_frame.pack(side="right", fill="y", pady=10)
        self.theme_frame = theme_frame

        self.theme_lbl = tk.Label(theme_frame, text="Theme:", font=("Segoe UI", 9, "bold"))
        self.theme_lbl.pack(side="left", padx=(0, 8))

        self.theme_var = tk.StringVar(value=self.current_theme)
        self.theme_menu = tk.OptionMenu(theme_frame, self.theme_var, *THEMES.keys(), command=self.apply_theme)
        self.theme_menu.config(font=("Segoe UI", 9, "bold"), bd=0, highlightthickness=0, cursor="hand2", padx=10, pady=4)
        self.theme_menu.pack(side="left")

        self.main_body = tk.Frame(self.root, padx=24, pady=14)
        self.main_body.pack(fill="both", expand=True)

        self.grid_frame = tk.Frame(self.main_body)
        self.grid_frame.pack(fill="x", pady=(0, 12))
        self.grid_frame.columnconfigure(0, weight=1, uniform="col")
        self.grid_frame.columnconfigure(1, weight=1, uniform="col")

        actions = [
            ("01  •  DATA HEALTH AUDIT & TRIAGE", "Inspect, Export .TXT & Auto-Route", "Diagnose damages -> export summary or jump straight to fix", self.run_audit, 0, 0, 1),
            ("02  •  POWER BI AUTO-CLEANER", "Clean & Auto-Unhide (All Fidelity Modes)", "Choose Values, Formulas, Formatting, or Full Fidelity via cmd >", self.run_cleaner, 0, 1, 1),
            ("03  •  UNIVERSAL FILE MERGER", "Combine Folder (All Tabs & Modes)", "Stack .xlsx/.csv tabs with Fidelity Mode & source tracking", self.run_merger, 1, 0, 1),
            ("04  •  WORKBOOK SPLITTER", "Split Sheet (All Fidelity Modes)", "Split by column while keeping Values, Formulas, or Styles", self.run_splitter, 1, 1, 1),
            ("05  •  EXCEL VAULT & PASSWORD RECOVERY", "Protect, XML Unprotect, Auto-Unhide & Wordlist Recovery", "Strip sheet/workbook locks & unhide tabs • Custom/Online wordlist recovery", self.run_excel_vault, 2, 0, 2),
        ]

        for tag, title, desc, cmd, r, c, span in actions:
            self.create_action_card(self.grid_frame, tag, title, desc, cmd, r, c, span)

        self.console_bar = tk.Frame(self.main_body)
        self.console_bar.pack(fill="x", pady=(4, 6))

        self.console_title = tk.Label(self.console_bar, text="root@intouch-analytics:~$  INTERACTIVE EXECUTION TERMINAL", font=("Consolas", 9, "bold"))
        self.console_title.pack(side="left")

        self.status_lbl = tk.Label(self.console_bar, text="● SYSTEM ONLINE", font=("Consolas", 9, "bold"))
        self.status_lbl.pack(side="right")

        self.console_border = tk.Frame(self.main_body, padx=1, pady=1)
        self.console_border.pack(fill="both", expand=True)

        self.output_box = scrolledtext.ScrolledText(self.console_border, font=("Consolas", 10), bd=0, padx=12, pady=8, wrap="word", height=12)
        self.output_box.pack(fill="both", expand=True)

        self.cmd_input_frame = tk.Frame(self.console_border, padx=10, pady=6)
        self.cmd_input_frame.pack(fill="x")

        self.cmd_prompt_lbl = tk.Label(self.cmd_input_frame, text="cmd >", font=("Consolas", 10, "bold"))
        self.cmd_prompt_lbl.pack(side="left", padx=(0, 8))

        self.cmd_entry = tk.Entry(self.cmd_input_frame, font=("Consolas", 10, "bold"), bd=0)
        self.cmd_entry.pack(side="left", fill="x", expand=True, ipady=3)
        self.cmd_entry.bind("<Return>", self.on_cmd_submit)

        self.cmd_send_btn = tk.Button(self.cmd_input_frame, text="SEND", font=("Consolas", 9, "bold"), bd=0, padx=12, pady=2, cursor="hand2", command=self.on_cmd_submit)
        self.cmd_send_btn.pack(side="right", padx=(8, 0))

        self.footer = tk.Frame(self.root, height=34, padx=24)
        self.footer.pack(fill="x", side="bottom")
        self.footer.pack_propagate(False)

        self.footer_left = tk.Label(self.footer, text="Created & Coded by Yasser ELmorsy — Reporting Analyst  |  © 2026 InTouch", font=("Segoe UI", 9))
        self.footer_left.pack(side="left", pady=6)

        self.footer_right = tk.Label(self.footer, text="All Rights Reserved  •  v5.3 Auto-Versioning Suite", font=("Segoe UI", 9))
        self.footer_right.pack(side="right", pady=6)

    def show_startup_welcome(self):
        t = THEMES[self.current_theme]
        self.output_box.delete("1.0", tk.END)
        self.output_box.insert(
            tk.END,
            f"root@intouch:~$ whoami -> {self.username} [{self.license_badge}]\n"
            f"root@intouch:~$ vault  -> AES-256-GCM Hardware-Bound Encryption Active\n",
            "hacker",
        )
        render_rich_readme(
            self.output_box,
            f"===\n{README_SECTIONS['overview']}\n===",
            accent=t["accent"],
            fg=t["console_fg"],
        )
        self.output_box.insert(
            tk.END,
            "[QUICK HELP] Type 'help' or '?' for full README, or '<feature> ?' for module info:\n"
            "  • inspect ?   • clean ?   • merge ?   • split ?   • vault ?   • modes ?   • changelog ?\n\n",
            "prompt",
        )
        self.output_box.see(tk.END)

    def create_action_card(self, parent, tag, title, desc, command, row, col, colspan=1):
        border = tk.Frame(parent, padx=1, pady=1)
        pad_left = 0 if col == 0 else 7
        pad_right = 0 if (col + colspan == 2) else 7
        border.grid(row=row, column=col, columnspan=colspan, sticky="nsew", padx=(pad_left, pad_right), pady=5)

        card = tk.Frame(border, padx=14, pady=10, cursor="hand2")
        card.pack(fill="both", expand=True)

        lbl_tag = tk.Label(card, text=tag, font=("Segoe UI", 8, "bold"), anchor="w")
        lbl_tag.pack(fill="x")
        lbl_title = tk.Label(card, text=title, font=("Segoe UI", 10, "bold"), anchor="w")
        lbl_title.pack(fill="x", pady=(1, 1))
        lbl_desc = tk.Label(card, text=desc, font=("Segoe UI", 9), anchor="w")
        lbl_desc.pack(fill="x")

        widgets = [card, lbl_tag, lbl_title, lbl_desc]
        for w in widgets:
            w.bind("<Button-1>", lambda e, fn=command: fn())
            w.bind("<Enter>", lambda e, c=card, ws=widgets: self.on_card_hover(c, ws, True))
            w.bind("<Leave>", lambda e, c=card, ws=widgets: self.on_card_hover(c, ws, False))

        self.cards.append((border, card, lbl_tag, lbl_title, lbl_desc))

    def on_card_hover(self, card, widgets, entering):
        t = THEMES[self.current_theme]
        bg = t["card_hover"] if entering else t["card_bg"]
        for w in widgets:
            w.configure(bg=bg)

    def draw_intouch_logo(self, bg_color, accent_color):
        self.logo_canvas.delete("all")
        self.logo_canvas.configure(bg=bg_color)

        def arch_points(cx, cy, r_out, r_in, steps=36):
            pts = []
            for i in range(steps + 1):
                ang = math.pi * (1 - i / steps)
                pts.extend([cx + r_out * math.cos(ang), cy - r_out * math.sin(ang)])
            for i in range(steps + 1):
                ang = math.pi * (i / steps)
                pts.extend([cx + r_in * math.cos(ang), cy - r_in * math.sin(ang)])
            return pts

        cx, base_y = 28, 44
        self.logo_canvas.create_polygon(arch_points(cx, 25, 22, 16.5), fill=accent_color, outline="")
        self.logo_canvas.create_rectangle(cx - 22, 25, cx - 16.5, base_y, fill=accent_color, outline="")
        self.logo_canvas.create_rectangle(cx + 16.5, 25, cx + 22, base_y, fill=accent_color, outline="")
        self.logo_canvas.create_polygon(arch_points(cx, 26, 12.5, 7.5), fill=accent_color, outline="")
        self.logo_canvas.create_rectangle(cx - 12.5, 26, cx - 7.5, base_y, fill=accent_color, outline="")
        self.logo_canvas.create_rectangle(cx + 7.5, 26, cx + 12.5, base_y, fill=accent_color, outline="")
        self.logo_canvas.create_rectangle(cx - 2.6, 26, cx + 2.6, base_y, fill=accent_color, outline="")

    def apply_theme(self, theme_name):
        self.current_theme = theme_name
        t = THEMES[theme_name]

        self.root.configure(bg=t["bg"])
        self.header.configure(bg=t["header_bg"])
        self.brand_frame.configure(bg=t["header_bg"])
        self.title_stack.configure(bg=t["header_bg"])
        self.theme_frame.configure(bg=t["header_bg"])
        self.title_lbl.configure(bg=t["header_bg"], fg=t["text"])
        self.sub_lbl.configure(bg=t["header_bg"], fg=t["accent"])
        self.theme_lbl.configure(bg=t["header_bg"], fg=t["subtext"])
        self.theme_menu.configure(bg=t["card_bg"], fg=t["text"], activebackground=t["card_hover"], activeforeground=t["text"])
        self.theme_menu["menu"].configure(bg=t["card_bg"], fg=t["text"])

        self.draw_intouch_logo(t["header_bg"], "#4ade58" if "Dark" in theme_name else t["accent"])

        self.main_body.configure(bg=t["bg"])
        self.grid_frame.configure(bg=t["bg"])
        self.console_bar.configure(bg=t["bg"])
        self.console_title.configure(bg=t["bg"], fg=t["accent"])
        self.status_lbl.configure(bg=t["bg"], fg=t["accent"])

        for border, card, lbl_tag, lbl_title, lbl_desc in self.cards:
            border.configure(bg=t["border"])
            card.configure(bg=t["card_bg"])
            lbl_tag.configure(bg=t["card_bg"], fg=t["accent"])
            lbl_title.configure(bg=t["card_bg"], fg=t["text"])
            lbl_desc.configure(bg=t["card_bg"], fg=t["subtext"])

        self.console_border.configure(bg=t["border"])
        self.output_box.configure(bg=t["console_bg"], fg=t["console_fg"], insertbackground=t["accent"])
        self.output_box.tag_config("hacker", foreground=t["accent"])
        self.output_box.tag_config("report", foreground=t["console_fg"])
        self.output_box.tag_config("prompt", foreground="#fbbf24")

        self.cmd_input_frame.configure(bg=t["header_bg"])
        self.cmd_prompt_lbl.configure(bg=t["header_bg"], fg=t["accent"])
        self.cmd_entry.configure(bg=t["console_bg"], fg=t["accent"], insertbackground=t["accent"])
        self.cmd_send_btn.configure(bg=t["accent"], fg="#0a0f0c")

        self.footer.configure(bg=t["footer_bg"])
        self.footer_left.configure(bg=t["footer_bg"], fg=t["subtext"])
        self.footer_right.configure(bg=t["footer_bg"], fg=t["subtext"])

    def set_status(self, text, busy=False):
        t = THEMES[self.current_theme]
        color = "#f59e0b" if busy else t["accent"]
        self.root.after(0, lambda: self.status_lbl.configure(text=text, fg=color))

    def handle_worker_error(self, err: Exception):
        err_msg = f"{type(err).__name__}: {err}"
        self.set_status("● KERNEL PANIC", busy=False)
        self.log_append(f"\n[KERNEL PANIC] {err_msg}", tag="prompt")
        self.root.after(0, lambda m=err_msg: messagebox.showerror("InTouch Toolkit Error", m))

    def log_clear_and_write(self, text, tag="report"):
        def _update():
            self.output_box.delete("1.0", tk.END)
            self.output_box.insert(tk.END, text + "\n", tag)
            self.output_box.see(tk.END)
        self.root.after(0, _update)

    def log_append(self, text, tag="hacker"):
        def _append():
            self.output_box.insert(tk.END, text + "\n", tag)
            self.output_box.see(tk.END)
        self.root.after(0, _append)
    def on_cmd_submit(self, _=None):
        val = self.cmd_entry.get().strip()
        self.cmd_entry.delete(0, tk.END)
        if not val:
            return
        self.log_append(f"cmd > {val}", tag="prompt")

        lower_val = val.lower()
        if lower_val in ("help", "?", "readme") or lower_val.endswith("?"):
            topic = "all" if lower_val in ("help", "?", "readme") else lower_val[:-1].strip()
            t = THEMES[self.current_theme]
            render_rich_readme(
                self.output_box,
                f"\n===\n{get_readme_text(topic)}\n===",
                accent=t["accent"],
                fg=t["console_fg"],
            )
            return

        if self.waiting_for_input:
            self.cmd_queue.put(val)

    def ask_in_terminal(self, prompt_lines: list) -> str:
        while not self.cmd_queue.empty():
            try:
                self.cmd_queue.get_nowait()
            except queue.Empty:
                break

        self.waiting_for_input = True
        self.set_status("● AWAITING CMD INPUT...", busy=True)
        for line in prompt_lines:
            self.log_append(line, tag="prompt")
        self.root.after(0, lambda: self.cmd_entry.focus_set())

        reply = self.cmd_queue.get()
        self.waiting_for_input = False
        return reply

    def stream_hacker_sequence(self, category: str, target_name: str):
        hex_id = f"0x{random.randint(0x1000, 0xFFFF):X}"
        self.log_clear_and_write(
            f"root@intouch:~$ exec --module={category.upper()} --target=\"{target_name}\" --pid={hex_id}",
            tag="hacker",
        )
        time.sleep(0.12)
        for line in HACKER_LOGS[category]:
            ts = datetime.now().strftime("%H:%M:%S.%f")[:-4]
            self.log_append(f"[{ts}] {line}", tag="hacker")
            time.sleep(0.15)
        self.log_append("-" * 76, tag="hacker")

    def run_in_background(self, task_fn):
        threading.Thread(target=task_fn, daemon=True).start()

    def choose_sheet_names(self, path, allow_all=True):
        p = Path(path)
        if p.suffix.lower() == ".csv":
            return ["CSV_Data"], {"CSV_Data": "visible"}

        wb = openpyxl.load_workbook(p, read_only=True, data_only=True)
        sheet_meta, sheet_states = [], {}
        for ws in wb.worksheets:
            state = getattr(ws, "sheet_state", "visible")
            sheet_meta.append((ws.title, state))
            sheet_states[ws.title] = state
        wb.close()

        all_names = [s[0] for s in sheet_meta]
        if len(sheet_meta) <= 1:
            return all_names, sheet_states

        prompt = [f"\n[MULTI-SHEET DETECTED] '{p.name}' contains {len(sheet_meta)} worksheet(s):"]
        if allow_all:
            prompt.append("   [0] Proceed with ALL sheets")
        for idx, (s_name, state) in enumerate(sheet_meta, start=1):
            badge = "" if state == "visible" else f"  <-- [{state.upper()}]"
            prompt.append(f"   [{idx}] {s_name}{badge}")

        prompt.append(
            "Type option number(s) in 'cmd >' below (e.g. 0 for all, 1 for first, or 1,3):"
            if allow_all else "Type ONE option number in 'cmd >' below (e.g. 1):"
        )

        while True:
            choice = self.ask_in_terminal(prompt).strip()
            if allow_all and choice == "0":
                return all_names, sheet_states
            try:
                parts = [int(x.strip()) for x in choice.split(",") if x.strip()]
                if not parts or (not allow_all and len(parts) > 1):
                    raise ValueError
                selected = []
                for num in parts:
                    if 1 <= num <= len(sheet_meta):
                        s_title = sheet_meta[num - 1][0]
                        if s_title not in selected:
                            selected.append(s_title)
                    else:
                        raise IndexError
                return selected, sheet_states
            except (ValueError, IndexError):
                self.log_append("[ERR] Invalid option number. Try again in 'cmd >' below.", tag="prompt")

    def ask_fidelity_mode(self, allow_csv_only=False) -> str:
        if allow_csv_only:
            return "1"
        while True:
            mode = self.ask_in_terminal([
                "\n[OUTPUT FIDELITY MODE] Choose what to preserve in the generated Excel file:",
                "   [1] Plain Values Only             (Best for Power BI — clean values, no styles/formulas)",
                "   [2] Keep Formulas Only            (Preserves =FORMULAS, strips cell colors/borders/styles)",
                "   [3] Keep Formatting Only          (Evaluates formulas to values, keeps colors/fonts/styles)",
                "   [4] Keep Formulas & Formatting    (Full Fidelity — preserves =FORMULAS + all colors/styles)",
                "Type option number [1, 2, 3, or 4] in 'cmd >' below:"
            ]).strip()
            if mode in ("1", "2", "3", "4"):
                return mode
            self.log_append("[ERR] Please type 1, 2, 3, or 4 in 'cmd >' below.", tag="prompt")

    # =========================================================================
    # TOOL 1: DATA HEALTH AUDIT + ORGANIZED .TXT EXPORT + AUTO-ROUTE TO FIX
    # =========================================================================
    def run_audit(self, preselected_path=None):
        file_path = preselected_path or filedialog.askopenfilename(
            title="Select Excel or CSV File to Audit", filetypes=[("Data Files", "*.xlsx *.xls *.csv")]
        )
        if not file_path:
            return

        def worker():
            self.set_status("● AUDITING & DIAGNOSING...", busy=True)
            try:
                p = Path(file_path)
                self.stream_hacker_sequence("audit", p.name)
                selected_names, sheet_states = self.choose_sheet_names(p, allow_all=True)

                locked_sheets, wb_locked = [], False
                if p.suffix.lower() in (".xlsx", ".xlsm"):
                    wb_chk = openpyxl.load_workbook(p, read_only=False)
                    wb_locked = bool(getattr(wb_chk.security, "lockStructure", False))
                    for ws in wb_chk.worksheets:
                        if ws.protection.sheet:
                            locked_sheets.append(ws.title)
                    wb_chk.close()

                sheets = {"CSV_Data": pd.read_csv(p)} if p.suffix.lower() == ".csv" else pd.read_excel(p, sheet_name=selected_names, engine="openpyxl")

                total_dupes, total_nulls, messy_headers, whitespace_cells = 0, 0, 0, 0
                hidden_tabs = [s for s in selected_names if sheet_states.get(s, "visible") != "visible"]

                now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                report_lines = [
                    "================================================================================",
                    "               INTOUCH — DATA HEALTH & INTEGRITY AUDIT REPORT                   ",
                    "================================================================================",
                    f"Generated By   : Yasser ELmorsy (Reporting Analyst — InTouch)",
                    f"Timestamp      : {now_str}",
                    f"Target File    : {p.name}",
                    f"Audited Sheets : {len(sheets)} worksheet(s)",
                    "================================================================================",
                ]

                for sheet_name, df in sheets.items():
                    state = sheet_states.get(sheet_name, "visible")
                    state_tag = "" if state == "visible" else f" [{state.upper()}]"
                    if df.empty:
                        report_lines.append(f"\n>>> WORKSHEET: [{sheet_name}]{state_tag} — EMPTY SHEET (0 rows)\n")
                        continue

                    dupes = int(df.duplicated().sum())
                    nulls = int(df.isnull().sum().sum())
                    total_dupes += dupes
                    total_nulls += nulls
                    messy_headers += sum(1 for c in df.columns if str(c) != str(c).strip() or " " in str(c))

                    for col in df.select_dtypes(include=["object", "string"]).columns:
                        s_vals = df[col].dropna().astype(str)
                        whitespace_cells += int((s_vals != s_vals.str.strip()).sum())

                    audit_df = pd.DataFrame({
                        "Data_Type": df.dtypes.astype(str),
                        "Missing": df.isnull().sum(),
                        "Missing_%": (df.isnull().mean() * 100).round(1),
                        "Unique": df.nunique(),
                        "Sample_Value": [str(df[c].dropna().iloc[0])[:24] if df[c].dropna().shape[0] > 0 else "ALL NULL" for c in df.columns],
                    })

                    report_lines.extend([
                        f"\n>>> WORKSHEET: [{sheet_name}]{state_tag}",
                        f"    Dimensions : {df.shape[0]:,} rows x {df.shape[1]} columns",
                        f"    Duplicates : {dupes:,} exact duplicate row(s)",
                        f"    Null Cells : {nulls:,} missing cell(s)",
                        "-" * 80,
                        audit_df.to_string(),
                        "",
                    ])

                damages = []
                if wb_locked or locked_sheets:
                    damages.append(f"Protection Locks Found ({len(locked_sheets)} sheet lock(s), Structure Locked: {wb_locked})")
                if hidden_tabs:
                    damages.append(f"{len(hidden_tabs)} Hidden/VeryHidden Worksheet(s): {', '.join(hidden_tabs)}")
                if total_dupes > 0:
                    damages.append(f"{total_dupes:,} Exact Duplicate Row(s)")
                if whitespace_cells > 0:
                    damages.append(f"{whitespace_cells:,} Cell(s) with Leading/Trailing Whitespace")
                if messy_headers > 0:
                    damages.append(f"{messy_headers} Column Header(s) with Spaces/Padding")
                if total_nulls > 0:
                    damages.append(f"{total_nulls:,} Missing/Null Cell(s)")

                report_lines.extend([
                    "================================================================================",
                    "                         DAMAGE & TRIAGE DIAGNOSIS                              ",
                    "================================================================================",
                ])
                if damages:
                    for d in damages:
                        report_lines.append(f"  [!] {d}")
                else:
                    report_lines.append("  [OK] Zero structural damages detected! File is clean.")
                report_lines.append("================================================================================")

                full_report = "\n".join(report_lines)
                self.log_append(full_report, tag="report")

                if wb_locked or locked_sheets:
                    rec_action = "vault"
                    rec_label = "05 • Excel Vault (Unprotect & Auto-Unhide All Sheets)"
                else:
                    rec_action = "clean"
                    rec_label = "02 • Power BI Auto-Cleaner (Clean & Auto-Unhide)"

                choice = self.ask_in_terminal([
                    "\n[POST-AUDIT ACTIONS] What would you like to do next?",
                    "   [1] Export Organized Audit Summary to .TXT File",
                    f"   [2] Send Same File Directly to Recommended Fix -> [{rec_label}]",
                    "   [3] BOTH (Export .TXT Report AND Send File to Recommended Fix)",
                    "   [0] Done (Stay in Console)",
                    "Type option [0, 1, 2, or 3] in 'cmd >' below:"
                ]).strip()

                if choice in ("1", "3"):
                    txt_path = get_safe_output_path(p.parent / f"{p.stem}_AUDIT_REPORT.txt")
                    txt_path.write_text(full_report, encoding="utf-8")
                    self.log_append(f"[SAVED] Organized TXT Audit Report exported to:\n        {txt_path}", tag="hacker")

                if choice in ("2", "3"):
                    self.log_append(f"[ROUTE] Forwarding '{p.name}' to {rec_label}...", tag="hacker")
                    time.sleep(0.35)
                    if rec_action == "vault":
                        self.root.after(0, lambda: self.run_excel_vault(preselected_path=str(p), auto_mode="2"))
                    else:
                        self.root.after(0, lambda: self.run_cleaner(preselected_path=str(p)))
                else:
                    self.set_status("● AUDIT COMPLETE", busy=False)

            except Exception as e:
                self.handle_worker_error(e)

        self.run_in_background(worker)

    # =========================================================================
    # TOOL 2: POWER BI AUTO-CLEANER
    # =========================================================================
    def run_cleaner(self, preselected_path=None):
        file_path = preselected_path or filedialog.askopenfilename(
            title="Select Messy Excel or CSV File", filetypes=[("Data Files", "*.xlsx *.xls *.csv")]
        )
        if not file_path:
            return

        def worker():
            self.set_status("● SANITIZING WORKSHEETS...", busy=True)
            try:
                p = Path(file_path)
                self.stream_hacker_sequence("clean", p.name)
                selected_names, sheet_states = self.choose_sheet_names(p, allow_all=True)
                mode = self.ask_fidelity_mode(allow_csv_only=(p.suffix.lower() == ".csv"))

                out_path = get_safe_output_path(p.parent / f"{p.stem}_CLEANED_PBI.xlsx")
                unhidden_count, lines = process_clean_workbook(p, selected_names, sheet_states, mode, out_path)

                report = "\n".join([
                    f"[InTouch Power BI Auto-Cleaner — Yasser ELmorsy]",
                    f"Source File  : {p.name}",
                    f"Output Mode  : {FIDELITY_MODES[mode]}",
                    f"Cleaned Tabs : {len(selected_names)} (All output sheets set to VISIBLE)",
                    "=" * 74,
                    *lines,
                    "=" * 74,
                    f"Hidden Tabs Exposed : {unhidden_count}",
                    f"Saved Output To     : {out_path}",
                ])
                self.log_append(report, tag="report")
                self.set_status("● CLEANING COMPLETE", busy=False)
                self.root.after(0, lambda: messagebox.showinfo("Success", f"Cleaned {len(selected_names)} sheet(s)!\nSaved: {out_path.name}"))
            except Exception as e:
                self.handle_worker_error(e)

        self.run_in_background(worker)

    # =========================================================================
    # TOOL 3: UNIVERSAL FILE MERGER
    # =========================================================================
    def run_merger(self):
        folder_path = filedialog.askdirectory(title="Select Folder Containing Excel / CSV Files to Merge")
        if not folder_path:
            return

        def worker():
            self.set_status("● FUSING ALL WORKBOOKS & TABS...", busy=True)
            try:
                folder = Path(folder_path)
                self.stream_hacker_sequence("merge", folder.name)
                mode = self.ask_fidelity_mode(allow_csv_only=False)

                out_path = get_safe_output_path(folder / "MERGED_MASTER.xlsx")
                file_count, tab_count, total_rows = 0, 0, 0

                if mode == "1":
                    all_dfs = []
                    for f in folder.glob("*.*"):
                        if f.suffix.lower() in [".csv", ".xlsx", ".xls"] and not f.name.startswith("~$") and not f.name.startswith("MERGED_MASTER"):
                            file_count += 1
                            sheets = {"CSV_Data": pd.read_csv(f)} if f.suffix.lower() == ".csv" else pd.read_excel(f, sheet_name=None, engine="openpyxl")
                            for s_name, temp in sheets.items():
                                if not temp.empty:
                                    temp["Source_File"] = f.name
                                    temp["Source_Sheet"] = s_name
                                    all_dfs.append(temp)
                                    tab_count += 1
                    if not all_dfs:
                        self.set_status("● SYSTEM ONLINE", busy=False)
                        self.root.after(0, lambda: messagebox.showwarning("No Files", "No Excel or CSV data found in that folder."))
                        return
                    master = pd.concat(all_dfs, ignore_index=True)
                    total_rows = len(master)
                    master.to_excel(out_path, index=False)
                else:
                    keep_formulas = mode in ("2", "4")
                    keep_styles = mode in ("3", "4")
                    wb_out = openpyxl.Workbook()
                    ws_out = wb_out.active
                    ws_out.title = "Merged_Master"
                    header_written = False

                    for f in folder.glob("*.*"):
                        if f.suffix.lower() in [".xlsx", ".xlsm"] and not f.name.startswith("~$") and not f.name.startswith("MERGED_MASTER"):
                            file_count += 1
                            wb_src = openpyxl.load_workbook(f, data_only=(not keep_formulas))
                            for ws_src in wb_src.worksheets:
                                if ws_src.max_row < 1:
                                    continue
                                tab_count += 1
                                for r_idx, row in enumerate(ws_src.iter_rows(), start=1):
                                    if r_idx == 1 and header_written:
                                        continue
                                    dst_row = ws_out.max_row + 1 if (header_written or r_idx > 1) else 1
                                    for c_idx, cell in enumerate(row, start=1):
                                        dst_cell = ws_out.cell(row=dst_row, column=c_idx, value=cell.value)
                                        if keep_styles:
                                            copy_cell_style(cell, dst_cell)
                                    ws_out.cell(row=dst_row, column=len(row) + 1, value="Source_File" if r_idx == 1 else f.name)
                                    ws_out.cell(row=dst_row, column=len(row) + 2, value="Source_Sheet" if r_idx == 1 else ws_src.title)
                                    if r_idx == 1:
                                        header_written = True
                                    else:
                                        total_rows += 1
                            wb_src.close()

                    if tab_count == 0:
                        self.set_status("● SYSTEM ONLINE", busy=False)
                        self.root.after(0, lambda: messagebox.showwarning("No Files", "No Excel workbooks found in that folder."))
                        return
                    wb_out.save(out_path)
                    wb_out.close()

                self.log_append(
                    f"[InTouch Multi-Sheet File Merger — Yasser ELmorsy]\n{'=' * 64}\n"
                    f"Output Mode     : {FIDELITY_MODES[mode]}\n"
                    f"Files Scanned   : {file_count}\n"
                    f"Tabs Combined   : {tab_count} (incl. hidden sheets)\n"
                    f"Data Rows       : {total_rows:,}\n"
                    f"Saved To        : {out_path}",
                    tag="report",
                )
                self.set_status("● FUSION COMPLETE", busy=False)
                self.root.after(0, lambda: messagebox.showinfo("Success", f"Merged {tab_count} sheet(s) into:\n{out_path.name}"))
            except Exception as e:
                self.handle_worker_error(e)

        self.run_in_background(worker)

    # =========================================================================
    # TOOL 4: WORKBOOK SPLITTER
    # =========================================================================
    def run_splitter(self):
        file_path = filedialog.askopenfilename(title="Select File to Split by Column", filetypes=[("Data Files", "*.xlsx *.xls *.csv")])
        if not file_path:
            return

        def worker():
            self.set_status("● EXECUTING DATA MITOSIS...", busy=True)
            try:
                p = Path(file_path)
                self.stream_hacker_sequence("split", p.name)
                selected_names, _ = self.choose_sheet_names(p, allow_all=False)
                target_sheet = selected_names[0]

                df = pd.read_csv(p) if p.suffix.lower() == ".csv" else pd.read_excel(p, sheet_name=target_sheet, engine="openpyxl")
                cols_list = ", ".join(df.columns.astype(str))
                col_name = self.ask_in_terminal([
                    f"\n[SELECT SPLIT COLUMN] Sheet '{target_sheet}' columns:",
                    f"   {cols_list}",
                    "Type the exact column name in 'cmd >' below:"
                ]).strip()

                if col_name not in df.columns:
                    self.log_append(f"[ERR] Column '{col_name}' not found.", tag="prompt")
                    self.set_status("● SYSTEM ONLINE", busy=False)
                    return

                mode = self.ask_fidelity_mode(allow_csv_only=(p.suffix.lower() == ".csv"))
                out_dir = p.parent / f"{p.stem}_SPLIT"
                out_dir.mkdir(exist_ok=True)
                count = 0

                if mode == "1" or p.suffix.lower() == ".csv":
                    for val, group in df.groupby(col_name, dropna=False):
                        safe_name = "".join(c if c.isalnum() or c in " _-" else "_" for c in str(val))
                        part_path = get_safe_output_path(out_dir / f"{safe_name}.xlsx")
                        group.to_excel(part_path, index=False)
                        count += 1
                else:
                    keep_formulas = mode in ("2", "4")
                    keep_styles = mode in ("3", "4")
                    wb_src = openpyxl.load_workbook(p, data_only=(not keep_formulas))
                    ws_src = wb_src[target_sheet]
                    col_idx = list(df.columns).index(col_name) + 1

                    groups = {}
                    for r_idx in range(2, ws_src.max_row + 1):
                        key_val = ws_src.cell(row=r_idx, column=col_idx).value
                        groups.setdefault(key_val, []).append(r_idx)

                    for val, row_indices in groups.items():
                        safe_name = "".join(c if c.isalnum() or c in " _-" else "_" for c in str(val))
                        part_path = get_safe_output_path(out_dir / f"{safe_name}.xlsx")
                        wb_part = openpyxl.Workbook()
                        ws_part = wb_part.active
                        ws_part.title = str(target_sheet)[:31]
                        for dst_r, src_r in enumerate([1] + row_indices, start=1):
                            for c_idx in range(1, ws_src.max_column + 1):
                                src_cell = ws_src.cell(row=src_r, column=c_idx)
                                dst_cell = ws_part.cell(row=dst_r, column=c_idx, value=src_cell.value)
                                if keep_styles:
                                    copy_cell_style(src_cell, dst_cell)
                        wb_part.save(part_path)
                        wb_part.close()
                        count += 1
                    wb_src.close()

                self.log_append(
                    f"[InTouch Workbook Splitter — Yasser ELmorsy]\n{'=' * 64}\n"
                    f"Output Mode   : {FIDELITY_MODES[mode]}\n"
                    f"Worksheet     : {target_sheet}\n"
                    f"Split By      : {col_name}\n"
                    f"Files Created : {count}\n"
                    f"Output Folder : {out_dir}",
                    tag="report",
                )
                self.set_status("● MITOSIS COMPLETE", busy=False)
                self.root.after(0, lambda: messagebox.showinfo("Success", f"Created {count} separate files in:\n{out_dir.name}"))
            except Exception as e:
                self.handle_worker_error(e)

        self.run_in_background(worker)

    # =========================================================================
    # TOOL 5: EXCEL VAULT
    # =========================================================================
    def run_excel_vault(self, preselected_path=None, auto_mode=None):
        file_path = preselected_path or filedialog.askopenfilename(
            title="Select Excel File (.xlsx / .xlsm)", filetypes=[("Excel Files", "*.xlsx *.xlsm")]
        )
        if not file_path:
            return

        def worker():
            self.set_status("● EXCEL VAULT ACTIVE...", busy=True)
            p = Path(file_path)
            self.stream_hacker_sequence("vault", p.name)

            mode = auto_mode or self.ask_in_terminal([
                f"\n[INTOUCH EXCEL VAULT] Target: '{p.name}'",
                "   [1] PROTECT Workbook & All Sheets (Set Edit Lock Password)",
                "   [2] UNPROTECT & UNHIDE ALL SHEETS (Instant XML Bypass — No Password Needed)",
                "   [3] RECOVER Forgotten File-Open Password (Built-in / Custom Wordlist / Online)",
                "Select Vault Mode [1, 2, or 3] in 'cmd >' below:"
            ]).strip()

            try:
                if mode == "1":
                    pwd = self.ask_in_terminal(["Enter protection password in 'cmd >' below:"]).strip()
                    if not pwd:
                        self.set_status("● SYSTEM ONLINE", busy=False)
                        return
                    wb = openpyxl.load_workbook(p)
                    wb.security.workbookPassword = pwd
                    wb.security.lockStructure = True
                    for ws in wb.worksheets:
                        ws.protection.set_password(pwd)
                        ws.protection.sheet = True
                        ws.protection.enable()
                    out_path = get_safe_output_path(p.parent / f"{p.stem}_PROTECTED{p.suffix}")
                    wb.save(out_path)
                    wb.close()
                    self.log_append(f"[PROTECTED] Locked {len(wb.worksheets)} sheet(s) -> {out_path}", tag="report")
                    self.set_status("● WORKBOOK PROTECTED", busy=False)

                elif mode == "2":
                    out_path = get_safe_output_path(p.parent / f"{p.stem}_UNPROTECTED{p.suffix}")
                    stripped, unhidden = xml_unprotect_and_unhide(p, out_path)
                    self.log_append(
                        f"[InTouch Excel Vault — XML Bypass & Auto-Unhide]\n{'=' * 64}\n"
                        f"Protection Locks Removed : {stripped}\n"
                        f"Hidden Tabs Exposed      : {unhidden}\n"
                        f"Formulas & Formatting    : 100% Preserved\n"
                        f"Unlocked File Saved To   : {out_path}",
                        tag="report",
                    )
                    self.set_status("● LOCKS & HIDDEN TABS CLEARED", busy=False)
                    self.root.after(0, lambda: messagebox.showinfo("Unlocked & Unhidden", f"Removed {stripped} lock(s) & unhid {unhidden} tab(s)!\nSaved: {out_path.name}"))

                elif mode == "3":
                    try:
                        import msoffcrypto
                    except ImportError:
                        self.log_append("[INFO] Install 'msoffcrypto-tool' via: python -m pip install msoffcrypto-tool", tag="report")
                        self.set_status("● MODULE MISSING", busy=False)
                        return

                    with open(p, "rb") as f:
                        office_file = msoffcrypto.OfficeFile(f)
                        if not office_file.is_encrypted():
                            self.log_append("[INFO] File is NOT file-open encrypted. Use Mode [2] to strip locks & unhide tabs!", tag="report")
                            self.set_status("● NOT ENCRYPTED", busy=False)
                            return

                        wl_choice = self.ask_in_terminal([
                            "\n[WORDLIST SOURCE] Choose dictionary source:",
                            "   [1] Built-in Smart Dictionary + 4-Digit Sweep (0000–9999)",
                            "   [2] Load Custom Local Wordlist File (.txt)",
                            "   [3] Load Universal Wordlist from Internet (Reserved / Fallback to Built-in)",
                            "Type Option [1, 2, or 3] in 'cmd >' below:"
                        ]).strip()

                        candidates, sweep = [], False
                        if wl_choice == "2":
                            wl_path = filedialog.askopenfilename(title="Select Custom Wordlist (.txt)", filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")])
                            if not wl_path:
                                self.set_status("● SYSTEM ONLINE", busy=False)
                                return
                            candidates = [ln.strip() for ln in Path(wl_path).read_text(encoding="utf-8", errors="ignore").splitlines() if ln.strip()]
                        elif wl_choice == "3":
                            # =================================================================
                            # [RESERVED FOR FUTURE ONLINE UNIVERSAL WORDLIST FETCH]
                            # import requests
                            # resp = requests.get("https://your-domain.com", timeout=10)
                            # candidates = [ln.strip() for ln in resp.text.splitlines() if ln.strip()]
                            # =================================================================
                            self.log_append("[INFO] Online wordlist hook reserved for future cloud sync. Using Built-in Dictionary...", tag="prompt")
                            wl_choice = "1"

                        if wl_choice == "1" or not candidates:
                            candidates = ["1234", "12345", "123456", "0000", "1111", "admin", "password", "intouch", "InTouch", "InTouch2025", "InTouch2026", "2024", "2025", "2026", "report", "Report", "finance", "Finance"]
                            sweep = True

                        found_pwd = None
                        out_path = get_safe_output_path(p.parent / f"{p.stem}_DECRYPTED{p.suffix}")
                        for cand in candidates:
                            try:
                                office_file.load_key(password=cand)
                                with open(out_path, "wb") as out_f:
                                    office_file.decrypt(out_f)
                                found_pwd = cand
                                break
                            except Exception:
                                continue

                        if not found_pwd and sweep:
                            for num in range(10000):
                                cand = f"{num:04d}"
                                try:
                                    office_file.load_key(password=cand)
                                    with open(out_path, "wb") as out_f:
                                        office_file.decrypt(out_f)
                                    found_pwd = cand
                                    break
                                except Exception:
                                    continue

                        if found_pwd:
                            self.log_append(f"[SUCCESS] PASSWORD RECOVERED: '{found_pwd}' -> {out_path}", tag="report")
                            self.set_status("● PASSWORD CRACKED", busy=False)
                        else:
                            self.log_append("[DONE] Password not found in tested wordlist.", tag="report")
                            self.set_status("● SWEEP COMPLETE", busy=False)
            except zipfile.BadZipFile:
                self.log_append("[WARN] File is encrypted at File-Open level. Run Mode [3] first!", tag="report")
                self.set_status("● ENCRYPTED FILE", busy=False)
            except Exception as e:
                self.handle_worker_error(e)

        self.run_in_background(worker)

if __name__ == "__main__":
    root = tk.Tk()
    LoginGate(root)
    root.mainloop()

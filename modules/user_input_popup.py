'''
Author:     Jay Verma
LinkedIn:   https://www.linkedin.com/in/jayverma1/

Copyright (C) 2026 Jay Verma

version:    24.12.29.12.30
'''

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pandas as pd
import json
import os
import sys
import re

# Add parent directory to path to import config modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import from config files
try:
    from config import personals, search, questions, settings, secrets
    CONFIG_IMPORTED = True
except ImportError:
    CONFIG_IMPORTED = False
    print("Warning: Could not import config modules. Starting with empty values.")

# ---------------- CONSTANTS ----------------
PROFILE_DIR = "profiles"
LAST_PROFILE_FILE = os.path.join(PROFILE_DIR, ".last_profile")
os.makedirs(PROFILE_DIR, exist_ok=True)

# Get the config directory path
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CONFIG_DIR = os.path.join(BASE_DIR, "config")

# Credentials file path (hidden in config folder)
if getattr(sys, 'frozen', False):
    CREDENTIALS_FILE = os.path.join(BASE_DIR, "config", ".credentials.xlsx")
    if not os.path.exists(CREDENTIALS_FILE):
        CREDENTIALS_FILE = os.path.join(sys._MEIPASS, "config", ".credentials.xlsx")
else:
    CREDENTIALS_FILE = os.path.join(CONFIG_DIR, ".credentials.xlsx")

print(f"Looking for credentials at:")
print(f"  {CREDENTIALS_FILE}")
print(f"\nFile exists: {os.path.exists(CREDENTIALS_FILE)}")

if os.path.exists(CONFIG_DIR):
    print(f"\nFiles in config folder:")
    for file in os.listdir(CONFIG_DIR):
        print(f"  - {file}")
else:
    print(f"\n❌ Config folder not found!")

# Options for various fields
ETHNICITY_OPTIONS = ["Decline", "Hispanic/Latino", "American Indian or Alaska Native", "Asian", 
                     "Black or African American", "Native Hawaiian or Other Pacific Islander", 
                     "White", "Other"]

GENDER_OPTIONS = ["Male", "Female", "Other", "Decline"]

DISABILITY_OPTIONS = ["Yes", "No", "Decline"]

VETERAN_OPTIONS = ["Yes", "No", "Decline"]

VISA_OPTIONS = ["Yes", "No"]

US_CITIZENSHIP_OPTIONS = [
    "U.S. Citizen/Permanent Resident",
    "Non-citizen allowed to work for any employer",
    "Non-citizen allowed to work for current employer",
    "Non-citizen seeking work authorization",
    "Canadian Citizen/Permanent Resident",
    "Other"
]

SEARCH_TERMS_OPTIONS = [
    "software engineer", "software developer", "backend engineer", "frontend engineer",
    "full stack developer", "java full stack developer", "nodejs developer",
    "servicenow developer", "servicenow administrator", "AIML Engineer", "Devops Engineer",
    "Business Analyst", "QA Analyst", "Data analyst", "network engineer",
    "Data scientist", "data engineer"
]

SORT_BY_OPTIONS = ["Most recent", "Most relevant", ""]

DATE_POSTED_OPTIONS = ["Any time", "Past month", "Past week", "Past 24 hours", ""]

EXPERIENCE_LEVEL_OPTIONS = ["Internship", "Entry level", "Associate", "Mid-Senior level", 
                            "Director", "Executive"]

JOB_TYPE_OPTIONS = ["Full-time", "Part-time", "Contract", "Temporary", "Volunteer", 
                    "Internship", "Other"]

ON_SITE_OPTIONS = ["On-site", "Remote", "Hybrid"]

# ---------------- HELPERS ----------------
def save_last_profile(path: str):
    with open(LAST_PROFILE_FILE, "w") as f:
        f.write(path)

def load_last_profile_path():
    if os.path.exists(LAST_PROFILE_FILE):
        with open(LAST_PROFILE_FILE, "r") as f:
            path = f.read().strip()
            if os.path.exists(path):
                return path
    return None

def get_config_value(module, attr, default=""):
    """Safely get value from config module"""
    if CONFIG_IMPORTED and hasattr(module, attr):
        return getattr(module, attr)
    return default

def format_python_value(value):
    """Format a Python value for writing to a .py file"""
    if isinstance(value, str):
        if '\n' in value or len(value) > 200 or '"' in value:
            escaped = value.replace('\\', '\\\\').replace('"""', '\\"\\"\\"')
            return f'"""{escaped}"""'
        escaped = value.replace('\\', '\\\\').replace('"', '\\"')
        return f'"{escaped}"'
    elif isinstance(value, bool):
        return str(value)
    elif isinstance(value, (int, float)):
        return str(value)
    elif isinstance(value, list):
        formatted_items = [format_python_value(item) for item in value]
        return '[' + ', '.join(formatted_items) + ']'
    else:
        return '""'

def load_credentials_from_excel():
    """
    Load credentials from Excel file.
    Returns: dict mapping email -> password
    """
    try:
        if os.path.exists(CREDENTIALS_FILE):
            df = pd.read_excel(CREDENTIALS_FILE)

            if 'Email' not in df.columns or 'Passwords' not in df.columns:
                print(f"❌ Invalid Excel format. Required columns: 'Email', 'Passwords'")
                print(f"   Found columns: {df.columns.tolist()}")
                return {}

            credentials = {}
            for _, row in df.iterrows():
                email = str(row.get('Email', '')).strip()
                password = str(row.get('Passwords', '')).strip()
                if email and password and email != 'nan' and password != 'nan':
                    credentials[email] = password

            print(f"✓ Loaded {len(credentials)} credentials from {CREDENTIALS_FILE}")
            return credentials
        else:
            print(f"⚠️  Credentials file not found at: {CREDENTIALS_FILE}")
            return {}
    except Exception as e:
        print(f"❌ Error loading credentials: {e}")
        import traceback
        traceback.print_exc()
        return {}


def update_config_file(file_path, updates):
    """Update a Python config file with new values, handling multi-line triple-quoted strings"""
    if not os.path.exists(file_path):
        print(f"Warning: Config file not found: {file_path}")
        return False

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        updated_lines = []
        i = 0
        while i < len(lines):
            line = lines[i]
            matched = False
            for var_name, new_value in updates.items():
                pattern = rf'^{re.escape(var_name)}\s*=\s*'
                if re.match(pattern, line):
                    indent = len(line) - len(line.lstrip())
                    formatted_value = format_python_value(new_value)
                    updated_lines.append(' ' * indent + f'{var_name} = {formatted_value}\n')
                    # Skip old multi-line triple-quoted block if present
                    if '"""' in line:
                        count = line.count('"""')
                        if count < 2:
                            # Opening triple quote without closing on same line — skip until closing
                            i += 1
                            while i < len(lines) and '"""' not in lines[i]:
                                i += 1
                    matched = True
                    break
            if not matched:
                updated_lines.append(line)
            i += 1

        with open(file_path, 'w', encoding='utf-8') as f:
            f.writelines(updated_lines)

        return True

    except Exception as e:
        print(f"Error updating config file {file_path}: {e}")
        return False

def write_to_config_files(user_data):
    """Write user data back to config files preserving correct types"""
    success_count = 0

    secrets_updates = {
        'username': user_data.get('username', ''),
        'password': user_data.get('password', ''),
    }
    secrets_file = os.path.join(CONFIG_DIR, 'secrets.py')
    if update_config_file(secrets_file, secrets_updates):
        success_count += 1
        print(f"✓ Updated: {secrets_file}")

    personal_updates = {
        'first_name': user_data.get('first_name', ''),
        'middle_name': user_data.get('middle_name', ''),
        'last_name': user_data.get('last_name', ''),
        'phone_number': user_data.get('phone_number', ''),
        'current_city': user_data.get('current_city', ''),
        'street': user_data.get('street', ''),
        'state': user_data.get('state', ''),
        'zipcode': user_data.get('zipcode', ''),
        'country': user_data.get('country', ''),
        'ethnicity': user_data.get('ethnicity', ''),
        'gender': user_data.get('gender', ''),
        'disability_status': user_data.get('disability_status', ''),
        'veteran_status': user_data.get('veteran_status', ''),
    }
    personal_file = os.path.join(CONFIG_DIR, 'personals.py')
    if update_config_file(personal_file, personal_updates):
        success_count += 1
        print(f"✓ Updated: {personal_file}")

    questions_updates = {
        'linkedin_summary': user_data.get('linkedin_summary', ''),
        'cover_letter': user_data.get('cover_letter', ''),
        'linkedin_headline': user_data.get('linkedin_headline', ''),
        'years_of_experience': str(user_data.get('years_of_experience', '')),
        'notice_period': int(user_data.get('notice_period', 0)),
        'current_ctc': int(user_data.get('current_ctc', 0)),
        'desired_salary': int(user_data.get('desired_salary', 0)),
        'linkedIn': user_data.get('linkedin', ''),
        'website': user_data.get('website', ''),
        'require_visa': user_data.get('require_visa', ''),
        'us_citizenship': user_data.get('us_citizenship', ''),
    }
    questions_file = os.path.join(CONFIG_DIR, 'questions.py')
    if update_config_file(questions_file, questions_updates):
        success_count += 1
        print(f"✓ Updated: {questions_file}")

    search_updates = {
        'search_terms': user_data.get('search_terms', []),
        'search_location': user_data.get('search_location', ''),
        'switch_number': int(user_data.get('switch_number', 15)),
        'sort_by': user_data.get('sort_by', ''),
        'date_posted': user_data.get('date_posted', ''),
        'experience_level': user_data.get('experience_level', []),
        'job_type': user_data.get('job_type', []),
        'on_site': user_data.get('on_site', []),
        'industry': user_data.get('industry', []),
        'easy_apply_only': user_data.get('easy_apply_only', False),
        'under_10_applicants': user_data.get('under_10_applicants', False),
        'pause_after_filters': user_data.get('pause_after_filters', True),
        'security_clearance': user_data.get('security_clearance', False),
        'did_masters': user_data.get('did_masters', True),
        'current_experience': int(user_data.get('current_experience', 5)),
    }
    search_file = os.path.join(CONFIG_DIR, 'search.py')
    if update_config_file(search_file, search_updates):
        success_count += 1
        print(f"✓ Updated: {search_file}")

    return success_count


# ============================================================
# AUTOCOMPLETE EMAIL SEARCH WIDGET
# ============================================================
class AutocompleteEmailEntry(ttk.Frame):
    def __init__(self, parent, credentials_map: dict, username_var: tk.StringVar,
                 password_var: tk.StringVar, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)

        self._credentials = credentials_map
        self._all_emails  = list(credentials_map.keys())
        self._username_var = username_var
        self._password_var = password_var
        self._locked = False

        self._build_ui()

    def _build_ui(self):
        row1 = ttk.Frame(self)
        row1.pack(fill="x")

        ttk.Label(row1, text="Email *:", width=25, anchor="w").pack(side="left", padx=(0, 10))
        ttk.Label(row1, text="*", foreground="red").pack(side="left", padx=(0, 5))

        self._email_var = tk.StringVar()
        self._email_entry = ttk.Entry(row1, textvariable=self._email_var, width=44)
        self._email_entry.pack(side="left", fill="x", expand=True)
        self._email_entry.insert(0, "Start typing your email…")
        self._email_entry.config(foreground="grey")

        self._status_lbl = ttk.Label(row1, text="", width=3, font=("Arial", 12, "bold"))
        self._status_lbl.pack(side="left", padx=(6, 0))

        self._suggestion_frame = ttk.Frame(self)
        self._suggestion_lb = tk.Listbox(
            self._suggestion_frame,
            height=4,
            selectmode=tk.SINGLE,
            font=("Consolas", 9),
            relief="solid",
            borderwidth=1,
            activestyle="dotbox",
        )
        self._suggestion_lb.pack(fill="x", expand=True)

        row2 = ttk.Frame(self)
        row2.pack(fill="x", pady=(8, 0))

        ttk.Label(row2, text="Password:", width=25, anchor="w").pack(side="left", padx=(0, 10))
        self._pass_display = ttk.Entry(row2, show="*", width=44, state="disabled")
        self._pass_display.pack(side="left", fill="x", expand=True)

        self._hint_lbl = ttk.Label(
            self, text="ℹ️  Type at least 2 characters to search",
            font=("Arial", 8, "italic"), foreground="#888888"
        )
        self._hint_lbl.pack(anchor="w", pady=(4, 0))

        self._email_entry.bind("<FocusIn>",   self._on_focus_in)
        self._email_entry.bind("<FocusOut>",  self._on_focus_out)
        self._email_entry.bind("<KeyRelease>", self._on_key_release)
        self._email_entry.bind("<Down>",       self._focus_suggestions)
        self._email_entry.bind("<Escape>",     self._hide_suggestions)

        self._suggestion_lb.bind("<<ListboxSelect>>", self._on_suggestion_select)
        self._suggestion_lb.bind("<Return>",           self._on_suggestion_select)
        self._suggestion_lb.bind("<Escape>",           self._hide_suggestions)

    def _on_focus_in(self, _event):
        if self._email_var.get() == "Start typing your email…":
            self._email_entry.delete(0, tk.END)
            self._email_entry.config(foreground="black")

    def _on_focus_out(self, _event):
        if not self._email_var.get().strip():
            self._email_entry.insert(0, "Start typing your email…")
            self._email_entry.config(foreground="grey")
        self.after(150, self._hide_suggestions)

    def _on_key_release(self, event):
        if event.keysym in ("Down", "Up", "Return", "Escape", "Tab"):
            return

        typed = self._email_var.get().strip().lower()

        if self._locked:
            self._unlock()

        if len(typed) < 2 or typed == "start typing your email…":
            self._hide_suggestions()
            self._set_hint("ℹ️  Type at least 2 characters to search", "#888888")
            return

        matches = [e for e in self._all_emails if typed in e.lower()]

        if not matches:
            self._hide_suggestions()
            self._set_hint("No matching accounts found", "red")
            self._status_lbl.config(text="", foreground="red")
            return

        self._set_hint(f"{len(matches)} account(s) match", "#0066cc")
        self._show_suggestion_list(matches)

    def _show_suggestion_list(self, matches):
        self._suggestion_lb.delete(0, tk.END)
        for email in matches:
            self._suggestion_lb.insert(tk.END, self._mask_email(email))

        self._suggestion_lb._full_emails = matches

        if not self._suggestion_frame.winfo_ismapped():
            self._suggestion_frame.pack(fill="x", pady=(2, 0))

    def _mask_email(self, email: str) -> str:
        try:
            local, domain = email.split("@", 1)
            parts = domain.split(".")
            masked_domain = parts[0][0] + "***." + ".".join(parts[1:]) if parts else domain
            return f"{local}@{masked_domain}"
        except Exception:
            return email[:4] + "****"

    def _hide_suggestions(self, _event=None):
        if self._suggestion_frame.winfo_ismapped():
            self._suggestion_frame.pack_forget()

    def _focus_suggestions(self, _event):
        if self._suggestion_frame.winfo_ismapped():
            self._suggestion_lb.focus_set()
            if self._suggestion_lb.size() > 0:
                self._suggestion_lb.selection_set(0)
                self._suggestion_lb.activate(0)

    def _on_suggestion_select(self, _event):
        sel = self._suggestion_lb.curselection()
        if not sel:
            return
        idx = sel[0]
        full_emails = getattr(self._suggestion_lb, '_full_emails', self._all_emails)
        chosen_email = full_emails[idx]
        self._lock_account(chosen_email)

    def _lock_account(self, email: str):
        self._email_var.set(email)
        self._email_entry.config(foreground="black")
        self._hide_suggestions()

        password = self._credentials.get(email, "")
        self._username_var.set(email)
        self._password_var.set(password)

        self._pass_display.config(state="normal")
        self._pass_display.delete(0, tk.END)
        self._pass_display.insert(0, password)
        self._pass_display.config(state="readonly")

        self._locked = True
        self._status_lbl.config(text="✓", foreground="#00aa44")
        self._set_hint("✅  Account selected — password loaded", "#00aa44")

    def _unlock(self):
        self._locked = False
        self._username_var.set("")
        self._password_var.set("")
        self._pass_display.config(state="normal")
        self._pass_display.delete(0, tk.END)
        self._pass_display.config(state="disabled")
        self._status_lbl.config(text="", foreground="black")

    def _set_hint(self, text: str, color: str):
        self._hint_lbl.config(text=text, foreground=color)

    def get_email(self) -> str:
        return self._username_var.get()

    def get_password(self) -> str:
        return self._password_var.get()

    def is_account_selected(self) -> bool:
        return self._locked

    def set_email(self, email: str):
        if email and email in self._credentials:
            self._lock_account(email)
        else:
            self._email_var.set(email)
            self._email_entry.config(foreground="black")


# Custom MultiSelectDropdown for search terms
class MultiSelectDropdown(ttk.Frame):
    def __init__(self, parent, options, min_select=2, max_select=3, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self.options = options
        self.min_select = min_select
        self.max_select = max_select
        self.selected_vars = []
        self.checkbuttons = []
        
        self.create_widgets()
        
    def create_widgets(self):
        self.listbox_frame = ttk.Frame(self)
        self.listbox_frame.pack(fill="both", expand=True)
        
        scrollbar = ttk.Scrollbar(self.listbox_frame)
        scrollbar.pack(side="right", fill="y")
        
        self.listbox = tk.Listbox(self.listbox_frame, selectmode=tk.MULTIPLE, 
                                 yscrollcommand=scrollbar.set, height=6)
        self.listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.listbox.yview)
        
        for option in self.options:
            self.listbox.insert(tk.END, option)
            
        self.new_option_frame = ttk.Frame(self)
        self.new_option_frame.pack(fill="x", pady=(5, 0))
        
        ttk.Label(self.new_option_frame, text="Add custom job role:").pack(side="left", padx=(0, 5))
        self.new_option_var = tk.StringVar()
        self.new_option_entry = ttk.Entry(self.new_option_frame, textvariable=self.new_option_var, width=30)
        self.new_option_entry.pack(side="left", fill="x", expand=False)
        
        self.add_button = ttk.Button(self.new_option_frame, text="+ Add", 
                                    command=self.add_custom_option)
        self.add_button.pack(side="left", padx=(5, 0))
        
        self.info_label = ttk.Label(self, text=f"Select {self.min_select}-{self.max_select} options")
        self.info_label.pack(pady=(5, 0))
        
        self.listbox.bind('<<ListboxSelect>>', self.on_selection_change)
        
    def add_custom_option(self):
        new_option = self.new_option_var.get().strip()
        if new_option and new_option not in self.options:
            self.options.append(new_option)
            self.listbox.insert(tk.END, new_option)
            self.new_option_var.set("")
            
    def on_selection_change(self, event):
        selected = self.listbox.curselection()
        count = len(selected)
        if count < self.min_select:
            self.info_label.config(text=f"Select at least {self.min_select} options ({count} selected)", 
                                 foreground="red")
        elif count > self.max_select:
            self.info_label.config(text=f"Maximum {self.max_select} options allowed ({count} selected)", 
                                 foreground="red")
            self.listbox.selection_clear(selected[-1])
        else:
            self.info_label.config(text=f"{count} options selected (min: {self.min_select}, max: {self.max_select})", 
                                 foreground="green")
            
    def get_selected(self):
        selected_indices = self.listbox.curselection()
        return [self.listbox.get(i) for i in selected_indices]
    
    def set_selected(self, items):
        self.listbox.selection_clear(0, tk.END)
        for item in items:
            if item in self.options:
                idx = self.options.index(item)
                self.listbox.selection_set(idx)
        self.on_selection_change(None)

# Custom Multi-Select Checkbox Widget
class MultiSelectCheckbox(ttk.Frame):
    def __init__(self, parent, options, allow_custom=False, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self.options = list(options)
        self.allow_custom = allow_custom
        self.checkbox_vars = {}
        
        self.create_widgets()
        
    def create_widgets(self):
        self.checkbox_frame = ttk.Frame(self)
        self.checkbox_frame.pack(fill="both", expand=True)
        
        for option in self.options:
            var = tk.BooleanVar(value=False)
            self.checkbox_vars[option] = var
            cb = ttk.Checkbutton(self.checkbox_frame, text=option, variable=var)
            cb.pack(anchor="w", pady=2, padx=5)
        
        if self.allow_custom:
            self.new_option_frame = ttk.Frame(self)
            self.new_option_frame.pack(fill="x", pady=(5, 0))
            
            ttk.Label(self.new_option_frame, text="Add custom:").pack(side="left", padx=(0, 5))
            self.new_option_var = tk.StringVar()
            self.new_option_entry = ttk.Entry(self.new_option_frame, textvariable=self.new_option_var, width=25)
            self.new_option_entry.pack(side="left", fill="x", expand=True)
            
            self.add_button = ttk.Button(self.new_option_frame, text="+ Add", 
                                        command=self.add_custom_option)
            self.add_button.pack(side="left", padx=(5, 0))
    
    def add_custom_option(self):
        new_option = self.new_option_var.get().strip()
        if new_option and new_option not in self.options:
            self.options.append(new_option)
            var = tk.BooleanVar(value=True)
            self.checkbox_vars[new_option] = var
            cb = ttk.Checkbutton(self.checkbox_frame, text=new_option, variable=var)
            cb.pack(anchor="w", pady=2, padx=5)
            self.new_option_var.set("")
    
    def get_selected(self):
        return [option for option, var in self.checkbox_vars.items() if var.get()]
    
    def set_selected(self, items):
        for var in self.checkbox_vars.values():
            var.set(False)
        
        for item in items:
            if item not in self.checkbox_vars and self.allow_custom:
                self.options.append(item)
                var = tk.BooleanVar(value=True)
                self.checkbox_vars[item] = var
                cb = ttk.Checkbutton(self.checkbox_frame, text=item, variable=var)
                cb.pack(anchor="w", pady=2, padx=5)
            elif item in self.checkbox_vars:
                self.checkbox_vars[item].set(True)

# ---------------- MAIN POPUP ----------------
def get_user_inputs():
    root = tk.Tk()
    root.title("LinkedIn Auto Applier – Configuration")
    root.geometry("900x850")
    root.resizable(True, True)

    data = {}

    credentials_map = load_credentials_from_excel()

    main_container = ttk.Frame(root)
    main_container.pack(fill="both", expand=True)
    
    top_frame = ttk.Frame(main_container)
    top_frame.pack(fill="both", expand=True)
    
    bottom_frame = ttk.Frame(main_container, relief="raised", borderwidth=1)
    bottom_frame.pack(fill="x", side="bottom")
    
    canvas = tk.Canvas(top_frame, highlightthickness=0)
    v_scrollbar = ttk.Scrollbar(top_frame, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=v_scrollbar.set)
    
    frame = ttk.Frame(canvas)
    canvas_window = canvas.create_window((0, 0), window=frame, anchor="nw", width=880)
    
    canvas.grid(row=0, column=0, sticky="nsew")
    v_scrollbar.grid(row=0, column=1, sticky="ns")
    
    top_frame.grid_rowconfigure(0, weight=1)
    top_frame.grid_columnconfigure(0, weight=1)
    
    def _on_mousewheel(event):
        canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
    
    def _on_linux_scroll(event):
        if event.num == 4:
            canvas.yview_scroll(-1, "units")
        elif event.num == 5:
            canvas.yview_scroll(1, "units")
    
    canvas.bind_all("<MouseWheel>", _on_mousewheel)
    canvas.bind_all("<Button-4>", _on_linux_scroll)
    canvas.bind_all("<Button-5>", _on_linux_scroll)
    
    def _on_arrow_keys(event):
        if event.keysym == "Up":
            canvas.yview_scroll(-1, "units")
        elif event.keysym == "Down":
            canvas.yview_scroll(1, "units")
        elif event.keysym == "Prior":
            canvas.yview_scroll(-10, "units")
        elif event.keysym == "Next":
            canvas.yview_scroll(10, "units")
    
    canvas.bind_all("<Up>", _on_arrow_keys)
    canvas.bind_all("<Down>", _on_arrow_keys)
    canvas.bind_all("<Prior>", _on_arrow_keys)
    canvas.bind_all("<Next>", _on_arrow_keys)
    
    def update_scroll_region(event=None):
        canvas.configure(scrollregion=canvas.bbox("all"))
        canvas.itemconfig(canvas_window, width=canvas.winfo_width())
    
    frame.bind("<Configure>", update_scroll_region)
    canvas.bind("<Configure>", update_scroll_region)
    
    def add_field(label, var, required=False, width=40):
        frame_inner = ttk.Frame(frame)
        frame_inner.pack(fill="x", pady=(5, 3), padx=10)
        
        label_text = f"{label}:" if not required else f"{label} *:"
        ttk.Label(frame_inner, text=label_text, width=25, anchor="w").pack(side="left", padx=(0, 10))
        
        if required:
            ttk.Label(frame_inner, text="*", foreground="red").pack(side="left", padx=(0, 5))
        
        entry = ttk.Entry(frame_inner, textvariable=var, width=width)
        entry.pack(side="left", fill="x", expand=False)
        return entry

    def add_dropdown(label, var, options, required=False, width=38):
        frame_inner = ttk.Frame(frame)
        frame_inner.pack(fill="x", pady=(5, 3), padx=10)
        
        label_text = f"{label}:" if not required else f"{label} *:"
        ttk.Label(frame_inner, text=label_text, width=25, anchor="w").pack(side="left", padx=(0, 10))
        
        if required:
            ttk.Label(frame_inner, text="*", foreground="red").pack(side="left", padx=(0, 5))
        
        combobox = ttk.Combobox(frame_inner, textvariable=var, values=options, 
                              state="readonly", width=38)
        combobox.pack(side="left", fill="x", expand=False)
        return combobox

    def add_radiogroup(label, var, options, required=False):
        frame_inner = ttk.Frame(frame)
        frame_inner.pack(fill="x", pady=(8, 5), padx=10)
        
        label_text = f"{label}:" if not required else f"{label} *:"
        ttk.Label(frame_inner, text=label_text, font=("Arial", 10, "bold")).pack(anchor="w", pady=(0, 5))
        
        options_frame = ttk.Frame(frame_inner)
        options_frame.pack(fill="x", pady=(0, 5))
        
        for i, option in enumerate(options):
            rb = ttk.Radiobutton(options_frame, text=option, variable=var, value=option)
            rb.grid(row=i//3, column=i%3, sticky="w", padx=(0, 25), pady=2)
        
        return frame_inner

    # ── CHANGE 1: All variables start empty — no pre-loading from config files ──
    first_name = tk.StringVar(value='')
    middle_name = tk.StringVar(value='')
    last_name = tk.StringVar(value='')
    phone_number = tk.StringVar(value='')
    street = tk.StringVar(value='')
    current_city = tk.StringVar(value='')
    state = tk.StringVar(value='')
    zipcode = tk.StringVar(value='')
    country = tk.StringVar(value='')

    linkedin_summary = tk.StringVar(value='')
    cover_letter = tk.StringVar(value='')
    linkedin_headline = tk.StringVar(value='')
    years_of_experience = tk.StringVar(value='')
    notice_period = tk.StringVar(value='')
    current_ctc = tk.StringVar(value='')
    desired_salary = tk.StringVar(value='')
    linkedin = tk.StringVar(value='')
    website = tk.StringVar(value='')

    search_location = tk.StringVar(value='')
    switch_number = tk.StringVar(value='15')

    sort_by = tk.StringVar(value='')
    date_posted = tk.StringVar(value='')
    easy_apply_only = tk.BooleanVar(value=False)
    under_10_applicants = tk.BooleanVar(value=False)

    pause_after_filters = tk.BooleanVar(value=True)

    security_clearance = tk.BooleanVar(value=False)
    did_masters = tk.BooleanVar(value=False)
    current_experience = tk.StringVar(value='')

    ethnicity = tk.StringVar(value='')
    gender = tk.StringVar(value='')
    require_visa = tk.StringVar(value='')
    us_citizenship = tk.StringVar(value='')
    veteran_status = tk.StringVar(value='')
    disability_status = tk.StringVar(value='')

    username = tk.StringVar(value='')
    password = tk.StringVar(value='')

    search_terms_widget = None
    experience_level_widget = None
    job_type_widget = None
    on_site_widget = None
    industry_widget = None

    form_container = ttk.Frame(frame, padding=10)
    form_container.pack(fill="both", expand=False)

    # ── 0. LOGIN CREDENTIALS ──────────────────────────────────
    ttk.Label(form_container, text="LinkedIn Login Credentials",
              font=("Arial", 14, "bold")).pack(pady=(0, 10), anchor="w", padx=10)

    cred_outer = ttk.LabelFrame(form_container, text=" 🔐 Secure Account Search ", padding=10)
    cred_outer.pack(fill="x", padx=10, pady=(0, 10))

    if credentials_map:
        autocomplete_widget = AutocompleteEmailEntry(
            cred_outer,
            credentials_map=credentials_map,
            username_var=username,
            password_var=password,
        )
        autocomplete_widget.pack(fill="x")
        # ── CHANGE 2: Removed auto-loading saved email on startup ──
    else:
        ttk.Label(
            cred_outer,
            text="⚠️  Credentials file not found. Enter manually.",
            font=("Arial", 9, "bold"), foreground="red"
        ).pack(anchor="w", pady=(0, 8))

        manual_row1 = ttk.Frame(cred_outer)
        manual_row1.pack(fill="x", pady=3)
        ttk.Label(manual_row1, text="Email *:", width=25, anchor="w").pack(side="left", padx=(0, 10))
        ttk.Entry(manual_row1, textvariable=username, width=44).pack(side="left")

        manual_row2 = ttk.Frame(cred_outer)
        manual_row2.pack(fill="x", pady=3)
        ttk.Label(manual_row2, text="Password *:", width=25, anchor="w").pack(side="left", padx=(0, 10))
        ttk.Entry(manual_row2, textvariable=password, show="*", width=44).pack(side="left")

        autocomplete_widget = None

    # ── 1. PERSONAL DETAILS ───────────────────────────────────
    ttk.Label(form_container, text="Personal Details", 
              font=("Arial", 14, "bold")).pack(pady=(0, 10), anchor="w", padx=10)
    
    add_field("First Name", first_name, required=True, width=40)
    add_field("Middle Name", middle_name, width=40)
    add_field("Last Name", last_name, required=True, width=40)
    add_field("Phone Number", phone_number, required=True, width=40)
    add_field("Street", street, width=40)
    add_field("Current City", current_city, required=True, width=40)
    add_field("State", state, required=True, width=40)
    add_field("Zipcode", zipcode, required=True, width=40)
    add_field("Country", country, required=True, width=40)
    
    # ── 2. PROFILE DETAILS ────────────────────────────────────
    ttk.Label(form_container, text="Profile Details", 
              font=("Arial", 14, "bold")).pack(pady=(20, 10), anchor="w", padx=10)
    
    summary_frame = ttk.Frame(form_container)
    summary_frame.pack(fill="x", pady=(5, 10), padx=10)
    ttk.Label(summary_frame, text="LinkedIn Summary *:", 
              font=("Arial", 10, "bold")).pack(anchor="w", pady=(0, 5))
    linkedin_summary_text = tk.Text(summary_frame, height=4, width=60)
    linkedin_summary_text.pack(fill="x", pady=(0, 5))
    # ── CHANGE 3: Text areas start empty — no pre-fill ──

    cover_frame = ttk.Frame(form_container)
    cover_frame.pack(fill="x", pady=(5, 10), padx=10)
    ttk.Label(cover_frame, text="Cover Letter *:", 
              font=("Arial", 10, "bold")).pack(anchor="w", pady=(0, 5))
    cover_letter_text = tk.Text(cover_frame, height=4, width=60)
    cover_letter_text.pack(fill="x", pady=(0, 5))
    # ── CHANGE 3: Text areas start empty — no pre-fill ──

    add_field("LinkedIn Headline", linkedin_headline, required=True, width=50)
    add_field("Years of Experience", years_of_experience, required=True, width=40)
    add_field("Notice Period (days)", notice_period, required=True, width=40)
    add_field("Current Salary", current_ctc, required=True, width=40)
    add_field("Desired Salary", desired_salary, required=True, width=40)
    add_field("LinkedIn Profile Link", linkedin, required=True, width=40)
    add_field("Website/Portfolio", website, required=True, width=40)
    
    # ── 3. JOB SEARCH ─────────────────────────────────────────
    ttk.Label(form_container, text="Job Search", 
              font=("Arial", 14, "bold")).pack(pady=(20, 10), anchor="w", padx=10)
    
    search_terms_frame = ttk.Frame(form_container)
    search_terms_frame.pack(fill="x", pady=(5, 10), padx=10)
    ttk.Label(search_terms_frame, text="Search Terms (Select 2-3) *:", 
              font=("Arial", 10, "bold")).pack(anchor="w", pady=(0, 5))
    search_terms_widget = MultiSelectDropdown(search_terms_frame, SEARCH_TERMS_OPTIONS, min_select=2, max_select=3)
    search_terms_widget.pack(fill="x", pady=(0, 5))
    # ── CHANGE 4: Removed auto-selection from config for search_terms ──

    add_field("Search Location", search_location, required=True, width=40)
    add_field("Switch After Applications", switch_number, required=True, width=40)
    
    # ── 4. FILTERS ────────────────────────────────────────────
    ttk.Label(form_container, text="Filters", 
              font=("Arial", 14, "bold")).pack(pady=(20, 10), anchor="w", padx=10)
    
    add_dropdown("Sort By", sort_by, SORT_BY_OPTIONS, width=40)
    add_dropdown("Date Posted", date_posted, DATE_POSTED_OPTIONS, width=40)
    
    exp_level_frame = ttk.Frame(form_container)
    exp_level_frame.pack(fill="x", pady=(5, 10), padx=10)
    ttk.Label(exp_level_frame, text="Experience Level (Multiple Select):", 
              font=("Arial", 10, "bold")).pack(anchor="w", pady=(0, 5))
    experience_level_widget = MultiSelectCheckbox(exp_level_frame, EXPERIENCE_LEVEL_OPTIONS)
    experience_level_widget.pack(fill="x", pady=(0, 5))
    # ── CHANGE 4: Removed auto-selection from config for experience_level ──

    job_type_frame = ttk.Frame(form_container)
    job_type_frame.pack(fill="x", pady=(5, 10), padx=10)
    ttk.Label(job_type_frame, text="Job Type (Multiple Select):", 
              font=("Arial", 10, "bold")).pack(anchor="w", pady=(0, 5))
    job_type_widget = MultiSelectCheckbox(job_type_frame, JOB_TYPE_OPTIONS)
    job_type_widget.pack(fill="x", pady=(0, 5))
    # ── CHANGE 4: Removed auto-selection from config for job_type ──

    on_site_frame = ttk.Frame(form_container)
    on_site_frame.pack(fill="x", pady=(5, 10), padx=10)
    ttk.Label(on_site_frame, text="Work Location (Multiple Select):", 
              font=("Arial", 10, "bold")).pack(anchor="w", pady=(0, 5))
    on_site_widget = MultiSelectCheckbox(on_site_frame, ON_SITE_OPTIONS)
    on_site_widget.pack(fill="x", pady=(0, 5))
    # ── CHANGE 4: Removed auto-selection from config for on_site ──

    industry_frame = ttk.Frame(form_container)
    industry_frame.pack(fill="x", pady=(5, 10), padx=10)
    ttk.Label(industry_frame, text="Industry (Multiple Select - Add Custom):", 
              font=("Arial", 10, "bold")).pack(anchor="w", pady=(0, 5))
    industry_widget = MultiSelectCheckbox(industry_frame, [], allow_custom=True)
    industry_widget.pack(fill="x", pady=(0, 5))
    # ── CHANGE 4: Removed auto-selection from config for industry ──

    checkbox_frame = ttk.Frame(form_container)
    checkbox_frame.pack(fill="x", pady=(10, 10), padx=10)
    ttk.Checkbutton(checkbox_frame, text="Easy Apply Only", variable=easy_apply_only).pack(side="left", padx=(0, 20))
    ttk.Checkbutton(checkbox_frame, text="Under 10 Applicants", variable=under_10_applicants).pack(side="left")
    
    # ── 5. RELATED SETTINGS ───────────────────────────────────
    ttk.Label(form_container, text="Related Settings", 
              font=("Arial", 14, "bold")).pack(pady=(20, 10), anchor="w", padx=10)
    
    settings_frame = ttk.Frame(form_container)
    settings_frame.pack(fill="x", pady=(5, 10), padx=10)
    ttk.Checkbutton(settings_frame, text="Pause After Filters", variable=pause_after_filters).pack(anchor="w", padx=5)
    ttk.Label(settings_frame, 
              text="ℹ️ When enabled, the bot will pause after applying filters",
              font=("Arial", 8, "italic"), foreground="blue").pack(anchor="w", padx=20, pady=(2, 0))
    
    # ── 6. SKIP IRRELEVANT JOBS ───────────────────────────────
    ttk.Label(form_container, text="Skip Irrelevant Jobs", 
              font=("Arial", 14, "bold")).pack(pady=(20, 10), anchor="w", padx=10)
    
    skip_frame = ttk.Frame(form_container)
    skip_frame.pack(fill="x", pady=(5, 10), padx=10)
    ttk.Checkbutton(skip_frame, text="Have Security Clearance", variable=security_clearance).pack(anchor="w", padx=5, pady=2)
    ttk.Checkbutton(skip_frame, text="Have Masters Degree", variable=did_masters).pack(anchor="w", padx=5, pady=2)
    
    add_field("Current Experience (Years)", current_experience, required=True, width=40)
    ttk.Label(form_container, text="Note: Set Current Experience to -1 to apply to all jobs", 
              font=("Arial", 8, "italic"), foreground="gray").pack(anchor="w", padx=10)
    
    # ── 7. EQUAL EMPLOYMENT QUESTIONS ────────────────────────
    ttk.Label(form_container, text="Equal Employment Questions", 
              font=("Arial", 14, "bold")).pack(pady=(20, 10), anchor="w", padx=10)
    
    add_radiogroup("Ethnicity", ethnicity, ETHNICITY_OPTIONS, required=True)
    add_radiogroup("Gender", gender, GENDER_OPTIONS, required=True)
    add_radiogroup("Require Visa?", require_visa, VISA_OPTIONS, required=True)
    add_radiogroup("US Citizenship Status", us_citizenship, US_CITIZENSHIP_OPTIONS, required=True)
    add_radiogroup("Veteran Status", veteran_status, VETERAN_OPTIONS, required=True)
    add_radiogroup("Disability Status", disability_status, DISABILITY_OPTIONS, required=True)
    
    # ============================================================
    # PROFILE FUNCTIONS
    # ============================================================
    def collect_data():
        return {
            "username": username.get(),
            "password": password.get(),
            "first_name": first_name.get(),
            "middle_name": middle_name.get(),
            "last_name": last_name.get(),
            "phone_number": phone_number.get(),
            "street": street.get(),
            "current_city": current_city.get(),
            "state": state.get(),
            "zipcode": zipcode.get(),
            "country": country.get(),
            "linkedin_summary": linkedin_summary_text.get("1.0", tk.END).strip(),
            "cover_letter": cover_letter_text.get("1.0", tk.END).strip(),
            "linkedin_headline": linkedin_headline.get(),
            "years_of_experience": str(years_of_experience.get()),
            "notice_period": int(notice_period.get()) if notice_period.get().lstrip('-').isdigit() else 0,
            "current_ctc": int(current_ctc.get()) if current_ctc.get().lstrip('-').isdigit() else 0,
            "desired_salary": int(desired_salary.get()) if desired_salary.get().lstrip('-').isdigit() else 0,
            "linkedin": linkedin.get(),
            "website": website.get(),
            "search_terms": search_terms_widget.get_selected() if search_terms_widget else [],
            "search_location": search_location.get(),
            "switch_number": int(switch_number.get()) if switch_number.get().isdigit() else 15,
            "sort_by": sort_by.get(),
            "date_posted": date_posted.get(),
            "experience_level": experience_level_widget.get_selected() if experience_level_widget else [],
            "job_type": job_type_widget.get_selected() if job_type_widget else [],
            "on_site": on_site_widget.get_selected() if on_site_widget else [],
            "industry": industry_widget.get_selected() if industry_widget else [],
            "easy_apply_only": easy_apply_only.get(),
            "under_10_applicants": under_10_applicants.get(),
            "pause_after_filters": pause_after_filters.get(),
            "security_clearance": security_clearance.get(),
            "did_masters": did_masters.get(),
            "current_experience": int(current_experience.get()) if current_experience.get().lstrip('-').isdigit() else 5,
            "ethnicity": ethnicity.get(),
            "gender": gender.get(),
            "require_visa": require_visa.get(),
            "us_citizenship": us_citizenship.get(),
            "veteran_status": veteran_status.get(),
            "disability_status": disability_status.get(),
        }

    def populate_from_profile(profile: dict):
        saved_email = profile.get("username", "")
        if autocomplete_widget and saved_email:
            autocomplete_widget.set_email(saved_email)
        else:
            username.set(saved_email)
            password.set(profile.get("password", ""))

        first_name.set(profile.get("first_name", ""))
        middle_name.set(profile.get("middle_name", ""))
        last_name.set(profile.get("last_name", ""))
        phone_number.set(profile.get("phone_number", ""))
        street.set(profile.get("street", ""))
        current_city.set(profile.get("current_city", ""))
        state.set(profile.get("state", ""))
        zipcode.set(profile.get("zipcode", ""))
        country.set(profile.get("country", ""))
        
        linkedin_summary_text.delete("1.0", tk.END)
        linkedin_summary_text.insert("1.0", profile.get("linkedin_summary", ""))
        cover_letter_text.delete("1.0", tk.END)
        cover_letter_text.insert("1.0", profile.get("cover_letter", ""))
        linkedin_headline.set(profile.get("linkedin_headline", ""))
        years_of_experience.set(str(profile.get("years_of_experience", "")))
        notice_period.set(str(profile.get("notice_period", "")))
        current_ctc.set(str(profile.get("current_ctc", "")))
        desired_salary.set(str(profile.get("desired_salary", "")))
        linkedin.set(profile.get("linkedin", ""))
        website.set(profile.get("website", ""))
        
        if search_terms_widget:
            search_terms_widget.set_selected(profile.get("search_terms", []))
        search_location.set(profile.get("search_location", ""))
        switch_number.set(str(profile.get("switch_number", 15)))
        
        sort_by.set(profile.get("sort_by", ""))
        date_posted.set(profile.get("date_posted", ""))
        if experience_level_widget:
            experience_level_widget.set_selected(profile.get("experience_level", []))
        if job_type_widget:
            job_type_widget.set_selected(profile.get("job_type", []))
        if on_site_widget:
            on_site_widget.set_selected(profile.get("on_site", []))
        if industry_widget:
            industry_widget.set_selected(profile.get("industry", []))
        easy_apply_only.set(profile.get("easy_apply_only", False))
        under_10_applicants.set(profile.get("under_10_applicants", False))
        
        pause_after_filters.set(profile.get("pause_after_filters", True))
        security_clearance.set(profile.get("security_clearance", False))
        did_masters.set(profile.get("did_masters", True))
        current_experience.set(str(profile.get("current_experience", 5)))
        
        ethnicity.set(profile.get("ethnicity", ""))
        gender.set(profile.get("gender", ""))
        require_visa.set(profile.get("require_visa", ""))
        us_citizenship.set(profile.get("us_citizenship", ""))
        veteran_status.set(profile.get("veteran_status", ""))
        disability_status.set(profile.get("disability_status", ""))

    def save_profile():
        if not validate_required_fields():
            return
        file = filedialog.asksaveasfilename(
            initialdir=PROFILE_DIR,
            defaultextension=".json",
            filetypes=[("JSON Files", "*.json")]
        )
        if not file:
            return
        with open(file, "w") as f:
            json.dump(collect_data(), f, indent=2)
        save_last_profile(file)
        messagebox.showinfo("Saved", "Profile saved successfully")

    def load_profile(path=None):
        if not path:
            path = filedialog.askopenfilename(
                initialdir=PROFILE_DIR,
                filetypes=[("JSON Files", "*.json")]
            )
            if not path:
                return
        with open(path, "r") as f:
            profile = json.load(f)
        populate_from_profile(profile)
        save_last_profile(path)

    def validate_required_fields():
        required_fields = [
            (username, "LinkedIn Username/Email"),
            (password, "LinkedIn Password"),
            (first_name, "First Name"),
            (last_name, "Last Name"),
            (phone_number, "Phone Number"),
            (current_city, "Current City"),
            (state, "State"),
            (zipcode, "Zipcode"),
            (country, "Country"),
            (linkedin_headline, "LinkedIn Headline"),
            (years_of_experience, "Years of Experience"),
            (notice_period, "Notice Period"),
            (current_ctc, "Current Salary"),
            (desired_salary, "Desired Salary"),
            (linkedin, "LinkedIn Profile Link"),
            (website, "Website/Portfolio"),
            (search_location, "Search Location"),
            (switch_number, "Switch After Applications"),
            (current_experience, "Current Experience"),
            (ethnicity, "Ethnicity"),
            (gender, "Gender"),
            (require_visa, "Visa Requirement"),
            (us_citizenship, "US Citizenship Status"),
            (veteran_status, "Veteran Status"),
            (disability_status, "Disability Status")
        ]
        
        missing_fields = []
        for var, name in required_fields:
            if not str(var.get()).strip():
                missing_fields.append(name)
        
        if not linkedin_summary_text.get("1.0", tk.END).strip():
            missing_fields.append("LinkedIn Summary")
        if not cover_letter_text.get("1.0", tk.END).strip():
            missing_fields.append("Cover Letter")
        
        if search_terms_widget:
            selected_terms = search_terms_widget.get_selected()
            if len(selected_terms) < 2:
                missing_fields.append("Search Terms (need at least 2)")
        
        if switch_number.get() and not switch_number.get().isdigit():
            missing_fields.append("Switch After Applications (must be a number)")
        
        if current_experience.get() and not current_experience.get().lstrip('-').isdigit():
            missing_fields.append("Current Experience (must be a number)")

        if autocomplete_widget and not autocomplete_widget.is_account_selected():
            if not username.get().strip():
                missing_fields.append("LinkedIn account (select from autocomplete)")
        
        if missing_fields:
            messagebox.showerror(
                "Validation Error",
                "Please fill in the following required fields:\n\n• " + "\n• ".join(missing_fields)
            )
            return False
        
        return True

    def submit():
        if not validate_required_fields():
            return
        user_data = collect_data()
        
        print("\n" + "="*60)
        print("💾 SAVING TO CONFIG FILES...")
        print("="*60)
        success_count = write_to_config_files(user_data)
        print(f"\n✅ Successfully updated {success_count} config files!")
        print("="*60 + "\n")
        
        data.update(user_data)
        save_last_profile(load_last_profile_path() or "")
        root.destroy()

    button_container = ttk.Frame(bottom_frame, padding=10)
    button_container.pack(fill="x")
    
    center_frame = ttk.Frame(button_container)
    center_frame.pack(expand=True)
    
    ttk.Button(center_frame, text="📂 Load Profile", command=load_profile, width=20).pack(side="left", padx=10)
    ttk.Button(center_frame, text="💾 Save Profile", command=save_profile, width=20).pack(side="left", padx=10)
    ttk.Button(center_frame, text="🚀 SUBMIT & START APPLYING", command=submit, width=25).pack(side="left", padx=10)

    # ── CHANGE 5: Removed auto-load of last profile on startup ──
    # Form always opens fresh. Use "Load Profile" button to load a JSON.

    update_scroll_region()

    root.protocol(
        "WM_DELETE_WINDOW",
        lambda: (_ for _ in ()).throw(SystemExit("User closed configuration popup"))
    )

    root.mainloop()
    return data


def handle_pause_after_filters(user_data):
    if user_data.get("pause_after_filters", False):
        print("\n" + "="*60)
        print("✓ Filters have been applied successfully!")
        print("="*60)
        print("\nYou can now review the search results and filters.")
        print("Press ENTER to continue with job applications...")
        input()
        print("\n🚀 Continuing with job applications...\n")


if __name__ == "__main__":
    user_data = get_user_inputs()
    print("\n\nCollected Data:")
    print(json.dumps(user_data, indent=2))
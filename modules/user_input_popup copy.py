import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os

# ---------------- CONSTANTS ----------------
PROFILE_DIR = "profiles"
LAST_PROFILE_FILE = os.path.join(PROFILE_DIR, ".last_profile")
os.makedirs(PROFILE_DIR, exist_ok=True)

# Options for various fields
ETHNICITY_OPTIONS = ["Decline", "Hispanic/Latino", "American Indian or Alaska Native", "Asian", 
                     "Black or African American", "Native Hawaiian or Other Pacific Islander", 
                     "White", "Other"]

GENDER_OPTIONS = ["Male", "Female", "Other"]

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
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(self.listbox_frame)
        scrollbar.pack(side="right", fill="y")
        
        self.listbox = tk.Listbox(self.listbox_frame, selectmode=tk.MULTIPLE, 
                                 yscrollcommand=scrollbar.set, height=6)
        self.listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.listbox.yview)
        
        # Add options to listbox
        for option in self.options:
            self.listbox.insert(tk.END, option)
            
        # Custom entry for adding new options
        self.new_option_frame = ttk.Frame(self)
        self.new_option_frame.pack(fill="x", pady=(5, 0))
        
        ttk.Label(self.new_option_frame, text="Add custom job role:").pack(side="left", padx=(0, 5))
        self.new_option_var = tk.StringVar()
        self.new_option_entry = ttk.Entry(self.new_option_frame, textvariable=self.new_option_var, width=30)
        self.new_option_entry.pack(side="left", fill="x", expand=False)
        
        self.add_button = ttk.Button(self.new_option_frame, text="+ Add", 
                                    command=self.add_custom_option)
        self.add_button.pack(side="left", padx=(5, 0))
        
        # Selection info label
        self.info_label = ttk.Label(self, text=f"Select {self.min_select}-{self.max_select} options")
        self.info_label.pack(pady=(5, 0))
        
        # Bind selection event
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
            # Remove last selection if over max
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
        self.options = list(options)  # Create a copy
        self.allow_custom = allow_custom
        self.checkbox_vars = {}
        
        self.create_widgets()
        
    def create_widgets(self):
        # Scrollable frame for checkboxes
        self.checkbox_frame = ttk.Frame(self)
        self.checkbox_frame.pack(fill="both", expand=True)
        
        # Create checkboxes for each option
        for option in self.options:
            var = tk.BooleanVar(value=False)
            self.checkbox_vars[option] = var
            cb = ttk.Checkbutton(self.checkbox_frame, text=option, variable=var)
            cb.pack(anchor="w", pady=2, padx=5)
        
        # Custom entry for adding new options (if allowed)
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
            var = tk.BooleanVar(value=True)  # Auto-select new option
            self.checkbox_vars[new_option] = var
            cb = ttk.Checkbutton(self.checkbox_frame, text=new_option, variable=var)
            cb.pack(anchor="w", pady=2, padx=5)
            self.new_option_var.set("")
    
    def get_selected(self):
        return [option for option, var in self.checkbox_vars.items() if var.get()]
    
    def set_selected(self, items):
        # First, uncheck all
        for var in self.checkbox_vars.values():
            var.set(False)
        
        # Then check the selected items
        for item in items:
            # If item doesn't exist and custom is allowed, add it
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
    root.geometry("900x850")  # Increased height for additional fields
    root.resizable(True, True)

    data = {}

    # ---------------- MAIN LAYOUT WITH FIXED BOTTOM SECTION ----------------
    # Create main container with fixed bottom section
    main_container = ttk.Frame(root)
    main_container.pack(fill="both", expand=True)
    
    # Create top frame for scrollable content
    top_frame = ttk.Frame(main_container)
    top_frame.pack(fill="both", expand=True)
    
    # Create bottom frame for buttons (fixed at bottom)
    bottom_frame = ttk.Frame(main_container, relief="raised", borderwidth=1)
    bottom_frame.pack(fill="x", side="bottom")
    
    # Create canvas with vertical scrolling only
    canvas = tk.Canvas(top_frame, highlightthickness=0)
    
    # Create vertical scrollbar only (removed horizontal)
    v_scrollbar = ttk.Scrollbar(top_frame, orient="vertical", command=canvas.yview)
    
    # Configure canvas scrolling
    canvas.configure(yscrollcommand=v_scrollbar.set)
    
    # Create frame inside canvas
    frame = ttk.Frame(canvas)
    
    # Create a window inside canvas to hold the frame
    canvas_window = canvas.create_window((0, 0), window=frame, anchor="nw", width=880)  # Fixed width
    
    # Grid layout for canvas and scrollbar
    canvas.grid(row=0, column=0, sticky="nsew")
    v_scrollbar.grid(row=0, column=1, sticky="ns")
    
    # Configure grid weights
    top_frame.grid_rowconfigure(0, weight=1)
    top_frame.grid_columnconfigure(0, weight=1)
    
    # ---------------- MOUSE SCROLL BINDINGS (VERTICAL ONLY) ----------------
    def _on_mousewheel(event):
        # Vertical scrolling with mouse wheel
        canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
    
    def _on_linux_scroll(event):
        # For Linux mouse wheel
        if event.num == 4:
            canvas.yview_scroll(-1, "units")
        elif event.num == 5:
            canvas.yview_scroll(1, "units")
    
    # Bind mouse wheel events
    canvas.bind_all("<MouseWheel>", _on_mousewheel)  # Windows/Mac
    canvas.bind_all("<Button-4>", _on_linux_scroll)  # Linux
    canvas.bind_all("<Button-5>", _on_linux_scroll)  # Linux
    
    # ---------------- ARROW KEY BINDINGS (VERTICAL ONLY) ----------------
    def _on_arrow_keys(event):
        # Arrow keys for scrolling
        if event.keysym == "Up":
            canvas.yview_scroll(-1, "units")
        elif event.keysym == "Down":
            canvas.yview_scroll(1, "units")
        elif event.keysym == "Prior":  # Page Up
            canvas.yview_scroll(-10, "units")
        elif event.keysym == "Next":   # Page Down
            canvas.yview_scroll(10, "units")
    
    # Bind arrow keys
    canvas.bind_all("<Up>", _on_arrow_keys)
    canvas.bind_all("<Down>", _on_arrow_keys)
    canvas.bind_all("<Prior>", _on_arrow_keys)  # Page Up
    canvas.bind_all("<Next>", _on_arrow_keys)   # Page Down
    
    # ---------------- UPDATE SCROLL REGION ----------------
    def update_scroll_region(event=None):
        # Update the canvas scroll region to match the frame size
        canvas.configure(scrollregion=canvas.bbox("all"))
        # Make sure the canvas window fills the available space
        canvas.itemconfig(canvas_window, width=canvas.winfo_width())
    
    # Bind frame and canvas events to update scroll region
    frame.bind("<Configure>", update_scroll_region)
    canvas.bind("<Configure>", update_scroll_region)
    
    # ---------------- FIELD HELPER FUNCTIONS ----------------
    def add_field(label, var, required=False, width=40):
        """Add a labeled text entry field in row order"""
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
        """Add a labeled dropdown in row order"""
        frame_inner = ttk.Frame(frame)
        frame_inner.pack(fill="x", pady=(5, 3), padx=10)
        
        label_text = f"{label}:" if not required else f"{label} *:"
        ttk.Label(frame_inner, text=label_text, width=25, anchor="w").pack(side="left", padx=(0, 10))
        
        if required:
            ttk.Label(frame_inner, text="*", foreground="red").pack(side="left", padx=(0, 5))
        
        combobox = ttk.Combobox(frame_inner, textvariable=var, values=options, 
                              state="readonly", width=width)
        combobox.pack(side="left", fill="x", expand=False)
        return combobox

    def add_radiogroup(label, var, options, required=False):
        """Add a radio button group with better layout"""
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

    # ---------------- VARIABLES ----------------
    # Personal Details
    first_name = tk.StringVar()
    middle_name = tk.StringVar()
    last_name = tk.StringVar()
    phone_number = tk.StringVar()
    street = tk.StringVar()
    current_city = tk.StringVar()
    state = tk.StringVar()
    zipcode = tk.StringVar()
    country = tk.StringVar()
    
    # Profile Details
    linkedin_summary = tk.StringVar()
    cover_letter = tk.StringVar()
    linkedin_headline = tk.StringVar()
    years_of_experience = tk.StringVar()
    notice_period = tk.StringVar()
    current_ctc = tk.StringVar()
    desired_salary = tk.StringVar()
    linkedin = tk.StringVar()
    website = tk.StringVar()
    
    # Job Search
    search_location = tk.StringVar()
    switch_number = tk.StringVar(value="15")
    
    # Filters
    sort_by = tk.StringVar()
    date_posted = tk.StringVar()
    easy_apply_only = tk.BooleanVar(value=False)
    under_10_applicants = tk.BooleanVar(value=False)
    
    # Related Settings
    pause_after_filters = tk.BooleanVar(value=True)
    
    # Skip Irrelevant Jobs
    security_clearance = tk.BooleanVar(value=False)
    did_masters = tk.BooleanVar(value=True)
    current_experience = tk.StringVar(value="5")
    
    # Equal Employment Questions
    ethnicity = tk.StringVar()
    gender = tk.StringVar()
    require_visa = tk.StringVar()
    us_citizenship = tk.StringVar()
    veteran_status = tk.StringVar()
    disability_status = tk.StringVar()
    
    # Multi-select widgets (will be initialized later)
    search_terms_widget = None
    experience_level_widget = None
    job_type_widget = None
    on_site_widget = None
    industry_widget = None

    # ---------------- UI ----------------
    # Create a container for form fields
    form_container = ttk.Frame(frame, padding=10)
    form_container.pack(fill="both", expand=False)
    
    # 1. PERSONAL DETAILS SECTION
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
    
    # 2. PROFILE DETAILS SECTION
    ttk.Label(form_container, text="Profile Details", 
              font=("Arial", 14, "bold")).pack(pady=(20, 10), anchor="w", padx=10)
    
    # LinkedIn Summary (Text Area)
    summary_frame = ttk.Frame(form_container)
    summary_frame.pack(fill="x", pady=(5, 10), padx=10)
    
    ttk.Label(summary_frame, text="LinkedIn Summary *:", 
              font=("Arial", 10, "bold")).pack(anchor="w", pady=(0, 5))
    
    linkedin_summary_text = tk.Text(summary_frame, height=4, width=60)
    linkedin_summary_text.pack(fill="x", pady=(0, 5))
    
    # Cover Letter (Text Area)
    cover_frame = ttk.Frame(form_container)
    cover_frame.pack(fill="x", pady=(5, 10), padx=10)
    
    ttk.Label(cover_frame, text="Cover Letter *:", 
              font=("Arial", 10, "bold")).pack(anchor="w", pady=(0, 5))
    
    cover_letter_text = tk.Text(cover_frame, height=4, width=60)
    cover_letter_text.pack(fill="x", pady=(0, 5))
    
    # Other Profile Details
    add_field("LinkedIn Headline", linkedin_headline, required=True, width=50)
    add_field("Years of Experience", years_of_experience, required=True, width=40)
    add_field("Notice Period", notice_period, required=True, width=40)
    add_field("Current Salary", current_ctc, required=True, width=40)
    add_field("Desired Salary", desired_salary, required=True, width=40)
    add_field("LinkedIn Profile Link", linkedin, required=True, width=40)
    add_field("Website/Portfolio", website, required=True, width=40)
    
    # 3. JOB SEARCH SECTION
    ttk.Label(form_container, text="Job Search", 
              font=("Arial", 14, "bold")).pack(pady=(20, 10), anchor="w", padx=10)
    
    # Search Terms (Multi-select dropdown for multiple selection, min 2, max 3)
    search_terms_frame = ttk.Frame(form_container)
    search_terms_frame.pack(fill="x", pady=(5, 10), padx=10)
    
    ttk.Label(search_terms_frame, text="Search Terms (Select 2-3) *:", 
              font=("Arial", 10, "bold")).pack(anchor="w", pady=(0, 5))
    
    search_terms_widget = MultiSelectDropdown(search_terms_frame, SEARCH_TERMS_OPTIONS, min_select=2, max_select=3)
    search_terms_widget.pack(fill="x", pady=(0, 5))
    
    # Search Location
    add_field("Search Location", search_location, required=True, width=40)
    
    # Switch Number
    add_field("Switch After Applications", switch_number, required=True, width=40)
    
    # 4. FILTERS SECTION
    ttk.Label(form_container, text="Filters", 
              font=("Arial", 14, "bold")).pack(pady=(20, 10), anchor="w", padx=10)
    
    # Dropdown filters
    add_dropdown("Sort By", sort_by, SORT_BY_OPTIONS, width=40)
    add_dropdown("Date Posted", date_posted, DATE_POSTED_OPTIONS, width=40)
    
    # Experience Level (Multiple Select Checkboxes)
    exp_level_frame = ttk.Frame(form_container)
    exp_level_frame.pack(fill="x", pady=(5, 10), padx=10)
    
    ttk.Label(exp_level_frame, text="Experience Level (Multiple Select):", 
              font=("Arial", 10, "bold")).pack(anchor="w", pady=(0, 5))
    
    experience_level_widget = MultiSelectCheckbox(exp_level_frame, EXPERIENCE_LEVEL_OPTIONS)
    experience_level_widget.pack(fill="x", pady=(0, 5))
    
    # Job Type (Multiple Select Checkboxes)
    job_type_frame = ttk.Frame(form_container)
    job_type_frame.pack(fill="x", pady=(5, 10), padx=10)
    
    ttk.Label(job_type_frame, text="Job Type (Multiple Select):", 
              font=("Arial", 10, "bold")).pack(anchor="w", pady=(0, 5))
    
    job_type_widget = MultiSelectCheckbox(job_type_frame, JOB_TYPE_OPTIONS)
    job_type_widget.pack(fill="x", pady=(0, 5))
    
    # On-Site (Multiple Select Checkboxes)
    on_site_frame = ttk.Frame(form_container)
    on_site_frame.pack(fill="x", pady=(5, 10), padx=10)
    
    ttk.Label(on_site_frame, text="Work Location (Multiple Select):", 
              font=("Arial", 10, "bold")).pack(anchor="w", pady=(0, 5))
    
    on_site_widget = MultiSelectCheckbox(on_site_frame, ON_SITE_OPTIONS)
    on_site_widget.pack(fill="x", pady=(0, 5))
    
    # Industry (Dynamic Multiple Select Checkboxes with custom options)
    industry_frame = ttk.Frame(form_container)
    industry_frame.pack(fill="x", pady=(5, 10), padx=10)
    
    ttk.Label(industry_frame, text="Industry (Multiple Select - Add Custom):", 
              font=("Arial", 10, "bold")).pack(anchor="w", pady=(0, 5))
    
    industry_widget = MultiSelectCheckbox(industry_frame, [], allow_custom=True)
    industry_widget.pack(fill="x", pady=(0, 5))
    
    # Checkboxes
    checkbox_frame = ttk.Frame(form_container)
    checkbox_frame.pack(fill="x", pady=(10, 10), padx=10)
    
    ttk.Checkbutton(checkbox_frame, text="Easy Apply Only", variable=easy_apply_only).pack(side="left", padx=(0, 20))
    ttk.Checkbutton(checkbox_frame, text="Under 10 Applicants", variable=under_10_applicants).pack(side="left")
    
    # 5. RELATED SETTINGS SECTION
    ttk.Label(form_container, text="Related Settings", 
              font=("Arial", 14, "bold")).pack(pady=(20, 10), anchor="w", padx=10)
    
    settings_frame = ttk.Frame(form_container)
    settings_frame.pack(fill="x", pady=(5, 10), padx=10)
    
    ttk.Checkbutton(settings_frame, text="Pause After Filters", variable=pause_after_filters).pack(anchor="w", padx=5)
    
    # 6. SKIP IRRELEVANT JOBS SECTION
    ttk.Label(form_container, text="Skip Irrelevant Jobs", 
              font=("Arial", 14, "bold")).pack(pady=(20, 10), anchor="w", padx=10)
    
    skip_frame = ttk.Frame(form_container)
    skip_frame.pack(fill="x", pady=(5, 10), padx=10)
    
   
    ttk.Checkbutton(skip_frame, text="Have Masters Degree", variable=did_masters).pack(anchor="w", padx=5, pady=2)
    
    add_field("Current Experience (Years)", current_experience, required=True, width=40)
    
    ttk.Label(form_container, text="Note: Set Current Experience to -1 to apply to all jobs ignoring required experience", 
              font=("Arial", 8, "italic"), foreground="gray").pack(anchor="w", padx=10)
    
    # 7. EQUAL EMPLOYMENT QUESTIONS SECTION
    ttk.Label(form_container, text="Equal Employment Questions", 
              font=("Arial", 14, "bold")).pack(pady=(20, 10), anchor="w", padx=10)
    
    add_radiogroup("Ethnicity", ethnicity, ETHNICITY_OPTIONS, required=True)
    add_radiogroup("Gender", gender, GENDER_OPTIONS, required=True)
    add_radiogroup("Require Visa?", require_visa, VISA_OPTIONS, required=True)
    add_radiogroup("US Citizenship Status", us_citizenship, US_CITIZENSHIP_OPTIONS, required=True)
    add_radiogroup("Veteran Status", veteran_status, VETERAN_OPTIONS, required=True)
    add_radiogroup("Disability Status", disability_status, DISABILITY_OPTIONS, required=True)
    
    # ---------------- PROFILE FUNCTIONS ----------------
    def collect_data():
        return {
            # Personal Details
            "first_name": first_name.get(),
            "middle_name": middle_name.get(),
            "last_name": last_name.get(),
            "phone_number": phone_number.get(),
            "street": street.get(),
            "current_city": current_city.get(),
            "state": state.get(),
            "zipcode": zipcode.get(),
            "country": country.get(),
            
            # Profile Details
            "linkedin_summary": linkedin_summary_text.get("1.0", tk.END).strip(),
            "cover_letter": cover_letter_text.get("1.0", tk.END).strip(),
            "linkedin_headline": linkedin_headline.get(),
            "years_of_experience": years_of_experience.get(),
            "notice_period": notice_period.get(),
            "current_ctc": current_ctc.get(),
            "desired_salary": desired_salary.get(),
            "linkedin": linkedin.get(),
            "website": website.get(),
            
            # Job Search
            "search_terms": search_terms_widget.get_selected() if search_terms_widget else [],
            "search_location": search_location.get(),
            "switch_number": int(switch_number.get()) if switch_number.get().isdigit() else 15,
            
            # Filters
            "sort_by": sort_by.get(),
            "date_posted": date_posted.get(),
            "experience_level": experience_level_widget.get_selected() if experience_level_widget else [],
            "job_type": job_type_widget.get_selected() if job_type_widget else [],
            "on_site": on_site_widget.get_selected() if on_site_widget else [],
            "industry": industry_widget.get_selected() if industry_widget else [],
            "easy_apply_only": easy_apply_only.get(),
            "under_10_applicants": under_10_applicants.get(),
            
            # Related Settings
            "pause_after_filters": pause_after_filters.get(),
            
            # Skip Irrelevant Jobs
            "security_clearance": security_clearance.get(),
            "did_masters": did_masters.get(),
            "current_experience": int(current_experience.get()) if current_experience.get().lstrip('-').isdigit() else 5,
            
            # Equal Employment Questions
            "ethnicity": ethnicity.get(),
            "gender": gender.get(),
            "require_visa": require_visa.get(),
            "us_citizenship": us_citizenship.get(),
            "veteran_status": veteran_status.get(),
            "disability_status": disability_status.get(),
        }

    def populate_from_profile(profile: dict):
        # Personal Details
        first_name.set(profile.get("first_name", ""))
        middle_name.set(profile.get("middle_name", ""))
        last_name.set(profile.get("last_name", ""))
        phone_number.set(profile.get("phone_number", ""))
        street.set(profile.get("street", ""))
        current_city.set(profile.get("current_city", ""))
        state.set(profile.get("state", ""))
        zipcode.set(profile.get("zipcode", ""))
        country.set(profile.get("country", ""))
        
        # Profile Details
        linkedin_summary_text.delete("1.0", tk.END)
        linkedin_summary_text.insert("1.0", profile.get("linkedin_summary", ""))
        cover_letter_text.delete("1.0", tk.END)
        cover_letter_text.insert("1.0", profile.get("cover_letter", ""))
        linkedin_headline.set(profile.get("linkedin_headline", ""))
        years_of_experience.set(profile.get("years_of_experience", ""))
        notice_period.set(profile.get("notice_period", ""))
        current_ctc.set(profile.get("current_ctc", ""))
        desired_salary.set(profile.get("desired_salary", ""))
        linkedin.set(profile.get("linkedin", ""))
        website.set(profile.get("website", ""))
        
        # Job Search
        if search_terms_widget:
            search_terms_widget.set_selected(profile.get("search_terms", []))
        search_location.set(profile.get("search_location", ""))
        switch_number.set(str(profile.get("switch_number", 15)))
        
        # Filters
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
        
        # Related Settings
        pause_after_filters.set(profile.get("pause_after_filters", True))
        
        # Skip Irrelevant Jobs
        security_clearance.set(profile.get("security_clearance", False))
        did_masters.set(profile.get("did_masters", True))
        current_experience.set(str(profile.get("current_experience", 5)))
        
        # Equal Employment Questions
        ethnicity.set(profile.get("ethnicity", ""))
        gender.set(profile.get("gender", ""))
        require_visa.set(profile.get("require_visa", ""))
        us_citizenship.set(profile.get("us_citizenship", ""))
        veteran_status.set(profile.get("veteran_status", ""))
        disability_status.set(profile.get("disability_status", ""))

    def save_profile():
        # Validate before saving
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
            if not var.get().strip():
                missing_fields.append(name)
        
        # Check LinkedIn Summary and Cover Letter
        if not linkedin_summary_text.get("1.0", tk.END).strip():
            missing_fields.append("LinkedIn Summary")
        if not cover_letter_text.get("1.0", tk.END).strip():
            missing_fields.append("Cover Letter")
        
        # Check search terms (multi-select, min 2 selections)
        if search_terms_widget:
            selected_terms = search_terms_widget.get_selected()
            if len(selected_terms) < 2:
                missing_fields.append("Search Terms (need at least 2)")
        
        # Validate switch_number is a number
        if switch_number.get() and not switch_number.get().isdigit():
            missing_fields.append("Switch After Applications (must be a number)")
        
        # Validate current_experience is a number
        if current_experience.get() and not current_experience.get().lstrip('-').isdigit():
            missing_fields.append("Current Experience (must be a number)")
        
        if missing_fields:
            messagebox.showerror("Validation Error", 
                               f"Please fill in the following required fields:\n\n• " + "\n• ".join(missing_fields))
            return False
        
        return True

    # ---------------- SUBMIT ----------------
    def submit():
        if not validate_required_fields():
            return

        data.update(collect_data())
        save_last_profile(load_last_profile_path() or "")
        root.destroy()

    # ---------------- BOTTOM BUTTONS ----------------
    # Create button container in the bottom frame
    button_container = ttk.Frame(bottom_frame, padding=10)
    button_container.pack(fill="x")
    
    # Center the buttons
    center_frame = ttk.Frame(button_container)
    center_frame.pack(expand=True)
    
    ttk.Button(center_frame, text="📂 Load Profile", command=load_profile, width=20).pack(side="left", padx=10)
    ttk.Button(center_frame, text="💾 Save Profile", command=save_profile, width=20).pack(side="left", padx=10)
    ttk.Button(center_frame, text="🚀 SUBMIT & START APPLYING", command=submit, width=25).pack(side="left", padx=10)

    # ---------------- AUTO LOAD LAST PROFILE ----------------
    last_profile = load_last_profile_path()
    if last_profile:
        load_profile(last_profile)

    # ---------------- INITIAL UPDATE ----------------
    update_scroll_region()

    # ---------------- SAFE EXIT ----------------
    root.protocol(
        "WM_DELETE_WINDOW",
        lambda: (_ for _ in ()).throw(SystemExit("User closed configuration popup"))
    )

    root.mainloop()
    return data
'''
Author:     Jay Verma
LinkedIn:   https://www.linkedin.com/in/jayverma1/

Copyright (C) 2026 Jay Verma
'''

import os
from modules.helpers import make_directories, critical_error_log, print_lg
from config.settings import *
from config.questions import default_resume_path

from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

try:
    import undetected_chromedriver as uc
except Exception:
    uc = None  # allow fallback

try:
    # ---------------- DIRECTORIES ----------------
    make_directories([
        file_name,
        failed_file_name,
        logs_folder_path + "/screenshots",
        default_resume_path,
        generated_resume_path + "/temp"
    ])

    # ---------------- SINGLE PERSISTENT PROFILE ----------------
    PROFILE_DIR = os.path.join(os.getcwd(), "chrome_profile")
    os.makedirs(PROFILE_DIR, exist_ok=True)

    print_lg("Starting Chrome with single persistent profile…")

    # ---------------- OPTIONS ----------------
    options = Options()
    options.binary_location = PORTABLE_CHROME_PATH

    # Single persistent profile
    options.add_argument(f"--user-data-dir={PROFILE_DIR}")
    options.add_argument("--profile-directory=Default")
    options.add_argument("--no-first-run")
    options.add_argument("--no-default-browser-check")

    if safe_mode:
        print_lg("SAFE MODE: Using isolated persistent profile.")

    if run_in_background:
        options.add_argument("--headless=new")

    if disable_extensions:
        options.add_argument("--disable-extensions")

    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)

    # ---------------- DRIVER START ----------------
    driver = None

    if stealth_mode and uc is not None:
        try:
            print_lg("Attempting STEALTH mode (undetected-chromedriver)…")
            uc_options = uc.ChromeOptions()
            uc_options.binary_location = PORTABLE_CHROME_PATH

            # Same persistent profile
            uc_options.add_argument(f"--user-data-dir={PROFILE_DIR}")
            uc_options.add_argument("--profile-directory=Default")
            uc_options.add_argument("--no-first-run")
            uc_options.add_argument("--no-default-browser-check")

            if run_in_background:
                uc_options.add_argument("--headless=new")

            driver = uc.Chrome(options=uc_options)
            print_lg("Stealth mode started successfully.")

        except Exception as uc_error:
            print_lg("Stealth mode failed. Falling back to normal Chrome.")
            critical_error_log("UC failed", uc_error)
            driver = None

    # -------- FALLBACK (ALWAYS WORKS) --------
    if driver is None:
        print_lg("Starting normal Selenium Chrome.")
        driver = webdriver.Chrome(options=options)

    # ---------------- POST SETUP ----------------
    driver.maximize_window()
    wait = WebDriverWait(driver, 5)
    actions = ActionChains(driver)

except Exception as e:
    msg = (
        "Chrome failed to start.\n\n"
        "Checklist:\n"
        "1. Close ALL Chrome / GoogleChromePortable processes\n"
        "2. Verify PORTABLE_CHROME_PATH exists\n"
        "3. Do NOT open Chrome manually while script runs\n"
        "4. Profile folder must not be locked\n"
    )

    print_lg(msg)
    critical_error_log("Open Chrome Failure", e)

    try:
        driver.quit()
    except Exception:
        pass

    raise

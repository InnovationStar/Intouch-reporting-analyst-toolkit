# InTouch — Reporting Analyst Universal Toolkit

**Created & Coded by:** Yasser ELmorsy (Reporting Analyst — InTouch)  
**GitHub:** [@InnovationStar](https://github.com)  
**Repository:** [Intouch-reporting-analyst-toolkit](https://github.com)  
**Contact:** [sys4dmini@gmail.com](mailto:sys4dmini@gmail.com)  
**Edition:** v5.3 Auto-Versioning & AES-256 Hardened Suite

---

## Executive Overview
The **InTouch Reporting Analyst Toolkit** is an all-in-one desktop data preparation, auditing, and workbook security suite built specifically for **Reporting Analysts** and **Power BI Developers**. It eliminates repetitive manual Excel cleanup, exposes hidden worksheets, prevents Power BI refresh errors, and unlocks restricted spreadsheets in seconds.

### Key Business Benefits
* **Zero Power BI Refresh Errors:** Automatically removes invisible whitespace, blank rows, duplicate records, and inconsistent headers that break DAX relationships.
* **Full Hidden-Tab Visibility:** Detects and exposes `Hidden` and `VeryHidden` worksheets that standard tools miss.
* **Flexible Output Control:** Lets you choose whether to strip files down to fast plain values for Power BI or preserve complex Excel formulas and corporate formatting.
* **Auto-Versioning File Protection:** Automatically saves `_v2`, `_v3`, etc. if a target file is currently open in Excel—preventing file-lock crashes.
* **AES-256-GCM Hardened Security:** Protects user credentials and license states with hardware-bound authenticated encryption.

---

## Core Modules

### 01 • Data Health Audit & Smart Triage
* **What It Does:** Scans `.xlsx`, `.xlsm`, `.xls`, and `.csv` files across all visible, `Hidden`, and `VeryHidden` tabs to evaluate data quality before loading into Power BI.
* **Benefits:** Instantly spots missing values, duplicate rows, whitespace padding, messy column headers, and workbook/sheet protection locks.
* **Smart Post-Audit Triage:** Export an organized `.txt` audit report or forward the exact same file straight into the recommended repair module via `cmd >`.

### 02 • Power BI Auto-Cleaner
* **What It Does:** Standardizes messy spreadsheets into clean, structured workbooks while automatically unhiding all hidden and `VeryHidden` tabs.
* **Benefits:** Trims leading/trailing spaces without corrupting `=FORMULAS`, standardizes column headers, and eliminates duplicate or empty trailing rows while keeping your original file untouched.

### 03 • Universal File Merger
* **What It Does:** Combines all Excel and CSV files inside a selected folder (including hidden worksheets) into a single master workbook (`MERGED_MASTER.xlsx`).
* **Benefits:** Replaces manual copy-pasting across monthly or regional exports and injects `Source_File` and `Source_Sheet` columns for full data traceability.

### 04 • Workbook Splitter
* **What It Does:** Divides a master worksheet into separate individual Excel workbooks grouped by any chosen column (e.g., Region, Department, Manager, or Account).
* **Benefits:** Automates report distribution to individual stakeholders in seconds while preserving headers, formulas, and styling.

### 05 • Excel Vault & Password Recovery
* **Mode 1 — Protect Workbook:** Locks all worksheets and workbook structure with a password before external sharing.
* **Mode 2 — Instant Unprotect & Auto-Unhide:** Strips sheet-edit and workbook-structure XML locks while exposing hidden tabs—preserving 100% of formulas and formatting without needing a password.
* **Mode 3 — Forgotten File-Open Password Recovery:** Recovers forgotten file-open encryption passwords via built-in smart dictionary, custom `.txt` wordlist, or online wordlist source.

---

## Output Fidelity Modes
When exporting cleaned, merged, or split Excel files via `cmd >`, choose the output structure that fits your workflow:
1. **Plain Values Only:** Fastest mode. Converts formulas into static calculated values and strips styling—ideal for Power BI data models.
2. **Keep Formulas Only:** Preserves all `=FORMULA` expressions while removing heavy cell colors and borders.
3. **Keep Formatting Only:** Converts formulas to static values while keeping original fonts, colors, borders, and number formats.
4. **Keep Formulas & Formatting:** Full fidelity. Preserves both `=FORMULAS` and visual styling.

---

## Quick Start & Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd Intouch-reporting-analyst-toolkit
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application:**
   ```bash
   python analyst_toolkit.py
   ```

---

## Interactive Terminal Commands
Type any of these commands into the bottom **`cmd >`** bar anytime:
* `help` or `?` — Display the full documentation guide.
* `inspect ?` / `clean ?` / `merge ?` / `split ?` / `vault ?` — View module-specific instructions.
* `modes ?` — Compare the 4 Output Fidelity Modes.
* `changelog ?` — View version release notes.

---

## Version History & Release Notes
* **v5.3:** Added automatic output file versioning (`_v2`, `_v3`) across all tools when an output Excel file is already open.
* **v5.2:** Upgraded local credential & license storage to AES-256-GCM hardware-bound encryption with anti-reset shadow mirror, plus rich Markdown rendering for README and terminal help.
* **v5.1:** Added interactive GitHub-style README modal on Login, terminal README viewer, and contextual `<feature> ?` command help.
* **v5.0:** Added Smart Post-Audit Triage (`.txt` report export + 1-click auto-routing to recommended repair module) and extended Fidelity Modes to Merger and Splitter.
* **v4.3:** Added 4 Output Fidelity Modes (Plain Values, Formulas Only, Formatting Only, Full Fidelity) and bounded cell scanning for large multi-sheet workbooks.
* **v4.1:** Added automatic unhiding of `Hidden` and `VeryHidden` tabs across cleaner and vault outputs.
* **v4.0:** Introduced interactive `cmd >` multi-sheet selector, hidden-sheet reader, and Excel Vault (Protect, XML Unprotect, Wordlist Recovery).
* **v3.1:** Added live streaming hacker execution terminal and multi-threaded background processing.
* **v3.0:** Integrated user authentication and cryptographic license verification portal.
* **v2.0:** Added InTouch vector branding, live theme switcher (InTouch Dark, InTouch Light, Midnight Pro), and responsive card layout.
* **v1.0:** Initial release of core data audit, Power BI cleaner, folder merger, and workbook splitter utilities.

---

## License & Contact
Created & Coded by **Yasser ELmorsy — Reporting Analyst** ([@InnovationStar](https://github.com))  
Email: [sys4dmini@gmail.com](mailto:sys4dmini@gmail.com)  
Copyright © 2026 **InTouch**. All Rights Reserved.

"""
InTouch — Reporting Analyst Toolkit Core Engine (AES-256 Hardened)
Created & Coded by: Yasser ELmorsy | Reporting Analyst
Copyright (c) 2026 Yasser ELmorsy — InTouch. All Rights Reserved.
"""

import os
import re
import uuid
import base64
import hashlib
import hmac
import json
import zipfile
import warnings
import xml.etree.ElementTree as ET
from copy import copy
from datetime import datetime
from pathlib import Path
import pandas as pd
import openpyxl
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

warnings.filterwarnings("ignore", category=UserWarning, module="openpyxl")

VAULT_FILE = Path.home() / "Documents" / ".intouch_analyst_vault.dat"
SHADOW_VAULT = Path(os.environ.get("LOCALAPPDATA", Path.home())) / ".intouch_sys_cache.dat"
MASTER_SECRET = b"InTouch#YasserELmorsy@2026!HardCryptoSalt_9941"

THEMES = {
    "InTouch Dark": {
        "bg": "#0f1713", "header_bg": "#15211b", "card_bg": "#192820",
        "card_hover": "#22362b", "text": "#f3f4f6", "subtext": "#9ca3af",
        "accent": "#4ade58", "console_bg": "#0a0f0c", "console_fg": "#d1fae5",
        "border": "#263b30", "footer_bg": "#0a0f0c",
    },
    "InTouch Light": {
        "bg": "#f4f7f5", "header_bg": "#ffffff", "card_bg": "#ffffff",
        "card_hover": "#e8f5ec", "text": "#111827", "subtext": "#4b5563",
        "accent": "#22b14c", "console_bg": "#111827", "console_fg": "#ecfdf5",
        "border": "#d1dbd5", "footer_bg": "#e5ece8",
    },
    "Midnight Pro": {
        "bg": "#0f172a", "header_bg": "#1e293b", "card_bg": "#1e293b",
        "card_hover": "#334155", "text": "#f8fafc", "subtext": "#94a3b8",
        "accent": "#38bdf8", "console_bg": "#090d16", "console_fg": "#e2e8f0",
        "border": "#334155", "footer_bg": "#090d16",
    },
}

FIDELITY_MODES = {
    "1": "Plain Values Only (Best for Power BI)",
    "2": "Keep Formulas Only (Raw Clean Grid)",
    "3": "Keep Formatting Only (Values + Styles)",
    "4": "Keep Formulas & Formatting (Full Fidelity)",
}

HACKER_LOGS = {
    "audit": [
        "[INIT] Spawning quantum pandas mainframe...",
        "[SCAN] Scanning visible, hidden, and veryHidden XML worksheet nodes...",
        "[X-RAY] Interrogating NULLs, whitespace, duplicates & protection locks...",
        "[DIAG] Running damage assessment heuristics...",
    ],
    "clean": [
        "[ROOT] Engaging multi-sheet stealth sanitization protocol...",
        "[UNHIDE] Exposing all hidden & veryHidden tabs to daylight...",
        "[WIPE] Vaporizing trailing spaces without touching =FORMULAS...",
        "[BUILD] Compiling .xlsx output per selected fidelity mode...",
    ],
    "merge": [
        "[NET] Establishing neural link across all target workbooks & tabs...",
        "[SYNC] Absorbing visible & hidden worksheets into the hive mind...",
        "[FUSE] Welding schemas together with Source_File & Source_Sheet tags...",
    ],
    "split": [
        "[FORK] Activating multi-threaded data mitosis engine...",
        "[SLICE] Partitioning dataset into isolated stakeholder workbooks...",
    ],
    "vault": [
        "[CRYPTO] Initializing InTouch Excel Vault & OpenXML Unpacker...",
        "[BYPASS] Neutralizing sheetProtection, workbookProtection & hidden states...",
    ],
}

# =============================================================================
# AES-256-GCM HARDWARE-BOUND ENCRYPTED VAULT ENGINE
# =============================================================================
def hash_password(password: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), MASTER_SECRET, 120_000).hex()

def _derive_vault_key() -> bytes:
    """Derives a 256-bit AES key bound to MASTER_SECRET + this specific Windows PC."""
    machine_fingerprint = f"{uuid.getnode()}:{os.environ.get('COMPUTERNAME', 'PC')}".encode("utf-8")
    return hashlib.pbkdf2_hmac("sha256", MASTER_SECRET, machine_fingerprint, 200_000, dklen=32)

def _encrypt_vault_bytes(data: dict) -> bytes:
    aes = AESGCM(_derive_vault_key())
    nonce = os.urandom(12)
    plaintext = json.dumps(data, separators=(",", ":")).encode("utf-8")
    ciphertext = aes.encrypt(nonce, plaintext, b"InTouchVaultHeader_v2")
    return base64.b64encode(nonce + ciphertext)

def _decrypt_vault_bytes(raw_b64: bytes) -> dict:
    blob = base64.b64decode(raw_b64)
    nonce, ciphertext = blob[:12], blob[12:]
    aes = AESGCM(_derive_vault_key())
    plaintext = aes.decrypt(nonce, ciphertext, b"InTouchVaultHeader_v2")
    return json.loads(plaintext.decode("utf-8"))

def load_vault() -> dict:
    """Loads & decrypts AES-256-GCM vault; blocks tampering or trial-reset deletion."""
    primary_data = None
    shadow_data = None

    for target, slot in [(VAULT_FILE, "primary"), (SHADOW_VAULT, "shadow")]:
        if target.exists():
            try:
                parsed = _decrypt_vault_bytes(target.read_bytes())
                if slot == "primary":
                    primary_data = parsed
                else:
                    shadow_data = parsed
            except Exception:
                return {"users": {}, "_tampered": True}

    if primary_data is None and shadow_data is None:
        default_data = {
            "users": {
                "yasser.elmorsy": {
                    "password_hash": hash_password("InTouch2026!"),
                    "license_key": "",
                    "runs_used": 0,
                    "last_seen": datetime.utcnow().strftime("%Y-%m-%d"),
                }
            }
        }
        save_vault(default_data)
        return default_data

    base = primary_data or shadow_data
    other = shadow_data or primary_data
    for u, rec in other.get("users", {}).items():
        if u not in base["users"]:
            base["users"][u] = rec
        else:
            base["users"][u]["runs_used"] = max(
                int(base["users"][u].get("runs_used", 0)),
                int(rec.get("runs_used", 0)),
            )
            base["users"][u]["last_seen"] = max(
                base["users"][u].get("last_seen", "1970-01-01"),
                rec.get("last_seen", "1970-01-01"),
            )
    return base

def save_vault(data: dict):
    """Encrypts and writes both primary and shadow vaults."""
    encrypted_blob = _encrypt_vault_bytes(data)
    VAULT_FILE.write_bytes(encrypted_blob)
    try:
        SHADOW_VAULT.write_bytes(encrypted_blob)
    except Exception:
        pass

def verify_and_consume_license(username: str, license_key: str, user_record: dict):
    username = username.strip().lower()
    key = license_key.strip()
    if not key.startswith("INTOUCH-") or key.count("-") != 2:
        return False, "Invalid license key format."

    _, b64_payload, provided_sig = key.split("-")
    expected_sig = hmac.new(MASTER_SECRET, b64_payload.encode("utf-8"), hashlib.sha256).hexdigest()[:24].upper()
    if not hmac.compare_digest(provided_sig, expected_sig):
        return False, "License signature verification failed (Tampered or Fake Key)."

    try:
        padded = b64_payload + "=" * (-len(b64_payload) % 4)
        payload = json.loads(base64.urlsafe_b64decode(padded).decode("utf-8"))
    except Exception:
        return False, "Corrupted license payload."

    if payload.get("u") != username:
        return False, f"License locked to '{payload.get('u')}', not '{username}'."

    today_str = datetime.utcnow().strftime("%Y-%m-%d")
    if today_str < user_record.get("last_seen", today_str):
        return False, "System clock rollback detected."

    # =========================================================================
    # [RESERVED FOR FUTURE ONLINE DATABASE VALIDATION]
    # import requests
    # resp = requests.post("https://your-domain.com", json={"u": username, "k": key}, timeout=5)
    # =========================================================================

    ltype = payload.get("t")
    if ltype == "LIFETIME":
        user_record["last_seen"] = today_str
        return True, "LIFETIME LICENSE"
    elif ltype in ("TIME_DAYS", "TRIAL_DAYS"):
        exp_str = payload.get("exp")
        if today_str > exp_str:
            return False, f"License expired on {exp_str}."
        days_left = (datetime.strptime(exp_str, "%Y-%m-%d") - datetime.strptime(today_str, "%Y-%m-%d")).days
        user_record["last_seen"] = today_str
        return True, f"{'TRIAL' if ltype == 'TRIAL_DAYS' else 'SUBSCRIPTION'} ({days_left}d left • Exp: {exp_str})"
    elif ltype == "TRIAL_USES":
        max_uses = int(payload.get("max", 0))
        used = int(user_record.get("runs_used", 0))
        if used >= max_uses:
            return False, f"Trial limit reached ({used}/{max_uses} runs used)."
        user_record["runs_used"] = used + 1
        user_record["last_seen"] = today_str
        return True, f"TRIAL ({used + 1}/{max_uses} runs used)"
    return False, "Unknown license tier."

# =============================================================================
# EXCEL HELPERS (BOUNDED FAST CLEANER, FIDELITY MODES, AUTO-UNHIDE & VAULT)
# =============================================================================
def copy_cell_style(src_cell, dst_cell):
    if src_cell.has_style:
        dst_cell.font = copy(src_cell.font)
        dst_cell.fill = copy(src_cell.fill)
        dst_cell.border = copy(src_cell.border)
        dst_cell.alignment = copy(src_cell.alignment)
        dst_cell.number_format = src_cell.number_format

def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.dropna(how="all", axis=0, inplace=True)
    df.dropna(how="all", axis=1, inplace=True)
    df.columns = [str(c).strip().replace(" ", "_") for c in df.columns]
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].astype(str).str.strip().replace("nan", pd.NA)
    df.drop_duplicates(inplace=True)
    return df
def get_safe_output_path(desired_path: Path) -> Path:
    """If desired_path is open/locked in Excel, returns _v2, _v3, etc. automatically."""
    if not desired_path.exists():
        return desired_path
    try:
        with open(desired_path, "ab"):
            return desired_path
    except PermissionError:
        counter = 2
        while True:
            candidate = desired_path.parent / f"{desired_path.stem}_v{counter}{desired_path.suffix}"
            if not candidate.exists():
                return candidate
            try:
                with open(candidate, "ab"):
                    return candidate
            except PermissionError:
                counter += 1

def process_clean_workbook(path: Path, selected_names: list, sheet_states: dict, mode: str, out_path: Path):
    """Fast multi-sheet cleaner with bounded cell scanning (prevents 1M-row hangs)."""
    unhidden_count = 0
    lines = []

    if path.suffix.lower() == ".csv" or mode == "1":
        sheets = {"CSV_Data": pd.read_csv(path)} if path.suffix.lower() == ".csv" else pd.read_excel(path, sheet_name=selected_names, engine="openpyxl")
        with pd.ExcelWriter(out_path, engine="openpyxl") as writer:
            for s_name, df in sheets.items():
                orig_r, orig_c = df.shape
                cleaned = clean_dataframe(df)
                safe_s = str(s_name)[:31]
                cleaned.to_excel(writer, sheet_name=safe_s, index=False)
                ws = writer.book[safe_s]
                was_hidden = sheet_states.get(s_name, "visible") != "visible"
                ws.sheet_state = "visible"
                if was_hidden:
                    unhidden_count += 1
                lines.append(f"• [{safe_s}]{' [UNHIDDEN]' if was_hidden else ''}: {orig_r:,}x{orig_c} -> {cleaned.shape[0]:,}x{cleaned.shape[1]}")

    elif mode == "2":
        wb_src = openpyxl.load_workbook(path, read_only=True, data_only=False)
        wb_out = openpyxl.Workbook(write_only=True)
        for s_name in selected_names:
            ws_src = wb_src[s_name]
            was_hidden = sheet_states.get(s_name, "visible") != "visible"
            if was_hidden:
                unhidden_count += 1
            safe_s = str(s_name)[:31]
            ws_new = wb_out.create_sheet(title=safe_s)
            ws_new.sheet_state = "visible"
            trimmed = 0
            for row in ws_src.iter_rows(values_only=True):
                if not any(v is not None for v in row):
                    continue
                new_row = []
                for val in row:
                    if isinstance(val, str) and not val.startswith("="):
                        s = val.strip()
                        if s != val:
                            trimmed += 1
                        new_row.append(s if s != "" else None)
                    else:
                        new_row.append(val)
                ws_new.append(new_row)
            lines.append(f"• [{safe_s}]{' [UNHIDDEN]' if was_hidden else ''}: Formulas kept • {trimmed:,} cells trimmed • Styles stripped")
        wb_out.save(out_path)
        wb_src.close()

    elif mode in ("3", "4"):
        keep_formulas = (mode == "4")
        wb = openpyxl.load_workbook(path, data_only=(not keep_formulas))
        for s in list(wb.sheetnames):
            if s not in selected_names:
                del wb[s]
        for s_name in selected_names:
            ws = wb[s_name]
            was_hidden = getattr(ws, "sheet_state", "visible") != "visible"
            ws.sheet_state = "visible"
            if was_hidden:
                unhidden_count += 1

            max_r = min(ws.max_row or 1, 250_000)
            max_c = min(ws.max_column or 1, 500)
            trimmed = 0
            last_populated_row = 1

            for r_idx in range(1, max_r + 1):
                row_has_data = False
                for c_idx in range(1, max_c + 1):
                    val = ws.cell(row=r_idx, column=c_idx).value
                    if val is not None:
                        row_has_data = True
                        if isinstance(val, str) and not val.startswith("="):
                            s = val.strip()
                            if s != val:
                                ws.cell(row=r_idx, column=c_idx).value = s
                                trimmed += 1
                if row_has_data:
                    last_populated_row = r_idx

            if ws.max_row > last_populated_row:
                ws.delete_rows(last_populated_row + 1, ws.max_row - last_populated_row)

            lines.append(f"• [{s_name}]{' [UNHIDDEN]' if was_hidden else ''}: {'Formulas+Styles' if keep_formulas else 'Styles only'} • {trimmed:,} cells trimmed")
        wb.save(out_path)
        wb.close()

    return unhidden_count, lines

def xml_unprotect_and_unhide(src_path: Path, out_path: Path):
    """Strips sheetProtection, workbookProtection, and unhides all hidden/veryHidden sheets."""
    stripped_count = 0
    unhidden_count = 0
    with zipfile.ZipFile(src_path, "r") as zin, zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            content = zin.read(item.filename)
            if item.filename.startswith("xl/worksheets/sheet") and item.filename.endswith(".xml"):
                xml_text = content.decode("utf-8")
                if "sheetProtection" in xml_text:
                    root_xml = ET.fromstring(xml_text)
                    for elem in list(root_xml):
                        if elem.tag.endswith("sheetProtection"):
                            root_xml.remove(elem)
                            stripped_count += 1
                    content = ET.tostring(root_xml, encoding="utf-8", xml_declaration=True)
            elif item.filename == "xl/workbook.xml":
                root_xml = ET.fromstring(content.decode("utf-8"))
                mod = False
                for elem in list(root_xml):
                    if elem.tag.endswith("workbookProtection"):
                        root_xml.remove(elem)
                        stripped_count += 1
                        mod = True
                for elem in root_xml.iter():
                    if elem.tag.endswith("sheet") and elem.attrib.get("state") in ("hidden", "veryHidden"):
                        del elem.attrib["state"]
                        unhidden_count += 1
                        mod = True
                if mod:
                    content = ET.tostring(root_xml, encoding="utf-8", xml_declaration=True)
            zout.writestr(item, content)
    return stripped_count, unhidden_count

# =============================================================================
# GITHUB-STYLE INTERACTIVE README & RICH TEXT RENDERER
# =============================================================================
README_SECTIONS = {
    "overview": """# INTOUCH — REPORTING ANALYST UNIVERSAL TOOLKIT
**Created & Coded by:** Yasser ELmorsy (Reporting Analyst — InTouch)  
**Edition:** v5.2 AES-256 Hardened & Rich Documentation Suite  

### Executive Overview
The **InTouch Reporting Analyst Toolkit** is an all-in-one desktop data preparation, auditing, and workbook security suite built specifically for Reporting Analysts and Power BI developers. It eliminates repetitive manual Excel cleanup, prevents Power BI refresh failures, and unlocks restricted or hidden spreadsheets in seconds.

### Key Business Benefits
* **Zero Power BI Refresh Errors:** Automatically removes invisible whitespace, blank rows, duplicate records, and inconsistent headers that break DAX relationships.
* **Full Hidden-Tab Visibility:** Detects and exposes `Hidden` and `VeryHidden` worksheets that standard tools miss.
* **Flexible Output Control:** Lets you choose whether to strip files down to fast plain values for Power BI or preserve complex Excel formulas and corporate formatting.
* **Non-Freezing Multi-Threaded Engine:** Processes large multi-sheet workbooks in the background while keeping you informed via a live execution terminal.""",

    "audit": """## 01 • Data Health Audit & Smart Triage
**Commands:** `audit ?` | `inspect ?` | `triage ?`

### What It Does
Scans any Excel (`.xlsx`, `.xls`) or `.csv` file across all visible and hidden tabs to evaluate data quality before you load it into Power BI or share it with stakeholders.

### Key Benefits
* Instantly spots missing values, duplicate rows, trailing spaces, messy column headers, and workbook/sheet protection locks.
* **Smart Damage Triage:** Automatically diagnoses detected issues and lets you export an organized `.txt` audit report or forward the exact same file straight into the recommended repair tool with one click.

### How to Use
1. Click **01 • Data Health Audit & Smart Triage** and select your file.
2. If the workbook has multiple tabs, enter the sheet number(s) (or `0` for all) in `cmd >`.
3. Review the diagnostic report, then choose `1` to export a `.txt` summary or `2` to auto-route the file to the recommended fix.""",

    "clean": """## 02 • Power BI Auto-Cleaner
**Commands:** `clean ?` | `cleaner ?` | `pbi ?`

### What It Does
Standardizes messy spreadsheets into clean, structured workbooks while automatically unhiding all hidden and `VeryHidden` tabs.

### Key Benefits
* Trims leading/trailing spaces without corrupting `=FORMULAS`.
* Standardizes column headers (`snake_case`) and eliminates duplicate rows and empty trailing rows.
* Saves a brand-new `*_CLEANED_PBI.xlsx` copy so your original raw file stays untouched.

### How to Use
1. Click **02 • Power BI Auto-Cleaner** and pick your file.
2. Choose which worksheets to process in `cmd >` (`0` for all tabs).
3. Select your **Output Fidelity Mode** (`1` Plain Values, `2` Formulas Only, `3` Formatting Only, or `4` Formulas & Formatting).""",

    "merge": """## 03 • Universal File Merger
**Commands:** `merge ?` | `merger ?` | `combine ?`

### What It Does
Combines all `.xlsx`, `.xlsm`, and `.csv` files inside a selected folder (including all hidden worksheets) into a single master workbook (`MERGED_MASTER.xlsx`).

### Key Benefits
* Replaces hours of manual copy-pasting across monthly or regional exports.
* Automatically injects `Source_File` and `Source_Sheet` columns so every row stays traceable back to its origin.

### How to Use
1. Click **03 • Universal File Merger** and select the folder containing your spreadsheets.
2. Choose your **Output Fidelity Mode** (`1` through `4`) in `cmd >`.""",

    "split": """## 04 • Workbook Splitter
**Commands:** `split ?` | `splitter ?`

### What It Does
Divides a master worksheet into separate individual Excel workbooks grouped by any column you choose (such as Region, Department, Account, or Manager).

### Key Benefits
* Automates report distribution to individual team leads or stakeholders in seconds.
* Preserves headers, formulas, and corporate styling when using Fidelity Modes `2`, `3`, or `4`.

### How to Use
1. Click **04 • Workbook Splitter** and select your master file.
2. Pick the target worksheet number in `cmd >`, then type the exact column name to split by.
3. Choose your **Output Fidelity Mode** (`1` through `4`). All files save neatly inside a `*_SPLIT` folder.""",

    "vault": """## 05 • Excel Vault & Password Recovery
**Commands:** `vault ?` | `password ?` | `unprotect ?` | `unlock ?`

### What It Does
A complete workbook security and recovery suite for managing sheet/structure locks and recovering forgotten file-open passwords.

### Key Benefits
* **Mode 1 (Protect):** Locks all worksheets and workbook structure with a password before external sharing.
* **Mode 2 (Instant Unprotect & Unhide):** Removes sheet-edit and workbook-structure locks while unhiding all hidden tabs—without needing a password and with 100% of formulas/formatting preserved.
* **Mode 3 (Password Recovery):** Recovers forgotten file-open encryption passwords using a built-in smart dictionary, a custom `.txt` wordlist, or an online wordlist source.

### How to Use
1. Click **05 • Excel Vault & Password Recovery** and pick your `.xlsx` or `.xlsm` file.
2. Enter `1` (Protect), `2` (Unprotect & Unhide), or `3` (Recover File-Open Password) in `cmd >`.""",

    "modes": """## Output Fidelity Modes Explained
**Commands:** `modes ?` | `fidelity ?` | `format ?`

When exporting cleaned, merged, or split Excel files, you can choose how the output is structured:
* **[1] Plain Values Only:** Fastest mode. Converts formulas into static calculated values and strips styling—ideal for Power BI data models.
* **[2] Keep Formulas Only:** Preserves all `=FORMULA` expressions while removing heavy cell colors and borders.
* **[3] Keep Formatting Only:** Converts formulas to static values while keeping original fonts, colors, borders, and number formats.
* **[4] Keep Formulas & Formatting:** Full fidelity. Preserves both `=FORMULAS` and visual styling.""",

    "changelog": """## Version History & Release Notes
* **v5.2 (Current):** Upgraded local credential & license storage to AES-256-GCM hardware-bound encryption with anti-reset shadow mirror, plus rich Markdown rendering for README and terminal help.
* **v5.1:** Added interactive GitHub-style README modal on Login, terminal README viewer, and contextual `<feature> ?` command help.
* **v5.0:** Added Smart Post-Audit Triage (`.txt` report export + 1-click auto-routing to recommended repair module) and extended Fidelity Modes to Merger and Splitter.
* **v4.3:** Added 4 Output Fidelity Modes (Plain Values, Formulas Only, Formatting Only, Full Fidelity) and bounded cell scanning for large multi-sheet workbooks.
* **v4.1:** Added automatic unhiding of `Hidden` and `VeryHidden` tabs across cleaner and vault outputs.
* **v4.0:** Introduced interactive `cmd >` multi-sheet selector, hidden-sheet reader, and Excel Vault (Protect, XML Unprotect, Wordlist Recovery).
* **v3.1:** Added live streaming hacker execution terminal and multi-threaded background processing.
* **v3.0:** Integrated user authentication and cryptographic license verification portal.
* **v2.0:** Added InTouch vector branding, live theme switcher (InTouch Dark, InTouch Light, Midnight Pro), and responsive card layout.
* **v1.0:** Initial release of core data audit, Power BI cleaner, folder merger, and workbook splitter utilities."""
}

HELP_ALIASES = {
    "overview": "overview", "intro": "overview", "about": "overview",
    "audit": "audit", "inspect": "audit", "inspection": "audit", "triage": "audit", "01": "audit",
    "clean": "clean", "cleaner": "clean", "pbi": "clean", "02": "clean",
    "merge": "merge", "merger": "merge", "combine": "merge", "03": "merge",
    "split": "split", "splitter": "split", "04": "split",
    "vault": "vault", "password": "vault", "unprotect": "vault", "unlock": "vault", "protect": "vault", "05": "vault",
    "modes": "modes", "fidelity": "modes", "format": "modes", "formula": "modes",
    "changelog": "changelog", "version": "changelog", "versions": "changelog", "history": "changelog",
}

def get_readme_text(topic: str = "all") -> str:
    clean_topic = topic.lower().replace("?", "").strip()
    if clean_topic in ("", "all", "help", "readme"):
        ordered = ["overview", "audit", "clean", "merge", "split", "vault", "modes", "changelog"]
        divider = "\n===\n"
        return divider.join(README_SECTIONS[k] for k in ordered)
    key = HELP_ALIASES.get(clean_topic)
    if key:
        return README_SECTIONS[key]
    available = ", ".join(sorted(set(HELP_ALIASES.values())))
    return f"[HELP] Unknown topic '{clean_topic}'. Available topics:\n  {available}\nType '<topic> ?' (e.g. 'inspect ?') or 'help' for the full README."

def render_rich_readme(widget, md_text: str, accent: str = "#4ade58", fg: str = "#e5e7eb", sub: str = "#9ca3af"):
    """Parses Markdown (#, ##, ###, **bold**, `code`, * bullets) into styled Tkinter tags."""
    widget.tag_config("h1", font=("Segoe UI", 15, "bold"), foreground=accent, spacing1=6, spacing3=4)
    widget.tag_config("h2", font=("Segoe UI", 12, "bold"), foreground=accent, spacing1=10, spacing3=3)
    widget.tag_config("h3", font=("Segoe UI", 10, "bold"), foreground="#38bdf8", spacing1=6, spacing3=2)
    widget.tag_config("body", font=("Segoe UI", 10), foreground=fg, spacing1=1, spacing3=2)
    widget.tag_config("bold", font=("Segoe UI", 10, "bold"), foreground="#ffffff")
    widget.tag_config("code", font=("Consolas", 9, "bold"), foreground="#fbbf24", background="#15211b")
    widget.tag_config("divider", font=("Consolas", 8), foreground="#263b30", spacing1=6, spacing3=6)

    token_pattern = re.compile(r"(\*\*.*?\*\*|`.*?`)")

    def insert_inline(line_text: str, base_tag: str = "body"):
        for part in token_pattern.split(line_text):
            if not part:
                continue
            if part.startswith("**") and part.endswith("**"):
                widget.insert("end", part[2:-2], ("bold",))
            elif part.startswith("`") and part.endswith("`"):
                widget.insert("end", f" {part[1:-1]} ", ("code",))
            else:
                widget.insert("end", part, (base_tag,))
        widget.insert("end", "\n", (base_tag,))

    for raw_line in md_text.splitlines():
        line = raw_line.rstrip()
        if line.startswith("==="):
            widget.insert("end", "─" * 78 + "\n", ("divider",))
        elif line.startswith("# "):
            widget.insert("end", line[2:].strip() + "\n", ("h1",))
        elif line.startswith("## "):
            widget.insert("end", line[3:].strip() + "\n", ("h2",))
        elif line.startswith("### "):
            widget.insert("end", line[4:].strip() + "\n", ("h3",))
        elif line.startswith("* "):
            widget.insert("end", "   •  ", ("h3",))
            insert_inline(line[2:].strip(), "body")
        else:
            insert_inline(line, "body")
    widget.see("end")

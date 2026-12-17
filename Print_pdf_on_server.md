# Installing WeasyPrint (Windows Local & Linux Server without `sudo`)

WeasyPrint relies on underlying system libraries (**Pango**, **Cairo**, and **HarfBuzz**) to render PDFs. Because `pip` only installs Python packages, you must install those native libraries separately depending on your operating system.

---

## 1. Local Setup: Windows PC

On Windows, WeasyPrint needs the **GTK3 Runtime** installed alongside your Python virtual environment.

### Step 1: Install GTK3 Runtime
Open PowerShell and run:
```powershell
winget install -e --id tschoonj.GTKForWindows
```
*(Alternative: Download and run the latest `gtk3-runtime-x.x.x-win64.exe` installer from the [GTK for Windows Runtime Releases](https://github.com)).*

### Step 2: Install WeasyPrint in your `venv`
**Close and reopen PowerShell** (so Windows loads the updated `PATH`), then run:
```powershell
cd C:\DEV\DocEditor
.\env\Scripts\Activate.ps1
pip install weasyprint
```

### Step 3: Verify Installation
```powershell
weasyprint --info
```
If it prints the versions for **Pango**, **Cairo**, and **HarfBuzz** with no errors, your Windows environment is ready.

---

## 2. Server Setup: Linux (Without `sudo`)

Because you do not have `sudo` access on the Linux server, you cannot use `apt-get` or `yum` to install system libraries. Instead, use **Micromamba**, which installs Python and all required Linux C libraries (`pango`, `cairo`, `gobject`) directly into your personal home directory (`~/micromamba`).

### Step 1: Install Micromamba
Connect to your server via SSH and run:
```bash
"\${SHELL}" <(curl -L micro.mamba.pm/install.sh)
```
* Press **Enter** to accept the default prompts.
* Reload your shell configuration:
  ```bash
  source ~/.bashrc
  ```

### Step 2: Create an Environment with WeasyPrint
Create a dedicated environment (`pdf_env`) using `conda-forge`, which bundles the compiled C libraries:
```bash
micromamba create -n pdf_env -c conda-forge weasyprint python=3.11 -y
```

### Step 3: Activate & Verify WeasyPrint
```bash
micromamba activate pdf_env
weasyprint --info
```
Confirm that **Pango**, **Cairo**, and **HarfBuzz** versions print properly without missing library errors.

### Step 4: Install Remaining Project Dependencies
With `(pdf_env)` active, install the rest of your Python packages:
```bash
pip install -r requirements.txt
```

### Step 5: Running Your Application on the Server
When starting your server process (or configuring systemd / Gunicorn / Supervisor), point directly to the Micromamba environment's Python binary:
```bash
~/micromamba/envs/pdf_env/bin/python app.py
```

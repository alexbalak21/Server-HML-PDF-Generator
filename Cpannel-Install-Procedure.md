# Installing WeasyPrint on cPanel Shared Hosting (Without `sudo`)

On cPanel shared hosting (CloudLinux), standard `pip install weasyprint` fails because the server lacks root (`sudo`) access to install system C libraries (**Pango**, **Cairo**, and **HarfBuzz**). 

To solve this, we install **Micromamba** in user space and replace cPanel's default virtual environment folder with a Micromamba environment that bundles both Python and all required native C libraries.

---

## Step 1: Upload and Configure Micromamba

Because cPanel's caged shell (CageFS) restricts process substitution (`<(curl ...)`), download the standalone Linux binary directly:

1. On your local computer, go to the `mamba-org/micromamba-releases` GitHub repository, open **Releases**, and download **`micromamba-linux-64`**.
2. Using **FileZilla** (or cPanel File Manager), upload `micromamba-linux-64` into `/home/<USER>/bin/`.
3. Connect to the server via **SSH** and rename, make executable, and initialize Micromamba:
   ```bash
   mv ~/bin/micromamba-linux-64 ~/bin/micromamba
   chmod +x ~/bin/micromamba
   ~/bin/micromamba --version

   ~/bin/micromamba shell init -s bash -r ~/micromamba
   source ~/.bashrc

   micromamba config append channels conda-forge
   micromamba config append channels nodefaults
   micromamba config set channel_priority strict
   ```

---

## Step 2: Back Up Existing Packages & Replace the cPanel Virtualenv

cPanel's Passenger web server is hardcoded to execute the Python binary inside `~/virtualenv/<APP_PATH>/<PYTHON_VERSION>/bin/python`. Replacing that folder in-place lets cPanel use Micromamba automatically without changing web server paths.

1. Activate your current cPanel virtual environment and save its installed packages:
   ```bash
   source ~/virtualenv/public_html/flask-test/3.13/bin/activate
   pip freeze > ~/req.txt
   deactivate
   ```

2. Move the original virtual environment aside as a backup:
   ```bash
   mv ~/virtualenv/public_html/flask-test/3.13 ~/virtualenv/public_html/flask-test/3.13.bak
   ```

3. Create the new Micromamba environment at the **exact same path** using `MAMBA_EXTRACT_THREADS=1` (to stay within cPanel's CloudLinux concurrent process/thread limit):
   ```bash
   MAMBA_EXTRACT_THREADS=1 micromamba create -p ~/virtualenv/public_html/flask-test/3.13 -c conda-forge weasyprint python=3.12 -y
   ```

---

## Step 3: Verify WeasyPrint & Restore App Dependencies

1. Activate the newly created environment and verify that Pango and WeasyPrint load properly:
   ```bash
   micromamba activate ~/virtualenv/public_html/flask-test/3.13
   weasyprint --info
   ```
   Confirm that `WeasyPrint version` and `Pango version` appear without any missing library errors.

2. Reinstall your application's Python packages from the backup list:
   ```bash
   pip install -r ~/req.txt
   ```
   *(If `~/req.txt` contains an older or broken `weasyprint` entry, exclude it first: `grep -iv "weasyprint" ~/req.txt > ~/req_clean.txt && pip install -r ~/req_clean.txt`).*

---

## Step 4: Restart the Application in cPanel

1. Log into **cPanel** and open **Setup Python App**.
2. Locate your application (`flask-test`) and click **Restart**.
3. Test your PDF endpoint in a browser.

> **Important Warning:** Do **not** click **"Run Pip Install"** inside the cPanel web UI after completing this setup, as cPanel's interface may attempt to overwrite the Micromamba environment. Always install new packages via SSH inside the active Micromamba environment.

---

## Step 5: Cleanup (Optional)

Once you confirm your live application generates PDFs without errors, remove the temporary backup files to free up disk space:
```bash
rm -rf ~/virtualenv/public_html/flask-test/3.13.bak ~/req.txt
```

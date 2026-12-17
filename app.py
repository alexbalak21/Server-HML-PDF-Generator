import os
import sys
from datetime import datetime
from flask import Flask, Response, url_for
from weasyprint import HTML

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

PDF_OUTPUT_DIR = os.path.join(BASE_DIR, "pdfs")
os.makedirs(PDF_OUTPUT_DIR, exist_ok=True)

app = Flask(__name__)


def render_and_save_pdf(html_content: str, filename_prefix: str = "document") -> tuple[bytes, str]:
    """Render HTML to PDF bytes, save a copy in ./pdfs/, and return (pdf_bytes, saved_filename)."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{filename_prefix}_{timestamp}.pdf"
    filepath = os.path.join(PDF_OUTPUT_DIR, filename)

    pdf_bytes = HTML(string=html_content).write_pdf()

    with open(filepath, "wb") as f:
        f.write(pdf_bytes)

    return pdf_bytes, filename


@app.route("/")
def index():
    test_pdf_url = url_for("generate_test_pdf")
    return f"""
    <h1>Document Editor PDF Service</h1>
    <p><a href="{test_pdf_url}">Generate Multi-Page Complex Test PDF</a></p>
    """


@app.route("/generate-test-pdf", methods=["GET"])
def generate_test_pdf():
    # Generate 35 sample rows to force a clean multi-page table split
    table_rows = ""
    for i in range(1, 36):
        status_class = "badge-ok" if i % 4 != 0 else "badge-warn"
        status_text = "Verified" if i % 4 != 0 else "Review"
        table_rows += f"""
        <tr>
            <td>#{1000 + i}</td>
            <td>Sample Assay Reagent Batch {i:02d} — HPLC Grade</td>
            <td>{i * 12.5:.2f} €</td>
            <td><span class="badge {status_class}">{status_text}</span></td>
        </tr>
        """

    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="utf-8">
        <style>
            :root {{
                --primary: #1e3a8a;
                --accent: #0ea5e9;
                --bg-light: #f8fafc;
                --border: #cbd5e1;
                --text: #1e293b;
            }}

            /* 1. Page Setup, Running Headers, Footers & Page Numbers */
            @page {{
                size: A4 portrait;
                margin: 2.4cm 1.8cm 2.2cm 1.8cm;

                @top-left {{
                    content: "NOVOCIB — TECHNICAL REPORT";
                    font-family: sans-serif;
                    font-size: 8.5pt;
                    color: #64748b;
                    border-bottom: 1px solid var(--border);
                    padding-bottom: 6px;
                    margin-bottom: 10px;
                }}
                @top-right {{
                    content: "CONFIDENTIAL";
                    font-family: sans-serif;
                    font-size: 8.5pt;
                    font-weight: bold;
                    color: var(--primary);
                    border-bottom: 1px solid var(--border);
                    padding-bottom: 6px;
                    margin-bottom: 10px;
                }}
                @bottom-left {{
                    content: "Generated via WeasyPrint on Linux";
                    font-family: sans-serif;
                    font-size: 8.5pt;
                    color: #64748b;
                    border-top: 1px solid var(--border);
                    padding-top: 6px;
                }}
                @bottom-right {{
                    content: "Page " counter(page) " of " counter(pages);
                    font-family: sans-serif;
                    font-size: 8.5pt;
                    font-weight: bold;
                    color: var(--text);
                    border-top: 1px solid var(--border);
                    padding-top: 6px;
                }}
            }}

            /* First page special margin/header override */
            @page :first {{
                margin-top: 1.5cm;
                @top-left {{ content: none; border: none; }}
                @top-right {{ content: none; border: none; }}
            }}

            body {{
                font-family: "DejaVu Sans", sans-serif;
                font-size: 10pt;
                line-height: 1.5;
                color: var(--text);
                margin: 0;
            }}

            /* 2. Flexbox Header Banner */
            .flex-banner {{
                display: flex;
                justify-content: space-between;
                align-items: center;
                background: linear-gradient(135deg, var(--primary), #2563eb);
                color: white;
                padding: 20px 24px;
                border-radius: 8px;
                margin-bottom: 20px;
            }}
            .flex-banner h1 {{
                margin: 0 0 4px 0;
                font-size: 18pt;
            }}
            .flex-banner p {{
                margin: 0;
                font-size: 9.5pt;
                opacity: 0.9;
            }}

            /* 3. Flexbox 3-Column KPI Cards */
            .flex-cards {{
                display: flex;
                justify-content: space-between;
                gap: 14px;
                margin-bottom: 22px;
            }}
            .card {{
                flex: 1;
                background: var(--bg-light);
                border: 1px solid var(--border);
                border-top: 4px solid var(--accent);
                border-radius: 6px;
                padding: 12px 14px;
            }}
            .card-title {{
                font-size: 8pt;
                text-transform: uppercase;
                color: #64748b;
                margin-bottom: 4px;
            }}
            .card-value {{
                font-size: 15pt;
                font-weight: bold;
                color: var(--primary);
            }}

            /* 4. CSS Grid Section */
            .grid-box {{
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 14px;
                margin-bottom: 22px;
            }}
            .grid-item {{
                border: 1px solid var(--border);
                border-radius: 6px;
                padding: 12px;
                background: #ffffff;
            }}

            /* 5. Multi-page Table with Repeating Header & Page Break Control */
            h2 {{
                color: var(--primary);
                font-size: 13pt;
                border-bottom: 2px solid var(--primary);
                padding-bottom: 4px;
                margin-top: 10px;
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                margin-top: 10px;
                font-size: 9pt;
            }}
            thead {{
                display: table-header-group; /* Repeats table header on new pages */
            }}
            tr {{
                break-inside: avoid; /* Prevents splitting a single row mid-line */
            }}
            th {{
                background-color: var(--primary);
                color: white;
                text-align: left;
                padding: 8px 10px;
            }}
            td {{
                border-bottom: 1px solid var(--border);
                padding: 7px 10px;
            }}
            tbody tr:nth-child(even) {{
                background-color: var(--bg-light);
            }}

            .badge {{
                padding: 2px 8px;
                border-radius: 10px;
                font-size: 8pt;
                font-weight: bold;
            }}
            .badge-ok {{
                background: #dcfce7;
                color: #166534;
            }}
            .badge-warn {{
                background: #fef9c3;
                color: #854d0e;
            }}

            /* 6. Forced Page Break & Signature Block */
            .page-break {{
                break-before: page;
            }}
            .signature-row {{
                display: flex;
                justify-content: space-between;
                gap: 30px;
                margin-top: 40px;
                break-inside: avoid;
            }}
            .sig-box {{
                flex: 1;
                border-top: 1px solid var(--text);
                padding-top: 8px;
                font-size: 9pt;
            }}
        </style>
    </head>
    <body>

        <!-- Flexbox Header with Inline SVG -->
        <div class="flex-banner">
            <div>
                <h1>WeasyPrint Layout & Multi-Page Stress Test</h1>
                <p>Testing Flexbox, CSS Grid, SVG, UTF-8 (€, µ, α, β), and Page Counters</p>
            </div>
            <div>
                <!-- Inline SVG Icon -->
                <svg width="48" height="48" viewBox="0 0 48 48" xmlns="http://w3.org">
                    <circle cx="24" cy="24" r="22" fill="white" fill-opacity="0.2"/>
                    <path d="M15 24 L21 30 L34 17" stroke="white" stroke-width="4" fill="none" stroke-linecap="round"/>
                </svg>
            </div>
        </div>

        <!-- Flexbox KPI Row -->
        <div class="flex-cards">
            <div class="card">
                <div class="card-title">Flexbox Layout</div>
                <div class="card-value">3 Equal Columns</div>
            </div>
            <div class="card">
                <div class="card-title">UTF-8 & Math</div>
                <div class="card-value">99.8% µmol/L</div>
            </div>
            <div class="card">
                <div class="card-title">Base64 Image</div>
                <div class="card-value">
                    <!-- Tiny embedded PNG test -->
                    <img src="data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAABmJLR0QA/wD/AP+gvaeTAAAAKElEQVQ4jWNgGAWjgP6ASdncAEaiAhaGiUjAk4GB4T8D/QETAwMDAwMA1CgC8d9676QAAAAASUVORK5CYII=" alt="sample" style="vertical-align: middle;">
                    Embedded
                </div>
            </div>
        </div>

        <!-- CSS Grid Test -->
        <div class="grid-box">
            <div class="grid-item">

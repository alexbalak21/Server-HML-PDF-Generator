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
    """Render HTML to PDF bytes, save a copy in ./pdfs/, and return (pdf_bytes, saved_filepath)."""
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
    <p><a href="{test_pdf_url}">Generate and download test PDF</a></p>
    """


@app.route("/generate-test-pdf", methods=["GET"])
def generate_test_pdf():
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <style>
            @page {
                size: A4;
                margin: 2cm;
            }
            body {
                font-family: sans-serif;
                color: #333;
            }
            .header {
                background-color: #2c3e50;
                color: white;
                padding: 15px;
                border-radius: 5px;
            }
            table {
                width: 100%;
                border-collapse: collapse;
                margin-top: 20px;
            }
            th, td {
                border: 1px solid #ddd;
                padding: 10px;
                text-align: left;
            }
            th {
                background-color: #f4f4f4;
            }
        </style>
    </head>
    <body>
        <div class="header">
            <h1>WeasyPrint Server Test</h1>
            <p>PDF generated and saved to the server's /pdfs folder.</p>
        </div>
        <table>
            <tr>
                <th>Component</th>
                <th>Status</th>
            </tr>
            <tr>
                <td>Flask</td>
                <td>Working</td>
            </tr>
            <tr>
                <td>WeasyPrint + Pango</td>
                <td>Working</td>
            </tr>
        </table>
    </body>
    </html>
    """

    pdf_bytes, saved_filename = render_and_save_pdf(html_content, filename_prefix="test")

    return Response(
        pdf_bytes,
        mimetype="application/pdf",
        headers={
            "Content-Disposition": f'inline; filename="{saved_filename}"'
        }
    )

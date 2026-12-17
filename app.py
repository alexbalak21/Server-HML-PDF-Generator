import os
import sys
from flask import Flask, Response
from weasyprint import HTML

# 1. Force the current app directory into the system path
sys.path.insert(0, os.path.dirname(__file__))

app = Flask(__name__)

@app.route("/")
def hello_world():
    return """
    <h1>Hello from Flask App</h1>
    <p><a href="/test-pdf">Click here to generate and download a test PDF</a></p>
    """

@app.route("/test-pdf")
def test_pdf():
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
            <p>PDF generated successfully on cPanel via Micromamba!</p>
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
    
    # Render HTML string directly to PDF bytes in memory
    pdf_bytes = HTML(string=html_content).write_pdf()
    
    return Response(
        pdf_bytes,
        mimetype="application/pdf",
        headers={
            "Content-Disposition": "inline; filename=test.pdf"
        }
    )

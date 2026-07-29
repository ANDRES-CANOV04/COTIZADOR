import http.server
import socketserver
import socket
import webbrowser
import os
import sys
import json
import urllib.parse
from quote_pdf_generator import generate_client_quote_pdf

PORT = 5000

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

class CustomHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        super().end_headers()

    def do_POST(self):
        if self.path == '/api/quote-pdf':
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            
            try:
                data = json.loads(post_data.decode('utf-8'))
                client_name = data.get('clientName', 'Cliente').strip() or 'Cliente'
                client_id = data.get('clientId', '').strip()
                advisor_name = data.get('advisorName', '').strip()
                advisor_phone = data.get('advisorPhone', '').strip()
                year = data.get('year', '2025')
                fixed_price = data.get('fixedPrice', '$350.000 COP')
                total_pts = data.get('totalPts', 0)
                level_name = data.get('levelName', 'Nivel I: Básico')
                selected_details = data.get('selectedDetails', [])

                # Clean filename
                clean_client = "".join([c for c in client_name if c.isalnum() or c in (' ', '_', '-')]).rstrip()
                filename = f"Cotizacion_Renta_AG{year}_{clean_client}.pdf"
                
                # Temp path to generate PDF
                import tempfile
                temp_dir = tempfile.gettempdir()
                temp_pdf_path = os.path.join(temp_dir, filename)

                # Save copy in Downloads on server if folder exists
                downloads_dir = r"C:\Users\andre\Downloads"
                if os.path.exists(downloads_dir):
                    server_download_path = os.path.join(downloads_dir, filename)
                else:
                    server_download_path = temp_pdf_path

                generate_client_quote_pdf(
                    client_name=client_name,
                    client_id=client_id,
                    advisor_name=advisor_name,
                    advisor_phone=advisor_phone,
                    year=year,
                    fixed_price=fixed_price,
                    total_pts=total_pts,
                    level_name=level_name,
                    selected_details=selected_details,
                    output_path=server_download_path
                )

                # Read binary PDF bytes
                with open(server_download_path, 'rb') as f:
                    pdf_bytes = f.read()

                self.send_response(200)
                self.send_header('Content-Type', 'application/pdf')
                self.send_header('Content-Disposition', f'inline; filename="{filename}"')
                self.send_header('Access-Control-Expose-Headers', 'Content-Disposition')
                self.send_header('Content-Length', str(len(pdf_bytes)))
                self.end_headers()
                self.wfile.write(pdf_bytes)
                return

            except Exception as e:
                err_payload = json.dumps({"status": "error", "message": str(e)}).encode('utf-8')
                self.send_response(500)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Content-Length', str(len(err_payload)))
                self.end_headers()
                self.wfile.write(err_payload)
                return

        super().do_POST()

def run_server():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    local_ip = get_local_ip()
    
    if hasattr(sys.stdout, 'reconfigure'):
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass

    with socketserver.TCPServer(("", PORT), CustomHTTPRequestHandler) as httpd:
        print("\n" + "="*65)
        print(" SERVIDOR LOCAL DE COTIZADOR DE RENTA CON GENERADOR DE PDF FIJO")
        print("="*65)
        print(f"\n Acceso desde esta computadora (PC):")
        print(f"    http://localhost:{PORT}")
        print(f"\n Acceso desde tu Celular o Tablet (misma red Wi-Fi):")
        print(f"    http://{local_ip}:{PORT}")
        print("\n" + "="*65)
        print(" Presiona CTRL + C en la terminal para detener el servidor local.")
        print("="*65 + "\n")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n Servidor detenido.")

if __name__ == "__main__":
    run_server()

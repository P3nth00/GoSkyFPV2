import socket
import struct
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

DRONE_IP = "192.168.1.1"
RTSP_PORT = 7070
HEARTBEAT_PORT = 7099
CLIENT_PORT = 54320
WEB_PORT = 8080

# Tabelas Huffman padrão JPEG
LUM_DC_CODELENS = bytes([0, 1, 5, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0])
LUM_DC_SYMBOLS  = bytes([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11])
LUM_AC_CODELENS = bytes([0, 2, 1, 3, 3, 2, 4, 3, 5, 5, 4, 4, 0, 0, 1, 125])
LUM_AC_SYMBOLS  = bytes([
    0x01, 0x02, 0x03, 0x00, 0x04, 0x11, 0x05, 0x12, 0x21, 0x31, 0x41, 0x06, 0x13, 0x51, 0x61, 0x07,
    0x22, 0x71, 0x14, 0x32, 0x81, 0x91, 0xa1, 0x08, 0x23, 0x42, 0xb1, 0xc1, 0x15, 0x52, 0xd1, 0xf0,
    0x24, 0x33, 0x62, 0x72, 0x82, 0x09, 0x0a, 0x16, 0x17, 0x18, 0x19, 0x1a, 0x25, 0x26, 0x27, 0x28,
    0x29, 0x2a, 0x34, 0x35, 0x36, 0x37, 0x38, 0x39, 0x3a, 0x43, 0x44, 0x45, 0x46, 0x47, 0x48, 0x49,
    0x4a, 0x53, 0x54, 0x55, 0x56, 0x57, 0x58, 0x59, 0x5a, 0x63, 0x64, 0x65, 0x66, 0x67, 0x68, 0x69,
    0x6a, 0x73, 0x74, 0x75, 0x76, 0x77, 0x78, 0x79, 0x7a, 0x83, 0x84, 0x85, 0x86, 0x87, 0x88, 0x89,
    0x8a, 0x92, 0x93, 0x94, 0x95, 0x96, 0x97, 0x98, 0x99, 0x9a, 0xa2, 0xa3, 0xa4, 0xa5, 0xa6, 0xa7,
    0xa8, 0xa9, 0xaa, 0xb2, 0xb3, 0xb4, 0xb5, 0xb6, 0xb7, 0xb8, 0xb9, 0xba, 0xc2, 0xc3, 0xc4, 0xc5,
    0xc6, 0xc7, 0xc8, 0xc9, 0xca, 0xd2, 0xd3, 0xd4, 0xd5, 0xd6, 0xd7, 0xd8, 0xd9, 0xda, 0xe1, 0xe2,
    0xe3, 0xe4, 0xe5, 0xe6, 0xe7, 0xe8, 0xe9, 0xea, 0xf1, 0xf2, 0xf3, 0xf4, 0xf5, 0xf6, 0xf7, 0xf8,
    0xf9, 0xfa
])
CHM_DC_CODELENS = bytes([0, 3, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0])
CHM_DC_SYMBOLS  = bytes([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11])
CHM_AC_CODELENS = bytes([0, 2, 1, 2, 4, 4, 3, 4, 7, 5, 4, 4, 0, 1, 2, 119])
CHM_AC_SYMBOLS  = bytes([
    0x00, 0x01, 0x02, 0x03, 0x11, 0x04, 0x05, 0x21, 0x31, 0x06, 0x12, 0x41, 0x51, 0x07, 0x61, 0x71,
    0x13, 0x22, 0x32, 0x81, 0x08, 0x14, 0x42, 0x91, 0xa1, 0xb1, 0xc1, 0x09, 0x23, 0x33, 0x52, 0xf0,
    0x15, 0x62, 0x72, 0xd1, 0x0a, 0x16, 0x24, 0x34, 0xe1, 0x25, 0xf1, 0x17, 0x18, 0x19, 0x1a, 0x26,
    0x27, 0x28, 0x29, 0x2a, 0x35, 0x36, 0x37, 0x38, 0x39, 0x3a, 0x43, 0x44, 0x45, 0x46, 0x47, 0x48,
    0x49, 0x4a, 0x53, 0x54, 0x55, 0x56, 0x57, 0x58, 0x59, 0x5a, 0x63, 0x64, 0x65, 0x66, 0x67, 0x68,
    0x69, 0x6a, 0x73, 0x74, 0x75, 0x76, 0x77, 0x78, 0x79, 0x7a, 0x82, 0x83, 0x84, 0x85, 0x86, 0x87,
    0x88, 0x89, 0x8a, 0x92, 0x93, 0x94, 0x95, 0x96, 0x97, 0x98, 0x99, 0x9a, 0xa2, 0xa3, 0xa4, 0xa5,
    0xa6, 0xa7, 0xa8, 0xa9, 0xaa, 0xb2, 0xb3, 0xb4, 0xb5, 0xb6, 0xb7, 0xb8, 0xb9, 0xba, 0xc2, 0xc3,
    0xc4, 0xc5, 0xc6, 0xc7, 0xc8, 0xc9, 0xca, 0xd2, 0xd3, 0xd4, 0xd5, 0xd6, 0xd7, 0xd8, 0xd9, 0xda,
    0xe2, 0xe3, 0xe4, 0xe5, 0xe6, 0xe7, 0xe8, 0xe9, 0xea, 0xf2, 0xf3, 0xf4, 0xf5, 0xf6, 0xf7, 0xf8,
    0xf9, 0xfa
])

def make_dht(tc, th, lens, syms):
    data = bytes([ (tc << 4) | th ]) + lens + syms
    return b"\xff\xc4" + struct.pack(">H", len(data) + 2) + data

DHT_ALL = (
    make_dht(0, 0, LUM_DC_CODELENS, LUM_DC_SYMBOLS) +
    make_dht(1, 0, LUM_AC_CODELENS, LUM_AC_SYMBOLS) +
    make_dht(0, 1, CHM_DC_CODELENS, CHM_DC_SYMBOLS) +
    make_dht(1, 1, CHM_AC_CODELENS, CHM_AC_SYMBOLS)
)

# Monta o cabeçalho exato descoberto: YUV 4:2:0 (0x22) + DRI = 40 (0x0028) + QTables originais
def assemble_jpeg(packets):
    p0 = packets[0]
    w, h = p0[18] * 8, p0[19] * 8
    qlen = int.from_bytes(p0[26:28], "big")
    qtables = p0[28:28+qlen]

    scan = bytearray()
    for i, pkt in enumerate(packets):
        offset = (28 + qlen) if i == 0 else 24
        scan += pkt[offset:]

    out = bytearray(b"\xff\xd8")
    out += b"\xff\xdb\x00\x43\x00" + qtables[:64]
    out += b"\xff\xdb\x00\x43\x01" + qtables[64:128]
    out += b"\xff\xdd\x00\x04\x00\x28"  # DRI = 40 exato
    sof = struct.pack(">BHHB", 8, h, w, 3) + b"\x01\x22\x00\x02\x11\x01\x03\x11\x01"  # YUV 4:2:0
    out += b"\xff\xc0" + struct.pack(">H", len(sof) + 2) + sof
    out += DHT_ALL
    sos = b"\x03\x01\x00\x02\x11\x03\x11\x00\x3f\x00"
    out += b"\xff\xda" + struct.pack(">H", len(sos) + 2) + sos
    out += scan
    if not out.endswith(b"\xff\xd9"):
        out += b"\xff\xd9"
    return bytes(out)

stop_event = threading.Event()
latest_frame = None
frame_lock = threading.Lock()

def drone_worker():
    global latest_frame
    s_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s_udp.bind(("0.0.0.0", CLIENT_PORT))
    s_udp.settimeout(1.0)

    def heartbeat():
        payloads = [bytes.fromhex("63630100000000"), bytes.fromhex("42570100000000"), b"\x01\x01"]
        while not stop_event.is_set():
            for p in payloads:
                try:
                    s_udp.sendto(p, (DRONE_IP, HEARTBEAT_PORT))
                except Exception:
                    pass
            time.sleep(0.5)

    threading.Thread(target=heartbeat, daemon=True).start()

    rtsp = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    rtsp.connect((DRONE_IP, RTSP_PORT))
    rtsp.send(f"SETUP rtsp://{DRONE_IP}:{RTSP_PORT}/webcam/track0 RTSP/1.0\r\nCSeq: 1\r\nTransport: RTP/AVP;unicast;client_port={CLIENT_PORT}-{CLIENT_PORT+1}\r\n\r\n".encode())
    resp = rtsp.recv(1024).decode(errors="ignore")
    sess = [l.split(":")[1].strip().split(";")[0] for l in resp.splitlines() if "Session:" in l][0]
    rtsp.send(f"PLAY rtsp://{DRONE_IP}:{RTSP_PORT}/webcam RTSP/1.0\r\nCSeq: 2\r\nSession: {sess}\r\n\r\n".encode())
    rtsp.recv(1024)

    packets = []
    started = False
    last_seq = None

    while not stop_event.is_set():
        try:
            pkt, _ = s_udp.recvfrom(2048)
        except socket.timeout:
            continue
        if len(pkt) < 28:
            continue

        seq = int.from_bytes(pkt[2:4], "big")
        marker = (pkt[1] >> 7) & 1
        frag_offset = int.from_bytes(pkt[13:16], "big")

        if frag_offset == 0:
            packets = [pkt]
            started = True
            last_seq = seq
        elif started:
            # Descarta quadro apenas se houve perda de pacote no meio da transmissão Wi-Fi
            if last_seq is not None and ((last_seq + 1) & 0xFFFF) != seq:
                started = False
                packets = []
                continue
            last_seq = seq
            packets.append(pkt)
            if marker == 1:
                try:
                    jpg = assemble_jpeg(packets)
                    with frame_lock:
                        latest_frame = jpg
                except Exception:
                    pass
                started = False
                packets = []

    try:
        rtsp.send(f"TEARDOWN rtsp://{DRONE_IP}:{RTSP_PORT}/webcam RTSP/1.0\r\nCSeq: 3\r\nSession: {sess}\r\n\r\n".encode())
        rtsp.close()
    except Exception:
        pass
    s_udp.close()

class WebHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def do_GET(self):
        if self.path == "/":
            self.send_response(200)
            self.send_header("Content-type", "text/html; charset=utf-8")
            self.end_headers()
            html = b"""<!DOCTYPE html>
            <html>
            <head>
                <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
                <title>GoSky FPV</title>
                <style>
                    body { margin:0; background:#000; overflow:hidden; font-family:sans-serif; }
                    img { width:100vw; height:100vh; object-fit:contain; }
                    .btn { position:fixed; bottom:20px; right:20px; background:rgba(255,255,255,0.25); color:#fff; border:2px solid #fff; border-radius:50px; padding:12px 22px; font-size:16px; font-weight:bold; backdrop-filter:blur(4px); }
                    .btn:active { background:#fff; color:#000; }
                </style>
            </head>
            <body>
                <img src="/stream" />
                <button class="btn" onclick="fetch('/snap').then(r=>r.text()).then(t=>alert(t))">Foto</button>
            </body>
            </html>"""
            self.wfile.write(html)
        elif self.path == "/snap":
            with frame_lock:
                frame = latest_frame
            self.send_response(200)
            self.send_header("Content-type", "text/plain; charset=utf-8")
            self.end_headers()
            if frame:
                fname = f"/sdcard/Download/drone_{int(time.time())}.jpg"
                with open(fname, "wb") as f:
                    f.write(frame)
                self.wfile.write(f"Foto salva em Downloads!".encode("utf-8"))
            else:
                self.wfile.write(b"Aguardando imagem...")
        elif self.path == "/stream":
            self.send_response(200)
            self.send_header("Content-type", "multipart/x-mixed-replace; boundary=frame")
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            last_sent = None
            try:
                while not stop_event.is_set():
                    with frame_lock:
                        frame = latest_frame
                    if frame and frame is not last_sent:
                        self.wfile.write(b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + frame + b"\r\n")
                        last_sent = frame
                    time.sleep(0.03)
            except Exception:
                pass

threading.Thread(target=drone_worker, daemon=True).start()
print("\n" + "="*45)
print("[+] GoSky Live ativo em Python puro!")
print("[+] Abra o Chrome e acesse: http://127.0.0.1:8080")
print("="*45 + "\n")

server = ThreadingHTTPServer(("127.0.0.1", WEB_PORT), WebHandler)
try:
    server.serve_forever()
except KeyboardInterrupt:
    print("\n[*] Encerrando...")
    stop_event.set()
    server.server_close()

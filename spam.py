import requests
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
import MajorLogin_res_pb2
import mjologin
from datetime import datetime
import base64, json, time, socket, sys, os, urllib3, traceback, threading

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

RED, GREEN, YELLOW, CYAN, MAGENTA, RESET = "\033[91m", "\033[92m", "\033[93m", "\033[96m", "\033[95m", "\033[0m"

def print_banner():
    os.system('cls' if os.name == 'nt' else 'clear')
    print(f"""{MAGENTA}
███╗   ███╗██╗   ██╗     ███████╗██╗  ██╗██╗███╗   ██╗███╗   ██╗
████╗ ████║██║   ██║     ██╔════╝██║  ██║██║████╗  ██║████╗  ██║
██╔████╔██║██║   ██║     ███████╗███████║██║██╔██╗ ██║██╔██╗ ██║
██║╚██╔╝██║╚██╗ ██╔╝     ╚════██║██╔══██║██║██║╚██╗██║██║╚██╗██║
██║ ╚═╝ ██║ ╚████╔╝      ███████║██║  ██║██║██║ ╚████║██║ ╚████║
╚═╝     ╚═╝  ╚═══╝       ╚══════╝╚═╝  ╚═╝╚═╝╚═╝  ╚═══╝╚═╝  ╚═══╝
               {CYAN}MV SHINN - VERSION 2026{RESET}
{YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{RESET}""")


class SimpleProtobuf:
    @staticmethod
    def encode_varint(value):
        result = bytearray()
        while value > 0x7F:
            result.append((value & 0x7F) | 0x80)
            value >>= 7
        result.append(value & 0x7F)
        return bytes(result)

    @staticmethod
    def encode_string(field_number, value):
        if isinstance(value, str): value = value.encode('utf-8')
        res = bytearray()
        res.extend(SimpleProtobuf.encode_varint((field_number << 3) | 2))
        res.extend(SimpleProtobuf.encode_varint(len(value)))
        res.extend(value)
        return bytes(res)

    @staticmethod
    def create_login_payload(open_id, access_token, platform):
        payload = bytearray()
        curr = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        payload.extend(SimpleProtobuf.encode_string(3, curr))
        payload.extend(SimpleProtobuf.encode_string(22, open_id))
        payload.extend(SimpleProtobuf.encode_string(23, platform))
        payload.extend(SimpleProtobuf.encode_string(29, access_token))
        payload.extend(SimpleProtobuf.encode_string(99, platform))
        return bytes(payload)

def get_available_room(hex_data):
    try:
        data = bytes.fromhex(hex_data)
        result = {}; index = 0
        while index < len(data):
            tag = data[index]; field_num = tag >> 3; wire_type = tag & 0x07; index += 1
            if wire_type == 0:
                val = 0; shift = 0
                while index < len(data):
                    byte = data[index]; index += 1
                    val |= (byte & 0x7F) << shift
                    if not (byte & 0x80): break
                    shift += 7
                result[str(field_num)] = {"data": val}
            elif wire_type == 2:
                length = 0; shift = 0
                while index < len(data):
                    byte = data[index]; index += 1
                    length |= (byte & 0x7F) << shift
                    if not (byte & 0x80): break
                    shift += 7
                val_bytes = data[index:index + length]; index += length
                try: result[str(field_num)] = {"data": val_bytes.decode('utf-8')}
                except: result[str(field_num)] = {"data": val_bytes.hex()}
            else: break
        return result
    except: return {}


def process_token(access_token, thread_id, stop_event=None):
    """Xu ly mot access token trong thread rieng"""
    mjologin.init_system(access_token)

    headers = {
        "Host": "loginbp.ggpolarbear.com",
        "Content-Type": "application/x-www-form-urlencoded",
        "User-Agent": "FreeFire/2.103.1 (iPhone; iOS 15.5; Scale/3.00)",
        "X-GA": "v1 1",
        "ReleaseVersion": "OB53",
        "Connection": "keep-alive"
    }

    while True:
        # Kiem tra neu co signal dung
        if stop_event and stop_event.is_set():
            print(f"\n{RED}[Thread {thread_id}] Da nhan lenh dung.{RESET}")
            break
            
        try:
            print(f"\n{CYAN}[Thread {thread_id}] --- [✓] Khoi tao phien: {datetime.now().strftime('%H:%M:%S')} ---{RESET}")

            r_inspect = requests.get(f"https://100067.connect.garena.com/oauth/token/inspect?token={access_token}", timeout=10).json()
            if 'error' in r_inspect:
                print(f"{RED}[Thread {thread_id}] [!] Token khong hop le hoac da bi khoa.{RESET}"); break

            open_id, platform = r_inspect.get('open_id'), str(r_inspect.get('platform'))
            print(f"{GREEN}[Thread {thread_id}] [✓] OK. ID: {open_id}{RESET}")

            key, iv = b'Yg&tc%DEuh6%Zc^8', b'6oyZDr22E3ychjM%'
            pb_payload = SimpleProtobuf.create_login_payload(open_id, access_token, platform)
            enc_payload = AES.new(key, AES.MODE_CBC, iv).encrypt(pad(pb_payload, 16))

            print(f"{CYAN}[Thread {thread_id}] [*] Dang gui MajorLogin...{RESET}")
            r1 = requests.post("https://loginbp.ggpolarbear.com/MajorLogin", headers=headers, data=enc_payload, timeout=15, verify=False)

            if r1.status_code == 503:
                print(f"{YELLOW}[Thread {thread_id}] [!] Server bao tri (503). Dang doi 10s...{RESET}")
                time.sleep(10); continue
            elif r1.status_code != 200:
                print(f"{RED}[Thread {thread_id}] [!] Loi Server {r1.status_code}. Thu lai...{RESET}"); time.sleep(5); continue

            resp_pb = MajorLogin_res_pb2.MajorLoginRes()
            try:
                dec = unpad(AES.new(key, AES.MODE_CBC, iv).decrypt(r1.content), 16)
                resp_pb.ParseFromString(dec)
            except:
                resp_pb.ParseFromString(r1.content)

            headers["Host"] = "clientbp.ggpolarbear.com"
            headers["Authorization"] = f"Bearer {resp_pb.account_jwt}"
            r2 = requests.post("https://clientbp.ggpolarbear.com/GetLoginData", headers=headers, data=enc_payload, timeout=12, verify=False)

            room_info = get_available_room(r2.content.hex())
            addr = room_info.get('14', {}).get('data')
            if not addr:
                print(f"{RED}[Thread {thread_id}] [!] Khong parse duoc IP. Server co the da chan IP.{RESET}"); time.sleep(5); continue

            online_ip, online_port = addr[:-6], int(addr[-5:])
            print(f"{GREEN}[Thread {thread_id}] [✓] Target: {online_ip}:{online_port}{RESET}")

            jwt_parts = resp_pb.account_jwt.split('.')
            jwt_payload = json.loads(base64.urlsafe_b64decode(jwt_parts[1] + "==").decode())
            acc_id = int(jwt_payload.get("account_id", 0))
            exp_adj = max(int(jwt_payload.get("exp", 0)) - 28800, 0)

            cipher_jwt = AES.new(resp_pb.key, AES.MODE_CBC, resp_pb.iv)
            enc_jwt = cipher_jwt.encrypt(pad(resp_pb.account_jwt.encode(), 16))
            final_packet = bytes.fromhex("0115" + acc_id.to_bytes(8, "big").hex() + exp_adj.to_bytes(4, "big").hex() + len(enc_jwt).to_bytes(4, "big").hex()) + enc_jwt

            print(f"{YELLOW}[Thread {thread_id}] Bat dau gui Packet (Nghi 2s tranh 503)...{RESET}")
            print(f"{YELLOW}[Thread {thread_id}] Nhan phim bat ky de dung...{RESET}")
            session_start = time.time()
            while time.time() - session_start < 600:
                # Kiem tra signal dung
                if stop_event and stop_event.is_set():
                    print(f"\n{RED}[Thread {thread_id}] Da dung tool.{RESET}")
                    return
                try:
                    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                        s.settimeout(3); s.connect((online_ip, online_port))
                        s.sendall(final_packet)
                        print(f"{YELLOW}[Thread {thread_id}] [{datetime.now().strftime('%H:%M:%S')}] SENT OK!{RESET}")
                    time.sleep(2.0)
                except:
                    time.sleep(1); continue

        except KeyboardInterrupt:
            print(f"\n{RED}[Thread {thread_id}] Da dung tool.{RESET}")
            break
        except Exception:
            traceback.print_exc(); time.sleep(5); continue


def main():
    print_banner()
    if len(sys.argv) < 2:
        print(f"{RED}[!] Cach dung:{RESET}")
        print(f"  python3 spam.py [TOKEN]")
        print(f"  python3 spam.py -f tokens.txt   (Nhieu token, moi dong 1 token)")
        print(f"  python3 spam.py -f tokens.txt -t 5  (5 threads)")
        print(f"  python3 spam.py [TOKEN1] [TOKEN2] [TOKEN3]  (Nhieu token truc tiep)")
        print(f"\n{YELLOW}[*] Nhan phim bat ky de dung spam{RESET}")
        return

    tokens = []
    token_file = None
    max_threads = 10

    i = 1
    while i < len(sys.argv):
        if sys.argv[i] == "-f" and i + 1 < len(sys.argv):
            token_file = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == "-t" and i + 1 < len(sys.argv):
            max_threads = int(sys.argv[i + 1])
            i += 2
        else:
            tokens.append(sys.argv[i])
            i += 1

    if token_file:
        if not os.path.exists(token_file):
            print(f"{RED}[!] Khong tim thay file: {token_file}{RESET}"); return
        with open(token_file, "r") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    tokens.append(line)
        print(f"{GREEN}[✓] Da doc {len(tokens)} token tu {token_file}{RESET}")

    if not tokens:
        print(f"{RED}[!] Khong co token nao duoc cung cap.{RESET}"); return

    print(f"{CYAN}[*] Bat dau voi {len(tokens)} token, toi da {max_threads} threads...{RESET}")
    print(f"{YELLOW}[*] Nhan phim bat ky de dung spam{RESET}")

    # Tao stop events cho moi thread
    stop_events = {}
    threads = []
    
    for idx, token in enumerate(tokens):
        while threading.active_count() - 1 >= max_threads:
            time.sleep(0.5)
        stop_event = threading.Event()
        stop_events[idx + 1] = stop_event
        t = threading.Thread(target=process_token, args=(token, idx + 1, stop_event), daemon=True)
        t.start()
        threads.append(t)
        time.sleep(0.2)

    # Cho phim nhan de dung
    try:
        input()
        print(f"\n{MAGENTA}[*] Dang dung tat ca threads...{RESET}")
        for thread_id, stop_event in stop_events.items():
            stop_event.set()
        time.sleep(2)
        print(f"{GREEN}[✓] Da dung thanh cong!{RESET}")
    except:
        pass

if __name__ == "__main__":
    main()

import socket
import threading
import atexit

from config import PORT, FORMAT, HEADER_SIZE, PADDING_CHAR, DISCONNECT_SIGNAL, TERMINATE_SIGNAL


class Server:
    def __init__(self, address: tuple[str, int]):
        self.addr = address

        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(self.addr)

        atexit.register(self.close)

        self.start()

    def start(self):
        self.sock.listen()

        print(f'[System] Server started on {self.addr[0]}:{self.addr[1]}')

        while True:
            conn, addr = self.sock.accept()
            thread = threading.Thread(target=self.handle_client, args=(conn, addr))
            thread.start()

    def close(self):
        print('[System] Closing server...')

        self.sock.close()
        atexit.unregister(self.close)

        print('[System] Server socket closed successfully.')

    def handle_client(self, conn: socket.socket, addr: socket._RetAddress):
        print(f'[System] New connection from {addr}')
        print(f'[System] Active connections: {threading.active_count() - 1}')

        while True:
            print()

            ### Reading header contents ###
            msg_length = conn.recv(HEADER_SIZE)
            print(f'(length) Received: 0x {msg_length.hex(' ')}')

            # Decoding message length
            msg_length = msg_length.decode(FORMAT)
            msg_length = msg_length.replace(PADDING_CHAR, '')

            if not msg_length:
                continue  # FIXME: Why is this here again?

            msg_length = int(msg_length)
            print(f'(length) Decoded: {msg_length} bytes')

            ### Reading message ###
            msg = conn.recv(msg_length)
            print(f'(message) Received: 0x {msg.hex(' ')}')
            msg = msg.decode(FORMAT)
            print(f'(message) Decoded: "{msg}"')

            if msg == DISCONNECT_SIGNAL:
                print(f'[{addr}] disconnected.')
                print(f'[System] Active connections: {threading.active_count() - 2}')
                print()
                conn.close()
                break

            if msg == TERMINATE_SIGNAL:
                self.close()
                break

            print(f'[{addr}]: {msg}')


def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('8.8.8.8', 1))
        ip = s.getsockname()[0]
    except Exception as e:
        print(f'Error getting socket name: {e}')
    finally:
        s.close()
    return ip


if __name__ == "__main__":
    server = Server((get_local_ip(), PORT))

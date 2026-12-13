import socket
import threading

from config import PORT, HEADER_SIZE, ENDIANNESS, FORMAT, DISCONNECT_SIGNAL


class Server:
    def __init__(self):
        self.address = (get_local_ip(), PORT)

        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(self.address)

        self.clients = []

    def listen(self):
        self.sock.listen()
        print(f'[System] Server started on {self.address[0]}:{self.address[1]}')

        self.main()

    def main(self):
        while True:
            client, addr = self.sock.accept()
            self.clients.append(client)

            print(f'[System] New connection from {addr}')
            print(f'[System] Active connections: {len(self.clients)}')

            thread = threading.Thread(
                target=self.handle_client,
                args=(client, addr),
                name=f'{addr}'
            )
            thread.start()

    def handle_client(self, client: socket.socket, addr: tuple):
        while True:
            print()

            # Reading header
            msg_length_bytes = client.recv(HEADER_SIZE)
            if not msg_length_bytes:
                # socket.recv returns zero bytes after the peer closes (FIN)
                print(f'[Server] {addr} closed, terminating.')
                return

            print(f'(length) Received: 0x {msg_length_bytes.hex(' ')}')

            msg_length = int.from_bytes(msg_length_bytes, ENDIANNESS)
            print(f'(length) Decoded: {msg_length} bytes')

            # Reading body
            msg_bytes = client.recv(msg_length)
            print(f'(message) Received: 0x {msg_bytes.hex(' ')}')

            msg = msg_bytes.decode(FORMAT)
            print(f'(message) Decoded: "{msg}"')

            if msg == DISCONNECT_SIGNAL:
                self.clients.remove(client)
                client.close()

                print(f'[{addr}] disconnected.')
                print(f'[System] Active connections: {len(self.clients)}')
                print()
                return

            print(f'[{addr}]: {msg}')

    def close(self):
        pass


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
    server = Server()
    server.listen()

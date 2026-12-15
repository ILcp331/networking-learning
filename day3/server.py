import socket
import threading

from config import PORT, HEADER_SIZE, ENDIANNESS, FORMAT, CLIENT_CMD_DISCONNECT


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
            client_sock, addr = self.sock.accept()
            self.clients.append((client_sock, addr))

            print(f'[System] New connection from {addr}')
            print(f'[System] Active connections: {len(self.clients)}')

            thread = threading.Thread(
                target=self.handle_client,
                args=(client_sock, addr),
                name=f'{addr}'
            )
            thread.start()

    def recvall(self, client_sock: socket.socket, length_bytes: int) -> str:
        received_bytes = b''
        chunk_count = 0

        while len(received_bytes) < length_bytes:
            chunk_count += 1

            chunk = client_sock.recv(length_bytes - len(received_bytes))
            if not chunk:
                print('Peer closed unexpectedly, returning partial message. '
                      f'(only got {len(received_bytes)}/{length_bytes} bytes)')
                break

            print(f'(msg chunk #{chunk_count}) Received: 0x {chunk.hex(' ')}')
            received_bytes += chunk

        print(f'Transmission complete after {chunk_count} chunk(s).')
        return received_bytes.decode(FORMAT)

    def handle_client(self, client_sock: socket.socket, addr: tuple):
        while True:
            print()

            # Reading header
            msg_length_bytes = client_sock.recv(HEADER_SIZE)
            if not msg_length_bytes:
                # socket.recv returns zero bytes after the peer closes (FIN)
                print(f'[Server] {addr} closed unexpectedly, terminating.')
                return

            print(f'(length) Received: 0x {msg_length_bytes.hex(' ')}')

            msg_length = int.from_bytes(msg_length_bytes, ENDIANNESS)
            print(f'(length) Decoded: {msg_length} bytes')

            # Reading body
            msg = self.recvall(client_sock, msg_length)

            if msg == CLIENT_CMD_DISCONNECT:
                self.clients.remove((client_sock, addr))
                client_sock.close()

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

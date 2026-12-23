import socket
import threading

from config import PORT
from protocol import CLIENT_CMD_DISCONNECT, recv_message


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

    def handle_client(self, client_sock: socket.socket, addr: tuple):
        while True:
            print()

            # Retrieving message
            msg = recv_message(client_sock)
            if msg == None:
                print(f'[System] {addr} closed unexpectedly, terminating.')
                return

            # Processing message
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

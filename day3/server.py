import socket
import threading

from config import PORT
from protocol import (send_message, recv_message, CLIENT_CMD_DISCONNECT,
                      SERVER_SIG_OK, SERVER_SIG_CLOSED)


class Server:
    def __init__(self):
        self.address = (get_local_ip(), PORT)

        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(self.address)

        self.clients = []
        self.is_closed = False

    def listen(self):
        self.sock.listen()
        print(f'[System] Server started on {self.address[0]}:{self.address[1]}')

        try:
            self.main()
        except KeyboardInterrupt:
            print('\n[System] Keyboard interrupt! Closing server...')

        self.close()

    def main(self):
        while True:
            client_sock, addr = self.sock.accept()
            self.clients.append((client_sock, addr))

            print(f'[System] New connection from {addr}')
            print(f'[System] Active connections: {len(self.clients)}')

            # Dedicate a thread for each client as socket.recv() is blocking
            thread = threading.Thread(
                target=self.handle_client,
                args=(client_sock, addr),
                name=f'{addr}'
            )
            thread.start()

    def handle_client(self, client_sock: socket.socket, addr: tuple):
        # Runs on the separate client thread independent from the main loop
        while True:
            print()

            # RECEIVING MESSAGE
            msg = recv_message(client_sock)
            if msg == None:
                print(f'[System] {addr} closed unexpectedly, terminating.')
                return

            if self.is_closed:  # Tell the client the server has closed and remove them
                send_message(client_sock, SERVER_SIG_CLOSED)
                self.remove_client(client_sock, addr)
                return

            # PROCESSING MESSAGE
            if msg == CLIENT_CMD_DISCONNECT:
                print(f'[{addr}] disconnected.')
                self.remove_client(client_sock, addr)
                return

            print(f'[{addr}]: {msg}')

            # SENDING RESPONSE
            send_message(client_sock, SERVER_SIG_OK)

    def remove_client(self, client_sock: socket.socket, addr: tuple):
        self.clients.remove((client_sock, addr))
        client_sock.close()

        print(f'[System] Active connections: {len(self.clients)}')
        print()

    def close(self):
        self.is_closed = True
        self.sock.close()

        print('[System] Server socket closed. Waiting for remaining clients to disconnect...')

        # Checking for thread count rather than client count here to ensure all threads are
        # complete before printing closing message
        while threading.active_count() > 1:
            pass
        print('[System] Server closed successfully.')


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

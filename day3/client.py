import socket

from config import PORT
from protocol import (send_message, recv_message, CLIENT_CMD_DISCONNECT,
                      SERVER_SIG_OK, SERVER_SIG_CLOSED)


class Client:
    def __init__(self, server_ip: str):
        self.address = (server_ip, PORT)
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        self.server_closed = False

    def connect(self):
        self.sock.connect(self.address)

        print(f'\n[System] Successfully connected to {self.address[0]}:{self.address[1]}.')
        print(f'[System] Device name: {socket.gethostname()}')
        print(f'[System] Connected as: {self.sock.getsockname()}')

        try:
            self.main()
        except KeyboardInterrupt:
            print('\n[System] Keyboard interrupt!')

        # No need to disconnect if the server has closed since they already removed us
        if not self.server_closed:
            self.disconnect()

        self.sock.close()

    def main(self):
        print(f'Submit a blank message or "{CLIENT_CMD_DISCONNECT}" to disconnect.')

        while True:
            # GETTING MESSAGE
            print('\nEnter your message')
            message = input('>>> ').strip()

            if not message:
                return  # Note that breaking from this loop would run self.disconnect

            if message == CLIENT_CMD_DISCONNECT:
                return

            # SENDING MESSAGE
            send_message(self.sock, message)

            # PROCESSING RESPONSE
            response = recv_message(self.sock)
            if response == SERVER_SIG_OK:
                print('[System] Message received by server.')
                continue

            if response == SERVER_SIG_CLOSED:
                print('[System] Server has already closed!')
                self.server_closed = True
                return

    def disconnect(self):
        print('\n[System] Disconnecting...')
        send_message(self.sock, CLIENT_CMD_DISCONNECT)

        print(f'\n[System] Successfully disconnected from {self.address[0]}:{self.address[1]}.')


if __name__ == "__main__":
    address = input('[System] Enter server address:\n>>> ')

    client = Client(address)
    client.connect()

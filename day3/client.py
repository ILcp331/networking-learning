import socket

from config import PORT
from protocol import CLIENT_CMD_DISCONNECT, send_message


class Client:
    def __init__(self, server_ip: str):
        self.address = (server_ip, PORT)
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    def connect(self):
        self.sock.connect(self.address)

        print(f'\n[System] Successfully connected to {self.address[0]}:{self.address[1]}.')
        print(f'[System] Device name: {socket.gethostname()}')
        print(f'[System] Connected as: {self.sock.getsockname()}')

        try:
            self.main()

        except KeyboardInterrupt:
            print('\n[System] Keyboard interrupt!')

        self.disconnect()

    def main(self):
        print(f'Submit a blank message or "{CLIENT_CMD_DISCONNECT}" to disconnect.')

        while True:
            print('\nEnter your message')
            message = input('>>> ').strip()

            if not message:
                return

            if message == CLIENT_CMD_DISCONNECT:
                return

            send_message(self.sock, message)

    def disconnect(self):
        print('\n[System] Disconnecting...')
        send_message(self.sock, CLIENT_CMD_DISCONNECT)

        self.sock.close()

        print(f'\n[System] Successfully disconnected from {self.address[0]}:{self.address[1]}.')


if __name__ == "__main__":
    address = input('[System] Enter server address:\n>>> ')

    client = Client(address)
    client.connect()

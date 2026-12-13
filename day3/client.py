import socket
from config import PORT, FORMAT, ENDIANNESS, HEADER_SIZE, DISCONNECT_SIGNAL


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
        print(f'Submit a blank message or "{DISCONNECT_SIGNAL}" to disconnect.')

        while True:
            print('\nEnter your message')
            message = input('>>> ').strip()

            if not message:
                return

            if message == DISCONNECT_SIGNAL:
                return

            self.send_str(message)

    def send_str(self, message: str):
        msg_bytes = message.encode(FORMAT)

        msg_length = len(msg_bytes)
        msg_length_bytes = msg_length.to_bytes(HEADER_SIZE, ENDIANNESS)

        print(f'(length) Sending: 0x {msg_length_bytes.hex(' ')}')
        self.sock.send(msg_length_bytes)
        print(f'(message) Sending: 0x {msg_bytes.hex(' ')}')
        self.sock.send(msg_bytes)

    def disconnect(self):
        print('\n[System] Disconnecting...')
        self.send_str(DISCONNECT_SIGNAL)

        # self.sock.shutdown(socket.SHUT_WR)
        self.sock.close()

        print(f'\n[System] Successfully disconnected from {self.address[0]}:{self.address[1]}.')


if __name__ == "__main__":
    address = input('[System] Enter server address:\n>>> ')

    client = Client(address)
    client.connect()

import socket
import atexit

from config import PORT, FORMAT, HEADER_SIZE, PADDING_CHAR, DISCONNECT_SIGNAL


class Client:
    def __init__(self, server_address: tuple[str, int]):
        self.server_addr = server_address

        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.connect(self.server_addr)

        print(f'\n[System] Successfully connected to {self.server_addr[0]}:{self.server_addr[1]}.')
        print(f'[System] Device name: {socket.gethostname()}')
        print(f'[System] Connected as: {self.sock.getsockname()}')
        print(f'Submit a blank message or "{DISCONNECT_SIGNAL}" to disconnect.')

        atexit.register(self.disconnect)

        self.mainloop()

    def send_message(self, message: str):
        msg = message.encode(FORMAT)
        msg_length = len(msg)
        msg_length_send = str(msg_length).encode(FORMAT)

        if len(msg_length_send) > HEADER_SIZE:
            raise ValueError(f'Message too long!')

        msg_length_send += PADDING_CHAR.encode() * (HEADER_SIZE - len(msg_length_send))

        self.sock.send(msg_length_send)
        self.sock.send(msg)

    def disconnect(self):
        print(f'\n[System] Disconnecting...')
        self.send_message(DISCONNECT_SIGNAL)

        self.sock.shutdown(socket.SHUT_WR)
        self.sock.close()

        print(f'[System] Disconnected from {self.server_addr[0]}:{self.server_addr[1]}.')

    def mainloop(self):
        while True:
            print('\nEnter your message:')
            message = input('>>> ')

            if not message or message == DISCONNECT_SIGNAL:
                break

            self.send_message(message)


if __name__ == "__main__":
    server_ip = input('[System] Enter server address:\n>>> ')

    client = Client((server_ip, PORT))

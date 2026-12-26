import socket

# CONSTANTS
FORMAT = 'utf-8'
ENDIANNESS = 'big'
HEADER_SIZE = 4

CLIENT_CMD_DISCONNECT = '/leave'

SERVER_SIG_OK = '<ok>'
SERVER_SIG_CLOSED = '<closed>'


# FUNCTIONS
def recvall(sock: socket.socket, length_bytes: int) -> str:
    received_bytes = b''
    chunk_count = 0

    while len(received_bytes) < length_bytes:
        chunk_count += 1

        chunk = sock.recv(length_bytes - len(received_bytes))
        if not chunk:
            print('Peer closed unexpectedly, returning partial message. '
                  f'(only got {len(received_bytes)}/{length_bytes} bytes)')
            break

        print(f'(msg chunk #{chunk_count}) Received: 0x {chunk.hex(' ')}')
        received_bytes += chunk

    print(f'Transmission complete after {chunk_count} chunk(s).')
    return received_bytes.decode(FORMAT)


def send_message(sock: socket.socket, message: str) -> None:
    msg_bytes = message.encode(FORMAT)

    # Sending header
    msg_length = len(msg_bytes)
    msg_length_bytes = msg_length.to_bytes(HEADER_SIZE, ENDIANNESS)

    print(f'(head len) Sending: 0x {msg_length_bytes.hex(' ')}')
    sock.send(msg_length_bytes)

    # Sending body
    print(f'(body) Sending: 0x {msg_bytes.hex(' ')}')
    sock.sendall(msg_bytes)


def recv_message(sock: socket.socket) -> str | None:
    # Reading header
    msg_length_bytes = sock.recv(HEADER_SIZE)
    if not msg_length_bytes:  # FIN signal (sock.recv gives b'')
        return
    print(f'(length) Received: 0x {msg_length_bytes.hex(' ')}')

    msg_length = int.from_bytes(msg_length_bytes, ENDIANNESS)
    print(f'(length) Decoded: {msg_length} bytes')

    # Reading body
    msg = recvall(sock, msg_length)
    return msg

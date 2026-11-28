import socket  # noqa: F401
import struct
import threading

def handle_client(conn):
    while True:
        data = conn.recv(256)
        if not data:
            break
        supported_apis = [
            (18, 0, 4),
            (75, 0, 0)
        ]
        correlation_id = data[8:12]
        api_version = int.from_bytes(data[6:8], "big")
        err_code = 0 if api_version <= 4 else 35
        api_keys_len = len(supported_apis) + 1
        tag_buffer = data[23:23]
        throttle_time_ms = 0
        tag_buffer = 0
        entries = b""
        for api_key, min_v, max_v in supported_apis:
            entries += (
                struct.pack(">h", api_key)
                + struct.pack(">h", min_v)
                + struct.pack(">h", max_v)
                + struct.pack(">b", tag_buffer)
            )


        body = (
                struct.pack(">h", err_code)
                + struct.pack(">b", api_keys_len)
                + entries
                + struct.pack(">i", throttle_time_ms)
                + struct.pack(">b", tag_buffer)
        )

        payload = correlation_id + body
        response = struct.pack(">i", len(payload)) + payload
        conn.sendall(response)

def main():
    # You can use print statements as follows for debugging,
    # they'll be visible when running tests.
    print("Logs from your program will appear here!")

    # TODO: Uncomment the code below to pass the first stage
    server = socket.create_server(("localhost", 9092), reuse_port=True)
    while True:
        conn, _ = server.accept()
        t = threading.Thread(target=handle_client, args=(conn,))
        t.start()


if __name__ == "__main__":
    main()

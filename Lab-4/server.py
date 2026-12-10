import socket
from pathlib import Path

HOST = '127.0.0.1'
PORT = 5003

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.bind((HOST, PORT))
    server.listen()
    print(f'Сервер працює на {HOST}:{PORT}')

    while True:
        connection, address = server.accept()
        with connection:
            print(f'Підключився клієнт: {address}')
            with connection.makefile('rb') as data:
                filename = Path(data.readline().decode('utf-8').strip()).name
                file_size = int(data.readline().decode('utf-8').strip())

                with open('received_' + filename, 'wb') as file:
                    remaining = file_size
                    while remaining > 0:
                        chunk = data.read(min(4096, remaining))
                        if not chunk:
                            break
                        file.write(chunk)
                        remaining -= len(chunk)

                if remaining == 0:
                    connection.sendall('Файл отримано'.encode('utf-8'))
                    print(f'Файл received_{filename} збережено')
                else:
                    print('З’єднання обірвалося до завершення передачі')

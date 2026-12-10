import socket
from pathlib import Path

HOST = '127.0.0.1'
PORT = 5003

file_path = Path(input('Введіть шлях до текстового файлу: '))

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
    client.settimeout(10)
    client.connect((HOST, PORT))

    client.sendall((file_path.name + '\n').encode('utf-8'))
    client.sendall((str(file_path.stat().st_size) + '\n').encode('utf-8'))
    with open(file_path, 'rb') as file:
        while True:
            chunk = file.read(4096)
            if not chunk:
                break
            client.sendall(chunk)

    try:
        response = client.recv(1024).decode('utf-8')
        print(response)
    except socket.timeout:
        print('Сервер не відповідає. Перевірте, чи запущено server.py.')

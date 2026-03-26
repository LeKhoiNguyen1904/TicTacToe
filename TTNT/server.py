import socket

HOST = '0.0.0.0'  # Lắng nghe tất cả địa chỉ
PORT = 12345

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen(1)
print("🟢 Server đang chờ người chơi kết nối...")

conn, addr = server.accept()
print(f"🔗 Người chơi đã kết nối từ {addr}")

while True:
    data = conn.recv(1024).decode()
    if not data:
        break
    print(f"👤 Người chơi đi: {data}")
    
    move = input("👉 Nước đi của bạn (ví dụ 3,4): ")
    conn.send(move.encode())

conn.close()

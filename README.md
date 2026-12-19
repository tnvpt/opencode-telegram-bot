# OpenCode Telegram — Personal WSL Deployment

Bộ script triển khai cá nhân trên Ubuntu WSL, không phải bản fork mã nguồn bot.
Bot được cài từ [grinev/opencode-telegram-bot](https://github.com/grinev/opencode-telegram-bot).

## Phiên bản đã thử

- Node.js 24.21.0
- OpenCode 2.5.1
- @grinev/opencode-telegram-bot 0.31.0
- 9Router: http://127.0.0.1:20128/v1
- OpenCode cá nhân: http://127.0.0.1:49375

Đường dẫn triển khai: `/home/tuan/project/myproject/opencode-telegram-bot`.
Các script hiện được cấu hình riêng cho user `tuan`, không tự động portable sang máy khác.

## Các file

- `opencode-personal`: chạy OpenCode với môi trường sạch và XDG riêng.
- `telegram-personal`: quản lý daemon bot với cấu hình riêng.
- `setup-personal.py`: tạo mật khẩu server và cấu hình bot; từ chối ghi đè `.env`.
- `check-router.py`: liệt kê model; `--sync-models` cập nhật catalog trong cấu hình cá nhân đã có.
- `verify-connections.py`: kiểm tra localhost authentication và danh tính Telegram, không polling.

## Cài đặt và cấu hình

```bash
npm install -g @grinev/opencode-telegram-bot@0.31.0
```

Cài riêng OpenCode 2.5.1 theo tài liệu chính thức trước khi dùng các wrapper.
Lưu secret bằng terminal cục bộ, không đưa vào Git:

```text
/home/tuan/.config/opencode-personal/secrets/9router-api-key
/home/tuan/.config/opencode-personal/secrets/telegram-bot-token
/home/tuan/.config/opencode-personal/secrets/server-password
```

Thư mục secret cần quyền 700, các file cần quyền 600. Script setup yêu cầu thư mục
secret và file Telegram token đã tồn tại. Chạy setup một lần:

```bash
python3 /home/tuan/project/myproject/opencode-telegram-bot/setup-personal.py
chmod 700 /home/tuan/project/myproject/opencode-telegram-bot/opencode-personal
chmod 700 /home/tuan/project/myproject/opencode-telegram-bot/telegram-personal
```

Cấu hình OpenCode đang dùng nằm ngoài Git tại
`/home/tuan/.config/opencode-personal/opencode/opencode.json`.
Để phục hồi trên máy mới, cần tạo lại cấu hình provider V2 `nine-router`, package
`@opencode/ai/providers/openai-compatible`, baseURL 9Router ở trên, apiKey tham chiếu
`{file:/home/tuan/.config/opencode-personal/secrets/9router-api-key}`,
model mặc định `nine-router/cx/gpt-6.1-sol` và quyền phê duyệt phù hợp theo tài liệu V2.
Đây không phải bộ cài tự động hoàn chỉnh hoặc bản sao lưu credential.

## Chạy nền

Không chạy trùng một Bot Token với polling process khác. Kiểm tra cổng 49375 còn trống
và session tmux chưa tồn tại trước khi khởi động server:

```bash
tmux new-session -d -s opencode-personal-server '/home/tuan/project/myproject/opencode-telegram-bot/opencode-personal serve --hostname 127.0.0.1 --port 49375'
/home/tuan/project/myproject/opencode-telegram-bot/telegram-personal start --daemon
/home/tuan/project/myproject/opencode-telegram-bot/telegram-personal status
```

Dừng riêng bot:

```bash
/home/tuan/project/myproject/opencode-telegram-bot/telegram-personal stop
```

Đóng terminal không dừng tmux/daemon. Chưa thiết lập tự chạy sau reboot Windows/WSL;
sleep, tắt máy hoặc `wsl --shutdown` sẽ làm dịch vụ không khả dụng.

## Sử dụng và an toàn

`/open`, `/projects`, `/new`, `/sessions`, `/status`, `/abort`.
Nhấn nút model → Providers → 9Router Personal để chọn model.
Chọn Plan/Build trực tiếp trong bàn phím bot; bot có thể gửi Build bất kể default_agent.

Đã thử thực tế: prompt tiếng Việt, tạo file với quyền edit Allow once,
và chạy Python kiểm tra nội dung với quyền shell Allow once, exit code 0.

XDG riêng tách cấu hình/credential, **không cách ly filesystem**. Chỉ duyệt dự án
trong `/home/tuan/project/myproject`, không truy cập dự án công ty, không mở API ra
Internet, không bật tự động phê duyệt. Review lệnh shell trước khi Allow once.
Không commit `.env`, token, API key, mật khẩu, log, database hoặc session.

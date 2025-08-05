## Инструкция по запуску
1. **Установите зависимости для бота:**
   ```
   cd bot
   pip install -r requirements.txt
   ```
2. **Запустите Telegram-бота:**
   ```
   python bot.py
   ```
3. **Установите зависимости для веб-приложения:**
   ```
   cd webapp
   pip install -r requirements.txt
   ```

4. **Запустите веб-приложение:**
   ```
   python app.py
   ```

5. **Скачайте с сайта приложение для создание внешней ссылки. Вот сайт для скачивания https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/**
   ```
         Путь к приложению он должен выглядить вот так
                     ⬇️
   & "D:\cloudflared\cloudflared-windows-amd64.exe" tunnel --url http://127.0.0.1:5000
   ```
6.**Закинуть ссылку в бота**
## Уже создан квиз про химию с 5 вопросами. когда вы будите присылать боту /addquiz то старый квиз будет автомотически удаляться
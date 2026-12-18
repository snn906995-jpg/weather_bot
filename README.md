# Nazlıbot (Hava və geyim)

Ubuntu VM üzərində Docker Compose ilə işləyən Telegram hava proqnozu və geyim tövsiyəsi botu.

## Texnologiyalar
- Python
- python-telegram-bot
- Open-Meteo API
- Docker / Docker Compose

## Arxitektura
```mermaid
flowchart LR
    U[İstifadəçi] --> T[Telegram API]
    T <--> B[Docker: bot.py - Ubuntu VM]
    B --> O[Open-Meteo API]
```
*(Hər səhər 07:00 planlı göndəriş)*

## İşə salma
```bash
git clone [https://github.com/snn906995-jpg/weather_bot.git](https://github.com/snn906995-jpg/weather_bot.git)
cd weather_bot
cp .env.example .env
nano .env
docker compose up -d --build
docker compose logs -f
```

## Komanda bölgüsü
- Bot məntiqi: Nazile
- Docker / VM quraşdırma: Nazile
- Sənədləşmə və təqdimat: Ayla

# MORFIUS AI — From Zero to Income

**Relay 0.1.0** keeps two sessions from silently replacing each other's work. A writer supplies the revision it read. SQLite checks it inside a write transaction. Only the latest note is printed, so a new session can resume without reading the transcript.

## Try it offline
Use Python 3.9+ with SQLite. In a fresh copy, open Terminal in the folder containing relay.py. No packages or accounts required.

```sh
python3 -B -m unittest discover -s tests -v
python3 relay.py save 0 examples/start.md
python3 relay.py show
python3 relay.py save 1 examples/review.md
python3 relay.py save 1 examples/start.md
python3 relay.py show
```

The second save returns 2. The third deliberately fails with Conflict. The last command should still show revision 2 and “request review”. Read the latest note, reconcile changes manually and save a complete UTF-8 note using the revision you read. An immediate identical retry returns the same number. Keep one working directory per project. See [security](SECURITY.md) before using real data.

## Запуск на русском
Relay сохраняет короткую запись для следующего чата и отклоняет запись из устаревшей сессии. Нужен Python 3.9+ с SQLite. Откройте Терминал в свежей копии папки с relay.py и выполните команды выше по очереди. Первые две записи получат номера 1 и 2. Ошибка Conflict в предпоследней команде ожидаема. Последняя покажет версию 2. Для продолжения создайте отдельный текстовый файл UTF-8 с целью, проверенными фактами, ограничениями и следующим шагом. Выполните python3 relay.py save 2 note.txt, если последняя прочитанная версия была 2. При конфликте прочитайте show и объедините изменения вручную.

Каждому проекту нужна своя папка. База .relay.sqlite хранит все версии открытым текстом. Используйте учебные данные. В чат переносите только проверенное содержимое. Автоматической синхронизации нет.

[Experiment](EXPERIMENT.md) · [Costs](COSTS.md) · [Roadmap](ROADMAP.md) · [Contributing](CONTRIBUTING.md)

# Сады призмы

Центральный двор с армиллярной сферой соединён пятью мостами с тематическими садами. Выбирай любую арку. Посети все пять садов и вернись во двор, чтобы завершить экспедицию.

## Открыть карту в Roblox Studio

1. Скачай [PrismRun.zip](https://github.com/areznikov2013-lang/roblox1/raw/refs/heads/main/PrismRun/PrismRun.zip) и распакуй его.
2. В Roblox Studio выбери **File → Open from File** и открой **PrismRun.rbxlx**.
3. Нажми **Play**, чтобы увидеть переливы воды и брызги. Стены, чаши и арки можно редактировать прямо в Studio.

## Изменить и собрать карту

Геометрия садов находится в `PrismRun/build.py`, запись объектов Studio в `PrismRun/place.py`. Правила исследования и клиентские эффекты лежат в соседних Lua-файлах. Для повторной сборки нужен Python 3.

```sh
python3 PrismRun/build.py
```

Команда создаёт файл места и обновляет ZIP для скачивания. Добавь изменённые исходники и ZIP в один коммит. GitHub Actions проверяет, совпадает ли карта в архиве с картой из исходников, и сохраняет `PrismRun.rbxlx` как артефакт `roblox1-studio`.

## Отдельный стартовый шаблон Rojo

В `src/` сохранён исходный шаблон с площадкой для экспериментов с Rojo. Чтобы запустить его, установи [Rokit](https://github.com/rojo-rbx/rokit), затем выполни команды в терминале на компьютере с Roblox Studio.

```sh
git clone https://github.com/areznikov2013-lang/roblox1.git
cd roblox1
rokit install
rojo plugin install
rojo build -o roblox1.rbxl
rojo serve
```

Оставь терминал открытым. Открой собранный файл в Studio и выбери **Plugins → Rojo → Connect**. Изменения файлов появятся в Studio. Серверные скрипты с расширением `.server.luau` хранятся в `src/server/`, клиентские `.client.luau` в `src/client/`, модели мира в `src/world/`.

Rojo собирает шаблон из файлов репозитория. Чтобы включить модель, созданную вручную в Studio, сохрани её в `src/world/` как `.rbxm` или `.rbxmx` и отправь изменение в Git.

## Подключить публикацию

1. Открой сборку в Roblox Studio и выбери **File → Publish to Roblox** (в некоторых версиях **Publish**). Создай новую игру. В [Creator Dashboard](https://create.roblox.com/dashboard/creations) открой её раздел **Places** и скопируй **Place ID** стартового места из адреса страницы после `/places/`.
2. Открой [настройки переменных GitHub Actions](https://github.com/areznikov2013-lang/roblox1/settings/variables/actions). Создай repository variable `ROBLOX_PLACE_ID` с этим числом.
3. В [Creator Dashboard → API Keys](https://create.roblox.com/dashboard/credentials) создай персональный ключ Open Cloud. Выбери разрешение **universe → publish** для этой игры. Сохрани значение в [секретах GitHub Actions](https://github.com/areznikov2013-lang/roblox1/settings/secrets/actions) как repository secret `ROBLOX_API_KEY`.
4. Для каждого релиза открой **Actions → Roblox Studio → Run workflow**, выбери `main`, включи **Publish this build to the configured Roblox place** и нажми **Run workflow**. Это заменит содержимое указанного места собранным миром. В журнале шага **Publish to Roblox** появятся Place ID и номер опубликованной версии.

[Документация Roblox по публикации и ограничениям типов объектов](https://create.roblox.com/docs/cloud/guides/usage-place-publishing)

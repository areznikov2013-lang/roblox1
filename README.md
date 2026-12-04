# roblox1

Стартовый проект Roblox Studio с площадкой и точкой появления игрока. GitHub Actions собирает файл `roblox1.rbxl` при изменениях в `main` и в pull request. Публикация запускается вручную.

## Открыть игру в Studio

1. Открой [сборки Roblox Studio](https://github.com/areznikov2013-lang/roblox1/actions/workflows/roblox.yml) и выбери успешный запуск для `main`.
2. В разделе **Artifacts** скачай `roblox1-studio`, распакуй архив и открой `roblox1.rbxl` в Roblox Studio.
3. Нажми **Play**. Персонаж появится на площадке.

## Разрабатывать через Rojo

Установи [Rokit](https://github.com/rojo-rbx/rokit), затем выполни команды в терминале на компьютере с Roblox Studio.

```sh
git clone https://github.com/areznikov2013-lang/roblox1.git
cd roblox1
rokit install
rojo plugin install
rojo build -o roblox1.rbxl
rojo serve
```

Оставь терминал открытым. Открой собранный файл в Studio и выбери **Plugins → Rojo → Connect**. Изменения файлов появятся в Studio. Серверные скрипты с расширением `.server.luau` хранятся в `src/server/`, клиентские `.client.luau` в `src/client/`, модели мира в `src/world/`.

GitHub собирает мир из файлов репозитория. Чтобы включить модель, созданную вручную в Studio, сохрани её в `src/world/` как `.rbxm` или `.rbxmx` и отправь изменение в Git.

## Подключить публикацию

1. Открой сборку в Roblox Studio и выбери **File → Publish to Roblox** (в некоторых версиях **Publish**). Создай новую игру. В [Creator Dashboard](https://create.roblox.com/dashboard/creations) открой её раздел **Places** и скопируй **Place ID** стартового места из адреса страницы после `/places/`.
2. Открой [настройки переменных GitHub Actions](https://github.com/areznikov2013-lang/roblox1/settings/variables/actions). Создай repository variable `ROBLOX_PLACE_ID` с этим числом.
3. В [Creator Dashboard → API Keys](https://create.roblox.com/dashboard/credentials) создай персональный ключ Open Cloud. Выбери разрешение **universe → publish** для этой игры. Сохрани значение в [секретах GitHub Actions](https://github.com/areznikov2013-lang/roblox1/settings/secrets/actions) как repository secret `ROBLOX_API_KEY`.
4. Для каждого релиза открой **Actions → Roblox Studio → Run workflow**, выбери `main`, включи **Publish this build to the configured Roblox place** и нажми **Run workflow**. Это заменит содержимое указанного места собранным миром. В журнале шага **Publish to Roblox** появятся Place ID и номер опубликованной версии.

[Документация Roblox по публикации и ограничениям типов объектов](https://create.roblox.com/docs/cloud/guides/usage-place-publishing)

# Exorcist — Calico

![Exorcist — Calico](images/exorcist-calico/loading-v1.png)

**ReinForce Workshop** · ReinForce · Deadlock · 1.0.0 · Free / Бесплатно

[English](#english) · [Русский](#русский) · [GitHub Releases](https://github.com/Rein4orce/ReinForce-Workshop/releases)

## English

This is my first mod (skin) for Deadlock, which reimagines Calico's appearance.

The mod was made primarily using AI tools, just so you know.

**What's changed:**
- Character model
- Familiar model
- Ability icons
- Ability visuals
- Character portraits
- Visual effects (VFX)

**How to install:**

[Installation instructions](#manual-installation)

Feel free to follow my Russian-speaking Twitch channel:

<https://www.twitch.tv/reinforce__>

I hope you enjoy using it! :)

---

## Русский

Это мой первый мод (скин) для Deadlock, который меняет внешний вид Калико.

Мод был создан преимущественно с помощью ИИ — просто чтобы вы знали.

**Что изменено:**
- Модель персонажа
- Модель фамильяра
- Иконки способностей
- Визуальное оформление способностей
- Портреты персонажа
- Визуальные эффекты (VFX)

**Как установить:**

[Инструкция по установке](#установка-вручную)

Буду рад видеть вас на моём Twitch-канале:

<https://www.twitch.tv/reinforce__>

Надеюсь, вам понравится скин! :)

---

## Manual installation

[GitHub Releases](https://github.com/Rein4orce/ReinForce-Workshop/releases) is the download source for Windows and Steam. If the ZIP is missing, the skin is not available yet. GitHub’s **Source code** archives contain the repository files.

Manual installation is the current distribution method. Native DMM integration is pending testing in a stable client. Use one copy of Exorcist at a time. Disable other Calico replacements and any mod that conflicts with the same HUD or effects. If a mod manager already controls your add-ons, avoid mixing managed and manual copies.

1. **Download and extract.** Under **Assets**, download `exorcist-calico.zip`. Extract it to a temporary folder. It should contain exactly one file, `exorcist-calico.vpk`. To verify the ZIP, run `Get-FileHash .\exorcist-calico.zip -Algorithm SHA256` in PowerShell in the download folder and compare it with the release notes.
2. **Find the game.** Close Deadlock. In the Steam Library, right-click **Deadlock → Manage → Browse local files**. Open `game\citadel`. Create an `addons` folder there if needed.
3. **Choose a free filename.** In File Explorer, enable **View → Show → File name extensions**. Rename the extracted VPK to an unused name from `pak01_dir.vpk` through `pak99_dir.vpk`. For example, if 01 and 02 are taken, use `pak03_dir.vpk` if it is free. Keep a note of your number for updates and removal.
4. **Copy the renamed VPK** directly into `game\citadel\addons`. Never overwrite another mod or any file in the parent `citadel` folder. Leave the ZIP outside the game.

### Enable add-ons

Open `game\citadel\gameinfo.gi` in a text editor. Find **FileSystem → SearchPaths**. If the two add-on entries below are already present in the correct order, skip the edit.

Back up `gameinfo.gi` outside the game folder before making changes. Insert only missing entries immediately above the existing `Write citadel` line. The relevant part should look like this:

```text
Game    citadel/addons
Mod     citadel
Write   citadel
```

Keep all other entries and the original filename. Do not duplicate `Write citadel`. If your file differs substantially or a manager controls these entries, stop and check the [current manual installation guide](https://deadlockmods.app/how-to-install-deadlock-mods) before editing.

Save, launch Deadlock and check Calico in the Sandbox. Updates and Steam file verification may reset the search paths. Check the current file again if the skin stops loading.

## Update

Close Deadlock. Download and verify the new ZIP. Move your previous Exorcist VPK outside the game folder as a backup. Install the new VPK using the same number. If you need to roll back, move the new file out and restore the previous copy. Keep only one version in `addons`.

## Remove

Close Deadlock and move only the Exorcist VPK you recorded out of `game\citadel\addons`. Launch the game to check that the original appearance has returned. Leave shared search paths in place if any other mod uses them. If you added entries solely for Exorcist and want to undo the edit, remove only the lines you added. Keep the existing `Write citadel` line and any changes made by later game updates.

## Support

[Report an issue](https://github.com/Rein4orce/ReinForce-Workshop/issues) with your game build, Exorcist version, other enabled mods and a screenshot if useful. Remove personal information from screenshots and logs.

Unofficial community project. Deadlock and Calico belong to Valve. This project is not affiliated with or endorsed by Valve.

---

## Установка вручную

Инструкция для Windows и Steam. Пока доступна только ручная установка. Интеграция DMM ожидает проверки в стабильной версии клиента. Используйте только одну версию Exorcist. Отключите другие замены Калико и моды, которые меняют те же элементы интерфейса и эффекты. Если у вас уже есть версия скина в менеджере модов, отключите её перед ручной установкой.

1. **Скачайте архив.** Откройте [GitHub Releases](https://github.com/Rein4orce/ReinForce-Workshop/releases) и найдите в разделе **Assets** файл `exorcist-calico.zip`. Если этого файла нет, скин ещё не опубликован. В архивах **Source code** лежат файлы репозитория.
2. **Проверьте и распакуйте ZIP.** Для проверки откройте PowerShell в папке загрузки и выполните `Get-FileHash .\exorcist-calico.zip -Algorithm SHA256`. Сравните результат с SHA-256 в описании релиза. Распакуйте ZIP во временную папку. Внутри должен быть только `exorcist-calico.vpk`.
3. **Откройте папку игры.** Закройте Deadlock. В библиотеке Steam нажмите правой кнопкой на Deadlock и выберите **Управление → Просмотреть локальные файлы**. Перейдите в `game\citadel`. Если папки `addons` нет, создайте её.
4. **Выберите свободное имя.** В Проводнике включите отображение расширений файлов. Переименуйте извлечённый VPK по шаблону от `pak01_dir.vpk` до `pak99_dir.vpk`. Например, если номера 01 и 02 заняты, а 03 свободен, выберите `pak03_dir.vpk`. Запишите номер для обновления и удаления.
5. **Скопируйте переименованный VPK** прямо в `game\citadel\addons`. Не заменяйте чужие моды или файлы в родительской папке `citadel`. Сам ZIP оставьте за пределами игры.

### Подключение папки addons

Откройте `game\citadel\gameinfo.gi` в текстовом редакторе и найдите блок **FileSystem → SearchPaths**. Если первые две строки из примера уже стоят в нужном порядке, менять файл не требуется.

Перед правкой сохраните копию `gameinfo.gi` вне папки игры. Добавьте только недостающие строки перед существующей строкой `Write citadel`. Нужный фрагмент должен выглядеть так:

```text
Game    citadel/addons
Mod     citadel
Write   citadel
```

Сохраните остальные строки и имя файла. Не дублируйте `Write citadel`. Если файл устроен иначе или этими строками управляет менеджер модов, сначала сверьтесь с [руководством по ручной установке](https://deadlockmods.app/how-to-install-deadlock-mods).

Запустите Deadlock и проверьте Калико в песочнице. Обновление игры или проверка целостности файлов Steam могут сбросить настройки. Если скин перестал загружаться, проверьте текущий `gameinfo.gi`.

### Обновление

Закройте игру. Скачайте и проверьте новый ZIP. Перенесите предыдущий VPK Exorcist в резервную папку вне игры. Установите новый VPK под тем же номером. Чтобы вернуться к прежней версии, уберите новый файл и верните резервную копию.

### Удаление

Закройте игру и переместите из `game\citadel\addons` только файл Exorcist с записанным номером. Запустите игру и проверьте, что вернулся обычный вид Калико. Если другие моды используют папку `addons`, оставьте настройки. Если вы добавляли строки только ради Exorcist, можно убрать именно их. Сохраните исходную строку `Write citadel` и изменения, внесённые обновлениями игры.

### Поддержка

[Сообщить о проблеме](https://github.com/Rein4orce/ReinForce-Workshop/issues). Укажите версии игры и скина, другие активные моды и при необходимости приложите скриншот без личных данных.

Это неофициальный проект сообщества. Deadlock и Калико принадлежат Valve. Проект не связан с Valve и не получил её официального одобрения.

# Exorcist — Calico

![Exorcist — Calico](images/exorcist-calico/loading-v1.png)

**ReinForce Workshop** · ReinForce · Deadlock · 1.0.0 · Free / Бесплатно

**[Download / Скачать ZIP · 1.0.0](https://github.com/Rein4orce/ReinForce-Workshop/releases/download/v1.0.0/exorcist-calico.zip)** · [SHA256SUMS.txt](https://github.com/Rein4orce/ReinForce-Workshop/releases/download/v1.0.0/SHA256SUMS.txt) · [Release notes / О релизе](https://github.com/Rein4orce/ReinForce-Workshop/releases/tag/v1.0.0)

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

1. [Deadlock Mod Manager](#method-1-deadlock-mod-manager-recommended) **(recommended)** — import the ZIP or VPK as a local mod.
2. [Manual installation](#method-2-manual-installation) — install the VPK yourself without a mod manager.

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

1. [Установка через Deadlock Mod Manager](#способ-1-установка-через-dmm-рекомендуем) **(рекомендуем)** — импортируйте ZIP или VPK как локальный мод.
2. [Ручная установка](#способ-2-ручная-установка) — установите VPK самостоятельно без менеджера модов.

Буду рад видеть вас на моём Twitch-канале:

<https://www.twitch.tv/reinforce__>

Надеюсь, вам понравится скин! :)

---

<a name="manual-installation"></a>

## Installation

Choose one method. Close Deadlock before installing, updating or removing the skin. Use only one copy of Exorcist. Disable other Calico skins and mods that replace the same HUD, effects or post-match scenes. If you already installed Exorcist manually, move that VPK out of `addons` before using DMM.

### Method 1. Deadlock Mod Manager (recommended)

DMM 2.3.0 can import the ZIP or VPK directly from your computer. You can then turn the skin on or off without renaming files.

1. Install [Deadlock Mod Manager (DMM)](https://deadlockmods.app/) and open it. These steps use DMM **2.3.0**.
2. Open [GitHub Releases](https://github.com/Rein4orce/ReinForce-Workshop/releases) and download **exorcist-calico.zip** under **Assets**. Skip the **Source code** archives.
3. In DMM, open **Mods Library → Add mods → Add Local Mod**.
4. Click **Drop files/folders here, or click to select** and choose the ZIP, or drag it onto that area. If you already extracted the ZIP, you can select `exorcist-calico.vpk` instead. Import only one of the two files. DMM handles the game filename.
5. In **Finalize details**, enter **Exorcist — Calico** in **Name** and click **Add**. This adds the skin to your library with its switch off.
6. Return to **Mods Library → All**, find **Exorcist — Calico** and turn its switch on. Check that the skin appears under **Installed**, then launch Deadlock and check Calico in the Sandbox.

**Manage the local copy** in **Mods Library → All** with Deadlock closed.

- **Disable or enable again.** Turn the switch off or on. Disabling keeps the skin in the library.
- **Remove.** Turn the switch off, click the trash icon (**Remove mod**) on the Exorcist card and confirm **Delete**. DMM deletes the library entry and its managed files. Keep a separate copy of the ZIP if you want to reinstall.
- **Update.** DMM does not check GitHub Releases for this local import. Download the new ZIP first and keep the previous ZIP for rollback. Remove the old entry as above, then repeat steps 3–6 with the new ZIP.

See the [official DMM library guide](https://docs.deadlockmods.app/using-mod-manager/library) for more on local imports.

### Method 2. Manual installation

Use this alternative on Windows and Steam if you prefer to manage files yourself. Close Deadlock and disable any copy of Exorcist in DMM before you start.

1. **Download and extract.** Open [GitHub Releases](https://github.com/Rein4orce/ReinForce-Workshop/releases) and under **Assets**, download `exorcist-calico.zip`. Extract it to a temporary folder. It should contain exactly one file, `exorcist-calico.vpk`. To verify the ZIP, run `Get-FileHash .\exorcist-calico.zip -Algorithm SHA256` in PowerShell in the download folder and compare it with the release notes.
2. **Find the game.** Close Deadlock. In the Steam Library, right-click **Deadlock → Manage → Browse local files**. Open `game\citadel`. Create an `addons` folder there if needed.
3. **Choose a free filename.** In File Explorer, enable **View → Show → File name extensions**. Rename the extracted VPK to an unused name from `pak01_dir.vpk` through `pak99_dir.vpk`. For example, if 01 and 02 are taken, use `pak03_dir.vpk` if it is free. Keep a note of your number for updates and removal.
4. **Copy the renamed VPK** directly into `game\citadel\addons`. Never overwrite another mod or any file in the parent `citadel` folder. Leave the ZIP outside the game.

#### Enable add-ons

Open `game\citadel\gameinfo.gi` in a text editor. Find **FileSystem → SearchPaths**. If the two add-on entries below are already present in the correct order, skip the edit.

Back up `gameinfo.gi` outside the game folder before making changes. Insert only missing entries immediately above the existing `Write citadel` line. The relevant part should look like this:

```text
Game    citadel/addons
Mod     citadel
Write   citadel
```

Keep all other entries and the original filename. Do not duplicate `Write citadel`. If your file differs substantially or a manager controls these entries, stop and check the [current manual installation guide](https://deadlockmods.app/how-to-install-deadlock-mods) before editing.

Save, launch Deadlock and check Calico in the Sandbox. Updates and Steam file verification may reset the search paths. Check the current file again if the skin stops loading.

#### Update

Close Deadlock. Download and verify the new ZIP. Move your previous Exorcist VPK outside the game folder as a backup. Install the new VPK using the same number. If you need to roll back, move the new file out and restore the previous copy. Keep only one version in `addons`.

#### Remove

Close Deadlock and move only the Exorcist VPK you recorded out of `game\citadel\addons`. Launch the game to check that the original appearance has returned. Leave shared search paths in place if any other mod uses them. If you added entries solely for Exorcist and want to undo the edit, remove only the lines you added. Keep the existing `Write citadel` line and any changes made by later game updates.

### Future DMM integration

Local import works today with a file you download yourself. Direct installation and updates through the ReinForce Workshop catalog are planned after a stable DMM release supports Native Custom Mod Sources and we have tested the integration.

## Support

[Report an issue](https://github.com/Rein4orce/ReinForce-Workshop/issues) with your game build, Exorcist version, other enabled mods and a screenshot if useful. Remove personal information from screenshots and logs.

Unofficial community project. Deadlock and Calico belong to Valve. This project is not affiliated with or endorsed by Valve.

---

<a name="установка-вручную"></a>

## Установка

Выберите один способ. Перед установкой, обновлением или удалением закройте Deadlock. Используйте только одну копию Exorcist. Отключите другие скины Калико и моды, которые меняют тот же интерфейс, эффекты или сцены после матча. Если вы уже устанавливали Exorcist вручную, перед импортом в DMM перенесите его VPK из `addons` в отдельную папку.

### Способ 1. Установка через DMM (рекомендуем)

DMM 2.3.0 позволяет импортировать ZIP или VPK с компьютера. Скин можно включать и отключать без переименования файлов.

1. Установите [Deadlock Mod Manager (DMM)](https://deadlockmods.app/) и откройте его. Инструкция рассчитана на DMM **2.3.0**. Часть кнопок в русской версии подписана по-английски.
2. Откройте [GitHub Releases](https://github.com/Rein4orce/ReinForce-Workshop/releases) и скачайте **exorcist-calico.zip** из раздела **Assets**. Архивы **Source code** для установки не подходят.
3. В DMM откройте **Библиотека модов → Add mods → Добавить локальный мод**. В английском интерфейсе этот путь выглядит так — **Mods Library → Add mods → Add Local Mod**.
4. Нажмите **Drop files/folders here, or click to select** и выберите ZIP или перетащите архив в эту область. Если ZIP уже распакован, можно выбрать `exorcist-calico.vpk`. Импортируйте только один из двух файлов. DMM сам назначит игровое имя файла.
5. В окне **Finalize details** введите **Exorcist — Calico** в поле **Name** и нажмите **Add**. Скин появится в библиотеке выключенным.
6. Вернитесь в **Библиотека модов → All**, найдите **Exorcist — Calico** и включите переключатель на карточке. Убедитесь, что скин появился на вкладке **Installed**. Запустите Deadlock и проверьте Калико в песочнице.

**Управление локальной копией.** Закройте Deadlock и откройте **Библиотека модов → All**.

- **Отключение и повторное включение.** Выключите или включите переключатель. Отключённый скин остаётся в библиотеке.
- **Удаление.** Выключите скин, нажмите значок корзины (**Remove mod**) на карточке Exorcist и подтвердите удаление кнопкой **Delete**. DMM удалит запись и файлы скина, которыми управляет. Для повторной установки сохраните ZIP отдельно.
- **Обновление.** Для локальной копии DMM не проверяет GitHub Releases. Сначала скачайте новый ZIP и сохраните предыдущий архив для отката. Удалите старую запись по инструкции выше и повторите шаги 3–6 с новым ZIP.

Подробнее об импорте файлов читайте в [официальной инструкции DMM](https://docs.deadlockmods.app/using-mod-manager/library).

### Способ 2. Ручная установка

Этот способ подойдёт, если вы предпочитаете управлять файлами самостоятельно. Инструкция рассчитана на Windows и Steam. Закройте Deadlock и отключите копию Exorcist в DMM, если она там есть.

1. **Скачайте архив.** Откройте [GitHub Releases](https://github.com/Rein4orce/ReinForce-Workshop/releases) и найдите в разделе **Assets** файл `exorcist-calico.zip`. В архивах **Source code** лежат файлы репозитория.
2. **Проверьте и распакуйте ZIP.** Для проверки откройте PowerShell в папке загрузки и выполните `Get-FileHash .\exorcist-calico.zip -Algorithm SHA256`. Сравните результат с SHA-256 в описании релиза. Распакуйте ZIP во временную папку. Внутри должен быть только `exorcist-calico.vpk`.
3. **Откройте папку игры.** Закройте Deadlock. В библиотеке Steam нажмите правой кнопкой на Deadlock и выберите **Управление → Просмотреть локальные файлы**. Перейдите в `game\citadel`. Если папки `addons` нет, создайте её.
4. **Выберите свободное имя.** В Проводнике включите отображение расширений файлов. Переименуйте извлечённый VPK по шаблону от `pak01_dir.vpk` до `pak99_dir.vpk`. Например, если номера 01 и 02 заняты, а 03 свободен, выберите `pak03_dir.vpk`. Запишите номер для обновления и удаления.
5. **Скопируйте переименованный VPK** прямо в `game\citadel\addons`. Не заменяйте чужие моды или файлы в родительской папке `citadel`. Сам ZIP оставьте за пределами игры.

#### Подключение папки addons

Откройте `game\citadel\gameinfo.gi` в текстовом редакторе и найдите блок **FileSystem → SearchPaths**. Если первые две строки из примера уже стоят в нужном порядке, менять файл не требуется.

Перед правкой сохраните копию `gameinfo.gi` вне папки игры. Добавьте только недостающие строки перед существующей строкой `Write citadel`. Нужный фрагмент должен выглядеть так:

```text
Game    citadel/addons
Mod     citadel
Write   citadel
```

Сохраните остальные строки и имя файла. Не дублируйте `Write citadel`. Если файл устроен иначе или этими строками управляет менеджер модов, сначала сверьтесь с [руководством по ручной установке](https://deadlockmods.app/how-to-install-deadlock-mods).

Запустите Deadlock и проверьте Калико в песочнице. Обновление игры или проверка целостности файлов Steam могут сбросить настройки. Если скин перестал загружаться, проверьте текущий `gameinfo.gi`.

#### Обновление

Закройте игру. Скачайте и проверьте новый ZIP. Перенесите предыдущий VPK Exorcist в резервную папку вне игры. Установите новый VPK под тем же номером. Чтобы вернуться к прежней версии, уберите новый файл и верните резервную копию.

#### Удаление

Закройте игру и переместите из `game\citadel\addons` только файл Exorcist с записанным номером. Запустите игру и проверьте, что вернулся обычный вид Калико. Если другие моды используют папку `addons`, оставьте настройки. Если вы добавляли строки только ради Exorcist, можно убрать именно их. Сохраните исходную строку `Write citadel` и изменения, внесённые обновлениями игры.

### Будущая интеграция DMM

Сейчас вы сами скачиваете файл и импортируете его в DMM. Прямую установку и обновления из каталога ReinForce Workshop планируем добавить после выхода и проверки стабильной версии DMM с поддержкой Native Custom Mod Sources.

## Поддержка

[Сообщить о проблеме](https://github.com/Rein4orce/ReinForce-Workshop/issues). Укажите версии игры и скина, другие активные моды и при необходимости приложите скриншот без личных данных.

Это неофициальный проект сообщества. Deadlock и Калико принадлежат Valve. Проект не связан с Valve и не получил её официального одобрения.

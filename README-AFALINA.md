# rustdesk-server для AltLinux: последний релиз RustDesk (github.com/rustdesk/rustdesk-server), собранный под p11

Клон gear-репозитория ALT `https://git.altlinux.org/gears/r/rustdesk-server.git`.
Ветка **`afalina`** = тег ALT `1.1.16-alt1` (ветка sisyphus) + один наш коммит:

- `Release: alt1.afalina2` и запись в `%changelog` (spec `.gear/rustdesk-server.spec`);
- `patches/rustdesk-server-<версия>-afalina-native-tls.patch` (`Patch100`):
  HTTP-клиент `reqwest` на Linux собирается с `native-tls`, то есть через
  системный OpenSSL (`libssl3`), как upstream уже делает на Windows и
  macOS; в spec добавлены `BuildRequires: libssl-devel pkg-config`;
- `update-sources.sh` и этот файл.

Кроме TLS и системных библиотек («Что встроено и почему») своих изменений в программе нет: это последний релиз сервера RustDesk с
открытым кодом (1.1.16, июль 2026), собранный по gear ALT (в Sisyphus та
же версия), потому что в p11 лежит старая (1.1.12-alt1). Remote
`upstream` = github.com/rustdesk/rustdesk-server, по нему
`update-sources.sh` следит за новыми релизами.

Версии 1.5.x и 1.8.x на сайте RustDesk это другие программы: клиент
rustdesk и платный RustDesk Server Pro. Release выше
`alt1`, поэтому при сборке образа apt выбирает наш пакет вместо пакета из
ветки. Когда в p11 придёт версия не старее нашей, форк можно бросить:
удалить rpm из `~/aflinux/repo` и брать пакет из p11.

Ветки ALT (`sisyphus`, `p11`) не трогаем, все правки только в `afalina`.

Про TLS: библиотеки Rust для HTTP (`reqwest`) уже лежат в `vendor/`
вместе с `native-tls` и `openssl`, потому что upstream включает их для
Windows и macOS, и `Cargo.lock` менять не нужно. Соединения через прокси
в `hbb_common` остаются на rustls, но и они проверяют сертификаты по
системному хранилищу (`rustls-platform-verifier`). При переходе на новую
версию патч надо перенести (переименовать под версию и проверить, что
строка `reqwest` для Linux в `Cargo.toml` прежняя).

Пакет даёт `hbbs` (сервер ID и рандеву), `hbbr` (ретранслятор) и
служебную утилиту `rustdesk-utils` (пара ключей сервера, проверки), службы
`rustdesk-hbbs` и `rustdesk-hbbr`, данные в `/var/lib/rustdesk-server`.

## Сборка и выкладка

```bash
cd ~/aflinux/git/RPM/rustdesk-server
git checkout afalina
~/aflinux/git/RPM/build-gear.sh rustdesk-server
```

rpm попадает в `~/aflinux/repo/x86_64/RPMS.aflinux`, src.rpm в
`~/aflinux/repo/srpm`, индексы пересобираются, ветки и теги уходят
на GitHub. Вручную:

```bash
gear --hasher -- hsh --apt-config=$HOME/apt/apt.conf.p11.x86_64 --no-sisyphus-check ~/hasher_p11
cp ~/hasher_p11/repo/x86_64/RPMS.hasher/rustdesk-server-*afalina*.rpm ~/aflinux/repo/x86_64/RPMS.aflinux/
cp ~/hasher_p11/repo/SRPMS.hasher/rustdesk-server-*afalina*.src.rpm ~/aflinux/repo/srpm/
genbasedir --bloat --topdir=$HOME/aflinux/repo x86_64 aflinux
```

Установка на машине (от root): `apt-get update && apt-get install rustdesk-server`,
затем `systemctl enable --now rustdesk-hbbs rustdesk-hbbr`.

## Обновление на новую версию ALT

### Скриптом

```bash
cd ~/aflinux/git/RPM/rustdesk-server
./update-sources.sh          # проверить релиз на github.com/rustdesk/rustdesk-server
./update-sources.sh -c       # то же + сборка и выкладка (build-gear.sh)
```

Версию скрипт берёт с сайта RustDesk (последний тег релиза в remote
`upstream` = github.com/rustdesk/rustdesk-server). Если ALT уже выпустил
gear этой версии (тег `<версия>-altN`, там подготовлены `vendor/` с
библиотеками Rust и патчи), скрипт переносит на него ветку `afalina`
общим `../update-alt-fork.sh`: `git merge`, Release
`<релиз ALT>.afalina1`, changelog, коммит, тег. Если ALT ещё не
обновился, скрипт ничего не меняет и выходит с кодом 3: обновить вручную
(ниже, «Новая версия upstream раньше ALT»).

Новая версия может требовать Rust новее, чем в p11 (сейчас 1.97): тогда
сборка в hasher падает на cargo, остаться на прежнем теге
(`git reset --hard <прежний тег afalina>` и удалить новый тег).

### Новая версия upstream раньше ALT

Нужны сеть, cargo и cargo-vendor-checksum на этой машине.

1. Влить тег upstream: `git fetch upstream --tags && git merge <версия>`
   (конфликты в `.gear/`, `vendor/`, `patches/` решать в пользу нашей
   стороны, это файлы ALT).
2. Обновить подмодуль `hbb_common` до коммита, на который ссылается тег:
   `git -C hbb_common checkout <коммит>` (ALT держит его каталогом
   `hbb_common/`, правило `tar: hbb_common` в `.gear/rules`).
3. Перевендорить библиотеки Rust: `rm -rf vendor && cargo vendor --locked vendor`,
   проверить `.cargo/config.toml` (источник vendored-sources).
4. Патчи `patches/*-<старая версия>-*.patch` переименовать под новую версию
   и проверить, что ложатся (`patch -p1 --dry-run`).
5. В spec: `Version: <версия>`, `Release: alt0.afalina1`, changelog,
   `git add -A && git commit && gear-create-tag`.
6. `~/aflinux/git/RPM/build-gear.sh rustdesk-server`.

Когда ALT выпустит эту же версию, следующий `./update-sources.sh`
перейдёт на их тег (Release alt1.afalina1 выше alt0).

### Вручную

1. Забрать теги ALT: `git fetch origin --tags`, посмотреть
   `git log --oneline origin/sisyphus -5`.
2. Влить новый тег в afalina: `git merge <тег>` (например 1.1.17-alt1).
   Конфликт в spec: взять spec из тега (`git checkout <тег> -- .gear/rustdesk-server.spec`)
   и заново вписать строку-комментарий AFALINA и `Release: <релиз>.afalina1`.
3. Запись в changelog:
   `add_changelog -e "- Rebuild of Sisyphus <версия> for p11 (AltLinux)." .gear/rustdesk-server.spec`
4. `git commit -a && gear-create-tag`
5. `~/aflinux/git/RPM/build-gear.sh rustdesk-server`

## Что встроено и почему

Все библиотеки Rust приходят из `vendor/` (так собирается пакет и в ALT:
cargo работает без сети, системных crate-пакетов в ALT нет). Библиотеки C,
исходники которых лежат внутри crate, с `afalina2` берутся из p11
(проверено 22.12.2026):

- **SQLite**: патч `patches/rustdesk-server-afalina-system-sqlite.patch`
  (`Patch101`) меняет в `sqlx-core` признак `bundled` на
  `bundled_bindings`, программа связывается с `libsqlite3`;
- **libsodium**: `SODIUM_USE_PKG_CONFIG=1` в spec;
- **zstd**: `ZSTD_SYS_USE_PKG_CONFIG=1` в spec;
- **OpenSSL**: `Patch100`, см. выше.

`%check` останавливает сборку, если hbbs не связан с системными libsqlite3,
libsodium и libssl. Системные зависимости определяет rpm сам.

## Зеркало на GitHub

Репозиторий https://github.com/antioff/rustdesk-server (публичный: AGPL,
форк gear ALT), remote `github`. Пуш идёт сам в конце каждой
`build-gear.sh rustdesk-server`; после коммита без сборки:
`~/aflinux/git/RPM/push-github.sh rustdesk-server`.

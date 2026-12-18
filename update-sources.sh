#!/bin/sh -eu
# Обновить rustdesk-server до последнего релиза с сайта RustDesk
# (github.com/rustdesk/rustdesk-server, сервер с открытым кодом).
#
# Что делает:
#  1) узнаёт последний релиз upstream (теги вида 1.1.16 в remote upstream);
#  2) если он равен Version в spec: «already up to date»;
#  3) если для этой версии в ALT уже есть тег gear (<версия>-altN в
#     git.altlinux.org/gears/r/rustdesk-server, ALT вендорит библиотеки Rust
#     и готовит патчи): переносит ветку afalina на этот тег общим
#     ../update-alt-fork.sh (merge, Release <alt>.afalina1, changelog, тег);
#  4) если в ALT такой версии ещё нет: печатает, как обновить вручную
#     (README-AFALINA.md, «Новая версия upstream раньше ALT»), и выходит с
#     кодом 3, ничего не меняя;
#  5) с ключом -c (только для шага 3): ещё сборка и выкладка.
#
# Запуск: ./update-sources.sh [-c]
export GIT_TERMINAL_PROMPT=0 GIT_ASKPASS=/bin/false
D="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
cd "$D"
UP="$(git ls-remote --tags upstream | sed -n 's|.*refs/tags/\([0-9][0-9.]*\)$|\1|p' | sort -V | tail -1)"
CUR="$(sed -n 's/^Version: //p' .gear/rustdesk-server.spec)"
echo "rustdesk-server upstream: $UP, spec: $CUR"
if [ "$UP" = "$CUR" ]; then
	echo "already up to date"
	exit 0
fi
git fetch -q --tags origin
ALT="$(git tag -l "$UP-alt*" | grep -v afalina | sort -V | tail -1)"
if [ -n "$ALT" ]; then
	echo "ALT has $ALT, moving afalina onto it"
	exec "$D/../update-alt-fork.sh" -d "$D" -b rustdesk-server -t "$ALT" "$@"
fi
echo "upstream $UP is not in ALT gear yet: update by hand, see README-AFALINA.md" >&2
exit 3

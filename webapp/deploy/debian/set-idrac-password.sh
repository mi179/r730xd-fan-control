#!/bin/sh
# 在部署主机上输入 iDRAC 密码：不回显、不进进程参数。
# 先用 IPMI 验一次，通过了才启动面板（避免错密码反复尝试导致 iDRAC 封 IP）。
set -eu
cd "$(dirname "$0")/../.."

trap 'stty echo 2>/dev/null || true' EXIT INT TERM
printf 'iDRAC password: '
stty -echo
IFS= read -r password
stty echo
echo
[ -n "$password" ] || { echo '没有输入，未做任何改动' >&2; exit 1; }

umask 077
mkdir -p secrets
printf '%s' "$password" > secrets/idrac_password
unset password
chown 10001:10001 secrets/idrac_password
chmod 0400 secrets/idrac_password

echo '验证密码…'
docker compose stop    # 容器地址固定，面板开着时临时容器拿不到它
if ! docker compose run --rm --no-deps -T --entrypoint sh r730xd-fan-web -c \
    'IPMI_PASSWORD=$(cat /run/secrets/idrac_password) ipmitool -I lanplus -H "$IDRAC_HOST" -p "$IDRAC_IPMI_PORT" -U "$IDRAC_USER" -E chassis power status'; then
    echo 'IPMI 验证失败：面板没有启动。检查密码后重新运行本脚本。' >&2
    exit 1
fi

docker compose up -d --no-build --force-recreate
docker compose ps

#!/bin/sh
# Только локальный стенд. Vault dev хранит данные в памяти.
set -eu
umask 077
export VAULT_ADDR=http://127.0.0.1:8200
export VAULT_DEV_ROOT_TOKEN_ID="$(cat /proc/sys/kernel/random/uuid)"
# В отдельном примере генерируем новый ключ при запуске Vault.
key="$(cat /proc/sys/kernel/random/uuid)$(cat /proc/sys/kernel/random/uuid)"
rm -f /tmp/ready
# Не выводим стартовый лог dev-сервера с root-токеном.
su-exec vault vault server -dev -dev-listen-address=0.0.0.0:8200 -dev-no-store-token >/dev/null 2>&1 &
pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
trap 'exit 0' TERM INT
export VAULT_TOKEN="$VAULT_DEV_ROOT_TOKEN_ID"
until vault kv list -mount=secret / >/dev/null 2>&1 || vault read sys/mounts/secret >/dev/null 2>&1; do
    kill -0 "$pid"
    sleep 1
done
printf '%s' "$key" | vault kv put -mount=secret planner django_secret_key=- >/dev/null
unset key
vault policy write planner - <<'HCL'
path "secret/data/planner" {
  capabilities = ["read"]
}
HCL
vault token create -policy=planner -no-default-policy -ttl=24h -field=token > /tokens/next
chown 10001:10001 /tokens/next
mv /tokens/next /tokens/api
unset VAULT_TOKEN VAULT_DEV_ROOT_TOKEN_ID
touch /tmp/ready
wait "$pid"

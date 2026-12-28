#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
umask 077
if [[ -f secrets/.ready ]]; then
    printf 'Lab credentials and certificates already exist.\n'
    exit 0
fi
if [[ -e secrets ]]; then
    printf 'A secrets directory already exists. Inspect it locally before initializing.\n' >&2
    exit 1
fi
mkdir -m 700 secrets
mkdir -m 700 secrets/ca
for name in postgres bank_auth bank_accounts bank_payments alice bob admin; do
    openssl rand -hex 24 > "secrets/$name.password"
done
openssl rand -hex 32 > secrets/payments.service
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:3072 -out secrets/jwt.key 2>/dev/null
openssl pkey -in secrets/jwt.key -pubout -out secrets/jwt.pub
openssl req -x509 -newkey rsa:3072 -nodes -days 365 -sha256 \
    -subj '/CN=Zero Trust Bank Lab Root CA' -keyout secrets/ca/ca.key -out secrets/ca.crt \
    -addext 'basicConstraints=critical,CA:TRUE,pathlen:0' \
    -addext 'keyUsage=critical,keyCertSign,cRLSign' 2>/dev/null
openssl req -new -newkey rsa:2048 -nodes -subj '/CN=bank.lab.test' \
    -keyout secrets/tls.key -out secrets/ca/server.csr 2>/dev/null
openssl x509 -req -in secrets/ca/server.csr -CA secrets/ca.crt -CAkey secrets/ca/ca.key \
    -CAcreateserial -days 90 -sha256 -out secrets/tls.crt -extfile security/certificates/server.ext 2>/dev/null
# Compose mounts individual files across UIDs. The host parent stays at mode 0700.
chmod 644 secrets/*.password secrets/payments.service secrets/jwt.{key,pub} secrets/tls.{key,crt}
openssl verify -verify_hostname bank.lab.test -CAfile secrets/ca.crt secrets/tls.crt
touch secrets/.ready

#!/bin/bash
# Creality Hi Unleashed: teste do banco de filamentos do Hi Painel, no computador, com pastas temporárias (não mexe na Hi).
# Com HI_IP definido, usa uma cópia do material_database.json da Hi (SSH na porta 2222) para testar a leitura dos filamentos da Creality.
# Uso: HI_IP=192.168.x.y hi-painel/tests/rodar-teste-filamentos.sh   (sem HI_IP, testa sem os filamentos da Creality)
set -e
cd "$(dirname "$0")/.."
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
mkdir -p "$T/src/dados" "$T/hi" "$T/box"
sed "s#/mnt/UDISK/printer_data/hi#$T/hi#; s#/mnt/UDISK/printer_data/config#$T#" src/dados/arquivos.h > "$T/src/dados/arquivos.h"
sed "s#/mnt/UDISK/creality/userdata/box/material_database.json#$T/box/material_database.json#" src/dados/arquivos.c > "$T/src/dados/arquivos.c"
if [ -n "${HI_IP:-}" ]; then
  ssh -p 2222 -o BatchMode=yes -o ConnectTimeout=8 root@"$HI_IP" 'cat /mnt/UDISK/creality/userdata/box/material_database.json' > "$T/box/material_database.json" || echo '{}' > "$T/box/material_database.json"
else
  echo '{}' > "$T/box/material_database.json"
fi
cc -std=c11 -O1 -Wall -I"$T/src" -Ilib/cjson tests/teste_filamentos.c "$T/src/dados/arquivos.c" lib/cjson/cJSON.c -o "$T/teste"
"$T/teste"

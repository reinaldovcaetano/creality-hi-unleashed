#!/bin/bash
# Creality Hi Unleashed: backup manual das configurações da Hi para o computador (SSH na porta 2222, chave já instalada).
# Guarda: printer_data/config (printer.cfg com a calibração, macros), printer_data/hi (prefs e filamentos do Hi Painel),
# printer_data/database (Moonraker), creality/userdata/config e o banco de materiais. Um arquivo por dia; apaga os de mais de 60 dias.
# Uso: HI_IP=192.168.x.y scripts/backup-hi.sh [--forcar]     (HI_DEST muda a pasta; padrão ./backups)
set -u
: "${HI_IP:?defina HI_IP com o IP da impressora}"
DEST="${HI_DEST:-$PWD/backups}"
LOG="$DEST/backup-hi.log"
ARQ="$DEST/hi-config-$(date +%Y-%m-%d).tgz"
mkdir -p "$DEST"
log(){ echo "$(date '+%Y-%m-%d %H:%M:%S') $*" | tee -a "$LOG"; }
if [ -s "$ARQ" ] && [ "${1:-}" != "--forcar" ]; then log "já existe $ARQ (use --forcar)"; exit 0; fi
SSH=(ssh -p 2222 -o BatchMode=yes -o ConnectTimeout=8 -o StrictHostKeyChecking=accept-new root@"$HI_IP")
if ! "${SSH[@]}" true 2>/dev/null; then log "Hi fora do ar; nada foi apagado"; exit 1; fi
TMP="$ARQ.parcial"
if "${SSH[@]}" 'cd /mnt/UDISK && tar czf - printer_data/config printer_data/hi printer_data/database creality/userdata/config creality/userdata/box/material_database.json 2>/dev/null' > "$TMP" && tar tzf "$TMP" >/dev/null 2>&1 && tar tzf "$TMP" | grep -q "printer_data/config/printer.cfg"; then
  mv "$TMP" "$ARQ"
  log "ok $ARQ ($(du -h "$ARQ" | cut -f1), $(tar tzf "$ARQ" | wc -l | tr -d ' ') itens)"
else
  rm -f "$TMP"; log "ERRO: o arquivo veio vazio ou incompleto"; exit 1
fi
find "$DEST" -name 'hi-config-*.tgz' -mtime +60 -delete

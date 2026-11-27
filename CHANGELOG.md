# Mudanças

## Não lançado (depois da 1.2.0.1-alpha)

Já aplicado na impressora de teste e no pacote. Vai na próxima imagem.

### Calibrações
- `[z_tilt] retry_tolerance` 0,1 → 0,03; `[bed_mesh] probe_count` 9×9 → 7×7(`scripts/otimiza_calib.py`). A limpeza do bico chegou a ir de 10 para 6 passadas, mas com 6 ficava filamento no bico na hora da malha: em 27/11 passou para **12** (fábrica = 10).
- `G29 BED=<temp>`: malha medida na temperatura de uso. Sem `BED`, fica igual ao original (`scripts/macro_g29_temp.py`).
  - **Correção (27/11):** o Klipper lê `G29 BED=80` como `BED="=80"` (comando no estilo G-code), então a versão de 13/11 virava 0 e **desligava a mesa** durante a malha. Agora o "=" é ignorado, `G29 B80` também vale, valores fora de 40–110 °C viram 60 e o console mostra "G29: mesa da malha N C". O script atualiza tanto a macro original quanto a de 13/11.
- `START_PRINT` com `variable_skip_mesh`: permite imprimir com a malha salva.
- **Malha adaptativa (27/11):** quando a malha é medida antes de imprimir, o `START_PRINT` mede **só a área das peças** mais 10 mm de folga, com 1 ponto a cada ~30 mm, de 4 a 7 por eixo. O Klipper da Creality não tem `ADAPTIVE=1`, então a macro `HI_MALHA_AREA` lê os contornos que o fatiador manda (`EXCLUDE_OBJECT_DEFINE`, "Label objects" no Orca) e chama `BED_MESH_CALIBRATE` com `MESH_MIN`/`MESH_MAX`/`PROBE_COUNT` no perfil `area`. A malha completa (`default`) continua salva para o "Usar malha salva". Arquivo sem contornos: mede a mesa inteira, como antes. Para desligar: `variable_ativo: 0`. Para testar sem mover: `HI_MALHA_AREA SIMULAR=1` (`scripts/macro_malha_area.py`).
- Vibração: depois de medir, o Hi Painel recalcula com o **algoritmo oficial do Klipper** na própria Hi e oferece 3 perfis, **Alta / Média / Rápida**, com a aceleração segura de cada um. O Calibrar tudo usa o perfil escolhido. O painel entende o formato da base 1.1.0.74 (só o melhor shaper + CSV novo), e o nome "2hump_ei" não é mais cortado. A preferência por mzv foi tentada e retirada, porque medido na Hi ele vibra 4 a 6 vezes mais.
- Nada de localização foi alterado (G28, z_align, z_offset, prtouch, NEXT_HOMEZ_NACCU).

- **Motores X/Y em proteção (27/11):** o `START_PRINT` começa com `HI_CHECA_MOTORES` (módulo `klippy/extras/hi_motores.py`). Ele consulta os dois motores pelo comando da Creality e, se algum estiver em proteção (key789, erro de rastreamento), para a impressão antes do home com uma mensagem clara, em vez do key22 "No trigger". Para recuperar sem desligar a impressora: macro `HI_RECUPERAR_MOTORES` (reinicia as placas dos motores + `FIRMWARE_RESTART`, nada se move) ou **Hi Painel > Ajustes > Recuperar motores**. Limpar o código de erro não basta: a proteção só sai reiniciando a placa do motor.

### Ventoinha da peça
- M106 escala por `fan0_max_pct`. O padrão é 50%, igual à Creality (`scripts/macro_ventoinha.py`).

### Hi Painel
- Menu Imprimir: medir a malha, usar a salva ou descartar pendências.
- Nivelamento e malha pela G29, com a temperatura editável, a checagem do filamento e a proteção das pendências.
- Calibrar tudo: home → vibração → PID do bico → PID da mesa → malha.
- Carregar filamento pela `LOAD_MATERIAL`.
- Ventoinha:
  - tela de máximo, que desfaz o teste ao sair sem salvar;
  - deslizador de velocidade real.
- Tela "Reiniciando o Klipper", que espera ele ficar pronto.
- O painel consulta mais devagar quando está escondido.

### Testes e ferramentas
- `hi-painel/tests/rodar-teste-filamentos.sh`: testa o banco de filamentos do Hi Painel no computador (novo, editar, ativar, apagar, arquivo corrompido), sem mexer na Hi.
- `scripts/backup-hi.sh`: backup manual das configurações da Hi por SSH (`HI_IP=... scripts/backup-hi.sh`).

### Sistema
- O log do Klipper não grava as consultas de leitura. Caiu de ~250 para ~40 MB/dia (`scripts/webhooks_menos_log.py`).
- Sem `web-server` e `webrtc` da nuvem Creality (trocados por programas vazios, porque o Monitor da Creality os religava): o app Creality Print/Cloud deixa de ver a impressora. A câmera do Fluidd continua.
- SSH só na porta 2222.
- Relógio pelo NTP.br.
- Na Hi já instalada, o `hi-ajustes` aplica as mudanças de sistema no boot.

Detalhes em `docs/tecnico-pt/calibracoes.md` e `docs/tecnico-pt/hi-painel.md`.

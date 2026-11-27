# Projeto Hi (27/11/2026): checagem dos motores X/Y (malha fechada) antes de imprimir.
#
# HI_CHECA_MOTORES: consulta os motores X (0x81) e Y (0x82) com o comando da Creality
#   MOTOR_AUTO_CHECK_PROTECTION e, se algum responder erro (ex.: key789 "erro de rastreamento"),
#   PARA com uma mensagem clara. Motor em protecao nao anda: o home falharia com key22 "No trigger".
#   O comando da Creality so escreve o erro no console; aqui a resposta e lida e vira erro de verdade.
#   Nao move nada. TESTE_ERRO=X ou Y simula a falha (para testar sem motor travado).
#
# Para recuperar: HI_RECUPERAR_MOTORES (macro no gcode_macro.cfg; reinicia as placas dos motores
#   e faz FIRMWARE_RESTART) ou Ajustes > Recuperar motores no Hi Painel.
import logging

EIXOS = ((1, 'X'), (2, 'Y'))

class HiMotores:
    def __init__(self, config):
        self.printer = config.get_printer()
        self.gcode = self.printer.lookup_object('gcode')
        self.gcode.register_command('HI_CHECA_MOTORES', self.cmd_HI_CHECA_MOTORES,
                                    desc="Hi: confere se os motores X/Y estao sem erro de protecao")

    def _consulta(self, num):
        capt = []
        def cb(msg):
            capt.append(msg)
        self.gcode.register_output_handler(cb)
        try:
            self.gcode.run_script_from_command('MOTOR_AUTO_CHECK_PROTECTION NUM=%d DATA=11' % (num,))
        finally:
            try:
                self.gcode.output_callbacks.remove(cb)
            except ValueError:
                pass
        return [m for m in capt if m.startswith('!!') or 'error_code' in m]

    def cmd_HI_CHECA_MOTORES(self, gcmd):
        teste = gcmd.get('TESTE_ERRO', '').upper()
        problemas = []
        for num, eixo in EIXOS:
            ruins = self._consulta(num)
            if teste == eixo:
                ruins = ruins or ['(simulado) key789 erro de rastreamento']
            if ruins:
                problemas.append((eixo, ruins[0]))
        if problemas:
            eixos = ' e '.join(e for e, _ in problemas)
            logging.info("HI_CHECA_MOTORES: %s", problemas)
            raise gcmd.error(
                "Hi: motor do %s em protecao (%s). Ele nao vai andar e o home falharia. "
                "Rode HI_RECUPERAR_MOTORES (ou Hi Painel > Ajustes > Recuperar motores) "
                "e mande imprimir de novo." % (eixos, problemas[0][1][:80]))
        gcmd.respond_info("Hi: motores X e Y sem erro")

def load_config(config):
    return HiMotores(config)

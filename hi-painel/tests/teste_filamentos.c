/* Teste do banco de filamentos do Hi Painel (27/11/2026): roda no Mac com pastas temporárias.
 * Cobre: banco inicial com o PETG MasterPrint, leitura dos filamentos da Creality (só leitura),
 * novo, editar, ativar, apagar, nome repetido e arquivo corrompido. */
#include <stdio.h>
#include <string.h>
#include "dados/arquivos.h"
static int falhas = 0;
#define OK(c, msg) do { if (c) printf("ok   %s\n", msg); else { printf("FALHA %s\n", msg); falhas++; } } while (0)
static int achar(hi_fil_t *f, int n, const char *nome) { for (int i = 0; i < n; i++) if (!strcmp(f[i].nome, nome)) return i; return -1; }
int main(void)
{
    static hi_fil_t f[HI_MAX_FIL]; int ativo = -1;
    int n = hi_fil_carregar(f, HI_MAX_FIL, &ativo);
    int i = achar(f, n, "PETG MasterPrint");
    OK(i >= 0 && !strcmp(f[i].origem, "Hi"), "banco novo traz o PETG MasterPrint como nosso");
    int nc = 0; for (int k = 0; k < n; k++) if (!strcmp(f[k].origem, "Creality")) nc++;
    printf("     (%d filamentos no total, %d da Creality)\n", n, nc);
    OK(nc > 0, "lê os filamentos da Creality");
    hi_fil_t novo; memset(&novo, 0, sizeof novo); hi_fil_padrao("PLA", &novo);
    snprintf(novo.nome, sizeof novo.nome, "PLA Teste"); snprintf(novo.origem, sizeof novo.origem, "Hi");
    OK(novo.bico == 215 && novo.mesa == 60, "padrão do tipo PLA (215/60)");
    OK(hi_fil_salvar(&novo, -1), "salvar filamento novo");
    n = hi_fil_carregar(f, HI_MAX_FIL, &ativo); i = achar(f, n, "PLA Teste");
    OK(i >= 0 && f[i].bico == 215, "novo aparece na lista com os valores");
    /* índice "nosso" = posição na lista dos nossos (os nossos vêm primeiro) */
    int nosso = 0; for (int k = 0; k < i; k++) if (!strcmp(f[k].origem, "Hi")) nosso++;
    novo.bico = 222; OK(hi_fil_salvar(&novo, nosso), "editar o filamento");
    n = hi_fil_carregar(f, HI_MAX_FIL, &ativo); i = achar(f, n, "PLA Teste");
    OK(i >= 0 && f[i].bico == 222, "edição gravada (bico 222)");
    int conta = 0; for (int k = 0; k < n; k++) if (!strcmp(f[k].nome, "PLA Teste")) conta++;
    OK(conta == 1, "editar não duplica");
    OK(hi_fil_ativar("PLA Teste"), "ativar");
    n = hi_fil_carregar(f, HI_MAX_FIL, &ativo);
    OK(ativo >= 0 && !strcmp(f[ativo].nome, "PLA Teste"), "ativo = PLA Teste");
    OK(hi_fil_apagar("PLA Teste"), "apagar");
    n = hi_fil_carregar(f, HI_MAX_FIL, &ativo);
    OK(achar(f, n, "PLA Teste") < 0, "apagado some da lista");
    OK(achar(f, n, "PETG MasterPrint") >= 0, "o PETG MasterPrint continua");
    FILE *c = fopen(HI_DIR "/filamentos.json", "w"); fputs("{ quebrado", c); fclose(c);
    n = hi_fil_carregar(f, HI_MAX_FIL, &ativo);
    OK(n > 0, "arquivo corrompido não derruba (lista ainda carrega)");
    printf(falhas ? "\n%d FALHA(S)\n" : "\nTODOS OS TESTES PASSARAM\n", falhas);
    return falhas != 0;
}

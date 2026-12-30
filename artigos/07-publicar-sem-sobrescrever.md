# Publicar um dashboard sem sobrescrever ninguém

## O problema

Gravar um dashboard pela API envia a definição inteira. Se um colega ajustou um filtro depois que você baixou a sua cópia, a gravação pode apagar o ajuste. O mesmo risco existe com uma aba aberta no navegador com a versão antiga.

## A decisão

Antes de gravar, comparo **três versões**, como em um merge do Git:

| Versão | O que é |
|---|---|
| Base | O que eu gravei da última vez |
| Atual | O que está no rascunho agora |
| Nova | O que quero gravar |

| Quem mudou em relação à base | O que fazer |
|---|---|
| Só eu | Gravar |
| Só o colega | Manter a versão dele |
| Os dois, de formas diferentes | Parar e perguntar |

```python
from publicacao_segura import planejar

plano = planejar(base, atual, nova)
plano["conflitos"]            # os dois mudaram o mesmo item
plano["manter_do_colega"]     # não pode ser apagado
plano["pode_gravar_inteiro"]  # False se houver qualquer um dos dois
```

O exemplo compara visuais, filtros e consultas. Tema e configurações gerais ficam de fora e precisam ser conferidos à parte.

## O fluxo completo

1. Guardar uma cópia do rascunho atual.
2. Comparar as três versões.
3. Gravar o rascunho e **reler**, para confirmar que ficou igual ao enviado.
4. Conferir que a versão publicada não mudou.
5. Abrir a tela, testar os filtros e só então publicar, com uma nova aprovação.

## Detalhes que pegam

- **Publicar leva tudo o que está no rascunho**, inclusive o que outra pessoa deixou pela metade.
- **Credenciais incorporadas:** com elas, quem abre o dashboard consulta com o acesso de quem publicou. Trocar quem publica pode mudar isso.
- **Consulta compartilhada:** alterá-la para um visual pode mudar todos os outros que a usam.

Código: [publicacao_segura.py](../exemplos/publicacao_segura.py)

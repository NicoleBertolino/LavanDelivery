# LavanDelivery
Projeto desenvolvido para entrega de trabalho prático da matéria Programação Web
# LavanDelivery

Projeto desenvolvido para entrega de trabalho prático da matéria Programação Web.

Serviço de lavanderia sob demanda em Ouro Preto: o cliente pede a coleta, a gente busca a roupa, leva até uma lavanderia (ou lavadeira) parceira e devolve limpa.

## Como rodar

```bash
docker compose up --build
```

Acesse http://localhost:8000. Ao subir, o container aplica as migrations e carrega os planos de exemplo (`loaddata planos`).

> O `loaddata` roda a cada `docker compose up` e recoloca os planos e pacotes originais. Se editar um plano pelo admin, a alteração volta ao valor da fixture na próxima subida.

Para entrar no admin (`/admin/`), crie um superusuário:

```bash
docker compose exec web python manage.py createsuperuser
```

Para rodar os testes:

```bash
docker compose exec web python manage.py test
```

## Páginas

| Página | Endereço | App | Entrega |
|--------|----------|-----|---------|
| Início (como funciona, tipos de lavagem, banner de república) | `/` | `home` | 1ª |
| Planos (assinatura individual e pacote república) | `/planos/` e `/planos/?aba=republica` | `planos` | 1ª |
| Entrar | `/entrar/` | `contas` | 1ª |
| Criar conta | `/cadastrar/` | `contas` | 1ª |
| Confirmar assinatura / trocar de plano | `/planos/assinar/<id>/` | `planos` | 2ª |
| Minha conta (resumo de assinatura, república e pedidos) | `/conta/` | `contas` | 2ª |
| Meus dados (telefone e endereço de coleta) | `/conta/dados/` | `contas` | 2ª |
| Meus pedidos | `/pedidos/` | `pedidos` | 2ª |
| Pedir coleta (com estimativa de valor ao vivo) | `/pedidos/novo/` | `pedidos` | 2ª |
| Acompanhar pedido (linha do tempo) | `/pedidos/<id>/` | `pedidos` | 2ª |
| Minha república (moradores e código de convite) | `/republica/` | `republicas` | 2ª |
| Criar república / entrar com código | `/republica/nova/` e `/republica/entrar/` | `republicas` | 2ª |
| Página não encontrada | qualquer endereço inválido (com `DEBUG = False`) | — | 2ª |

## Funcionalidades da segunda entrega

- **Assinatura de planos**: quem está logado assina um plano, troca de plano (a assinatura anterior é encerrada) ou cancela. O banco garante uma única assinatura ativa por usuário.
- **Pedidos de coleta**: o cliente escolhe lavanderia ou lavadeira, peso, data e período. O endereço vem preenchido do perfil.
- **Cálculo do valor** (`pedidos/precos.py`): R$ 6,90/kg na lavanderia e R$ 7,90/kg com lavadeira. Sem assinatura, há taxa de coleta de R$ 8,00. Com assinatura, os kg saem da franquia do mês sem taxa e só o excedente é cobrado. O formulário mostra a estimativa ao vivo (`static/js/pedido.js`), mas o valor salvo é sempre o calculado no servidor.
- **Acompanhamento**: cada pedido tem uma linha do tempo (solicitado → coletado → lavando → saiu para entrega → entregue). O pedido pode ser cancelado até a coleta. No admin, a ação "Avançar para a próxima etapa" muda o status de vários pedidos de uma vez.
- **Repúblicas**: um morador cria a república escolhendo o pacote e recebe um código de convite de 6 letras (ou um link para copiar). Os outros entram com o código até completar as vagas do pacote.
- **Minha conta**: painel com a assinatura e a franquia restante, a república, os últimos pedidos e os dados de contato.
- **Avisos**: mensagens de confirmação e erro no topo da página (`django.contrib.messages`), que somem sozinhas.

## Estrutura

- `core/`: configurações e rotas do projeto
- `home/`: página inicial
- `planos/`: models `Plano`, `PacoteRepublica` e `Assinatura`, página de planos, assinatura e fixture com os dados de exemplo
- `contas/`: cadastro, login e logout (o e-mail também é guardado como `username`), model `Perfil`, Meus dados e painel Minha conta
- `pedidos/`: model `Pedido`, cálculo do valor (`precos.py`) e páginas de pedido
- `republicas/`: model `Republica`, criação, convite por código e saída
- `templates/`: `base.html` (menu, avisos, rodapé e configuração do Tailwind), `404.html` e um template por página
- `static/css/style.css`: cores, tema escuro e componentes do protótipo
- `static/js/`: carrossel da página inicial, abas da página de planos, avisos, estimativa do pedido e cópia do link de convite

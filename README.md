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

## Páginas da primeira entrega

| Página | Endereço | App |
|--------|----------|-----|
| Início (como funciona, tipos de lavagem, banner de república) | `/` | `home` |
| Planos (assinatura individual e pacote república) | `/planos/` e `/planos/?aba=republica` | `planos` |
| Entrar | `/entrar/` | `contas` |
| Criar conta | `/cadastrar/` | `contas` |

## Estrutura

- `core/`: configurações e rotas do projeto
- `home/`: página inicial
- `planos/`: models `Plano` e `PacoteRepublica`, página de planos e fixture com os dados de exemplo
- `contas/`: cadastro, login e logout (o e-mail também é guardado como `username`)
- `templates/`: `base.html` (menu, rodapé e configuração do Tailwind) e um template por página
- `static/css/style.css`: cores, tema escuro e componentes do protótipo
- `static/js/`: carrossel da página inicial e abas da página de planos

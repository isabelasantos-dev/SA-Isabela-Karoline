# Devolutiva formativa — B4 da SA

**Estudante:** Isabela Karoline  
**Turma:** Rio Negrinho — Tarde  
**Unidade Curricular:** Programação de Aplicativos  
**Projeto:** Sistema escolar  
**Atividade:** Banco de dados e operações CRUD  
**Referência da revisão:** 02/12/2026  
**Arquivo analisado:** `codigo/app.py`

## O que você já conseguiu desenvolver

Isabela, a relação entre a interface escolar e a API ficou mais concreta nesta etapa.

O Python inicializa um banco SQLite com três tabelas e disponibiliza endpoints para registrar estudantes, notas e frequência.

As notas já possuem operações de inclusão, consulta, atualização e exclusão.

Pontos positivos identificados:

- Criação das tabelas `alunos`, `notas` e `frequencia`.
- Organização dos relacionamentos por identificadores.
- Consulta dos estudantes pela API.
- Recuperação das notas e frequência de cada aluno.
- Utilização dos métodos POST, PUT e DELETE.
- Atualização de notas com consultas parametrizadas.
- Inicialização do banco pelo Python.

## Comparação com a devolutiva anterior

### 1. Persistência no servidor — ATENDIDO NO CÓDIGO

O SQLite passou a fornecer informações recuperadas pelos endpoints da API.

### 2. CRUD de notas — ATENDIDO

Existem operações de criação, consulta, atualização e exclusão.

### 3. Integração da interface — A DEMONSTRAR

Na entrega anterior, foi identificada a utilização de `localStorage`.

Confirme se a interface atual recupera as informações da API, evitando duas fontes independentes de armazenamento.

## O que precisa ser corrigido

### 4. Validar as notas antes da atualização

Converter um valor para `float` não garante que ele seja uma nota válida.

A API precisa rejeitar notas negativas, superiores a 10, textos e valores não finitos.

Essa validação deve ocorrer no servidor, mesmo quando o formulário já possui restrições.

### 5. Conferir a exclusão de alunos

Um estudante pode possuir notas e registros de frequência relacionados.

**Como melhorar:** verificar as chaves estrangeiras e definir o comportamento esperado durante a exclusão.

Também é necessário diferenciar uma exclusão concluída de uma tentativa de excluir um ID inexistente.

### 6. Completar a edição dos estudantes

O CRUD completo está mais evidente nas operações relacionadas às notas.

Como melhoria, implemente também a edição das informações do estudante, como nome, idade e turma.

## Testes recomendados

| Teste | Resultado esperado |
|---|---|
| Cadastrar estudante e duas notas | Ambas as notas ficam associadas ao estudante |
| Alterar uma nota e recarregar a página | O novo valor é recuperado do banco |
| Informar nota 11 | A API rejeita a operação |
| Excluir uma das notas | A outra permanece disponível |
| Consultar a frequência | Os registros pertencem ao aluno correto |
| Reiniciar o Flask | A interface recupera os dados persistidos |

## Prioridades para a próxima versão

- [ ] Validar as informações recebidas pela API.
- [ ] Conferir os relacionamentos durante exclusões.
- [ ] Confirmar a utilização dos endpoints pela interface.
- [ ] Demonstrar a edição das notas.
- [ ] Documentar as rotas disponíveis.

## Mensagem final

Isabela, a utilização de uma API é uma abordagem interessante para o seu sistema escolar.

Na próxima entrega, demonstre que os dados exibidos na interface são os mesmos que estão efetivamente armazenados no banco, principalmente depois da alteração de uma nota.

Procure compreender a responsabilidade de cada método HTTP e como ele se relaciona com as operações SQL.

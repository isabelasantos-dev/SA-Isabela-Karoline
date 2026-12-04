1. Falha de Segurança e Autenticação
Problema: O sistema permite acesso direto às páginas internas sem exigir login ou cadastro prévio do professor.
Impacto: Exposição de dados sensíveis e acesso não autorizado às funcionalidades de gestão.
Correção: Implementar fluxo de autenticação obrigatório (tela de login/cadastro) e validação de sessão antes de liberar o acesso às rotas protegidas.


2. Validação de Cadastro de Aluno (Turma)
Problema: O campo de cadastro de aluno na turma aceita caracteres inválidos (ponto .).
Impacto: Inconsistência na base de dados e possíveis erros de formatação ou busca.
Correção: Aplicar restrição de entrada (regex/validação no front-end e back-end) para aceitar apenas letras e espaços no campo de nome.


3. Validação no Cadastro de Notas (Disciplina)
Problema: O campo destinado ao nome da disciplina aceita valores numéricos.
Impacto: Registro incorreto de informações acadêmicas e comprometimento da integridade dos boletins.
Correção: Restringir o campo para aceitar somente texto ou substituir a entrada manual por uma lista de seleção (<select>) contendo apenas as disciplinas previamente cadastradas.
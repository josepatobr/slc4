# 💬 SLC4 — Mensagens em Tempo Real

O **SLC4** é o módulo de comunicação em tempo real do ecossistema SLC. Inspirado na experiência do WhatsApp Web, foi desenvolvido para troca rápida de mensagens, gestão de contatos e envio de conteúdos em uma interface web reativa.

---

## ✨ Funcionalidades Principais

* **Troca de Mensagens em Tempo Real:** Envio e recebimento instantâneo de mensagens via WebSockets.
* **Gerenciamento de Contatos e Conversas:** Organização de contatos e alternância ágil entre chats.
* **Compartilhamento de Mídia:** Suporte para envio de imagens e mensagens de texto.
* **Atualizações Dinâmicas:** Carregamento parcial de interface sem recarregar a página inteira.

---

## 🛠️ Tecnologias Utilizadas

* **Backend:** Python, Django, Node.js (`ws`)
* **Frontend:** HTML5, CSS3, JavaScript (AJAX / WebSockets)
* **Banco de Dados:** SQLite / PostgreSQL

---

## 🚀 Como Executar o Projeto

```bash
# Clone o repositório
git clone [https://github.com/josepatobr/slc4.git](https://github.com/josepatobr/slc4.git)

# Acesse a pasta do projeto
cd slc4

# Crie e ative um ambiente virtual
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

# Instale as dependências Python
pip install -r requirements.txt

# Se houver servidor Node.js/WebSocket na pasta, instale as dependências dele também
# npm install

# Execute as migrações e inicie o servidor
python manage.py migrate
python manage.py runserver
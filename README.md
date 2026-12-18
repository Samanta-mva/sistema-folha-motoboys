# 🛵 Sistema de Fechamento Diário e Semanal de Entregas (Motoboys)

Aplicação desktop desenvolvida em **Python** para gerenciar o fechamento financeiro diário e semanal de entregas, substituindo planilhas manuais voláteis por um banco de dados local persistente e emissão automatizada de comprovantes para impressora térmica de 80mm.

## 🎯 O Problema Resolvido

No fechamento diário de entregas, o controle era feito em uma única planilha sobrescrita todos os dias. Esse fluxo gerava três gargalos operacionais:

1. **Perda de histórico:** Não era possível consultar facilmente os valores pagos em dias anteriores ou consolidar o fechamento semanal sem somar papéis manualmente.

2. **Regras de cálculo distintas:** Entregadores **Fixos** (recebem taxa por entrega e controle de KM) e **Extras** (recebem taxa por entrega + diária condicional) exigiam cálculos e comprovantes separados.

3. **Formatação manual para impressão:** Ajustar tabelas diariamente para caberem na bobina térmica de 80mm consumia tempo do operador de caixa.

## ✨ Funcionalidades Principais

* **Gestão Separada por Contexto (Abas):**

  * **Motoboys Fixos:** Cálculo em tempo real (`Entregas × Taxa`) e registro de quilometragem rodada.

  * **Motoboys Extras:** Cálculo automático com regra condicional (`Diária + Entregas × Taxa` apenas quando há entregas realizadas).

  * **Histórico / Semanal:** Consulta rápida de qualquer data específica e geração de resumo consolidado + detalhamento dia a dia por período semanal.

* **Cadastro Persistente e Inteligente (`CadastroMotoboy`):** Os nomes dos entregadores ativos ficam salvos no SQLite e carregam automaticamente ao abrir o sistema. Ao remover um entregador da tela inicial (com diálogo de confirmação), seu cadastro é apenas desativado (`soft delete`), preservando 100% do histórico financeiro já registrado.

* **Trava de Segurança (Cadeado):** Bloqueia por padrão os campos de taxa e diária para evitar alterações acidentais durante a digitação rápida no caixa, permitindo liberação com um clique quando necessário.

* **Atualização sem Duplicidade (`UPSERT`):** Lançamentos corrigidos na mesma data atualizam o registro existente no banco em vez de duplicar valores.

* **Relatórios e Impressão Térmica 80mm:** Exportação em Excel (`.xlsx`) via `OpenPyXL` calibrada para bobina de 80mm (margens de 1 cm, fonte 14pt e ajuste automático de largura) com envio direto para a impressora padrão (Windows e Linux).

* **Build Automatizado para Windows (CI/CD):** Workflow configurado no **GitHub Actions** para empacotar a aplicação com `PyInstaller` em ambiente Windows na nuvem, garantindo portabilidade de caminhos para o banco SQLite e relatórios.

## 🏗️ Arquitetura do Projeto

O sistema foi estruturado seguindo o princípio de **Separação de Responsabilidades**, dividindo interface, regras de negócio, persistência, relatórios e hardware:

```text
Folha_Motoboy/
├── .github/workflows/
│   └── build_windows.yml    # Pipeline CI/CD para gerar o executável Windows (.exe)
├── main.py                  # Ponto de entrada: inicializa o banco e carrega a interface
├── models.py                # Regras de negócio e POO (Herança: Motoboy -> MotoboyExtra)
├── database.py              # Camada de persistência SQLite (fechamentos e cadastro ativo)
├── fechamento_diario.py     # Interface gráfica desktop desenvolvida em CustomTkinter
├── reports.py               # Geração de planilhas Excel formatadas para bobina 80mm
├── printer.py               # Abstração multiplataforma (Windows/Linux) para impressão
└── requirements.txt         # Dependências do projeto
```

### Conceitos Técnicos Aplicados

* **Programação Orientada a Objetos (POO):** Uso de herança e sobrescrita de métodos (`Motoboy` como classe base e `MotoboyExtra` estendendo atributos e regras de cálculo).

* **Banco de Dados Relacional (`SQLite3`):** Separação entre tabela transacional (`fechamentos`) e tabela cadastral (`cadastro_motoboys`), consultas com filtro cronológico e prevenção de duplicidade.

* **Portabilidade de Executável (`sys.frozen`):** Resolução dinâmica de diretórios (`obter_pasta_base()`) para que o banco de dados e as planilhas sejam sempre gravados ao lado do `.exe`.

## 🛠️ Tecnologias Utilizadas

* **Linguagem:** Python 3.12+

* **Interface Gráfica:** CustomTkinter

* **Banco de Dados:** SQLite3 (biblioteca nativa)

* **Geração de Planilhas:** OpenPyXL

* **Empacotamento & CI/CD:** PyInstaller & GitHub Actions

## 🚀 Como Executar o Projeto

### 1. Executando a partir do código-fonte (Linux ou Windows)

```bash
# Clone o repositório
git clone https://github.com/Samanta-mva/sistema-folha-motoboys.git
cd sistema-folha-motoboys

# Crie e ative um ambiente virtual
python -m venv .venv
source .venv/bin/activate  # No Windows: .venv\Scripts\activate

# Instale as dependências
pip install -r requirements.txt

# Execute a aplicação
python main.py
```

### 2. Gerando o Executável para Windows (`.exe`)

Na aba **Actions** deste repositório, execute o workflow **`Gerar Executavel Windows`**. Ao finalizar, baixe o artefato **`FolhaMotoboys-Windows`**, extraia o conteúdo para uma pasta local (ex: `C:\FolhaMotoboys`) e execute `FolhaMotoboys.exe`.

## 📸 Demonstração

### Tela de Motoboys Fixos
![Tela de Motoboys Fixos](assets/imagem1.png)
![Tela de Motoboys Fixos](assets/imagem3.png)

### Tela de Motoboys Extras
![Tela de Motoboys Extras](assets/imagem2.png)

### Histórico e Fechamento Semanal
![Histórico e Fechamento Semanal](assets/imagem4.png)
![Histórico e Fechamento Semanal](assets/imagem5.png)

### Comprovante / Relatório Gerado (80mm)
![Comprovante Térmico](assets/imagem6.png)

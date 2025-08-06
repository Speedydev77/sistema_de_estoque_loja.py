# Objetivo: Aprendizado com python, foco na legibilidade de python e código interativo.
# Uso de Inteligência Artificial para ideias e estruturação de código legível.

"""
StockMaster - Sistema de Gerenciamento para Lojas Físicas

Este sistema oferece:
- Controle completo de estoque (entradas/saídas)
- Gestão de produtos (cadastro, preços, margens)
- Relatórios financeiros (vendas diárias, semanais, mensais)
- Autenticação de usuários com diferentes níveis de acesso
- Métricas operacionais e administrativas

Estrutura do código:
1. Configurações e imports
2. Classes principais (Produto, Estoque, Venda, Usuario)
3. Sistema principal (StockMasterSystem)
4. Interface de linha de comando (CLI)
5. Função principal de execução
"""

import json
import os
from datetime import datetime, timedelta
from getpass import getpass
import hashlib
from typing import Dict, List, Optional, Tuple

# ==============================================
# CONSTANTES DO SISTEMA
# ==============================================
DATA_FILE = "stockmaster_data.json"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


# ==============================================
# CLASSES DO SISTEMA
# ==============================================

class Produto:
    """Classe que representa um produto no estoque"""

    def __init__(self, id_produto: int, nome: str, preco_compra: float, preco_venda: float,
                 quantidade: int, categoria: str = "Geral", estoque_minimo: int = 5):
        """
        Inicializa um novo produto

        Args:
            id_produto: Identificador único do produto
            nome: Nome do produto
            preco_compra: Preço de custo
            preco_venda: Preço de venda
            quantidade: Quantidade em estoque
            categoria: Categoria do produto (opcional)
            estoque_minimo: Nível mínimo para alerta (opcional)
        """
        self.id = id_produto
        self.nome = nome
        self.preco_compra = preco_compra
        self.preco_venda = preco_venda
        self.quantidade = quantidade
        self.categoria = categoria
        self.estoque_minimo = estoque_minimo
        self.data_cadastro = datetime.now().strftime(DATE_FORMAT)
        self.ultima_atualizacao = self.data_cadastro

    @property
    def margem_ganho(self) -> float:
        """Calcula a margem de ganho em porcentagem"""
        return ((self.preco_venda - self.preco_compra) / self.preco_compra) * 100

    @property
    def valor_total_estoque(self) -> float:
        """Calcula o valor total do produto em estoque (preço de venda * quantidade)"""
        return self.preco_venda * self.quantidade

    @property
    def precisa_repor(self) -> bool:
        """Verifica se o produto precisa ser reposto"""
        return self.quantidade <= self.estoque_minimo

    def atualizar_quantidade(self, quantidade: int, operacao: str = "saida") -> None:
        """
        Atualiza a quantidade em estoque

        Args:
            quantidade: Quantidade a ser adicionada/removida
            operacao: 'entrada' ou 'saida' (default: 'saida')
        """
        if operacao == "entrada":
            self.quantidade += quantidade
        elif operacao == "saida":
            if self.quantidade < quantidade:
                raise ValueError("Quantidade insuficiente em estoque")
            self.quantidade -= quantidade

        self.ultima_atualizacao = datetime.now().strftime(DATE_FORMAT)

    def to_dict(self) -> Dict:
        """Converte o objeto para dicionário para serialização"""
        return {
            "id": self.id,
            "nome": self.nome,
            "preco_compra": self.preco_compra,
            "preco_venda": self.preco_venda,
            "quantidade": self.quantidade,
            "categoria": self.categoria,
            "estoque_minimo": self.estoque_minimo,
            "data_cadastro": self.data_cadastro,
            "ultima_atualizacao": self.ultima_atualizacao
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'Produto':
        """Cria um objeto Produto a partir de um dicionário"""
        produto = cls(
            data["id"],
            data["nome"],
            data["preco_compra"],
            data["preco_venda"],
            data["quantidade"],
            data.get("categoria", "Geral"),
            data.get("estoque_minimo", 5)
        )
        produto.data_cadastro = data["data_cadastro"]
        produto.ultima_atualizacao = data["ultima_atualizacao"]
        return produto


class Venda:
    """Classe que representa uma venda de produtos"""

    def __init__(self, id_venda: int, produtos_vendidos: List[Tuple[int, int]],
                 total_venda: float, metodo_pagamento: str = "Dinheiro",
                 desconto: float = 0.0, vendedor: str = "Sistema"):
        """
        Inicializa uma nova venda

        Args:
            id_venda: Identificador único da venda
            produtos_vendidos: Lista de tuplas (id_produto, quantidade)
            total_venda: Valor total da venda
            metodo_pagamento: Forma de pagamento (opcional)
            desconto: Valor de desconto aplicado (opcional)
            vendedor: Nome do vendedor (opcional)
        """
        self.id = id_venda
        self.produtos_vendidos = produtos_vendidos
        self.total = total_venda
        self.metodo_pagamento = metodo_pagamento
        self.desconto = desconto
        self.vendedor = vendedor
        self.data_venda = datetime.now().strftime(DATE_FORMAT)

    def to_dict(self) -> Dict:
        """Converte o objeto para dicionário para serialização"""
        return {
            "id": self.id,
            "produtos_vendidos": self.produtos_vendidos,
            "total": self.total,
            "metodo_pagamento": self.metodo_pagamento,
            "desconto": self.desconto,
            "vendedor": self.vendedor,
            "data_venda": self.data_venda
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'Venda':
        """Cria um objeto Venda a partir de um dicionário"""
        return cls(
            data["id"],
            data["produtos_vendidos"],
            data["total"],
            data.get("metodo_pagamento", "Dinheiro"),
            data.get("desconto", 0.0),
            data.get("vendedor", "Sistema")
        )


class Usuario:
    """Classe que representa um usuário do sistema"""

    def __init__(self, username: str, password_hash: str, nome: str,
                 nivel_acesso: str = "operacional"):
        """
        Inicializa um novo usuário

        Args:
            username: Nome de usuário para login
            password_hash: Hash da senha do usuário
            nome: Nome completo do usuário
            nivel_acesso: Nível de acesso ('admin' ou 'operacional') (opcional)
        """
        self.username = username
        self.password_hash = password_hash
        self.nome = nome
        self.nivel_acesso = nivel_acesso
        self.data_cadastro = datetime.now().strftime(DATE_FORMAT)
        self.ultimo_login = None

    def verificar_senha(self, password: str) -> bool:
        """Verifica se a senha fornecida corresponde ao hash armazenado"""
        return hashlib.sha256(password.encode()).hexdigest() == self.password_hash

    def to_dict(self) -> Dict:
        """Converte o objeto para dicionário para serialização"""
        return {
            "username": self.username,
            "password_hash": self.password_hash,
            "nome": self.nome,
            "nivel_acesso": self.nivel_acesso,
            "data_cadastro": self.data_cadastro,
            "ultimo_login": self.ultimo_login
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'Usuario':
        """Cria um objeto Usuario a partir de um dicionário"""
        usuario = cls(
            data["username"],
            data["password_hash"],
            data["nome"],
            data.get("nivel_acesso", "operacional")
        )
        usuario.data_cadastro = data["data_cadastro"]
        usuario.ultimo_login = data.get("ultimo_login")
        return usuario


class Estoque:
    """Classe que gerencia o estoque de produtos"""

    def __init__(self):
        """Inicializa o estoque vazio"""
        self.produtos = {}  # {id_produto: Produto}
        self.proximo_id = 1

    def adicionar_produto(self, produto: Produto) -> None:
        """Adiciona um novo produto ao estoque"""
        if produto.id in self.produtos:
            raise ValueError("ID de produto já existe")

        self.produtos[produto.id] = produto
        if produto.id >= self.proximo_id:
            self.proximo_id = produto.id + 1

    def remover_produto(self, id_produto: int) -> None:
        """Remove um produto do estoque"""
        if id_produto not in self.produtos:
            raise ValueError("Produto não encontrado")

        del self.produtos[id_produto]

    def buscar_produto(self, id_produto: int) -> Optional[Produto]:
        """Busca um produto pelo ID"""
        return self.produtos.get(id_produto)

    def buscar_produto_por_nome(self, nome: str) -> List[Produto]:
        """Busca produtos pelo nome (parcial)"""
        return [p for p in self.produtos.values() if nome.lower() in p.nome.lower()]

    def listar_produtos(self) -> List[Produto]:
        """Retorna todos os produtos em ordem alfabética"""
        return sorted(self.produtos.values(), key=lambda p: p.nome)

    def listar_produtos_baixo_estoque(self) -> List[Produto]:
        """Retorna produtos com estoque abaixo do mínimo"""
        return [p for p in self.produtos.values() if p.precisa_repor]

    def listar_produtos_por_categoria(self, categoria: str) -> List[Produto]:
        """Retorna produtos de uma categoria específica"""
        return [p for p in self.produtos.values() if p.categoria.lower() == categoria.lower()]

    def atualizar_estoque(self, id_produto: int, quantidade: int, operacao: str) -> None:
        """
        Atualiza o estoque de um produto

        Args:
            id_produto: ID do produto
            quantidade: Quantidade a ser adicionada/removida
            operacao: 'entrada' ou 'saida'
        """
        produto = self.buscar_produto(id_produto)
        if not produto:
            raise ValueError("Produto não encontrado")

        produto.atualizar_quantidade(quantidade, operacao)

    def calcular_valor_total_estoque(self) -> float:
        """Calcula o valor total do estoque (soma de todos os produtos)"""
        return sum(p.valor_total_estoque for p in self.produtos.values())

    def gerar_relatorio_estoque(self) -> Dict:
        """Gera um relatório completo do estoque"""
        return {
            "total_produtos": len(self.produtos),
            "valor_total_estoque": self.calcular_valor_total_estoque(),
            "produtos_baixo_estoque": len(self.listar_produtos_baixo_estoque()),
            "categorias": len(set(p.categoria for p in self.produtos.values()))
        }

    def to_dict(self) -> Dict:
        """Converte o estoque para dicionário para serialização"""
        return {
            "produtos": [p.to_dict() for p in self.produtos.values()],
            "proximo_id": self.proximo_id
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'Estoque':
        """Cria um objeto Estoque a partir de um dicionário"""
        estoque = cls()
        for produto_data in data["produtos"]:
            produto = Produto.from_dict(produto_data)
            estoque.produtos[produto.id] = produto
        estoque.proximo_id = data["proximo_id"]
        return estoque


class Financeiro:
    """Classe que gerencia o faturamento e vendas"""

    def __init__(self):
        """Inicializa o módulo financeiro"""
        self.vendas = {}  # {id_venda: Venda}
        self.proximo_id_venda = 1

    def registrar_venda(self, venda: Venda) -> None:
        """Registra uma nova venda"""
        if venda.id in self.vendas:
            raise ValueError("ID de venda já existe")

        self.vendas[venda.id] = venda
        if venda.id >= self.proximo_id_venda:
            self.proximo_id_venda = venda.id + 1

    def calcular_faturamento_periodo(self, data_inicio: datetime, data_fim: datetime) -> float:
        """
        Calcula o faturamento total em um período

        Args:
            data_inicio: Data de início do período
            data_fim: Data de fim do período
        """
        total = 0.0
        for venda in self.vendas.values():
            data_venda = datetime.strptime(venda.data_venda, DATE_FORMAT)
            if data_inicio <= data_venda <= data_fim:
                total += venda.total
        return total

    def calcular_faturamento_dia(self, data: datetime = None) -> float:
        """Calcula o faturamento de um dia específico (hoje por padrão)"""
        if data is None:
            data = datetime.now()

        inicio_dia = datetime(data.year, data.month, data.day, 0, 0, 0)
        fim_dia = datetime(data.year, data.month, data.day, 23, 59, 59)
        return self.calcular_faturamento_periodo(inicio_dia, fim_dia)

    def calcular_faturamento_semanal(self, data: datetime = None) -> float:
        """Calcula o faturamento da semana (até hoje por padrão)"""
        if data is None:
            data = datetime.now()

        inicio_semana = data - timedelta(days=data.weekday())
        inicio_semana = datetime(inicio_semana.year, inicio_semana.month, inicio_semana.day, 0, 0, 0)
        fim_semana = datetime(data.year, data.month, data.day, 23, 59, 59)
        return self.calcular_faturamento_periodo(inicio_semana, fim_semana)

    def calcular_faturamento_mensal(self, data: datetime = None) -> float:
        """Calcula o faturamento do mês (até hoje por padrão)"""
        if data is None:
            data = datetime.now()

        inicio_mes = datetime(data.year, data.month, 1, 0, 0, 0)
        fim_mes = datetime(data.year, data.month, data.day, 23, 59, 59)
        return self.calcular_faturamento_periodo(inicio_mes, fim_mes)

    def calcular_faturamento_anual(self, data: datetime = None) -> float:
        """Calcula o faturamento do ano (até hoje por padrão)"""
        if data is None:
            data = datetime.now()

        inicio_ano = datetime(data.year, 1, 1, 0, 0, 0)
        fim_ano = datetime(data.year, data.month, data.day, 23, 59, 59)
        return self.calcular_faturamento_periodo(inicio_ano, fim_ano)

    def produtos_mais_vendidos(self, limite: int = 5) -> List[Tuple[int, str, int]]:
        """
        Retorna os produtos mais vendidos

        Args:
            limite: Número máximo de produtos a retornar (opcional)
        """
        contagem = {}

        for venda in self.vendas.values():
            for id_produto, quantidade in venda.produtos_vendidos:
                if id_produto not in contagem:
                    contagem[id_produto] = 0
                contagem[id_produto] += quantidade

        # Ordena por quantidade vendida (decrescente)
        sorted_items = sorted(contagem.items(), key=lambda x: x[1], reverse=True)
        return sorted_items[:limite]

    def produtos_mais_rentaveis(self, estoque: Estoque, limite: int = 5) -> List[Tuple[int, str, float]]:
        """
        Retorna os produtos com maior margem de lucro

        Args:
            estoque: Objeto Estoque para buscar informações dos produtos
            limite: Número máximo de produtos a retornar (opcional)
        """
        produtos_lucro = []

        for produto in estoque.produtos.values():
            lucro_total = (produto.preco_venda - produto.preco_compra) * produto.quantidade
            produtos_lucro.append((produto.id, produto.nome, lucro_total))

        # Ordena por lucro total (decrescente)
        produtos_lucro.sort(key=lambda x: x[2], reverse=True)
        return produtos_lucro[:limite]

    def to_dict(self) -> Dict:
        """Converte o financeiro para dicionário para serialização"""
        return {
            "vendas": [v.to_dict() for v in self.vendas.values()],
            "proximo_id_venda": self.proximo_id_venda
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'Financeiro':
        """Cria um objeto Financeiro a partir de um dicionário"""
        financeiro = cls()
        for venda_data in data["vendas"]:
            venda = Venda.from_dict(venda_data)
            financeiro.vendas[venda.id] = venda
        financeiro.proximo_id_venda = data["proximo_id_venda"]
        return financeiro


class StockMasterSystem:
    """Classe principal do sistema StockMaster"""

    def __init__(self):
        """Inicializa o sistema"""
        self.estoque = Estoque()
        self.financeiro = Financeiro()
        self.usuarios = {}  # {username: Usuario}
        self.usuario_logado = None
        self.carregar_dados()

    def carregar_dados(self) -> None:
        """Carrega os dados do arquivo JSON"""
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r") as f:
                    data = json.load(f)

                self.estoque = Estoque.from_dict(data["estoque"])
                self.financeiro = Financeiro.from_dict(data["financeiro"])

                self.usuarios = {}
                for usuario_data in data["usuarios"]:
                    usuario = Usuario.from_dict(usuario_data)
                    self.usuarios[usuario.username] = usuario

                print("Dados carregados com sucesso!")
            except Exception as e:
                print(f"Erro ao carregar dados: {e}")
                # Se ocorrer erro, mantém os dados vazios
                self.estoque = Estoque()
                self.financeiro = Financeiro()
                self.usuarios = {}
        else:
            # Se o arquivo não existe, cria um usuário admin padrão
            self.criar_usuario_admin_padrao()

    def salvar_dados(self) -> None:
        """Salva os dados no arquivo JSON"""
        data = {
            "estoque": self.estoque.to_dict(),
            "financeiro": self.financeiro.to_dict(),
            "usuarios": [u.to_dict() for u in self.usuarios.values()]
        }

        try:
            with open(DATA_FILE, "w") as f:
                json.dump(data, f, indent=2)
            print("Dados salvos com sucesso!")
        except Exception as e:
            print(f"Erro ao salvar dados: {e}")

    def criar_usuario_admin_padrao(self) -> None:
        """Cria um usuário admin padrão quando o sistema é iniciado pela primeira vez"""
        senha_hash = hashlib.sha256("admin123".encode()).hexdigest()
        usuario_admin = Usuario("admin", senha_hash, "Administrador", "admin")
        self.usuarios[usuario_admin.username] = usuario_admin
        print("Usuário admin padrão criado (username: admin, password: admin123)")

    def login(self, username: str, password: str) -> bool:
        """Realiza o login de um usuário"""
        if username in self.usuarios:
            usuario = self.usuarios[username]
            if usuario.verificar_senha(password):
                self.usuario_logado = usuario
                usuario.ultimo_login = datetime.now().strftime(DATE_FORMAT)
                print(f"Bem-vindo, {usuario.nome}!")
                return True

        print("Usuário ou senha incorretos")
        return False

    def logout(self) -> None:
        """Realiza o logout do usuário atual"""
        if self.usuario_logado:
            print(f"Até logo, {self.usuario_logado.nome}!")
            self.usuario_logado = None
        else:
            print("Nenhum usuário logado")

    def verificar_permissao(self, nivel_requerido: str = "operacional") -> bool:
        """Verifica se o usuário logado tem permissão para uma ação"""
        if not self.usuario_logado:
            print("Erro: Nenhum usuário logado")
            return False

        if nivel_requerido == "admin" and self.usuario_logado.nivel_acesso != "admin":
            print("Erro: Acesso restrito a administradores")
            return False

        return True

    def cadastrar_usuario(self, username: str, password: str, nome: str,
                          nivel_acesso: str = "operacional") -> bool:
        """Cadastra um novo usuário"""
        if not self.verificar_permissao("admin"):
            return False

        if username in self.usuarios:
            print("Erro: Nome de usuário já existe")
            return False

        senha_hash = hashlib.sha256(password.encode()).hexdigest()
        novo_usuario = Usuario(username, senha_hash, nome, nivel_acesso)
        self.usuarios[username] = novo_usuario
        print(f"Usuário {nome} cadastrado com sucesso!")
        return True

    def registrar_venda(self, produtos_vendidos: List[Tuple[int, int]],
                        metodo_pagamento: str = "Dinheiro", desconto: float = 0.0) -> bool:
        """
        Registra uma nova venda no sistema

        Args:
            produtos_vendidos: Lista de tuplas (id_produto, quantidade)
            metodo_pagamento: Forma de pagamento (opcional)
            desconto: Valor de desconto aplicado (opcional)
        """
        if not self.verificar_permissao():
            return False

        # Verifica se todos os produtos existem e têm estoque suficiente
        for id_produto, quantidade in produtos_vendidos:
            produto = self.estoque.buscar_produto(id_produto)
            if not produto:
                print(f"Erro: Produto com ID {id_produto} não encontrado")
                return False
            if produto.quantidade < quantidade:
                print(f"Erro: Estoque insuficiente para o produto {produto.nome}")
                return False

        # Calcula o total da venda
        total = 0.0
        for id_produto, quantidade in produtos_vendidos:
            produto = self.estoque.buscar_produto(id_produto)
            total += produto.preco_venda * quantidade

        total -= desconto

        # Cria e registra a venda
        venda = Venda(
            self.financeiro.proximo_id_venda,
            produtos_vendidos,
            total,
            metodo_pagamento,
            desconto,
            self.usuario_logado.nome
        )
        self.financeiro.registrar_venda(venda)

        # Atualiza o estoque
        for id_produto, quantidade in produtos_vendidos:
            self.estoque.atualizar_estoque(id_produto, quantidade, "saida")

        print(f"Venda registrada com sucesso! Total: R${total:.2f}")
        return True

    def adicionar_produto_estoque(self, nome: str, preco_compra: float, preco_venda: float,
                                  quantidade: int, categoria: str = "Geral",
                                  estoque_minimo: int = 5) -> bool:
        """
        Adiciona um novo produto ao estoque

        Args:
            nome: Nome do produto
            preco_compra: Preço de custo
            preco_venda: Preço de venda
            quantidade: Quantidade inicial
            categoria: Categoria do produto (opcional)
            estoque_minimo: Estoque mínimo para alertas (opcional)
        """
        if not self.verificar_permissao("admin"):
            return False

        produto = Produto(
            self.estoque.proximo_id,
            nome,
            preco_compra,
            preco_venda,
            quantidade,
            categoria,
            estoque_minimo
        )

        self.estoque.adicionar_produto(produto)
        print(f"Produto '{nome}' adicionado com sucesso! ID: {produto.id}")
        return True

    def repor_estoque(self, id_produto: int, quantidade: int) -> bool:
        """
        Repõe o estoque de um produto

        Args:
            id_produto: ID do produto
            quantidade: Quantidade a ser adicionada
        """
        if not self.verificar_permissao("admin"):
            return False

        produto = self.estoque.buscar_produto(id_produto)
        if not produto:
            print(f"Erro: Produto com ID {id_produto} não encontrado")
            return False

        self.estoque.atualizar_estoque(id_produto, quantidade, "entrada")
        print(f"Estoque do produto '{produto.nome}' atualizado. Nova quantidade: {produto.quantidade}")
        return True

    def gerar_relatorio_estoque(self) -> None:
        """Gera e exibe um relatório do estoque"""
        if not self.verificar_permissao():
            return

        relatorio = self.estoque.gerar_relatorio_estoque()
        produtos_baixo_estoque = self.estoque.listar_produtos_baixo_estoque()

        print("\n=== RELATÓRIO DE ESTOQUE ===")
        print(f"Total de produtos: {relatorio['total_produtos']}")
        print(f"Valor total em estoque: R${relatorio['valor_total_estoque']:.2f}")
        print(f"Produtos com estoque baixo: {relatorio['produtos_baixo_estoque']}")
        print(f"Categorias distintas: {relatorio['categorias']}")

        if produtos_baixo_estoque:
            print("\nProdutos com estoque baixo:")
            for produto in produtos_baixo_estoque:
                print(
                    f"- {produto.nome} (ID: {produto.id}): {produto.quantidade} unidades (mínimo: {produto.estoque_minimo})")

    def gerar_relatorio_financeiro(self, periodo: str = "dia") -> None:
        """
        Gera e exibe um relatório financeiro

        Args:
            periodo: Período do relatório ('dia', 'semana', 'mes' ou 'ano')
        """
        if not self.verificar_permissao():
            return

        hoje = datetime.now()
        faturamento = 0.0
        periodo_str = ""

        if periodo == "dia":
            faturamento = self.financeiro.calcular_faturamento_dia(hoje)
            periodo_str = f"dia {hoje.day}/{hoje.month}/{hoje.year}"
        elif periodo == "semana":
            faturamento = self.financeiro.calcular_faturamento_semanal(hoje)
            periodo_str = f"semana atual (até {hoje.day}/{hoje.month}/{hoje.year})"
        elif periodo == "mes":
            faturamento = self.financeiro.calcular_faturamento_mensal(hoje)
            periodo_str = f"mês atual (até {hoje.day}/{hoje.month}/{hoje.year})"
        elif periodo == "ano":
            faturamento = self.financeiro.calcular_faturamento_anual(hoje)
            periodo_str = f"ano atual (até {hoje.day}/{hoje.month}/{hoje.year})"
        else:
            print("Período inválido. Use 'dia', 'semana', 'mes' ou 'ano'")
            return

        print(f"\n=== RELATÓRIO FINANCEIRO ({periodo_str.upper()}) ===")
        print(f"Faturamento total: R${faturamento:.2f}")

        # Produtos mais vendidos
        mais_vendidos = self.financeiro.produtos_mais_vendidos()
        if mais_vendidos:
            print("\nTop 5 produtos mais vendidos:")
            for i, (id_produto, quantidade) in enumerate(mais_vendidos, 1):
                produto = self.estoque.buscar_produto(id_produto)
                if produto:
                    print(f"{i}. {produto.nome}: {quantidade} unidades")

        # Produtos mais rentáveis
        mais_rentaveis = self.financeiro.produtos_mais_rentaveis(self.estoque)
        if mais_rentaveis:
            print("\nTop 5 produtos mais rentáveis:")
            for i, (id_produto, nome, lucro) in enumerate(mais_rentaveis, 1):
                print(f"{i}. {nome}: R${lucro:.2f} de lucro total")


# ==============================================
# INTERFACE DE LINHA DE COMANDO (CLI)
# ==============================================

class StockMasterCLI:
    """Interface de linha de comando para o StockMaster"""

    def __init__(self, sistema: StockMasterSystem):
        """Inicializa a CLI com o sistema principal"""
        self.sistema = sistema
        self.comandos = {
            "help": self.ajuda,
            "login": self.login,
            "logout": self.logout,
            "cadastrar": self.cadastrar_usuario,
            "addproduto": self.adicionar_produto,
            "repor": self.repor_estoque,
            "vender": self.registrar_venda,
            "relestoque": self.gerar_relatorio_estoque,
            "relfin": self.gerar_relatorio_financeiro,
            "sair": self.sair
        }

    def ajuda(self, *args) -> None:
        """Exibe a ajuda dos comandos disponíveis"""
        print("\nComandos disponíveis:")
        print(" help - Exibe esta ajuda")
        print(" login - Realiza login no sistema")
        print(" logout - Realiza logout do usuário atual")
        print(" cadastrar - Cadastra um novo usuário (admin apenas)")
        print(" addproduto - Adiciona um novo produto ao estoque (admin apenas)")
        print(" repor - Repõe o estoque de um produto (admin apenas)")
        print(" vender - Registra uma nova venda")
        print(" relestoque - Gera relatório de estoque")
        print(" relfin [dia|semana|mes|ano] - Gera relatório financeiro")
        print(" sair - Sai do sistema")

    def login(self, *args) -> None:
        """Realiza o login no sistema"""
        if self.sistema.usuario_logado:
            print(f"Você já está logado como {self.sistema.usuario_logado.nome}")
            return

        username = input("Username: ")
        password = getpass("Password: ")
        self.sistema.login(username, password)

    def logout(self, *args) -> None:
        """Realiza o logout do sistema"""
        self.sistema.logout()

    def cadastrar_usuario(self, *args) -> None:
        """Cadastra um novo usuário"""
        username = input("Username: ")
        password = getpass("Password: ")
        nome = input("Nome completo: ")
        nivel = input("Nível de acesso (admin/operacional): ").lower()

        if nivel not in ["admin", "operacional"]:
            print("Nível de acesso inválido. Use 'admin' ou 'operacional'")
            return

        self.sistema.cadastrar_usuario(username, password, nome, nivel)

    def adicionar_produto(self, *args) -> None:
        """Adiciona um novo produto ao estoque"""
        try:
            nome = input("Nome do produto: ")
            preco_compra = float(input("Preço de compra: R$"))
            preco_venda = float(input("Preço de venda: R$"))
            quantidade = int(input("Quantidade inicial: "))
            categoria = input("Categoria (opcional, pressione Enter para padrão): ") or "Geral"
            estoque_minimo = input("Estoque mínimo (opcional, pressione Enter para 5): ") or "5"

            self.sistema.adicionar_produto_estoque(
                nome, preco_compra, preco_venda, quantidade,
                categoria, int(estoque_minimo)
            )
        except ValueError as e:
            print(f"Erro: {e}")

    def repor_estoque(self, *args) -> None:
        """Repõe o estoque de um produto"""
        try:
            id_produto = int(input("ID do produto: "))
            quantidade = int(input("Quantidade a adicionar: "))

            self.sistema.repor_estoque(id_produto, quantidade)
        except ValueError as e:
            print(f"Erro: {e}")

    def registrar_venda(self, *args) -> None:
        """Registra uma nova venda"""
        produtos_vendidos = []
        print("\nRegistro de venda (deixe o ID em branco para terminar)")

        while True:
            try:
                id_input = input("ID do produto (ou Enter para finalizar): ")
                if not id_input:
                    break

                id_produto = int(id_input)
                produto = self.sistema.estoque.buscar_produto(id_produto)
                if not produto:
                    print("Produto não encontrado")
                    continue

                print(f"Produto: {produto.nome} - Preço: R${produto.preco_venda:.2f} - Estoque: {produto.quantidade}")
                quantidade = int(input("Quantidade: "))

                if quantidade <= 0:
                    print("Quantidade deve ser positiva")
                    continue

                if quantidade > produto.quantidade:
                    print("Estoque insuficiente")
                    continue

                produtos_vendidos.append((id_produto, quantidade))
                print("Produto adicionado à venda")
            except ValueError:
                print("Entrada inválida")

        if not produtos_vendidos:
            print("Nenhum produto adicionado. Venda cancelada.")
            return

        metodo_pagamento = input("Método de pagamento (opcional, pressione Enter para 'Dinheiro'): ") or "Dinheiro"
        desconto = 0.0

        try:
            desconto_input = input("Desconto (opcional, pressione Enter para 0): ") or "0"
            desconto = float(desconto_input)
        except ValueError:
            print("Desconto inválido. Usando 0.")

        self.sistema.registrar_venda(produtos_vendidos, metodo_pagamento, desconto)

    def gerar_relatorio_estoque(self, *args) -> None:
        """Gera o relatório de estoque"""
        self.sistema.gerar_relatorio_estoque()

    def gerar_relatorio_financeiro(self, *args) -> None:
        """Gera o relatório financeiro"""
        periodo = args[0] if args else "dia"
        self.sistema.gerar_relatorio_financeiro(periodo)

    def sair(self, *args) -> None:
        """Sai do sistema"""
        print("Salvando dados...")
        self.sistema.salvar_dados()
        print("Até logo!")
        exit()

    def executar_comando(self, comando: str) -> None:
        """Executa um comando da CLI"""
        partes = comando.strip().split()
        if not partes:
            return

        cmd = partes[0].lower()
        args = partes[1:]

        if cmd in self.comandos:
            try:
                self.comandos[cmd](*args)
            except Exception as e:
                print(f"Erro ao executar comando: {e}")
        else:
            print("Comando desconhecido. Digite 'help' para ver os comandos disponíveis.")

    def iniciar(self) -> None:
        """Inicia a interface de linha de comando"""
        print("=== StockMaster - Sistema de Gerenciamento para Lojas Físicas ===")
        print("Digite 'help' para ver os comandos disponíveis\n")

        while True:
            try:
                entrada = input("> " if self.sistema.usuario_logado else "(deslogado)> ")
                self.executar_comando(entrada)
            except KeyboardInterrupt:
                print("\nUse o comando 'sair' para encerrar o sistema corretamente")
            except Exception as e:
                print(f"Erro: {e}")


# ==============================================
# FUNÇÃO PRINCIPAL
# ==============================================

def main():
    """Função principal que inicia o sistema"""
    sistema = StockMasterSystem()
    cli = StockMasterCLI(sistema)
    cli.iniciar()


if __name__ == "__main__":
    main()

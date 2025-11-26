import os
import json
import time
import base64
from datetime import datetime
import re

def limpa_tela():
    if os.name == 'nt':  # Windows
        os.system('cls')
    else:  # Linux / Mac
        os.system('clear')

class CriptografiaManager:
    """Gerencia a criptografia de duas camadas: Cifra de César + Base64"""
    
    def __init__(self, deslocamento_cesar=13):
        self.deslocamento = deslocamento_cesar
    
    def cifra_cesar(self, texto, criptografar=True):
        """Aplica ou remove a Cifra de César"""
        deslocamento = self.deslocamento if criptografar else -self.deslocamento
        resultado = ""
        
        for char in texto:
            if char.isalpha():
                base = ord('A') if char.isupper() else ord('a')
                resultado += chr((ord(char) - base + deslocamento) % 26 + base)
            else:
                resultado += char
        return resultado
    
    def base64_encode_decode(self, texto, criptografar=True):
        """Aplica ou remove a codificação Base64"""
        if criptografar:
            return base64.b64encode(texto.encode('utf-8')).decode('utf-8')
        else:
            return base64.b64decode(texto.encode('utf-8')).decode('utf-8')
    
    def criptografar(self, texto):
        """Aplica as duas camadas de criptografia"""
        # 1ª camada: Cifra de César
        texto_cesar = self.cifra_cesar(texto, True)
        # 2ª camada: Base64
        texto_final = self.base64_encode_decode(texto_cesar, True)
        return texto_final
    
    def descriptografar(self, texto_criptografado):
        """Remove as duas camadas de criptografia"""
        try:
            # Remove 1ª camada: Base64
            texto_base64 = self.base64_encode_decode(texto_criptografado, False)
            # Remove 2ª camada: Cifra de César
            texto_final = self.cifra_cesar(texto_base64, False)
            return texto_final
        except:
            return "Erro ao descriptografar"

class MenuModel:
    def __init__(self, titulo, subtitulo="", descricao="", rodando=True):
        self.titulo = titulo
        self.subtitulo = subtitulo
        self.descricao = descricao
        self.opcoes = {}
        self.rodando = rodando
    
    def adicionar_opcao(self, numero, texto, funcao, descricao=""):
        self.opcoes[str(numero)] = {
            "texto": texto,
            "funcao": funcao,
            "descricao": descricao
        }

    def criar_caixa(self, linhas, centralizar_indices=None):
        """Cria a caixa ajustada ao maior texto"""
        largura = max(len(l) for l in linhas) + 4
        print("┌" + "─" * (largura - 2) + "┐")
        for i, linha in enumerate(linhas):
            if centralizar_indices and i in centralizar_indices:
                conteudo = linha.center(largura - 4)
            else:
                conteudo = linha.ljust(largura - 4)
            print("│ " + conteudo + " │")
        print("└" + "─" * (largura - 2) + "┘")

    def mostrar(self):
        # Divide subtítulo e descrição em múltiplas linhas caso tenham \n
        linhas = [self.titulo]
        if self.subtitulo:
            linhas.extend(self.subtitulo.split("\n"))
        if self.descricao:
            linhas.extend(self.descricao.split("\n"))
        linhas.append("")

        centralizar = set(range(len(linhas) - 1))  # centraliza título, subtítulo e descrição

        for num, op in self.opcoes.items():
            linhas.append(f"[{num}] {op['texto']}")
        
        self.criar_caixa(linhas, centralizar_indices=centralizar)

        escolha = input("\n>> ").strip()
        if escolha in self.opcoes:
            self.opcoes[escolha]["funcao"]()
        else:
            print("Opção inválida!")
            time.sleep(1)

    def executar(self):
        while self.rodando:
            limpa_tela()
            self.mostrar()

    def parar(self):
        self.rodando = False

    def mostrar_texto(self, titulo, conteudo):
        """Mostra um texto longo em caixa"""
        linhas = [titulo, ""]
        linhas.extend(conteudo.split("\n"))
        self.criar_caixa(linhas, centralizar_indices={0})
        input("\nPressione Enter para voltar...")

class SistemaAnotacoes:
    def __init__(self):
        self.cripto = CriptografiaManager()
        self.pasta_arquivos = "Arquivos"
        self.arquivo_anotacoes = os.path.join(self.pasta_arquivos, "Anotações.json")
        self.criar_pasta_arquivos()
        self.anotacoes = self.carregar_anotacoes()
        
        # Configurar menu
        self.menu = MenuModel(
            titulo="Sistema de Anotações Criptografado",
            subtitulo="Versão 2.0 - Segurança Dupla",
            descricao="Cifra de César + Base64"
        )
        self.configurar_menu()
    
    def criar_pasta_arquivos(self):
        """Cria a pasta Arquivos se não existir"""
        if not os.path.exists(self.pasta_arquivos):
            os.makedirs(self.pasta_arquivos)
    
    def carregar_anotacoes(self):
        """Carrega as anotações do arquivo JSON"""
        if os.path.exists(self.arquivo_anotacoes):
            try:
                with open(self.arquivo_anotacoes, 'r', encoding='utf-8') as f:
                    dados = json.load(f)
                    # Descriptografa as anotações
                    for anotacao in dados:
                        anotacao['conteudo'] = self.cripto.descriptografar(anotacao['conteudo'])
                    return dados
            except:
                return []
        return []
    
    def salvar_anotacoes(self):
        """Salva as anotações no arquivo JSON com criptografia"""
        dados_para_salvar = []
        for anotacao in self.anotacoes:
            anotacao_criptografada = anotacao.copy()
            anotacao_criptografada['conteudo'] = self.cripto.criptografar(anotacao['conteudo'])
            dados_para_salvar.append(anotacao_criptografada)
        
        with open(self.arquivo_anotacoes, 'w', encoding='utf-8') as f:
            json.dump(dados_para_salvar, f, indent=2, ensure_ascii=False)
    
    def configurar_menu(self):
        """Configura as opções do menu"""
        self.menu.adicionar_opcao("1", "Adicionar Anotação", self.adicionar_anotacao)
        self.menu.adicionar_opcao("2", "Ver Todas as Anotações", self.ver_todas_anotacoes)
        self.menu.adicionar_opcao("3", "Navegar pelas Anotações", self.navegar_anotacoes)
        self.menu.adicionar_opcao("4", "Deletar Anotação", self.deletar_anotacao)
        self.menu.adicionar_opcao("5", "Estatísticas", self.mostrar_estatisticas)
        self.menu.adicionar_opcao("6", "Sobre o Sistema", self.mostrar_sobre)
        self.menu.adicionar_opcao("0", "Sair", self.menu.parar)
    
    def adicionar_anotacao(self):
        """Adiciona uma nova anotação"""
        limpa_tela()
        print("┌" + "─" * 48 + "┐")
        print("│" + "ADICIONAR NOVA ANOTAÇÃO".center(48) + "│")
        print("└" + "─" * 48 + "┘")
        print()
        
        conteudo = input("Digite sua anotação (Enter duplo para finalizar):\n")
        linha_extra = input()
        if linha_extra:
            conteudo += "\n\n" + linha_extra
            # Permite múltiplas linhas
            while True:
                linha = input()
                if not linha:
                    break
                conteudo += "\n" + linha
        
        if conteudo.strip():
            # Gera ID baseado no maior ID existente + 1
            proximo_id = max([a['id'] for a in self.anotacoes], default=0) + 1
            
            agora = datetime.now()
            anotacao = {
                'id': proximo_id,
                'timestamp': agora.strftime("%Y/%m/%d - %H:%M:%S"),
                'data_completa': agora.isoformat(),
                'conteudo': conteudo.strip()
            }
            
            self.anotacoes.append(anotacao)
            self.salvar_anotacoes()
            
            print(f"\n✓ Anotação #{anotacao['id']} adicionada com sucesso!")
            print(f"  Data: {anotacao['timestamp']}")
        else:
            print("\n✗ Anotação vazia não foi salva.")
        
        input("\nPressione Enter para continuar...")
    
    def ver_todas_anotacoes(self):
        """Mostra todas as anotações"""
        limpa_tela()
        
        if not self.anotacoes:
            self.menu.mostrar_texto("VER ANOTAÇÕES", "Nenhuma anotação encontrada.\n\nCrie sua primeira anotação usando a opção 1 do menu.")
            return
        
        conteudo = ""
        for i, anotacao in enumerate(self.anotacoes):
            if i > 0:
                conteudo += "\n" + "─" * 50 + "\n\n"
            
            conteudo += f"#{anotacao['id']} - ({anotacao['timestamp']})\n\n"
            conteudo += anotacao['conteudo']
        
        self.menu.mostrar_texto("TODAS AS ANOTAÇÕES", conteudo)
    
    def navegar_anotacoes(self):
        """Permite navegar entre as anotações"""
        if not self.anotacoes:
            limpa_tela()
            self.menu.mostrar_texto("NAVEGAR ANOTAÇÕES", "Nenhuma anotação encontrada.")
            return
        
        indice_atual = 0
        
        while True:
            limpa_tela()
            anotacao = self.anotacoes[indice_atual]
            
            # Informações de navegação
            navegacao = f"Anotação {indice_atual + 1} de {len(self.anotacoes)}"
            
            # Anotação anterior e próxima
            anterior = "─"
            proxima = "─"
            
            if indice_atual > 0:
                data_anterior = datetime.fromisoformat(self.anotacoes[indice_atual - 1]['data_completa'])
                anterior = data_anterior.strftime("%Y/%m/%d")
            
            if indice_atual < len(self.anotacoes) - 1:
                data_proxima = datetime.fromisoformat(self.anotacoes[indice_atual + 1]['data_completa'])
                proxima = data_proxima.strftime("%Y/%m/%d")
            
            seletor = f"<<({anterior}) == ({proxima})>>"
            
            conteudo_completo = f"{navegacao}\n{seletor}\n\n"
            conteudo_completo += f"#{anotacao['id']} - ({anotacao['timestamp']})\n\n"
            conteudo_completo += anotacao['conteudo']
            conteudo_completo += "\n\n[A] Anterior | [P] Próxima | [V] Voltar"
            
            linhas = ["NAVEGADOR DE ANOTAÇÕES", ""]
            linhas.extend(conteudo_completo.split("\n"))
            
            self.menu.criar_caixa(linhas, centralizar_indices={0})
            
            escolha = input("\n>> ").strip().upper()
            
            if escolha == "A" and indice_atual > 0:
                indice_atual -= 1
            elif escolha == "P" and indice_atual < len(self.anotacoes) - 1:
                indice_atual += 1
            elif escolha == "V":
                break
            elif not escolha:  # Enter = próxima
                if indice_atual < len(self.anotacoes) - 1:
                    indice_atual += 1
    
    def deletar_anotacao(self):
        """Deleta uma anotação específica"""
        limpa_tela()
        
        if not self.anotacoes:
            self.menu.mostrar_texto("DELETAR ANOTAÇÃO", "Nenhuma anotação encontrada para deletar.")
            return
        
        # Mostra lista de anotações para escolha
        print("┌" + "─" * 60 + "┐")
        print("│" + "DELETAR ANOTAÇÃO".center(60) + "│")
        print("└" + "─" * 60 + "┘")
        print()
        print("Anotações disponíveis:")
        print()
        
        for anotacao in self.anotacoes:
            # Mostra prévia da anotação (primeiras 50 caracteres)
            preview = anotacao['conteudo'][:50] + "..." if len(anotacao['conteudo']) > 50 else anotacao['conteudo']
            print(f"#{anotacao['id']} - {anotacao['timestamp']}")
            print(f"   {preview}")
            print()
        
        print("Digite o ID da anotação a ser deletada (ou 0 para cancelar):")
        
        try:
            escolha = int(input(">> ").strip())
            
            if escolha == 0:
                print("Operação cancelada.")
                input("\nPressione Enter para continuar...")
                return
            
            # Procura a anotação pelo ID
            anotacao_encontrada = None
            indice_encontrado = -1
            
            for i, anotacao in enumerate(self.anotacoes):
                if anotacao['id'] == escolha:
                    anotacao_encontrada = anotacao
                    indice_encontrado = i
                    break
            
            if anotacao_encontrada:
                # Mostra a anotação e pede confirmação
                print(f"\n┌─ Anotação #{anotacao_encontrada['id']} ─────────────────────┐")
                print(f"│ Data: {anotacao_encontrada['timestamp']:<30} │")
                print("├" + "─" * 50 + "┤")
                
                conteudo_linhas = anotacao_encontrada['conteudo'].split('\n')
                for linha in conteudo_linhas[:3]:  # Mostra até 3 linhas
                    print(f"│ {linha[:48]:<48} │")
                
                if len(conteudo_linhas) > 3:
                    print("│ ...                                            │")
                
                print("└" + "─" * 50 + "┘")
                
                confirmar = input(f"\nTem certeza que deseja deletar a anotação #{escolha}? (s/N): ").strip().lower()
                
                if confirmar == 's':
                    self.anotacoes.pop(indice_encontrado)
                    self.salvar_anotacoes()
                    print(f"\n✓ Anotação #{escolha} deletada com sucesso!")
                else:
                    print("\n✗ Operação cancelada.")
            else:
                print(f"\n✗ Anotação com ID #{escolha} não encontrada.")
                
        except ValueError:
            print("\n✗ ID inválido. Digite apenas números.")
        
        input("\nPressione Enter para continuar...")
    
    def mostrar_estatisticas(self):
        """Mostra estatísticas das anotações"""
        limpa_tela()
        
        if not self.anotacoes:
            self.menu.mostrar_texto("ESTATÍSTICAS", "Nenhuma anotação encontrada para gerar estatísticas.")
            return
        
        # Cálculos das estatísticas
        total_anotacoes = len(self.anotacoes)
        
        # Caracteres e parágrafos
        total_caracteres = sum(len(a['conteudo']) for a in self.anotacoes)
        total_paragrafos = sum(len(a['conteudo'].split('\n\n')) for a in self.anotacoes)
        total_linhas = sum(len(a['conteudo'].split('\n')) for a in self.anotacoes)
        
        # Records
        anotacao_maior = max(self.anotacoes, key=lambda x: len(x['conteudo']))
        maior_caracteres = len(anotacao_maior['conteudo'])
        maior_paragrafos = len(anotacao_maior['conteudo'].split('\n\n'))
        maior_linhas = len(anotacao_maior['conteudo'].split('\n'))
        
        # Datas
        primeira_data = min(self.anotacoes, key=lambda x: x['data_completa'])['timestamp']
        ultima_data = max(self.anotacoes, key=lambda x: x['data_completa'])['timestamp']
        
        # Médias
        media_caracteres = total_caracteres // total_anotacoes
        media_paragrafos = total_paragrafos / total_anotacoes
        media_linhas = total_linhas / total_anotacoes
        
        estatisticas = f"""RESUMO GERAL:
• Total de anotações: {total_anotacoes}
• Primeira anotação: {primeira_data}
• Última anotação: {ultima_data}

CONTADORES TOTAIS:
• Caracteres escritos: {total_caracteres:,}
• Parágrafos criados: {total_paragrafos}
• Linhas digitadas: {total_linhas}

RECORDS (MAIOR ANOTAÇÃO):
• Anotação #{anotacao_maior['id']} ({anotacao_maior['timestamp']})
• Caracteres: {maior_caracteres}
• Parágrafos: {maior_paragrafos}
• Linhas: {maior_linhas}

MÉDIAS POR ANOTAÇÃO:
• Caracteres: {media_caracteres}
• Parágrafos: {media_paragrafos:.1f}
• Linhas: {media_linhas:.1f}

SEGURANÇA:
• Criptografia: Cifra de César + Base64
• Arquivo: {self.arquivo_anotacoes}"""
        
        self.menu.mostrar_texto("ESTATÍSTICAS DO SISTEMA", estatisticas)
    
    def mostrar_sobre(self):
        """Mostra informações sobre o sistema"""
        limpa_tela()
        
        sobre = """Sistema de Anotações Criptografado v2.0

RECURSOS:
• Criptografia dupla (César + Base64)
• Interface adaptável com caixas
• Navegação entre anotações
• Estatísticas completas
• Função de deletar anotações
• Armazenamento em JSON
• Organização em pastas

SEGURANÇA:
• As anotações são criptografadas antes de serem salvas
• Utiliza Cifra de César combinada com Base64
• Arquivos organizados na pasta 'Arquivos'

NAVEGAÇÃO:
• Use o navegador para ver anotações uma por vez
• Indicadores de anotação anterior/próxima
• Contador de posição atual

FUNCIONALIDADES:
• Adicionar novas anotações
• Visualizar todas as anotações
• Navegar entre anotações individualmente
• Deletar anotações específicas por ID
• Ver estatísticas detalhadas

DESENVOLVIDO COM:
• Python 3
• JSON para armazenamento
• Criptografia multicamada
• Interface de texto responsiva

OBS: Claude.AI me ajudou neste sistema de anotação melhorado. Eu tentei fazer mas não consegui fazer pela
falta de aprofundamento em POO, tenho que estudar mais a fundo.
-Wesley, 29/09/25"""
        
        self.menu.mostrar_texto("SOBRE O SISTEMA", sobre)
    
    def executar(self):
        """Inicia o sistema"""
        self.menu.executar()
        
        # Salva ao sair
        self.salvar_anotacoes()
        limpa_tela()
        print("┌" + "─" * 40 + "┐")
        print("│" + "Sistema encerrado com segurança!".center(40) + "│")
        print("│" + "Todas as anotações foram salvas.".center(40) + "│")
        print("└" + "─" * 40 + "┘")

def main():
    """Função principal"""
    try:
        sistema = SistemaAnotacoes()
        sistema.executar()
    except KeyboardInterrupt:
        limpa_tela()
        print("\n┌─────────────────────────────┐")
        print("│    Sistema interrompido!    │")
        print("└─────────────────────────────┘")
    except Exception as e:
        limpa_tela()
        print(f"\n┌─────────────────────────────┐")
        print(f"│       Erro no sistema:      │")
        print(f"│  {str(e)[:25]:^25}  │")
        print(f"└─────────────────────────────┘")

if __name__ == "__main__":
    main()
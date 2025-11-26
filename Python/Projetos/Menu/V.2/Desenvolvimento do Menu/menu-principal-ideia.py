import os
import time
import json
import base64
from datetime import datetime

def limpa_tela():
    if os.name == 'nt':  
        os.system('cls')
    else:  
        os.system('clear')

def capturar_tecla():
    """Captura uma tecla sem exibir no terminal"""
    if os.name == 'nt':  # Windows
        import msvcrt
        return msvcrt.getch().decode('utf-8').upper()
    else:  # Linux/Mac
        import sys
        return sys.stdin.read(1).upper()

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
        texto_cesar = self.cifra_cesar(texto, True)
        texto_final = self.base64_encode_decode(texto_cesar, True)
        return texto_final
    
    def descriptografar(self, texto_criptografado):
        """Remove as duas camadas de criptografia"""
        try:
            texto_base64 = self.base64_encode_decode(texto_criptografado, False)
            texto_final = self.cifra_cesar(texto_base64, False)
            return texto_final
        except:
            return "Erro ao descriptografar"

"""Modelo de Menu"""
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
        linhas = [self.titulo]
        linhas.extend(self.subtitulo.split("\n"))
        linhas.extend(self.descricao.split("\n"))
        linhas.append("")

        centralizar = set(range(len(linhas)))  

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
        linhas = [titulo, ""]
        linhas.extend(conteudo.split("\n"))
        self.criar_caixa(linhas, centralizar_indices={0})
        input("\nPressione Enter para voltar...")

class SistemaAnotacoes_Konami:
    def __init__(self):
        self.cripto = CriptografiaManager()
        self.pasta_arquivos = "Arquivos"
        self.arquivo_anotacoes = os.path.join(self.pasta_arquivos, "Logs.json")
        self.criar_pasta_arquivos()
        self.anotacoes = self.carregar_anotacoes()
        
        self.menu = MenuModel(
            titulo="Sistema de Anotações Criptografado",
            subtitulo="Versão 2.0 - Segurança Dupla",
            descricao="Cifra de César + Base64"
        )
        self.configurar_menu()
    
    def criar_pasta_arquivos(self):
        if not os.path.exists(self.pasta_arquivos):
            os.makedirs(self.pasta_arquivos)
    
    def carregar_anotacoes(self):
        if os.path.exists(self.arquivo_anotacoes):
            try:
                with open(self.arquivo_anotacoes, 'r', encoding='utf-8') as f:
                    dados = json.load(f)
                    for anotacao in dados:
                        anotacao['conteudo'] = self.cripto.descriptografar(anotacao['conteudo'])
                    return dados
            except:
                return []
        return []
    
    def salvar_anotacoes(self):
        dados_para_salvar = []
        for anotacao in self.anotacoes:
            anotacao_criptografada = anotacao.copy()
            anotacao_criptografada['conteudo'] = self.cripto.criptografar(anotacao['conteudo'])
            dados_para_salvar.append(anotacao_criptografada)
        
        with open(self.arquivo_anotacoes, 'w', encoding='utf-8') as f:
            json.dump(dados_para_salvar, f, indent=2, ensure_ascii=False)
    
    def configurar_menu(self):
        self.menu.adicionar_opcao("1", "Adicionar Anotação", self.adicionar_anotacao)
        self.menu.adicionar_opcao("2", "Ver Todas as Anotações", self.ver_todas_anotacoes)
        self.menu.adicionar_opcao("3", "Navegar pelas Anotações", self.navegar_anotacoes)
        self.menu.adicionar_opcao("4", "Deletar Anotação", self.deletar_anotacao)
        self.menu.adicionar_opcao("5", "Estatísticas", self.mostrar_estatisticas)
        self.menu.adicionar_opcao("6", "Sobre o Sistema", self.mostrar_sobre)
        self.menu.adicionar_opcao("0", "Sair", self.menu.parar)
    
    def adicionar_anotacao(self):
        limpa_tela()
        print("┌" + "─" * 48 + "┐")
        print("│" + "ADICIONAR NOVA ANOTAÇÃO".center(48) + "│")
        print("└" + "─" * 48 + "┘")
        print()
        
        conteudo = input("Digite sua anotação (Enter duplo para finalizar):\n")
        linha_extra = input()
        if linha_extra:
            conteudo += "\n\n" + linha_extra
            while True:
                linha = input()
                if not linha:
                    break
                conteudo += "\n" + linha
        
        if conteudo.strip():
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
        if not self.anotacoes:
            limpa_tela()
            self.menu.mostrar_texto("NAVEGAR ANOTAÇÕES", "Nenhuma anotação encontrada.")
            return
        
        indice_atual = 0
        
        while True:
            limpa_tela()
            anotacao = self.anotacoes[indice_atual]
            
            navegacao = f"Anotação {indice_atual + 1} de {len(self.anotacoes)}"
            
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
            elif not escolha:
                if indice_atual < len(self.anotacoes) - 1:
                    indice_atual += 1
    
    def deletar_anotacao(self):
        limpa_tela()
        
        if not self.anotacoes:
            self.menu.mostrar_texto("DELETAR ANOTAÇÃO", "Nenhuma anotação encontrada para deletar.")
            return
        
        print("┌" + "─" * 60 + "┐")
        print("│" + "DELETAR ANOTAÇÃO".center(60) + "│")
        print("└" + "─" * 60 + "┘")
        print()
        print("Anotações disponíveis:")
        print()
        
        for anotacao in self.anotacoes:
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
            
            anotacao_encontrada = None
            indice_encontrado = -1
            
            for i, anotacao in enumerate(self.anotacoes):
                if anotacao['id'] == escolha:
                    anotacao_encontrada = anotacao
                    indice_encontrado = i
                    break
            
            if anotacao_encontrada:
                print(f"\n┌─ Anotação #{anotacao_encontrada['id']} ─────────────────────┐")
                print(f"│ Data: {anotacao_encontrada['timestamp']:<30} │")
                print("├" + "─" * 50 + "┤")
                
                conteudo_linhas = anotacao_encontrada['conteudo'].split('\n')
                for linha in conteudo_linhas[:3]:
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
        limpa_tela()
        
        if not self.anotacoes:
            self.menu.mostrar_texto("ESTATÍSTICAS", "Nenhuma anotação encontrada para gerar estatísticas.")
            return
        
        total_anotacoes = len(self.anotacoes)
        total_caracteres = sum(len(a['conteudo']) for a in self.anotacoes)
        total_paragrafos = sum(len(a['conteudo'].split('\n\n')) for a in self.anotacoes)
        total_linhas = sum(len(a['conteudo'].split('\n')) for a in self.anotacoes)
        
        anotacao_maior = max(self.anotacoes, key=lambda x: len(x['conteudo']))
        maior_caracteres = len(anotacao_maior['conteudo'])
        maior_paragrafos = len(anotacao_maior['conteudo'].split('\n\n'))
        maior_linhas = len(anotacao_maior['conteudo'].split('\n'))
        
        primeira_data = min(self.anotacoes, key=lambda x: x['data_completa'])['timestamp']
        ultima_data = max(self.anotacoes, key=lambda x: x['data_completa'])['timestamp']
        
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
• Interface de texto responsiva"""
        
        self.menu.mostrar_texto("SOBRE O SISTEMA", sobre)
    
    def executar(self):
        self.menu.executar()
        self.salvar_anotacoes()
        limpa_tela()
        print("┌" + "─" * 40 + "┐")
        print("│" + "Sistema encerrado com segurança!".center(40) + "│")
        print("│" + "Todas as anotações foram salvas.".center(40) + "│")
        print("└" + "─" * 40 + "┘")

class BIOS(MenuModel):
    def __init__(self):
        super().__init__(
            titulo="Menu 'BIOS'",
            subtitulo="Sistema de Teste\nVersão 2.0",
            descricao="Olá, seja bem-vindo ao meu Menu 2.0!\nAproveite a navegação :)"
        )
        self.adicionar_opcao("1", "Iniciar", self.opcao_iniciar)
        self.adicionar_opcao("2", "Configurações", self.opcao_configuracoes)
        self.adicionar_opcao("3", "Sobre", self.opcao_sobre)
        self.adicionar_opcao("4", "Ajuda", self.opcao_ajuda)
        self.adicionar_opcao("5", "Sair", self.opcao_sair)

    def opcao_iniciar(self):
        limpa_tela()
        self.mostrar_texto("Iniciando", "\nWIP (  ;   V   ;   )")

    def opcao_configuracoes(self):
        limpa_tela()
        self.mostrar_texto("Configurações", "\nWIP (  ;   V   ;   )")

    def verificar_codigo_konami(self):
        """Verifica se o código Konami foi digitado"""
        sequencia_correta = "WWSSADADBA"
        
        print("\n")
        entrada = input(">> ").strip().upper()
        
        if entrada == sequencia_correta:
            print("\n🎮 CÓDIGO KONAMI ATIVADO! 🎮")
            time.sleep(1)
            return True
        
        return False

    def opcao_sobre(self):
        limpa_tela()
        linhas = ["Sobre", ""]
        conteudo = """                                     Seja Bem Vindo ao meu Menu 2.0!

Desde que fiz a 1ª versão em 12/05/25, tenho refletido na proxima, assim cá estou a programar a 2ª versão.

                                                 Origens
                                                      
Resumidamente, quando começei a aprender a programar em Python, as condicionais foram um dos fundamentos 
que me apaixonei porque com ela pensei que podia programar um menu e bam, ai está a minha ideia, um menu 
que reunisse todas as minhas atividades de Programação do curso. Todavia, isso seria meu desafio pessoal,
cada vez que aprendesse algo em Python e fizesse algo, teria que incluir no menu e, talvez, implementar
novas funções e funcionalidades como na finalizada primeira versão tem o sistema de anotação.

Enfim, escrevo isso enquanto programo no dia 29/09/25 as 1:55am, deixando antes de dormir, um lembrete p/
mim e para o leitor:

Sejam livres para criar.
Sejam vocês mesmos!

Ass. Wesley
(W,W,S,S,A,D,A,D,B,A)"""
        
        linhas.extend(conteudo.split("\n"))
        self.criar_caixa(linhas, centralizar_indices={0})
        
        if self.verificar_codigo_konami():
            limpa_tela()
            sistema = SistemaAnotacoes_Konami()
            sistema.executar()

    def opcao_ajuda(self):
        limpa_tela()
        self.mostrar_texto("Ajuda", "\n\nNavegue pelas opções digitando o número.\nUse [5] para sair do programa.")

    def opcao_sair(self):
        print("Saindo...")
        time.sleep(1)
        self.parar()

if __name__ == "__main__":
    bios = BIOS()
    bios.executar()
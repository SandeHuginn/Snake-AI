import pygame
import random
import threading
import queue

from chatbot import enviar_mensagem

# Inicializa pygame
pygame.init()

# Cores
BRANCO = (255, 255, 255)
PRETO = (0, 0, 0)
VERMELHO = (213, 50, 80)
VERDE = (0, 255, 0)
AZUL = (50, 153, 213)

# Tela
LARGURA = 600
ALTURA = 400

tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Jogo da Cobrinha")

clock = pygame.time.Clock()

# Configurações
TAMANHO_BLOCO = 10
VELOCIDADE = 15
VELOCIDADE_TREINAMENTO = 240

# Direções
CIMA = 0
DIREITA = 1
BAIXO = 2
ESQUERDA = 3

# Fontes
fonte = pygame.font.SysFont("arial", 30)
fonte_titulo = pygame.font.SysFont("arial", 50)

# Lista para salvar pontuações
pontuacoes = []


def escrever(texto, cor, tamanho, x, y):
    fonte_temp = pygame.font.SysFont("arial", tamanho)
    texto_render = fonte_temp.render(texto, True, cor)
    tela.blit(texto_render, (x, y))


def desenhar_cobra(tamanho, lista_cobra):
    for bloco in lista_cobra:
        pygame.draw.rect(
            tela,
            VERDE,
            [bloco[0], bloco[1], tamanho, tamanho]
        )


def mostrar_pontuacao(score):
    texto = fonte.render(f"Pontos: {score}", True, BRANCO)
    tela.blit(texto, [10, 10])

# TELA DO ASSISTENTE VIRTUAL
def tela_chatbot():

    mensagens = [
        ("Snake AI", "Olá! Como posso ajudar você?")
    ]

    entrada = ""
    respostas = queue.Queue()
    aguardando_resposta = False

    while True:

        tela.fill(PRETO)

        escrever("ASSISTENTE VIRTUAL", VERDE, 35, 120, 20)


        # Organiza as mensagens em linhas que cabem na janela.
        linhas_conversa = []

        fonte_mensagem = pygame.font.SysFont("arial", 16)

        for autor, mensagem in mensagens:

            cor = AZUL if autor == "Você" else BRANCO

            linhas_conversa.append((f"{autor}:", cor))

            palavras = mensagem.split()
            linha = ""

            for palavra in palavras:

                teste = linha + palavra + " "

                # Verifica a largura real do texto em pixels.
                if fonte_mensagem.size(teste)[0] > 550:

                    linhas_conversa.append((linha, BRANCO))
                    linha = palavra + " "

                else:
                    linha = teste

            if linha:
                linhas_conversa.append((linha, BRANCO))

        # Exibe somente as últimas 10 linhas.
        y = 85

        for texto, cor in linhas_conversa[-10:]:

            texto_renderizado = fonte_mensagem.render(
                texto, True, cor
            )

            tela.blit(texto_renderizado, (20, y))

            y += 22

        # Campo de entrada.
        pygame.draw.rect(tela, AZUL, (10, 335, 580, 35), 2)

        escrever("> " + entrada, BRANCO, 18, 18, 340)

        escrever(
            "ENTER - Enviar | ESC - Voltar",
            VERDE, 16, 100, 375
        )

        if aguardando_resposta:
            escrever("Aguardando resposta...", AZUL, 16, 20, 305)

        pygame.display.update()

        # Verifica se chegou alguma resposta do Dialogflow.
        try:
            while True:
                resposta = respostas.get_nowait()
                mensagens.append(("Snake AI", resposta))
                aguardando_resposta = False

        except queue.Empty:
            pass

        for evento in pygame.event.get():

            if evento.type == pygame.QUIT:
                pygame.quit()
                quit()

            if evento.type == pygame.KEYDOWN:

                if evento.key == pygame.K_ESCAPE:
                    return

                elif evento.key == pygame.K_RETURN:

                    if entrada.strip() and not aguardando_resposta:

                        mensagem = entrada.strip()

                        mensagens.append(("Você", mensagem))

                        entrada = ""
                        aguardando_resposta = True

                        # Consulta o Dialogflow em outra thread.
                        def consultar_dialogflow(texto):

                            resposta = enviar_mensagem(texto)
                            respostas.put(resposta)

                        threading.Thread(
                            target=consultar_dialogflow,
                            args=(mensagem,),
                            daemon=True
                        ).start()

                elif evento.key == pygame.K_BACKSPACE:
                    entrada = entrada[:-1]

                elif evento.unicode.isprintable():
                    entrada += evento.unicode

# MENU PRINCIPAL
def menu():
    while True:
        tela.fill(PRETO)

        escrever("JOGO DA COBRINHA", VERDE, 45, 60, 50)
        escrever("1 - Jogar", BRANCO, 26, 150, 125)
        escrever("2 - Pontuações", BRANCO, 26, 150, 165)
        escrever("3 - Treinamento IA", BRANCO, 26, 150, 205)
        escrever("4 - Treinamento acelerado", BRANCO, 24, 150, 245)
        escrever("5 - Testar IA", BRANCO, 26, 150, 285)
        escrever("6 - Assistente Virtual", BRANCO, 24, 150, 325)
        escrever("7 - Sair", BRANCO, 26, 150, 365)

        pygame.display.update()

        for evento in pygame.event.get():

            if evento.type == pygame.QUIT:
                pygame.quit()
                quit()

            if evento.type == pygame.KEYDOWN:

                if evento.key == pygame.K_1:
                    jogo(modo_ia=False)

                elif evento.key == pygame.K_2:
                    tela_pontuacoes()

                elif evento.key == pygame.K_3:
                    jogo(modo_ia=True, treinamento=True)

                elif evento.key == pygame.K_4:
                    jogo(modo_ia=True, treinamento_rapido=True)

                elif evento.key == pygame.K_5:
                    jogo(modo_ia=True, treinamento=False)

                elif evento.key == pygame.K_6:
                    tela_chatbot()

                elif evento.key == pygame.K_7:
                    pygame.quit()
                    quit()

# TELA DE PONTUAÇÕES
def tela_pontuacoes():

    while True:

        tela.fill(PRETO)

        escrever("PONTUAÇÕES", AZUL, 45, 170, 40)

        if len(pontuacoes) == 0:
            escrever("Nenhuma pontuação ainda", BRANCO, 25, 150, 150)

        else:
            y = 120

            for i, pontos in enumerate(sorted(pontuacoes, reverse=True)):
                escrever(f"{i+1}° Lugar: {pontos}", BRANCO, 28, 180, y)
                y += 40

        escrever("ESC - Voltar", VERMELHO, 25, 210, 340)

        pygame.display.update()

        for evento in pygame.event.get():

            if evento.type == pygame.QUIT:
                pygame.quit()
                quit()

            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    return

# Movimentação
def mover_cobra(x, y, direcao):
    if direcao == CIMA:
        y -= TAMANHO_BLOCO

    elif direcao == DIREITA:
        x += TAMANHO_BLOCO

    elif direcao == BAIXO:
        y += TAMANHO_BLOCO

    elif direcao == ESQUERDA:
        x -= TAMANHO_BLOCO

    return x,y

def gerar_comida(cobra_lista):

    while True:

        comida_x = random.randrange(
            0, LARGURA, TAMANHO_BLOCO
        )

        comida_y = random.randrange(
            0, ALTURA, TAMANHO_BLOCO
        )

        if [comida_x, comida_y] not in cobra_lista:
            return comida_x, comida_y

# Verifica se uma posição é perigosa
def existe_perigo(x, y, direcao, cobra_lista, comida_x, comida_y):

    # Calcula a próxima posição da cobra
    proximo_x, proximo_y = mover_cobra(x, y, direcao)

    # Verifica se a cobra vai bater na parede
    if (
        proximo_x < 0
        or proximo_x >= LARGURA
        or proximo_y < 0
        or proximo_y >= ALTURA
    ):
        return True

    # Verifica se a cobra vai bater no próprio corpo
    proxima_posicao = [proximo_x, proximo_y]

    corpo = cobra_lista[:-1]

    # Se não comer, a cauda normalmente vai sair da posição atual
    vai_comer = (
        proximo_x == comida_x
        and proximo_y == comida_y
    )

    if not vai_comer and corpo:
        corpo = corpo[1:]

    if proxima_posicao in corpo:
        return True

    # Se não encontrar perigo
    return False

# Obtém o estado atual para a IA
def obter_estado(x, y, direcao, cobra_lista, comida_x, comida_y):

    # Descobre as direções relativas à cobra
    direcao_direita = (direcao + 1) % 4
    direcao_esquerda = (direcao - 1) % 4

    # Detecta os perigos
    perigo_frente = existe_perigo(
        x, y, direcao, cobra_lista, comida_x, comida_y
    )

    perigo_direita = existe_perigo(
        x, y, direcao_direita, cobra_lista, comida_x, comida_y
    )

    perigo_esquerda = existe_perigo(
        x, y, direcao_esquerda, cobra_lista, comida_x, comida_y
    )

    # Retorna as informações em uma tupla
    estado = (
        perigo_frente,
        perigo_direita,
        perigo_esquerda,

        direcao == ESQUERDA,
        direcao == DIREITA,
        direcao == CIMA,
        direcao == BAIXO,

        comida_x < x,
        comida_x > x,
        comida_y < y,
        comida_y > y
    )

    return estado

def aplicar_acao(direcao, acao):
    # Ação 0: continuar em frente.
    if acao == 0:
        return direcao

    # Ação 1: virar à direita.
    elif acao == 1:
        return (direcao + 1) % 4

    # Ação 2: virar à esquerda.
    elif acao == 2:
        return (direcao - 1) % 4

    return direcao

# Agente de aprendizado por reforço: Q-Learning
class AgenteQLearning:

    def __init__(self):

        # Tabela que armazenará o conhecimento da IA.
        self.q_tabela = {}

        self.total_atualizacoes = 0

        # Taxa de aprendizado.
        self.taxa_aprendizado = 0.1

        # Importância das recompensas futuras.
        self.fator_desconto = 0.9

        # Probabilidade inicial de explorar ações aleatórias.
        self.epsilon = 1.0

        # Limite mínimo de exploração.
        self.epsilon_minimo = 0.05

        # Velocidade de redução da exploração.
        self.decaimento_epsilon = 0.995

    # Obtém os valores das três ações para determinado estado.
    def obter_valores(self, estado):

        if estado not in self.q_tabela:
            self.q_tabela[estado] = [0.0, 0.0, 0.0]

        return self.q_tabela[estado]

    # Escolhe uma ação usando exploração ou conhecimento.
    def escolher_acao(self, estado, explorar=True):

        # Durante o treinamento, obtém os valores da tabela Q.
        if explorar:
            valores = self.obter_valores(estado)

            # Exploração: experimenta uma ação aleatória.
            if random.random() < self.epsilon:
                return random.randrange(3)

        else:
            # Durante o teste, consulta a tabela sem modificá-la.
            valores = self.q_tabela.get(estado, [0.0, 0.0, 0.0])

        # Aproveitamento: escolhe a ação com maior valor.
        return valores.index(max(valores))


    # Atualiza o conhecimento com base na recompensa.
    def aprender(self, estado, acao, recompensa, proximo_estado, terminou):

        valores = self.obter_valores(estado)

        valor_atual = valores[acao]

        if terminou:
            melhor_valor_futuro = 0.0
        else:
            melhor_valor_futuro = max(
                self.obter_valores(proximo_estado)
            )

        novo_valor = recompensa + (
            self.fator_desconto * melhor_valor_futuro
        )

        valores[acao] = valor_atual + (
            self.taxa_aprendizado * (novo_valor - valor_atual)
        )

        self.total_atualizacoes += 1

    # Reduz a exploração depois de cada partida.
    def encerrar_episodio(self):

        self.epsilon = max(
            self.epsilon_minimo,
            self.epsilon * self.decaimento_epsilon
        )


# Cria o agente que será utilizado durante o jogo.
agente = AgenteQLearning()

estatisticas_ia = {
    "episodios": 0,
    "pontuacoes": []
}

estatisticas_teste = {
    "episodios": 0,
    "pontuacoes": []
}

def registrar_resultado_ia(pontuacao, treinamento_rapido=False):
    estatisticas_ia["episodios"] += 1
    estatisticas_ia["pontuacoes"].append(pontuacao)

    # Calcula a média das últimas 20 partidas.
    ultimas = estatisticas_ia["pontuacoes"][-20:]
    media = sum(ultimas) / len(ultimas)

    print("\n--- DESEMPENHO DA IA ---")
    print(f"Episódio: {estatisticas_ia['episodios']}")
    print(f"Pontuação: {pontuacao}")
    print(f"Média das últimas {len(ultimas)} partidas: {media:.2f}")
    print(f"Estados conhecidos: {len(agente.q_tabela)}")
    print(f"Atualizações de Q: {agente.total_atualizacoes}")
    print(f"Epsilon: {agente.epsilon:.3f}")    

    # Atualiza a tela com o progresso do treinamento acelerado.
    if treinamento_rapido:

        tela.fill(PRETO)

        escrever("TREINAMENTO ACELERADO", VERDE, 30, 100, 60)

        escrever(
            f"Episodios: {estatisticas_ia['episodios']}",
            BRANCO, 25, 100, 130
        )

        escrever(
            f"Pontuacao: {pontuacao}",
            BRANCO, 25, 100, 170
        )

        escrever(
            f"Media das ultimas partidas: {media:.2f}",
            BRANCO, 25, 100, 210
        )

        escrever(
            f"Estados conhecidos: {len(agente.q_tabela)}",
            BRANCO, 25, 100, 250
        )

        escrever(
            f"Epsilon: {agente.epsilon:.3f}",
            BRANCO, 25, 100, 290
        )

        escrever(
            "ESC - Encerrar treinamento",
            VERMELHO, 20, 100, 350
        )

        pygame.display.update()

def registrar_resultado_teste(pontuacao):

    estatisticas_teste["episodios"] += 1
    estatisticas_teste["pontuacoes"].append(pontuacao)

    # Calcula a média das últimas 20 partidas de teste.
    ultimas = estatisticas_teste["pontuacoes"][-20:]
    media = sum(ultimas) / len(ultimas)

    print("\n--- DESEMPENHO DA IA - TESTE ---")
    print(f"Partidas testadas: {estatisticas_teste['episodios']}")
    print(f"Pontuação: {pontuacao}")
    print(f"Média das últimas {len(ultimas)} partidas: {media:.2f}")
    print(f"Estados conhecidos: {len(agente.q_tabela)}")
    print(f"Epsilon: {agente.epsilon:.3f}")

# JOGO
def jogo(modo_ia=False, treinamento_rapido=False, treinamento=False):

    # O treinamento acelerado sempre utiliza a IA.
    if treinamento_rapido:
        modo_ia = True
        treinamento = True

    fim_jogo = False
    game_over = False
    treinamento_automatico = False

    x = LARGURA / 2
    y = ALTURA / 2

    direcao = DIREITA

    cobra_lista = [[x, y]]
    comprimento = 1

    comida_x, comida_y = gerar_comida(cobra_lista)

    # Exibe uma mensagem quando o treinamento acelerado começa.
    if treinamento_rapido:
        tela.fill(PRETO)

        escrever(
            "TREINAMENTO ACELERADO",
            VERDE,
            30,
            100,
            145
        )

        escrever(
            "ESC - Encerrar e voltar ao menu",
            BRANCO,
            20,
            105,
            205
        )

        pygame.display.update()

    while not fim_jogo:


        # GAME OVER
        while game_over:

            # Reinicia automaticamente nos modos de treinamento.
            if modo_ia and (treinamento_rapido or treinamento_automatico):

                x = LARGURA / 2
                y = ALTURA / 2

                direcao = DIREITA

                cobra_lista = [[x, y]]
                comprimento = 1

                comida_x, comida_y = gerar_comida(cobra_lista)

                game_over = False
                break

            # Menu de resultados do teste da IA.
            if modo_ia:

                tela.fill(PRETO)

                if treinamento:
                    escrever("TREINAMENTO DA INTELIGENCIA ARTIFICIAL", VERDE, 26, 45, 40)
                else:
                    escrever("TESTE DA INTELIGENCIA ARTIFICIAL", VERDE, 30, 45, 40)

                if treinamento:
                    estatisticas = estatisticas_ia
                else:
                    estatisticas = estatisticas_teste

                escrever(
                    f"Episodios: {estatisticas['episodios']}",
                    BRANCO, 25, 100, 110
                )

                escrever(
                    f"Pontuacao: {comprimento - 1}",
                    BRANCO, 25, 100, 150
                )

                ultimas = estatisticas["pontuacoes"][-20:]
                media = sum(ultimas) / len(ultimas) if ultimas else 0

                escrever(
                    f"Media das ultimas partidas: {media:.2f}",
                    BRANCO, 22, 100, 190
                )

                escrever(
                    f"Estados conhecidos: {len(agente.q_tabela)}",
                    BRANCO, 22, 100, 230
                )

                if treinamento:
                    escrever(
                        f"Epsilon: {agente.epsilon:.3f}",
                        BRANCO, 22, 100, 270
                    )
                else:
                    escrever(
                        f"Epsilon: {agente.epsilon:.3f} (Exploracao desativada)",
                        BRANCO, 18, 100, 270
                    )

                if treinamento:
                    escrever(
                        "A - Iniciar treinamento automatico",
                        VERDE, 22, 65, 320
                    )
                else:
                    escrever(
                        "R - Realizar novo teste",
                        VERDE, 22, 65, 320
                    )

                escrever(
                    "ESC - Voltar ao menu principal",
                    VERMELHO, 22, 65, 355
                )

                pygame.display.update()
                clock.tick(30)

                for evento in pygame.event.get():

                    if evento.type == pygame.QUIT:
                        pygame.quit()
                        quit()

                    if evento.type == pygame.KEYDOWN:

                        if evento.key == pygame.K_ESCAPE:
                            return

                        # Continua o treinamento automático.
                        elif treinamento and evento.key == pygame.K_a:

                            treinamento_automatico = True

                            x = LARGURA / 2
                            y = ALTURA / 2
                            direcao = DIREITA

                            cobra_lista = [[x, y]]
                            comprimento = 1

                            comida_x, comida_y = gerar_comida(cobra_lista)

                            game_over = False
                            break

                        # Inicia uma nova avaliação da IA.
                        elif not treinamento and evento.key == pygame.K_r:

                            x = LARGURA / 2
                            y = ALTURA / 2
                            direcao = DIREITA

                            cobra_lista = [[x, y]]
                            comprimento = 1

                            comida_x, comida_y = gerar_comida(cobra_lista)

                            game_over = False
                            break

                continue

            # Tela de Game Over do modo manual.
            tela.fill(PRETO)

            escrever("VOCE PERDEU!", VERMELHO, 45, 150, 100)

            escrever("C - Jogar Novamente", BRANCO, 30, 150, 200)
            escrever("M - Menu Principal", BRANCO, 30, 150, 240)
            escrever("Q - Sair", BRANCO, 30, 150, 280)

            pygame.display.update()

            for evento in pygame.event.get():

                if evento.type == pygame.QUIT:
                    pygame.quit()
                    quit()

                if evento.type == pygame.KEYDOWN:

                    if evento.key == pygame.K_c:

                        x = LARGURA / 2
                        y = ALTURA / 2

                        direcao = DIREITA

                        cobra_lista = [[x, y]]
                        comprimento = 1

                        comida_x, comida_y = gerar_comida(cobra_lista)

                        game_over = False
                        break

                    elif evento.key == pygame.K_m:
                        return

                    elif evento.key == pygame.K_q:
                        pygame.quit()
                        quit()


        # EVENTOS
        for evento in pygame.event.get():

            if evento.type == pygame.QUIT:
                fim_jogo = True

            elif evento.type == pygame.KEYDOWN:

                # ESC encerra o treinamento acelerado.
                if (
                    (treinamento_rapido or treinamento_automatico)
                    and evento.key == pygame.K_ESCAPE
                ):
                    return

                # Controles manuais continuam funcionando normalmente.
                if not modo_ia:

                    if evento.key == pygame.K_LEFT:
                        direcao = ESQUERDA

                    elif evento.key == pygame.K_RIGHT:
                        direcao = DIREITA

                    elif evento.key == pygame.K_UP:
                        direcao = CIMA

                    elif evento.key == pygame.K_DOWN:
                        direcao = BAIXO

        # Encerra o loop se a janela for fechada.
        if fim_jogo:
            break

        # Se estiver no modo IA, ela escolhe a direção.
        if modo_ia:
            estado = obter_estado(
                x, y, direcao, cobra_lista, comida_x, comida_y
            )

            acao = agente.escolher_acao(estado, explorar=treinamento)

            direcao = aplicar_acao(direcao, acao)
        
        # Atualiza posição
        x, y = mover_cobra(x, y, direcao)

        # Colisão com parede
        if x >= LARGURA or x < 0 or y >= ALTURA or y < 0:

            pontuacoes.append(comprimento - 1)

            if modo_ia:

                if treinamento:
                    agente.aprender(
                        estado, acao, -10, None, True
                    )

                    agente.encerrar_episodio()
                    registrar_resultado_ia(comprimento - 1, treinamento_rapido)

            else:
                registrar_resultado_teste(comprimento - 1)

            game_over = True
            continue

        # Atualiza o corpo da cobra
        cabeca = [x, y]
        cobra_lista.append(cabeca)

        # Verifica se a cobra comeu.
        comeu = x == comida_x and y == comida_y

        # Se não comeu, a cauda sai da posição anterior.
        if not comeu and len(cobra_lista) > comprimento:
            del cobra_lista[0]

        # Colisão com o próprio corpo
        if cabeca in cobra_lista[:-1]:

            pontuacoes.append(comprimento - 1)

            if modo_ia:

                if treinamento:
                    agente.aprender(
                        estado, acao, -10, None, True
                    )

                    agente.encerrar_episodio()
                    registrar_resultado_ia(comprimento - 1, treinamento_rapido)

            
            else:
                registrar_resultado_teste(comprimento - 1)

            game_over = True
            continue

        # Define a recompensa.
        if comeu:

            comprimento += 1

            comida_x, comida_y = gerar_comida(cobra_lista)

            recompensa = 10

        else:
            recompensa = -0.1

        # A IA aprende com o resultado do movimento.
        if modo_ia and treinamento:

            proximo_estado = obter_estado(
                x, y, direcao, cobra_lista, comida_x, comida_y
            )

            agente.aprender(
                estado,
                acao,
                recompensa,
                proximo_estado,
                False
            )


        # Desenha o cenário somente no modo normal.
        if not treinamento_rapido:

            tela.fill(PRETO)

            pygame.draw.rect(
                tela,
                VERMELHO,
                [comida_x, comida_y, TAMANHO_BLOCO, TAMANHO_BLOCO]
            )

            desenhar_cobra(TAMANHO_BLOCO, cobra_lista)

            mostrar_pontuacao(comprimento - 1)

            if treinamento_automatico:
                escrever(
                "AUTOMATICO - ESC PARA SAIR",
                VERDE,
                17,
                180,
                40
            )

            pygame.display.update()

        # Define a velocidade de execução.
        clock.tick(
            VELOCIDADE_TREINAMENTO if treinamento_rapido else VELOCIDADE
        )

    # Encerra o programa quando a janela é fechada.
    pygame.quit()
    quit()


# Inicia o menu
menu()

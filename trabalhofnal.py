import pygame
import random
import math
import sys

# ==========================
# INICIAR
# ==========================

pygame.init()

LARGURA = 1000
ALTURA = 700

TELA = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Slenderman 2D")

CLOCK = pygame.time.Clock()
FPS = 60

#
# pngs 
#
PLAYER_IMG = pygame.image.load("player.png")
PLAYER_IMG = pygame.transform.scale(PLAYER_IMG, (50, 50))

SLENDER_1 = pygame.image.load("slender1.png")
SLENDER_1 = pygame.transform.scale(SLENDER_1, (80, 120))

SLENDER_2 = pygame.image.load("slender2.png")
SLENDER_2 = pygame.transform.scale(SLENDER_2, (80, 120))

ARVORE_IMG = pygame.image.load("arvore.png")
ARVORE_IMG = pygame.transform.scale(ARVORE_IMG, (60, 60))

CASA_IMG = pygame.image.load("casa.png")
CASA_IMG = pygame.transform.scale(CASA_IMG, (120, 100))

# ==========================
# CORES
# ==========================

PRETO = (10, 10, 10)
BRANCO = (255, 255, 255)
VERDE = (40, 120, 40)
VERMELHO = (200, 40, 40)
AZUL = (60, 120, 255)
CINZA = (60, 60, 60)
MARROM = (90, 60, 40)

# ==========================
# FONTES
# ==========================

FONTE = pygame.font.SysFont("arial", 24)
FONTE_GRANDE = pygame.font.SysFont("arial", 42, bold=True)

# ==========================
# MAPA
# ==========================

TAMANHO_MAPA = 2200

ARVORES = []

for _ in range(80):
    x = random.randint(100, TAMANHO_MAPA - 100)
    y = random.randint(100, TAMANHO_MAPA - 100)

    ARVORES.append((x, y, 30))

CASAS = []

for _ in range(5):
    x = random.randint(200, TAMANHO_MAPA - 300)
    y = random.randint(200, TAMANHO_MAPA - 300)

    CASAS.append((x, y, 120, 100))

PAGINAS = []

for _ in range(8):
    x = random.randint(150, TAMANHO_MAPA - 150)
    y = random.randint(150, TAMANHO_MAPA - 150)

    PAGINAS.append([x, y, False])

# ==========================
# PLAYER
# ==========================

player_x = TAMANHO_MAPA // 2
player_y = TAMANHO_MAPA // 2

player_vel = 3.5
player_tamanho = 24

stamina = 100

# ==========================
# SLENDERMAN
# ==========================

slender_x = random.randint(100, TAMANHO_MAPA - 100)
slender_y = random.randint(100, TAMANHO_MAPA - 100)

slender_vel = 0.9
slender_tamanho = 34

# ==========================
# ESTADOS
# ==========================

paginas_coletadas = 0

venceu = False
perdeu = False

rodando = True

# ==========================
# MENU
# ==========================

menu_ativo = True

opcoes_menu = [
    "NOVO JOGO",
    "SAIR"
]

opcao_selecionada = 0

# ==========================
# CAMERA
# ==========================

camera_x = 0
camera_y = 0
# ==========================
# FUNÇÕES
# ==========================

def desenhar_texto(texto, fonte, cor, x, y):
    render = fonte.render(texto, True, cor)
    TELA.blit(render, (x, y))


def distancia(x1, y1, x2, y2):
    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)


# ==========================
# COLISÃO ÁRVORES
# ==========================

def colisao_arvore(x, y):

    for arvore in ARVORES:

        ax, ay, raio = arvore

        if distancia(x, y, ax, ay) < raio + 12:
            return True

    return False


# ==========================
# COLISÃO CASAS
# ==========================

def colisao_casa(x, y):

    player_rect = pygame.Rect(
        x - 10,
        y - 10,
        20,
        20
    )

    for casa in CASAS:

        casa_rect = pygame.Rect(
            casa[0],
            casa[1],
            casa[2],
            casa[3]
        )

        if player_rect.colliderect(casa_rect):
            return True

    return False


# ==========================
# REINICIAR JOGO
# ==========================

def reiniciar_jogo():

    global player_x
    global player_y

    global slender_x
    global slender_y

    global paginas_coletadas
    global venceu
    global perdeu
    global stamina

    player_x = TAMANHO_MAPA // 2
    player_y = TAMANHO_MAPA // 2

    slender_x = random.randint(
        100,
        TAMANHO_MAPA - 100
    )

    slender_y = random.randint(
        100,
        TAMANHO_MAPA - 100
    )

    paginas_coletadas = 0

    stamina = 100

    venceu = False
    perdeu = False

    for pagina in PAGINAS:
        pagina[2] = False


# ==========================
# MOVIMENTO PLAYER
# ==========================

def atualizar_player():

    global player_x
    global player_y

    teclas = pygame.key.get_pressed()

    velocidade = player_vel

    if teclas[pygame.K_LSHIFT] and stamina > 0:

        velocidade = 5.5


    novo_x = player_x
    novo_y = player_y

    if teclas[pygame.K_w]:
        novo_y -= velocidade

    if teclas[pygame.K_s]:
        novo_y += velocidade

    if teclas[pygame.K_a]:
        novo_x -= velocidade

    if teclas[pygame.K_d]:
        novo_x += velocidade

    if not colisao_arvore(novo_x, player_y) and not colisao_casa(novo_x, player_y):
        player_x = novo_x

    if not colisao_arvore(player_x, novo_y) and not colisao_casa(player_x, novo_y):
        player_y = novo_y

    player_x = max(0, min(TAMANHO_MAPA, player_x))
    player_y = max(0, min(TAMANHO_MAPA, player_y))


# ==========================
# COLETAR PÁGINAS
# ==========================

def atualizar_paginas():

    global paginas_coletadas

    for pagina in PAGINAS:

        if not pagina[2]:

            if distancia(
                player_x,
                player_y,
                pagina[0],
                pagina[1]
            ) < 30:

                pagina[2] = True
                paginas_coletadas += 1


# ==========================
# MOVIMENTO SLENDER
# ==========================

def atualizar_slender():

    global slender_x
    global slender_y
    global slender_vel
    global perdeu

    dx = player_x - slender_x
    dy = player_y - slender_y

    dist = math.sqrt(dx**2 + dy**2)

    slender_vel = 1.0 + (paginas_coletadas * 0.25)

    if dist != 0:

        slender_x += (dx / dist) * slender_vel
        slender_y += (dy / dist) * slender_vel

    if random.randint(1, 900) == 1:

        slender_x = player_x + random.randint(-300, 300)
        slender_y = player_y + random.randint(-300, 300)

    if distancia(
        player_x,
        player_y,
        slender_x,
        slender_y
    ) < 50:

        perdeu = True


# ==========================
# VERIFICAR VITÓRIA
# ==========================

def verificar_vitoria():

    global venceu

    if paginas_coletadas >= len(PAGINAS):
        venceu = True
        # ==========================
# LOOP PRINCIPAL
# ==========================

while rodando:

    CLOCK.tick(FPS)

    # ==========================
    # MENU
    # ==========================


    while menu_ativo:

        CLOCK.tick(FPS)

        for evento in pygame.event.get():

            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if evento.type == pygame.KEYDOWN:

                if evento.key == pygame.K_UP:
                    opcao_selecionada = (opcao_selecionada - 1) % len(opcoes_menu)

                if evento.key == pygame.K_DOWN:
                    opcao_selecionada = (opcao_selecionada + 1) % len(opcoes_menu)

                if evento.key == pygame.K_RETURN:

                    if opcao_selecionada == 0:
                        reiniciar_jogo()
                        menu_ativo = False

                    elif opcao_selecionada == 1:
                        pygame.quit()
                        sys.exit()

        TELA.fill(PRETO)

        desenhar_texto(
            "SLENDERMAN 2D",
            FONTE_GRANDE,
            BRANCO,
            320,
            120
        )

        desenhar_texto(
            "Use ↑ ↓ e ENTER",
            FONTE,
            CINZA,
            395,
            180
        )

        for i, opcao in enumerate(opcoes_menu):

            cor = BRANCO

            if i == opcao_selecionada:
                cor = VERMELHO

            desenhar_texto(
                opcao,
                FONTE_GRANDE,
                cor,
                390,
                280 + (i * 80)
            )

        pygame.display.update()

    # ==========================
    # EVENTOS
    # ==========================

    for evento in pygame.event.get():

        if evento.type == pygame.QUIT:
            rodando = False

        if evento.type == pygame.KEYDOWN:

            if (venceu or perdeu) and evento.key == pygame.K_RETURN:

                menu_ativo = True

    # ==========================
    # CÂMERA
    # ==========================

    camera_x = player_x - LARGURA // 2
    camera_y = player_y - ALTURA // 2

    # ==========================
    # ATUALIZAÇÕES
    # ==========================

    if not venceu and not perdeu:

        atualizar_player()
        atualizar_paginas()
        atualizar_slender()
        verificar_vitoria()

    # ==========================
    # FUNDO
    # ==========================

    TELA.fill(VERDE)

    pygame.draw.rect(
        TELA,
        (40, 120, 40),
        (
            -camera_x,
            -camera_y,
            TAMANHO_MAPA,
            TAMANHO_MAPA
        )
    )

    # ==========================
    # CASAS
    # ==========================

    for casa in CASAS:

        pygame.draw.rect(
            TELA,
            MARROM,
            (
                casa[0] - camera_x,
                casa[1] - camera_y,
                casa[2],
                casa[3]
            )
        )

    # ==========================
    # ÁRVORES
    # ==========================

    for arvore in ARVORES:

        (
            (
                int(arvore[0] - camera_x),
                int(arvore[1] - camera_y)
            ),
            arvore[2]
        )

    # ==========================
    # PÁGINAS
    # ==========================

    for pagina in PAGINAS:

        if not pagina[2]:

            pygame.draw.rect(
                TELA,
                BRANCO,
                (
                    pagina[0] - camera_x - 8,
                    pagina[1] - camera_y - 8,
                    16,
                    16
                )
            )

    # ==========================
    # SLENDERMAN
    # ==========================

        (
        (
            slender_x - camera_x - 15,
            slender_y - camera_y - 25,
            30,
            50
        )
    )

    # ==========================
    # PLAYER
    # ==========================

    TELA.blit(
        PLAYER_IMG,
        (
            LARGURA // 2 - player_tamanho // 2,
            ALTURA // 2 - player_tamanho // 2,
            player_tamanho,
            player_tamanho
        )
    )

    # ==========================
    # NÉVOA LEVE
    # ==========================

    nevoa = pygame.Surface(
        (LARGURA, ALTURA),
        pygame.SRCALPHA
    )

    for _ in range(100):

        x = random.randint(0, LARGURA)
        y = random.randint(0, ALTURA)

        pygame.draw.circle(
            nevoa,
            (180, 180, 180, 8),
            (x, y),
            random.randint(30, 80)
        )

    TELA.blit(nevoa, (0, 0))

    # ==========================
    # ESCURECIMENTO
    # ==========================

    overlay = pygame.Surface(
        (LARGURA, ALTURA)
    )

    overlay.set_alpha(
        30 + paginas_coletadas * 8
    )

    overlay.fill((0, 0, 0))

    TELA.blit(
        overlay,
        (0, 0)
    )

    # ==========================
    # HUD
    # ==========================

    desenhar_texto(
        f"Paginas: {paginas_coletadas}/8",
        FONTE,
        BRANCO,
        15,
        15
    )

    pygame.draw.rect(
        TELA,
        CINZA,
        (15, 50, 220, 20)
    )

    pygame.draw.rect(
        TELA,
        AZUL,
        (15, 50, stamina * 2.2, 20)
    )

    pygame.draw.rect(
        TELA,
        CINZA,
        (
            15,
            ALTURA - 135,
            310,
            110
        ),
        border_radius=12
    )

    desenhar_texto(
        "WASD = MOVER",
        FONTE,
        BRANCO,
        25,
        ALTURA - 110
    )

    desenhar_texto(
        "SHIFT = CORRER",
        FONTE,
        BRANCO,
        25,
        ALTURA - 80
    )

    desenhar_texto(
        "COLETE AS PAGINAS",
        FONTE,
        BRANCO,
        25,
        ALTURA - 50
    )

    # ==========================
    # VITÓRIA
    # ==========================

    if venceu:

        desenhar_texto(
            "VOCE ESCAPOU!",
            FONTE_GRANDE,
            BRANCO,
            350,
            300
        )

        desenhar_texto(
            "ENTER = MENU",
            FONTE,
            BRANCO,
            420,
            360
        )

    # ==========================
    # DERROTA
    # ==========================

    if perdeu:

        desenhar_texto(
            "O SLENDERMAN TE PEGOU",
            FONTE_GRANDE,
            VERMELHO,
            220,
            300
        )

        desenhar_texto(
            "ENTER = MENU",
            FONTE,
            BRANCO,
            420,
            360
        )

    pygame.display.update()

pygame.quit()
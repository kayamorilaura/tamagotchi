from pathlib import Path

# CAMINHOS DO PROJETO
BASE_DIR = Path(__file__).resolve().parent.parent #caminho absoluto da raiz do projeto
SPRITES_DIR = BASE_DIR / "art" / "sprites" / "mametchi" #caminhos para as sprites

# CONFIGURAÇÕES DA JANELA
WINDOW_NAME = "Tamagotchi"
CAMERA_INDEX = 0

# CONFIGURAÇÕES VISUAIS
ALTURA_DESEJADA = 200
# CONFIGURAÇÕES DO MOVIMENTO
VELOCIDADE = 80          # Pixels por segundo
SWITCH_INTERVAL = 0.35   # Intervalo entre os passos
DURACAO_VIRAGEM = 0.5    # Duração da pose lateral


# COMPORTAMENTO COM O UTILIZADOR
SEGUIR_UTILIZADOR = True
DISTANCIA_TOLERANCIA = 40  # Distância para parar
DISTANCIA_RETORNO = 60     # Distância para voltar a seguir
DURACAO_FELICIDADE = 1.2   # Segundos de felicidade
TEMPO_PERDER_ROSTO = 0.8   # Tolerância a falhas de deteção
INTERVALO_PISCAR = 4.0    
DURACAO_PISCAR = 0.2      


# SPRITES DO MAMETCHI
FRAME_NAMES = [
    "mametchi_01.png",
    "mametchi_02.png"
]

SPRITE_ESQUERDA = "mametchi_03.png"
SPRITE_DIREITA = "mametchi_04.png"

SPRITE_IDLE = "mametchi_05.png"
SPRITE_FELIZ = "mametchi_08.png"


# ==========================================
# CONFIGURAÇÕES DO MENU
# ==========================================

#Constrói o caminho da pasta que contém os recursos processados do menu
MENU_DIR = BASE_DIR / "art" / "sprites" / "menu_processado"

# Altura da barra inferior
MENU_HEIGHT = 156

# Margem interna dos botões
MENU_PADDING = 4

# Tamanho máximo dos ícones
MENU_ICON_SIZE = 58

# Cores em formato BGR (OpenCV)
MENU_BACKGROUND = (102, 150, 141)
MENU_BUTTON_COLOR = (140, 180, 170)
MENU_SELECTED_COLOR = (90, 143, 125)
MENU_BORDER_COLOR = (29, 49, 37)

# Associar cada opção à respetiva imagem
MENU_ICONS = {
    "FEED": "Ícone pixelado de garfo e faca-3.png",
    "CLEAN": "Pato de borracha em pixel art.png",
    "PLAY": "Ícone Pixelado de Beisebol e Taco.png"
}

# ==========================================
# CONFIGURAÇÕES DAS NECESSIDADES
# ==========================================

# !!! ALTERAR PARA TRUE DURANTE A APRESENTAÇÃO FINAL!!!
MODO_DEMONSTRACAO = True

# Duração padrão configurável pelo utilizador
DURACAO_NECESSIDADES_HORAS = 14

# Duração acelerada para apresentar ao professor
DURACAO_DEMONSTRACAO_SEGUNDOS = 60

# Velocidade relativa de diminuição
TAXA_SACIEDADE = 1.0
TAXA_HIGIENE = 0.7
TAXA_FELICIDADE = 0.5

# CLEAN: cada par indica a higiene de aparecimento e a posição no chão.
DURACAO_ONDA = 1.4  # Segundos para atravessar o ecrã
RAIO_FUGA = 180  # Distância ao centro do Mametchi em píxeis
VELOCIDADE_FUGA = 2 * VELOCIDADE
GRAVIDADE_COCO = 1600  # Píxeis por segundo ao quadrado
COCOS = ((70, 0.15), (40, 0.85), (20, 0.50))
HIGIENE_TRISTE = 40

# ==========================================
# CONFIGURAÇÃO MODO FEEDING
# ==========================================

SPRITE_HUNGRY = "mametchi_06.png"    # Muda para animação de boca aberta
SPRITE_THANK_YOU = "mametchi_09.png"
DISTANCIA_ABRIR_BOCA = 100           # Distància para parar e abrir a boca 
DISTANCIA_COMER = 30                
DURACAO_THANK_YOU = 2.0
TAMANHO_COMIDA = 40                  # Largura e altura do sprite em pixels
DURACAO_MASTIGACAO = 1.5             # Segundos a mastigar
INTERVALO_MASTIGACAO = 0.15          # Tempo entre imagens
TOLERANCIA_PINCA = 0.35              # Tolerância a falhas de deteção, em segundos
COMIDA_X_MIN = 0.15 
COMIDA_X_MAX = 0.85
COMIDA_Y_MIN = 0.20
COMIDA_Y_MAX = 0.55
# ==========================================
# CONFIGURAÇÕES DOS LOGS
# ==========================================

INTERVALO_LOG_NECESSIDADES = 5

# ==========================================
# DETEÇÃO DAS MÃOS
# ==========================================
#Constrói o caminho da pasta que contém os modelos de deteção.
MODELS_DIR = BASE_DIR / "models"

#Indica o ficheiro específico do modelo MediaPipe usado para detetar e identificar pontos das mãos.
HAND_MODEL_PATH = MODELS_DIR / "hand_landmarker.task"
HAND_DETECTION_CONFIDENCE = 0.6
HAND_TRACKING_CONFIDENCE = 0.6

DEBUG_HAND = True
MAX_HANDS = 1
MARGEM = 20
# Mostrar o retângulo da deteção facial
DEBUG_FACE = False

# ==========================================
# VALIDAÇÃO TEMPORAL DOS GESTOS
# ==========================================

#Um gesto só será considerado válido depois de permanecer estável durante 5 frames consecutivos.
GESTURE_STABLE_FRAMES = 5

# CLEAN: deslocamentos em frações da largura (x) e da altura (y).
DEBUG_SWIPE = True
SWIPE_DESLOCAMENTO_MIN = 0.22
SWIPE_VARIACAO_VERTICAL_MAX = 0.15
SWIPE_PASSO_MAX = 0.18       # Salto horizontal máximo entre duas deteções
SWIPE_DIRECIONALIDADE_MIN = 0.80
SWIPE_AMOSTRAS_MIN = 4
SWIPE_DURACAO_MIN = 0.12    # Tempos em segundos
SWIPE_DURACAO_MAX = 0.85
SWIPE_INTERVALO_MAX = 0.22
SWIPE_PAUSA = 0.25
SWIPE_TOLERANCIA_REPOUSO = 0.04

# DETEÇÃO FACIAL - MediaPipe Tasks
FACE_MODEL_PATH = MODELS_DIR / "blaze_face_short_range.tflite"
FACE_DETECTION_CONFIDENCE = 0.6

# Tempo de permanência do indicador sobre uma opção
MENU_HOLD_SECONDS = 1.0
MENU_GRACE_SECONDS = 0.3

#==========================================
# POSIÇÃO - PARA O MODO PLAY
#==========================================

POSE_MODEL_PATH = MODELS_DIR / "pose_landmarker.task"
MAX_POSES = 1

POSE_DETECTION_CONFIDENCE = 0.5
POSE_PRESENCE_CONFIDENCE = 0.5   #CONFORME VALORES DA DOCUMENTAÇÃO
POSE_TRACKING_CONFIDENCE = 0.5

DEBUG_POSE = False

# PLAY: tempos em segundos e distâncias em frações da largura da imagem.
PLAY_INTERVALO = 0.30
PLAY_VELOCIDADE = 240
PLAY_PASSO = 35
PLAY_SALTO = 12
PLAY_AVANCO = 55
PLAY_ALTERNANCIAS = 7
PLAY_TEMPO_CENTRO = 1.0
PLAY_TEMPO_ESCOLHA = 0.25
PLAY_ZONA_CENTRAL = 0.10
PLAY_RECOMPENSAS = (0, 5, 10, 25)

# ==========================================
# VISOR LCD - cores BGR
# ==========================================
LCD_LIGHT = (190, 210, 195)
LCD_DARK = (40, 60, 40)

LCD_STRENGTH = 0.15
LCD_MENU_ALPHA = 0.15
LCD_WAVES = True

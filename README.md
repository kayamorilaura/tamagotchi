# Tamagotchi — Computação Visual

Projeto individual de RA/IHC. Mametchi sobre a webcam, com estética LCD verde inspirada no brinquedo retro.

## Checkpoint 1 (M1)

- Caminhada autónoma e seguimento horizontal do rosto.
- Deteção das mãos via MediaPipe Tasks, com classificação geométrica e confirmação de cinco fotogramas.
- Punho fechado abre o menu; mão aberta fecha. Indicador mantido num botão durante quatro segundos seleciona o modo, fecha o menu e mostra o modo escolhido. Feed, Clean e Play ainda não executam as ações completas.
- MediaPipe Face Detector com BlazeFace, com alternativa Haar Cascade se faltar o modelo.

- Visor verde translúcido com ondas, moldura e indicadores de necessidades. Menu com três zonas largas, feedback de progresso e tolerância a perdas breves do indicador. A deteção continua a utilizar a webcam original.

## Executar (PowerShell, a partir da raiz)

Usar o ambiente virtual existente, Python 3.12.12 e as dependências já utilizadas no M1. Para uma instalação nova:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install mediapipe==1.2.3 opencv-contrib-python numpy pillow
New-Item -ItemType Directory -Force models
Invoke-WebRequest -Uri "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task" -OutFile models/hand_landmarker.task
Invoke-WebRequest -Uri "https://storage.googleapis.com/mediapipe-models/face_detector/blaze_face_short_range/float16/1/blaze_face_short_range.tflite" -OutFile models/blaze_face_short_range.tflite
python src/main.py
```

Não é necessário reinstalar as bibliotecas se o ambiente já funciona. Os modelos são obtidos separadamente, não devem integrar o arquivo de entrega. Q termina a aplicação; M e 1/2/3 são atalhos de teste. DEBUG_FACE e DEBUG_HAND em src/config.py permitem visualizar as deteções. MODO_DEMONSTRACAO acelera as necessidades.

## Referências

- https://developers.google.com/edge/mediapipe/solutions/vision/face_detector
- https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker

## Declaração de utilização de IA

Foi utilizado ChatGPT como apoio à aprendizagem, compreensão dos algoritmos, desenvolvimento e depuração. Nesta revisão, a IA gerou alterações em src/main.py (validação temporal e seleção), src/config.py (parâmetros), src/interface/menu.py (temporizador e interface), src/vision/face_detection.py (integração da API Tasks) e README.md. A estudante deverá rever, testar e explicar estas alterações e completar a declaração relativa às etapas anteriores, conforme as regras da UC. A revisão não foi testada numa webcam pela IA.

Na revisão visual, o ChatGPT também gerou alterações em renderer.py (filtro LCD, composição e HUD), menu.py (zonas e transparência), config.py e main.py. As alterações visuais precisam de validação local. O tempo de seleção mantém-se em quatro segundos de progresso; pequenas falhas podem prolongar a seleção.

Na refatoração seguinte, o ChatGPT apoiou a reorganização de src/main.py, src/vision/gestures.py, src/pet/feeding.py, src/pet/animation.py, src/pet/pet.py e src/interface/scene.py. O objetivo foi separar responsabilidades e reduzir duplicações, mantendo o comportamento da alimentação e a estrutura de pastas. A validação com webcam e a revisão do código ficam a cargo da estudante.

## Alimentação — melhoria visual

Feed apresenta aleatoriamente morango, onigiri ou bolacha, desenhados por matrizes RGBA de 8 × 8 pixels e ampliados por vizinho mais próximo. A comida nasce em coordenadas relativas à resolução. Ao tocar na boca, a saciedade aumenta uma vez, o Mametchi mastiga durante 1,5 s e agradece durante 2 s, sem bloquear a webcam. A mastigação reutiliza dois sprites existentes.

Nesta etapa, ChatGPT apoiou a implementação em src/pet/feeding.py, src/pet/pet.py, src/pet/animation.py, src/config.py e src/main.py, incluindo as matrizes de pixel art. A aparência e a interação devem ser validadas localmente.

## PLAY

Seleciona PLAY e mantém o nariz e os ombros visíveis ao centro durante um segundo. Depois do 1, 2, 3, desloca a cabeça e o tronco para um lado da imagem. A seta mais grossa indica o lado detetado. Mantém a posição até à revelação. Se a escolha ainda não estiver estável após 2,1 segundos, o jogo espera.

Volta ao centro entre rondas. Vence quem chegar primeiro aos três pontos. O resultado aparece durante três segundos. Para repetir, seleciona PLAY novamente. O punho fechado cancela a partida sem atribuir bónus.

O detetor usa `models/pose_landmarker.task`. Os tempos, a zona central e os bónus estão em `src/config.py`.

Para instalar o modelo, descarrega o [Pose Landmarker Lite](https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task) e guarda-o como `models/pose_landmarker.task`.

Nesta etapa, o ChatGPT gerou código para a deteção da pose, classificação da direção, lógica de rondas, animações, interface, integração no ciclo principal e testes do PLAY. Também apoiou a elaboração do diário de ideias.

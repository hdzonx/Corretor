import cv2
import numpy as np

# -------------------------------
# CONFIGURAÇÕES
# -------------------------------
NUM_QUESTOES = 20
ALTERNATIVAS = 5
LIMIAR_MARCACAO = 300  # ajuste conforme necessário

# exemplo de gabarito
GABARITO = [0, 1, 2, 1, 0, 0, 1, 2, 3, 4,
            1, 2, 0, 3, 4, 1, 2, 0, 3, 4]

# -------------------------------
# FUNÇÕES
# -------------------------------

def ordenar_pontos(pts):
    pts = pts.reshape(4, 2)
    soma = pts.sum(axis=1)
    diff = np.diff(pts, axis=1)

    ret = np.zeros((4, 2), dtype="float32")
    ret[0] = pts[np.argmin(soma)]  # topo-esquerdo
    ret[2] = pts[np.argmax(soma)]  # baixo-direito
    ret[1] = pts[np.argmin(diff)]  # topo-direito
    ret[3] = pts[np.argmax(diff)]  # baixo-esquerdo
    return ret

def transformar_perspectiva(img, pts, largura=1000, altura=1400):
    rect = ordenar_pontos(pts)
    dst = np.array([
        [0, 0],
        [largura-1, 0],
        [largura-1, altura-1],
        [0, altura-1]
    ], dtype="float32")
    M = cv2.getPerspectiveTransform(rect, dst)
    warp = cv2.warpPerspective(img, M, (largura, altura))
    return warp

def detectar_marcadores(img):
    """
    Detecta os 4 quadrados pretos nos cantos da prova.
    Retorna um array de 4 pontos.
    """
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray, 50, 255, cv2.THRESH_BINARY_INV)
    
    contornos, _ = cv2.findContours(thresh, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    
    quadrados = []
    for c in contornos:
        area = cv2.contourArea(c)
        if area < 500:  # descarta ruídos
            continue
        peri = cv2.arcLength(c, True)
        aprox = cv2.approxPolyDP(c, 0.02 * peri, True)
        if len(aprox) == 4:
            quadrados.append(aprox)
    
    if len(quadrados) < 4:
        print("❌ Não foram encontrados 4 marcadores!")
        return None
    
    # selecionar os 4 maiores
    quadrados = sorted(quadrados, key=cv2.contourArea, reverse=True)[:4]
    pontos = np.array([q.reshape(4, 2).mean(axis=0) for q in quadrados], dtype="float32")
    return pontos

def ordenar_contornos(contornos, cols):
    contornos = sorted(contornos, key=lambda c: cv2.boundingRect(c)[1])
    linhas = []
    for i in range(0, len(contornos), cols):
        linha = contornos[i:i+cols]
        linha = sorted(linha, key=lambda c: cv2.boundingRect(c)[0])
        linhas.append(linha)
    return linhas

# -------------------------------
# CARREGAR IMAGEM
# -------------------------------
img = cv2.imread("prova.png")
if img is None:
    print("Erro ao carregar imagem!")
    exit()

orig = img.copy()
h, w = img.shape[:2]
print("Imagem original:", img.shape)

# -------------------------------
# DETECTAR MARCADORES
# -------------------------------
marcadores = detectar_marcadores(img)
if marcadores is None:
    exit()

# DEBUG: mostrar marcadores
debug_markers = img.copy()
for p in marcadores:
    cv2.circle(debug_markers, tuple(p.astype(int)), 10, (0,0,255), -1)
cv2.imshow("Marcadores detectados", debug_markers)

# -------------------------------
# PERSPECTIVA
# -------------------------------
warp = transformar_perspectiva(orig, marcadores)
warp_gray = cv2.cvtColor(warp, cv2.COLOR_BGR2GRAY)
cv2.imshow("Warp", warp)

# -------------------------------
# THRESHOLD (ADAPTATIVO + LIMPEZA)
# -------------------------------
thresh = cv2.adaptiveThreshold(
    warp_gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
    cv2.THRESH_BINARY_INV, 11, 2
)
kernel = np.ones((3,3), np.uint8)
thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
thresh = cv2.medianBlur(thresh, 5)
cv2.imshow("Threshold", thresh)

# -------------------------------
# DETECTAR BOLHAS
# -------------------------------
contornos, _ = cv2.findContours(thresh, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
bolhas = []

for c in contornos:
    area = cv2.contourArea(c)
    if area < 100 or area > 8000:
        continue
    x, y, w, h = cv2.boundingRect(c)
    ratio = w / float(h)
    perimetro = cv2.arcLength(c, True)
    if perimetro == 0:
        continue
    circularidade = 4*np.pi*(area/(perimetro*perimetro))
    if 0.6 < ratio < 1.4 and circularidade > 0.5:
        bolhas.append(c)

print("Bolhas detectadas:", len(bolhas))
if len(bolhas) == 0:
    print("❌ Nenhuma bolha detectada!")
    cv2.waitKey(0)
    exit()

# DEBUG: mostrar bolhas
debug_bolhas = warp.copy()
cv2.drawContours(debug_bolhas, bolhas, -1, (255,0,0), 2)
cv2.imshow("Bolhas detectadas", debug_bolhas)

# -------------------------------
# ORDENAR BOLHAS
# -------------------------------
linhas = ordenar_contornos(bolhas, ALTERNATIVAS)

# -------------------------------
# DETECTAR RESPOSTAS
# -------------------------------
respostas = []
for i, linha in enumerate(linhas):
    pixels = []
    for c in linha:
        mask = np.zeros(thresh.shape, dtype="uint8")
        cv2.drawContours(mask, [c], -1, 255, -1)
        total = cv2.countNonZero(cv2.bitwise_and(thresh, thresh, mask=mask))
        pixels.append(total)
    max_val = max(pixels)
    marcada = np.argmax(pixels)
    if max_val < LIMIAR_MARCACAO:
        respostas.append(None)
    else:
        respostas.append(marcada)

print("Respostas detectadas:", respostas)

# -------------------------------
# CORREÇÃO
# -------------------------------
acertos = 0
for i, r in enumerate(respostas):
    if r is not None and r == GABARITO[i]:
        acertos += 1

print("Acertos:", acertos, "/", NUM_QUESTOES)

cv2.waitKey(0)
cv2.destroyAllWindows()
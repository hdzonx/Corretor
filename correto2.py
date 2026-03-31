import cv2
import numpy as np

# -------------------------------
# CONFIGURAÇÕES
# -------------------------------
NUM_QUESTOES = 20
ALTERNATIVAS = 5
LIMIAR_MARCACAO = 150  # pixels mínimos para considerar marcada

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

def warp_perspectiva(img, pts, largura=1000, altura=1400):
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
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray, 50, 255, cv2.THRESH_BINARY_INV)
    contornos, _ = cv2.findContours(thresh, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    
    quadrados = []
    for c in contornos:
        area = cv2.contourArea(c)
        if area < 500:  # descarta ruídos
            continue
        peri = cv2.arcLength(c, True)
        aprox = cv2.approxPolyDP(c, 0.02*peri, True)
        if len(aprox) == 4:
            quadrados.append(aprox)
    
    if len(quadrados) < 4:
        print("❌ Não foram encontrados 4 marcadores!")
        return None
    
    quadrados = sorted(quadrados, key=cv2.contourArea, reverse=True)[:4]
    pontos = np.array([q.reshape(4,2).mean(axis=0) for q in quadrados], dtype="float32")
    return pontos

# -------------------------------
# CARREGAR IMAGEM
# -------------------------------
img = cv2.imread("prova.png")
if img is None:
    print("Erro ao carregar imagem!")
    exit()

orig = img.copy()

# -------------------------------
# DETECTAR MARCADORES
# -------------------------------
marcadores = detectar_marcadores(img)
if marcadores is None:
    exit()

# DEBUG marcadores
debug_markers = img.copy()
for p in marcadores:
    cv2.circle(debug_markers, tuple(p.astype(int)), 10, (0,0,255), -1)
cv2.imshow("Marcadores detectados", debug_markers)

# -------------------------------
# WARP
# -------------------------------
warp = warp_perspectiva(orig, marcadores)
warp_gray = cv2.cvtColor(warp, cv2.COLOR_BGR2GRAY)
cv2.imshow("Warp", warp)

# -------------------------------
# THRESHOLD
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
# GRID FIXO (20x5)
# -------------------------------
altura_total, largura_total = warp_gray.shape
step_y = altura_total / NUM_QUESTOES
step_x = largura_total / ALTERNATIVAS

respostas = []

debug_grid = warp.copy()

for i in range(NUM_QUESTOES):
    linha_pixels = []
    for j in range(ALTERNATIVAS):
        x = int(j * step_x)
        y = int(i * step_y)
        w = int(step_x)
        h = int(step_y)
        # máscara da célula
        mask = np.zeros(thresh.shape, dtype="uint8")
        mask[y:y+h, x:x+w] = 255
        total = cv2.countNonZero(cv2.bitwise_and(thresh, thresh, mask=mask))
        linha_pixels.append(total)
        # debug visual
        if total > LIMIAR_MARCACAO:
            cv2.rectangle(debug_grid, (x,y), (x+w, y+h), (0,255,0), 2)
    # detectar alternativa marcada
    max_val = max(linha_pixels)
    if max_val < LIMIAR_MARCACAO:
        respostas.append(None)
    else:
        respostas.append(np.argmax(linha_pixels))

cv2.imshow("Respostas detectadas", debug_grid)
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
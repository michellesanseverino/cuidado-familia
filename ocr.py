import cv2
import pytesseract
from PIL import Image

# No Windows, se o Tesseract não estiver no PATH, especifique o caminho do executável:
# pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def extract_text_from_image(image_path: str, lang: str = "por") -> str:
    """
    Carrega uma imagem de laudo ou receita, aplica pré-processamento 
    com OpenCV e extrai o texto utilizando Tesseract OCR.
    """
    try:
        # 1. Carrega a imagem
        image = cv2.imread(image_path)

        # 2. Converte para escala de cinza para melhorar a precisão do OCR
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # 3. Aplica limiarização (thresholding) para destacar o texto do fundo
        _, threshold_img = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)

        # 4. Executa o OCR na imagem processada
        extracted_text = pytesseract.image_to_string(threshold_img, lang=lang)

        return extracted_text.strip()

    except Exception as e:
        print(f"Erro ao processar imagem via OCR: {e}")
        return ""


if __name__ == "__main__":
    # Teste rápido do script
    sample_text = extract_text_from_image("exame_exemplo.png")
    print("Texto Extraído:\n", sample_text)
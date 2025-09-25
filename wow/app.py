from flask import Flask, request, render_template
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import os

app = Flask(__name__)

# Diccionario con precios de referencia de cada item (puedes ampliarlo)
price_reference = {
    "Esencia mágica inferior": 100
}

@app.route("/", methods=["GET", "POST"])
def index():
    price = None
    recommendation = None
    item_name = None

    if request.method == "POST":
        item_name = request.form.get("item")

        # Configuración de Chrome headless para servidores Linux
        options = Options()
        options.headless = True
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")

        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

        url = f"https://undermine.exchange/#eu-uldum/search/{item_name.replace(' ', '%20')}"
        driver.get(url)

        try:
            wait = WebDriverWait(driver, 20)
            price_element = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".market-price"))
            )
            price_text = price_element.text
            price = float(price_text.replace(",", "").replace("g", ""))

            ref_price = price_reference.get(item_name, None)
            if ref_price:
                if price < ref_price * 0.9:
                    recommendation = "Conviene COMPRAR"
                elif price > ref_price * 1.1:
                    recommendation = "Conviene VENDER"
                else:
                    recommendation = "Mejor ESPERAR"
            else:
                recommendation = "No hay referencia para este item"

        except Exception as e:
            price = "No se pudo obtener el precio."
            recommendation = str(e)
        finally:
            driver.quit()

    return render_template("index.html", price=price, item_name=item_name, recommendation=recommendation)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)

from flask import Flask, render_template, jsonify, request
import requests
from datetime import datetime

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/movimientos")
def api_movimientos():
    crypto = request.args.get('crypto', 'bitcoin')
    currency = request.args.get('currency', 'usd')
    days = request.args.get('days', '30')  # Permite ver más días
    url = f"https://api.coingecko.com/api/v3/coins/{crypto}/market_chart?vs_currency={currency}&days={days}"
    try:
        response = requests.get(url, timeout=10)
        data = response.json()
        movimientos = []
        # CoinGecko devuelve 'prices': [[timestamp, price], ...]
        for item in data.get('prices', []):
            timestamp, precio = item
            # CoinGecko da timestamp en ms
            movimientos.append({
                "hora": timestamp,
                "precio": precio
            })
        return jsonify({"success": True, "movimientos": movimientos})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route("/api/precio_fecha")
def api_precio_fecha():
    fecha_str = request.args.get('fecha')
    crypto = request.args.get('crypto', 'bitcoin')
    currency = request.args.get('currency', 'usd')
    days = request.args.get('days', '365')  # Buscar hasta 1 año
    if not fecha_str:
        return jsonify({"success": False, "error": "No se proporcionó la fecha."})
    try:
        url = f"https://api.coingecko.com/api/v3/coins/{crypto}/market_chart?vs_currency={currency}&days={days}"
        response = requests.get(url, timeout=10)
        data = response.json()
        precios = data.get('prices', [])
        fecha_obj = datetime.strptime(fecha_str, "%Y-%m-%d")
        precio_encontrado = None
        for timestamp, precio in precios:
            fecha_item = datetime.utcfromtimestamp(timestamp / 1000).date()
            if fecha_item == fecha_obj.date():
                precio_encontrado = precio
                break
        if precio_encontrado:
            return jsonify({"success": True, "fecha": fecha_str, "precio": precio_encontrado})
        else:
            return jsonify({"success": False, "error": "No hay datos para esa fecha."})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route("/api/comparar_fechas")
def api_comparar_fechas():
    fecha1 = request.args.get('fecha1')
    fecha2 = request.args.get('fecha2')
    crypto = request.args.get('crypto', 'bitcoin')
    currency = request.args.get('currency', 'usd')
    days = request.args.get('days', '365')
    if not fecha1 or not fecha2:
        return jsonify({"success": False, "error": "Faltan fechas para comparar."})
    try:
        url = f"https://api.coingecko.com/api/v3/coins/{crypto}/market_chart?vs_currency={currency}&days={days}"
        response = requests.get(url, timeout=10)
        data = response.json()
        precios = data.get('prices', [])
        fecha_obj1 = datetime.strptime(fecha1, "%Y-%m-%d")
        fecha_obj2 = datetime.strptime(fecha2, "%Y-%m-%d")
        precio1 = precio2 = None
        for timestamp, precio in precios:
            fecha_item = datetime.utcfromtimestamp(timestamp / 1000).date()
            if fecha_item == fecha_obj1.date():
                precio1 = precio
            if fecha_item == fecha_obj2.date():
                precio2 = precio
        if precio1 is not None and precio2 is not None:
            diferencia = precio2 - precio1
            return jsonify({"success": True, "fecha1": fecha1, "precio1": precio1, "fecha2": fecha2, "precio2": precio2, "diferencia": diferencia})
        else:
            return jsonify({"success": False, "error": "No hay datos para una o ambas fechas."})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route("/api/forex")
def api_forex():
    base = request.args.get('base', 'USD').upper()
    target = request.args.get('target', 'EUR').upper()
    date = request.args.get('date')  # formato YYYY-MM-DD
    try:
        if date:
            url = f"https://api.frankfurter.app/{date}?from={base}&to={target}"
        else:
            url = f"https://api.frankfurter.app/latest?from={base}&to={target}"
        response = requests.get(url, timeout=10)
        data = response.json()
        # Frankfurter API devuelve 'rates' como dict, pero si la moneda no existe, puede no estar
        rate = None
        if 'rates' in data and target in data['rates']:
            rate = data['rates'][target]
        if rate is not None:
            return jsonify({"success": True, "base": base, "target": target, "date": data.get('date', ''), "rate": rate})
        else:
            return jsonify({"success": False, "error": "No hay datos para ese par de divisas o la moneda no está soportada."})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route("/api/comparar_forex")
def api_comparar_forex():
    base = request.args.get('base', 'USD').upper()
    target = request.args.get('target', 'EUR').upper()
    fecha1 = request.args.get('fecha1')
    fecha2 = request.args.get('fecha2')
    if not fecha1 or not fecha2:
        return jsonify({"success": False, "error": "Faltan fechas para comparar."})
    try:
        url1 = f"https://api.frankfurter.app/{fecha1}?from={base}&to={target}"
        url2 = f"https://api.frankfurter.app/{fecha2}?from={base}&to={target}"
        resp1 = requests.get(url1, timeout=10).json()
        resp2 = requests.get(url2, timeout=10).json()
        rate1 = resp1.get('rates', {}).get(target)
        rate2 = resp2.get('rates', {}).get(target)
        if rate1 is not None and rate2 is not None:
            diferencia = rate2 - rate1
            tendencia = 'subió' if diferencia > 0 else 'bajó' if diferencia < 0 else 'se mantuvo igual'
            return jsonify({
                "success": True,
                "base": base,
                "target": target,
                "fecha1": fecha1,
                "rate1": rate1,
                "fecha2": fecha2,
                "rate2": rate2,
                "diferencia": diferencia,
                "tendencia": tendencia
            })
        else:
            return jsonify({"success": False, "error": "No hay datos para una o ambas fechas."})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

if __name__ == "__main__":
    app.run(debug=True)


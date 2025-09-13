
import gradio as gr
import sqlite3
from PIL import Image
import numpy as np
import colorsys
import io

def analyze(image, x, y, w, h, typ, rodzaj):
    image = image.convert('RGB')
    box = (x, y, x + w, y + h)
    cropped = image.crop(box)
    np_image = np.array(cropped)
    avg_rgb = np_image.mean(axis=(0, 1)).astype(int)
    r, g, b = avg_rgb / 255.0
    h_val, l_val, s_val = colorsys.rgb_to_hls(r, g, b)
    hsl = (round(h_val * 360), round(s_val * 100), round(l_val * 100))

    conn = sqlite3.connect("proby_kolorystyczne_rozszerzone.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM osoby WHERE typ = ?", (typ,))
    result = cursor.fetchone()
    if result:
        osoba_id = result[0]
    else:
        cursor.execute("INSERT INTO osoby (typ) VALUES (?)", (typ,))
        osoba_id = cursor.lastrowid
    cursor.execute("INSERT INTO probki (osoba_id, rodzaj, rgb, sciezka) VALUES (?, ?, ?, ?)",
                   (osoba_id, rodzaj, str(tuple(avg_rgb)) + ", HSL=" + str(hsl), ""))
    conn.commit()
    conn.close()

    return f"RGB: {tuple(avg_rgb)}, HSL: {hsl} zapisane dla typu '{typ}' jako '{rodzaj}'"

inputs = [
    gr.Image(type="pil"),
    gr.Slider(0, 500, label="Lewy górny X"),
    gr.Slider(0, 500, label="Lewy górny Y"),
    gr.Slider(1, 500, label="Szerokość"),
    gr.Slider(1, 500, label="Wysokość"),
    gr.Textbox(label="Typ kolorystyczny"),
    gr.Dropdown(["wlosy", "oko", "brwi", "policzek", "czolo", "usta", "dopasowany"], label="Rodzaj próbki")
]

iface = gr.Interface(fn=analyze, inputs=inputs, outputs="text", title="Analiza kolorystyczna")
iface.launch()

from flask import Flask, render_template, request
import pandas as pd
import openai
from PIL import Image
import io
import os

app = Flask(__name__)

# Load dataset
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, 'data', 'air_purifying_plant.csv')

plants_df = pd.read_csv(DATA_PATH)

# Configure OpenAI API
openai.api_key = "YOUR_OPENAI_API_KEY"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/search', methods=['GET', 'POST'])
def search():
    result = None
    if request.method == 'POST':
        query = request.form['plant_name'].lower()
        result = plants_df[plants_df['Common Name'].str.lower().str.contains(query)]
    return render_template('search.html', result=result)

@app.route('/verify', methods=['GET', 'POST'])
def verify():
    plant_info = None
    match_data = None

    if request.method == 'POST':
        file = request.files['plant_image']
        if file:
            img_bytes = file.read()

            # Identify the plant using GPT-4o-mini
            response = openai.ChatCompletion.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a botanist that identifies plants from images."},
                    {"role": "user", "content": [
                        {"type": "input_text", "text": "Identify this plant and describe it briefly."},
                        {"type": "input_image", "image": img_bytes}
                    ]}
                ]
            )

            plant_info = response["choices"][0]["message"]["content"]

            # Try to find a match in dataset (if AI mentions a plant name)
            for name in plants_df["Common Name"]:
                if name.lower() in plant_info.lower():
                    match_data = plants_df[plants_df["Common Name"].str.lower() == name.lower()]
                    break

    return render_template('verify.html', plant_info=plant_info, match_data=match_data)

if __name__ == '__main__':
    app.run(debug=True)

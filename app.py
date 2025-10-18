import os
from flask import Flask, request, render_template, jsonify
from dotenv import load_dotenv
import google.generativeai as genai
import base64

load_dotenv()
app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

genai.configure(api_key=os.getenv('GOOGLE_API_KEY'))
model = genai.GenerativeModel('gemini-2.0-flash')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/solve', methods=['POST'])
def solve():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(filepath)
    
    response = model.generate_content([
        "Extract the aptitude question from this photo and give ONLY the final numerical answer. No explanation.",
        {"mime_type": "image/jpeg", "data": base64.b64encode(open(filepath, "rb").read()).decode('utf-8')}
    ])
    
    answer = response.text.strip()
    os.remove(filepath)
    
    return jsonify({'answer': answer})

if __name__ == '__main__':
    app.run(debug=True)
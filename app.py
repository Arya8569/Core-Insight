import os
import pandas as pd
from flask import Flask, render_template, request, jsonify, session
from ml_engine import MLEngine
import uuid

app = Flask(__name__)
app.secret_key = 'supersecretkey'
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Temporary storage for MLEngine instances (In-memory for this session)
# In a real app, this should be handled by a proper backend/database
sessions_dict = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    
    if file:
        filename = f"{uuid.uuid4()}_{file.filename}"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        try:
            if filename.endswith('.csv'):
                df = pd.read_csv(filepath)
            else:
                df = pd.read_excel(filepath)
                
            session_id = str(uuid.uuid4())
            engine = MLEngine(df)
            sessions_dict[session_id] = engine
            
            summary = engine.get_summary()
            summary['session_id'] = session_id
            
            return jsonify(summary)
        except Exception as e:
            return jsonify({"error": f"Error processing file: {str(e)}"}), 500

@app.route('/run_supervised', methods=['POST'])
def run_supervised():
    data = request.json
    session_id = data.get('session_id')
    algorithm = data.get('algorithm')
    target = data.get('target')
    
    if session_id not in sessions_dict:
        return jsonify({"error": "Session expired or invalid"}), 400
        
    engine = sessions_dict[session_id]
    try:
        result = engine.run_supervised(algorithm, target)
        return jsonify(result)
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

@app.route('/run_unsupervised', methods=['POST'])
def run_unsupervised():
    data = request.json
    session_id = data.get('session_id')
    algorithm = data.get('algorithm')
    n_clusters = int(data.get('n_clusters', 3))
    
    if session_id not in sessions_dict:
        return jsonify({"error": "Session expired or invalid"}), 400
        
    engine = sessions_dict[session_id]
    try:
        result = engine.run_unsupervised(algorithm, n_clusters)
        return jsonify(result)
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)

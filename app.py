from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
from werkzeug.utils import secure_filename
from data_processor import DataProcessor
from association_miner import AssociationMiner
import pandas as pd
from io import StringIO
import traceback

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'csv'}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Global variables to store current state
current_data = None
current_results = None
data_processor = None
miner = None


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/', methods=['GET'])
def home():
    return jsonify({
        'message': 'Association Mining Web Application',
        'version': '1.0.0',
        'endpoints': {
            'upload': 'POST /upload - Upload CSV file',
            'analyze': 'POST /analyze - Run association mining',
            'results': 'GET /results - Get analysis results',
            'export': 'GET /export - Export results as CSV',
            'stats': 'GET /stats - Get data statistics'
        }
    })


@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and initial data processing"""
    try:
        # Check if file is present
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400

        file = request.files['file']

        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        if not allowed_file(file.filename):
            return jsonify({'error': 'Only CSV files are allowed'}), 400

        # Save file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        # Process data
        global current_data, data_processor
        data_processor = DataProcessor()
        current_data = data_processor.load_data(filepath)

        if current_data is None:
            return jsonify({'error': 'Failed to process CSV file'}), 400

        stats = data_processor.get_statistics()

        return jsonify({
            'success': True,
            'message': 'File uploaded and processed successfully',
            'filename': filename,
            'statistics': stats
        }), 200

    except Exception as e:
        return jsonify({
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500


@app.route('/stats', methods=['GET'])
def get_stats():
    """Get statistics about the current dataset"""
    try:
        if current_data is None:
            return jsonify({'error': 'No data loaded. Please upload a file first.'}), 400

        stats = data_processor.get_statistics()
        return jsonify(stats), 200

    except Exception as e:
        return jsonify({
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500


@app.route('/analyze', methods=['POST'])
def analyze():
    """Run association mining analysis"""
    try:
        if current_data is None:
            return jsonify({'error': 'No data loaded. Please upload a file first.'}), 400

        params = request.json or {}
        min_support = float(params.get('min_support', 0.05))
        min_confidence = float(params.get('min_confidence', 0.6))
        min_lift = float(params.get('min_lift', 1.0))

        # Validate parameters
        if not (0 < min_support < 1):
            return jsonify({'error': 'min_support must be between 0 and 1'}), 400
        if not (0 < min_confidence < 1):
            return jsonify({'error': 'min_confidence must be between 0 and 1'}), 400
        if min_lift < 1:
            return jsonify({'error': 'min_lift must be >= 1'}), 400

        # Run analysis
        global miner, current_results
        miner = AssociationMiner(min_support, min_confidence, min_lift)
        current_results = miner.mine(current_data)

        if current_results is None or len(current_results) == 0:
            return jsonify({
                'success': True,
                'message': 'Analysis complete but no associations found',
                'rules': [],
                'itemsets': [],
                'count': 0
            }), 200

        return jsonify({
            'success': True,
            'message': f'Found {len(current_results)} association rules',
            'rules': current_results,
            'count': len(current_results)
        }), 200

    except Exception as e:
        return jsonify({
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500


@app.route('/results', methods=['GET'])
def get_results():
    """Retrieve analysis results"""
    try:
        if current_results is None:
            return jsonify({
                'message': 'No analysis results available. Please run analyze first.',
                'rules': []
            }), 200

        return jsonify({
            'success': True,
            'rules': current_results,
            'count': len(current_results)
        }), 200

    except Exception as e:
        return jsonify({
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500


@app.route('/export', methods=['GET'])
def export_results():
    """Export results as CSV"""
    try:
        if current_results is None:
            return jsonify({'error': 'No results to export. Please run analyze first.'}), 400

        # Create DataFrame from results
        df = pd.DataFrame(current_results)
        
        # Generate CSV
        csv_buffer = StringIO()
        df.to_csv(csv_buffer, index=False)
        csv_buffer.seek(0)

        # Create BytesIO object for download
        from io import BytesIO
        output = BytesIO()
        output.write(csv_buffer.getvalue().encode('utf-8'))
        output.seek(0)

        return send_file(
            output,
            mimetype='text/csv',
            as_attachment=True,
            download_name='association_rules.csv'
        )

    except Exception as e:
        return jsonify({
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500


@app.route('/sample-data', methods=['GET'])
def get_sample_data():
    """Download sample CSV format"""
    try:
        sample_data = """TransactionID,Item
T001,Milk
T001,Bread
T001,Butter
T002,Milk
T002,Cheese
T003,Bread
T003,Butter
T004,Milk
T004,Bread
T005,Eggs
T005,Milk
T005,Bread
T006,Cheese
T006,Butter
T007,Milk
T007,Eggs
T008,Bread
T008,Butter
T009,Milk
T009,Bread
T010,Cheese
T010,Milk
"""
        output = BytesIO()
        output.write(sample_data.encode('utf-8'))
        output.seek(0)

        return send_file(
            output,
            mimetype='text/csv',
            as_attachment=True,
            download_name='sample_data.csv'
        )

    except Exception as e:
        return jsonify({
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500


@app.errorhandler(413)
def request_entity_too_large(error):
    return jsonify({'error': 'File too large. Maximum size is 50MB'}), 413


@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

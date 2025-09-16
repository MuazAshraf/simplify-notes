#!/usr/bin/env python3
"""
Flask API server for PDF Simplification Workflow
"""
import os
import sys
import json
import uuid
import logging
from datetime import datetime
from pathlib import Path
import threading
import time

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from flask_socketio import SocketIO, emit
from werkzeug.utils import secure_filename

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from config.config import (
    OUTPUT_DIR, SPLIT_DIR, AI_DIR, FINAL_DIR, LOGS_DIR,
    DEFAULT_SPLIT_MODE, DEFAULT_FIXED_RANGE, DEFAULT_MODEL
)
from src.pdf_splitter import PDFSplitter
from src.ai_processor import AIProcessor
from src.pdf_generator import PDFGenerator
from src.quality_checker import QualityChecker
from src.reporter import WorkflowReporter

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-key-change-in-production')
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size
app.config['UPLOAD_FOLDER'] = './uploads'

# Enable CORS
CORS(app, origins=['http://localhost:3000'])

# Initialize SocketIO for real-time updates
socketio = SocketIO(app, cors_allowed_origins=['http://localhost:3000'])

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create necessary directories
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
for directory in [OUTPUT_DIR, SPLIT_DIR, AI_DIR, FINAL_DIR, LOGS_DIR]:
    os.makedirs(directory, exist_ok=True)

# In-memory job storage (use Redis in production)
active_jobs = {}
job_results = {}

class WorkflowJob:
    """Represents a workflow processing job"""
    def __init__(self, job_id, file_path, options=None):
        self.job_id = job_id
        self.file_path = file_path
        self.options = options or {}
        self.status = 'pending'
        self.progress = 0
        self.current_phase = 'initializing'
        self.results = {}
        self.errors = []
        self.created_at = datetime.now()
        self.updated_at = datetime.now()

    def update_status(self, status, progress=None, phase=None):
        self.status = status
        if progress is not None:
            self.progress = progress
        if phase is not None:
            self.current_phase = phase
        self.updated_at = datetime.now()

        # Emit real-time update
        socketio.emit('job_update', {
            'job_id': self.job_id,
            'status': self.status,
            'progress': self.progress,
            'phase': self.current_phase,
            'updated_at': self.updated_at.isoformat()
        }, room=self.job_id)

    def add_error(self, error):
        self.errors.append({
            'error': str(error),
            'timestamp': datetime.now().isoformat()
        })

    def to_dict(self):
        return {
            'job_id': self.job_id,
            'status': self.status,
            'progress': self.progress,
            'current_phase': self.current_phase,
            'results': self.results,
            'errors': self.errors,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

def allowed_file(filename):
    """Check if file type is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() == 'pdf'

def run_workflow(job):
    """Run the complete workflow in background thread"""
    try:
        job.update_status('running', 5, 'splitting')
        logger.info(f"Starting workflow for job {job.job_id}")

        # Phase 1: PDF Splitting
        splitter = PDFSplitter()
        split_options = {
            'mode': job.options.get('mode', DEFAULT_SPLIT_MODE),
            'output_dir': SPLIT_DIR
        }

        if split_options['mode'] == 'ranges':
            split_options['ranges'] = job.options.get('ranges')
        elif split_options['mode'] == 'fixed_range':
            split_options['fixed_range'] = job.options.get('fixed_range', DEFAULT_FIXED_RANGE)
        elif split_options['mode'] == 'remove_pages':
            split_options['remove_pages'] = job.options.get('remove_pages')

        output_files, metadata = splitter.split_pdf(job.file_path, **split_options)
        chapters_index = splitter.create_chapters_index(output_files, metadata)

        job.results['splitting'] = {
            'output_files': output_files,
            'metadata': metadata,
            'chapters_index': chapters_index
        }
        job.update_status('running', 25, 'processing')

        # Phase 2: AI Processing
        processor = AIProcessor(model=job.options.get('model', DEFAULT_MODEL))
        processing_results = processor.process_all_chapters(chapters_index, AI_DIR)

        job.results['processing'] = processing_results
        job.update_status('running', 60, 'generating')

        # Phase 3: PDF Generation
        generator = PDFGenerator()
        generation_results = generator.process_all_markdown_files(AI_DIR, FINAL_DIR)

        job.results['generation'] = generation_results
        job.update_status('running', 85, 'validating')

        # Phase 4: Quality Validation
        checker = QualityChecker()
        validation_results = checker.validate_all_files(AI_DIR)

        job.results['validation'] = validation_results
        job.update_status('running', 95, 'reporting')

        # Phase 5: Generate Report
        reporter = WorkflowReporter()
        report_files = {}
        try:
            html_report = reporter.create_workflow_report(
                metadata, processing_results,
                generation_results, validation_results
            )
            report_files['html_report'] = html_report

            # Generate dashboard summary
            workflow_data = {
                'splitting': metadata,
                'processing': processing_results,
                'generation': generation_results,
                'validation': validation_results,
                'statistics': reporter._calculate_statistics(
                    metadata, processing_results,
                    generation_results, validation_results
                )
            }
            dashboard_summary = reporter.create_dashboard_summary(workflow_data)

            # Save dashboard summary
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            dashboard_file = os.path.join(LOGS_DIR, f"dashboard_{job.job_id}_{timestamp}.txt")
            with open(dashboard_file, 'w') as f:
                f.write(dashboard_summary)
            report_files['dashboard_file'] = dashboard_file

        except Exception as e:
            logger.error(f"Report generation failed: {e}")

        job.results['reports'] = report_files

        # Complete job
        job.update_status('completed', 100, 'finished')
        logger.info(f"Workflow completed for job {job.job_id}")

    except Exception as e:
        logger.error(f"Workflow failed for job {job.job_id}: {e}")
        job.add_error(e)
        job.update_status('failed', job.progress, 'error')

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Upload PDF file and create new workflow job"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if not allowed_file(file.filename):
        return jsonify({'error': 'Only PDF files are allowed'}), 400

    try:
        # Save uploaded file
        filename = secure_filename(file.filename)
        file_id = str(uuid.uuid4())
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{file_id}_{filename}")
        file.save(file_path)

        return jsonify({
            'file_id': file_id,
            'filename': filename,
            'file_path': file_path,
            'message': 'File uploaded successfully'
        })

    except Exception as e:
        logger.error(f"File upload failed: {e}")
        return jsonify({'error': 'File upload failed'}), 500

@app.route('/api/start-workflow', methods=['POST'])
def start_workflow():
    """Start complete workflow with uploaded file"""
    data = request.get_json()

    if not data or 'file_id' not in data:
        return jsonify({'error': 'file_id is required'}), 400

    file_id = data['file_id']

    # Find uploaded file
    upload_files = [f for f in os.listdir(app.config['UPLOAD_FOLDER']) if f.startswith(file_id)]
    if not upload_files:
        return jsonify({'error': 'File not found'}), 404

    file_path = os.path.join(app.config['UPLOAD_FOLDER'], upload_files[0])

    try:
        # Create workflow job
        job_id = str(uuid.uuid4())
        job = WorkflowJob(job_id, file_path, data.get('options', {}))
        active_jobs[job_id] = job

        # Start workflow in background thread
        workflow_thread = threading.Thread(target=run_workflow, args=(job,))
        workflow_thread.daemon = True
        workflow_thread.start()

        return jsonify({
            'job_id': job_id,
            'status': 'started',
            'message': 'Workflow started successfully'
        })

    except Exception as e:
        logger.error(f"Failed to start workflow: {e}")
        return jsonify({'error': 'Failed to start workflow'}), 500

@app.route('/api/status/<job_id>', methods=['GET'])
def get_job_status(job_id):
    """Get current job status"""
    if job_id not in active_jobs:
        return jsonify({'error': 'Job not found'}), 404

    job = active_jobs[job_id]
    return jsonify(job.to_dict())

@app.route('/api/results/<job_id>', methods=['GET'])
def get_job_results(job_id):
    """Get complete job results"""
    if job_id not in active_jobs:
        return jsonify({'error': 'Job not found'}), 404

    job = active_jobs[job_id]
    if job.status != 'completed':
        return jsonify({'error': 'Job not completed yet'}), 400

    return jsonify({
        'job_id': job_id,
        'results': job.results,
        'status': job.status
    })

@app.route('/api/download/<job_id>/<file_type>', methods=['GET'])
def download_file(job_id, file_type):
    """Download generated files"""
    if job_id not in active_jobs:
        return jsonify({'error': 'Job not found'}), 404

    job = active_jobs[job_id]
    if job.status != 'completed':
        return jsonify({'error': 'Job not completed yet'}), 400

    try:
        if file_type == 'combined_pdf':
            file_path = job.results['generation']['combined_pdf']
            return send_file(file_path, as_attachment=True)

        elif file_type == 'report':
            file_path = job.results['reports']['html_report']
            return send_file(file_path, as_attachment=True)

        elif file_type == 'dashboard':
            file_path = job.results['reports']['dashboard_file']
            return send_file(file_path, as_attachment=True)

        else:
            return jsonify({'error': 'Invalid file type'}), 400

    except Exception as e:
        logger.error(f"Download failed: {e}")
        return jsonify({'error': 'Download failed'}), 500

@app.route('/api/history', methods=['GET'])
def get_workflow_history():
    """Get workflow history"""
    history = []
    for job_id, job in active_jobs.items():
        history.append({
            'job_id': job_id,
            'status': job.status,
            'progress': job.progress,
            'created_at': job.created_at.isoformat(),
            'file_name': os.path.basename(job.file_path)
        })

    # Sort by creation time (newest first)
    history.sort(key=lambda x: x['created_at'], reverse=True)
    return jsonify(history)

@app.route('/api/delete/<job_id>', methods=['DELETE'])
def delete_job(job_id):
    """Delete workflow job and associated files"""
    if job_id not in active_jobs:
        return jsonify({'error': 'Job not found'}), 404

    try:
        job = active_jobs[job_id]

        # Clean up files (optional, implement as needed)
        # This would remove generated files for this job

        # Remove from active jobs
        del active_jobs[job_id]

        return jsonify({'message': 'Job deleted successfully'})

    except Exception as e:
        logger.error(f"Delete failed: {e}")
        return jsonify({'error': 'Delete failed'}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'active_jobs': len(active_jobs)
    })

# WebSocket events for real-time updates
@socketio.on('connect')
def handle_connect():
    logger.info('Client connected')

@socketio.on('disconnect')
def handle_disconnect():
    logger.info('Client disconnected')

@socketio.on('join_job')
def handle_join_job(data):
    """Join a job room for real-time updates"""
    job_id = data.get('job_id')
    if job_id and job_id in active_jobs:
        # Join room for this job
        from flask_socketio import join_room
        join_room(job_id)
        logger.info(f'Client joined job room: {job_id}')

def main():
    """Main function to run the Flask API server"""
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') == 'development'

    print("🚀 PDF Simplification Workflow")
    print("===============================")
    print(f"🌐 Server: http://localhost:{port}")
    print(f"📊 API Health: http://localhost:{port}/api/health")
    print(f"🔧 Mode: {'Development' if debug else 'Production'}")
    print("===============================")

    logger.info(f"Starting Flask API server on port {port}")
    logger.info(f"Upload folder: {app.config['UPLOAD_FOLDER']}")
    logger.info(f"Output directory: {OUTPUT_DIR}")

    socketio.run(app, host='0.0.0.0', port=port, debug=debug)

if __name__ == '__main__':
    main()
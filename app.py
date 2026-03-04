import os
import traceback
from flask import Flask, request, jsonify, render_template, send_from_directory
from models import db, DesignRequest
from werkzeug.utils import secure_filename
from comfy_client import ComfyClient

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'webp'}

db.init_app(app)

if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['file']
    style = request.form.get('style', 'Minimalist')
    furniture = request.form.get('furniture', '')
    
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        new_request = DesignRequest(
            original_image_path=filename,
            style_selection=style,
            furniture_details=furniture,
            status='Pending'
        )
        db.session.add(new_request)
        db.session.commit()
        
        # Trigger ComfyUI generation
        try:
            client = ComfyClient()
            workflow = client.load_workflow('comfy_workflow/workflow_api.json')
            prompt_id = client.generate_image(workflow, filename, style, furniture)
            new_request.prompt_id = prompt_id
            new_request.status = 'Processing'
            db.session.commit()
        except Exception as e:
            print(f"Error calling ComfyUI: {e}", flush=True)
            traceback.print_exc()
            new_request.status = 'Failed'
            db.session.commit()
        
        return jsonify(new_request.to_dict()), 201

@app.route('/status/<int:request_id>', methods=['GET'])
def get_status(request_id):
    design_request = DesignRequest.query.get_or_404(request_id)
    
    if design_request.status == 'Processing' and design_request.prompt_id:
        try:
            client = ComfyClient()
            history = client.get_history(design_request.prompt_id)
            
            if design_request.prompt_id in history:
                prompt_history = history[design_request.prompt_id]
                # In the common workflow, node 9 is the Save Image node
                if 'outputs' in prompt_history and '9' in prompt_history['outputs']:
                    images = prompt_history['outputs']['9'].get('images', [])
                    if images:
                        image_info = images[0]
                        filename = image_info['filename']
                        subfolder = image_info['subfolder']
                        folder_type = image_info['type']
                        
                        # Download the image
                        image_data = client.get_image(filename, subfolder, folder_type)
                        
                        # Save to local uploads folder
                        output_filename = f"generated_{design_request.id}_{filename}"
                        output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)
                        with open(output_path, 'wb') as f:
                            f.write(image_data)
                        
                        design_request.generated_image_path = output_filename
                        design_request.status = 'Completed'
                        db.session.commit()
        except Exception as e:
            print(f"Error checking status for prompt {design_request.prompt_id}: {e}", flush=True)
            traceback.print_exc()

    return jsonify(design_request.to_dict())

@app.route('/gallery_page', methods=['GET'])
def gallery_page():
    requests = DesignRequest.query.filter(DesignRequest.status == 'Completed').order_by(DesignRequest.created_at.desc()).all()
    return render_template('gallery.html', requests=requests)

@app.route('/uploads/<path:filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)

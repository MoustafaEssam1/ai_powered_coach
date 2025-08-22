from flask import Flask, render_template, Response, request, redirect, url_for, flash, jsonify
from pose_left import left_curl, left_curl_video
from pose_right import right_curl, right_curl_video
from pose_pushup import pushup, pushup_video
from pose_squat import squat, squat_video
import cv2
import mediapipe as mp
import numpy as np
import os
from werkzeug.utils import secure_filename

mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose

app = Flask(__name__, static_folder='static')
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Allowed file extensions
ALLOWED_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv', 'wmv'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/api', methods=['GET'])
def index():
    return redirect(url_for('home'))

# Real-time detection routes
@app.route('/video_feed_left')
def video_feed_left():
    return Response(left_curl(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/video_feed_right')
def video_feed_right():
    return Response(right_curl(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/video_feed_pushup')
def video_feed_pushup():
    return Response(pushup(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/video_feed_squat')
def video_feed_squat():
    return Response(squat(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

# Video upload processing routes
@app.route('/video_feed_left_upload')
def video_feed_left_upload():
    video_path = request.args.get('video_path')
    target_count = int(request.args.get('target_count', 10))
    if video_path and os.path.exists(video_path):
        return Response(left_curl_video(video_path, target_count),
                        mimetype='multipart/x-mixed-replace; boundary=frame')
    return "Video not found", 404

@app.route('/video_feed_right_upload')
def video_feed_right_upload():
    video_path = request.args.get('video_path')
    target_count = int(request.args.get('target_count', 10))
    if video_path and os.path.exists(video_path):
        return Response(right_curl_video(video_path, target_count),
                        mimetype='multipart/x-mixed-replace; boundary=frame')
    return "Video not found", 404

@app.route('/video_feed_pushup_upload')
def video_feed_pushup_upload():
    video_path = request.args.get('video_path')
    target_count = int(request.args.get('target_count', 10))
    if video_path and os.path.exists(video_path):
        return Response(pushup_video(video_path, target_count),
                        mimetype='multipart/x-mixed-replace; boundary=frame')
    return "Video not found", 404

@app.route('/video_feed_squat_upload')
def video_feed_squat_upload():
    video_path = request.args.get('video_path')
    target_count = int(request.args.get('target_count', 10))
    if video_path and os.path.exists(video_path):
        return Response(squat_video(video_path, target_count),
                        mimetype='multipart/x-mixed-replace; boundary=frame')
    return "Video not found", 404

@app.route('/upload_video', methods=['POST'])
def upload_video():
    if 'video' not in request.files:
        return jsonify({'error': 'No video file provided'}), 400
    
    file = request.files['video']
    exercise_type = request.form.get('exercise_type', 'left')
    target_count = request.form.get('target_count', '10')
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        return jsonify({
            'success': True,
            'video_path': filepath,
            'exercise_type': exercise_type,
            'target_count': target_count
        })
    
    return jsonify({'error': 'Invalid file type'}), 400

@app.route('/show')
def show():
    subject = request.args.get('sub', '').strip().lower()
    mode = request.args.get('mode', 'realtime').strip().lower()
    video_path = request.args.get('video_path', '')
    
    allowed = {'left', 'right', 'pushup', 'squat'}
    if subject not in allowed:
        return redirect(url_for('home'))
    
    if mode == 'upload' and video_path:
        return redirect(f'/video_feed_{subject}_upload?video_path={video_path}')
    else:
        return redirect(f'/video_feed_{subject}')

if __name__ == '__main__':
    app.run(host="0.0.0.0", debug=False)
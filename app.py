import os
from flask import Flask, render_template, request, redirect, url_for
from deepface import DeepFace
import uuid

# Flask automatically finds 'templates' and 'static' folders with this basic setup
app = Flask(__name__)

# UPLOAD_FOLDER is correct in your setup (inside static folder)
UPLOAD_FOLDER = 'static'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

RECOMMENDATIONS = {
    "happy": "You're glowing! Keep the energy high with some upbeat music.",
    "sad": "It's okay to feel down. A warm drink or a cozy movie might help.",
    "angry": "Take a deep breath. A quick walk or some lo-fi beats could be great.",
    "fear": "You are safe. Try a grounding exercise or a relaxing podcast.",
    "surprise": "What a shock! Take a moment to process the excitement.",
    "neutral": "A calm mind is productive. Great time to focus on a lobby.",
    "disgust": "Something didn't sit right? Try a fresh environment."
}


def allowed_file(filename):
    # Basic file type check
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'png', 'jpg', 'jpeg'}


@app.route('/', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
        if 'file' not in request.files:
            return redirect(request.url)
        file = request.files['file']
        if file.filename == '' or not allowed_file(file.filename):
            return redirect(request.url)

        # Save file with a unique name inside the 'static' folder
        unique_filename = str(uuid.uuid4()) + os.path.splitext(file.filename)[1]
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(filepath)

        try:
            # DeepFace fix: analyze returns a LIST of results in new versions
            results_list = DeepFace.analyze(img_path=filepath, actions=['emotion'], enforce_detection=False)

            # Access the first result in the list using [0]
            dominant_emotion = results_list[0]['dominant_emotion']
            advice = RECOMMENDATIONS.get(dominant_emotion, "No specific advice.")

            # Pass data needed to the result template
            return render_template('result.html',
                                   emotion=dominant_emotion.upper(),
                                   advice=advice,
                                   image_name=unique_filename)
        except Exception as e:
            # This handles cases where DeepFace can't find a face
            return render_template('index.html', error=f"Analysis failed: {e}")

    return render_template('index.html')


if __name__ == '__main__':
    # Ensure the static folder exists on startup
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)
    app.run(debug=True)


from flask import Flask, request, redirect, url_for, send_from_directory, flash, Response
import os
import qrcode
import mimetypes

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads/'
app.secret_key = 'secret_key'  # Required for flash messages

# Home route
@app.route('/')
def index():
    return '''
        <h1>File Sharing App</h1>
        <form action="/upload" method="post" enctype="multipart/form-data">
            <input type="file" name="file">
            <input type="submit">
        </form>
    '''

# Upload file route
@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        flash('No file part')
        return redirect(request.url)
    file = request.files['file']
    if file.filename == '':
        flash('No selected file 00')
        return redirect(request.url)
    if file:
        filename = file.filename
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        # Get the local IP address dynamically
        import socket
        local_ip = socket.gethostbyname(socket.gethostname())

        # Generate URL for file access
        file_url = url_for('uploaded_file', filename=filename, _external=True).replace('127.0.0.1', local_ip)

        # Generate QR Code
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(file_url)
        qr.make(fit=True)

        # Save QR Code image
        qr_image_path = os.path.join(app.config['UPLOAD_FOLDER'], 'qrcode.png')
        img = qr.make_image(fill_color="black", back_color="white")
        img.save(qr_image_path)

        return f'''
            <h1>File uploaded successfully!</h1>
            <img src="{url_for('uploaded_file', filename='qrcode.png')}" alt="QR Code">
            <p>Scan the QR code to download the file:</p>
            <a href="{file_url}">{file_url}</a>
        '''

# Serve uploaded files
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if not os.path.exists(filepath):
        return "File not found", 404

    # Detect the content type (image/video) dynamically
    mime_type, _ = mimetypes.guess_type(filepath)
    response = send_from_directory(app.config['UPLOAD_FOLDER'], filename)
    response.headers['Content-Type'] = mime_type or 'application/octet-stream'

    # Add headers for mobile compatibility (e.g., iOS/Android downloads)
    if mime_type and (mime_type.startswith('image') or mime_type.startswith('video')):
        response.headers['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response

# Main block
if __name__ == '__main__':
    # Create the uploads directory if it doesn't exist
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])

    # Run the app accessible to other devices
    app.run(host='0.0.0.0', port=5000, debug=True)

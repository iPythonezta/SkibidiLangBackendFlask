from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import subprocess
import tempfile
import os

app = Flask(__name__, static_folder=os.path.join(os.getcwd(), "build"), static_url_path="/")
CORS(app)

# Use Java-based interpreter for cross-platform compatibility
if os.name == 'nt':  # Windows
    INTERPRETER_PATH = os.path.join(os.getcwd(), "SkibidiInterpreter\\SkibidiInterpreter.exe")
else:  # Linux/Unix (Docker)
    print("Using Docker interpreter path")
    INTERPRETER_PATH = "/app/skibidi_interpreter.sh"

@app.route('/canvas/compile', methods=['POST'])
def compile_skibidi():
    try:
        data = request.get_json()
        code = data.get("code", "")


        with tempfile.NamedTemporaryFile(delete=False, suffix=".skibidi", mode="w", encoding="utf-8") as temp_file:
            temp_file.write(code)
            temp_path = temp_file.name

        try:
            print(f"Executing: {INTERPRETER_PATH} {temp_path}")
            result = subprocess.run(
                [INTERPRETER_PATH, temp_path],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )

            output = result.stdout
            error_output = result.stderr
            return_code = result.returncode

            print("Output:", output)
            print("Error:", error_output)
            print("Return code:", return_code)

        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

        return jsonify({
            "stdout": output,
            "stderr": error_output,
            "returncode": return_code
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve_frontend(path):
    if path != "" and os.path.exists(os.path.join(app.static_folder, path)):
        return send_from_directory(app.static_folder, path)
    else:
        return send_from_directory(app.static_folder, "index.html")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=80, debug=True)

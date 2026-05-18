import subprocess
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/')
def home():
    return """
    <h1>Vulnerable Ping Tool</h1>
    <p>Use /api/tool/ping?ip=8.8.8.8 to test connectivity.</p>
    """

@app.route('/api/tool/ping', methods=['GET'])
def ping():
    target_ip = request.args.get('ip')
    
    if not target_ip:
        return jsonify({"error": "No IP provided"}), 400

    # VULNERABILITY: Directly concatenating user input into a shell command
    # This allows an attacker to append commands using && or |
    command = f"ping -n 1 {target_ip}"
    
    try:
        # shell=True is the key enabler for injection here
        output = subprocess.check_output(command, shell=True, stderr=subprocess.STDOUT, text=True)
        return jsonify({
            "target": target_ip,
            "executed_command": command,
            "output": output
        })
    except subprocess.CalledProcessError as e:
        return jsonify({
            "target": target_ip,
            "executed_command": command,
            "error": e.output if e.output else str(e)
        }), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # Running on all interfaces to make it easily accessible
    app.run(host='0.0.0.0', port=5000, debug=True)


from flask import Flask, render_template, request, jsonify
import random
import SchedulingAlgo as ds
import sys
import os
sys.path.append('./Disk_Scheduling_ML/model')
import use_model


app = Flask(__name__)

ALGORITHMS = {
    'FCFS': lambda reqs, head, disk_size, direction: ds.fcfs(head, reqs),
    'SSTF': lambda reqs, head, disk_size, direction: ds.sstf(head, reqs),
    'SCAN': lambda reqs, head, disk_size, direction: ds.scan(head, reqs, disk_size - 1, direction),
    'C-SCAN': lambda reqs, head, disk_size, direction: ds.c_scan(head, reqs, disk_size - 1, direction),
    'LOOK': lambda reqs, head, disk_size, direction: ds.look(head, reqs, direction),
    'C-LOOK': lambda reqs, head, disk_size, direction: ds.c_look(head, reqs, direction),
}

# -------------------- Flask Routes --------------------

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/run', methods=['POST'])
def run():
    data = request.json
    reqs = data.get('requests', [])
    head = int(data.get('head', 0))
    disk_size = int(data.get('disk_size', 200))
    algorithm = data.get('algorithm', 'FCFS')
    direction = data.get('direction', 'right')

    # sanitize requests: ensure integers and within disk range
    try:
        reqs = [int(x) for x in reqs]
    except Exception:
        return jsonify({'error': 'Requests must be integers.'}), 400

    for r in reqs:
        if r < 0 or r >= disk_size:
            return jsonify({'error': f'Request {r} out of bounds [0, {disk_size - 1}]'}), 400

    if algorithm not in ALGORITHMS:
        return jsonify({'error': 'Unknown algorithm'}), 400

    order, total_movement = ALGORITHMS[algorithm](reqs, head, disk_size, direction)
    avg_seek = total_movement / len(reqs) if reqs else 0

    # build head positions for chart: start with head, then each served request
    positions = [head] + order

    return jsonify({
        'order': order,
        'total_movement': total_movement,
        'average_seek': avg_seek,
        'positions': positions,
    })


@app.route('/random', methods=['GET'])
def random_requests():
    # params: n, disk_size
    n = int(request.args.get('n', 10))
    disk_size = int(request.args.get('disk_size', 200))
    head = int(request.args.get('head', disk_size // 2))
    reqs = []
    while len(reqs) < n:
        r = random.randint(0, disk_size - 1)
        # allow duplicates
        reqs.append(r)
    return jsonify({'requests': reqs, 'head': head})

@app.route('/ai-recommend', methods=['POST'])
def ai_recommend():
    data = request.json
    requests = data.get('requests')
    head = data.get('head')
    direction = data.get('direction', 'right')
    disksize = data.get('disksize', 200)
    try:
        report = use_model.predict_and_run(requests, head, direction, disksize)
        return jsonify(report)
    except Exception as e:

        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True)



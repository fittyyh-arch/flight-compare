#!/usr/bin/env python3
"""
Flight Compare - 机票比价 Web 应用
运行后自动打开浏览器，在网页中操作搜索
"""
import json
import uuid
import threading
import webbrowser
from flask import Flask, render_template, request, jsonify, Response
from cities import ORIGINS, REGIONS, get_destinations_by_codes
from scraper import search_flights

app = Flask(__name__)

tasks = {}


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/cities')
def api_cities():
    regions_ordered = [
        {"name": "欧洲", "cities": REGIONS["欧洲"]},
        {"name": "东南亚", "cities": REGIONS["东南亚"]},
        {"name": "日韩", "cities": REGIONS["日韩"]},
    ]
    return jsonify({"origins": ORIGINS, "regions": regions_ordered})


@app.route('/api/search', methods=['POST'])
def api_search():
    data = request.json
    origin = data.get('origin', 'bjs')
    dest_codes = data.get('destinations', [])
    depart_date = data.get('depart_date')
    return_date = data.get('return_date')

    if not dest_codes or not depart_date or not return_date:
        return jsonify({"error": "缺少必要参数"}), 400

    destinations = get_destinations_by_codes(dest_codes)
    if not destinations:
        return jsonify({"error": "未找到匹配的目的地城市"}), 400

    task_id = str(uuid.uuid4())[:8]
    tasks[task_id] = {"status": "running", "results": [], "total": len(destinations)}

    def run_search():
        def on_progress(result):
            tasks[task_id]["results"].append(result)

        search_flights(origin, destinations, depart_date, return_date, on_progress)
        tasks[task_id]["status"] = "done"

    thread = threading.Thread(target=run_search, daemon=True)
    thread.start()

    return jsonify({"task_id": task_id, "total": len(destinations)})


@app.route('/api/progress/<task_id>')
def api_progress(task_id):
    def generate():
        if task_id not in tasks:
            yield f"data: {json.dumps({'error': 'task not found'})}\n\n"
            return

        sent = 0
        while True:
            task = tasks[task_id]
            results = task["results"]

            while sent < len(results):
                yield f"data: {json.dumps(results[sent], ensure_ascii=False)}\n\n"
                sent += 1

            if task["status"] == "done":
                yield f"data: {json.dumps({'done': True, 'results': results}, ensure_ascii=False)}\n\n"
                break

            import time
            time.sleep(0.5)

    return Response(generate(), mimetype='text/event-stream',
                    headers={'Cache-Control': 'no-cache', 'X-Accel-Buffering': 'no'})


if __name__ == '__main__':
    import sys
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 5001

    print("\n" + "=" * 50)
    print("  ✈️  Flight Compare - 机票比价工具")
    print("=" * 50)
    print(f"  🌐 打开浏览器访问: http://localhost:{port}")
    print("  📌 按 Ctrl+C 停止服务\n")

    webbrowser.open(f'http://localhost:{port}')
    app.run(host='0.0.0.0', port=port, debug=False, threaded=True)

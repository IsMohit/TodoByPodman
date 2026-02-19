from flask import Flask, request, redirect, url_for, render_template_string
from datetime import datetime
from dotenv import load_dotenv
import uuid
import os

load_dotenv()

app = Flask(__name__)

tasks = {
    "design": [
        {"id": str(uuid.uuid4()), "title": "Brand identity refresh", "due": "2026-02-25", "priority": "High"},
        {"id": str(uuid.uuid4()), "title": "Wireframe homepage", "due": "2026-02-28", "priority": "Medium"},
    ],
    "frontend": [
        {"id": str(uuid.uuid4()), "title": "Build component library", "due": "2026-03-01", "priority": "High"},
        {"id": str(uuid.uuid4()), "title": "Responsive nav refactor", "due": "2026-03-05", "priority": "Low"},
    ],
    "backend": [
        {"id": str(uuid.uuid4()), "title": "REST API v2 endpoints", "due": "2026-02-26", "priority": "High"},
        {"id": str(uuid.uuid4()), "title": "Database migration script", "due": "2026-03-03", "priority": "Medium"},
    ],
    "testing": [
        {"id": str(uuid.uuid4()), "title": "E2E test suite setup", "due": "2026-03-07", "priority": "Medium"},
        {"id": str(uuid.uuid4()), "title": "Load testing API layer", "due": "2026-03-10", "priority": "Low"},
    ],
}

COLUMNS = {
    "design":   {"label": "Design",    "emoji": "✦", "hue": "purple"},
    "frontend": {"label": "Front-End", "emoji": "◈", "hue": "blue"},
    "backend":  {"label": "Back-End",  "emoji": "⬡", "hue": "orange"},
    "testing":  {"label": "Testing",   "emoji": "◎", "hue": "pink"},
}

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>Flowboard — Kanban</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:ital,wght@0,300;0,400;0,500;0,600;1,400&family=Syne:wght@600;700;800&display=swap" rel="stylesheet">
<style>
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

  :root {
    --purple-bg: #f0edff;
    --purple-accent: #7c5cfc;
    --purple-soft: #e4deff;
    --blue-bg: #e8f1ff;
    --blue-accent: #3b82f6;
    --blue-soft: #d6e8ff;
    --orange-bg: #fff4e6;
    --orange-accent: #f97316;
    --orange-soft: #ffe8cc;
    --pink-bg: #fff0f3;
    --pink-accent: #f43f5e;
    --pink-soft: #ffd6df;
    --card-bg: #ffffff;
    --text-dark: #1a1523;
    --text-mid: #6b6b80;
    --text-light: #a0a0b5;
    --high: #ef4444;
    --med: #f97316;
    --low: #22c55e;
    --shadow-sm: 0 1px 3px rgba(0,0,0,.06), 0 1px 2px rgba(0,0,0,.04);
    --shadow-md: 0 4px 16px rgba(0,0,0,.08), 0 1px 4px rgba(0,0,0,.04);
    --shadow-lg: 0 8px 32px rgba(0,0,0,.12), 0 2px 8px rgba(0,0,0,.06);
    --radius: 16px;
    --radius-sm: 10px;
    --radius-xs: 6px;
  }

  body {
    font-family: 'DM Sans', sans-serif;
    min-height: 100vh;
    background: linear-gradient(135deg, #e8e0ff 0%, #d6eaff 35%, #ffe4ed 70%, #ffecd5 100%);
    background-attachment: fixed;
    padding: 32px 20px 60px;
  }

  /* ── Header ── */
  .site-header {
    text-align: center;
    margin-bottom: 36px;
  }
  .site-header h1 {
    font-family: 'Syne', sans-serif;
    font-weight: 800;
    font-size: clamp(2rem, 4vw, 3rem);
    letter-spacing: -1px;
    color: var(--text-dark);
  }
  .site-header h1 span { color: var(--purple-accent); }
  .site-header p {
    color: var(--text-mid);
    font-size: .95rem;
    margin-top: 6px;
    font-weight: 300;
  }

  /* ── Board wrapper ── */
  .board {
    display: flex;
    gap: 20px;
    max-width: 1380px;
    margin: 0 auto;
    align-items: flex-start;
  }

  /* ── Column ── */
  .column {
    flex: 1;
    min-width: 260px;
    border-radius: var(--radius);
    padding: 20px 16px 16px;
    backdrop-filter: blur(20px) saturate(160%);
    -webkit-backdrop-filter: blur(20px) saturate(160%);
    box-shadow: var(--shadow-lg), inset 0 1px 0 rgba(255,255,255,.8);
    position: relative;
    transition: transform .2s;
  }
  .column:hover { transform: translateY(-2px); }
  .column.purple  { background: rgba(240,237,255,.82); border: 1.5px solid rgba(124,92,252,.18); }
  .column.blue    { background: rgba(232,241,255,.82); border: 1.5px solid rgba(59,130,246,.18); }
  .column.orange  { background: rgba(255,244,230,.82); border: 1.5px solid rgba(249,115,22,.18); }
  .column.pink    { background: rgba(255,240,243,.82); border: 1.5px solid rgba(244,63,94,.18); }

  .col-header {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 16px;
  }
  .col-icon {
    width: 34px; height: 34px;
    border-radius: 10px;
    display: flex; align-items: center; justify-content: center;
    font-size: 1rem;
    flex-shrink: 0;
  }
  .purple .col-icon  { background: var(--purple-soft); color: var(--purple-accent); }
  .blue   .col-icon  { background: var(--blue-soft);   color: var(--blue-accent);   }
  .orange .col-icon  { background: var(--orange-soft); color: var(--orange-accent); }
  .pink   .col-icon  { background: var(--pink-soft);   color: var(--pink-accent);   }

  .col-title {
    font-family: 'Syne', sans-serif;
    font-weight: 700;
    font-size: .95rem;
    color: var(--text-dark);
    flex: 1;
    letter-spacing: .2px;
  }
  .col-badge {
    font-size: .72rem;
    font-weight: 600;
    padding: 2px 8px;
    border-radius: 20px;
    letter-spacing: .3px;
  }
  .purple .col-badge  { background: var(--purple-soft); color: var(--purple-accent); }
  .blue   .col-badge  { background: var(--blue-soft);   color: var(--blue-accent);   }
  .orange .col-badge  { background: var(--orange-soft); color: var(--orange-accent); }
  .pink   .col-badge  { background: var(--pink-soft);   color: var(--pink-accent);   }

  /* ── Task Cards ── */
  .task-list { display: flex; flex-direction: column; gap: 10px; margin-bottom: 14px; }

  .card {
    background: var(--card-bg);
    border-radius: var(--radius-sm);
    padding: 14px 14px 12px;
    box-shadow: var(--shadow-sm);
    border: 1px solid rgba(0,0,0,.05);
    transition: box-shadow .2s, transform .2s;
    animation: slideIn .25s ease;
  }
  .card:hover {
    box-shadow: var(--shadow-md);
    transform: translateY(-1px);
  }
  @keyframes slideIn {
    from { opacity: 0; transform: translateY(8px); }
    to   { opacity: 1; transform: translateY(0); }
  }

  .card-top {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 8px;
    margin-bottom: 10px;
  }
  .card-title {
    font-size: .875rem;
    font-weight: 500;
    color: var(--text-dark);
    line-height: 1.4;
  }
  .delete-btn {
    background: none;
    border: none;
    cursor: pointer;
    color: var(--text-light);
    font-size: 1rem;
    line-height: 1;
    padding: 0 2px;
    transition: color .15s, transform .15s;
    flex-shrink: 0;
  }
  .delete-btn:hover { color: var(--high); transform: scale(1.2); }

  .card-meta {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
  }
  .due-date {
    font-size: .72rem;
    color: var(--text-light);
    display: flex;
    align-items: center;
    gap: 4px;
  }

  .priority-badge {
    font-size: .68rem;
    font-weight: 600;
    padding: 2px 8px;
    border-radius: 20px;
    letter-spacing: .4px;
    text-transform: uppercase;
  }
  .pri-high   { background: #fef2f2; color: var(--high); }
  .pri-medium { background: #fff7ed; color: var(--med);  }
  .pri-low    { background: #f0fdf4; color: var(--low);  }

  /* ── Add Task Button ── */
  .add-btn {
    width: 100%;
    padding: 10px;
    border-radius: var(--radius-xs);
    border: 1.5px dashed rgba(0,0,0,.15);
    background: rgba(255,255,255,.5);
    color: var(--text-mid);
    font-family: 'DM Sans', sans-serif;
    font-size: .84rem;
    font-weight: 500;
    cursor: pointer;
    transition: all .2s;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
  }
  .add-btn:hover {
    background: rgba(255,255,255,.85);
    border-color: rgba(0,0,0,.25);
    color: var(--text-dark);
    box-shadow: var(--shadow-sm);
  }
  .purple .add-btn:hover  { border-color: var(--purple-accent); color: var(--purple-accent); }
  .blue   .add-btn:hover  { border-color: var(--blue-accent);   color: var(--blue-accent);   }
  .orange .add-btn:hover  { border-color: var(--orange-accent); color: var(--orange-accent); }
  .pink   .add-btn:hover  { border-color: var(--pink-accent);   color: var(--pink-accent);   }

  /* ── Modal ── */
  .modal-overlay {
    display: none;
    position: fixed;
    inset: 0;
    background: rgba(10,8,20,.45);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    z-index: 100;
    align-items: center;
    justify-content: center;
    animation: fadeOverlay .2s ease;
  }
  .modal-overlay.active { display: flex; }
  @keyframes fadeOverlay { from { opacity: 0; } to { opacity: 1; } }

  .modal {
    background: #fff;
    border-radius: var(--radius);
    padding: 32px 28px;
    width: 100%;
    max-width: 420px;
    box-shadow: 0 24px 80px rgba(0,0,0,.2);
    animation: modalIn .25s cubic-bezier(.34,1.56,.64,1);
    position: relative;
  }
  @keyframes modalIn {
    from { opacity: 0; transform: scale(.9) translateY(16px); }
    to   { opacity: 1; transform: scale(1) translateY(0); }
  }

  .modal h2 {
    font-family: 'Syne', sans-serif;
    font-weight: 700;
    font-size: 1.25rem;
    color: var(--text-dark);
    margin-bottom: 22px;
  }

  .form-group { margin-bottom: 16px; }
  .form-group label {
    display: block;
    font-size: .8rem;
    font-weight: 600;
    color: var(--text-mid);
    text-transform: uppercase;
    letter-spacing: .6px;
    margin-bottom: 6px;
  }
  .form-group input,
  .form-group select {
    width: 100%;
    padding: 10px 14px;
    border: 1.5px solid #e5e5ef;
    border-radius: var(--radius-xs);
    font-family: 'DM Sans', sans-serif;
    font-size: .9rem;
    color: var(--text-dark);
    background: #fafafa;
    outline: none;
    transition: border-color .2s, box-shadow .2s;
    appearance: none;
  }
  .form-group input:focus,
  .form-group select:focus {
    border-color: var(--purple-accent);
    box-shadow: 0 0 0 3px rgba(124,92,252,.12);
    background: #fff;
  }

  .modal-actions {
    display: flex;
    gap: 10px;
    margin-top: 22px;
  }
  .btn-submit {
    flex: 1;
    padding: 11px;
    border: none;
    border-radius: var(--radius-xs);
    background: var(--text-dark);
    color: #fff;
    font-family: 'DM Sans', sans-serif;
    font-size: .9rem;
    font-weight: 600;
    cursor: pointer;
    transition: opacity .2s, transform .15s;
  }
  .btn-submit:hover { opacity: .85; transform: translateY(-1px); }
  .btn-cancel {
    padding: 11px 18px;
    border: 1.5px solid #e5e5ef;
    border-radius: var(--radius-xs);
    background: #fff;
    color: var(--text-mid);
    font-family: 'DM Sans', sans-serif;
    font-size: .9rem;
    font-weight: 500;
    cursor: pointer;
    transition: all .2s;
  }
  .btn-cancel:hover { background: #f5f5f8; border-color: #ccc; }

  .modal-close {
    position: absolute;
    top: 16px; right: 16px;
    background: #f5f5f8;
    border: none;
    width: 30px; height: 30px;
    border-radius: 50%;
    font-size: 1rem;
    cursor: pointer;
    color: var(--text-mid);
    display: flex; align-items: center; justify-content: center;
    transition: background .2s;
  }
  .modal-close:hover { background: #eee; color: var(--text-dark); }

  /* ── Column divider line ── */
  .col-divider {
    height: 1px;
    background: rgba(0,0,0,.06);
    margin: 0 0 14px;
  }

  @media (max-width: 900px) {
    .board { flex-direction: column; max-width: 480px; }
  }
</style>
</head>
<body>

<header class="site-header">
  <h1>Flow<span>board</span></h1>
  <p>Track your work across every stage · {{ total }} tasks active</p>
</header>

<div class="board">
  {% for col_key, col_info in columns.items() %}
  <div class="column {{ col_info.hue }}">
    <div class="col-header">
      <div class="col-icon">{{ col_info.emoji }}</div>
      <span class="col-title">{{ col_info.label }}</span>
      <span class="col-badge">{{ tasks[col_key]|length }}</span>
    </div>
    <div class="col-divider"></div>

    <div class="task-list">
      {% for task in tasks[col_key] %}
      <div class="card">
        <div class="card-top">
          <span class="card-title">{{ task.title }}</span>
          <form method="POST" action="/delete/{{ col_key }}/{{ task.id }}" style="display:inline">
            <button class="delete-btn" title="Delete task" onclick="return confirm('Remove this task?')">✕</button>
          </form>
        </div>
        <div class="card-meta">
          <span class="due-date">📅 {{ task.due }}</span>
          <span class="priority-badge pri-{{ task.priority.lower() }}">{{ task.priority }}</span>
        </div>
      </div>
      {% endfor %}
    </div>

    <button class="add-btn" onclick="openModal('{{ col_key }}')">
      <span>＋</span> Add Task
    </button>
  </div>
  {% endfor %}
</div>

<!-- Modal -->
<div class="modal-overlay" id="modal">
  <div class="modal">
    <button class="modal-close" onclick="closeModal()">✕</button>
    <h2>New Task</h2>
    <form method="POST" action="/add">
      <input type="hidden" name="column" id="modal-column"/>
      <div class="form-group">
        <label>Task Title</label>
        <input type="text" name="title" placeholder="What needs to be done?" required/>
      </div>
      <div class="form-group">
        <label>Due Date</label>
        <input type="date" name="due" required/>
      </div>
      <div class="form-group">
        <label>Priority</label>
        <select name="priority">
          <option value="High">🔴 High</option>
          <option value="Medium" selected>🟠 Medium</option>
          <option value="Low">🟢 Low</option>
        </select>
      </div>
      <div class="modal-actions">
        <button type="submit" class="btn-submit">Create Task</button>
        <button type="button" class="btn-cancel" onclick="closeModal()">Cancel</button>
      </div>
    </form>
  </div>
</div>

<script>
  function openModal(col) {
    document.getElementById('modal-column').value = col;
    document.getElementById('modal').classList.add('active');
    // Set default date to today
    const today = new Date().toISOString().split('T')[0];
    document.querySelector('input[name="due"]').value = today;
    setTimeout(() => document.querySelector('input[name="title"]').focus(), 50);
  }
  function closeModal() {
    document.getElementById('modal').classList.remove('active');
  }
  document.getElementById('modal').addEventListener('click', function(e) {
    if (e.target === this) closeModal();
  });
  document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape') closeModal();
  });
</script>
</body>
</html>
"""

@app.route("/")
def index():
    total = sum(len(v) for v in tasks.values())
    return render_template_string(HTML, tasks=tasks, columns=COLUMNS, total=total)

@app.route("/add", methods=["POST"])
def add_task():
    col = request.form.get("column", "design")
    title = request.form.get("title", "").strip()
    due = request.form.get("due", datetime.today().strftime("%Y-%m-%d"))
    priority = request.form.get("priority", "Medium")
    if title and col in tasks:
        tasks[col].append({
            "id": str(uuid.uuid4()),
            "title": title,
            "due": due,
            "priority": priority,
        })
    return redirect(url_for("index"))

@app.route("/delete/<col>/<task_id>", methods=["POST"])
def delete_task(col, task_id):
    if col in tasks:
        tasks[col] = [t for t in tasks[col] if t["id"] != task_id]
    return redirect(url_for("index"))

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 8000))
    app.run(host="0.0.0.0", port=port)

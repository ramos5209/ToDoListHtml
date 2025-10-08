from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import mysql.connector
from mysql.connector import Error
import os

app = Flask(__name__, static_folder="../static", template_folder="../templates")
app.secret_key = os.environ.get("FLASK_SECRET", "dev-secret-key")  # troque em produção

# Configuração do MySQL - ajuste conforme seu ambiente
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',        # troque para seu usuário MySQL
    'password': '123456',        # troque para sua senha MySQL
    'database': 'todo_app'
}

def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)

# Rota de login (GET mostra formulário / POST valida)
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username = %s AND password = %s", (username, password))
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            return redirect(url_for('index'))
        else:
            return render_template('login.html', error="Usuário ou senha inválidos", username=username)

    # GET
    return render_template('login.html')


# Rota para signup
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        new_username = request.form['new_username']
        new_password = request.form['new_password']

        try:
            # Conexão com o banco de dados
            connection = get_db_connection()
            cursor = connection.cursor()

            # Query SQL para inserir ou atualizar o usuário
            query = """
            INSERT INTO users (username, password)
            VALUES (%s, %s)
            ON DUPLICATE KEY UPDATE username = username;
            """

            # Executa a query
            cursor.execute(query, (new_username, new_password))
            connection.commit()

            # Fechar o cursor e a conexão
            cursor.close()
            connection.close()

        except Error as e:
            print(f"Error: {e}")
            return jsonify({"message": "Error processing your request"}), 500

        return redirect(url_for('login'))  # Redireciona para a página de login após o cadastro
    
    return render_template('signup.html')  # Renderiza o template de cadastro


       
        




# Rota de logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# Página principal (To-Do) - exige login
@app.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('index.html', username=session.get('username'))

# API: obter tarefas do usuário logado
@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    if 'user_id' not in session:
        return jsonify({'error': 'not_authenticated'}), 401

    user_id = session['user_id']
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, task, completed FROM tasks WHERE user_id = %s ORDER BY created_at DESC", (user_id,))
    tasks = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(tasks)

# API: adicionar tarefa
@app.route('/api/tasks', methods=['POST'])
def add_task():
    if 'user_id' not in session:
        return jsonify({'error': 'not_authenticated'}), 401

    data = request.get_json()
    task_text = data.get('task', '').strip()
    if not task_text:
        return jsonify({'error': 'empty_task'}), 400

    user_id = session['user_id']
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO tasks (user_id, task) VALUES (%s, %s)", (user_id, task_text))
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return jsonify({'id': new_id, 'task': task_text, 'completed': 0}), 201

# API: alternar completed
@app.route('/api/tasks/<int:task_id>/toggle', methods=['POST'])
def toggle_task(task_id):
    if 'user_id' not in session:
        return jsonify({'error': 'not_authenticated'}), 401

    user_id = session['user_id']
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    # Confirma que a tarefa pertence ao usuário
    cursor.execute("SELECT completed FROM tasks WHERE id = %s AND user_id = %s", (task_id, user_id))
    row = cursor.fetchone()
    if not row:
        cursor.close(); conn.close()
        return jsonify({'error': 'not_found'}), 404

    new_state = 0 if row['completed'] else 1
    cursor.execute("UPDATE tasks SET completed = %s WHERE id = %s", (new_state, task_id))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({'id': task_id, 'completed': new_state})

# API: deletar tarefa
@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    if 'user_id' not in session:
        return jsonify({'error': 'not_authenticated'}), 401

    user_id = session['user_id']
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks WHERE id = %s AND user_id = %s", (task_id, user_id))
    conn.commit()
    affected = cursor.rowcount
    cursor.close()
    conn.close()
    if affected == 0:
        return jsonify({'error': 'not_found'}), 404
    return jsonify({'deleted': task_id})

if __name__ == '__main__':
    app.run(debug=True)

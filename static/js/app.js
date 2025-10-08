// carregar tarefas e controlar UI
async function loadTasks() {
    const res = await fetch('/api/tasks');
    if (!res.ok) {
        if (res.status === 401) {
            window.location.href = '/login';
        }
        return;
    }
    const tasks = await res.json();
    const list = document.getElementById('task-list');
    list.innerHTML = '';

    tasks.forEach(t => {
        const li = document.createElement('li');
        li.className = t.completed ? 'completed' : '';

        const left = document.createElement('div');
        left.className = 'left';

        const spanText = document.createElement('span');
        spanText.textContent = t.task;
        spanText.className = 'text';

        left.appendChild(spanText);

        const right = document.createElement('div');

        const toggleBtn = document.createElement('button');
        toggleBtn.className = 'small-btn';
        toggleBtn.textContent = t.completed ? 'Desfazer' : 'Concluir';
        toggleBtn.addEventListener('click', async () => {
            await fetch(`/api/tasks/${t.id}/toggle`, { method: 'POST' });
            loadTasks();
        });

        const delBtn = document.createElement('button');
        delBtn.className = 'small-btn';
        delBtn.textContent = 'Excluir';
        delBtn.addEventListener('click', async () => {
            if (!confirm('Excluir essa tarefa?')) return;
            await fetch(`/api/tasks/${t.id}`, { method: 'DELETE' });
            loadTasks();
        });

        right.appendChild(toggleBtn);
        right.appendChild(delBtn);

        li.appendChild(left);
        li.appendChild(right);
        list.appendChild(li);
    });
}

document.getElementById('add-task-btn').addEventListener('click', async () => {
    const input = document.getElementById('task-input');
    const text = input.value.trim();
    if (!text) return;
    await fetch('/api/tasks', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ task: text })
    });
    input.value = '';
    loadTasks();
});

document.getElementById('user-form').addEventListener('submit', function(event) {
    event.preventDefault(); // Evita o envio tradicional do formulário

    // Captura os dados dos inputs
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;

    // Cria o corpo da requisição
    const data = {
        username: username,
        password: password
    };

    // Envia os dados para o servidor via fetch
    fetch('/submit-user', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(data)
    })
    .then(response => response.json())
    .then(result => {
        console.log(result);
        alert(result.message);
    })
    .catch(error => console.error('Error:', error));
});

window.addEventListener('load', loadTasks);

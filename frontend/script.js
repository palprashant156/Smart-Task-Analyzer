const taskManager = new TaskManager();
let currentTasks = [];
let analysisResults = null;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    setupEventListeners();
    setDefaultDueDate();
});

function setupEventListeners() {
    // Tab switching
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', switchTab);
    });

    // Form submissions
    document.getElementById('single-task-form').addEventListener('submit', handleAddTask);
    document.getElementById('bulk-upload-btn').addEventListener('click', handleBulkUpload);

    // Analyze button
    document.getElementById('analyze-btn').addEventListener('click', handleAnalyze);

    // Strategy radio buttons
    document.querySelectorAll('input[name="strategy"]').forEach(radio => {
        radio.addEventListener('change', handleStrategyChange);
    });

    // Filter buttons
    document.querySelectorAll('.filter-btn').forEach(btn => {
        btn.addEventListener('click', handleFilter);
    });

    // Export button
    document.getElementById('export-btn').addEventListener('click', handleExport);

    // Importance range
    document.getElementById('importance').addEventListener('input', (e) => {
        document.getElementById('importance-value').textContent = e.target.value;
    });
}

function setDefaultDueDate() {
    const tomorrow = new Date();
    tomorrow.setDate(tomorrow.getDate() + 1);
    document.getElementById('due_date').valueAsDate = tomorrow;
}

function switchTab(e) {
    const tabName = e.target.dataset.tab;

    // Update buttons
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    e.target.classList.add('active');

    // Update content
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.remove('active');
    });
    document.getElementById(`${tabName}-tab`).classList.add('active');
}

function handleAddTask(e) {
    e.preventDefault();

    const formData = new FormData(e.target);
    const task = taskManager.createTaskFromForm(formData);

    // Validate
    const errors = taskManager.validateTask(task);
    if (errors.length > 0) {
        Toast.error(errors.join(', '));
        return;
    }

    // Add to list
    task.id = currentTasks.length;
    currentTasks.push(task);

    Toast.success(`✅ Task "${task.title}" added!`);

    // Reset form
    e.target.reset();
    setDefaultDueDate();

    updateTaskCount();
}

function handleBulkUpload() {
    const jsonInput = document.getElementById('json-input').value;

    if (!jsonInput.trim()) {
        Toast.error('Please paste JSON data');
        return;
    }

    try {
        const tasks = taskManager.validateJSON(jsonInput);

        // Add ID to each task
        tasks.forEach((task, idx) => {
            task.id = currentTasks.length + idx;
        });

        currentTasks = [...currentTasks, ...tasks];

        Toast.success(`✅ ${tasks.length} task(s) imported!`);

        // Clear input
        document.getElementById('json-input').value = '';
        updateTaskCount();
    } catch (error) {
        Toast.error(error.message);
    }
}

function handleAnalyze(e) {
    if (currentTasks.length === 0) {
        Toast.error('Please add at least one task');
        return;
    }

    const strategy = document.querySelector('input[name="strategy"]:checked').value;

    const btn = e.target;
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span> Analyzing...';

    taskManager.analyzeTasks(currentTasks, strategy)
        .then(result => {
            analysisResults = result;
            displayResults(result);
            Toast.success('✅ Analysis complete!');
        })
        .catch(error => {
            Toast.error(`Analysis failed: ${error.message}`);
        })
        .finally(() => {
            btn.disabled = false;
            btn.innerHTML = '🚀 Analyze Tasks';
        });
}

function displayResults(result) {
    const outputSection = document.getElementById('output-section');
    outputSection.style.display = 'block';

    // Scroll to results
    outputSection.scrollIntoView({ behavior: 'smooth' });

    // Show warnings
    if (result.warnings && result.warnings.length > 0) {
        displayWarnings(result.warnings);
    } else {
        document.getElementById('warnings-container').style.display = 'none';
    }

    // Show circular dependencies
    if (result.circular_dependencies && result.circular_dependencies.length > 0) {
        displayCircularDependencies(result.circular_dependencies);
    } else {
        document.getElementById('circular-deps-container').style.display = 'none';
    }

    // Display suggestions
    displaySuggestions(result.tasks);

    // Display all tasks
    displayAllTasks(result.tasks);

    // Display Eisenhower matrix
    displayEisenhowerMatrix(result.tasks);
}

function displayWarnings(warnings) {
    const container = document.getElementById('warnings-container');
    const list = document.getElementById('warnings-list');

    list.innerHTML = '';
    warnings.forEach(warning => {
        const li = document.createElement('li');
        li.textContent = warning;
        list.appendChild(li);
    });

    container.style.display = 'block';
}

function displayCircularDependencies(deps) {
    const container = document.getElementById('circular-deps-container');
    const list = document.getElementById('circular-deps-list');

    list.innerHTML = '';
    deps.forEach(dep => {
        const li = document.createElement('li');
        li.textContent = `Task ${dep.from} → Task ${dep.to} (circular)`;
        list.appendChild(li);
    });

    container.style.display = 'block';
}

function displaySuggestions(tasks) {
    const suggestionsContainer = document.getElementById('suggestions-list');
    suggestionsContainer.innerHTML = '';

    const topTasks = tasks.slice(0, 3);

    topTasks.forEach((task, idx) => {
        const card = createTaskCard(task);
        card.style.borderLeft = '4px solid var(--success)';
        suggestionsContainer.appendChild(card);
    });
}

function displayAllTasks(tasks) {
    const tasksList = document.getElementById('tasks-list');
    tasksList.innerHTML = '';

    tasks.forEach(task => {
        const card = createTaskCard(task);
        tasksList.appendChild(card);
    });
}

function createTaskCard(task) {
    const card = document.createElement('div');
    card.className = `task-card ${PriorityUtils.getPriorityClass(task.score)}`;

    const relativeDate = DateUtils.getRelativeDate(task.due_date);
    const formattedDate = DateUtils.formatDate(task.due_date);

    card.innerHTML = `
        <div class="task-header">
            <div>
                <div class="task-title">${escapeHtml(task.title)}</div>
                <span class="task-priority ${PriorityUtils.getPriorityClass(task.score)}">
                    ${PriorityUtils.getPriorityEmoji(task.priority_level)} ${task.priority_level}
                </span>
            </div>
            <div class="task-score">${task.score.toFixed(1)}</div>
        </div>

        <div class="task-explanation">${escapeHtml(task.explanation)}</div>

        <div class="task-details">
            <div class="task-detail">
                <span class="task-detail-label">📅 Due:</span>
                <span>${formattedDate}<br><small>${relativeDate}</small></span>
            </div>
            <div class="task-detail">
                <span class="task-detail-label">⏱️ Hours:</span>
                <span>${task.estimated_hours}h</span>
            </div>
            <div class="task-detail">
                <span class="task-detail-label">⭐ Importance:</span>
                <span>${task.importance}/10</span>
            </div>
            <div class="task-detail">
                <span class="task-detail-label">🔗 Dependencies:</span>
                <span>${task.dependencies ? task.dependencies.length : 0}</span>
            </div>
        </div>
    `;

    return card;
}

function displayEisenhowerMatrix(tasks) {
    const section = document.getElementById('eisenhower-section');
    section.style.display = 'block';

    // Clear quadrants
    for (let i = 1; i <= 4; i++) {
        document.getElementById(`quad-${i}`).innerHTML = '';
    }

    // Distribute tasks
    tasks.forEach(task => {
        const quadrant = PriorityUtils.categorizeForEisenhower(task);
        const quadDiv = document.getElementById(`quad-${quadrant}`);

        const taskDiv = document.createElement('div');
        taskDiv.className = 'quad-task';
        taskDiv.innerHTML = `
            <strong>${escapeHtml(task.title)}</strong>
            <br>
            <small>Score: ${task.score.toFixed(1)}</small>
        `;

        quadDiv.appendChild(taskDiv);
    });
}

function handleFilter(e) {
    const filter = e.target.dataset.filter;

    // Update active button
    document.querySelectorAll('.filter-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    e.target.classList.add('active');

    // Filter tasks
    const taskCards = document.querySelectorAll('#tasks-list .task-card');
    taskCards.forEach(card => {
        if (filter === 'all') {
            card.style.display = 'block';
        } else {
            const priority = card.className.split(' ')[1];
            card.style.display = priority === filter ? 'block' : 'none';
        }
    });
}

function handleStrategyChange() {
    // Re-analyze if we have results
    if (currentTasks.length > 0) {
        handleAnalyze({ target: { disabled: false } });
    }
}

function handleExport() {
    if (!analysisResults) {
        Toast.error('Please analyze tasks first');
        return;
    }

    taskManager.exportAsJSON(analysisResults.tasks);
    Toast.success('✅ Exported as JSON');
}

function updateTaskCount() {
    // Could show task count somewhere if needed
}

function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}

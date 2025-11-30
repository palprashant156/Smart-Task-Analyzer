// Utility functions

class TaskManager {
    constructor() {
        this.tasks = [];
        this.apiUrl = 'http://localhost:8000/api';
    }

    async analyzeTasks(tasks, strategy) {
        try {
            const response = await fetch(`${this.apiUrl}/tasks/analyze/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    tasks,
                    strategy
                })
            });

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || 'Analysis failed');
            }

            return await response.json();
        } catch (error) {
            throw error;
        }
    }

    async getSuggestions(tasks, strategy) {
        try {
            const response = await fetch(`${this.apiUrl}/tasks/suggest/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    tasks,
                    strategy
                })
            });

            if (!response.ok) {
                throw new Error('Failed to get suggestions');
            }

            return await response.json();
        } catch (error) {
            throw error;
        }
    }

    validateTask(task) {
        const errors = [];

        if (!task.title || task.title.trim() === '') {
            errors.push('Title is required');
        }

        if (!task.due_date) {
            errors.push('Due date is required');
        }

        if (task.estimated_hours < 0.5) {
            errors.push('Estimated hours must be at least 0.5');
        }

        if (task.importance < 1 || task.importance > 10) {
            errors.push('Importance must be between 1 and 10');
        }

        return errors;
    }

    createTaskFromForm(formData) {
        return {
            title: formData.get('title'),
            description: formData.get('description') || null,
            due_date: formData.get('due_date'),
            estimated_hours: parseFloat(formData.get('estimated_hours')),
            importance: parseInt(formData.get('importance')),
            dependencies: []
        };
    }

    validateJSON(jsonStr) {
        try {
            const parsed = JSON.parse(jsonStr);
            if (!Array.isArray(parsed)) {
                throw new Error('Input must be a JSON array');
            }
            return parsed;
        } catch (error) {
            throw new Error(`Invalid JSON: ${error.message}`);
        }
    }

    exportAsJSON(tasks) {
        const dataStr = JSON.stringify(tasks, null, 2);
        const dataBlob = new Blob([dataStr], { type: 'application/json' });
        const url = URL.createObjectURL(dataBlob);
        const link = document.createElement('a');
        link.href = url;
        link.download = `tasks_${new Date().getTime()}.json`;
        link.click();
    }
}

// Toast notifications
class Toast {
    static show(message, type = 'info') {
        const toast = document.getElementById('toast');
        toast.textContent = message;
        toast.className = `toast show ${type}`;

        setTimeout(() => {
            toast.classList.remove('show');
        }, 3000);
    }

    static success(message) {
        this.show(message, 'success');
    }

    static error(message) {
        this.show(message, 'error');
    }

    static warning(message) {
        this.show(message, 'warning');
    }
}

// Date utilities
class DateUtils {
    static getTodayDate() {
        const today = new Date();
        return today.toISOString().split('T')[0];
    }

    static getDaysUntil(dateStr) {
        const date = new Date(dateStr);
        const today = new Date();
        today.setHours(0, 0, 0, 0);
        date.setHours(0, 0, 0, 0);

        const diff = date - today;
        return Math.ceil(diff / (1000 * 60 * 60 * 24));
    }

    static formatDate(dateStr) {
        const date = new Date(dateStr);
        return date.toLocaleDateString('en-US', {
            month: 'short',
            day: 'numeric',
            year: 'numeric'
        });
    }

    static getRelativeDate(dateStr) {
        const daysUntil = this.getDaysUntil(dateStr);

        if (daysUntil < 0) {
            return `Overdue by ${Math.abs(daysUntil)} day(s)`;
        } else if (daysUntil === 0) {
            return 'Due today';
        } else if (daysUntil === 1) {
            return 'Due tomorrow';
        } else if (daysUntil <= 7) {
            return `Due in ${daysUntil} day(s)`;
        } else if (daysUntil <= 30) {
            return `Due in ${Math.ceil(daysUntil / 7)} week(s)`;
        } else {
            return `Due in ${Math.ceil(daysUntil / 30)} month(s)`;
        }
    }
}

// Priority utilities
class PriorityUtils {
    static getPriorityClass(score) {
        if (score >= 30) return 'critical';
        if (score >= 20) return 'high';
        if (score >= 10) return 'medium';
        return 'low';
    }

    static getPriorityEmoji(level) {
        const map = {
            'critical': '🔴',
            'high': '🟠',
            'medium': '🟡',
            'low': '🟢'
        };
        return map[level] || '○';
    }

    static categorizeForEisenhower(task) {
        const daysUntil = DateUtils.getDaysUntil(task.due_date);
        const isUrgent = daysUntil <= 3;
        const isImportant = task.importance >= 7;

        if (isUrgent && isImportant) return 1; // Do First
        if (!isUrgent && isImportant) return 2; // Schedule
        if (isUrgent && !isImportant) return 3; // Delegate
        return 4; // Eliminate
    }
}

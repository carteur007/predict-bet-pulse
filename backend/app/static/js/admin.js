// Modal functionality
const modal = document.getElementById('addRoleModal');
const addRoleBtn = document.getElementById('addRoleBtn');
const cancelBtn = document.getElementById('cancelBtn');
const closeBtn = document.querySelector('.close');
const roleForm = document.getElementById('roleForm');
/*
addRoleBtn.addEventListener('click', () => {
    modal.style.display = 'flex';
});

const closeModal = () => {
    modal.style.display = 'none';
};

cancelBtn.addEventListener('click', closeModal);
closeBtn.addEventListener('click', closeModal);


roleForm.addEventListener('submit', (e) => {
    e.preventDefault();
    alert('Rôle créé avec succès!');
    closeModal();
});

#Toggle sidebar on mobile
const menuToggle = document.querySelector('.menu-toggle');
const sidebar = document.querySelector('.sidebar');

menuToggle.addEventListener('click', () => {
    if (sidebar.style.width === '0px' || !sidebar.style.width) {
        sidebar.style.width = '250px';
    } else {
        sidebar.style.width = '0';
    }
});*/

window.addEventListener('click', (e) => {
    if (e.target === modal) {
        closeModal();
    }
});
// Menu mobile
document.querySelector('.menu-toggle').addEventListener('click', function () {
    const sidebar = document.querySelector('.sidebar');
    sidebar.style.width = sidebar.style.width === '0px' ? '250px' : '0px';
});

// Gestion des modals
function openModal(modalId) {
    document.getElementById(modalId).style.display = 'flex';
}

function closeModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
}

// Fermer les modals en cliquant à l'extérieur
window.onclick = function (event) {
    const modals = document.getElementsByClassName('modal');
    for (let modal of modals) {
        if (event.target === modal) {
            modal.style.display = 'none';
        }
    }
};
// Gestion des formulaires
document.addEventListener('DOMContentLoaded', function () {
    // Gestion des formulaires de modals
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function (e) {
            e.preventDefault();
            // Simulation de succès
            alert('Opération réussie!');
            const modalId = this.closest('.modal').id;
            closeModal(modalId);
        });
    });

    // Gestion des boutons d'action
    const actionButtons = document.querySelectorAll('.action-btn');
    actionButtons.forEach(button => {
        button.addEventListener('click', function () {
            if (this.classList.contains('edit-btn')) {
                alert('Modification en cours...');
            } else if (this.classList.contains('delete-btn')) {
                if (confirm('Êtes-vous sûr de vouloir supprimer cet élément?')) {
                    alert('Élément supprimé avec succès!');
                }
            }
        });
    });
});

5.

// Simple interactivity for demonstration
document.querySelectorAll('.action-btn').forEach(button => {
    button.addEventListener('click', function () {
        if (this.classList.contains('edit-btn')) {
            alert('Modification du rôle...');
        } else if (this.classList.contains('delete-btn')) {
            if (confirm('Êtes-vous sûr de vouloir supprimer ce rôle?')) {
                alert('Rôle supprimé avec succès!');
            }
        }
    });
})
    ;

document.addEventListener("DOMContentLoaded", function () {
    function getCSRFToken() {
        const tokenElement = document.querySelector('[name=csrfmiddlewaretoken]');
        return tokenElement ? tokenElement.value : '';
    }

    async function fetchWithTimeout(url, data, timeout = 10000) {
        const controller = new AbortController();
        const id = setTimeout(() => controller.abort(), timeout);
        data.signal = controller.signal;

        try {
            const response = await fetch(url, data);
            clearTimeout(id);
            return response;
        } catch (error) {
            clearTimeout(id);
            throw error;
        }
    }
    
    const confirmLeaveTeamModal = document.getElementById('confirmLeaveTeamModal');
    if (!confirmLeaveTeamModal) return;

    const confirmLeaveTeamBtn = document.getElementById('confirmLeaveTeamBtn');
    if (!confirmLeaveTeamBtn) return;

    let currentLeaveTeamButton = null;

    confirmLeaveTeamModal.addEventListener('show.bs.modal', function(e) {
        currentLeaveTeamButton = e.relatedTarget;
        const teamName = currentLeaveTeamButton.getAttribute('data-team-name');
        document.getElementById('confirmLeaveTeamModalMessage').textContent = gettext('Вы уверены что хотите покинуть команду "%s"?').replace("%s", teamName);
    });

    confirmLeaveTeamBtn.addEventListener('click', async function(e) {
        e.preventDefault();
        const teamSlug = currentLeaveTeamButton.getAttribute('data-team-slug');
        const url = currentLeaveTeamButton.getAttribute('data-url');
        if (!url) return;

        const modalButtons = confirmLeaveTeamModal.querySelectorAll('button');
        if (!modalButtons) return;

        const spinner = document.createElement('div');
        spinner.classList.add('spinner-border', 'spinner-border-sm', 'text-dark', 'ms-2');
        spinner.setAttribute('role', 'status');
        confirmLeaveTeamBtn.appendChild(spinner);
        modalButtons.forEach(button => button.setAttribute('disabled', true));

        try {
            const response = await fetchWithTimeout(url, {
                method: 'POST',
                headers: {
                    "X-Requested-With": "XMLHttpRequest",
                    "X-CSRFToken": getCSRFToken(),
                },
                body: JSON.stringify({  }),
            }, 10000)
            
            const data = await response.json();

            if (response.status === 429) {
                show429WarningModal(data.message || gettext("Слишком частые запросы. Попробуйте снова через несколько минут."));
                return;
            }

            if (!response.ok) {
                throw new Error(gettext('Ошибка сети: %s').replace('%s', response.status));
            }

            if (data.success) {
                $('#team-row-' + teamSlug).fadeOut(800, function() {
                    $(this).remove();
                });
                bootstrap.Modal.getInstance(confirmLeaveTeamModal).hide();
                document.getElementById('warningMessage').textContent = data.message;
                const warningModal = new bootstrap.Modal(document.getElementById('warningModal'));
                warningModal.show();
            } else {
                bootstrap.Modal.getInstance(confirmLeaveTeamModal).hide();
                document.getElementById('warningMessage').textContent = data.message;
                const warningModal = new bootstrap.Modal(document.getElementById('warningModal'));
                warningModal.show();
            }
        } catch (error) {
            console.error(gettext("Ошибка при отправке запроса:"), error);

            let errorMessage;
            if (error.name === "AbortError") {
                errorMessage = gettext("Превышено время ожидания ответа от сервера. Попробуйте позже.");
            } else {
                errorMessage = gettext("Ошибка. Попробуйте позже.");
            }

            bootstrap.Modal.getInstance(confirmLeaveTeamModal).hide();
            document.getElementById('warningMessage').textContent = errorMessage;
            const warningModal = new bootstrap.Modal(document.getElementById('warningModal'));
            warningModal.show();
        } finally {
            confirmLeaveTeamBtn.removeChild(spinner);
            modalButtons.forEach(button => button.removeAttribute('disabled'));
        }
    });
});



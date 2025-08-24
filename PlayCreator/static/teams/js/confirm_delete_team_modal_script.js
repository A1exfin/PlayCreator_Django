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

    const confirmDeleteTeamBtn = document.getElementById('confirmDeleteTeamBtn');
    if (!confirmDeleteTeamBtn) return;

    const confirmDeleteTeamModal = document.getElementById('confirmDeleteTeamModal');
    if (!confirmDeleteTeamModal) return;

    let currentDeleteTeamBtn = null;

    confirmDeleteTeamModal.addEventListener('show.bs.modal', function(e) {
        currentDeleteTeamBtn = e.relatedTarget;
        const teamName = currentDeleteTeamBtn.getAttribute('data-team-name');
        document.getElementById('confirmDeleteTeamModalMessage').textContent = gettext('Вы уверены что хотите расформировать команду "%s"?').replace("%s", teamName);
    });

    confirmDeleteTeamBtn.addEventListener('click', async function(e) {
        e.preventDefault();
        const url = currentDeleteTeamBtn.getAttribute('data-url');
        if (!url) return;

        const modalButtons = confirmDeleteTeamModal.querySelectorAll('button');
        if (!modalButtons) return;

        const spinner = document.createElement('div');
        spinner.classList.add('spinner-border', 'spinner-border-sm', 'text-dark', 'ms-2');
        spinner.setAttribute('role', 'status');
        confirmDeleteTeamBtn.appendChild(spinner);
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

            if (response.status === 302) {
                location.href = data.redirect_url;
            }

            if (!response.ok) {
                throw new Error(gettext('Ошибка сети: %s').replace('%s', response.status));
            }

            if (data.success) {
                bootstrap.Modal.getInstance(confirmDeleteTeamModal).hide();
                document.getElementById('warningMessage').textContent = data.message;
                const warningModal = new bootstrap.Modal(document.getElementById('warningModal'));
                warningModal.show();
                await sleep(1000);
                location.href = data.redirect_url;
            } else {
                bootstrap.Modal.getInstance(confirmDeleteTeamModal).hide();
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
            
            bootstrap.Modal.getInstance(confirmDeleteTeamModal).hide();
            document.getElementById('warningMessage').textContent = errorMessage;
            const warningModal = new bootstrap.Modal(document.getElementById('warningModal'));
            warningModal.show();
        } finally {
            confirmDeleteTeamBtn.removeChild(spinner);
            modalButtons.forEach(button => button.removeAttribute('disabled'));
        }
    });
});



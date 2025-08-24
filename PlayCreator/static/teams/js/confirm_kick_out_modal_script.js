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
    
    const confirmKickOutModal = document.getElementById('confirmKickOutModal');
    if (!confirmKickOutModal) return;

    const confirmKickOutBtn = document.getElementById('confirmKickOutBtn');
    if (!confirmKickOutBtn) return;

    let currentKickOutBtn = null;

    confirmKickOutModal.addEventListener('show.bs.modal', function(e) {
        currentKickOutBtn = e.relatedTarget;
        const kickedUserName = currentKickOutBtn.getAttribute('data-username');
        document.getElementById('confirmKickOutModalMessage').textContent = gettext("Вы уверены что хотите исключить игрока %s из команды?").replace("%s", kickedUserName);
    });

    confirmKickOutBtn.addEventListener('click', async function(e) {
        e.preventDefault();
        const profileSlug = currentKickOutBtn.getAttribute('data-profile-slug');
        const url = currentKickOutBtn.getAttribute('data-url');
        if (!url) return;

        const modalButtons = confirmKickOutModal.querySelectorAll('button');
        if (!modalButtons) return;

        const spinner = document.createElement('div');
        spinner.classList.add('spinner-border', 'spinner-border-sm', 'text-dark', 'ms-2');
        spinner.setAttribute('role', 'status');
        confirmKickOutBtn.appendChild(spinner);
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
                $('#player-row-' + profileSlug).fadeOut(800, function() {
                    $(this).remove();
                });
                bootstrap.Modal.getInstance(confirmKickOutModal).hide();
                document.getElementById('warningMessage').textContent = data.message;
                const warningModal = new bootstrap.Modal(document.getElementById('warningModal'));
                warningModal.show();
            } else {
                bootstrap.Modal.getInstance(confirmKickOutModal).hide();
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

            bootstrap.Modal.getInstance(confirmKickOutModal).hide();
            document.getElementById('warningMessage').textContent = errorMessage;
            const warningModal = new bootstrap.Modal(document.getElementById('warningModal'));
            warningModal.show();
        } finally {
            confirmKickOutBtn.removeChild(spinner);
            modalButtons.forEach(button => button.removeAttribute('disabled'));
        }
    });
});



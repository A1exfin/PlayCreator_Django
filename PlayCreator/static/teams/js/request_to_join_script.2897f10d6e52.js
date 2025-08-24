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

    const sendRequestBtn = document.getElementById('sendRequestBtn');
    if (!sendRequestBtn) return;

    sendRequestBtn.addEventListener('click', async function(e) {
        e.preventDefault();
        const url = sendRequestBtn.getAttribute('data-url');
        if (!url) return;

        const spinner = document.createElement('div');
        spinner.classList.add('spinner-border', 'spinner-border-sm', 'text-dark', 'ms-2');
        spinner.setAttribute('role', 'status');
        sendRequestBtn.appendChild(spinner);
        sendRequestBtn.setAttribute('disabled', true);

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
                const successMessageContainer = document.createElement('div');
                successMessageContainer.classList.add('alert', 'alert-dark', 'col-4', 'my-1', 'p-2');
                const successMessage = document.createElement('p');
                successMessage.classList.add('m-0');
                successMessage.textContent = gettext('Ваша заявка на рассмотрении');
                successMessageContainer.appendChild(successMessage);
                sendRequestBtn.replaceWith(successMessageContainer);
                document.getElementById('warningMessage').textContent = data.message;
                const warningModal = new bootstrap.Modal(document.getElementById('warningModal'));
                warningModal.show();
            } else {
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

            document.getElementById('warningMessage').textContent = errorMessage;
            const warningModal = new bootstrap.Modal(document.getElementById('warningModal'));
            warningModal.show();
        } finally {
            sendRequestBtn.removeChild(spinner);
            sendRequestBtn.removeAttribute('disabled');
        }
    });
});



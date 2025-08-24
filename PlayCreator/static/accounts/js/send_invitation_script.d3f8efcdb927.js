document.addEventListener("DOMContentLoaded", function() {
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

    const modalButtons = document.getElementById('inviteModal').querySelectorAll('button');
    if (!modalButtons.length) return;

    const sendInvitationButtons = document.querySelectorAll('.invite-btn');
    if (!sendInvitationButtons.length) return;

    sendInvitationButtons.forEach((button) => {
        button.addEventListener('click', async function() {
            const sendInvitationButton = this;
            const url = sendInvitationButton.getAttribute('data-url');
            if (!url) return;

            const spinner = document.createElement('div');
            spinner.classList.add('spinner-border', 'spinner-border-sm', 'text-dark', 'ms-2');
            spinner.setAttribute('role', 'status');
            sendInvitationButton.appendChild(spinner);
            modalButtons.forEach((btn) => btn.setAttribute('disabled', true));

            try {
                const response = await fetchWithTimeout(url, {
                    method: 'POST',
                    headers: {
                        "X-Requested-With": "XMLHttpRequest",
                        "X-CSRFToken": getCSRFToken(),
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({}),
                }, 10000);

                document.querySelectorAll(".error-message").forEach((el) => el.remove());

                const data = await response.json();

                if (response.status === 429) {
                    show429WarningModal(data.message || gettext("Слишком частые запросы. Попробуйте снова через несколько минут."));
                }

                if (!response.ok) {
                    throw new Error(gettext('Ошибка сети: %s').replace('%s', response.status));
                }

                if (data.success) {
                    const messageElement = document.createElement("p");
                    messageElement.classList.add("text-primary-emphasis", "m-0");
                    messageElement.textContent = data.message;
                    sendInvitationButton.replaceWith(messageElement);
                } else {
                    const errorElement = document.createElement("div");
                    errorElement.classList.add("alert", "alert-danger", "error-message");
                    errorElement.textContent = data.message;
                    const errorsContainer = document.getElementById("inviteModalErrors");
                    errorsContainer.append(errorElement);
                }

            } catch (error) {
                document.querySelectorAll(".error-message").forEach((el) => el.remove());

                console.error(gettext("Ошибка при отправке запроса:"), error);

                let errorMessage;
                if (error.name === "AbortError") {
                    errorMessage = gettext("Превышено время ожидания ответа от сервера. Попробуйте позже.");
                } else {
                    errorMessage = gettext("Ошибка. Попробуйте позже.");
                }

                const errorsContainer = document.getElementById("inviteModalErrors");
                if (errorsContainer) {
                    const errorElement = document.createElement("div");
                    errorElement.classList.add("alert", "alert-danger", "error-message");
                    errorElement.textContent = errorMessage;
                    errorsContainer.append(errorElement);
                }
            } finally {
                sendInvitationButton.removeChild(spinner);
                modalButtons.forEach((btn) => btn.removeAttribute('disabled'));
            }
        });
    });
});
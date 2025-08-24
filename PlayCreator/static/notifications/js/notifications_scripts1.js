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

    const notificationsDropDownButton = document.getElementById('notificationsDropDownButton');
    const notificationsDropdownMenu = document.getElementById('notificationsDropdownMenu');
    const notificationsDropDownCountBudge = document.getElementById('notificationsDropDownCountBudge');
    let notificationsCountDropDown = parseInt(notificationsDropDownCountBudge?.textContent || '0', 10);

    const notificationsOffcanvasButton = document.getElementById('notificationsOffcanvasButton');
    const notificationsOffcanvas = document.getElementById('notificationsOffcanvas');
    const notificationsOffcanvasCountBudge = document.getElementById('notificationsOffcanvasCountBudge');
    let notificationsCountOffcanvas = parseInt(notificationsOffcanvasCountBudge?.textContent || '0', 10);

    let isLoaded = false;

    async function loadNotifications(targetElement, count, url) {
        const tempContainer = document.createElement('div');
        tempContainer.classList.add('d-flex', 'justify-content-center', 'align-items-center', 'p-5');
        if (count <= 0) {
            targetElement.innerHTML = '';
            const noNotificationsMessage = document.createElement('p');
            noNotificationsMessage.textContent = gettext('Нет новых уведомлений');
            tempContainer.appendChild(noNotificationsMessage);
            targetElement.appendChild(tempContainer);
            return;
        }

        if (isLoaded) return;
        
        targetElement.innerHTML = '';
        const loadSpinner = document.createElement('div');
        loadSpinner.classList.add('spinner-border', 'text-primary', 'p-4');
        loadSpinner.setAttribute('role', 'status');
        tempContainer.appendChild(loadSpinner);
        targetElement.appendChild(tempContainer);
        notificationsDropDownButton.setAttribute('disabled', true);
        notificationsOffcanvasButton.setAttribute('disabled', true);

        try {
            const response = await fetchWithTimeout(url, {
                headers: {
                    "X-Requested-With": "XMLHttpRequest",
                }
            });
            
            if (response.status === 429) {
                show429WarningModal(data.message || gettext("Слишком частые запросы. Попробуйте снова через несколько минут."));
                return;
            }

            if (!response.ok) {
                throw new Error(gettext('Ошибка сети: %s').replace('%s', response.status));
            }

            const data = await response.json();
            targetElement.innerHTML = data.notifications_html;

            attachNotificationHandlers();

            isLoaded = true;
        } catch (error) {
            isLoaded = true;

            let errorMessage;
            if (error.name === "AbortError") {
                errorMessage = gettext("Превышено время ожидания ответа от сервера. Попробуйте позже.");
            } else {
                errorMessage = gettext("Ошибка. Попробуйте позже.");
            }

            console.error(gettext('Ошибка при загрузке списка уведомлений:'), error);

            document.getElementById('warningMessage').textContent = errorMessage;
            const warningModal = new bootstrap.Modal(document.getElementById('warningModal'));
            warningModal.show();


            tempContainer.textContent = errorMessage;
        } finally {
            tempContainer.removeChild(loadSpinner);
            notificationsDropDownButton.removeAttribute('disabled');
            notificationsOffcanvasButton.removeAttribute('disabled');
        }
    }

    function attachNotificationHandlers() {
        const handlers = {
            '.accept-invite-btn': gettext('Приглашение принято'),
            '.decline-invite-btn': gettext('Приглашение отклонено'),
            '.accept-request-btn': gettext('Заявка одобрена'),
            '.decline-request-btn': gettext('Заявка отклонена'),
            '.review-info-notification-btn': gettext('Просмотрено')
        };

        Object.entries(handlers).forEach(([selector, successMessage]) => {
            document.querySelectorAll(selector).forEach(button => {
                button.addEventListener('click', function() {
                    handleNotificationAction(this, successMessage);
                });
            });
        });
    }

    async function handleNotificationAction(button, successMessage) {
        const notificationContainer = button.closest('.notification-container');
        const notificationButtonsContainer = button.closest('.buttons-container');
        const buttonsInContainer = notificationButtonsContainer?.querySelectorAll('button') || [];
        const url = button.getAttribute('data-url');

        const spinner = document.createElement('div');
        spinner.classList.add('spinner-border', 'spinner-border-sm', 'text-dark', 'ms-2');
        spinner.setAttribute('role', 'status');
        button.appendChild(spinner);
        buttonsInContainer.forEach(btn => btn.setAttribute('disabled', true));

        const dataAttributes = {};
        Array.from(button.attributes).forEach(attr => {
            if (attr.name.startsWith("data-") && attr.name !== "data-url") {
                dataAttributes[attr.name.slice(5)] = attr.value;
            }
        });

        try {
            const response = await fetchWithTimeout(url, {
                method: "POST",
                headers: {
                    "X-Requested-With": "XMLHttpRequest",
                    "Content-Type": "application/json",
                    "X-CSRFToken": getCSRFToken(),
                },
                body: JSON.stringify(dataAttributes),
            });

            if (response.status === 429) {
                show429WarningModal(data.message || gettext("Слишком частые запросы. Попробуйте снова через несколько минут."));
                return;
            }

            if (!response.ok) {
                throw new Error(gettext('Ошибка сети: %s').replace('%s', response.status));
            }

            const data = await response.json();

            if (data.success) {
                if (notificationButtonsContainer) {
                    notificationButtonsContainer.innerHTML = successMessage;
                }

                $(notificationContainer).fadeOut(800, function() {
                    $(this).remove();
                });

                updateNotificationsCount();
            } else {
                document.getElementById('warningMessage').textContent = data.message;
                const warningModal = new bootstrap.Modal(document.getElementById('warningModal'));
                warningModal.show();
            }
        } catch (error) {
            let errorMessage;
            if (error.name === "AbortError") {
                errorMessage = gettext("Превышено время ожидания ответа от сервера. Попробуйте позже.");
            } else {
                errorMessage = gettext("Ошибка. Попробуйте позже.");
            }

            console.error(gettext('Ошибка:'), error);

            document.getElementById('warningMessage').textContent = errorMessage;
            const warningModal = new bootstrap.Modal(document.getElementById('warningModal'));
            warningModal.show();
       } finally {
            button.removeChild(spinner);
            buttonsInContainer.forEach(btn => btn.removeAttribute('disabled'));
       }
    }

    function updateNotificationsCount() {
        notificationsCountDropDown = Math.max(0, notificationsCountDropDown - 1);
        notificationsCountOffcanvas = Math.max(0, notificationsCountOffcanvas - 1);

        [notificationsDropDownCountBudge, notificationsOffcanvasCountBudge].forEach(el => {
            if (el) el.textContent = Math.min(notificationsCountDropDown, notificationsCountOffcanvas);
        });

        const updateBadgeState = (button, countBadge, count) => {
            if (count <= 0 && button && countBadge) {
                const icon = button.firstElementChild;
                if (icon) {
                    icon.classList.remove("text-success");
                    icon.classList.add("text-secondary-emphasis");
                }
                countBadge.classList.remove("bg-danger");
                countBadge.classList.add("bg-success");
            }
        };
        updateBadgeState(notificationsDropDownButton, notificationsDropDownCountBudge, notificationsCountDropDown);
        updateBadgeState(notificationsOffcanvasButton, notificationsOffcanvasCountBudge, notificationsCountOffcanvas);
    }



    if (notificationsDropDownButton && notificationsDropdownMenu) {
        notificationsDropDownButton.addEventListener('click', () => {
            const loadUrl = notificationsDropDownButton.getAttribute('data-url');
            loadNotifications(notificationsDropdownMenu, notificationsCountDropDown, loadUrl);
        });
    }

    if (notificationsOffcanvasButton && notificationsOffcanvas) {
        notificationsOffcanvasButton.addEventListener('click', () => {
            const loadUrl = notificationsOffcanvasButton.getAttribute('data-url');
            loadNotifications(notificationsOffcanvas, notificationsCountOffcanvas, loadUrl);
        });
    }
});
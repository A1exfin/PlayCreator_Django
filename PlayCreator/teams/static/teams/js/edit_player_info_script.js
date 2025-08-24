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
    
    const editPlayerInfoModal = document.getElementById('editPlayerInfoModal');
    if (!editPlayerInfoModal) return;

    const editPlayerInfoModalButtons = editPlayerInfoModal.querySelectorAll('button');
    if (!editPlayerInfoModalButtons.length) return;

    const editPlayerInfoForm = document.getElementById('editPlayerInfoForm');
    if (!editPlayerInfoForm) return;

    const playerInfoSaveChangesButton = document.getElementById('playerInfoSaveChangesButton');
    if (!playerInfoSaveChangesButton) return;

    const confirmNewHeadModal = document.getElementById('confirmNewHeadModal');
    if (confirmNewHeadModal) {
        confirmNewHeadModalButtons = confirmNewHeadModal.querySelectorAll('button');
        confirmNewHeadButton = document.getElementById('confirmNewHeadButton');

    }
    
    let currentEditPlayerInfoBtn = null;
    let currentUrl = null;
    let currentFormData = null;

    editPlayerInfoModal.addEventListener('show.bs.modal', async function(e) {
        e.preventDefault;
        editPlayerInfoForm.innerHTML = '';
        currentEditPlayerInfoBtn = e.relatedTarget;
        currentUrl = currentEditPlayerInfoBtn.getAttribute('data-url');
        if (!currentUrl) return;


        const formSpinnerContainer = document.createElement('div');
        formSpinnerContainer.classList.add('text-center')
        const formSpinner = document.createElement('div');
        formSpinner.classList.add('spinner-border', 'text-primary', 'ms-2');
        formSpinner.setAttribute('role', 'status');
        formSpinnerContainer.appendChild(formSpinner);
        editPlayerInfoForm.appendChild(formSpinnerContainer);
        editPlayerInfoModalButtons.forEach(button => button.setAttribute('disabled', true));

        try {
            const response = await fetchWithTimeout(currentUrl, {
                method: 'GET',
                headers: {
                    "X-Requested-With": "XMLHttpRequest",
                },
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
                editPlayerInfoForm.innerHTML = data.form;
            } else {
                bootstrap.Modal.getInstance(editPlayerInfoModal).hide();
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

            bootstrap.Modal.getInstance(editPlayerInfoModal).hide();
            document.getElementById('warningMessage').textContent = errorMessage;
            const warningModal = new bootstrap.Modal(document.getElementById('warningModal'));
            warningModal.show();
        } finally {
            formSpinnerContainer.remove();
            //editPlayerInfoForm.removeChild(formSpinnerContainer);
            editPlayerInfoModalButtons.forEach(button => button.removeAttribute('disabled'));
        }
    });

    playerInfoSaveChangesButton.addEventListener('click', async function(e) {
        e.preventDefault();
        currentFormData = new FormData(editPlayerInfoForm);
        
        const saveBtnSpinner = document.createElement('div');
        saveBtnSpinner.classList.add('spinner-border', 'spinner-border-sm', 'text-dark', 'ms-2');
        saveBtnSpinner.setAttribute('role', 'status');
        playerInfoSaveChangesButton.appendChild(saveBtnSpinner);
        editPlayerInfoModalButtons.forEach(button => button.setAttribute('disabled', true));

        try {
            const response = await fetchWithTimeout(currentUrl, {
                method: 'POST',
                headers: {
                    "X-Requested-With": "XMLHttpRequest",
                    "X-CSRFToken": getCSRFToken(),
                },
                body: currentFormData,
            }, 10000);

            const data = await response.json();

            if (response.status === 429) {
                show429WarningModal(data.message || gettext("Слишком частые запросы. Попробуйте снова через несколько минут."));
                return;
            }

            if (!response.ok) {
                throw new Error(gettext('Ошибка сети: %s').replace('%s', response.status));
            }

            if (data.requires_conformation) {
                bootstrap.Modal.getInstance(editPlayerInfoModal).hide();
                document.getElementById('confirmNewHeadModalMessage').textContent = (data.message || gettext('Вы уверены что хотите передать управление командой? Ваш статус будет изменён на "Приглашённый игрок".'));
                const modal = new bootstrap.Modal(confirmNewHeadModal);
                modal.show();
            } else if (data.success) {
                bootstrap.Modal.getInstance(editPlayerInfoModal).hide();
                const playerRow = document.getElementById(`player-row-%s`.replace("%s", data.player_slug));
                if (playerRow) {
                    if (data.status) playerRow.querySelector('.status').textContent = data.status;
                    if (data.number) { 
                        playerRow.querySelector('.number').textContent = data.number;
                    } else {
                        playerRow.querySelector('.number').textContent = "-";
                    }
                    if (data.positions){
                        playerRow.querySelector('.positions').textContent = data.positions;
                    } else {
                        playerRow.querySelector('.positions').textContent = "-";
                    }
                    
                }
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

            bootstrap.Modal.getInstance(editPlayerInfoModal).hide();
            document.getElementById('warningMessage').textContent = errorMessage;
            const warningModal = new bootstrap.Modal(document.getElementById('warningModal'));
            warningModal.show();
        } finally {
            playerInfoSaveChangesButton.removeChild(saveBtnSpinner);
            editPlayerInfoModalButtons.forEach(button => button.removeAttribute('disabled'));
        }
    });


    if (confirmNewHeadButton) {
        confirmNewHeadButton.addEventListener('click', async function() {
            const confirmBtnSpinner = document.createElement('div');
            confirmBtnSpinner.classList.add('spinner-border', 'spinner-border-sm', 'text-dark', 'ms-2');
            confirmBtnSpinner.setAttribute('role', 'status');
            confirmNewHeadButton.appendChild(confirmBtnSpinner);
            confirmNewHeadModalButtons.forEach(button => button.setAttribute('disabled', true));

            try {
                currentFormData.append('new_head_confirmed', 'true');

                const response = await fetchWithTimeout(currentUrl, {
                    method: 'POST',
                    headers: {
                        "X-Requested-With": "XMLHttpRequest",
                        "X-CSRFToken": getCSRFToken(),
                    },
                    body: currentFormData,
                }, 10000);

                const data = await response.json();

                if (response.status === 429) {
                    show429WarningModal(data.message || gettext("Слишком частые запросы. Попробуйте снова через несколько минут."));
                    return;
                }

                if (!response.ok) {
                    throw new Error(gettext('Ошибка сети: %s').replace('%s', response.status));
                }

                if (data.success) {
                    bootstrap.Modal.getInstance(confirmNewHeadModal).hide();

                    if (data.new_head_slug) {
                        const newHeadRow = document.getElementById(`player-row-%s`.replace("%s", data.new_head_slug));
                        if (newHeadRow) {
                            newHeadRow.querySelector('.status').textContent = data.new_head_status;
                            newHeadRow.querySelector('.number').textContent = data.new_head_number;
                            newHeadRow.querySelector('.positions').textContent = data.new_head_positions;
                        }
                        if (data.last_head_slug) {
                            const lastHeadRow = document.getElementById(`player-row-%s`.replace("%s", data.last_head_slug));
                            if (lastHeadRow) {
                                lastHeadRow.querySelector('.status').textContent = data.last_head_status;
                            }
                        }
                    }
                    document.querySelectorAll('.edit-player-info-button').forEach(button => button.remove());
                    document.querySelectorAll('.kick_out_player_button').forEach(button => button.remove());
                    document.querySelectorAll('.delete-team').forEach(button => button.remove());
                    document.querySelectorAll('.edit-team-info').forEach(button => button.remove());
                    document.getElementById('warningMessage').textContent = data.message;
                    const warningModal = new bootstrap.Modal(document.getElementById('warningModal'));
                    warningModal.show();
                } else {
                    bootstrap.Modal.getInstance(confirmNewHeadModal).hide();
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

                bootstrap.Modal.getInstance(confirmNewHeadModal).hide();
                document.getElementById('warningMessage').textContent = errorMessage;
                const warningModal = new bootstrap.Modal(document.getElementById('warningModal'));
                warningModal.show();
            } finally {
                confirmNewHeadButton.removeChild(confirmBtnSpinner);
                confirmNewHeadModalButtons.forEach(button => button.removeAttribute('disabled'));
            }
        });
    }
});
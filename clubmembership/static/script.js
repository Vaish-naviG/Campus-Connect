
document.addEventListener("DOMContentLoaded", function () {

    // MEMBERSHIP FORM
    const form = document.getElementById("membershipForm");
    const message = document.getElementById("message");
    const counter = document.getElementById("counter");

    if (form && message && counter) {
        let totalRegistrations = 0;

        form.addEventListener("submit", function (event) {
            event.preventDefault();

            if (!form.checkValidity()) {
                form.reportValidity();
                return;
            }

            totalRegistrations++;

            message.textContent = "Registration submitted successfully!";
            message.style.display = "block";
            counter.textContent = "Total registrations: " + totalRegistrations;

            form.reset();
        });
    }

    // ACTIVITY REGISTRATION USING FETCH API
    const activityForms = document.querySelectorAll(".activity-register-form");
    const registrationsBody = document.getElementById("my-registrations-body");

    activityForms.forEach(function (activityForm) {

        activityForm.addEventListener("submit", function (event) {
            event.preventDefault();

            const button = activityForm.querySelector("button[type='submit']");
            const messageBox = activityForm.querySelector(".registration-message");

            const formData = new FormData(activityForm);

            button.disabled = true;
            button.textContent = "Registering...";

            fetch(activityForm.action, {
                method: "POST",
                body: formData,
                headers: {
                    "X-Requested-With": "XMLHttpRequest"
                }
            })
                .then(function (response) {
                    return response.json().then(function (data) {
                        return { ok: response.ok, data: data };
                    });
                })
                .then(function (result) {
                    const data = result.data;

                    messageBox.textContent = data.message || "";

                    if (result.ok && data.success) {
                        messageBox.style.color = "#198754";
                        button.textContent = "Registered";

                        if (registrationsBody && data.activity) {
                            const emptyRow = registrationsBody.querySelector(".empty-registrations-row");

                            if (emptyRow) {
                                emptyRow.remove();
                            }

                            const row = document.createElement("tr");

                            [
                                data.activity.title,
                                data.activity.club,
                                data.activity.date,
                                data.activity.venue,
                                data.activity.status
                            ].forEach(function (value) {
                                const cell = document.createElement("td");
                                cell.textContent = value;
                                row.appendChild(cell);
                            });

                            const actionCell = document.createElement("td");
                            actionCell.textContent = "Registered (refresh to cancel)";
                            row.appendChild(actionCell);

                            registrationsBody.appendChild(row);
                        }
                    } else {
                        messageBox.style.color = "#c8433a";
                        button.textContent = "Register";
                        button.disabled = false;
                    }
                })
                .catch(function () {
                    messageBox.textContent = "Something went wrong. Please try again.";
                    messageBox.style.color = "#c8433a";
                    button.textContent = "Register";
                    button.disabled = false;
                });
        });

    });

});

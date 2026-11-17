document.addEventListener("DOMContentLoaded", function () {

    // Automatically dismiss success messages after a few seconds.
    const alerts = document.querySelectorAll(".alert-success");

    alerts.forEach(function (alert) {

        setTimeout(function () {

            if (typeof bootstrap !== "undefined") {

                const alertInstance =
                    bootstrap.Alert.getOrCreateInstance(alert);

                alertInstance.close();

            }

        }, 4000);

    });

});
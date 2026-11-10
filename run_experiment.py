from diode_experiment import DiodeExperiment, list_resourches

list_resourches()  # Will give user the knowledge of which port he has to choose.
# Set the right port in device name.
port = input("Which port is the Ardiuno in?")

measurement_1 = DiodeExperiment(port)
start = input("From which voltage do you want to start measuring?")
stop = input("At which voltage do you wnat to stop measuring (max = 3.3V)?")
step = input("How big do you want your steps to be in Volt? (step<stop)")
DiodeExperiment.scan(start, stop, step)

 with open(
            "measurements.csv", "w", newline=""
        ) as csvfile:  # everything in csv file.
            writer = csv.writer(csvfile)
            writer.writerow(["U [V]", "I [A]", "sigma_U", "sigma_I"])
            for U, I, sigma_U, sigma_I in zip(
                SI_led_voltage_list,
                SI_led_current_list,
                error_SI_led_voltage_list,
                error_SI_led_current_list,
            ):
                writer.writerow([U, I, sigma_U, sigma_I])

        # plotting
        plt.errorbar(
            SI_led_voltage_list,
            SI_led_current_list,
            xerr=error_SI_led_voltage_array,
            yerr=error_SI_led_current_array,
            fmt="o",
        )
        plt.ylabel("Current(I) in Ampère (A)")
        plt.xlabel("Voltage (U) in Volt (V)")

        plt.savefig("Led_Current-Voltage_graph")


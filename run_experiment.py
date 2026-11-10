import csv

import matplotlib.pyplot as plt
import numpy as np

from diode_experiment import DiodeExperiment

port = input("Which port is the Ardiuno in?")

measurement_1 = DiodeExperiment(port)
start = float(input("From which voltage do you want to start measuring?"))
stop = float(input("At which voltage do you wnat to stop measuring (max = 3.3V)?"))
step = float(input("How big do you want your steps to be in Volt? (step<stop)"))
amount_of_measurements = int(input("How much measurements do you want to do?"))


(  # setting the output lists equal to the measurement which will return those lists
    SI_led_voltage_list,
    SI_led_current_list,
    error_SI_led_voltage_list,
    error_SI_led_current_list,
) = measurement_1.scan(start, stop, step, amount_of_measurements)

with open("measurements.csv", "w", newline="") as csvfile:  # everything in csv file.
    writer = csv.writer(csvfile)
    writer.writerow(["U [V]", "I [A]", "sigma_U", "sigma_I"])
    for U, I, sigma_U, sigma_I in zip(
        SI_led_voltage_list,
        SI_led_current_list,
        error_SI_led_voltage_list,
        error_SI_led_current_list,
    ):
        writer.writerow([U, I, sigma_U, sigma_I])


error_SI_led_voltage_array = np.array(error_SI_led_voltage_list)
error_SI_led_current_array = np.array(error_SI_led_current_list)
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

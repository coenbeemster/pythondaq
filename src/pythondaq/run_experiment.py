"""View of MVC in which the user can do experiments without having to bother about controling the Arduino or doing the maths behind measuring."""

import csv

import matplotlib.pyplot as plt
import numpy as np

from pythondaq.diode_experiment import DiodeExperiment, list_resourches

print(list_resourches())

port = input("Which port is the Ardiuno in? ")

measurement_1 = DiodeExperiment(port)
print(measurement_1.identification())

start = float(input("From which voltage do you want to start measuring? "))
stop = float(input("At which voltage do you want to stop measuring (max = 3.3V)? "))
step = float(input("How big do you want your steps to be in Volt? (step<stop)? "))
amount_of_measurements = int(input("How much measurements do you want to do? "))
# User is able to measure how he wants to measure.


(  # setting the output lists equal to the measurement which will return those lists
    SI_led_voltage_list,
    SI_led_current_list,
    error_SI_led_voltage_list,
    error_SI_led_current_list,
) = measurement_1.scan(start, stop, step, amount_of_measurements)
# Actually taking the wanted lists out of the controler.

for i in range(len(SI_led_voltage_list)):
    print("|---------------------------|")
    print(f"    SI voltage = {SI_led_voltage_list[i]:.2f} V.")
    print("|---------------------------|")

with open("measurements.csv", "w", newline="") as csvfile:
    # Writing the data into a csv file (usefull for further data processing).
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
# Converting lists into arrays, list are just values, arrays can be seen like vectors/matrices, you can multiply them, add them ub, subtract them etc...


# Plotting the voltage vs current over LED.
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
plt.show()

import csv
import time

import matplotlib.pyplot as plt
import numpy as np
import pyvisa

rm = pyvisa.ResourceManager("@py")
ports = rm.list_resources()
print(f"You have to choose port: {ports}.")
device = rm.open_resource(
    "ASRL7::INSTR", read_termination="\r\n", write_termination="\n"
)
identification = device.query("*IDN?")
print(identification)

max_voltage_arduino = 3.3  # Volt
max_ardiuno_voltage_step = 1023  # step
resistance = 220  # Ohm
SI_led_voltage_list = []
SI_led_current_list = []
error_SI_led_voltage_list = []
error_SI_led_current_list = []

amount_of_measurements = 10

for v in range(0, 1024):
    total_raw_resistor_voltage = []
    total_raw_circuit_voltage = []
    for N in range(
        0, amount_of_measurements
    ):  # We do this to get average values so the error gets smaller.
        raw_send_voltage = device.query(f"OUT:CH0 {v}")

        measurement_raw_resistor_voltage = int(device.query(f"MEAS:CH2?"))
        total_raw_resistor_voltage.append(measurement_raw_resistor_voltage)

        measurement_raw_circuit_voltage = int(device.query(f"MEAS:CH1?"))
        total_raw_circuit_voltage.append(measurement_raw_circuit_voltage)

    # standarddeviation:
    array_total_raw_resistor_voltage = np.array(total_raw_resistor_voltage)
    array_total_raw_circuit_voltage = np.array(total_raw_circuit_voltage)
    sigma_raw_resistor_voltage = np.std(array_total_raw_resistor_voltage)
    sigma_raw_circuit_voltage = np.std(array_total_raw_circuit_voltage)
    sigma_raw_led_voltage = (
        ((sigma_raw_circuit_voltage) ** 2) + ((sigma_raw_resistor_voltage) ** 2)
    ) ** 0.5

    # taking average values of the voltages
    raw_resistor_voltage = sum(total_raw_resistor_voltage) / amount_of_measurements
    raw_circuit_voltage = sum(total_raw_circuit_voltage) / amount_of_measurements
    raw_led_voltage = raw_circuit_voltage - raw_resistor_voltage

    # converting LED/Resistor voltage from arduino step size unit to Volt (SI-unit)
    SI_led_voltage = raw_led_voltage * (max_voltage_arduino / max_ardiuno_voltage_step)
    SI_resistor_voltage = raw_resistor_voltage * (
        max_voltage_arduino / max_ardiuno_voltage_step
    )
    SI_send_voltage = v * (max_voltage_arduino / max_ardiuno_voltage_step)
    SI_led_current = SI_resistor_voltage / resistance
    # errors
    sigma_SI_led_voltage = sigma_raw_led_voltage * (
        max_voltage_arduino / max_ardiuno_voltage_step
    )
    sigma_SI_led_current = sigma_SI_led_voltage / resistance
    error_SI_led_voltage = sigma_SI_led_voltage * ((amount_of_measurements) ** (-0.5))
    error_SI_led_current = sigma_SI_led_current * ((amount_of_measurements) ** (-0.5))

    # Adding voltage and current values to the lists.
    # values
    SI_led_voltage_list.append(SI_led_voltage)
    SI_led_current_list.append(SI_led_current)
    # errors
    error_SI_led_voltage_list.append(error_SI_led_voltage)
    error_SI_led_current_list.append(error_SI_led_current)

    print(
        "|------------------------------------------------------------------------------------|"
    )
    print(
        f"    Send voltage = {SI_send_voltage:.2f}    |   LED: {raw_led_voltage:.2f} ({SI_led_voltage:.2f} V)    |   Resistor: {raw_resistor_voltage:.2f} ({SI_resistor_voltage:.2f} V)."
    )
    print(
        "|------------------------------------------------------------------------------------|"
    )
    print("")

raw_send_voltage = device.query(f"OUT:CH0 0")  # puts led off after measuring

error_SI_led_voltage_array = np.array(error_SI_led_voltage_list)
error_SI_led_current_array = np.array(error_SI_led_current_list)

with open(
    "measurements.csv", "w", newline=""
) as csvfile:  # alles in een csv bestand zetten.
    writer = csv.writer(csvfile)
    writer.writerow(["U [V]", "I [A]", "sigma_U", "sigma_I"])
    for U, I, sigma_U, sigma_I in zip(
        SI_led_voltage_list,
        SI_led_current_list,
        error_SI_led_voltage_list,
        error_SI_led_current_list,
    ):
        writer.writerow([U, I, sigma_U, sigma_I])

# plotten
plt.errorbar(
    SI_led_voltage_list,
    SI_led_current_list,
    xerr=error_SI_led_voltage_array,
    yerr=error_SI_led_current_array,
)  # plot
plt.ylabel("Current(I) in Ampère (A)")
plt.xlabel("Voltage (U) in Volt (V)")

plt.savefig("Led_Current-Voltage_graph_4")

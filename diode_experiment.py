import csv

import matplotlib.pyplot as plt
import numpy as np

from arduino_device import ArduinoVISADevice, list_resourches

list_resourches()  # Will give user the knowledge of which port he has to choose.


class DiodeExperiment:
    def __init__(self, port):
        self.device_arduino_steps = 1023
        self.device_max_voltage = 3.3  # Volt

        self.port = port

        self.device = ArduinoVISADevice(
            self.port, self.device_max_voltage, self.device_arduino_steps
        )
        self.device.get_identification()

        self.resistance = 220  # Ohm

    def scan(self, start, stop, step):
        SI_led_voltage_list = []
        SI_led_current_list = []
        error_SI_led_voltage_list = []
        error_SI_led_current_list = []

        amount_of_measurements = 10

        for v in range(self.device_arduino_steps):
            total_raw_resistor_voltage = []
            total_raw_circuit_voltage = []
            for N in range(
                0, amount_of_measurements
            ):  # We do this to get average values so the error gets smaller.
                raw_send_voltage = self.device.set_output_value(v)

                measurement_raw_resistor_voltage = self.device.get_input_value(
                    2
                )  # channel 2
                total_raw_resistor_voltage.append(measurement_raw_resistor_voltage)

                measurement_raw_circuit_voltage = self.device.get_input_value(
                    1
                )  # channel 1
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
            raw_resistor_voltage = (
                sum(total_raw_resistor_voltage) / amount_of_measurements
            )
            raw_circuit_voltage = (
                sum(total_raw_circuit_voltage) / amount_of_measurements
            )
            raw_led_voltage = raw_circuit_voltage - raw_resistor_voltage

            # converting LED/Resistor voltage from arduino step size unit to Volt (SI-unit)
            SI_led_voltage = raw_led_voltage * (
                self.device_max_voltage / self.device_arduino_steps
            )
            SI_resistor_voltage = raw_resistor_voltage * (
                self.device_max_voltage / self.device_arduino_steps
            )
            SI_send_voltage = v * (self.device_max_voltage / self.device_arduino_steps)
            SI_led_current = SI_resistor_voltage / self.resistance
            # errors
            sigma_SI_led_voltage = sigma_raw_led_voltage * (
                self.device_max_voltage / self.device_arduino_steps
            )
            sigma_SI_led_current = sigma_SI_led_voltage / self.resistance
            error_SI_led_voltage = sigma_SI_led_voltage * (
                (amount_of_measurements) ** (-0.5)
            )
            error_SI_led_current = sigma_SI_led_current * (
                (amount_of_measurements) ** (-0.5)
            )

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

        raw_send_voltage = self.device.set_output_value(
            0
        )  # puts led off after measuring

        error_SI_led_voltage_array = np.array(error_SI_led_voltage_list)
        error_SI_led_current_array = np.array(error_SI_led_current_list)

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

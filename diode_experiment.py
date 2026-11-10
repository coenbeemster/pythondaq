"""Control file MCV, the code in which the process of measuring is described based on the commands setted up in the Model file. All the calculations that have to be done in order to accieve the output wanted in the view file."""

# CHECKEN OF HELP() WERKT ALS ARDUINO TOT MIJN BESCHIKKING IS!!!!!!!!!!!!!!!!!!!!
import numpy as np

from arduino_device import ArduinoVISADevice


class DiodeExperiment:
    """Discribes by code how the Arduino had to act to measure and which calculations/operations are nesscesarily to measure well."""

    def __init__(self, port):
        """Using parameters from outside this class.

        Args:
            port (str): The name of the physical port that the Arduino is plugged in.
        """
        self.device_arduino_steps = 1023
        self.device_max_voltage = 3.3  # Volt

        self.port = port

        self.device = ArduinoVISADevice(
            self.port, self.device_max_voltage, self.device_arduino_steps
        )
        self.device.get_identification()

        self.resistance = 220  # Ohm

    def scan(self, start, stop, step, amount_of_measurements):
        """Actually meassuring.

        Args:
            start (float): The voltage in SI units (Volt [V]) from where measuring starts, this can be usefull to set greater then zero if you are not interest in the part of your graph where the LED is not burning.
            stop (float): The voltage in SI units (Volt [V]) where we stop measuring. Usually at the maximum voltage of 3.3 V.
            step (float): The step size in SI units (Volt [V]) between output values in SI units (Volt [V]). Bigger steps will cause the code to run faster but will cause less data.
            amount_of_measurements (int): Amount of times that each value gets measured, more measurements will cause less error but the code wil take longer to run.

        Returns:
            SI_led_voltage_list (list[float]): A list with all the mean values per value in SI units (Volt [V]). With values I mean the voltage over the LED.
            SI_led_current_list (list[float]): A list with all the mean values per value in SI units (Ampère [A]). With values I mean the current over the LED.
            error_SI_led_voltage_list (list[float]):A list with all the errors on voltage per value in SI units (Volt [V]).
            error_SI_led_current_list (list[float])A list with all the errors on current per value in SI units (Ampère [A]).
        """
        SI_led_voltage_list = []
        SI_led_current_list = []
        error_SI_led_voltage_list = []
        error_SI_led_current_list = []

        for v in np.arange(start, stop, step):
            total_raw_resistor_voltage = []
            total_raw_circuit_voltage = []
            for N in range(
                0, amount_of_measurements
            ):  # We do this to get average values so the error gets smaller.
                self.SI_send_voltage = self.device.set_output_voltage(v)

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

            # converting LED/Resistor voltage from arduino step size unit to Volt (SI-unit), not needed for send voltage since we've already converted this in arduino_device.py
            SI_led_voltage = raw_led_voltage * (
                self.device_max_voltage / self.device_arduino_steps
            )
            SI_resistor_voltage = raw_resistor_voltage * (
                self.device_max_voltage / self.device_arduino_steps
            )
            self.SI_send_voltage = v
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

            # prints measurements in terminal so user knows how far the measurement is.
            print(
                "|------------------------------------------------------------------------------------|"
            )
            print(
                f"    Send voltage = {self.SI_send_voltage:.2f}    |   LED: {raw_led_voltage:.2f} ({SI_led_voltage:.2f} V)    |   Resistor: {raw_resistor_voltage:.2f} ({SI_resistor_voltage:.2f} V)."
            )
            print(
                "|------------------------------------------------------------------------------------|"
            )
            print("")

        self.raw_send_voltage = self.device.set_output_value(
            0
        )  # puts led off after measuring

        return (
            SI_led_voltage_list,
            SI_led_current_list,
            error_SI_led_voltage_list,
            error_SI_led_current_list,
        )

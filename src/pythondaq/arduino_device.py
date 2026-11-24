"""Model of MVC, all code here is to make it possible in the controler to use commands to comminucate with the device."""

import warnings

import pyvisa

warnings.filterwarnings(
    "ignore",
    message="TCPIP::hislip resource discovery requires the zeroconf package to be installed... try 'pip install zeroconf",
)
warnings.filterwarnings(
    "ignore",
    message="TCPIP:instr resource discovery is limited to the default interface.Install psutil: pip install psutil if you want to scan all interfaces.",
)

rm = pyvisa.ResourceManager("@py")

# This lets Python have acces to your physical ports and will make a list from all ports that are currently in use.


def list_resourches():
    """Will give user the knowledge of which port he has to choose."""
    ports = rm.list_resources()
    print(f"Arduino can be in port(s): {ports}.")


class ArduinoVISADevice:
    """ArduinoVISADevice defines commands for the ARDUINO for user friendlyness"""

    def __init__(self, port, max_voltage, arduino_steps):
        """Defining certain parameters that the code have to save.

        Args:
            port (str): The name of the physical port that the Arduino is plugged in.
            max_voltage (float): The maximum voltage we put on the Arduino in Volt [V].
            arduino_steps (int): The Arduino cuts the voltage range up in certain steps and walks trough from step 0 to 2^n -1, we will typically use n = 10.
        """
        self.port = port
        self.max_voltage = max_voltage
        self.arduino_steps = arduino_steps  # 1023
        self.device = rm.open_resource(
            port, read_termination="\r\n", write_termination="\n"
        )

    def get_identification(self):
        """Confirming that the right piece of hardware is plugged in."""
        identification = self.device.query("*IDN?")
        print(identification)

    def set_output_value(self, v_arduino_units):  # input voltage in Arduino Units
        """Putting a voltage on channel 0, magintude of voltage in Arduino step units.

        Args:
            v_arduino_units (int): The voltage in Arduino step units.

        Returns:
            raw_send_voltage (int): The voltage in Arduino step units that the Arduino puts on channel 0 (OUT:CH0) in Arduino step units.
        """
        self.v_arduino_units = v_arduino_units
        self.raw_send_voltage = self.device.query(f"OUT:CH0 {self.v_arduino_units}")
        return self.raw_send_voltage

    def set_output_voltage(self, v_SI):  # input voltage in Volt
        """Putting a voltage on channel 0, magintude of voltage in SI units (Volt [V]).
        Args:
            v_SI (float): The voltage in SI units (Volt [V])

        Returns:
            raw_send_voltage (int): The voltage in Arduino step units that the Arduino puts on channel 0 (OUT:CH0) in Arduino step units.
        """
        self.v_SI = v_SI
        self.v_arduino_units = (
            round(  # round because arduino only accepts integer steps between 0-->2^n
                (self.v_SI / self.max_voltage) * self.arduino_steps
            )
        )  # voltage in volt to voltage in Arduino units.
        self.raw_send_voltage = self.device.query(f"OUT:CH0 {self.v_arduino_units}")
        return self.raw_send_voltage

    def get_output_value(self):
        """Command to measure the voltage in Arduino step units that is sended trough channel 0.

        Returns:
            output_value (int): The voltage that is sended trough channel 0 in Arduino step units.
        """
        self.output_value = self.device.query(
            f"OUT:CH0 {self.v_arduino_units}"
        )  # raw_send_voltage
        return self.output_value

    def get_output_voltage(self):
        """Command to measure the voltage in SI units (Volt [V]) that is sended trough channel 0.

        Returns:
            output_voltage (int): The voltage that is sended trough channel 0 in SI units (Volt [V]).
        """
        self.output_voltage = (
            (self.device.query(f"OUT:CH0 {self.v_arduino_units}")) / self.arduino_steps
        ) * self.max_voltage
        return self.output_voltage

    def get_input_value(self, channel):
        """_summary_

        Args:
            channel (int): The number of the fysical channel of the Arduino.

        Returns:
            measurement_raw_channel_voltage (int): The measured voltage over the chosen channel in Arduino step units.
        """
        self.channel = channel
        self.measurement_raw_channel_voltage = int(
            self.device.query(f"MEAS:CH{self.channel}?")
        )
        return self.measurement_raw_channel_voltage

    def get_input_voltage(self, channel):
        """_summary_

        Args:
            channel (int): The number of the fysical channel of the Arduino.

        Returns:
            measurement_SI_channel_voltage (float): The measured voltage over the chosen channel in SI units (Volt [V]).
        """
        self.channel = channel
        self.measurement_SI_channel_voltage = (
            int(self.device.query(f"MEAS:CH{self.channel}?")) / self.arduino_steps
        ) * self.max_voltage
        return self.measurement_SI_channel_voltage


if __name__ == "__main__":
    list_resourches()

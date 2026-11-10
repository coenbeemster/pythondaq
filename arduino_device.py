import pyvisa

rm = pyvisa.ResourceManager("@py")
ports = rm.list_resources()


def list_resourches():
    print(f"Arduino can be in port(s): {ports}.")


list_resourches()  # Will give user the knowledge of which port he has to choose.


class ArduinoVISADevice:
    def __init__(self, port, max_voltage, arduino_steps):
        self.port = port
        self.max_voltage = max_voltage
        self.arduino_steps = arduino_steps  # 1023
        self.device = rm.open_resource(
            port, read_termination="\r\n", write_termination="\n"
        )

    def get_identification(self):
        identification = self.device.query("*IDN?")
        print(identification)

    def set_output_value(self, v_arduino_units):  # input voltage in Arduino Units
        self.v_arduino_units = v_arduino_units
        self.raw_send_voltage = self.device.query(f"OUT:CH0 {self.v_arduino_units}")
        return self.raw_send_voltage

    def set_output_voltage(self, v_SI):  # input voltage in Volt
        self.v_SI = v_SI
        self.v_arduino_units = (
            round(  # round because arduino only accepts integer steps between 0-->2^n
                (self.v_SI / self.max_voltage) * self.arduino_steps
            )
        )  # voltage in volt to voltage in Arduino units.
        self.raw_send_voltage = self.device.query(f"OUT:CH0 {self.v_arduino_units}")
        return self.raw_send_voltage

    def get_output_value(self):
        self.output_value = self.device.query(
            f"OUT:CH0 {self.v_arduino_units}"
        )  # raw_send_voltage
        return self.output_value

    def get_output_voltage(self):
        self.output_voltage = (
            (self.device.query(f"OUT:CH0 {self.v_arduino_units}")) / self.arduino_steps
        ) * self.max_voltage

    def get_input_value(self, channel):
        self.channel = channel
        self.measurement_raw_channel_voltage = int(
            self.device.query(f"MEAS:CH{self.channel}?")
        )
        return self.measurement_raw_channel_voltage

    def get_input_voltage(self, channel):
        self.channel = channel
        self.measurement_SI_channel_voltage = (
            int(self.device.query(f"MEAS:CH{self.channel}?")) / self.arduino_steps
        ) * self.max_voltage
        return self.measurement_SI_channel_voltage

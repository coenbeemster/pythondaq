import pyvisa

import time

# Tijdens het oplopen van de spanning over de LED lees je de verschillende spanningen uit. 
# Je print steeds een regel met: ruwe waarde spanning over LED, voltage over LED, 
# ruwe waarde spanning over weerstand, voltage over weerstand.
rm = pyvisa.ResourceManager("@py")
ports = rm.list_resources()
print(ports)
device = rm.open_resource(
    "ASRL6::INSTR", read_termination="\r\n", write_termination="\n"
)
identification = device.query("*IDN?")
print(identification)

max_voltage_arduino = 3.3 #Volt
max_ardiuno_voltage_step = 1023 #step

for v in range (0, 1024):
    if v < 1024:
        raw_send_voltage = device.query(f"OUT:CH0 {v}")
        raw_resistor_voltage = int(device.query(f"MEAS:CH2?"))
        raw_circuit_voltage = int(device.query(f"MEAS:CH1?"))
        raw_led_voltage = raw_circuit_voltage - raw_resistor_voltage
        #converting LED/Resistor voltage from arduino step size unit to Volt (SI-unit)
        SI_led_voltage = raw_led_voltage * (max_voltage_arduino / max_ardiuno_voltage_step)
        SI_resistor_voltage = raw_resistor_voltage * (max_voltage_arduino / max_ardiuno_voltage_step)
        SI_send_voltage = v * (max_voltage_arduino / max_ardiuno_voltage_step)

        print("|--------------------------------------------------------------------------------|")
        print(f"    Send voltage = {SI_send_voltage:.2f}    |   LED: {raw_led_voltage} ({SI_led_voltage:.2f} V)    |   Resistor: {raw_resistor_voltage} ({SI_resistor_voltage:.2f} V).")
        print("|--------------------------------------------------------------------------------|")
        print("")
    if v == 1024:
        raw_send_voltage = device.query(f"OUT:CH0 0")
        
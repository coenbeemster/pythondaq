import pyvisa

import time

import matplotlib.pyplot as plt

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
resistance = 220 #Ohm
SI_led_voltage_list = []
SI_led_current_list = []
amount_of_measurements = 3
for v in range (0, 1024):
    if v < 1024:
        total_raw_resistor_voltage = []
        total_raw_circuit_voltage = []
        for N in range(0, amount_of_measurements): # We do this to get average values so the error gets smaller.
            raw_send_voltage = device.query(f"OUT:CH0 {v}")
            
            measurement_raw_resistor_voltage = int(device.query(f"MEAS:CH2?"))
            total_raw_resistor_voltage.append(measurement_raw_resistor_voltage)
            
            measurement_raw_circuit_voltage = int(device.query(f"MEAS:CH1?"))
            total_raw_circuit_voltage.append(measurement_raw_circuit_voltage)

        #taking average values of the voltages
        raw_resistor_voltage = sum(total_raw_resistor_voltage) / amount_of_measurements
        raw_circuit_voltage = sum(total_raw_circuit_voltage) / amount_of_measurements
        raw_led_voltage = raw_circuit_voltage - raw_resistor_voltage
        
        #converting LED/Resistor voltage from arduino step size unit to Volt (SI-unit)
        SI_led_voltage = raw_led_voltage * (max_voltage_arduino / max_ardiuno_voltage_step)
        SI_resistor_voltage = raw_resistor_voltage * (max_voltage_arduino / max_ardiuno_voltage_step)
        SI_send_voltage = v * (max_voltage_arduino / max_ardiuno_voltage_step)
        SI_led_current = SI_resistor_voltage / resistance
        
        # Adding voltage and current values to the lists.
        SI_led_voltage_list.append(SI_led_voltage)
        SI_led_current_list.append(SI_led_current)
        
        print("|--------------------------------------------------------------------------------|")
        print(f"    Send voltage = {SI_send_voltage:.2f}    |   LED: {raw_led_voltage} ({SI_led_voltage:.2f} V)    |   Resistor: {raw_resistor_voltage} ({SI_resistor_voltage:.2f} V).")
        print("|--------------------------------------------------------------------------------|")
        print("")
    
    if v == 1024: # putting the light off when measurements are done
        raw_send_voltage = device.query(f"OUT:CH0 0")

plt.plot(SI_led_current, SI_led_voltage) #plot
plt.xlabel('Current(I) in Ampère (A)')
plt.ylabel('Voltage (U) in Volt (V)')
plt.savefig('Led_Current-Voltage_graph')


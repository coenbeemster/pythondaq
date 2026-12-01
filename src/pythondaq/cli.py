"""cli.py is a View from MVC like run_experiment.py but it let the user run and control the experiment via terminal."""

import csv

import click
import matplotlib.pyplot as plt
import numpy as np

from pythondaq.diode_experiment import DiodeExperiment, list_resourches


@click.group()
def cmd_group():
    """Group to let user be able to control experiment trough terminal."""


@cmd_group.command("list")
def list_function():
    """Returns confirmation of command and a list in which port(s) the Arduino can be."""
    print("Work in progress...")
    print(list_resourches())


@cmd_group.command("scan")
@click.argument("port", help="User needs to give a port in terminal in order to scan.")
@click.option(
    "-i",
    "--start",
    default=0,
    help="Voltage in SI units (Volt [V]) from where we start measuring.",
    show_default=True,
    type=click.FloatRange(0, 3.3),
)
@click.option(
    "-f",
    "--stop",
    default=3.3,
    help="Voltage in SI units (Volt [V]) where we stop measuring.",
    show_default=True,
    type=click.FloatRange(0, 3.3),
)
@click.option(
    "-s",
    "--step",
    default=0.01,
    help="How big the steps of the Arduino are when running trough the voltages in SI units (Volt [V]).",
    type=float,
)
@click.option(
    "-N",
    "--amount_of_measurements",
    default=3,
    help="Amount of measurements that you do.",
    type=int,
)
@click.option(
    "-o",
    "--output",
    default=None,
    help="The filename that the users csv file will have if csv is preferred.",
    type=str,
)
@click.option(
    "-g",
    "--graph/--no-graph",
    default=False,
    help="Option to generate a graph.",
    type=bool,
)
def scan_function(port, start, stop, step, amount_of_measurements, output, graph):
    """Runs the actual experiment based on the users preferences."""
    print("Work in process...")
    measurement_1 = DiodeExperiment(port)
    (  # setting the output lists equal to the measurement which will return those lists
        SI_led_voltage_list,
        SI_led_current_list,
        error_SI_led_voltage_list,
        error_SI_led_current_list,
    ) = measurement_1.scan(start, stop, step, amount_of_measurements)
    for i in range(len(SI_led_voltage_list)):
        print("|---------------------------|")
        print(f"    SI voltage = {SI_led_voltage_list[i]:.2f} V.")
        print("|---------------------------|")
    if output:
        with open(f"{output}.csv", "w", newline="") as csvfile:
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
    if graph == True:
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


@cmd_group.command("info")
@click.argument("port", help="User needs to give a port in terminal in order to scan.")
def info_function(port):
    """Confirming that the right piece of hardware is plugged in."""
    measurement_1 = DiodeExperiment(port)
    print(measurement_1.identification())

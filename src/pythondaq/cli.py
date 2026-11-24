import csv

import click

from pythondaq.diode_experiment import DiodeExperiment, list_resourches


@click.group()
def cmd_group():
    pass


@cmd_group.command("list")
def list_function():
    """Returns confirmation of command and a list in which port(s) the Arduino can be."""
    print("Work in progress...")
    list_resourches()


@cmd_group.command("scan")
@click.argument("port")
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
    default=1,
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
def scan_function(port, start, stop, step, amount_of_measurements, output):
    print("Work in process...")
    measurement_1 = DiodeExperiment(port)
    (  # setting the output lists equal to the measurement which will return those lists
        SI_led_voltage_list,
        SI_led_current_list,
        error_SI_led_voltage_list,
        error_SI_led_current_list,
    ) = measurement_1.scan(start, stop, step, amount_of_measurements)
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


@cmd_group.command("info")
@click.argument("port")
def info_function(port):
    measurement_1 = DiodeExperiment(port)
    measurement_1.device.get_identification()

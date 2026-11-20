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


@cmd_group("scan")
@cmd_group.argument("port")
@cmd_group.option(
    "-i",
    "--start",
    default=0,
    help="Voltage in SI units (Volt [V]) from where we start measuring.",
    show_default=True,
    type=float,
)
@cmd_group.option(
    "-f",
    "--stop",
    default=3.3,
    help="Voltage in SI units (Volt [V]) where we stop measuring.",
    show_default=True,
    type=float,
)
@cmd_group.option(
    "-s",
    "--step",
    default=0.01,
    help="How big the steps of the Arduino are when running trough the voltages in SI units (Volt [V]).",
    type=float,
)
@cmd_group.option(
    "-N",
    "--amount_of_measurements",
    default=1,
    help="Amount of measurements that you do.",
    type=int,
)
def scan_function(port, start, stop, step, amount_of_measurements):
    print("Work in process...")
    measurement_1 = DiodeExperiment(port)
    (  # setting the output lists equal to the measurement which will return those lists
        SI_led_voltage_list,
        SI_led_current_list,
        error_SI_led_voltage_list,
        error_SI_led_current_list,
    ) = measurement_1.scan(start, stop, step, amount_of_measurements)

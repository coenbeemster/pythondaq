"""GUI for running the LED diode experiment with an Arduino. The user can select the Arduino port, adjust start/stop voltage, step size and amount of repeated measurements, run a scan to plot current vs. voltage with error bars, and save the data to a CSV file."""

import csv
import sys
import webbrowser

import numpy as np
import pyqtgraph as pg
from PySide6 import QtWidgets
from PySide6.QtCore import Slot

from pythondaq.arduino_device import rm
from pythondaq.diode_experiment import DiodeExperiment
from pythondaq.explosion import trigger_explosion
from pythondaq.rainbow import enable_rainbow_text

# PyQtGraph global options
pg.setConfigOption("background", "w")
pg.setConfigOption("foreground", "k")


def main():
    """Starting up and showing GUI."""
    app = QtWidgets.QApplication(sys.argv)
    ui = UserInterface()
    ui.show()
    sys.exit(app.exec())


class UserInterface(QtWidgets.QMainWindow):
    """Main window of the LED measurement GUI with a plot on the left and measurement controls on the right."""

    def __init__(self):
        """Generates a GUI with empty plot on the left and widgets on the right side to select the Arduino port, set scan parameters, start a measurement and save the results if user wants that to happen."""
        super().__init__()
        self.setWindowTitle("LED Diode Experiment")

        # Empty lists to store the latest measurement results so they can be saved later on measuring
        self.SI_led_voltage_list = []
        self.SI_led_current_list = []
        self.error_SI_led_voltage_list = []
        self.error_SI_led_current_list = []

        # Main layout: plot on the left, controls on the right
        central_widget = QtWidgets.QWidget()
        self.setCentralWidget(central_widget)
        hbox = QtWidgets.QHBoxLayout()
        central_widget.setLayout(hbox)

        # Left side: empty plot widget with axis labels
        self.plot_widget = pg.PlotWidget()
        self.plot_widget.setLabel("left", "Current (I) [A]")
        self.plot_widget.setLabel("bottom", "Voltage (U) [V]")
        hbox.addWidget(self.plot_widget, stretch=3)

        # Right side: vertical box with all labels, input boxes and buttons that user can use
        controls_vbox = QtWidgets.QVBoxLayout()
        hbox.addLayout(controls_vbox, stretch=1)

        # Button which sends you to the set up of the experiment
        self.link_button = QtWidgets.QPushButton("Setup experiment?")
        controls_vbox.addWidget(self.link_button)
        controls_vbox.addStretch()

        # Arduino port selector using rm from arduino_device.py
        controls_vbox.addWidget(QtWidgets.QLabel("Arduino port:"))
        self.port_box = QtWidgets.QComboBox()
        ports = rm.list_resources()
        self.port_box.addItems(ports)
        controls_vbox.addWidget(self.port_box)

        # Start voltage in Volt [V]
        controls_vbox.addWidget(QtWidgets.QLabel("Start voltage [V]:"))
        self.start_value = QtWidgets.QDoubleSpinBox(minimum=0.0, maximum=3.29)
        self.start_value.setSingleStep(0.1)
        self.start_value.setSuffix(" V")
        self.start_value.setValue(0.0)
        controls_vbox.addWidget(self.start_value)

        # Stop voltage in Volt [V]
        controls_vbox.addWidget(QtWidgets.QLabel("Stop voltage [V]:"))
        self.stop_value = QtWidgets.QDoubleSpinBox(minimum=0.01, maximum=3.3)
        self.stop_value.setSingleStep(0.1)
        self.stop_value.setSuffix(" V")
        self.stop_value.setValue(3.3)
        controls_vbox.addWidget(self.stop_value)

        # Step size in Volt [V]
        controls_vbox.addWidget(QtWidgets.QLabel("Step size [V]:"))
        self.stepsize_SI = QtWidgets.QDoubleSpinBox(minimum=0.01, maximum=3.3)
        self.stepsize_SI.setSingleStep(0.01)
        self.stepsize_SI.setDecimals(2)
        self.stepsize_SI.setSuffix(" V")
        self.stepsize_SI.setValue(0.05)
        controls_vbox.addWidget(self.stepsize_SI)

        # Amount of repeated measurements per voltage step
        controls_vbox.addWidget(QtWidgets.QLabel("Amount of measurements (N):"))
        self.amount_of_measurements = QtWidgets.QSpinBox(minimum=1, maximum=1000)
        self.amount_of_measurements.setValue(5)
        controls_vbox.addWidget(self.amount_of_measurements)

        # Start button
        self.start_button = QtWidgets.QPushButton("Start scan")
        controls_vbox.addWidget(self.start_button)

        # Save data button
        self.save_button = QtWidgets.QPushButton("Save data")
        controls_vbox.addWidget(self.save_button)
        controls_vbox.addStretch()
        controls_vbox.addStretch()

        # Funny button
        controls_vbox.addWidget(QtWidgets.QLabel("Do not push the button below!"))
        self.nopush_button = QtWidgets.QPushButton("Don't click on me!")
        controls_vbox.addWidget(self.nopush_button)
        self.nopush_button.setObjectName("crazybutton")
        self.nopush_button.setStyleSheet(
            "QWidget#crazybutton { background-color: black; }"
        )
        enable_rainbow_text(self.nopush_button)

        # Connect buttons to slot methods
        self.start_button.clicked.connect(self.scan_and_plot)
        self.save_button.clicked.connect(self.save_data)
        self.link_button.clicked.connect(self.link_clicked)
        self.nopush_button.clicked.connect(self.nopush_pushed)

    @Slot()
    def nopush_pushed(self):
        webbrowser.open(
            "https://drive.google.com/file/d/1RDToXIxaqHd45CpddNQ2fUvlG7O33Laj/view?usp=sharing"
        )

    def link_clicked(self):
        webbrowser.open(
            "https://natuurkundepracticumamsterdam.github.io/ecpc/communicatie/#__tabbed_1_2"
        )

    def scan_and_plot(self):
        """Opens the selected Arduino, runs a LED scan using the chosen widget values, closes the Arduino again and plots the result with error bars."""
        port = self.port_box.currentText()
        start = self.start_value.value()
        stop = self.stop_value.value()
        step = self.stepsize_SI.value()
        amount_of_measurements = self.amount_of_measurements.value()

        # Check if a port is selected and if start is smaller than stop (You cant start measuring from a higher value en then let it walk up towards a lower value)
        if not port:
            QtWidgets.QMessageBox.warning(
                self, "No device selected", "Please select an Arduino port first."
            )
            return

        if start >= stop:
            QtWidgets.QMessageBox.warning(
                self,
                "Invalid range",
                "Start voltage must be smaller than stop voltage.",
            )
            return

        # Open Arduino right before scanning and always close it after measuring
        measurement_1 = DiodeExperiment(port)
        trigger_explosion(self.start_button, count=100, scale=5)
        try:
            (
                self.SI_led_voltage_list,
                self.SI_led_current_list,
                self.error_SI_led_voltage_list,
                self.error_SI_led_current_list,
            ) = measurement_1.scan(start, stop, step, amount_of_measurements)

        finally:
            measurement_1.device.device.close()

        self.plot()

    def plot(self):
        """Clear the plot widget and display the experimental voltage-current data with error bars."""
        self.plot_widget.clear()

        # Converting lists into NumPy arrays because pg.ErrorBarItem does npot work with lists since you cant multiply a list etcetera, with an array that is in fact possible and what pg.ErrorBarItem needs to work properly.
        SI_led_voltage_array = np.array(self.SI_led_voltage_list)
        SI_led_current_array = np.array(self.SI_led_current_list)
        error_SI_led_voltage_array = np.array(self.error_SI_led_voltage_list)
        error_SI_led_current_array = np.array(self.error_SI_led_current_list)

        # Plotting the scatterplot of voltage vs current over the LED
        self.plot_widget.plot(
            SI_led_voltage_array,
            SI_led_current_array,
            symbol="o",
            symbolSize=5,
            pen=None,
        )

        # Creating and adding error bars (width and height are twice the uncertainty)
        error_bars = pg.ErrorBarItem(
            x=SI_led_voltage_array,
            y=SI_led_current_array,
            width=2 * error_SI_led_voltage_array,
            height=2 * error_SI_led_current_array,
        )
        self.plot_widget.addItem(error_bars)

        self.plot_widget.setLabel("left", "Current [A]")
        self.plot_widget.setLabel("bottom", "Voltage [V]")

    @Slot()
    def save_data(self):
        """Opens a file dialog so the user can choose a filename and writes the last measurement data to a CSV file."""
        if not self.SI_led_voltage_list:
            QtWidgets.QMessageBox.warning(
                self,
                "No data to save",
                "Run a scan first before saving measurements.",
            )
            return

        filename, _ = QtWidgets.QFileDialog.getSaveFileName(
            self, filter="CSV files (*.csv)"
        )

        # Only write the file if the user actually chose a filename (and did not press Cancel button)
        if filename:
            with open(filename, "w", newline="") as csvfile:
                # Writing the data into a csv file (usefull for further data processing).
                writer = csv.writer(csvfile)
                writer.writerow(["U [V]", "I [A]", "sigma_U", "sigma_I"])
                for U, I, sigma_U, sigma_I in zip(
                    self.SI_led_voltage_list,
                    self.SI_led_current_list,
                    self.error_SI_led_voltage_list,
                    self.error_SI_led_current_list,
                ):
                    writer.writerow([U, I, sigma_U, sigma_I])


if __name__ == "__main__":
    main()

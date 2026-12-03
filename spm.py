#!/usr/bin/python3
"""
Program :   SensorPush Monitor
Author  :   Jon Freivald <jfreivald@brmedical.com>
        :   Copyright © Blue Ridge Medical Center, 2026
        :   License: GNU GPL Version 3
Date    :   2026-02-26
Purpose :   To provide a display of current sensor reading without using the web site.
"""

import os
import sys
from pysensorpush import PySensorPush
from datetime import datetime, timezone

from PySide6.QtGui import (
    QFont,
    QIcon,
    QPixmap,
)

from PySide6 import (
    QtCore,
)

from PySide6.QtCore import (
    Qt,
    QTimer,
    QSettings,
    QPoint,
    QSize,
)

from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QDialog,
    QTextEdit,
    QApplication,
    QMainWindow,
    QMessageBox,
    QCheckBox,
    QPushButton,
    QHBoxLayout,
    QVBoxLayout,
    QGridLayout,
    QDialogButtonBox,
)

progver = "0.2"
batmin = 2.3 # volts
sensors = []

brmc_dark_blue = '#00446a'
brmc_medium_blue = '#73afb6'
brmc_gold = '#ffcf01'
brmc_rust = '#ce7067'
brmc_warm_grey = '#9a8b7d'

# selections = {
#     "Food Pharmacy Refridgerator": True,
#     "Food Pharmacy Freezer": True,
#     "POD A Lab": False,
#     "POD B Lab": False,
#     "POD C Lab": False,
#     "Labcorp Lab": False,
#     "Appomattox Lab": False,
#     "Amherst Lab": False,
#     "Pharmacy Ambient": False,
#     "Food Pharmacy Ambient": True,
#     "IT Closet, Dental": True,
# }

class Sensor():
    def __init__(self, id, name, selected, t_calibration, h_calibration, volts, temp, humid, a_t, a_tmax, a_tmin, a_h, observed):
        
        self.now = datetime.now(timezone.utc)
        self.id = id
        self.name = name
        self.selected = selected
        self.t_calibration = t_calibration
        self.h_calibration = h_calibration
        self.volts = volts
        self.temp = temp
        self.humid = humid
        self.a_t = a_t
        self.a_tmax = a_tmax
        self.a_tmin = a_tmin
        self.a_h = a_h
        self.cal_temp = self.temp + self.t_calibration
        self.cal_humid = self.humid + self.h_calibration
        self.observed = datetime.fromisoformat(observed)
        self.select_box = QCheckBox(parent=None)
        self.select_box.setStyleSheet(f"background-color: {brmc_medium_blue}; color: black;")
        self.sensor_label = QLabel()
        self.name_label = QLabel(self.name)
        self.temp_label = QLabel()
        self.humd_label = QLabel()
        self.bat_label = QLabel()

    def get_sensor_id(self):
        return self.id

    def get_sensor(self):
        self.sensor_label.setText(self.name+"\n"+self.get_temp()+", "+self.get_humid()+"\n"+self.get_bat())
        return self.sensor_label
    
    def get_sensor_name(self):
        font = QFont()
        font.setItalic(True)
        self.name_label.setStyleSheet(f"background-color: {brmc_medium_blue}; color: black;")
        self.name_label.setFont(font)
        return self.name_label

    def get_sensor_plain_name(self):
        return self.name

    def set_sensor_selected(self, selected):
        self.selected = selected

    def get_sensor_selected(self):
        if self.selected:
            self.select_box.setChecked(True)
        else:
            self.select_box.setChecked(False)        
        return self.selected, self.select_box

    def onStateChanged(self):
        if self.select_box.isChecked():
            self.set_sensor_selected(True)
        else:
            self.set_sensor_selected(False)
    
    def get_temp(self):
        self.now = datetime.now(timezone.utc)
        if self.a_t:
            if self.cal_temp >= self.a_tmax:
                self.temp_label.setStyleSheet(f"background-color: {brmc_medium_blue}; color: red;")
            elif  self.cal_temp <= self.a_tmin:
                self.temp_label.setStyleSheet(f"background-color: {brmc_medium_blue}; color: darkblue;")
            else:
                self.temp_label.setStyleSheet(f"background-color: {brmc_medium_blue}; color: darkgreen;")
        else:
            self.temp_label.setStyleSheet(f"background-color: {brmc_medium_blue}; color: black;")
        if (self.now-self.observed).total_seconds() > 900:
            self.temp_label.setStyleSheet("background-color: olive; color: white;")
        self.temp_label.setText(str(round(self.cal_temp,1))+"°F")
        self.temp_label.repaint()
        return self.temp_label
    
    def get_humid(self):
        self.humd_label.setText(str(round(self.cal_humid, 1))+"%")
        self.humd_label.setStyleSheet(f"background-color: {brmc_medium_blue}; color: black;")
        self.humd_label.repaint()
        return self.humd_label
    
    def get_bat(self):
        msg = ""
        if self.volts <= batmin:
            msg = " (Replace Battery!)"
        self.bat_label.setText(str(round(self.volts, 2))+"v"+msg)
        if self.volts > batmin:
            self.bat_label.setStyleSheet(f"background-color: {brmc_medium_blue}; color: darkgreen;")
        else:
            self.bat_label.setStyleSheet(f"background-color: {brmc_medium_blue}; color: red;")
        self.bat_label.repaint()
        return self.bat_label
    
    def sensor_update(self, t_calibration, h_calibration, volts, temp, humid, a_t, a_tmax, a_tmin, a_h, observed):
        self.now = datetime.now(timezone.utc)
        self.t_calibration = t_calibration
        self.h_calibration = h_calibration
        self.volts = volts
        self.temp = temp
        self.humid = humid
        self.a_t = a_t
        self.a_tmax = a_tmax
        self.a_tmin = a_tmin
        self.a_h = a_h
        self.cal_temp = self.temp + self.t_calibration
        self.cal_humid = self.humid + self.h_calibration
        self.observed = datetime.fromisoformat(observed)
        if self.a_t:
            if self.cal_temp >= self.a_tmax:
                self.temp_label.setStyleSheet(f"background-color: {brmc_medium_blue}; color: red;")
            elif  self.cal_temp <= self.a_tmin:
                self.temp_label.setStyleSheet(f"background-color: {brmc_medium_blue}; color: darkblue;")
            else:
                self.temp_label.setStyleSheet(f"background-color: {brmc_medium_blue}; color: darkgreen;")
        else:
            self.temp_label.setStyleSheet(f"background-color: {brmc_medium_blue}; color: black;")
        if (self.now-self.observed).total_seconds() > 900:
            self.temp_label.setStyleSheet("background-color: olive; color: white;")
        self.temp_label.setText(str(round(self.cal_temp,1))+"°F")
        self.temp_label.repaint()
        self.humd_label.setText(str(round(self.cal_humid,1))+"%")
        self.humd_label.repaint()
        msg = ""
        if self.volts <= batmin:
            msg = " (Replace Battery!)"
        self.bat_label.setText(str(round(self.volts, 2))+"v"+msg)
        if self.volts > batmin:
            self.bat_label.setStyleSheet(f"background-color: {brmc_medium_blue}; color: darkgreen;")
        else:
            self.bat_label.setStyleSheet(f"background-color: {brmc_medium_blue}; color: red;")
        self.bat_label.repaint()

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        user = os.getenv('SENSORPUSH_USER', None)
        password = os.getenv('SENSORPUSH_PASSWORD', None)

        if None in (user, password):
            QMessageBox.critical(None, "SensorPush Monitor Error!", "Must define env variables SENSORPUSH_USER and SENSORPUSH_PASSWORD")
            raise SystemExit

        self.setWindowTitle(f'SensorPush Monitor v{progver}')
        self.settings = QSettings("Blue Ridge Medical Center", f"SensorPush Monitor, {user}")
        self.resize(self.settings.value('MainWindowSize', QSize(450, 50)))
        self.move(self.settings.value('MainWindowPos', QPoint(50, 50)))
        self.setStyleSheet(f'background-color: {brmc_medium_blue}')
        self.container = QWidget()
        layout = QGridLayout()
        layout.setSizeConstraint(QGridLayout.SetFixedSize)
        self.adjustSize()
    
        self.sensorpush = PySensorPush(user, password)

        s = self.sensorpush.sensors
        if s == None:
            QMessageBox.critical(None, "SensorPush Service Error!", "Unable to log in to the service or service unavailable.\nExiting")
            sys.exit()
        r = self.sensorpush.samples(1)
        self.selections = self.settings.value("SensorSelections", {})
        self.display_mode = self.settings.value("DisplayMode", "All")
        for i in s:
            id = s[i]["id"]
            name = s[i]['name']
            selected = self.selections.get(name, True)  # default new sensors to selected if not in the saved settings
            self.selections[name] = selected            # build the dictionary if it doesn't exist yet
            volts = s[i]["battery_voltage"]
            t_calibration = s[i]["calibration"]["temperature"]
            h_calibration = s[i]["calibration"]["humidity"]
            a_t = s[i]["alerts"]["temperature"]["enabled"]
            a_tmax = s[i]["alerts"]["temperature"]["max"]
            a_tmin = s[i]["alerts"]["temperature"]["min"]
            a_h = s[i]["alerts"]["humidity"]["enabled"]
            temp = r["sensors"][id][0]["temperature"]
            humid = r["sensors"][id][0]["humidity"]
            observed = r["sensors"][id][0]["observed"]
            
            sensors.append(Sensor(id, name, selected, t_calibration, h_calibration, volts, temp, humid, a_t, a_tmax, a_tmin, a_h, observed))

        font = QFont()
        font.setBold(True)
        font.setUnderline(True)
        sensor_label = QLabel("Sensor")
        sensor_label.setFont(font)
        temp_label = QLabel("Temp")
        temp_label.setFont(font)
        humid_label = QLabel("Humidity")
        humid_label.setFont(font)
        bat_label = QLabel("Battery")
        bat_label.setFont(font)
        select_label = QLabel("Select")
        select_label.setFont(font)
        
        

        # self.show_all_sensors(layout, sensor_label, temp_label, humid_label, bat_label, select_label)
        if self.display_mode == "Selected":
            self.show_selected_sensors(layout, sensor_label, temp_label, humid_label, bat_label)
        else:
            self.show_all_sensors(layout, sensor_label, temp_label, humid_label, bat_label, select_label)

        self.container.setLayout(layout)
        self.setCentralWidget(self.container)

        timer = QTimer(self)
        timer.timeout.connect(self.do_update)
        timer.start(60000) # milliseconds

    def show_selected_sensors(self, layout, sensor_label, temp_label, humid_label, bat_label):
        layout.addWidget(sensor_label, 0, 0)
        layout.addWidget(temp_label, 0, 1)
        layout.addWidget(humid_label, 0, 2)
        layout.addWidget(bat_label, 0, 3)
        y = 1
        for j in sensors:
            sel, cb = j.get_sensor_selected()
            if sel:
                layout.addWidget(j.get_sensor_name(), y, 0)
                layout.addWidget(j.get_temp(), y, 1)
                layout.addWidget(j.get_humid(), y, 2)
                layout.addWidget(j.get_bat(), y, 3)
                y += 1

    def show_all_sensors(self, layout, sensor_label, temp_label, humid_label, bat_label, select_label):
        layout.addWidget(sensor_label, 0, 0)
        layout.addWidget(temp_label, 0, 1)
        layout.addWidget(humid_label, 0, 2)
        layout.addWidget(bat_label, 0, 3)
        layout.addWidget(select_label, 0, 4)
        y = 1
        for j in sensors:
            layout.addWidget(j.get_sensor_name(), y, 0)
            layout.addWidget(j.get_temp(), y, 1)
            layout.addWidget(j.get_humid(), y, 2)
            layout.addWidget(j.get_bat(), y, 3)
            s, select_box = j.get_sensor_selected()
            select_box.stateChanged.connect(lambda state, sensor=j, select_box=select_box: self.onStateChanged(sensor, select_box))
            layout.addWidget(select_box, y, 4)
            y += 1
        self.display_mode = "Selected"

    def onStateChanged(self, sensor, select_box):
        # print(f"Sensor: {sensor.get_sensor_plain_name()}, Checked: {select_box.isChecked()}")
        if select_box.isChecked():
            self.selections[sensor.get_sensor_plain_name()] = True
            sensor.set_sensor_selected(True)
        else:
            self.selections[sensor.get_sensor_plain_name()] = False
            sensor.set_sensor_selected(False)

    def do_update(self):
        s = self.sensorpush.sensors
        if s == None:
            QMessageBox.critical(None, "SensorPush Service Error!", "Service unavailable.")
            return
        r = self.sensorpush.samples(1)
        for i in sensors:
            id = i.get_sensor_id()
            volts = s[id]["battery_voltage"]
            t_calibration = s[id]["calibration"]["temperature"]
            h_calibration = s[id]["calibration"]["humidity"]
            a_t = s[id]["alerts"]["temperature"]["enabled"]
            a_tmax = s[id]["alerts"]["temperature"]["max"]
            a_tmin = s[id]["alerts"]["temperature"]["min"]
            a_h = s[id]["alerts"]["humidity"]["enabled"]
            temp = r["sensors"][id][0]["temperature"]
            humid = r["sensors"][id][0]["humidity"]
            observed = r["sensors"][id][0]["observed"]
            i.sensor_update(t_calibration, h_calibration, volts, temp, humid, a_t, a_tmax, a_tmin, a_h, observed)

    def closeEvent(self, a0):
        self.settings.setValue("MainWindowSize", self.size())
        self.settings.setValue("MainWindowPos", self.pos())
        for j in sensors:
            j.set_sensor_selected(self.selections.get(j.name, False))
            # print(f"Sensor: {j.name}, Selected: {j.selected}")
        self.settings.setValue("SensorSelections", self.selections)
        self.settings.setValue("DisplayMode", self.display_mode)
        # os.execl(sys.executable, sys.executable, *sys.argv)
        return super().closeEvent(a0)


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

"""
v 0.1       :   20260226            : Initial version.
v 0.1a      :   20260227            : Fixed display rounding issue. Also updated temperature so that over range is red and under range is blue.
v 0.1b      :   20260302            : Shortened refresh interval to 1 minute.
v 0.1c      :   20260303            : Saves settings based on SENSORPUSH_USER variable
v 0.1d      :   20260710            : "Stale" sensors (readings > 15 minutes old) will flag by turning the font color white and changing the background to olive.
v 0.1e      :   20260716            : Added information pop-ups when service is unavailable.
v 0.2       :   20261201 - 20261203 : Implemented sensor selection and selective display.

To Do:
- Add a menu bar with options to select "All" or "Selected" sensors to display
"""
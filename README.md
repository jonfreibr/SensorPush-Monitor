# SensorPush Monitor

Reads the environment variables SENSORPUSH_USER and SENSORPUSH_PASSWORD and uses those credentials to log in to the SensorPush API. It retrieves the sensors and the most current reading from the sensors, displaying them in a GUI. This data is updated every five minutes. If temperature limits are set and the sensor reading is outside the limit, it will display in red if over the limit and blue if under the limit. Battery voltage 2.3 volts or under will display in red with a warning to replace the battery. "Stale" temperature readings (older than 15 minutes) will display in white text over an olive background.

If a temperature range is set, there needs to be both a high and a low limit. "Alert Me" must also be selected.

# Version 0.2 update

The first time the program is run, it will display all available sensors. You can select/deselect (click the checkmark/checkbox) which sensors you want to view. On subsequent runs, it will only show the selected sensors. To bring back the selection, use "Pick_Sensors.reg" (modify for your environment!) found in the program's working directory when the program is NOT running to update your app settings. The next run it will again bring you the ability to select from all of the available sensors. (New sensors will automatically show up as selected.)

# ToDo

* Make selecting sensors dynamic within the app

pysensorpush module license: Apache 2.0 License (http://www.apache.org/licenses/LICENSE-2.0)

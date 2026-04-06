Add support for a new robot type to the VCS system.

Arguments: $ARGUMENTS (format: "manufacturer serialNumber")

Tasks:
1. Create robot adapter/handler under the appropriate package
2. Register the robot in the fleet registry
3. Define MQTT topic: `vda5050/v3/$ARGUMENTS[0]/$ARGUMENTS[1]/#`
4. Add state model and order dispatcher for this robot
5. Write unit tests for the new robot handler

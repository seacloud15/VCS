Publish a test MQTT message to verify VDA5050 communication.

Arguments: $ARGUMENTS (format: "manufacturer serialNumber topic")

Run the following to publish a test state message:
```bash
mosquitto_pub -h localhost -p 1883 \
  -t "vda5050/v3/$ARGUMENTS[0]/$ARGUMENTS[1]/$ARGUMENTS[2]" \
  -m '{"headerId":1,"timestamp":"'"$(date -u +%Y-%m-%dT%H:%M:%SZ)"'","version":"3.0.0","manufacturer":"$ARGUMENTS[0]","serialNumber":"$ARGUMENTS[1]"}'
```

Then verify the VCS received and processed the message by checking logs.
